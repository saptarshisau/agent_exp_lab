"""Correction examples: teach the 0.6B player to change its action when a checker objects (D-016).

  prompt = what the agent saw + the note run_live.py adds after an alarm (wrong action + feedback)
  target = a correct action. The player never sees or writes the error tags.

Wrong actions, train-split games only, and only where the B1 rules (visible information only) raise the alarm:
  real       the 4B's own mistakes, in won and lost games. Target: the action the rules suggest, else the
             planner's next action if it needs nothing hidden, else a place not visited yet ("explore").
  synthetic  at a good step of a won game, another action that the rules would flag. Target: the 4B's good action.
Loops keep at most 3 random steps per repeated action per game; every type is capped at --cap.

Output: runs/sft-agent/corrections/train.jsonl, runs/sft-agent/p1-fb/ = P1's good moves + corrections, and
runs/sft-agent/p1-ctrl/ = the same examples and answers without the notes (control for "just more data", D-018).
Usage:  .venv-train/bin/python src/player/make_correction_sft.py
"""

import argparse
import glob
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

from transformers import AutoTokenizer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
from critic.build_pairs import feedback as template
from player.make_agent_sft import messages
from critic.rule_critic import check


def note(prompt, action, fb, suggested):
    """Same text as run_live.with_feedback (that module needs textworld, absent here; checked in main)."""
    sug = f" Suggested action: {suggested}." if suggested else ""
    return prompt[: prompt.rindex("Your action:")] + (
        f"You proposed: '{action}'. A checker flagged it before it was executed: {fb}{sug}\n"
        "Choose your action again.\n\nYour action:")


def alarm(lab, hist, admissible, action):
    """(type, feedback, suggested action) exactly as B1 gives it in the live runs, or None."""
    e, hint = check(lab["task_type"], lab["targets"], hist, admissible, action)
    if not e:
        return None
    sug = hint if e in ("E4", "E5") else None
    fb = template({"action": action, "label": e, "planner_next": sug,
                   "reason": f"same result {hint + 1} times" if e == "E1" else ""}, lab)
    return e, fb, sug


def explore(hist, admissible, rng):
    """Open the closed place we stand at, else go somewhere not visited yet. None if everything was visited."""
    tried = {a for a, _ in hist}
    opens = [a for a in admissible if a.startswith("open ") and a not in tried]
    if opens:
        return opens[0]
    new = [a for a in admissible if a.startswith("go to ") and a not in tried]
    return rng.choice(new) if new else None


