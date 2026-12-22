#!/bin/bash
# run_hlt.sh: standalone LST inputs (trackingNtuple, geometry D121, PU200) from the RAW files of cfg/ev_{ttbar,qcd}.txt, which are not in the
# held-out HLT set. Out: samples/hlt/{ttbar,qcd}.
source $LANE/scripts/lock.sh
A=$AREA
for s in ttbar qcd; do
  take "HLT ntuples $s (2 x 16 threads, no timing)"
  P "HLT ntuples $s start"
  NJOBS=2 NOHARVEST=1 bash $HARNESS/run_val.sh $A $L/cfg/nt_append.py $L/cfg/ev_$s.txt $L/samples/hlt/$s > $L/logs/hlt_$s.out 2>&1
  give
  P "HLT ntuples $s done: $(tail -1 $L/samples/hlt/$s/run_val.log)"
done
