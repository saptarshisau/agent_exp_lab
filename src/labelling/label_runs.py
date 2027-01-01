"""Rule labeller: give every step of a saved ALFWorld run a typed label (no LLM, no human).

For each run it replays the logged actions in the simulator (replay is deterministic, so
the game state is exactly what the agent saw), asks ALFWorld's PDDL planner for the
shortest remaining plan at every step, and applies the rules below. It never reads the
model's thinking traces (so the C1-vs-C2 trace comparison stays fair).

Fairness rule: an error is only called on what the AGENT could see or do at that step.
The planner knows where hidden objects are, so it is used only to measure progress and
to propose the next action, never to call exploration a mistake.

Labels (one per step, first matching rule wins):
  NO_ACTION  the model produced no action at all
  E2 state hallucination: action not admissible / "Nothing happens."
  E3 wrong object: takes an object whose type is not the task's target
  E4 ignored target: the planner's next move is to take a target that is right here
     (so it is visible and admissible), and the agent walks away or undoes progress
  E5 missed goal action: same, for put / clean / heat / cool / use-lamp on the target
  E6 skipped transformation: in a clean/heat/cool task, puts the target into the goal
     receptacle before transforming it (the plan gets longer). Found in the batch-1 R review.
  E1 loop: the same (action, response) pair for the 3rd+ time in a row with no progress
     between occurrences (v0.4.1; v0.4 compared with the first occurrence only)
  R          unexplained regress: plan got longer but no rule above explains it
             (a bucket for finding missing error types)
  OK         everything else (sub-tag: progress / explore / neutral)

Usage:
    .venv/bin/python src/labelling/label_runs.py runs/20tasks-50steps            # one run folder
    .venv/bin/python src/labelling/label_runs.py runs/train-300 --skip-existing  # label what's new
Labels go to runs/labels/<run folder name>/task_NNN.json.
"""

import argparse
import glob
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict

import textworld
import textworld.gym
from alfworld.agents.environment.alfred_tw_env import AlfredDemangler, AlfredInfos
from textworld.envs.pddl.logic import PddlState

LABELLER_VERSION = "0.4.1"
TRANSFORM_TASKS = ("pick_clean_then_place", "pick_heat_then_place", "pick_cool_then_place")
PLACE = re.compile(r"(?:move|put) ([a-z]+) \d+ (?:to|in|on|in/on) ([a-z]+) \d+")

# The planner is deterministic and re-plans from scratch after every step (~65 s per call on
# some maps). Same facts -> same plan, so cache plans by the exact fact set. Loops, look,
# examine and failed actions leave the facts unchanged and become free.
_PLAN_CACHE = {}
_orig_replan = PddlState.replan


def _cached_replan(self, infos):
    key = frozenset(map(str, self.facts))
    if key not in _PLAN_CACHE:
        _PLAN_CACHE[key] = _orig_replan(self, infos)
    return list(_PLAN_CACHE[key])


PddlState.replan = _cached_replan
NAV = ("go to ", "open ", "close ")
GOAL_VERBS = ("put ", "move ", "clean ", "heat ", "cool ", "use ")
LOOP_REPEATS = 3          # the 3rd identical (action, response) pair is a loop
INSTANCE = re.compile(r"\b([a-z]+) (\d+)\b")


def make_env(game_file):
    infos = textworld.EnvInfos(won=True, admissible_commands=True, facts=True,
                               policy_commands=True, extras=["gamefile"])
    env_id = textworld.gym.register_games([game_file], infos, batch_size=1, asynchronous=False,
                                          max_episode_steps=1000,
                                          wrappers=[AlfredDemangler(shuffle=False), AlfredInfos])
    return textworld.gym.make(env_id)


def target_types(game_file):
    p = json.load(open(os.path.join(os.path.dirname(game_file), "traj_data.json")))["pddl_params"]
    return {"object": p["object_target"].lower(), "receptacle": p["parent_target"].lower(),
            "toggle": p["toggle_target"].lower()}


def taken_object(action):
    m = re.match(r"take (\w+ \d+) from ", action)
    return m.group(1) if m else None


def _mentions_target(command, obj_type):
    return re.search(rf"\b{re.escape(obj_type)} \d+\b", command) is not None


def state_summary(facts):
    holds = [f.arguments[1].name for f in facts if f.name == "holds"]
    return {"holding": holds}


