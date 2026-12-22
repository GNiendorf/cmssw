import sys, importlib.util, numpy as np
import os; N = os.environ['LANE']; D = N + '/wt/train/RecoTracker/LSTCore/standalone/analysis/DNN/'
s = importlib.util.spec_from_file_location('t3', D + 'train_T3_DNN.py'); t3 = importlib.util.module_from_spec(s); s.loader.exec_module(t3); np.seterr(all='ignore')
H, x, e, _ = t3.load_sample(sys.argv[1]); m = e == e[0]; H = {k: v[m] for k, v in H.items()}; x = {k: v[m] for k, v in x.items()}; L = t3.tr.read_header_mlp(N + '/wt/train/RecoTracker/LSTCore/src/alpaka/T3NeuralNetworkWeights.h'); old = np.stack([x['t3_fakeScore'], x['t3_promptScore'], x['t3_displacedScore']], 1); print([w.shape for w in L])
def rep(nm, p): d = np.abs(p - old).max(1); d = d[np.isfinite(d)]; print(f'{nm}: median {np.median(d):.1e}, max {d.max():.1e}, < 1e-4 {np.mean(d < 1e-4):.6f}, < 1e-6 {np.mean(d < 1e-6):.6f}')
def net(X, T):
    q = X.astype(T)
    for i in range(0, 6, 2):
        W, b = L[i].astype(T), L[i + 1].astype(T); o = np.tile(b, (len(q), 1)).astype(T)
        for j in range(W.shape[0]): o += q[:, j:j + 1] * W[j][None]
        q = np.maximum(o, 0) if i < 4 else o
    z = np.exp(q - q.max(1, keepdims=True)); return z / z.sum(1, keepdims=True)
X = t3.build_features(H, x); X64 = np.stack([X[n] for n in t3.SHIPPED[:14]], 1); rep('inputs and network in double', net(X64, np.float64)); rep('inputs double, network single', net(X64, np.float32))
K = t3; f = np.float32; H32 = {k: v.astype(f) for k, v in H.items()}; x32 = {k: (v.astype(f) if v.dtype.kind == 'f' else v) for k, v in x.items()}
eta = [np.abs(H32[(k, 'eta')]) for k in range(3)]; phi = [H32[(k, 'phi')] for k in range(3)]; z = [np.abs(H32[(k, 'z')]) for k in range(3)]; r = [H32[(k, 'r')] for k in range(3)]; pi = f(3.14159265358979323846)
def dp(a, b): d = a - b; o2 = f(1. / (2. * 3.14159265358979323846)); return np.where(np.abs(d) <= pi, d, d - np.rint(d * o2) * f(2) * pi).astype(f)
C = [eta[0] / f(2.5), np.abs(phi[0]) / pi, z[0] / f(K.KZ_MAX), r[0] / f(K.KR_MAX)]
for a in (0, 1): C += [eta[a + 1] - eta[a], dp(phi[a + 1], phi[a]) / pi, (z[a + 1] - z[a]) / f(K.KZ_MAX), (r[a + 1] - r[a]) / f(K.KR_MAX)]
C += [np.log10(x32['t3_radius']), x32['t3_betaIn']]; X32 = np.stack(C, 1).astype(f); rep('all in single', net(X32, np.float32))
# sensitivity: which input, if wrong at the level of its storage, gives the difference (betaIn is stored in half precision)
rng = np.random.default_rng(0); base = net(X32, np.float32)
for nm, c, sc in (('betaIn at half precision', 13, 2**-11), ('logR relative 2^-24', 12, 2**-24), ('eta2 - eta1 absolute 2e-7', 4, None)): Y = X32.copy(); Y[:, c] += (Y[:, c] * sc if sc else 2e-7) * rng.uniform(-1, 1, len(Y)).astype(f); d = np.abs(net(Y, np.float32) - base).max(1); d = d[np.isfinite(d)]; print(f'   {nm}: median {np.median(d):.1e}, max {d.max():.1e}, < 1e-4 {np.mean(d < 1e-4):.6f}')
p = net(X32, np.float32); d = np.abs(p - old).max(1); ok = np.isfinite(d); b = ok & (d > 1e-5); g = ok & ~b; print('\nrows > 1e-5:', b.sum(), 'of', ok.sum())
nm = t3.SHIPPED[:14]; q = lambda v, m: ' '.join(f'{t:9.4f}' for t in np.quantile(v[m], (0, .05, .5, .95, 1)))
for i, n in enumerate(nm): print(f'{n:8s} bad {q(X32[:, i], b)} | good {q(X32[:, i], g)}')
print('radius bad', q(x['t3_radius'], b), '| good', q(x['t3_radius'], g))
# gradient test: the shift of a single input that would explain the difference best
z = lambda P: np.log(np.maximum(P, 1e-12)); dz = (z(old) - z(p)); dz = dz[:, 1:] - dz[:, :1]; J = []
for c in range(14): Y = X32.astype(np.float64).copy(); Y[:, c] += 1e-4; t = z(net(Y, np.float64)) - z(net(X32.astype(np.float64), np.float64)); J.append((t[:, 1:] - t[:, :1]) / 1e-4)
for c in range(14): s = (J[c] * dz).sum(1) / np.maximum((J[c]**2).sum(1), 1e-12); res = np.abs(dz - s[:, None] * J[c]).max(1) / np.maximum(np.abs(dz).max(1), 1e-12); print(f'{nm[c]:8s}: explains {np.mean(res[b] < .05):.3f} of the bad rows alone, needed shift median {np.median(np.abs(s[b])):.1e} (relative {np.median(np.abs(s[b] / np.maximum(np.abs(X32[b, c]), 1e-9))):.1e})')
