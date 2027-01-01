"""Oracle-critic test: can the frozen agent USE feedback on its errors?

The rule labeller acts as a perfect critic (it uses the planner, so it is not deployable).
For each failed train game:
  1. replay the agent's own actions up to the first consequential error (deterministic);
  2. from there, run the agent live to the 50-step limit. Before each action executes,
     the critic checks it. If it is flagged, the agent is asked again, depending on the arm:
       A  specific feedback ("a pan is not a pot; don't take it")
       B  generic warning   ("a critic thinks this may be a mistake; reconsider")
       C  no feedback, just a new sample (controls for "asking twice helps")
     The second answer is executed, whatever it is.
Same trigger in every arm; only the message differs. Feedback uses only what the agent can
see (admissible actions, the task text), never hidden object locations.

Which error starts the live part: the first E1/E3/E4/E5/E6, or an E2 that is not a 'go to'
(an impossible 'go to' is a harmless no-op on a co-located receptacle). R is a review bucket,
not an error.

Usage:
    .venv/bin/python src/labelling/oracle_critic.py                    # all arms, default games
    .venv/bin/python src/labelling/oracle_critic.py --games 2 21 --arms A C
    .venv/bin/python src/labelling/oracle_critic.py --summary          # rescue rates + exact McNemar
    .venv/bin/python src/labelling/oracle_critic.py --stub --max-steps 12 --out runs/oracle-stub  # no GPU
Output: runs/oracle/<arm>/task_NNN.json. Safe to stop and restart: finished games are skipped.
"""

import argparse
import json
import os
import random
import sys
import time
from math import comb

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
import labelling.label_runs as L                     # also installs the planner cache
from agent.run_alfworld import SYSTEM_PROMPT, build_user_prompt, ollama, parse_action

RUN_DIR, LABEL_DIR = "runs/train-300", "runs/labels/train-300"
# Usable failures from the batch-1/2 review (docs/HANDOFF.md)
DEFAULT_GAMES = [2, 12, 14, 21, 28, 48, 50, 17, 25, 29, 34, 42]
TRIGGER = ("E1", "E3", "E4", "E5", "E6")
VERB = {"pick_clean_then_place": "cleaned", "pick_heat_then_place": "heated",
        "pick_cool_then_place": "cooled"}
GENERIC = ("A critic reviewed your proposed action '{a}' and thinks it may be a mistake. "
           "Reconsider, then reply with one action from the admissible list.")


# ---------------------------------------------------------------- the critic

def first_trigger(lab):
    for s in lab["steps"]:
        if s["label"] in TRIGGER or (s["label"] == "E2" and not s["action"].startswith("go to ")):
            return s
    return None


def check(a, info, tgt, task_type, pairs, plan_lens):
    """Pre-action version of the labeller rules. Returns (label, reason) or None.
    pairs: list of (action, response) so far; plan_lens: plan length before each of those steps."""
    plan = list(info["policy_commands"][0])
    nxt = plan[0] if plan else None
    adm = list(info["admissible_commands"][0])
    if a not in adm:
        if a.startswith("go to "):
            return None                                   # harmless no-op, not flagged
        return "E2", f"'{a}' is not possible right now; it is not in the admissible list."
    tk = L.taken_object(a)
    if tk and tk.split()[0] != tgt["object"]:
        return "E3", f"You are about to take {tk}, but the task needs a {tgt['object']}. Don't take it."
    if (nxt and not nxt.startswith(L.NAV) and nxt in adm and a != nxt and a.startswith("go to ")
            and L._mentions_target(nxt, tgt["object"])):
        if nxt.startswith("take "):
            return "E4", f"There is a {tgt['object']} right here. Don't leave: '{nxt}' is possible now."
        if nxt.startswith(L.GOAL_VERBS):
            return "E5", f"You can do '{nxt}' right here, and the task needs it. Don't leave."
    m = L.PLACE.match(a)
    if (task_type.startswith(L.TRANSFORM_TASKS) and m and m.group(1) == tgt["object"]
            and m.group(2) == tgt["receptacle"] and a != nxt):
        v = next(v for k, v in VERB.items() if task_type.startswith(k))
        return "E6", (f"The task needs the {tgt['object']} to be {v} first. "
                      f"Don't put it in the {tgt['receptacle']} yet.")
    prev = [i for i, (pa, _) in enumerate(pairs) if pa == a]
    if len(prev) >= L.LOOP_REPEATS - 1:
        last_resp = pairs[prev[-1]][1]
        same = [i for i in prev if pairs[i][1] == last_resp]
        if len(same) >= L.LOOP_REPEATS - 1 and len(plan) >= plan_lens[same[0]]:
            return "E1", (f"You have already done '{a}' {len(same)} times with the same result. "
                          "Doing it again won't help; try something different.")
    return None


