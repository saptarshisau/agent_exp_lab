"""Phase 1: run a reasoning SLM zero-shot on ALFWorld and record full trajectories.

One ALFWorld game = one task = one trajectory. For every step we keep the model's raw
output (thinking + answer) separately from the parsed action, plus what the environment
said back. Nothing is corrected or dropped: invalid or empty answers are logged as-is.

Usage (from the repo root):
    .venv/bin/python src/agent/run_alfworld.py --list              # show which games would run
    .venv/bin/python src/agent/run_alfworld.py                     # run 20 tasks, max 50 steps each
    .venv/bin/python src/agent/run_alfworld.py --split train --n-tasks 300 --out runs/train-300 --resume
        # long run; safe to stop with Ctrl+C and start again with the same command
See docs/planning/ARCHITECTURE.md for the design and docs/COMMANDS.md for step-by-step instructions.
"""

import argparse
import glob
import json
import os
import platform
import random
import re
import time
import urllib.request
from collections import defaultdict
from datetime import datetime

import textworld
import textworld.gym
from alfworld.agents.environment.alfred_tw_env import AlfredDemangler, AlfredInfos

OLLAMA_URL = os.environ.get("ALFWORLD_MODEL_URL", "http://localhost:11434")  # or src/agent/player_server.py
DATA_DIR = os.path.expanduser("~/.cache/alfworld/json_2.1.1")

# The six ALFWorld task types, in the order ALFWorld defines them.
TASK_TYPES = [
    "pick_and_place_simple",
    "look_at_obj_in_light",
    "pick_clean_then_place_in_recep",
    "pick_heat_then_place_in_recep",
    "pick_cool_then_place_in_recep",
    "pick_two_obj_and_place",
]

# Kept short on purpose: the supervisor advised against elaborate prompts for SLMs.
# The model's own thinking mode does the reasoning; we don't ask for a CoT template.
SYSTEM_PROMPT = (
    "You are an agent in a text-based household environment (ALFWorld). "
    "Your goal is to complete the task you are given. "
    "At each step, reply with exactly one action, copied from the list of admissible "
    "actions, and nothing else."
)


# ---------------------------------------------------------------- task selection

def task_type_of(game_file):
    """'.../pick_clean_then_place_in_recep-Apple-None-Fridge-10/trial_x/game.tw-pddl' -> type."""
    folder = os.path.basename(os.path.dirname(os.path.dirname(game_file)))
    return folder.split("-")[0]


def select_games(split, n_tasks, seed):
    """Pick n_tasks games, cycling through task types so we see a spread of behaviour.

    Deterministic for a given seed, so a run can be repeated exactly.
    """
    games = sorted(glob.glob(os.path.join(DATA_DIR, split, "*", "*", "game.tw-pddl")))
    if not games:
        raise SystemExit(f"No games found in {DATA_DIR}/{split}. Did you run alfworld-download?")
    by_type = defaultdict(list)
    for g in games:
        by_type[task_type_of(g)].append(g)
    rng = random.Random(seed)
    for t in by_type:
        rng.shuffle(by_type[t])
    chosen, i = [], 0
    while len(chosen) < n_tasks and any(by_type.values()):
        t = TASK_TYPES[i % len(TASK_TYPES)]
        if by_type[t]:
            chosen.append(by_type[t].pop())
        i += 1
    return chosen, len(games)


# ---------------------------------------------------------------- environment

def make_env(game_file, max_steps):
    """Load one game the same way ALFWorld's own AlfredTWEnv does (text-only, batch of 1)."""
    infos = textworld.EnvInfos(won=True, admissible_commands=True, extras=["gamefile"])
    env_id = textworld.gym.register_games(
        [game_file], infos, batch_size=1, asynchronous=False,
        max_episode_steps=max_steps, wrappers=[AlfredDemangler(shuffle=False), AlfredInfos],
    )
    return textworld.gym.make(env_id)


def extract_task(first_obs):
    m = re.search(r"Your task is to: (.*)", first_obs)
    return m.group(1).strip() if m else ""


# ---------------------------------------------------------------- model

