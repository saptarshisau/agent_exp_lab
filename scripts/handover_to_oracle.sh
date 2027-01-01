#!/bin/sh
# Wait for train game 76 to finish, stop the train run, start the oracle test. Detached.
cd "$(dirname "$0")/.."
until .venv/bin/python -c "import json,sys; sys.exit(0 if json.load(open('runs/train-300/task_076.json')).get('final_status') in ('success','failure') else 1)" 2>/dev/null; do
  sleep 20
done
echo "$(date '+%F %H:%M') game 76 finished; stopping the train run"
pkill -f run_alfworld
sleep 15
pgrep -f run_alfworld && { echo "train run still alive; not starting the oracle"; exit 1; }
echo "$(date '+%F %H:%M') starting the oracle test"
nohup caffeinate -ims .venv/bin/python -u src/labelling/oracle_critic.py >> runs/oracle.log 2>&1 < /dev/null &
sleep 5
pgrep -fl oracle_critic
