#!/bin/bash
# Train and score every critic, one at a time (EXPERIMENT_PLAN §3-4). Safe to rerun: finished parts are skipped,
# an unfinished training run restarts from scratch.
cd "$(dirname "$0")/.."
PY=.venv-train/bin/python
echo "== start $(date)"
[ -f runs/critics/b2/scores/valid-seen-60.summary.json ] || $PY -u src/critic/score_critic.py b2
for SEED in 0 1; do
  for C in c1 c2 b4; do
    D=runs/critics/$C-s$SEED
    if [ ! -f $D/adapters.safetensors ]; then
      echo "== train $C seed $SEED $(date)"
      rm -rf $D
      $PY -m mlx_lm lora -c configs/lora-critics.yaml --data runs/sft/$C --seed $SEED --adapter-path $D || { echo "train failed"; exit 1; }
    fi
    if ! grep -q _best $D/scores/valid-seen-60.summary.json 2>/dev/null; then
      echo "== score $C seed $SEED $(date)"
      $PY -u src/critic/score_critic.py $C --adapters $D || { echo "score failed"; exit 1; }
    fi
  done
done
echo "== all done $(date)"
