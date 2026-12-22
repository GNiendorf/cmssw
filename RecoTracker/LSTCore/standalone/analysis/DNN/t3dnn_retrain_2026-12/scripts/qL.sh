#!/bin/bash
# qL.sh (through one.sh) <queue file> <dev> <n parallel>: training queue; a line = "<tag> <trn.py args>"; waits for free GPU memory (>= 19 GB) before each start.
N=$LANE; source $N/scripts/pyenv.sh; export CUBLAS_WORKSPACE_CONFIG=:4096:8
LAB="--lab pu=$N/samples/sub/rv[2567]000/c*.npz --lab jet=$N/samples/sub/jet/c*.npz --lab gun=$N/samples/sub/gun5/c*.npz --share jet=0.25 --share gun=0.02 --flat gun"
while read -r tag args; do [ -z "$tag" ] && continue; [ -s $N/models/$tag.pt ] && continue
  while [ $(jobs -rp | wc -l) -ge $3 ]; do sleep 3; done
  while [ $(nvidia-smi -i $2 --query-gpu=memory.free --format=csv,noheader,nounits) -lt ${MINFREE:-19000} ]; do sleep 5; done
  case "$args" in *--lab*) l=;; *) l=$LAB;; esac
  $N/scripts/one.sh $tag $2 $l $args < /dev/null &
  sleep 100
done < $1; wait; echo "$(TZ=America/New_York date '+%-I:%M %p') trainings done: $1" >> $N/PROGRESS.txt
