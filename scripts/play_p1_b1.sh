#!/bin/bash
# P1 (tuned 0.6B) with the B1 rules on the 20 valid_seen games. Safe to rerun: finished games are skipped.
cd "$(dirname "$0")/.."
URL=http://127.0.0.1:8766
echo "== start $(date)"
.venv-train/bin/python -u src/agent/player_server.py --adapters runs/players/p1-s0 --no-think > runs/players/server-p1-b1.log 2>&1 & SRV=$!
for i in $(seq 60); do curl -s $URL >/dev/null && break; sleep 2; done
kill -0 $SRV 2>/dev/null || { echo "server failed"; exit 1; }
ALFWORLD_MODEL_URL=$URL .venv/bin/python -u src/agent/run_live.py b1 --b0 runs/player-p1-s0-vs20 --model p1-s0 || echo "play failed"
kill $SRV
echo "== all done $(date)"
