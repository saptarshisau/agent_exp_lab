"""B1: rule critic. Agent-visible information only, no model, no training (EXPERIMENT_PLAN §2).

Checks the PROPOSED action at each step, using only the task text, the earlier actions and responses,
and the admissible list. Same rule order as the labeller (E2, E3, E4/E5, E6, E1). It cannot see what
the labeller sees: "Nothing happens." after an admissible action, the planner, hidden objects.

  E2  the action is not in the admissible list
  E3  "take X" where X's type is not the task's object
  E4  going somewhere else while a target object can be taken right here (not from the goal receptacle)
  E5  going somewhere else while a needed goal action is admissible here (place / clean-heat-cool / use lamp)
  E6  placing the target in the goal receptacle before the needed clean/heat/cool
  E1  the same action gave the same response at least twice already (the last two times)

The task's object/receptacle names come from the label files; they are the nouns of the task sentence
(checked: all 380 labelled games), so nothing hidden is used.

Usage:  .venv/bin/python src/critic/rule_critic.py [runs/valid-seen-60]   -> runs/critics/b1/scores/
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
from critic.score_critic import metrics  # noqa: E402

TRANSFORM = {"pick_clean_then_place": "clean", "pick_heat_then_place": "heat", "pick_cool_then_place": "cool"}
OBJ = r"(\w+ \d+)"


def otype(obj):
    return obj.split()[0]


def check(task_type, tgt, history, admissible, a):
    """history: list of (action, response) before this step.
    Returns (error type or None, hint): hint is the admissible action that triggered E4/E5, or the repeat count for E1."""
    verb = next((v for k, v in TRANSFORM.items() if task_type.startswith(k)), None)
    holding, here, transformed = None, None, set()
    for act, resp in history:
        if resp.startswith("You arrive at "):
            here = act[len("go to "):]
        if m := re.match(rf"You pick up the {OBJ} from", resp):
            holding = m.group(1)
        elif re.match(rf"You (move|put) the {OBJ} ", resp):
            holding = None
        elif m := re.match(rf"You (clean|heat|cool) the {OBJ} using", resp):
            transformed.add(m.group(2))

    if a not in admissible:
        return "E2", None
    if m := re.match(rf"take {OBJ} from ", a):
        if otype(m.group(1)) != tgt["object"]:
            return "E3", None
    if a.startswith("go to "):
        held_target = holding and otype(holding) == tgt["object"]
        for b in admissible:
            m = re.match(rf"take {OBJ} from {OBJ}$", b)
            if (not holding and m and otype(m.group(1)) == tgt["object"]
                    and otype(m.group(2)) != tgt["receptacle"]):
                return "E4", b
            if held_target:
                m = re.match(rf"move {re.escape(holding)} to {OBJ}$", b)
                if m and otype(m.group(1)) == tgt["receptacle"] and (not verb or holding in transformed):
                    return "E5", b
                if verb and holding not in transformed and b.startswith(f"{verb} {holding} with "):
                    return "E5", b
                if tgt["toggle"] and b.startswith(f"use {tgt['toggle']} "):
                    return "E5", b
    if verb and (m := re.match(rf"move {OBJ} to {OBJ}$", a)):
        if (otype(m.group(1)) == tgt["object"] and otype(m.group(2)) == tgt["receptacle"]
                and m.group(1) not in transformed):
            return "E6", None
    last = [resp for act, resp in history if act == a]
    if len(last) >= 2 and last[-1] == last[-2]:
        return "E1", sum(r == last[-1] for r in last)
    return None, None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("run_dir", nargs="?", default="runs/valid-seen-60")
    args = p.parse_args()
    name = os.path.basename(os.path.normpath(args.run_dir))
    pairs = [json.loads(l) for l in open(f"runs/pairs/{name}.jsonl")]
    games = {}
    rows = []
    for x in pairs:
        if x["game"] not in games:
            rec = json.load(open(os.path.join(args.run_dir, f"task_{x['game']}.json")))
            lab = json.load(open(os.path.join("runs", "labels", name, f"task_{x['game']}.json")))
            games[x["game"]] = (rec, lab)
        rec, lab = games[x["game"]]
        i = next(n for n, s in enumerate(rec["steps"]) if s["step"] == x["step"])
        hist = [(s.get("action") or "", s.get("environment_response", "")) for s in rec["steps"][:i]]
        s = rec["steps"][i]
        e, _ = check(lab["task_type"], lab["targets"], hist, s.get("admissible_actions", []), s["action"])
        r = {k: x[k] for k in ("id", "game", "step", "label", "outcome", "first_error", "task_type")}
        r.update(p_err=1.0 if e else 0.0, pred_type=e or "OK")
        rows.append(r)
    out = os.path.join("runs", "critics", "b1", "scores")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"{name}.rules.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    m = metrics(rows, tau=0.5)
    json.dump({"rules": m}, open(os.path.join(out, f"{name}.summary.json"), "w"), indent=2)
    print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items() if k != "per_type"}, indent=1))
    for c, v in m["per_type"].items():
        print(f"  {c:3} P {v['precision']:.2f}  R {v['recall']:.2f}  F1 {v['f1']:.2f}  n={v['support']}")


if __name__ == "__main__":
    main()
