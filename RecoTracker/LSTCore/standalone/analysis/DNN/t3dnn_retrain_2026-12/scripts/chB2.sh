#!/bin/bash
# chB2.sh: T5 training (two seeds), then the working points once the 30 reference chunks of master exist
source $LANE/scripts/lock.sh; S=$L/scripts
$S/tr45.sh T5 t45 t5s42 0 t5off --seed 42 & sleep 3; $S/tr45.sh T5 t45 t5s43 0 t5off --seed 43 & wait
until [ $(ls $L/samples/ref/*/*.done | wc -l) -ge 30 ]; do sleep 5; done
$S/wp45.sh T5 t45 t5s42 t5off fakes1.0 & $S/wp45.sh T5 t45 t5s43 t5off fakes1.0 & wait; echo CHB DONE
