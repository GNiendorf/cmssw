"""inst2.py <worktree LSTCore>: C++ side of the 22-input network (inference block, one creation table, constants); weights and table come from install_T3_WP.py afterwards."""
import sys, re
import os; N = os.environ['LANE']; V = sys.argv[1]
def r(s, a, b): assert s.count(a) == 1, (a[:80], s.count(a)); return s.replace(a, b)
p = V + '/interface/alpaka/Common.h'; s = open(p).read(); i = s.index('namespace t3dnn'); j = s.index('}  // namespace t3dnn', i); k = s[i:j]; a = k.index('      HOST_DEVICE_CONSTANT float kWp_prompt')
k = k[:a] + '      HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {{}};\n'
k = r(k, '      HOST_DEVICE_CONSTANT unsigned int kOutputFeatures = 3;\n', '      HOST_DEVICE_CONSTANT float kRzResidual_norm = 0.1f;  // cm, order of the PS z resolution\n      HOST_DEVICE_CONSTANT float kLogDcaMax = 1.4913617f;  // log10(1 + 30 cm)\n      HOST_DEVICE_CONSTANT unsigned int kOutputFeatures = 3;\n'); open(p, 'w').write(s[:i] + k + s[j:])
p = V + '/src/alpaka/NeuralNetwork.h'; s = open(p).read(); b = open(N + '/cfg/runInference_21.txt').read().replace('nSegOut', 'nMDMod').rstrip()
b = r(b, 'constexpr unsigned int kInputFeatures = 21;', 'constexpr unsigned int kInputFeatures = 22;')
b = r(b, 'alpaka::math::log10(acc, 1.f + extra.nMDMod[2])};', 'alpaka::math::log10(acc, 1.f + extra.nMDMod[2]),\n\n          alpaka::math::min(acc, alpaka::math::log10(acc, 1.f + extra.dcaXY), dnn::t3dnn::kLogDcaMax)};')
b += '\n\n      return 1.f - output[0] > dnn::t3dnn::kWp[pt_index][bin_index];\n    }\n  '; i = s.index('  namespace t3dnn {'); j = s.index('}  // namespace t3dnn', i); open(p, 'w').write(s[:i] + b + s[j:])
p = V + '/src/alpaka/Triplet.h'; s = open(p).read(); open(p, 'w').write(r(s, 'circleRadius, betaIn, t3Scores)', 'circleRadius, betaIn, t3Feat, t3Scores)'))
