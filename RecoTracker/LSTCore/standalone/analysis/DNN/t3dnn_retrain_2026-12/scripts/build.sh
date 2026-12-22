#!/bin/bash
# build.sh "<wt>:<flags>:<jobs>" ... : standalone builds of worktrees wt/<wt> in parallel.
source $LANE/scripts/lock.sh
b() { local w=${1%%:*} r=${1#*:}; local fl=${r%%:*} j=${r#*:}
  ( source $L/scripts/env.sh $w; export MAXMAKETHREADS=$j; lst_make_tracklooper $fl > $L/logs/build_$w.log 2>&1
    ml=$(ls -t .make.log.* 2>/dev/null | head -1)
    echo "$(TZ=America/New_York date '+%-I:%M %p') build $w $fl ($(git -C $L/wt/$w rev-parse --short=11 HEAD)): errors $(grep -c 'error:' $ml) warnings $(grep -c 'warning:' $ml) LST-src-warnings $(grep 'warning:' $ml | grep -c 'LSTCore/src\|LSTCore/interface') cpu=$([ -x bin/lst_cpu ] && echo y) cuda=$([ -x bin/lst_cuda ] && echo y)" >> $L/logs/builds.txt ); }
take "standalone builds $*"
for x in "$@"; do b $x & done; wait
give
P "builds done: $(tail -n $# $L/logs/builds.txt | tr '\n' ';')"