# ---------------------------------------------------------------- the agent

def ask(args, messages, seed):
    if args.stub:                                         # no GPU: random admissible action
        adm = [l[2:] for l in messages[1]["content"].splitlines() if l.startswith("- ")]
        a = random.Random(seed + len(messages) + len(messages[1]["content"])).choice(adm)
        return {"thinking": "", "content": a, "done_reason": "stub"}
    for attempt in range(5):           # e.g. the connection breaks when the Mac wakes from sleep
        try:
            r = ollama("/api/chat", {"model": args.model, "messages": messages, "think": True,
                                     "stream": False, "options": {"seed": seed, "num_ctx": args.num_ctx}})
            break
        except Exception as e:
            if attempt == 4:
                raise
            print(f"  model call failed ({e!r}); retrying in 60 s", flush=True)
            time.sleep(60)
    msg = r.get("message", {})
    return {"thinking": msg.get("thinking"), "content": msg.get("content", ""),
            "done_reason": r.get("done_reason")}


def run_arm(n, arm, args, out_path):
    rec = json.load(open(os.path.join(RUN_DIR, f"task_{n:03d}.json")))
    lab = json.load(open(os.path.join(LABEL_DIR, f"task_{n:03d}.json")))
    trig = first_trigger(lab)
    k = trig["step"]
    tgt, task, ttype = lab["targets"], rec["task_description"], rec["task_type"]
    initial_obs = rec["steps"][0]["prompt"].split("Current observation: ")[1].split("\n\nAdmissible")[0]
    if len(rec["steps"]) > 1:   # later prompts carry the room layout as "Initial observation"
        initial_obs = rec["steps"][1]["prompt"].split("Initial observation: ")[1].split("\n\n")[0]

    env = L.make_env(rec["game_file"])
    obs, info = env.reset()
    observation, history, pairs, plan_lens = obs[0], [], [], []
    out = {"task_no": n, "arm": arm, "task_description": task, "task_type": ttype,
           "trigger_step": k, "trigger_label": trig["label"], "original_status": rec["final_status"],
           "steps": [], "final_status": "running"}
    saved = []                                             # resume a stopped arm mid-game
    if os.path.exists(out_path):
        saved = json.load(open(out_path)).get("steps", [])
        if saved:
            print(f"  resuming from step {len(saved) + 1} (replaying {len(saved)} saved steps)", flush=True)
    t0 = time.time()
    for step in range(1, args.max_steps + 1):
        adm = list(info["admissible_commands"][0])
        plan_len = len(info["policy_commands"][0])
        s = {"step": step}
        if step <= len(saved):                             # already done before the stop
            s = saved[step - 1]
            a = s["action"]
        elif step < k:                                     # replay the agent's own prefix
            a = rec["steps"][step - 1]["action"]
            s.update(phase="replay", action=a)
        else:
            prompt = build_user_prompt(task, initial_obs, history, observation, adm, 0)
            if step == k and prompt != rec["steps"][k - 1]["prompt"]:
                raise RuntimeError(f"game {n}: rebuilt prompt at step {k} differs from the original")
            msgs =[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}]
            if step == k:                                  # the original, known-wrong proposal
                first = rec["steps"][k - 1]["raw"]
                flag = (trig["label"], trig.get("reason", ""))
                if arm == "A":                             # use the critic's own wording
                    flag = check(rec["steps"][k - 1]["action"], info, tgt, ttype, pairs, plan_lens) or flag
            else:
                first = ask(args, msgs, args.sample_seed)
                flag = check(parse_action(first["content"]), info, tgt, ttype, pairs, plan_lens)
            proposed = parse_action(first["content"])
            s.update(phase="live", proposed=proposed, raw_first=first)
            final = first
            if flag:
                if arm == "A":
                    fb = f"Critic feedback on your proposed action '{proposed}': {flag[1]} " \
                         "Reply with one action from the admissible list."
                elif arm == "B":
                    fb = GENERIC.format(a=proposed)
                if arm in ("A", "B"):
                    msgs2 = msgs + [{"role": "assistant", "content": first["content"]},
                                    {"role": "user", "content": fb}]
                    final = ask(args, msgs2, args.sample_seed)
                    s["feedback"] = fb
                else:                                      # C: same prompt, new sample
                    final = ask(args, msgs, args.sample_seed + 1000 + step)
                s.update(flag=flag[0], raw_reask=final)
            a = parse_action(final["content"])
            s["action"] = a
            if flag:
                s["changed"] = a != proposed
        s["action_valid"] = a in adm
        if a:
            obs, _, _, info = env.step([a])
            observation = obs[0]
        else:
            observation = "<no response>"
        if step <= len(saved):
            if observation != s["environment_response"]:
                raise RuntimeError(f"game {n} arm {arm}: resume replay diverged at step {step}")
        else:
            s["environment_response"] = observation
        if step < k and observation != rec["steps"][step - 1]["environment_response"]:
            raise RuntimeError(f"game {n}: replay diverged at step {step}")
        pairs.append((a, observation)); plan_lens.append(plan_len)
        history.append({"step": step, "action": a or "<no action>", "observation": observation})
        out["steps"].append(s)
        L_save(out, out_path)
        if s["phase"] == "live" and step > len(saved):
            print(f"  {arm} game {n} step {step:2} flag={s.get('flag', '-'):3} "
                  f"{s.get('proposed', '')[:35]!r:38} -> {a[:35]!r}", flush=True)
        if info["won"][0]:
            out["final_status"] = "success"
            break
    if out["final_status"] == "running":
        out["final_status"] = "failure"
    live = [s for s in out["steps"] if s["phase"] == "live"]
    out.update(n_flags=sum(1 for s in live if "flag" in s),
               n_changed=sum(1 for s in live if s.get("changed")),
               wall_time_s=round(time.time() - t0, 1))
    L_save(out, out_path)
    env.close()
    return out


