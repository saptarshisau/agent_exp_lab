"""Pick a player checkpoint: lowest validation loss among the saved ones. Writes <adapters>/best.json.

Usage:  python3 src/player/pick_checkpoint.py runs/players/p1-s0 runs/players/p1-s0.train.log
"""
import glob
import json
import os
import re
import sys

folder, log = sys.argv[1:]
text = re.sub(r"\x1b\[[0-9;]*m", "", open(log, errors="replace").read())     # drop terminal colours
loss = {int(i): float(v) for i, v in re.findall(r"^\s*(\d+)\s+val\s+([\d.]+)", text, re.M)}
saved = {int(os.path.basename(f).split("_")[0]): os.path.basename(f) for f in glob.glob(f"{folder}/*_adapters.safetensors")}
both = {i: loss[i] for i in saved if i in loss}
if not both:
    raise SystemExit(f"no checkpoint has a validation loss: saved {sorted(saved)}, losses {loss}")
best = min(both, key=both.get)
json.dump({"file": saved[best], "iter": best, "val_loss": both}, open(f"{folder}/best.json", "w"), indent=2)
print("best", best, both)
