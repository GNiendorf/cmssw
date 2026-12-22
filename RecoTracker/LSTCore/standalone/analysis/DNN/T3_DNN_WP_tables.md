# T3 DNN working points

Model: `t3dnn_s42.pt (fork branch lst-t3dnn-train: analysis/DNN/t3dnn_retrain_2026-12/models); shipped table: 1.0`

Cut: pass = P(prompt) + P(displaced) > kWp[pt][eta]; a table with fake fraction x keeps x times the fakes of the previous T3 DNN (its scores and cut) per bin. The fake column uses the standard 75% matching (t3_isFake). Held-out = val+test events of the training split (PU200 ttbar = pu, jets = jet), un-selected T3 population (DNN cut off).

Bins: pt bin 0 = pt < 5 GeV, 1 = pt > 5 GeV; eta bins of 0.25 in |eta| of the first anchor hit (last open).

## Held-out kept fractions (kept/total)

### pu

| rule | fake | prompt | disp1-5 | disp5-25 | disp25-1e+09 |
|---|---|---|---|---|---|
| current | 0.4844 | 0.9977 | 0.9972 | 0.9943 | 0.9733 |
| new_1.0 | 0.4844 | 0.9991 | 0.9992 | 0.9987 | 0.9960 |
| new_0.9 | 0.4360 | 0.9989 | 0.9990 | 0.9983 | 0.9948 |
| new_0.8 | 0.3875 | 0.9986 | 0.9987 | 0.9978 | 0.9934 |
| new_0.7 | 0.3391 | 0.9982 | 0.9983 | 0.9970 | 0.9917 |

### jet

| rule | fake | prompt | disp1-5 | disp5-25 | disp25-1e+09 |
|---|---|---|---|---|---|
| current | 0.6996 | 0.9932 | 0.9872 | 0.9839 | 0.9703 |
| new_1.0 | 0.5667 | 0.9957 | 0.9900 | 0.9926 | 0.9835 |
| new_0.9 | 0.5029 | 0.9944 | 0.9884 | 0.9907 | 0.9790 |
| new_0.8 | 0.4384 | 0.9931 | 0.9872 | 0.9887 | 0.9744 |
| new_0.7 | 0.3747 | 0.9915 | 0.9851 | 0.9859 | 0.9686 |

## Tables

### 1.0

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {1.07e-04f, 1.00e-04f, 1.43e-04f, 2.68e-04f, 4.14e-04f, 3.61e-04f, 1.64e-04f, 1.38e-04f, 1.24e-04f, 8.39e-05f},
    {3.57e-04f, 3.22e-04f, 1.11e-03f, 1.13e-03f, 1.77e-03f, 2.49e-03f, 9.36e-03f, 5.69e-03f, 1.67e-03f, 7.27e-04f}};
```

Fakes kept per bin: 2721362,2461210,1922297,890215,893867,726583,591674,711914,334923,148444 / 242844,245604,79807,54322,62679,49119,27141,36184,23453,12019

### 0.9

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {1.43e-04f, 1.36e-04f, 1.94e-04f, 3.67e-04f, 6.17e-04f, 5.80e-04f, 2.96e-04f, 2.34e-04f, 2.30e-04f, 1.99e-04f},
    {4.13e-04f, 3.75e-04f, 1.23e-03f, 1.26e-03f, 2.13e-03f, 3.27e-03f, 1.24e-02f, 7.48e-03f, 2.23e-03f, 1.09e-03f}};
```

Fakes kept per bin: 2449225,2215089,1730067,801193,804480,653924,532506,640722,301430,133599 / 218559,221043,71826,48889,56411,44207,24426,32565,21107,10817

### 0.8

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {1.91e-04f, 1.84e-04f, 2.66e-04f, 5.10e-04f, 9.34e-04f, 9.48e-04f, 5.31e-04f, 4.02e-04f, 4.18e-04f, 4.25e-04f},
    {4.82e-04f, 4.39e-04f, 1.39e-03f, 1.43e-03f, 2.62e-03f, 4.37e-03f, 1.68e-02f, 9.96e-03f, 2.99e-03f, 1.63e-03f}};
```

Fakes kept per bin: 2177089,1968968,1537837,712172,715093,581266,473339,569531,267938,118755 / 194275,196483,63845,43457,50143,39295,21712,28947,18762,9615

### 0.7

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {2.60e-04f, 2.54e-04f, 3.70e-04f, 7.24e-04f, 1.45e-03f, 1.60e-03f, 9.72e-04f, 7.12e-04f, 7.67e-04f, 8.63e-04f},
    {5.68e-04f, 5.18e-04f, 1.59e-03f, 1.64e-03f, 3.31e-03f, 5.98e-03f, 2.35e-02f, 1.36e-02f, 4.02e-03f, 2.40e-03f}};
```

Fakes kept per bin: 1904953,1722847,1345607,623150,625706,508608,414171,498339,234446,103910 / 169990,171922,55864,38025,43875,34383,18998,25328,16417,8413

