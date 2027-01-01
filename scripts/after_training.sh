#!/bin/bash
# Wait for the critic-training chain to finish (it needs the GPU), then start B0 on valid_unseen-60
# (games 1-20 are the pilot runs, copied in and skipped by --resume) and its label watcher.
cd "$(dirname "$0")/.."
while pgrep -f train_critics.sh >/dev/null; do sleep 300; done
echo "training chain ended $(date); starting B0 valid_unseen-60" >> runs/valid-unseen-60.log
( nohup caffeinate -ims scripts/label_until.sh runs/valid-unseen-60 060 >/dev/null 2>&1 < /dev/null & )
exec caffeinate -ims .venv/bin/python -u src/agent/run_alfworld.py --split valid_unseen --n-tasks 60 --seed 0 --sample-seed 0 --out runs/valid-unseen-60 --resume >> runs/valid-unseen-60.log 2>&1 < /dev/null
