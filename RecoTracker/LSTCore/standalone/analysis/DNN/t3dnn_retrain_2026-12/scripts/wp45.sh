#!/bin/bash
# wp45.sh <T5|T4> <worktree> <tag> <samples dir> <export key>: committed working point script with the reference run of master
source $LANE/scripts/lock.sh; source $L/scripts/pyenv.sh 2>/dev/null
o=$1 w=$2 t=$3 S=$L/samples/$4 k=$5; take "working points $t"; C=$L/wt/$w/RecoTracker/LSTCore
python3 -u $C/standalone/analysis/DNN/wp_${o}_DNN.py --model $L/official45/models/$(echo $o | tr T t)dnn_$t.pt --out $L/official45/wp/$t.json --md $L/official45/wp/$t.md --export $k --ref-run pu="$L/samples/ref/pu/chunk_*.root" --ref-run jet="$L/samples/ref/jet/chunk_*.root" > $L/official45/logs/wp_$t.log 2>&1; rc=$?
give; P "working points $t rc=$rc"
