#!/bin/bash
# prep_all.sh: rows (npz) for every sample whose chunks are done; skips existing chunks. An off chunk is used only when its on chunk is done too.
N=$LANE; source $N/scripts/pyenv.sh; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
RV=$RELVAL; G=$GUN; P=$N/scripts/prep_sub.py; X=$N/samples; Z=$N/samples/sub
declare -A T=([rv2000]=$RV/event_2000.root [rv3000]=$RV/event_3000.root [rv5000]=$RV/event_5000.root [rv6000]=$RV/event_6000.root [rv7000]=$RV/event_7000.root [jet]=$JETS/trackingNtuple_jets_1000.root [gun5]=$G/trackingNtuple_10mu_10k_pt_0p5_50_5cm_cube.root [gun50]=$G/trackingNtuple_10mu_10k_pt_0p5_50_50cm_cube.root [d121a_ttbar]=$D121/trackingNtuple_ttbar_PU200_D121_hlt.root [d121a_qcd]=$D121/trackingNtuple_qcd_PU200_D121_hlt.root)
for s in ${@:-rv2000 jet gun5 d121a_ttbar d121a_qcd rv3000 gun50 d121b_ttbar d121b_qcd}; do [ -d $X/$s ] || continue
  case $s in d121b_*) while read i f; do [ -s $X/$s/on_$i.root.done ] && ONLY=$i python3 $P $X/$s $f $Z/$s 1; done < $N/cfg/$s.map;;
  *) for d in $X/$s/off_*.root.done; do i=$(basename $d .root.done); i=${i#off_}; { [ -s $X/$s/on_$i.root.done ] || [[ $s == gun* ]]; } && [ ! -s $Z/$s/c$i.npz ] && { ONLY=$i python3 $P $X/$s ${T[$s]} $Z/$s 1 & }; while [ $(jobs -rp | wc -l) -ge 10 ]; do sleep 1; done; done; wait;; esac; done