def candidates(run, rng):
    for f in sorted(glob.glob(f"runs/{run}/task_*.json")):
        name = os.path.basename(f)
        rec, lab = json.load(open(f)), json.load(open(f"runs/labels/{run}/{name}"))
        labels = {s["step"]: s for s in lab["steps"]}
        hist = []
        for s in rec["steps"]:
            a, adm, ls = s.get("action") or "", s["admissible_actions"], labels.get(s["step"])
            base = {"game": name[5:8], "step": s["step"], "prompt": s["prompt"], "task_type": rec["task_type"]}
            if ls and a:
                hit = alarm(lab, hist, adm, a)
                if hit and ls["label"] not in ("OK", "R"):
                    e, fb, sug = hit
                    if sug:
                        good, how = sug, "suggested"
                    elif ls["planner_next"] in adm and not ls["planner_next_uses_hidden_info"]:
                        good, how = ls["planner_next"], "planner"
                    else:
                        good, how = explore(hist, adm, rng), "explore"
                    if not good or good == a or alarm(lab, hist, adm, good):
                        yield dict(base, type=e, source="real", how="unusable", wrong=a)
                    else:
                        yield dict(base, type=e, source="real", how=how, wrong=a, fb=fb, sug=sug, good=good)
                elif ls["label"] == "OK" and not hit and rec["final_status"] == "success":
                    here = [h[0][6:] for h in hist if h[1].startswith("You arrive at ")]
                    alts = [b for b in adm if b != a] + ([f"go to {here[-1]}"] if here and f"go to {here[-1]}" not in adm else [])
                    by = defaultdict(list)
                    for b in alts:
                        if h := alarm(lab, hist, adm, b):
                            by[h[0]].append((b, h))
                    for e, xs in by.items():
                        b, (_, fb, sug) = rng.choice(xs)
                        if sug and sug != a:
                            continue                         # the note would suggest something other than the target
                        yield dict(base, type=e, source="synthetic", how="4B's action", wrong=b, fb=fb, sug=sug, good=a)
            hist.append((a, s.get("environment_response") or ""))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cap", type=int, default=400, help="most examples per error type; real mistakes first")
    p.add_argument("--max-tokens", type=int, default=2304)
    args = p.parse_args()
    rng = random.Random(0)
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B", local_files_only=True)

    # The note must be the one the live runner writes.
    n = 0
    for f in glob.glob("runs/live-b1-player-p1-s0-vs20/task_*.json"):
        for s in json.load(open(f))["steps"]:
            if "retry_prompt" in s:
                c = s["critic"]
                assert note(s["prompt"], s["rejected"]["action"], c["feedback"], c["suggested_action"]) == s["retry_prompt"]
                n += 1
    print("note text equals the live runner's on", n, "retries")

    rows = list(candidates("train-300", rng))
    stats = {"args": vars(args), "found": dict(Counter(f"{x['source']}/{x['type']}/{x['how']}" for x in rows))}
    rows = [x for x in rows if x["how"] != "unusable"]
    rng.shuffle(rows)
    loops, keep = Counter(), []
    for x in rows:
        if x["type"] == "E1":
            k = (x["game"], x["wrong"])
            loops[k] += 1
            if loops[k] > 3:
                continue
        keep.append(x)
    stats["after_loop_cap"] = dict(Counter(f"{x['source']}/{x['type']}" for x in keep))
    final, plain, long = [], [], Counter()        # plain: the same situations and answers without the note (control)
    for e in ("E1", "E2", "E3", "E4", "E5", "E6"):
        got = 0
        for x in sorted((x for x in keep if x["type"] == e), key=lambda x: x["source"] != "real"):
            if got == args.cap:
                break
            ex = messages({"prompt": note(x["prompt"], x["wrong"], x["fb"], x["sug"]), "action": x["good"]}, False)
            if len(tok.apply_chat_template(ex, tokenize=True, return_dict=False)) > args.max_tokens:
                long[e] += 1
                continue
            final.append({"id": f"corr/{x['source']}/{x['type']}/{x['how']}/{x['game']}/{x['step']}", "messages": ex})
            plain.append({"id": "no-note/" + final[-1]["id"],
                          "messages": messages({"prompt": x["prompt"], "action": x["good"]}, False)})
            got += 1
    stats["too_long"] = dict(long)
    stats["final"] = dict(Counter("/".join(x["id"].split("/")[1:4]) for x in final))
    stats["final_per_type"] = dict(Counter(x["id"].split("/")[2] for x in final))
    stats["n_corrections"] = len(final)

    p1 = [json.loads(l) for l in open("runs/sft-agent/p1/train.jsonl")]
    stats["n_good_moves"] = len(p1)
    for d, xs in (("corrections", final), ("p1-fb", p1 + final), ("p1-ctrl", p1 + plain)):
        os.makedirs(f"runs/sft-agent/{d}", exist_ok=True)
        with open(f"runs/sft-agent/{d}/train.jsonl", "w") as fh:
            fh.writelines(json.dumps(x) + "\n" for x in xs)
    # Validation loss covers both skills: P1's good moves + corrections from valid_seen games 21-60
    # (games 1-20 are the ones the player is tested on).
    val, val_plain = [], []
    pool = [x for x in candidates("valid-seen-60", rng) if x["how"] != "unusable" and int(x["game"]) > 20]
    rng.shuffle(pool)
    per = Counter()
    for x in pool:
        ex = messages({"prompt": note(x["prompt"], x["wrong"], x["fb"], x["sug"]), "action": x["good"]}, False)
        if per[x["type"]] < 17 and len(tok.apply_chat_template(ex, tokenize=True, return_dict=False)) <= args.max_tokens:
            per[x["type"]] += 1
            val.append({"id": f"corr-valid/{x['source']}/{x['type']}/{x['how']}/{x['game']}/{x['step']}", "messages": ex})
            val_plain.append({"id": "no-note/" + val[-1]["id"],
                              "messages": messages({"prompt": x["prompt"], "action": x["good"]}, False)})
    stats["valid_corrections"] = dict(per)
    good = open("runs/sft-agent/p1/valid.jsonl").read().splitlines()
    for d, xs in (("p1-fb", val), ("p1-ctrl", val_plain)):
        with open(f"runs/sft-agent/{d}/valid.jsonl", "w") as fh:
            fh.writelines(l + "\n" for l in good + [json.dumps(x) for x in xs])
    json.dump(stats, open("runs/sft-agent/corrections/stats.json", "w"), indent=2)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
