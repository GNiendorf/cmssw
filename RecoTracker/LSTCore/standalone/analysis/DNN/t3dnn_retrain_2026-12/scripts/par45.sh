#!/bin/bash
# par45.sh: final branch with debug branches on CPU and CUDA (L4), 20 events of the training file; C++ against python for the T3, T5 and T4 networks
source $LANE/scripts/lock.sh; S=$L/scripts; take "parity of the three networks: build and runs"
$S/build.sh par:-mCGd:28; $S/cpbin.sh par:par
RV=$RELVAL/event_2000.root; A="-i $RV -n 1000 -p 0.8 -v 0 -w 1 --t3 --t3dnn --t5 --t5dnn --t4 --t4dnn --nsplit_jobs 50 --job_index 0"; mkdir -p $L/samples/par; rm -f $L/samples/par/*
$S/run_sa.sh par $L/samples/par/cpu.root $L/logs/par45_cpu.log - $A -s 4 &
( source $S/env.sh tool >/dev/null 2>&1; export LD_LIBRARY_PATH=$L/bin/par:$LD_LIBRARY_PATH CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1; timeout 1200 $L/bin/par/lst_cuda $A -s 1 -o $L/samples/par/cuda.root > $L/logs/par45_cuda.log 2>&1; echo "cuda rc=$?" ) &
wait
( source $S/pyenv.sh 2>/dev/null; D=$L/wt/t45/RecoTracker/LSTCore/standalone/analysis/DNN
for b in cpu cuda; do for x in T3:official/models/t3dnn_s42.pt:t3off T5:official45/models/t5dnn_t5s42.pt:t5off T4:official45/models/t4dnn_t4s43.pt:t4off; do IFS=: read o m s <<< $x; echo "== $o $b"; python3 $D/parity_${o}_DNN.py --model $L/$m --train-file $L/samples/$s/pu/chunk_0.root --cand-file $L/samples/par/$b.root 2>&1 | grep -v "Warn\|log10\|T[345]s, " | tail -4; done; done ) > $L/ana/par45.txt
give; P "parity of the three networks done (ana/par45.txt)"
