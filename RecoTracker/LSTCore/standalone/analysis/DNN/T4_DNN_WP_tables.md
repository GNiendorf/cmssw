# T4 DNN working points (2026-12 retrain on the scores of the new T3 DNN)

Model: `t4dnn_t4s43.pt (fork branch lst-t3dnn-train: analysis/DNN/t3dnn_retrain_2026-12/models); shipped table: fakes1.0`

Cut: pass = P(displaced) > kWp[pt][eta]; pdisp<r> keeps the fraction r of fully matched (pMatched > 0.95, i.e. all 8 hits from one simulated particle) displaced (vxy >= 1 cm) T4s per bin; pfake<r> (1 - P(fake), all fully matched T4s) is for comparison only; fakes<x> lets x times the fakes of the reference run pass per bin (row reference: its T4s in the same events, as a fraction of all T4s without the cut). The fake column uses the standard 75% matching (t4_isFake).

Bins: pt bin 0 = pt < 5 GeV, 1 = pt > 5 GeV; eta bins of 0.25 in |eta| of the first anchor hit (last open).

## Held-out kept fractions (kept/total)

### pu

| rule | fake | prompt<0.1 | disp0.1-1 | disp1-5 | disp5-25 | disp25-1e+09 |
|---|---|---|---|---|---|---|
| reference | 0.0801 | 0.3142 | 0.3445 | 0.8053 | 0.8896 | 0.9281 |
| current | 0.0579 | 0.2322 | 0.2521 | 0.5939 | 0.6746 | 0.7966 |
| fakes1.2 | 0.0961 | 0.3545 | 0.3592 | 0.7692 | 0.8698 | 0.9377 |
| fakes1.0 | 0.0801 | 0.2468 | 0.3004 | 0.7185 | 0.8328 | 0.9246 |
| fakes0.8 | 0.0640 | 0.1630 | 0.2017 | 0.6650 | 0.7887 | 0.9093 |
| pdisp0.8 | 0.0438 | 0.1307 | 0.1555 | 0.6075 | 0.7424 | 0.8624 |
| pfake0.8 | 0.0416 | 0.7257 | 0.7731 | 0.7830 | 0.6949 | 0.7457 |
| pdisp0.9 | 0.0920 | 0.3367 | 0.3529 | 0.7605 | 0.8687 | 0.9333 |
| pfake0.9 | 0.0942 | 0.8538 | 0.9034 | 0.8866 | 0.8316 | 0.8583 |
| pdisp0.95 | 0.1541 | 0.5941 | 0.5546 | 0.8577 | 0.9366 | 0.9640 |
| pfake0.95 | 0.1595 | 0.9231 | 0.9412 | 0.9442 | 0.9021 | 0.9217 |
| pdisp0.97 | 0.1968 | 0.7204 | 0.6912 | 0.9071 | 0.9611 | 0.9764 |
| pfake0.97 | 0.2149 | 0.9529 | 0.9622 | 0.9702 | 0.9329 | 0.9515 |
| pdisp0.98 | 0.2302 | 0.7917 | 0.7836 | 0.9346 | 0.9749 | 0.9819 |
| pfake0.98 | 0.2592 | 0.9689 | 0.9748 | 0.9809 | 0.9507 | 0.9654 |
| pdisp0.99 | 0.2902 | 0.8864 | 0.8550 | 0.9662 | 0.9873 | 0.9886 |
| pfake0.99 | 0.3471 | 0.9839 | 0.9832 | 0.9887 | 0.9716 | 0.9795 |

### jet

| rule | fake | prompt<0.1 | disp0.1-1 | disp1-5 | disp5-25 | disp25-1e+09 |
|---|---|---|---|---|---|---|
| reference | 0.0779 | 0.4858 | 0.1111 | 0.8621 | 0.8333 | 0.8819 |
| current | 0.0378 | 0.4007 | 0.6667 | 0.7241 | 0.6647 | 0.7301 |
| fakes1.2 | 0.0962 | 0.6011 | 0.8889 | 0.9138 | 0.8608 | 0.9161 |
| fakes1.0 | 0.0843 | 0.5053 | 0.4444 | 0.8793 | 0.8373 | 0.9061 |
| fakes0.8 | 0.0715 | 0.4131 | 0.1111 | 0.8448 | 0.8039 | 0.8819 |
| pdisp0.8 | 0.0467 | 0.3316 | 0.1111 | 0.8276 | 0.6667 | 0.8234 |
| pfake0.8 | 0.0577 | 0.9078 | 0.8889 | 0.9483 | 0.8549 | 0.8606 |
| pdisp0.9 | 0.0770 | 0.5656 | 1.0000 | 0.8966 | 0.8353 | 0.8901 |
| pfake0.9 | 0.0899 | 0.9610 | 1.0000 | 1.0000 | 0.9157 | 0.9138 |
| pdisp0.95 | 0.1688 | 0.8209 | 1.0000 | 0.9483 | 0.9510 | 0.9569 |
| pfake0.95 | 0.1279 | 0.9734 | 1.0000 | 1.0000 | 0.9608 | 0.9427 |
| pdisp0.97 | 0.1896 | 0.8759 | 1.0000 | 1.0000 | 0.9647 | 0.9734 |
| pfake0.97 | 0.1550 | 0.9823 | 1.0000 | 1.0000 | 0.9784 | 0.9575 |
| pdisp0.98 | 0.2023 | 0.9131 | 1.0000 | 1.0000 | 0.9706 | 0.9787 |
| pfake0.98 | 0.1720 | 0.9840 | 1.0000 | 1.0000 | 0.9882 | 0.9663 |
| pdisp0.99 | 0.2239 | 0.9486 | 1.0000 | 1.0000 | 0.9824 | 0.9841 |
| pfake0.99 | 0.1961 | 0.9894 | 1.0000 | 1.0000 | 0.9941 | 0.9805 |

