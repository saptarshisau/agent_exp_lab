"""Results of the fixed final experiment (D-018), computed from the raw game files. Written before any of its games ran.

Main comparisons, on the 60 valid_unseen games only (exact McNemar, Holm-corrected over the three):
  1. P1-FB with rules  vs  P1 with rules          does teaching feedback help?
  2. P1-FB alone       vs  control alone          is it the corrections, not just more data?
  3. P1-FB with rules  vs  P1-FB, no-reason note  does the reason matter?
Everything else printed here is descriptive.

Usage:  python3 src/final/final_report.py      # also writes runs/final/report.json
"""

import glob
import json
import re
from collections import Counter
from math import comb

SPLITS = {"valid_seen": "valid-seen-60", "valid_unseen": "valid-unseen-60"}
SETUPS = ["p1-s0-alone", "p1-s0-b1", "p1fb-s0-alone", "p1fb-s0-b1", "p1fb-s0-noreason", "p1fb-s0-b4", "p1fb-s0-c2",
          "p1fb-s1-alone", "p1fb-s1-b1", "p1ctrl-s0-alone", "p1ctrl-s0-b1"]
FOUR_B = {"4B-alone": "runs/{}", "4B-b4": "runs/live-b4-{}", "4B-b1": "runs/live-b1-{}", "4B-c1": "runs/live-c1-{}"}
MAIN = [("p1fb-s0-b1", "p1-s0-b1"), ("p1fb-s0-alone", "p1ctrl-s0-alone"), ("p1fb-s0-b1", "p1fb-s0-noreason")]


def load(folder):
    return {f[-8:-5]: json.load(open(f)) for f in sorted(glob.glob(f"{folder}/task_*.json"))}


def won(r):
    return r["final_status"] == "success"


def mcnemar(b, c):
    n = b + c
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0


def compare(a, b):
    assert a.keys() == b.keys() and all(a[k]["game_file"] == b[k]["game_file"] for k in a), "different games"
    x = sum(won(a[k]) and not won(b[k]) for k in a)
    y = sum(won(b[k]) and not won(a[k]) for k in a)
    return x, y, mcnemar(x, y)


def summary(runs, alone):
    steps = [s for r in runs.values() for s in r["steps"]]
    alarms = [s for s in steps if (s.get("critic") or {}).get("alarm")]
    out = {"games": len(runs), "won": sum(map(won, runs.values())),
           "won_games_21_60": sum(won(r) for k, r in runs.items() if int(k) > 20),
           "by_type": dict(Counter(r["task_type"].split("_in_")[0] for r in runs.values() if won(r))),
           "steps": len(steps), "invalid": sum(not s.get("action_valid") for s in steps),
           "unfinished": sum(r["final_status"] not in ("success", "failure") for r in runs.values()),
           "replay_mismatch": sum("replay_mismatch" in s and s["replay_mismatch"] == "response" for s in steps),
           "alarms": len(alarms), "repeated": sum(s["rejected"]["action"] == s["action"] for s in alarms),
           "alarm_types": dict(Counter(s["critic"]["error_type"] or "generic" for s in alarms))}
    if alone and alone is not runs and alone.keys() == runs.keys():
        out["rescued"], out["harmed"], _ = compare(runs, alone)
    # Does a suggested action name an object the agent has never seen? (The prompt holds everything it has seen.)
    sug = [s for s in alarms if s["critic"].get("suggested_action")]
    out["suggestions"] = len(sug)
    out["suggestions_naming_unseen"] = sum(
        any(not re.search(rf"\b{re.escape(o)}\b", s["prompt"]) for o in re.findall(r"[a-z]+ \d+", s["critic"]["suggested_action"]))
        for s in sug)
    return out


def main():
    report = {}
    for split, base in SPLITS.items():
        R = {n: load(p.format(base)) for n, p in FOUR_B.items()} | {n: load(f"runs/final/{split}/{n}") for n in SETUPS}
        report[split] = {}
        print(f"\n===== {split}")
        print(f"{'setup':18} won  (21-60) resc harm alarms repeated invalid/steps  hidden-suggestions")
        for n, runs in R.items():
            if not runs:
                continue
            m = summary(runs, R.get(n.rsplit("-", 1)[0] + "-alone"))
            report[split][n] = m
            print(f"{n:18} {m['won']:>2}/{m['games']:<3} {m['won_games_21_60']:>4} {m.get('rescued', '-'):>6} {m.get('harmed', '-'):>4}"
                  f" {m['alarms']:>6} {m['repeated']:>8} {m['invalid']:>7}/{m['steps']:<6}"
                  f" {m['suggestions_naming_unseen']}/{m['suggestions']}"
                  + (f"  UNFINISHED {m['unfinished']}" if m["unfinished"] else "")
                  + (f"  MISMATCH {m['replay_mismatch']}" if m["replay_mismatch"] else ""))
            print(" " * 19 + str(m["by_type"]))
        done = {n for n, r in R.items() if len(r) == 60 and all(x["final_status"] in ("success", "failure") for x in r.values())}
        ready = [(a, b) for a, b in MAIN if {a, b} <= done]
        if split == "valid_unseen" and len(ready) == len(MAIN):
            res = [(a, b, *compare(R[a], R[b])) for a, b in MAIN]
            adj, top = {}, 0.0
            for rank, r in enumerate(sorted(res, key=lambda r: r[4])):       # Holm
                top = max(top, min(1.0, (len(res) - rank) * r[4]))
                adj[r[:2]] = top
            print("\nMain comparisons (won only by first / only by second, p, Holm p)")
            report["main"] = []
            for a, b, x, y, p in res:
                print(f"  {a} vs {b}: {x} / {y}  p={p:.4f}  Holm p={adj[(a, b)]:.4f}")
                report["main"].append({"a": a, "b": b, "only_a": x, "only_b": y, "p": p, "holm_p": adj[(a, b)]})
    json.dump(report, open("runs/final/report.json", "w"), indent=2)


if __name__ == "__main__":
    main()
