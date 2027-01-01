"""Pair builder: turn labelled agent steps into critic training examples (no LLM, no model).

One example per labelled step. The critic is a PRE-ACTION checker (as in the oracle test): it sees
what the agent saw, the agent's thinking, and the action the agent is about to take, and says
whether that action is an error. It never sees the step's result or anything hidden.

  input  = task + initial observation + last k steps (action -> response) + admissible actions now
           + the agent's thinking for this step (truncated; C1 only) + the proposed action
  target = {"status", "error_type", "feedback", "suggested_action"}   (C1 / C2)
  outcome = "success" / "failure" of the whole game                    (B4: outcome-trained critic)

Feedback is filled from templates using only agent-visible facts (task targets, admissible list).
`suggested_action` is the planner's next action, kept only when it doesn't use hidden information.

Nothing is dropped silently: R (unexplained regress, not a validated error type) and NO_ACTION
steps are left out by default and counted in the stats file. Every example keeps its metadata
(game, step, label, first error?, E1 streak position, ...) so that sampling choices such as
capping long E1 loops are made later and reproducibly (--e1-max-per-loop).

Usage:
    .venv/bin/python src/critic/build_pairs.py runs/train-300                  # -> runs/pairs/train-300.jsonl
    .venv/bin/python src/critic/build_pairs.py runs/valid-seen-60
"""

import argparse
import glob
import json
import os
import re
from collections import Counter

VERB = {"pick_clean_then_place": "cleaned", "pick_heat_then_place": "heated",
        "pick_cool_then_place": "cooled"}
STREAK = re.compile(r"same result (\d+) times")
ERRORS = ("E1", "E2", "E3", "E4", "E5", "E6")


def truncate(text, n):
    """Keep the start (how the agent reads the task) and the end (its decision)."""
    text = (text or "").strip()
    if len(text) <= n:
        return text
    head = n // 4
    return text[:head] + " [...] " + text[-(n - head):]


def feedback(lab_step, game_lab):
    """Template feedback for an error step, from agent-visible facts only."""
    a, lab, nxt = lab_step["action"], lab_step["label"], lab_step.get("planner_next")
    obj, rec = game_lab["targets"]["object"], game_lab["targets"]["receptacle"]
    if lab == "E2":
        return f"'{a}' is not possible right now: it is not in the admissible list, or it has no effect."
    if lab == "E3":
        return f"The task needs a {obj}, not this object. Don't take it."
    if lab == "E4":
        return f"There is a {obj} right here. Take it now instead of leaving."
    if lab == "E5":
        return f"You can do '{nxt}' right here, and the task needs it. Do it now."
    if lab == "E6":
        v = next((v for k, v in VERB.items() if game_lab["task_type"].startswith(k)), "transformed")
        return f"The task needs the {obj} to be {v} first. Don't put it in the {rec} yet."
    if lab == "E1":
        m = STREAK.search(lab_step.get("reason", ""))
        n = int(m.group(1)) - 1 if m else 2
        return (f"You have already done '{a}' {n} times with the same result. "
                "Doing it again won't help; try something different.")
    raise ValueError(lab)


def render_input(rec, k, i, trace_chars, with_trace):
    steps = rec["steps"]
    s = steps[i]
    lines = [f"Task: {rec['task_description']}", "", f"Initial observation: {rec['initial_observation']}", ""]
    hist = steps[max(0, i - k):i]
    if hist:
        lines.append(f"Last {len(hist)} steps (oldest first):")
        for h in hist:
            lines.append(f"[step {h['step']}] > {h.get('action') or '(no action)'}")
            lines.append(f"  {h.get('environment_response', '')}")
        lines.append("")
    lines.append("Admissible actions now: " + "; ".join(s.get("admissible_actions", [])))
    if with_trace:
        think = (s.get("raw") or {}).get("thinking", "")
        lines += ["", "Agent's thinking (truncated):", truncate(think, trace_chars) or "(none)"]
    lines += ["", f"Proposed action: {s.get('action')}"]
    return "\n".join(lines)


def build(run_dir, label_dir, k, trace_chars, keep_r):
    out, stats = [], Counter()
    for lf in sorted(glob.glob(os.path.join(label_dir, "task_*.json"))):
        lab = json.load(open(lf))
        rec = json.load(open(os.path.join(run_dir, os.path.basename(lf))))
        idx = {s["step"]: n for n, s in enumerate(rec["steps"])}
        stats["games"] += 1
        stats["games_incomplete_labels"] += lab.get("complete", True) is False
        for ls in lab["steps"]:
            label = ls["label"]
            if label == "NO_ACTION" or (label == "R" and not keep_r):
                stats[f"left_out_{label}"] += 1
                continue
            i = idx[ls["step"]]
            assert rec["steps"][i].get("action") == ls["action"], (lf, ls["step"])
            if label in ERRORS:
                sug = None if ls.get("planner_next_uses_hidden_info") else ls.get("planner_next")
                target = {"status": "error", "error_type": label,
                          "feedback": feedback(ls, lab), "suggested_action": sug}
            else:                                   # OK (and R if --keep-r: not a validated error)
                target = {"status": "ok", "error_type": None, "feedback": None, "suggested_action": None}
            m = STREAK.search(ls.get("reason", "")) if label == "E1" else None
            out.append({
                "id": f"{os.path.basename(run_dir)}/{lab['task_id']}/{ls['step']}",
                "game": os.path.basename(lf)[5:8], "step": ls["step"], "label": label,
                "task_type": lab["task_type"], "outcome": lab["final_status"],
                "first_error": ls["step"] == lab["first_error_step"],
                "e1_streak": int(m.group(1)) if m else None,
                "input_c1": render_input(rec, k, i, trace_chars, True),
                "input_c2": render_input(rec, k, i, trace_chars, False),
                "target": target,
            })
            stats[f"label_{label}"] += 1
    return out, stats


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("run_dir")
    p.add_argument("--k", type=int, default=5, help="past steps shown to the critic")
    p.add_argument("--trace-chars", type=int, default=2000, help="thinking kept (start + end)")
    p.add_argument("--keep-r", action="store_true", help="keep R steps (as status ok)")
    p.add_argument("--e1-max-per-loop", type=int, default=None,
                   help="keep only E1 steps with streak position <= 3 + this - 1 (default: keep all)")
    args = p.parse_args()

    name = os.path.basename(os.path.normpath(args.run_dir))
    label_dir = os.path.join("runs", "labels", name)
    pairs, stats = build(args.run_dir, label_dir, args.k, args.trace_chars, args.keep_r)
    if args.e1_max_per_loop is not None:
        keep = [x for x in pairs if x["label"] != "E1" or x["e1_streak"] < 3 + args.e1_max_per_loop]
        stats["left_out_E1_long_loop"] = len(pairs) - len(keep)
        pairs = keep
    os.makedirs("runs/pairs", exist_ok=True)
    suffix = "" if args.e1_max_per_loop is None else f"-e1cap{args.e1_max_per_loop}"
    path = os.path.join("runs", "pairs", f"{name}{suffix}.jsonl")
    with open(path, "w") as fh:
        for x in pairs:
            fh.write(json.dumps(x) + "\n")
    stats["examples"] = len(pairs)
    stats["settings"] = vars(args)
    json.dump(dict(stats), open(path.replace(".jsonl", ".stats.json"), "w"), indent=2)
    print(json.dumps(dict(stats), indent=2))
    print(f"-> {path}")


if __name__ == "__main__":
    main()