## Tables

### fakes1.2

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0475f, 0.1060f, 0.2071f, 0.3068f, 0.1353f, 0.1613f, 0.3173f, 0.1644f, 0.1363f, 0.0623f},
    {0.0052f, 0.4926f, 0.2209f, 0.2227f, 0.0383f, 0.0087f, 0.1442f, 0.0814f, 0.5259f, 0.0300f}};
```

Fully matched rows per bin (the quantile statistics): 4558,2899,1749,944,2892,1615,1713,4185,2533,3093 / 733,66,97,44,356,375,214,769,109,184

### fakes1.0

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0621f, 0.1331f, 0.2569f, 0.3730f, 0.1706f, 0.2116f, 0.3830f, 0.2138f, 0.1828f, 0.0933f},
    {0.0089f, 0.5285f, 0.2610f, 0.2909f, 0.0536f, 0.0202f, 0.1859f, 0.1084f, 0.5962f, 0.0514f}};
```

Fully matched rows per bin (the quantile statistics): 3799,2416,1458,787,2410,1346,1428,3488,2111,2578 / 611,55,81,37,297,313,179,641,91,154

### fakes0.8

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0860f, 0.1707f, 0.3228f, 0.4417f, 0.2191f, 0.2732f, 0.4822f, 0.2829f, 0.2628f, 0.1420f},
    {0.0167f, 0.6085f, 0.3268f, 0.3707f, 0.0741f, 0.0472f, 0.2463f, 0.1447f, 0.6549f, 0.1031f}};
```

Fully matched rows per bin (the quantile statistics): 3039,1932,1166,629,1928,1076,1142,2790,1688,2062 / 488,44,64,29,237,250,143,512,72,123

### pdisp0.8

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.1940f, 0.2690f, 0.6461f, 0.6990f, 0.3646f, 0.4859f, 0.5605f, 0.3773f, 0.3515f, 0.1450f},
    {0.0448f, 0.7726f, 0.3388f, 0.6593f, 0.3731f, 0.5041f, 0.2577f, 0.2429f, 0.3360f, 0.1186f}};
```

Fully matched rows per bin (the quantile statistics): 678,876,1096,1146,1076,744,2224,2362,1934,3055 / 35,20,14,13,18,18,52,88,37,21

### pfake0.8

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.5703f, 0.6930f, 0.6704f, 0.8052f, 0.6080f, 0.7747f, 0.9165f, 0.8861f, 0.9609f, 0.9922f},
    {0.1131f, 0.3105f, 0.2280f, 0.3150f, 0.1575f, 0.6320f, 0.6623f, 0.6899f, 0.5320f, 0.5713f}};
```

Fully matched rows per bin (the quantile statistics): 2001,2200,2334,1818,1975,1328,3809,5143,5644,15870 / 65,59,33,32,48,57,135,169,87,168

### pdisp0.9

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0645f, 0.0700f, 0.2696f, 0.3510f, 0.1468f, 0.1872f, 0.2793f, 0.1700f, 0.1276f, 0.0678f},
    {0.0228f, 0.5892f, 0.0385f, 0.6191f, 0.2485f, 0.0382f, 0.1459f, 0.1734f, 0.2364f, 0.0646f}};
```

Fully matched rows per bin (the quantile statistics): 678,876,1096,1146,1076,744,2224,2362,1934,3055 / 35,20,14,13,18,18,52,88,37,21

### pfake0.9

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.2891f, 0.3598f, 0.3458f, 0.5040f, 0.3287f, 0.6073f, 0.8117f, 0.7472f, 0.8986f, 0.9791f},
    {0.0583f, 0.0631f, 0.0564f, 0.2278f, 0.0742f, 0.4227f, 0.4650f, 0.5440f, 0.3040f, 0.2961f}};
