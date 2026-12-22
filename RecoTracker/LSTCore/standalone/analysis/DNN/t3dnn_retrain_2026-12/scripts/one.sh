#!/bin/bash
# one.sh <tag> <gpu> <trainer args>: one training.
N=$LANE; source $N/scripts/lock.sh; source $N/scripts/pyenv.sh 2>/dev/null; export CUBLAS_WORKSPACE_CONFIG=:4096:8
t=$1; g=$2; shift 2; take "training $t on GPU $g"
timeout 2400 python3 $N/scripts/trn2.py "$@" --tag $t --dev cuda:$g > $N/logs/trn/$t.log 2>&1 || P "training $t FAILED"
give
