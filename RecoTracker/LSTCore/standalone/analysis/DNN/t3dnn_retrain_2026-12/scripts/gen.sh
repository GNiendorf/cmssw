#!/bin/bash
# gen.sh <njobs> <spec>: runs run_sa.sh for each spec line "<bin> <out sub path> <env or -> <args...>" with <njobs> in parallel.
source $LANE/scripts/lock.sh
NJ=$1; mapfile -t LN < <(grep -v "^#" $2 | grep . | envsubst); T0=0
for l in "${LN[@]}"; do
  set -- $l; B=$1 O=$2 E=$3; shift 3
  while [ $(jobs -rp | wc -l) -ge $NJ ]; do sleep 2; done
  if [ $(( $(date +%s) - T0 )) -gt 2400 ]; then [ $T0 -gt 0 ] && { wait; give; }; take "standalone T3 samples ($(basename $2 2>/dev/null) $NJ jobs)"; T0=$(date +%s); fi
  G=; case $O in *d121*) G=$GEOMD121;; esac
  GEOM=$G $L/scripts/run_sa.sh $B $L/samples/$O.root $L/logs/gen/$(echo $O | tr / _).log $E "$@" >> $L/logs/gen.txt 2>&1 &
done; wait; give
P "samples done: $2: $(for l in "${LN[@]}"; do set -- $l; [ -s $L/samples/$2.root.done ] && echo ok; done | wc -l) / ${#LN[@]}"
