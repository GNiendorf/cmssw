#!/bin/bash
# chD.sh: T4-off and master samples on event_3000 (evaluation) and two more T4 seeds
source $LANE/scripts/lock.sh; S=$L/scripts
$S/gen.sh 4 $L/cfg/ev3.txt & sleep 1; $S/tr45.sh T4 t45 t4s44 1 t4off --no-tier --seed 44 & sleep 3; $S/tr45.sh T4 t45 t4s45 1 t4off --no-tier --seed 45 & wait
for s in 44 45; do $S/wp45.sh T4 t45 t4s$s t4off fakes1.0 & done; wait; echo CHD DONE
