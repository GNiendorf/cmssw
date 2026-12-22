# Retraining the T3, T5 and T4 DNNs

Order: T3, T5, T4. Install each new DNN before making the samples of the next one: the T5 and T4 DNNs read the scores
of their two T3s, and T5s take T3s away from T4s. The T5 embedding (`embed_train.ipynb`) also reads the T3 scores. It
was kept, not retrained, when the T3 DNN changed in 2026-12.

## 1. Training samples

Switch off the creation cut of the DNN to be trained, and only that one: in `src/alpaka` replace the statement below by
`(void)inference;`. Never commit this.

| DNN | file: function | statement |
|---|---|---|
| T3 | `Triplet.h`: `runTripletConstraintsAndAlgo` | the two lines `if (!inference)  // T3-building cut`, `return false;` |
| T5 | `Quintuplet.h`: `runQuintupletSelectionOuter` | the two lines `if (!inference)  // T5-building cut`, `return false;` |
| T4 | `Quadruplet.h`: `runQuadrupletDefaultAlgo` | the three lines `if (!inference) {`, `return false;`, `}` |

In `standalone/LST/Makefile`, `CXXFLAGS_CPU`, replace `-Ofast -fno-reciprocal-math` by
`-O3 -ffp-contract=off -fno-fast-math`, also only for the samples. The ntuple takes the T5 and T4 inputs from a second
calculation after the selection. With fast math the two round differently, and the input check of `train_T5_DNN.py`
fails.

Build with the DNN input branches (`-d`) and run all chunks (`--job_index` 0 to `--nsplit_jobs` - 1) of the three
samples:

    lst_make_tracklooper -mCd
    O="-p 0.8 -s 3 -w 1 --t3dnn"    # T5: --t5 --t5dnn, T4: --t4 --t4dnn
    lst_cpu -i event_2000.root -n 1000 --nsplit_jobs 20 --job_index 0 $O -o samples/pu/chunk_0.root
    lst_cpu -i trackingNtuple_jets_1000.root -J -n 500 --nsplit_jobs 10 --job_index 0 $O -o samples/jet/chunk_0.root
    lst_cpu -i cube5_highPt -n 10000 --nsplit_jobs 5 --job_index 0 $O -o samples/gun/chunk_0.root

- pu: first 1000 events of `event_2000.root` of the RelVal ttbar PU200 sample (the directory that `-i PU200RelVal`
  reads)
- jet: first 500 events of `trackingNtuple_jets_1000.root`, high-pT QCD jets without pileup
- gun: all 10000 events of `trackingNtuple_10mu_10k_pt_0p5_50_5cm_cube.root`, ten muons from a 5 cm cube

The other RelVal files (`event_3000.root` and later) are for the evaluation, never train on them. A few events take
the ntuple writer extremely long. In 2026-12 the T3 was trained without pu chunks 2, 10 and 16, the T5 without jet
chunk 8.

## 2. Training

The command in the docstring of `train_T{3,5,4}_DNN.py` is the one of the shipped model. Each script first checks that
the DNN of the current weights header, evaluated on the rebuilt inputs, gives the scores in the ntuples.

## 3. Working point and installation

`wp_T{3,5,4}_DNN.py --export` writes the weights header and the `kWp` table, `install_T{3,5,4}_WP.py` puts them into
`src/alpaka` and `interface/alpaka/Common.h`, then run clang-format on the weights header. The shipped tables let as
many fakes per bin pass as the version before the retrain:

- T3, `--export 1.0`: the reference is the T3 DNN that made the training samples, with the cut in `--common-h`
  (default: this `Common.h`). Make the samples with the T3 DNN that is to be replaced. For the shipped table that was
  the DNN before 2026-12 in code that already writes the new inputs: commit "LST: dcaXY as T3 DNN input, weight of the
  leftover T3s in the training" of the fork branch lst-t3dnn-train.
- T5 and T4, `--export fakes1.0 --ref-run pu=... --ref-run jet=...`: the reference is a run of the commit before the
  retrain of the T3 DNN on the same events. Build it with `lst_make_tracklooper -mCd`, remove no cut, and run the pu
  and jet chunks with `--t5 --t5dnn --t4 --t4dnn`. One reference run serves both.

`T{3,5,4}_DNN_WP_tables.md` are the records of all tables (`--md`). `parity_T{3,5,4}_DNN.py` compares the C++ scores
of the installed DNN with the model in python.
