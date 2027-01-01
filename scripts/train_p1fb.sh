#!/bin/bash
# Train P1 with corrections (D-016), then play the 20 valid_seen games alone and with the B1 rules.
# Safe to rerun: finished parts are skipped; unfinished training restarts from scratch.
cd "$(dirname "$0")/.."
PY=.venv-train/bin/python; N=p1fb-s0; D=runs/players/$N; URL=http://127.0.0.1:8766
echo "== start $(date)"
if [ ! -f $D/best.json ]; then
  rm -rf $D
  echo "== train $(date)"
  $PY -m mlx_lm lora -c configs/lora-p1fb.yaml --data runs/sft-agent/p1-fb --seed 0 --adapter-path $D > $D.train.log 2>&1 || { echo "train failed"; exit 1; }
  $PY src/player/pick_checkpoint.py $D $D.train.log || { echo "pick failed"; exit 1; }
fi
$PY -u src/agent/player_server.py --adapters $D --no-think > runs/players/server-$N.log 2>&1 & SRV=$!
for i in $(seq 60); do curl -s $URL >/dev/null && break; sleep 2; done
kill -0 $SRV 2>/dev/null || { echo "server failed"; exit 1; }
export ALFWORLD_MODEL_URL=$URL
echo "== play alone $(date)"
.venv/bin/python -u src/agent/run_alfworld.py --model $N --split valid_seen --n-tasks 20 --out runs/player-$N-vs20 --resume || { kill $SRV; echo "play failed"; exit 1; }
echo "== play with rules $(date)"
.venv/bin/python -u src/agent/run_live.py b1 --b0 runs/player-$N-vs20 --model $N || { kill $SRV; echo "rules play failed"; exit 1; }
kill $SRV
echo "== all done $(date)"
