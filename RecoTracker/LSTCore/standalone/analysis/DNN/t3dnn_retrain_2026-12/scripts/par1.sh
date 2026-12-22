#!/bin/bash
# par1.sh <bin>: 20 RelVal events on the CPU and on the L4 (GPU 1) with the T3 score and input branches
source $LANE/scripts/lock.sh
b=$1; take "parity runs $b"; rm -f $L/samples/id/p_${b}_*
$L/scripts/run_sa.sh $b $L/samples/id/p_${b}_cpu.root $L/logs/p_${b}_cpu.log - -i PU200RelVal -n 20 -s 4 -v 0 --t3dnn &
( source $L/scripts/env.sh tool >/dev/null 2>&1; export LD_LIBRARY_PATH=$L/bin/$b:$LD_LIBRARY_PATH CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1; timeout 900 $L/bin/$b/lst_cuda -i PU200RelVal -n 20 -s 1 -v 0 --t3dnn -o $L/samples/id/p_${b}_cuda.root > $L/logs/p_${b}_cuda.log 2>&1; echo "cuda rc=$?" ) &
wait; give; P "parity runs $b done"
