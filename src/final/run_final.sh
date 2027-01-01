#!/bin/bash
# The fixed final experiment for the 0.6B player (D-018): train two players, then play 60 seen + 60 unseen games.
# Safe to rerun: finished trainings and games are skipped; an unfinished training restarts from zero.
# Start:  ( nohup caffeinate -ims src/final/run_final.sh >> runs/final/final.log 2>&1 < /dev/null & )
cd "$(dirname "$0")/../.."
PY=.venv-train/bin/python; ENV=.venv/bin/python
export ALFWORLD_MODEL_URL=http://127.0.0.1:8766
CRITIC_URL=http://127.0.0.1:8765
PLAYER=""; CRITIC=""
trap 'kill $PLAYER $CRITIC 2>/dev/null' EXIT
die() { echo "== FAILED: $1 $(date)"; exit 1; }

train() {  # player, data folder, seed
  D=runs/players/$1
  [ -f $D/best.json ] && return
  until pmset -g batt | grep -q "AC Power"; do  # on battery it could die midway and lose everything
    [ -z "$W" ] && echo "== waiting for the charger $(date)"; W=1; sleep 30
  done
  echo "== train $1 $(date)"
  rm -rf $D
  $PY -m mlx_lm lora -c configs/lora-p1fb.yaml --data runs/sft-agent/$2 --seed $3 --adapter-path $D > $D.train.log 2>&1 || die "train $1"
  $PY src/player/pick_checkpoint.py $D $D.train.log || die "pick $1"
}

wait_for() {  # url, pid
  for i in $(seq 90); do curl -s $1 > /dev/null && break; sleep 2; done
  kill -0 $2 2>/dev/null || die "server at $1"
}

player() {  # start this player's server
  [ -n "$PLAYER" ] && { kill $PLAYER; wait $PLAYER 2>/dev/null; }
  $PY -u src/agent/player_server.py --adapters runs/players/$1 --no-think > runs/final/server-$1.log 2>&1 & PLAYER=$!
  wait_for $ALFWORLD_MODEL_URL $PLAYER
}

alone() {  # player, split
  echo "== $2 $1 alone $(date)"
  $ENV -u src/agent/run_alfworld.py --model $1 --split $2 --n-tasks 60 --out runs/final/$2/$1-alone --resume || die "$2 $1 alone"
}

checked() {  # player, split, name, critic, extra options
  P=$1; S=$2; N=$3; C=$4; shift 4
  echo "== $S $P $N $(date)"
  $ENV -u src/agent/run_live.py $C --b0 runs/final/$S/$P-alone --model $P --out runs/final/$S/$P-$N "$@" || die "$S $P $N"
}

critic() {  # player, split, critic: play with a trained critic
  $PY -u src/critic/critic_server.py $3 --adapters runs/critics/$3-s0 > runs/final/server-$3.log 2>&1 & CRITIC=$!
  wait_for $CRITIC_URL $CRITIC
  checked $1 $2 $3 $3
  kill $CRITIC; wait $CRITIC 2>/dev/null; CRITIC=""
}

mkdir -p runs/final
echo "== start $(date)"
train p1ctrl-s0 p1-ctrl 0
train p1fb-s1 p1-fb 1
for S in valid_seen valid_unseen; do
  for P in p1-s0 p1fb-s0 p1fb-s1 p1ctrl-s0; do
    player $P
    alone $P $S
    checked $P $S b1 b1
    if [ $P = p1fb-s0 ]; then
      checked $P $S noreason b1 --wording noreason
      critic $P $S b4
      critic $P $S c2
    fi
  done
done
echo "== all done $(date)"
