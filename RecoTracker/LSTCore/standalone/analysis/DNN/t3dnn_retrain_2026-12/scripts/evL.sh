#!/bin/bash
# evL.sh <out name> <gpu> <scores> <nets...>: leftover comparison (left.py)
N=$LANE; source $N/scripts/lock.sh; source $N/scripts/pyenv.sh 2>/dev/null; export CUBLAS_WORKSPACE_CONFIG=:4096:8
o=$1; g=$2; s=$3; shift 3; take "evaluation $o on GPU $g"; NO1=1 DEV=cuda:$g SCORES=$s timeout 1800 python3 -u $N/scripts/left.py t "$@" > $N/ana/$o.txt 2>$N/logs/$o.err || P "evaluation $o FAILED"; give; P "evaluation $o done"
