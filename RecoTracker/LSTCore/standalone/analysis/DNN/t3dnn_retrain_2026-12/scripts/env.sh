# env.sh <wt name>: environment of the IB area A_MASTER (CMSSW_20_1_X_2026-12-15-2300, el9_amd64_gcc14)
# + the standalone of worktree wt/<name>. Source it.
L=$LANE
cd $AREA && source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1 && export SCRAM_ARCH=el9_amd64_gcc14 && eval $(scramv1 runtime -sh)
export TMPDIR=$L/tmp PYTHONDONTWRITEBYTECODE=1
cd $L/wt/$1/RecoTracker/LSTCore/standalone && source setup.sh >/dev/null 2>&1
