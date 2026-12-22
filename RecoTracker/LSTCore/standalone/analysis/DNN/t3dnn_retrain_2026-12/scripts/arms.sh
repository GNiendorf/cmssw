#!/bin/bash
# arms.sh <worktree>...: builds the arms, runs the LST comparison samples and writes ana/tc_<arm>.txt
source $LANE/scripts/lock.sh; S=$L/scripts; source $S/pyenv.sh 2>/dev/null
take "LST arms $*: builds and checks"; export LANEHELD=1; b=(); c=(); for a in "$@"; do b+=("$a:-mC:7"); c+=("$a:$a"); done
[ -n "$NOBUILD" ] || $S/build.sh "${b[@]}"; $S/cpbin.sh "${c[@]}"; m=$L/cfg/run_$$.txt; for a in "$@"; do cat $L/cfg/$a.txt; done > $m; $S/gen.sh 12 $m
for a in "$@"; do python3 $S/tc.py $a > $L/ana/tc_$a.txt 2>$L/logs/tc_$a.err & done; wait; give; P "LST checks done: $*"
