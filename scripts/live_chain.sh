#!/bin/bash
# After B0 on valid_unseen-60 finishes: live B4, then C1, then B1 (D-014; B1 last so it is the one cut if
# hours run out). Rerunnable: run_live.py skips finished games.
cd "$(dirname "$0")/.."
B0=runs/valid-unseen-60
while pgrep -f after_training.sh >/dev/null || pgrep -f "out $B0" >/dev/null; do sleep 300; done
.venv/bin/python -c "
import json,sys; r=json.load(open('$B0/task_060.json')); sys.exit(r['final_status'] not in ('success','failure'))" \
  || { echo "B0 not complete; stopping $(date)"; exit 1; }
serve() {  # start the critic server for $1 and wait until it is ready
  pkill -f critic_server.py; sleep 3
  ( .venv-train/bin/python -u src/critic/critic_server.py $1 --adapters runs/critics/$1-s0 > runs/critic-server-$1.log 2>&1 & )
  for i in $(seq 1 60); do grep -q tau runs/critic-server-$1.log 2>/dev/null && return 0; sleep 5; done
  echo "critic server $1 did not start"; exit 1
}
for C in b4 c1; do
  echo "== live $C $(date)"; serve $C
  .venv/bin/python -u src/agent/run_live.py $C --b0 $B0 || { echo "live $C failed"; exit 1; }
done
pkill -f critic_server.py
echo "== live b1 $(date)"
.venv/bin/python -u src/agent/run_live.py b1 --b0 $B0 || { echo "live b1 failed"; exit 1; }
echo "== live all done $(date)"
