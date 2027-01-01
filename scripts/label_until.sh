#!/bin/bash
# Label finished games of a run every 10 min until task_$2 is labelled.
# Usage: scripts/label_until.sh <run_dir> <last game number>, e.g. scripts/label_until.sh runs/valid-seen-60 060
cd "$(dirname "$0")/.."
RUN=$1; LAST=$2; LAB=runs/labels/$(basename "$RUN")
while [ ! -f "$LAB/task_$LAST.json" ]; do
  pgrep -f label_runs.py >/dev/null || .venv/bin/python -u src/labelling/label_runs.py "$RUN" --skip-existing --workers 4 >> "runs/label-$(basename "$RUN").log" 2>&1 < /dev/null
  [ -f "$LAB/task_$LAST.json" ] || sleep 600
done
echo "labelled up to $LAST at $(date)" >> "runs/label-$(basename "$RUN").log"
