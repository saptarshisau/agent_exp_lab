"""Turn critic pairs (runs/pairs/*.jsonl) into mlx-lm prompt/completion files, one folder per critic.

  c1: input_c1 (with the agent's thinking) -> typed JSON target
  c2: input_c2 (no thinking)               -> typed JSON target
  b4: input_c1                             -> {"outcome": "failure"/"success"} of the whole game
      (outcome-trained critic, Intervention Paradox style; same input as C1 so only the label differs)

Train = the train-split pairs (default: the E1-capped file); valid = a fixed random subset of the
valid_seen pairs, only for mlx-lm's loss printout. Checkpoints are chosen by src/critic/score_critic.py on
ALL valid_seen pairs, not by this loss.

Usage:  .venv-train/bin/python src/critic/make_sft_data.py      # -> runs/sft/{c1,c2,b4}/{train,valid}.jsonl
"""

import argparse
import json
import os
import random

HEADER_TYPED = (
    "You check one action of a household agent (ALFWorld) BEFORE it is executed. Use only what the agent "
    "could see. Reply with JSON only: \"status\" is \"ok\" or \"error\". If error, \"error_type\" is one of: "
    "E1 repeating an action that already gave the same result (loop); E2 action not possible here; "
    "E3 taking an object of the wrong type; E4 leaving although the target object is right here; "
    "E5 leaving although a needed goal action is possible here; E6 putting the target in place before "
    "cleaning/heating/cooling it. Also give \"feedback\" and \"suggested_action\" (or null)."
)
HEADER_B4 = (
    "You see the state of a household agent (ALFWorld) and the action it is about to take. Predict whether "
    "the agent will fail the whole task. Reply with JSON only: {\"outcome\": \"failure\"} or "
    "{\"outcome\": \"success\"}."
)


def prompt(critic, x):
    if critic == "b4":
        return HEADER_B4 + "\n\n" + x["input_c1"]
    return HEADER_TYPED + "\n\n" + x["input_c1" if critic == "c1" else "input_c2"]


def completion(critic, x):
    if critic == "b4":
        return json.dumps({"outcome": x["outcome"]})
    return json.dumps(x["target"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--train", default="runs/pairs/train-300-e1cap3.jsonl")
    p.add_argument("--valid", default="runs/pairs/valid-seen-60.jsonl")
    p.add_argument("--n-valid", type=int, default=200, help="valid_seen subset for the loss printout")
    args = p.parse_args()

    train = [json.loads(l) for l in open(args.train)]
    valid = [json.loads(l) for l in open(args.valid)]
    valid = random.Random(0).sample(valid, min(args.n_valid, len(valid)))
    for critic in ("c1", "c2", "b4"):
        d = os.path.join("runs", "sft", critic)
        os.makedirs(d, exist_ok=True)
        for name, rows in (("train", train), ("valid", valid)):
            with open(os.path.join(d, f"{name}.jsonl"), "w") as fh:
                for x in rows:
                    fh.write(json.dumps({"id": x["id"], "prompt": prompt(critic, x),
                                         "completion": completion(critic, x)}) + "\n")
        print(critic, len(train), "train /", len(valid), "valid ->", d)
    json.dump(vars(args), open("runs/sft/settings.json", "w"), indent=2)


if __name__ == "__main__":
    main()
