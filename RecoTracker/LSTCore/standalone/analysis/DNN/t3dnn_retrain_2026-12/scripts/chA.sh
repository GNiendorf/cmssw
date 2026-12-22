#!/bin/bash
# chA.sh: builds, T5 training samples (T5 cut off), reference runs of master for the fakes per bin, then the LST checks of the selection and of the embedding
source $LANE/scripts/lock.sh; S=$L/scripts
take "T5 / T4 retraining: builds and samples"
$S/build.sh t5off:-mCd:9 chk:-mCd:9 sel:-mC:7 emb:-mC:7; $S/cpbin.sh t5off:t5off ref:chk sel:sel emb:emb
$S/gen.sh 14 $L/cfg/t5off.txt; $S/gen.sh 14 $L/cfg/ref45.txt; give
cat $L/cfg/sel.txt $L/cfg/emb.txt > $L/cfg/selemb.txt; $S/gen.sh 10 $L/cfg/selemb.txt
source $S/pyenv.sh 2>/dev/null; take "LST checks"; for a in sel emb; do python3 $S/tc.py $a > $L/ana/tc_$a.txt 2>$L/logs/tc_$a.err & done; wait; give; P "LST checks of the selection and the embedding test done (ana/tc_sel.txt, ana/tc_emb.txt)"