def label_run(rec, time_limit=None):
    t0 = time.time()
    _PLAN_CACHE.clear()                      # facts are game-specific; keep memory bounded
    env = make_env(rec["game_file"])
    tgt = target_types(rec["game_file"])
    obs, info = env.reset()
    if obs[0] != rec["initial_observation"]:
        raise RuntimeError("replay diverged at reset")

    seen = set(m.group(0) for m in INSTANCE.finditer(obs[0]))   # instances the agent has seen
    out = []
    complete = True
    for s in rec["steps"]:
        if time_limit and time.time() - t0 > time_limit:
            complete = False               # slow map: keep the labels so far
            break
        plan = list(info["policy_commands"][0])
        plan_len = len(plan)
        nxt = plan[0] if plan else None
        admissible = list(info["admissible_commands"][0])
        holding = state_summary(info["facts"][0])["holding"]
        a = s.get("action") or ""
        lab = {"step": s["step"], "action": a, "plan_len_before": plan_len,
               "planner_next": nxt, "holding_before": holding}

        if "error" in s:                       # model call failed; nothing was sent
            lab.update(label="NO_ACTION", reason="model call failed")
            out.append(lab)
            break
        if not a:
            lab.update(label="NO_ACTION", reason="model produced no action",
                       plan_len_after=plan_len, progress=0)
            out.append(lab)
            continue

        obs, _, done, info = env.step([a])
        resp = obs[0]
        if resp != s["environment_response"]:
            raise RuntimeError(f"replay diverged at step {s['step']}")
        new_plan_len = len(info["policy_commands"][0]) if not info["won"][0] else 0
        progress = plan_len - new_plan_len
        lab.update(response=resp, plan_len_after=new_plan_len, progress=progress)

        # Does the planner's suggestion rely on things the agent hasn't seen yet?
        first_take = next((taken_object(c) for c in plan if taken_object(c)), None)
        lab["planner_next_uses_hidden_info"] = bool(first_take and first_take not in seen)

        tk = taken_object(a)
        if a not in admissible or resp.strip() == "Nothing happens.":
            lab.update(label="E2", reason="action not possible in this state")
        elif tk and tk.split()[0] != tgt["object"]:
            lab.update(label="E3", reason=f"took {tk}, task needs a {tgt['object']}")
        elif (nxt and not nxt.startswith(NAV) and nxt in admissible and a != nxt
              and (a.startswith("go to ") or progress < 0)
              and _mentions_target(nxt, tgt["object"])
              and (nxt.startswith("take ") or nxt.startswith(GOAL_VERBS))):
            # A goal move on the target was possible right here, and the agent walked away
            # or undid progress. Harmless on-the-spot steps (open, examine, look) are not
            # flagged here; if they repeat, the loop rule catches them.
            if nxt.startswith("take "):
                lab.update(label="E4", reason=f"target is here; should '{nxt}'")
            else:
                lab.update(label="E5", reason=f"goal action available; should '{nxt}'")
        elif progress < 0:   # E1 (loop) is applied later, in finish(), and can override R / OK
            # Further from the goal, but no rule above explains why. Read these to find
            # missing error types (E6, E7, ...) before freezing the taxonomy.
            lab.update(label="R", reason=f"plan grew {plan_len} -> {new_plan_len}; no rule explains it")
        else:
            sub = "progress" if progress > 0 else ("explore" if a.startswith(NAV) or a.startswith("examine") else "neutral")
            lab.update(label="OK", sub=sub)

        seen.update(m.group(0) for m in INSTANCE.finditer(resp))
        out.append(lab)
        if info["won"][0]:
            break
    env.close()

    return finish({
        "task_id": rec["task_id"], "task_type": rec["task_type"],
        "task_description": rec["task_description"], "final_status": rec["final_status"],
        "targets": tgt, "initial_plan_len": out[0]["plan_len_before"] if out else None,
        "complete": complete, "labelled_steps": len(out),
        "steps": out,
    })


