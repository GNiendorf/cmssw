#!/bin/bash
# run_sa.sh <bin> <out.root> <log> <env assignments, comma separated or -> <lst_cpu args...>: one standalone run of bin/<bin>/lst_cpu with a stall watchdog (900 s).
L=$LANE
BN=$1 OUT=$2 LOG=$3 EV=$4; shift 4; B=$L/bin/$BN
case "$OUT" in $L/*.root) ;; *) echo "bad out $OUT"; exit 2;; esac
[ -s $OUT.done ] && { echo "SKIP $OUT"; exit 0; }
mkdir -p $(dirname $OUT) $(dirname $LOG); rm -f $OUT
( source $L/scripts/env.sh tool >/dev/null 2>&1; export LD_LIBRARY_PATH=$B:$LD_LIBRARY_PATH CUDA_VISIBLE_DEVICES=; unset LST_MODULE_MAP
  [ "$EV" != - ] && export $(echo $EV | tr ',' ' ')
  [ -n "$GEOM" ] && export CMSSW_SEARCH_PATH=$GEOM:$CMSSW_SEARCH_PATH
  exec $B/lst_cpu "$@" -o $OUT ) > $LOG 2>&1 &
pid=$!; last=$(date +%s); prev=
while kill -0 $pid 2>/dev/null; do
  sleep 5; sz=$(( $(stat -c %s $LOG 2>/dev/null || echo 0) + $(stat -c %s $OUT 2>/dev/null || echo 0) ))
  [ "$sz" != "$prev" ] && { prev=$sz; last=$(date +%s); }
  [ $(( $(date +%s) - last )) -gt 900 ] && { echo "STALL $OUT -> kill $pid"; kill -9 $pid; break; }
done
wait $pid; rc=$?
[ $rc -eq 0 ] && [ -s $OUT ] && { echo "bin=$BN md5=$(md5sum $B/lst_cpu | cut -c1-12)/$(md5sum $B/liblst_cpu.so | cut -c1-12) env=$EV geom=$GEOM args=\"$*\"" > $OUT.done; echo "OK $OUT"; exit 0; }
echo "FAIL $OUT rc=$rc"; rm -f $OUT; exit 1
