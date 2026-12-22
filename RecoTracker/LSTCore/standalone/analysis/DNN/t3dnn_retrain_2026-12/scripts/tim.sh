#!/bin/bash
# tim.sh: EXCLUSIVE. LST stage times: base (tb), candidate (tc), candidate with the 0.8 x fakes table (t8), v1 with a pull < 10 cut in front of the network (tf), v1 (t1). L40 with 1 and 8 streams, CPU with 32 streams, 3 interleaved rounds.
source $LANE/scripts/lock.sh
xtake "LST stage timing of the T3 network, ~30 min"; mkdir -p $L/tim; P "timing: lock taken"
( source $L/scripts/env.sh tool >/dev/null 2>&1; export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=0; LP=$LD_LIBRARY_PATH
r() { local b=$1 be=$2 s=$3 n=$4 k=$5 smp=$6; export LD_LIBRARY_PATH=$L/bin/$b:$LP; local f=$L/tim/${smp}_${be}_s${s}_${b}_$k.log; echo "load $(cut -d' ' -f1 /proc/loadavg) L40 $(nvidia-smi -i 0 --query-gpu=utilization.gpu --format=csv,noheader)" > $f; timeout 600 $L/bin/$b/lst_$be -i $smp -n $n -s $s -v 1 -w 0 >> $f 2>&1; echo "$(date +%T) $f rc=$?" >> $L/tim/round.log; }
for k in 1 2 3; do for b in tb tc t8 t1 tf; do r $b cuda 1 175 $k PU200; done; for b in t8 tc tb; do r $b cuda 8 175 $k PU200; done; for b in tf t1 t8 tc tb; do r $b cpu 32 175 $k PU200; done; done )
xgive; P "timing: lock released"
