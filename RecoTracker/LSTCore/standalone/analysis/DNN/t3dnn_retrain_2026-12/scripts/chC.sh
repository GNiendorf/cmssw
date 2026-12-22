#!/bin/bash
# chC.sh: builds of the three T5 test arms and of the T4 sample build, T4 samples, LST checks of the T5 arms, T4 training (two seeds) and working points
source $LANE/scripts/lock.sh; S=$L/scripts
take "T5 / T4 retraining: builds"; $S/build.sh t4off:-mCd:8 t5a:-mC:8 t5b:-mC:8 t5c:-mC:8; $S/cpbin.sh t4off:t4off t5a:t5a t5b:t5b t5c:t5c; give
( source $S/pyenv.sh 2>/dev/null; cat $L/cfg/{t5a,t5b,t5c}.txt > $L/cfg/t5abc.txt; $S/gen.sh 7 $L/cfg/t5abc.txt; for a in t5a t5b t5c; do python3 $S/tc.py $a > $L/ana/tc_$a.txt 2>$L/logs/tc_$a.err & done; wait; P "LST checks of the T5 arms done (ana/tc_t5a,b,c.txt)" ) &
$S/gen.sh 9 $L/cfg/t4off.txt
$S/tr45.sh T4 t45 t4s42 0 t4off --no-tier --seed 42 & sleep 3; $S/tr45.sh T4 t45 t4s43 1 t4off --no-tier --seed 43 & wait
$S/wp45.sh T4 t45 t4s42 t4off fakes1.0 & $S/wp45.sh T4 t45 t4s43 t4off fakes1.0 & wait; echo CHC DONE
