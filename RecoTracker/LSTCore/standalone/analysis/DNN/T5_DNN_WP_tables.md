# T5 DNN working points (2026-12 retrain on the scores of the new T3 DNN)

Model: `t5dnn_t5s42.pt (fork branch lst-t3dnn-train: analysis/DNN/t3dnn_retrain_2026-12/models); shipped table: fakes1.0`

Cut: pass = 1 - P(fake) > kWp[pt][eta]; a table with retention r keeps the fraction r of fully matched (pMatched > 0.95, i.e. all 10 hits from one simulated particle) T5s per bin; a table fakes<x> lets x times the fakes of the reference run pass per bin (row reference: its T5s in the same events, as a fraction of all T5s without the cut). The fake column uses the standard 75% matching (t5_isFake).

Bins: pt bin 0 = pt < 5 GeV, 1 = pt > 5 GeV; eta bins of 0.25 in |eta| of the first anchor hit (last open).

## Held-out kept fractions (kept/total)

### pu

| rule | fake | prompt | disp1-5 | disp5-25 | disp25-1e+09 |
|---|---|---|---|---|---|
| reference | 0.0410 | 0.7263 | 0.7213 | 0.7642 | 0.7337 |
| current | 0.0178 | 0.6018 | 0.5560 | 0.5474 | 0.5046 |
| new_0.9 | 0.0222 | 0.6455 | 0.6387 | 0.6877 | 0.6688 |
| new_0.93 | 0.0318 | 0.6949 | 0.6925 | 0.7401 | 0.7271 |
| new_0.95 | 0.0439 | 0.7394 | 0.7384 | 0.7830 | 0.7731 |
| new_0.97 | 0.0680 | 0.8024 | 0.8000 | 0.8376 | 0.8282 |
| new_0.98 | 0.0920 | 0.8443 | 0.8413 | 0.8715 | 0.8620 |
| new_0.99 | 0.1447 | 0.9012 | 0.8969 | 0.9159 | 0.9072 |
| new_fakes1.2 | 0.0492 | 0.7578 | 0.7556 | 0.8008 | 0.7906 |
| new_fakes1.0 | 0.0410 | 0.7332 | 0.7304 | 0.7779 | 0.7660 |
| new_fakes0.8 | 0.0328 | 0.7025 | 0.6979 | 0.7483 | 0.7360 |

### jet

| rule | fake | prompt | disp1-5 | disp5-25 | disp25-1e+09 |
|---|---|---|---|---|---|
| reference | 0.0054 | 0.4580 | 0.5658 | 0.4630 | 0.4107 |
| current | 0.0023 | 0.3886 | 0.4633 | 0.3366 | 0.2972 |
| new_0.9 | 0.0035 | 0.4866 | 0.5449 | 0.4265 | 0.3640 |
| new_0.93 | 0.0063 | 0.5634 | 0.6106 | 0.4959 | 0.4350 |
| new_0.95 | 0.0097 | 0.6249 | 0.6679 | 0.5543 | 0.4963 |
| new_0.97 | 0.0163 | 0.7027 | 0.7466 | 0.6293 | 0.5821 |
| new_0.98 | 0.0232 | 0.7551 | 0.7936 | 0.6778 | 0.6371 |
| new_0.99 | 0.0378 | 0.8249 | 0.8591 | 0.7467 | 0.7120 |
| new_fakes1.2 | 0.0067 | 0.5555 | 0.6263 | 0.5202 | 0.4757 |
| new_fakes1.0 | 0.0055 | 0.5314 | 0.6014 | 0.4970 | 0.4504 |
| new_fakes0.8 | 0.0044 | 0.5015 | 0.5727 | 0.4682 | 0.4204 |

## Tables

### 0.9

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.9552f, 0.9546f, 0.9596f, 0.9518f, 0.8802f, 0.8910f, 0.9484f, 0.9626f, 0.9805f, 0.9801f},
    {0.9764f, 0.9712f, 0.9829f, 0.9786f, 0.9499f, 0.9320f, 0.9530f, 0.8723f, 0.9426f, 0.9265f}};
```

Rows per bin (the statistics of the threshold): 139911,148739,209801,147724,208301,196952,279034,353642,268347,120782 / 2799,3155,4651,2545,3466,2914,3229,4342,3122,1986

### 0.93

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.9246f, 0.9269f, 0.9355f, 0.9250f, 0.8384f, 0.8532f, 0.9274f, 0.9479f, 0.9725f, 0.9710f},
    {0.9621f, 0.9459f, 0.9734f, 0.9702f, 0.9285f, 0.9062f, 0.9300f, 0.8114f, 0.9067f, 0.8957f}};
```

