# T3 DNN working points

Model: `$LANE/official/models/t3dnn_s42.pt`

Cut: pass = P(prompt) + P(displaced) > kWp[pt][eta]; a table with fake fraction x keeps x times the fakes of the current T3 DNN per bin.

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
    {0.0001f, 0.0001f, 0.0001f, 0.0003f, 0.0004f, 0.0004f, 0.0002f, 0.0001f, 0.0001f, 0.0001f},
    {0.0004f, 0.0003f, 0.0011f, 0.0011f, 0.0018f, 0.0025f, 0.0094f, 0.0057f, 0.0017f, 0.0007f}};
```

Fully matched rows per bin (the quantile statistics): 2721362,2461210,1922297,890215,893867,726583,591674,711914,334923,148444 / 242844,245604,79807,54322,62679,49119,27141,36184,23453,12019

### 0.9

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0001f, 0.0001f, 0.0002f, 0.0004f, 0.0006f, 0.0006f, 0.0003f, 0.0002f, 0.0002f, 0.0002f},
    {0.0004f, 0.0004f, 0.0012f, 0.0013f, 0.0021f, 0.0033f, 0.0124f, 0.0075f, 0.0022f, 0.0011f}};
```

Fully matched rows per bin (the quantile statistics): 2449225,2215089,1730067,801193,804480,653924,532506,640722,301430,133599 / 218559,221043,71826,48889,56411,44207,24426,32565,21107,10817

### 0.8

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0002f, 0.0002f, 0.0003f, 0.0005f, 0.0009f, 0.0009f, 0.0005f, 0.0004f, 0.0004f, 0.0004f},
    {0.0005f, 0.0004f, 0.0014f, 0.0014f, 0.0026f, 0.0044f, 0.0168f, 0.0100f, 0.0030f, 0.0016f}};
```

Fully matched rows per bin (the quantile statistics): 2177089,1968968,1537837,712172,715093,581266,473339,569531,267938,118755 / 194275,196483,63845,43457,50143,39295,21712,28947,18762,9615

### 0.7

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0003f, 0.0003f, 0.0004f, 0.0007f, 0.0014f, 0.0016f, 0.0010f, 0.0007f, 0.0008f, 0.0009f},
    {0.0006f, 0.0005f, 0.0016f, 0.0016f, 0.0033f, 0.0060f, 0.0235f, 0.0136f, 0.0040f, 0.0024f}};
```

Fully matched rows per bin (the quantile statistics): 1904953,1722847,1345607,623150,625706,508608,414171,498339,234446,103910 / 169990,171922,55864,38025,43875,34383,18998,25328,16417,8413

