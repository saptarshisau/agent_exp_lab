#!/bin/bash
# Train P1, then play 20 valid_seen games with P1 and the untrained 0.6B. Safe to rerun: finished parts are skipped.
cd "$(dirname "$0")/.."
PY=.venv-train/bin/python; D=runs/players/p1-s0; URL=http://127.0.0.1:8766
echo "== start $(date)"
if [ ! -f $D/best.json ]; then
  rm -rf $D
  $PY -m mlx_lm lora -c configs/lora-p1.yaml --data runs/sft-agent/p1 --seed 0 --adapter-path $D > $D.train.log 2>&1 || { echo "train failed"; exit 1; }
  $PY src/player/pick_checkpoint.py $D $D.train.log || exit 1
fi
play() {  # name, then server options
  NAME=$1; shift
  echo "== play $NAME $(date)"
  $PY -u src/agent/player_server.py "$@" > runs/players/server-$NAME.log 2>&1 & SRV=$!
  for i in $(seq 60); do curl -s $URL >/dev/null && break; sleep 2; done
  kill -0 $SRV 2>/dev/null || { echo "server failed"; exit 1; }
  ALFWORLD_MODEL_URL=$URL .venv/bin/python -u src/agent/run_alfworld.py --model $NAME --split valid_seen --n-tasks 20 --out runs/player-$NAME-vs20 --resume || { kill $SRV; echo "play failed"; exit 1; }
  kill $SRV; wait $SRV 2>/dev/null
}
play p1-s0 --adapters $D --no-think
play base-nothink --no-think
play base-think
echo "== all done $(date)"