def L_save(obj, path):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


# ---------------------------------------------------------------- summary

def mcnemar_exact(b, c):
    """Two-sided exact McNemar p for b vs c discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def summary(out_root):
    res = {}
    for arm in "ABC":
        d = os.path.join(out_root, arm)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith(".json"):
                r = json.load(open(os.path.join(d, f)))
                if r["final_status"] in ("success", "failure"):
                    res.setdefault(r["task_no"], {})[arm] = r
    games = sorted(res)
    print(f"{'game':>4} {'trig':5} " + " ".join(f"{a:>12}" for a in "ABC"))
    for g in games:
        row = []
        for a in "ABC":
            r = res[g].get(a)
            row.append(f"{r['final_status'][:4]} {r['n_changed']}/{r['n_flags']}" if r else "-")
        any_r = next(iter(res[g].values()))
        print(f"{g:>4} {any_r['trigger_label']}@{any_r['trigger_step']:<2} " + " ".join(f"{x:>12}" for x in row))
    print("(each cell: outcome, changed/flagged actions)")
    for a in "ABC":
        done = [g for g in games if a in res[g]]
        print(f"arm {a}: rescued {sum(res[g][a]['final_status'] == 'success' for g in done)}/{len(done)}")
    for x, y in (("A", "B"), ("A", "C"), ("B", "C")):
        both = [g for g in games if x in res[g] and y in res[g]]
        b = sum(res[g][x]["final_status"] == "success" and res[g][y]["final_status"] != "success" for g in both)
        c = sum(res[g][y]["final_status"] == "success" and res[g][x]["final_status"] != "success" for g in both)
        print(f"{x} vs {y} on {len(both)} games: {b} only-{x}, {c} only-{y}, exact McNemar p = {mcnemar_exact(b, c):.3f}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--games", type=int, nargs="+", default=DEFAULT_GAMES)
    p.add_argument("--arms", nargs="+", default=["A", "C", "B"], choices=["A", "B", "C"])
    p.add_argument("--model", default="qwen3:4b")
    p.add_argument("--num-ctx", type=int, default=16384)
    p.add_argument("--sample-seed", type=int, default=0, help="same as the train run")
    p.add_argument("--max-steps", type=int, default=50)
    p.add_argument("--out", default="runs/oracle")
    p.add_argument("--stub", action="store_true", help="random admissible actions, no model (testing)")
    p.add_argument("--summary", action="store_true")
    args = p.parse_args()
    if args.summary:
        return summary(args.out)
    for n in args.games:                                   # interleave arms: balanced if stopped early
        for arm in args.arms:
            d = os.path.join(args.out, arm)
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f"task_{n:03d}.json")
            if os.path.exists(path) and json.load(open(path)).get("final_status") in ("success", "failure"):
                continue
            print(f"\n[game {n} arm {arm}] ({time.strftime('%H:%M')})", flush=True)
            r = run_arm(n, arm, args, path)
            print(f"  -> {r['final_status']} ({r['n_changed']}/{r['n_flags']} flagged actions changed, "
                  f"{r['wall_time_s']}s)", flush=True)
    summary(args.out)


if __name__ == "__main__":
    main()
