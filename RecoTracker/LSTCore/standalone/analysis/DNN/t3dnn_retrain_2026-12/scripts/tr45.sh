#!/bin/bash
# tr45.sh <T5|T4> <worktree with the scripts> <tag> <gpu> <samples dir> <extra args...>: committed recipe train_<obj>_DNN.py
source $LANE/scripts/lock.sh; source $L/scripts/pyenv.sh 2>/dev/null; export CUDA_DEVICE_ORDER=PCI_BUS_ID CUBLAS_WORKSPACE_CONFIG=:4096:8
o=$1 w=$2 t=$3 g=$4 S=$L/samples/$5; shift 5; take "training $t on GPU $g"
python3 -u $L/wt/$w/RecoTracker/LSTCore/standalone/analysis/DNN/train_${o}_DNN.py --lab pu="$S/pu/chunk_*.root" --lab jet="$S/jet/chunk_*.root" --lab gun="$S/gun/chunk_*.root" --share jet=0.25 --share gun=0.02 --flat gun --ref pu --device cuda:$g --out $L/official45/models --tag $t "$@" > $L/official45/logs/$t.log 2>&1; rc=$?
give; P "training $t rc=$rc: $(tail -n 1 $L/official45/logs/$t.log | cut -c1-200 | sed 's#/mnt.*/official45#official45#')"
