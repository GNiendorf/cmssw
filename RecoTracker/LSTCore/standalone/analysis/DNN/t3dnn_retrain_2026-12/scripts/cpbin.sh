#!/bin/bash
# cpbin.sh "<bin>:<worktree>" ...: copies the built lst_cpu / lst_cuda and their libraries to bin/<bin>
N=$LANE
for x in "$@"; do b=${x%%:*} w=${x#*:}; V=$N/wt/$w/RecoTracker/LSTCore/standalone; mkdir -p $N/bin/$b
  for t in cpu cuda; do [ -x $V/bin/lst_$t ] && cp -p $V/bin/lst_$t $N/bin/$b/ && cp -p $(find $V -name liblst_$t.so | head -1) $N/bin/$b/; done; done
