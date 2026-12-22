#!/bin/bash
source $LANE/scripts/lock.sh; source $L/scripts/pyenv.sh 2>/dev/null
t=$1 x=$2; take "official working point $t"; python3 -u $L/wt/train/RecoTracker/LSTCore/standalone/analysis/DNN/wp_T3_DNN.py --model $L/official/models/t3dnn_$t.pt --out $L/official/wp/${t}_$x.json --md $L/official/wp/${t}_$x.md --export $x > $L/official/logs/wp_${t}_$x.log 2>&1; rc=$?; give; P "official working point $t $x rc=$rc"
