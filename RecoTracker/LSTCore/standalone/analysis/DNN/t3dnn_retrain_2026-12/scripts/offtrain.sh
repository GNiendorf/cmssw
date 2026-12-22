#!/bin/bash
# offtrain.sh <tag> <gpu> <extra args...>: the official recipe (train_T3_DNN.py of wt/train)
source $LANE/scripts/lock.sh; source $L/scripts/pyenv.sh 2>/dev/null; export CUDA_DEVICE_ORDER=PCI_BUS_ID CUBLAS_WORKSPACE_CONFIG=:4096:8
t=$1 g=$2; shift 2; S=$L/samples/t3off; take "official training $t on GPU $g"
python3 -u $L/wt/train/RecoTracker/LSTCore/standalone/analysis/DNN/train_T3_DNN.py --lab pu="$S/pu/chunk_*.root" --lab jet="$S/jet/chunk_*.root" --lab gun="$S/gun/chunk_*.root" --share jet=0.25 --share gun=0.02 --flat gun --ref pu --no-tier --natural-weights --min-true-pt 0.85 --leftover-weight 10 --select loss --epochs 60 --batch 32768 --device cuda:$g --out $L/official/models --tag $t "$@" > $L/official/logs/$t.log 2>&1; rc=$?
give; P "official training $t rc=$rc: $(tail -n 1 $L/official/logs/$t.log | cut -c1-160 | sed 's#/mnt.*/official#official#')"