def ollama(path, payload=None, timeout=900):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(OLLAMA_URL + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def build_user_prompt(task, initial_obs, history, observation, admissible, history_window):
    recent = history if history_window <= 0 else history[-history_window:]
    lines = [f"Your task is to: {task}", ""]
    if history:
        # The room layout only appears in the first observation, so keep it visible.
        lines.append(f"Initial observation: {initial_obs}")
        lines.append("")
    if recent:
        lines.append("Previous steps:")
        for h in recent:
            lines.append(f"[Step {h['step']}] Action: {h['action']}")
            lines.append(f"Observation: {h['observation']}")
        lines.append("")
    lines.append(f"Current observation: {observation}")
    lines.append("")
    lines.append("Admissible actions:")
    lines.extend(f"- {a}" for a in admissible)
    lines.append("")
    lines.append("Your action:")
    return "\n".join(lines)


def parse_action(content):
    """First non-empty line of the answer, minus surrounding quotes/backticks/full stop.

    Deliberately minimal: we do NOT map near-misses onto admissible actions, because
    format errors are part of what we want to study.
    """
    for line in content.splitlines():
        line = line.strip().strip("`\"'").strip()
        if line.endswith("."):
            line = line[:-1].strip()
        if line:
            return line
    return ""


# ---------------------------------------------------------------- one episode

def run_episode(game_file, args, out_path):
    env = make_env(game_file, args.max_steps)
    obs, info = env.reset()
    first_obs = obs[0]
    # Drop the "-= Welcome to TextWorld, ALFRED! =-" banner and the task line.
    initial_obs = re.sub(r"-= Welcome to TextWorld, ALFRED! =-\s*", "", first_obs)
    initial_obs = re.sub(r"\s*Your task is to: .*", "", initial_obs).strip()
    record = {
        "task_id": os.path.relpath(os.path.dirname(game_file), DATA_DIR),
        "game_file": game_file,
        "task_type": task_type_of(game_file),
        "task_description": extract_task(first_obs),
        "initial_observation": first_obs,
        "steps": [],
        "final_status": "running",
        "total_steps": 0,
    }
    observation = first_obs
    history = []
    t_start = time.time()

    for step in range(1, args.max_steps + 1):
        admissible = list(info["admissible_commands"][0])
        user_prompt = build_user_prompt(record["task_description"], initial_obs, history,
                                        observation, admissible, args.history_window)
        s = {"step": step, "observation": observation, "admissible_actions": admissible,
             "prompt": user_prompt}

        t0 = time.time()
        try:
            r = ollama("/api/chat", {
                "model": args.model,
                "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                             {"role": "user", "content": user_prompt}],
                "think": True,
                "stream": False,
                "options": {"seed": args.sample_seed, "num_ctx": args.num_ctx},
            })
        except Exception as e:  # network/timeout: log and stop this episode, keep the rest
            s.update(error=f"model call failed: {e!r}", duration_s=round(time.time() - t0, 2))
            record["steps"].append(s)
            record["final_status"] = "error"
            break

        msg = r.get("message", {})
        content = msg.get("content", "")
        action = parse_action(content)
        s["raw"] = {"thinking": msg.get("thinking"), "content": content,
                    "done_reason": r.get("done_reason")}
        s["action"] = action
        s["action_valid"] = action in admissible
        s["tokens"] = {"prompt": r.get("prompt_eval_count"), "output": r.get("eval_count")}
        s["model_duration_s"] = round(r.get("total_duration", 0) / 1e9, 2)

        if not action:
            # Nothing to send. Record it and move on; the step still counts.
            s["environment_response"] = None
            s["note"] = "model produced no action"
            won, done = False, False
        else:
            obs, score, dones, info = env.step([action])
            observation = obs[0]
            won, done = bool(info["won"][0]), bool(dones[0])
            s["environment_response"] = observation
        s["won"], s["done"] = won, done
        s["duration_s"] = round(time.time() - t0, 2)
        record["steps"].append(s)
        history.append({"step": step, "action": action or "<no action>",
                        "observation": s["environment_response"] or "<no response>"})

        _summarise(record, t_start)
        if won:
            record["final_status"] = "success"
        _save(record, out_path)  # save every step, so a crash loses nothing
        print(f"  step {step:>2} | {s['duration_s']:>5.1f}s | valid={s['action_valid']!s:5} | {action[:60]!r}")
        if won or done:
            break

    if record["final_status"] == "running":
        record["final_status"] = "failure"
    _summarise(record, t_start)
    _save(record, out_path)
    env.close()
    return record


def _summarise(record, t_start):
    steps = record["steps"]
    record["total_steps"] = len(steps)
    record["n_invalid_actions"] = sum(1 for s in steps if not s.get("action_valid", False))
    record["n_missing_thinking"] = sum(1 for s in steps if "raw" in s and not s["raw"]["thinking"])
    record["total_output_tokens"] = sum((s.get("tokens") or {}).get("output") or 0 for s in steps)
    record["wall_time_s"] = round(time.time() - t_start, 1)


def _save(obj, path):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", default="qwen3:4b")
    p.add_argument("--split", default="valid_unseen", choices=["train", "valid_seen", "valid_unseen"])
    p.add_argument("--n-tasks", type=int, default=20)
    p.add_argument("--max-steps", type=int, default=50)
    p.add_argument("--history-window", type=int, default=0, help="past steps shown to the model; 0 = all")
    p.add_argument("--num-ctx", type=int, default=16384, help="Ollama context size (tokens)")
    p.add_argument("--seed", type=int, default=0, help="which games are picked")
    p.add_argument("--sample-seed", type=int, default=None,
                   help="model sampling seed (default: same as --seed, as in the pilot runs)")
    p.add_argument("--resume", action="store_true",
                   help="continue an existing --out folder: skip games that already finished")
    p.add_argument("--out", default=None, help="output folder (default: runs/<timestamp>)")
    p.add_argument("--list", action="store_true", help="only print the selected games, then exit")
    args = p.parse_args()
    if args.sample_seed is None:
        args.sample_seed = args.seed
    if args.resume and not args.out:
        raise SystemExit("--resume needs --out <folder>")

    games, n_total = select_games(args.split, args.n_tasks, args.seed)
    print(f"{len(games)} of {n_total} games in {args.split}:")
    for g in games:
        print(f"  {task_type_of(g):32} {os.path.relpath(os.path.dirname(g), DATA_DIR)}")
    if args.list:
        return

    out_dir = args.out or os.path.join("runs", datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)
    config_path = os.path.join(out_dir, "run_config.json")
    if os.path.exists(config_path):
        if not args.resume:
            raise SystemExit(f"{out_dir} already has a run. Add --resume to continue it.")
        old = json.load(open(config_path))
        same = {k: old["args"].get(k) for k in ("model", "split", "max_steps", "history_window",
                                                 "num_ctx", "seed", "sample_seed")}
        now = {k: getattr(args, k) for k in same}
        if old["games"] != games or same != now:
            raise SystemExit(f"Settings or game list differ from the run in {out_dir}; not resuming.")
        old.setdefault("resumed", []).append(datetime.now().isoformat(timespec="seconds"))
        _save(old, config_path)
    else:
        _write_config(args, games, config_path)

    results = []
    for i, g in enumerate(games, 1):
        task_path = os.path.join(out_dir, f"task_{i:03d}.json")
        if args.resume and os.path.exists(task_path):
            rec = json.load(open(task_path))
            if rec.get("final_status") in ("success", "failure"):
                results.append(_result_row(rec))
                continue
        print(f"\n[{i}/{len(games)}] {task_type_of(g)}  ({datetime.now():%H:%M})")
        rec = run_episode(g, args, task_path)
        print(f"  -> {rec['final_status']} in {rec['total_steps']} steps, {rec['wall_time_s']}s")
        results.append(_result_row(rec))
        n_ok = sum(r["final_status"] == "success" for r in results)
        print(f"  so far: {n_ok}/{len(results)} succeeded")

    n_ok = sum(r["final_status"] == "success" for r in results)
    summary = {"n_tasks": len(results), "n_success": n_ok,
               "success_rate": round(n_ok / len(results), 3) if results else None,
               "tasks": results}
    _save(summary, os.path.join(out_dir, "summary.json"))
    print(f"\nDone: {n_ok}/{len(results)} succeeded. Results in {out_dir}/")


def _result_row(rec):
    return {k: rec.get(k) for k in ("task_id", "task_type", "final_status", "total_steps",
                                     "n_invalid_actions", "n_missing_thinking",
                                     "total_output_tokens", "wall_time_s")}


def _write_config(args, games, config_path):
    model_info = ollama("/api/show", {"model": args.model})
    _save({
        "args": vars(args),
        "system_prompt": SYSTEM_PROMPT,
        "model_details": model_info.get("details"),
        "model_parameters": model_info.get("parameters"),
        "games": games,
        "textworld_version": textworld.__version__,
        "python": platform.python_version(),
        "started": datetime.now().isoformat(timespec="seconds"),
    }, config_path)


if __name__ == "__main__":
    main()
