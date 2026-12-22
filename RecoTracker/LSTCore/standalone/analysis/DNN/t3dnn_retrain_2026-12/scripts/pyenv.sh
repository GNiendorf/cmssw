# pyenv.sh: python for training / working points / parity = CMSSW_17_0_0_pre2 (el9_amd64_gcc13; torch 2.11.0, numpy 1.26.4,
# uproot 5.7.1, awkward 2.9.0), the release the 2026-09 T4 DNN was trained with. Source it.
source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1
cd $PYAREA && export SCRAM_ARCH=el9_amd64_gcc13 && eval $(scramv1 runtime -sh) && cd - >/dev/null
export TMPDIR=$LANE/tmp PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
