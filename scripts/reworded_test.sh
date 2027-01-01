#!/bin/bash
# Reworded-feedback test for P1-FB (D-017): 20 games x 2 wordings, then the one-step probe. Rerunnable.
cd "$(dirname "$0")/.."
N=p1fb-s0; export ALFWORLD_MODEL_URL=http://127.0.0.1:8766
.venv-train/bin/python -u src/agent/player_server.py --adapters runs/players/$N --no-think > runs/players/server-reworded.log 2>&1 & SRV=$!
for i in $(seq 60); do curl -s $ALFWORLD_MODEL_URL >/dev/null && break; sleep 2; done
kill -0 $SRV 2>/dev/null || { echo "server failed"; exit 1; }
for W in messages all; do
  echo "== games, wording $W $(date)"
  .venv/bin/python -u src/agent/run_live.py b1 --b0 runs/player-$N-vs20 --model $N --wording $W --out runs/live-b1-reworded-$W-$N-vs20 || { kill $SRV; echo "failed"; exit 1; }
done
echo "== probe $(date)"
.venv-train/bin/python -u src/player/probe_feedback.py $N || echo "probe failed"
kill $SRV; echo "== all done $(date)"