```

Fully matched rows per bin (the quantile statistics): 2001,2200,2334,1818,1975,1328,3809,5143,5644,15870 / 65,59,33,32,48,57,135,169,87,168

### pdisp0.95

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0225f, 0.0307f, 0.1055f, 0.1473f, 0.0745f, 0.1054f, 0.1534f, 0.0857f, 0.0613f, 0.0368f},
    {0.0149f, 0.0025f, 0.0047f, 0.3729f, 0.0210f, 0.0004f, 0.0590f, 0.1014f, 0.1298f, 0.0278f}};
```

Fully matched rows per bin (the quantile statistics): 678,876,1096,1146,1076,744,2224,2362,1934,3055 / 35,20,14,13,18,18,52,88,37,21

### pfake0.95

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.1468f, 0.1535f, 0.1818f, 0.2458f, 0.1625f, 0.4643f, 0.6775f, 0.5722f, 0.7846f, 0.9493f},
    {0.0364f, 0.0079f, 0.0249f, 0.1245f, 0.0592f, 0.2454f, 0.3239f, 0.4629f, 0.2145f, 0.1988f}};
```

Fully matched rows per bin (the quantile statistics): 2001,2200,2334,1818,1975,1328,3809,5143,5644,15870 / 65,59,33,32,48,57,135,169,87,168

### pdisp0.97

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0117f, 0.0203f, 0.0597f, 0.0740f, 0.0463f, 0.0608f, 0.1030f, 0.0560f, 0.0465f, 0.0284f},
    {0.0079f, 0.0025f, 0.0030f, 0.2300f, 0.0143f, 0.0003f, 0.0198f, 0.0925f, 0.1245f, 0.0264f}};
```

Fully matched rows per bin (the quantile statistics): 678,876,1096,1146,1076,744,2224,2362,1934,3055 / 35,20,14,13,18,18,52,88,37,21

### pfake0.97

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0912f, 0.0825f, 0.1247f, 0.1308f, 0.0764f, 0.3189f, 0.5426f, 0.3886f, 0.6681f, 0.9146f},
    {0.0309f, 0.0023f, 0.0210f, 0.0647f, 0.0378f, 0.0780f, 0.1463f, 0.4216f, 0.1745f, 0.1775f}};
```

Fully matched rows per bin (the quantile statistics): 2001,2200,2334,1818,1975,1328,3809,5143,5644,15870 / 65,59,33,32,48,57,135,169,87,168

### pdisp0.98

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0068f, 0.0157f, 0.0431f, 0.0478f, 0.0286f, 0.0404f, 0.0750f, 0.0465f, 0.0353f, 0.0247f},
    {0.0074f, 0.0024f, 0.0021f, 0.1585f, 0.0109f, 0.0003f, 0.0164f, 0.0730f, 0.1224f, 0.0257f}};
```

Fully matched rows per bin (the quantile statistics): 678,876,1096,1146,1076,744,2224,2362,1934,3055 / 35,20,14,13,18,18,52,88,37,21

### pfake0.98

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0560f, 0.0570f, 0.0872f, 0.0810f, 0.0511f, 0.2548f, 0.4241f, 0.2482f, 0.5557f, 0.8725f},
    {0.0211f, 0.0015f, 0.0150f, 0.0610f, 0.0266f, 0.0170f, 0.1174f, 0.3594f, 0.1476f, 0.1583f}};
```

Fully matched rows per bin (the quantile statistics): 2001,2200,2334,1818,1975,1328,3809,5143,5644,15870 / 65,59,33,32,48,57,135,169,87,168

### pdisp0.99

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0032f, 0.0077f, 0.0258f, 0.0244f, 0.0191f, 0.0241f, 0.0478f, 0.0237f, 0.0258f, 0.0185f},
    {0.0071f, 0.0024f, 0.0013f, 0.0870f, 0.0075f, 0.0003f, 0.0123f, 0.0442f, 0.1204f, 0.0250f}};
```

Fully matched rows per bin (the quantile statistics): 678,876,1096,1146,1076,744,2224,2362,1934,3055 / 35,20,14,13,18,18,52,88,37,21

### pfake0.99

```cpp
HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {
    {0.0153f, 0.0260f, 0.0576f, 0.0384f, 0.0253f, 0.1679f, 0.1732f, 0.1015f, 0.3614f, 0.7851f},
    {0.0161f, 0.0010f, 0.0089f, 0.0572f, 0.0263f, 0.0032f, 0.0973f, 0.3430f, 0.1240f, 0.1375f}};
```

Fully matched rows per bin (the quantile statistics): 2001,2200,2334,1818,1975,1328,3809,5143,5644,15870 / 65,59,33,32,48,57,135,169,87,168

