"""Build training files that teach Qwen3-0.6B to PLAY, by copying the 4B agent's good moves (D-015).

Source: steps labelled OK in the train-split games that the 4B won. The prompt is exactly what the 4B saw.
  p1:         prompt -> action                  (every step that fits)
  p2:         prompt -> 4B's thinking + action  (every step that fits; long ones are left out, never cut)
  p1-matched: P1 on exactly P2's steps, so P1 vs P2 can be compared on equal data
valid.jsonl comes from won valid_seen games and is only for the loss printout; players are chosen by playing.

Usage:  .venv-train/bin/python src/player/make_agent_sft.py      # -> runs/sft-agent/{p1,p2,p1-matched}/
"""

import argparse
import glob
import json
import os
import random
from collections import Counter

from transformers import AutoTokenizer

# The runner saved its prompt with the run; importing run_alfworld would need textworld, which .venv-train lacks.
SYSTEM_PROMPT = json.load(open("runs/train-300/run_config.json"))["system_prompt"]


def good_steps(run):
    """(id, task_type, step number, prompt, thinking, action) for OK steps of won games."""
    for f in sorted(glob.glob(f"runs/{run}/task_*.json")):
        name = os.path.basename(f)
        rec = json.load(open(f))
        if rec["final_status"] != "success":
            continue
        labels = {s["step"]: s["label"] for s in json.load(open(f"runs/labels/{run}/{name}"))["steps"]}
        for s in rec["steps"]:
            if labels.get(s["step"]) == "OK":
                yield {"id": f"{run}/{name[:-5]}/{s['step']}", "task_type": rec["task_type"], "step": s["step"],
                       "prompt": s["prompt"], "thinking": (s["raw"]["thinking"] or "").strip(),
                       "action": s["action"]}


def messages(x, think):
    # Written out in full so the text matches what Qwen3 generates with thinking on / off.
    body = f"<think>\n{x['thinking'] if think else ''}\n</think>\n\n{x['action']}"
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": x["prompt"]},
            {"role": "assistant", "content": body}]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--max-tokens", type=int, default=2304, help="same limit as the critics (GPU memory)")
    p.add_argument("--n-valid", type=int, default=200)
    args = p.parse_args()
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B", local_files_only=True)

    def fits(x, think):
        return len(tok.apply_chat_template(messages(x, think), tokenize=True, return_dict=False)) <= args.max_tokens

    stats = {"args": vars(args)}
    for name, run in (("train", "train-300"), ("valid", "valid-seen-60")):
        rows = list(good_steps(run))
        p2 = [x for x in rows if x["thinking"] and fits(x, True)]
        sets = {"p1": [x for x in rows if fits(x, False)], "p2": p2, "p1-matched": p2}
        for k, xs in sets.items():
            stats[f"{k}/{name}"] = {"good_steps": len(rows), "kept": len(xs),
                                    "task_types": dict(Counter(x["task_type"] for x in xs)),
                                    "step>10": sum(x["step"] > 10 for x in xs)}
            if name == "valid":
                xs = random.Random(0).sample(xs, min(args.n_valid, len(xs)))
            os.makedirs(f"runs/sft-agent/{k}", exist_ok=True)
            with open(f"runs/sft-agent/{k}/{name}.jsonl", "w") as fh:
                for x in xs:
                    fh.write(json.dumps({"id": x["id"], "messages": messages(x, k == "p2")}) + "\n")
        stats[f"all_good/{name}"] = {"n": len(rows), "step>10": sum(x["step"] > 10 for x in rows),
                                     "task_types": dict(Counter(x["task_type"] for x in rows))}
    json.dump(stats, open("runs/sft-agent/settings.json", "w"), indent=2)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
