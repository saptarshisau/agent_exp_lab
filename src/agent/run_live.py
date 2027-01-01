"""Live test: the frozen agent plays with a critic checking each proposed action (EXPERIMENT_PLAN §5, D-014).

Per step: the agent proposes an action -> the critic checks it (pre-action) -> on an alarm the action is NOT
executed; the critic's feedback is added to the prompt and the agent proposes once more; that second action
is executed whatever it is. Step budget: 50 environment steps, as in B0.

Prefix reuse (D-014): until the critic's first alarm the agent would see exactly the B0 inputs, so B0's
recorded output is reused instead of calling the agent (marked "replayed"). Every replayed step checks that
the prompt and the environment's response equal B0's; on any mismatch the run switches to live calls and
the step is flagged. After the first alarm every step calls the agent.

Critics:  b1 = rules in this process (src/critic/rule_critic.py);  c1 / c2 / b4 = HTTP to src/critic/critic_server.py.
Nothing is corrected or dropped: rejected proposals, feedback and both raw outputs are kept per step.

Usage (B0 must exist for the games):
  .venv/bin/python -u src/agent/run_live.py b1 --b0 runs/valid-unseen-60
  .venv/bin/python -u src/agent/run_live.py c1 --b0 runs/valid-unseen-60      # critic_server.py c1 must be running
  .venv/bin/python -u src/agent/run_live.py b1 --b0 runs/valid-seen-60 --games 2 --stub-agent --out runs/live-test
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
import agent.run_alfworld as RA  # noqa: E402
from critic.build_pairs import feedback as feedback_template, render_input  # noqa: E402
from critic import reworded  # noqa: E402
from critic.rule_critic import check as rule_check  # noqa: E402

CRITIC_URL = "http://127.0.0.1:8765"


def targets(game_file):
    p = json.load(open(os.path.join(os.path.dirname(game_file), "traj_data.json")))["pddl_params"]
    return {"object": p["object_target"].lower(), "receptacle": p["parent_target"].lower(),
            "toggle": p["toggle_target"].lower()}


# ---------------------------------------------------------------- critics

def critic_b1(rec, i, tgt, wording="original"):
    hist = [(s.get("action") or "", s.get("environment_response") or "") for s in rec["steps"][:i]]
    s = rec["steps"][i]
    e, hint = rule_check(rec["task_type"], tgt, hist, s["admissible_actions"], s["action"])
    if not e:
        return {"alarm": False, "p_err": 0.0, "error_type": None, "feedback": None, "suggested_action": None}
    lab_step = {"action": s["action"], "label": e, "planner_next": hint if e in ("E4", "E5") else None,
                "reason": f"same result {hint + 1} times" if e == "E1" else ""}
    fb = feedback_template(lab_step, {"targets": tgt, "task_type": rec["task_type"]})
    if wording == "noreason":                             # same alarm; the player is told nothing about why
        return {"alarm": True, "p_err": 1.0, "error_type": e, "feedback": None, "suggested_action": None}
    if wording != "original":
        fb = reworded.message(e, tgt, rec["task_type"], hint)
    return {"alarm": True, "p_err": 1.0, "error_type": e, "feedback": fb,
            "suggested_action": hint if e in ("E4", "E5") else None}


def critic_remote(rec, i, tgt):
    x = {"input_c1": render_input(rec, 5, i, 2000, True), "input_c2": render_input(rec, 5, i, 2000, False)}
    req = urllib.request.Request(CRITIC_URL, data=json.dumps(x).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


# ---------------------------------------------------------------- agent

def agent(args, prompt):
    if args.stub_agent:                                   # for testing the loop without the GPU
        adm = re.findall(r"^- (.*)$", prompt, re.M)
        rejected = re.search(r"You proposed: '(.*)'", prompt)
        pick = next((a for a in adm if not rejected or a != rejected.group(1)), "")
        return {"thinking": "", "content": pick, "done_reason": "stub"}, pick, {}, 0.0
    r = RA.ollama("/api/chat", {
        "model": args.model,
        "messages": [{"role": "system", "content": RA.SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
        "think": True, "stream": False,
        "options": {"seed": args.sample_seed, "num_ctx": args.num_ctx},
    })
    msg = r.get("message", {})
    content = msg.get("content", "")
    raw = {"thinking": msg.get("thinking"), "content": content, "done_reason": r.get("done_reason")}
    tokens = {"prompt": r.get("prompt_eval_count"), "output": r.get("eval_count")}
    return raw, RA.parse_action(content), tokens, round(r.get("total_duration", 0) / 1e9, 2)


def with_feedback(prompt, action, fb, suggested=None):
    sug = f" Suggested action: {suggested}." if suggested else ""
    note = (f"You proposed: '{action}'. A checker flagged it before it was executed: {fb}{sug}\n"
            "Choose your action again.\n\nYour action:")
    return prompt[: prompt.rindex("Your action:")] + note


# ---------------------------------------------------------------- one episode

def run_episode(args, critic, b0, out_path):
    game_file = b0["game_file"]
    tgt = targets(game_file)
    b0_steps = {s["step"]: s for s in b0["steps"]}
    env = RA.make_env(game_file, args.max_steps)
    obs, info = env.reset()
    first_obs = obs[0]
    initial_obs = re.sub(r"-= Welcome to TextWorld, ALFRED! =-\s*", "", first_obs)
    initial_obs = re.sub(r"\s*Your task is to: .*", "", initial_obs).strip()
    rec = {"task_id": b0["task_id"], "game_file": game_file, "task_type": b0["task_type"],
           "task_description": RA.extract_task(first_obs), "initial_observation": first_obs,
           "critic": args.critic, "b0_status": b0["final_status"], "steps": [], "final_status": "running"}
    observation, history, live, t_start = first_obs, [], False, time.time()
    n_calls = 0

    for step in range(1, args.max_steps + 1):
        admissible = list(info["admissible_commands"][0])
        prompt = RA.build_user_prompt(rec["task_description"], initial_obs, history, observation,
                                      admissible, args.history_window)
        s = {"step": step, "observation": observation, "admissible_actions": admissible, "prompt": prompt}
        t0 = time.time()
        b = b0_steps.get(step)
        if not live:
            if b and b.get("prompt") == prompt and "raw" in b:
                s.update(raw=b["raw"], action=b.get("action") or "", tokens=b.get("tokens"),
                         model_duration_s=b.get("model_duration_s"), replayed=True)
            else:
                live = True
                s["replay_mismatch"] = "prompt" if b else "B0 has no such step"
        if not s.get("replayed"):
            s["raw"], s["action"], s["tokens"], s["model_duration_s"] = agent(args, prompt)
            n_calls += 1
        rec["steps"].append(s)

        if s["action"]:
            c = critic(rec, len(rec["steps"]) - 1, tgt)
            s["critic"] = c
            if c["alarm"]:
                live = True
                s["rejected"] = {k: s[k] for k in ("raw", "action", "tokens", "model_duration_s")}
                add_note = {"all": reworded.wrap, "noreason": reworded.no_reason}.get(args.wording, with_feedback)
                s["retry_prompt"] = add_note(prompt, s["action"], c["feedback"] or "", c.get("suggested_action"))
                s["raw"], s["action"], s["tokens"], s["model_duration_s"] = agent(args, s["retry_prompt"])
                s.pop("replayed", None)
                n_calls += 1
                s["critic_on_retry"] = critic(rec, len(rec["steps"]) - 1, tgt) if s["action"] else None
        s["action_valid"] = s["action"] in admissible

        if not s["action"]:
            s["environment_response"], s["note"] = None, "model produced no action"
            won, done = False, False
        else:
            obs, _, dones, info = env.step([s["action"]])
            observation = obs[0]
            won, done = bool(info["won"][0]), bool(dones[0])
            s["environment_response"] = observation
            if s.get("replayed") and observation != b.get("environment_response"):
                s["replay_mismatch"] = "response"
                live = True
        s["won"], s["done"] = won, done
        s["duration_s"] = round(time.time() - t0, 2)
        history.append({"step": step, "action": s["action"] or "<no action>",
                        "observation": s["environment_response"] or "<no response>"})
        RA._summarise(rec, t_start)
        rec["agent_calls"] = n_calls
        rec["alarms"] = sum(1 for x in rec["steps"] if (x.get("critic") or {}).get("alarm"))
        rec["replayed_steps"] = sum(1 for x in rec["steps"] if x.get("replayed"))
        if won:
            rec["final_status"] = "success"
        RA._save(rec, out_path)
        tag = "replay" if s.get("replayed") else ("RETRY " if "rejected" in s else "live  ")
        print(f"  step {step:>2} | {tag} | {s['duration_s']:>5.1f}s | {s['action'][:60]!r}", flush=True)
        if won or done:
            break

    if rec["final_status"] == "running":
        rec["final_status"] = "failure"
    RA._summarise(rec, t_start)
    RA._save(rec, out_path)
    env.close()
    return rec


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("critic", choices=["b1", "c1", "c2", "b4"])
    p.add_argument("--b0", required=True, help="B0 run folder (same games, same seeds)")
    p.add_argument("--out", default=None, help="default: runs/live-<critic>-<b0 name>")
    p.add_argument("--games", type=int, default=None, help="only the first N games (testing)")
    p.add_argument("--wording", default="original", choices=["original", "messages", "all", "noreason"],
                   help="b1 only: feedback in the training words, reworded, or without the reason (src/critic/reworded.py)")
    p.add_argument("--stub-agent", action="store_true", help="no model calls: pick the first admissible action")
    p.add_argument("--model", default="qwen3:4b")
    p.add_argument("--max-steps", type=int, default=50)
    p.add_argument("--history-window", type=int, default=0)
    p.add_argument("--num-ctx", type=int, default=16384)
    p.add_argument("--sample-seed", type=int, default=0)
    args = p.parse_args()

    cfg = json.load(open(os.path.join(args.b0, "run_config.json")))
    for k in ("max_steps", "history_window", "num_ctx", "sample_seed", "model"):
        b0v = cfg["args"].get(k)
        if b0v is not None and b0v != getattr(args, k):
            raise SystemExit(f"--{k} {getattr(args, k)} differs from B0's {b0v}")
    out_dir = args.out or os.path.join("runs", f"live-{args.critic}-{os.path.basename(os.path.normpath(args.b0))}")
    os.makedirs(out_dir, exist_ok=True)
    json.dump({"args": vars(args), "b0_config": os.path.join(args.b0, "run_config.json")},
              open(os.path.join(out_dir, "run_config.json"), "w"), indent=2)
    if args.wording != "original" and (args.critic != "b1" or not args.out):
        raise SystemExit("--wording needs critic b1 and its own --out folder")
    critic = (lambda *a: critic_b1(*a, args.wording)) if args.critic == "b1" else critic_remote

    games = cfg["games"][: args.games]
    for n in range(1, len(games) + 1):
        name = f"task_{n:03d}.json"
        out_path = os.path.join(out_dir, name)
        if os.path.exists(out_path) and json.load(open(out_path))["final_status"] in ("success", "failure"):
            continue
        b0 = json.load(open(os.path.join(args.b0, name)))
        if b0["final_status"] not in ("success", "failure"):
            print(f"[{n}] B0 not finished ({b0['final_status']}); skipped")
            continue
        print(f"\n[{n}/{len(games)}] {b0['task_type']}  B0: {b0['final_status']}", flush=True)
        r = run_episode(args, critic, b0, out_path)
        print(f"  -> {r['final_status']} in {r['total_steps']} steps | alarms {r['alarms']} | "
              f"agent calls {r['agent_calls']} | replayed {r['replayed_steps']}", flush=True)


if __name__ == "__main__":
    main()
