# T3, T5 and T4 DNN retrain, December 2026

Archive of the training of the shipped networks. The recipe is `../README.md` (samples, order T3 -> T5 -> T4, training, working points). This
directory has the models, the exact commands of every sample chunk and the scripts and tables behind the choices.

| network | inputs | shipped model | header and `kWp` table | training log | table key |
|---|---|---|---|---|---|
| T3 | 22 | `models/t3dnn_s42.pt` | `wp/t3dnn_s42_1.0_*` | `logs/s42.log` | 1.0 |
| T5 | 35 | `models/t5dnn_t5s42.pt` | `wp/t5s42_*` | `logs/t5s42.log` | fakes1.0 |
| T4 | 33 | `models/t4dnn_t4s43.pt` | `wp/t4s43_*` | `logs/t4s43.log` | fakes1.0 |

All have 2 x 32 hidden units and 3 outputs. The headers are clang-formatted when they are installed. The other seeds are kept for the spread.
For the T4 the seed matters: `t4s42` stopped at epoch 30 and loses 30-60 cm (`tables/tc_t45a.txt`), `t4s43` and `t4s45` do not (`tables/tc_t45b.txt`,
`tables/tc_t45e.txt`, `tables/t4ev.txt`).

## 1. Code of each step
| step | commit of this branch |
|---|---|
| T3 samples (previous T3 DNN in the header, new inputs already written) and the shipped T3 table | "LST: dcaXY as T3 DNN input, weight of the leftover T3s in the training" |
| T5 and T4 samples (new T3 DNN installed, for the T4 also the new T5 DNN) | "LST: retrained T3 DNN ...", "LST: T5 DNN retrained ..." |
| reference run of the T5 and T4 tables | parent of the first commit of the branch |

These commits have no T3 track candidates yet. With T3 track candidates in the code the ntuple writer must leave them out of `t3_nHitsInTCs`,
because they are selected with the T3 DNN itself (done in the version that has them).

## 2. Samples
`samples_provenance.txt` has the command of every T3 chunk, `cfg/off.txt`, `cfg/t5off.txt`, `cfg/t4off.txt` and `cfg/ref45.txt` those of all four sets.
T3: 17 of the 20 pu chunks, 2, 10 and 16 do not finish (`matchedSimTrkIdxsAndFracs` in trkCore.cc enumerates all combinations of simulated tracks
per hit). T5: jet chunk 8 is missing. T4: complete. No event is shared with the held-out HLT events (`tables/disjoint.txt`).
All were made with the floating point flags of `../README.md`. The T3 and T4 input checks also pass with the default flags, the one of the T5 does not
(jets), because the ntuple takes the T5 inputs from a second calculation.

## 3. Checks
- Inputs rebuilt in python against the scores in the ntuples: first lines of the training logs, all rows within 1e-4.
- C++ against python for the installed networks: `scripts/par45.sh`, `tables/par45_same.txt` (candidate file = training file), T3 alone: `scripts/par1.*`, `par2.py`.
- LST candidates against the previous networks, paired by event: `scripts/tc.py`, `tables/tc_*.txt`. `tc_t45b.txt`: shipped networks without T3 tracks,
  `tc_fin.txt`: with T3 tracks, `tc_v1.txt`: new T3 scores with the old T5 and T4 weights (prompt efficiency drops, so both were retrained).
- T3s left over by the track candidates, gain against fakes per event: `scripts/evL.sh`, `scripts/wpf.py`, `tables/s6.txt`, `tables/wpf_s42.txt`.
- The T5 embedding also reads the T3 scores. It was NOT retrained: `tables/tc_emb.txt` shows the effect of the new scores on it alone.

## 4. How the T3 recipe was chosen (`exploration/*.pt`, options in `cfg/q*.txt`, results in `tables/`)
Names of the input groups there: mdw = MD direction per layer, mdsum = its mean and maximum, mds / mdp = signed / absolute pulls, nmd, nseg, nconn = MDs per
module, segments per MD, T3s per segment, nmd0 = nmd of the first MD only, rz = r-z residual, dca = dcaXY, z0, type = module types.
- `f_*`, `g_*`, `h_*`: class weights, leftover-only training, larger networks, sample shares. `k_ref`: chosen recipe with all inputs; `k_s43` second seed;
  `k_iv` trained on leftovers only (no better, so one network); `k_big` 256 x 4 (no better); `k_nat*` without the leftover weight (worse).
- `d_*`: `k_ref` without one group (`tables/s2.txt`). `m_*`, `a_*`, `b_*`: built up from the MD direction (`tables/s1.txt`, `s4.txt`, `s5.txt`); `b_nmddca` = shipped input set.

## 5. Running the scripts
They are the ones of the original runs. Paths are environment variables, also inside the files of `cfg/`, `logs/` and `wp/`:

| variable | meaning |
|---|---|
| `LANE` | working directory: `scripts/`, `cfg/`, `wt/<name>` (git worktrees), `bin/<name>` (built `lst_cpu` with its library), `samples/`, `models/`, `tmp/` |
| `RELVAL`, `JETS`, `GUN` | directories of `event_2000.root`, `trackingNtuple_jets_1000.root`, `trackingNtuple_10mu_10k_pt_0p5_50_5cm_cube.root` |
| `AREA`, `PYAREA` | CMSSW areas (`src`) for building and running LST, and for python with torch and uproot |
| `D121`, `RAW`, `HARNESS`, `GEOMD121` | evaluation on geometry D121 only: ntuples, RAW files, the script that runs the HLT menu, LST geometry files |

Samples: `gen.sh <njobs> cfg/off.txt`. Training: `offtrain.sh`, `tr45.sh`. Working points: `offwp.sh`, `wp45.sh`. The sample patterns stored in the models are
relative to `LANE`, so `wp_*_DNN.py` runs there with an archived model.