def finish(lab):
    """Rules that need only the stored step fields (no replay), then the summary fields.
    Also used by --reclassify to update old label files without the slow replay."""
    if lab["task_type"].startswith(TRANSFORM_TASKS):
        for s in lab["steps"]:
            m = PLACE.match(s["action"])
            # E6 ranks after E2-E5 and before E1 / R / OK
            if (m and s["label"] in ("E1", "R", "OK") and s.get("progress", 0) < 0
                    and m.group(1) == lab["targets"]["object"]
                    and m.group(2) == lab["targets"]["receptacle"]):
                s.pop("sub", None)
                s.update(label="E6", reason="placed the target before the required clean/heat/cool")
    # E1 (v0.4.1): the same (action, response) pair for the 3rd+ time IN A ROW with no progress
    # between occurrences: the streak resets when the plan is shorter than after the pair's
    # previous occurrence. (v0.4 compared with the first occurrence, so after any progress a
    # later loop was never flagged.) Ranks after E2-E6: only E1 / R / OK steps can change.
    streak = {}                       # pair -> (streak length, plan_len_after at previous occurrence)
    for s in lab["steps"]:
        if "response" not in s:
            continue                  # NO_ACTION
        key = (s["action"], s["response"])
        cnt, prev = streak.get(key, (0, None))
        cnt = 1 if prev is None or s["plan_len_after"] < prev else cnt + 1
        streak[key] = (cnt, s["plan_len_after"])
        if s["label"] not in ("E1", "R", "OK"):
            continue
        s.pop("sub", None)
        s.pop("reason", None)
        progress = s.get("progress", 0)
        if cnt >= LOOP_REPEATS:
            s.update(label="E1", reason=f"'{s['action']}' with the same result {cnt} times in a row, no progress")
        elif progress < 0:
            s.update(label="R", reason=f"plan grew {s['plan_len_before']} -> {s['plan_len_after']}; no rule explains it")
        else:
            a = s["action"]
            s.update(label="OK", sub="progress" if progress > 0 else
                     ("explore" if a.startswith(NAV) or a.startswith("examine") else "neutral"))
    errs = [l for l in lab["steps"] if l["label"] != "OK"]
    lab.update(labeller_version=LABELLER_VERSION,
               first_error_step=errs[0]["step"] if errs else None,
               first_error_label=errs[0]["label"] if errs else None,
               label_counts=dict(Counter(l["label"] for l in lab["steps"])))
    return lab


def _label_one(job):
    """Label one run file and save it. Runs in a worker process."""
    f, dest, limit = job
    rec = json.load(open(f))
    t = time.time()
    try:
        lab = label_run(rec, limit)
    except Exception as e:
        return f"{os.path.basename(f)}: FAILED {e!r}", None
    with open(dest, "w") as fh:
        json.dump(lab, fh, indent=2)
    return (f"{os.path.basename(f)} {rec['final_status']:7} {rec['task_type'][:24]:24} "
            f"first error: {lab['first_error_label']}@{lab['first_error_step']}  "
            f"{lab['label_counts']}  ({time.time() - t:.0f}s){'' if lab['complete'] else '  INCOMPLETE: ' + str(lab['labelled_steps']) + ' steps'}"), lab


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("run_dir")
    p.add_argument("--skip-existing", action="store_true")
    p.add_argument("--workers", type=int, default=1, help="games labelled in parallel (CPU only)")
    p.add_argument("--time-limit", type=int, default=1800,
                   help="seconds per game; a slower game keeps its labels so far, marked complete=false")
    p.add_argument("--reclassify", action="store_true",
                   help="re-apply the no-replay rules (E6, E1) to existing label files, then exit")
    args = p.parse_args()

    out_dir = os.path.join("runs", "labels", os.path.basename(os.path.normpath(args.run_dir)))
    os.makedirs(out_dir, exist_ok=True)
    if args.reclassify:
        for f in sorted(glob.glob(os.path.join(out_dir, "task_*.json"))):
            lab = json.load(open(f))
            before = lab["label_counts"]
            lab = finish(lab)
            json.dump(lab, open(f, "w"), indent=2)
            if lab["label_counts"] != before:
                print(f"{os.path.basename(f)}: {before} -> {lab['label_counts']}")
        return
    totals, by_status = Counter(), defaultdict(Counter)
    labs, jobs = [], []
    for f in sorted(glob.glob(os.path.join(args.run_dir, "task_*.json"))):
        dest = os.path.join(out_dir, os.path.basename(f))
        if json.load(open(f)).get("final_status") not in ("success", "failure"):
            continue                                   # still running / errored
        if args.skip_existing and os.path.exists(dest):
            labs.append(json.load(open(dest)))
        else:
            jobs.append((f, dest, args.time_limit))
    print(f"{len(jobs)} to label, {len(labs)} already labelled, {args.workers} worker(s)", flush=True)
    if args.workers > 1 and jobs:
        import multiprocessing as mp
        with mp.Pool(args.workers) as pool:
            results = list(_print_as_done(pool.imap_unordered(_label_one, jobs)))
    else:
        results = list(_print_as_done(map(_label_one, jobs)))
    labs += [lab for _, lab in results if lab]
    for lab in labs:
        totals.update(lab["label_counts"])
        by_status[lab["final_status"]].update(lab["label_counts"])
    print("\nAll steps:", dict(totals))
    for k, v in by_status.items():
        print(f"  in {k} runs:", dict(v))


def _print_as_done(results):
    for msg, lab in results:
        print(msg, file=sys.stdout if lab else sys.stderr, flush=True)
        yield msg, lab


if __name__ == "__main__":
    main()