Rows per bin (the statistics of the threshold): 139911,148739,209801,147724,208301,196952,279034,353642,268347,120782 / 2799,3155,4651,2545,3466,2914,3229,4342,3122,1986

### 0.95

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.8798f, 0.8873f, 0.9022f, 0.8909f, 0.7913f, 0.8138f, 0.9034f, 0.9299f, 0.9626f, 0.9585f},
    {0.9457f, 0.9199f, 0.9625f, 0.9533f, 0.9045f, 0.8773f, 0.9010f, 0.7524f, 0.8707f, 0.8664f}};
```

Rows per bin (the statistics of the threshold): 139911,148739,209801,147724,208301,196952,279034,353642,268347,120782 / 2799,3155,4651,2545,3466,2914,3229,4342,3122,1986

### 0.97

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.7770f, 0.8019f, 0.8275f, 0.8191f, 0.7133f, 0.7450f, 0.8579f, 0.8926f, 0.9410f, 0.9316f},
    {0.9153f, 0.8676f, 0.9402f, 0.9220f, 0.8524f, 0.8134f, 0.8454f, 0.6692f, 0.8184f, 0.8104f}};
```

Rows per bin (the statistics of the threshold): 139911,148739,209801,147724,208301,196952,279034,353642,268347,120782 / 2799,3155,4651,2545,3466,2914,3229,4342,3122,1986

### 0.98

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.6728f, 0.7219f, 0.7473f, 0.7502f, 0.6442f, 0.6876f, 0.8135f, 0.8533f, 0.9181f, 0.9015f},
    {0.8847f, 0.8193f, 0.9138f, 0.9009f, 0.7777f, 0.7393f, 0.8028f, 0.5945f, 0.7608f, 0.7589f}};
```

Rows per bin (the statistics of the threshold): 139911,148739,209801,147724,208301,196952,279034,353642,268347,120782 / 2799,3155,4651,2545,3466,2914,3229,4342,3122,1986

### 0.99

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.4731f, 0.5591f, 0.5862f, 0.6057f, 0.5077f, 0.5837f, 0.7221f, 0.7658f, 0.8601f, 0.8326f},
    {0.8309f, 0.7122f, 0.8472f, 0.8472f, 0.6486f, 0.5975f, 0.7172f, 0.4643f, 0.6470f, 0.6450f}};
```

Rows per bin (the statistics of the threshold): 139911,148739,209801,147724,208301,196952,279034,353642,268347,120782 / 2799,3155,4651,2545,3466,2914,3229,4342,3122,1986

### fakes1.2

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.8526f, 0.8617f, 0.8940f, 0.8909f, 0.7721f, 0.8111f, 0.8814f, 0.9088f, 0.9570f, 0.9547f},
    {0.9695f, 0.9617f, 0.9740f, 0.9539f, 0.9041f, 0.8394f, 0.7897f, 0.8811f, 0.8734f, 0.8538f}};
```

Rows per bin (the statistics of the threshold): 4668,4279,3897,3730,12992,8565,7615,7510,2444,936 / 66,158,88,50,142,313,262,374,294,105

### fakes1.0

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.8747f, 0.8846f, 0.9106f, 0.9075f, 0.8070f, 0.8413f, 0.9024f, 0.9235f, 0.9649f, 0.9629f},
    {0.9736f, 0.9673f, 0.9770f, 0.9609f, 0.9180f, 0.8643f, 0.8292f, 0.8998f, 0.8893f, 0.8661f}};
```

Rows per bin (the statistics of the threshold): 3890,3566,3248,3109,10827,7138,6346,6259,2037,780 / 55,132,74,42,119,261,219,312,245,88

### fakes0.8

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.8983f, 0.9071f, 0.9280f, 0.9245f, 0.8428f, 0.8735f, 0.9235f, 0.9396f, 0.9728f, 0.9695f},
    {0.9775f, 0.9739f, 0.9811f, 0.9664f, 0.9320f, 0.8944f, 0.8689f, 0.9163f, 0.9037f, 0.8798f}};
```

Rows per bin (the statistics of the threshold): 3112,2852,2598,2487,8661,5710,5076,5007,1629,624 / 44,105,59,33,95,208,175,249,196,70

