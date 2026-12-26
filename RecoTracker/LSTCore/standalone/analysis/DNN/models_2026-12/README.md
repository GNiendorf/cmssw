# Models of the T3, T5 and T4 DNNs, December 2026

`t3dnn.pt`, `t5dnn.pt` and `t4dnn.pt` are the trained models behind `T{3,5,4}NeuralNetworkWeights.h` of this branch.
Each file has the weights, the names, means and widths of the inputs, and all options of the training under `args`.
The recipe is in `../README.md`. The samples are 500 ttbar and 500 QCD events with pileup 200, for the T3 DNN also the
displaced T3s of 653 displaced muon events with pileup 200. The seed is 42 for the T3 and T5 DNNs and 2 for the T4 DNN.

`python3 parity_T3_DNN.py --model models_2026-12/t3dnn.pt ...` compares a model with the scores of the C++ code.
