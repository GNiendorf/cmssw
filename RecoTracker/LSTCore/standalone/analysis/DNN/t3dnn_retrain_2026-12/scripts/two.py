"""two.py <v1b|v1c>: TEST / INTERIM variants with both T3 networks. The T5 and T4 networks read today's scores; v1c keeps today's creation cut too."""
import sys, re, subprocess
import os; N = os.environ['LANE']; w = sys.argv[1]; V = f'{N}/wt/{w}/RecoTracker/LSTCore'
def r(s, a, b, n=1): assert s.count(a) == n, (a[:90], s.count(a)); return s.replace(a, b)
old = lambda p: subprocess.run(['git', '-C', N + '/wt/v1', 'show', '62a742e638b:RecoTracker/LSTCore/' + p], capture_output=True, text=True, check=True).stdout
# weights and inference of today's network under other names
h = old('src/alpaka/T3NeuralNetworkWeights.h').replace('T3NeuralNetworkWeights_h', 'T3TodayNeuralNetworkWeights_h').replace('::t3dnn', '::t3today'); open(V + '/src/alpaka/T3TodayNeuralNetworkWeights.h', 'w').write(h)
o = old('src/alpaka/NeuralNetwork.h'); i = o.index('  namespace t3dnn {'); j = o.index('}  // namespace t3dnn', i); b = o[i:j + len('}  // namespace t3dnn')].replace('namespace t3dnn', 'namespace t3today')
b = re.sub(r'dnn::t3dnn::(wgtT_\w+|bias_\w+|kWp_\w+)', r'dnn::t3today::\1', b)
p = V + '/src/alpaka/NeuralNetwork.h'; s = open(p).read(); s = r(s, '}  // namespace t3dnn', '}  // namespace t3dnn\n\n  // INTERIM: today\'s T3 DNN, whose scores the T5 and T4 DNNs were trained on\n' + b); s = r(s, '#include "T3NeuralNetworkWeights.h"\n', '#include "T3NeuralNetworkWeights.h"\n#include "T3TodayNeuralNetworkWeights.h"\n'); open(p, 'w').write(s)
c = old('interface/alpaka/Common.h'); c = c[c.index('namespace t3dnn'):]; wp = re.search(r'      HOST_DEVICE_CONSTANT float kWp_prompt.*?\};\n.*?\};\n', c, re.S).group(0)
p = V + '/interface/alpaka/Common.h'; s = open(p).read(); s = r(s, '}  // namespace t3dnn', '}  // namespace t3dnn\n    namespace t3today {\n' + wp + '    }  // namespace t3today'); open(p, 'w').write(s)
p = V + '/interface/TripletsSoA.h'; s = open(p).read(); s, n = re.subn(r'(SOA_COLUMN\(float, fakeScore\),)', r'SOA_COLUMN(Params_T3::ArrayFxLayers, todayScores),\n                      \1', s); assert n == 2; open(p, 'w').write(s)
p = V + '/src/alpaka/Triplet.h'; s = open(p).read(); a = '    if (!inference)  // T3-building cut\n      return false;\n'
s = r(s, a, ('    if (!inference)  // T3-building cut\n      return false;\n' if w != 'v1c' else '') + '    const bool passToday = lst::t3today::runInference(\n        acc, mds, firstMDIndex, secondMDIndex, thirdMDIndex, circleRadius, betaIn, t3Feat.todayScores);\n' + ('    (void)passToday;\n' if w != 'v1c' else '    (void)inference;\n    if (!passToday)  // T3-building cut\n      return false;\n'))
s = r(s, '    triplets.fakeScore()[tripletIndex] = t3Scores[0];\n', '    for (int i = 0; i < 3; ++i)\n      triplets.todayScores()[tripletIndex][i] = t3Feat.todayScores[i];\n    triplets.fakeScore()[tripletIndex] = t3Scores[0];\n')
s = r(s, '          triplets.fakeScore()[dst] = looseTriplets.fakeScore()[src];\n', '          triplets.todayScores()[dst] = looseTriplets.todayScores()[src];\n          triplets.fakeScore()[dst] = looseTriplets.fakeScore()[src];\n'); open(p, 'w').write(s)
p = V + '/interface/alpaka/Common.h'; s = open(p).read(); s = r(s, '        float mdDirW[3];   // MD direction log-likelihood of each MD\n', '        float mdDirW[3];   // MD direction log-likelihood of each MD\n        float todayScores[3];\n'); open(p, 'w').write(s)
for f, k in (('Quintuplet.h', 4), ('Quadruplet.h', 2)):
    p = f'{V}/src/alpaka/{f}'; s = open(p).read()
    for q, nm in enumerate(('fakeScore', 'promptScore', 'displacedScore')): s, n = re.subn(r'\btriplets\.%s\(\)\[(\w+)\]' % nm, r'triplets.todayScores()[\1][%d]' % q, s); assert n == k, (f, nm, n)
    open(p, 'w').write(s)
print(w, 'ok')
