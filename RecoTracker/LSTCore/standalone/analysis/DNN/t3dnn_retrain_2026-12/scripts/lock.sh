# lock.sh: common header of the scripts. L = working directory (see README.md), P = one line in PROGRESS.txt.
# take / give / xtake / xgive reserved the shared machine for the original runs. Here they do nothing.
L=${LANE:?set LANE to the working directory, see README.md}
et() { TZ=America/New_York date '+%-I:%M:%S %p'; }
P() { echo "$(TZ=America/New_York date '+%-I:%M %p') $*" >> $L/PROGRESS.txt; }
take() { :; }; give() { :; }; xtake() { :; }; xgive() { :; }
export TMPDIR=$L/tmp PYTHONDONTWRITEBYTECODE=1
