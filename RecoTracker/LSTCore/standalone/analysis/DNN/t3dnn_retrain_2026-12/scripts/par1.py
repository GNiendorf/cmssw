"""par1.py <official checkpoint> <bin>: (1) input branches of the train build against the exploration dump the network was trained on, (2) C++ (CPU, CUDA) against python on the C++ inputs, (3) CUDA against CPU"""
import sys, importlib.util, numpy as np, uproot, awkward as ak, torch
import os; N = os.environ['LANE']; D = N + '/wt/train/RecoTracker/LSTCore/standalone/analysis/DNN/'
s = importlib.util.spec_from_file_location('t3', D + 'train_T3_DNN.py'); t3 = importlib.util.module_from_spec(s); s.loader.exec_module(t3); I = N + '/samples/id/'
def rd(f):
    H, x, e, _ = t3.load_sample(I + f); sp = uproot.open(I + f)['tree']['sim_pt'].array(); fp = np.array([hash((len(q),) + tuple(np.round(np.array(q[:3].tolist()), 4))) & 0xffffffff for q in sp]); return H, x, fp[e % 100000]
def key(H, e): return e.astype(np.float64), np.round(np.stack([H[(i, p)] for i in range(3) for p in ('r', 'z', 'phi')], 1), 4)
def match(a, b):
    """row pairs with equal event and anchors (hash of the bytes)"""
    h = lambda k: np.array([hash(r.tobytes()) for r in np.concatenate([k[0][:, None], k[1]], 1).astype(np.float32) + 0.0]); x, y = h(a), h(b); _, i, j = np.intersect1d(x, y, return_indices=True); return i, j, len(np.unique(x)), len(np.unique(y))
ck = torch.load(sys.argv[1], map_location='cpu', weights_only=False); b = sys.argv[2]
def py(H, x):
    X = t3.build_features(H, x); q = ((np.stack([X[n] for n in ck['feature_names']], 1) - np.array(ck['mean'])) / np.array(ck['std'])).astype(np.float64); st = {k: np.array(v.double().tolist()) for k, v in ck['state_dict'].items()}
    for k in ('0', '2'): q = np.maximum(q @ st[k + '.weight'].T + st[k + '.bias'], 0)
    q = q @ st['4.weight'].T + st['4.bias']; q = np.exp(q - q.max(1, keepdims=True)); return q / q.sum(1, keepdims=True)
sc = lambda x: np.stack([x['t3_fakeScore'], x['t3_promptScore'], x['t3_displacedScore']], 1)
def cmp(nm, a, b): d = np.abs(a - b).max(1); print(f'{nm}: rows {len(d)}, median {np.median(d):.1e}, max {np.nanmax(d):.1e}, < 1e-4 {np.mean(d < 1e-4):.5f}, < 1e-3 {np.mean(d < 1e-3):.5f}, not finite {(~np.isfinite(d)).sum()}'); return d
R = {}
for w in ('cpu', 'cuda'):
    H, x, e = rd(f'p_{b}_{w}.root'); R[w] = H, x, e; print(w, 'T3s', len(e), 'per event', sorted(np.unique(e, return_counts=True)[1].tolist())[:4], '...'); cmp(f'{w} C++ - python', sc(x), py(H, x)); F = x['t3_fakeScore']; o = np.log(np.maximum(1 - F, 1e-9) / np.maximum(F, 1e-12)); p = py(H, x); o2 = np.log((1 - p[:, 0]) / p[:, 0]); top = p[:, 0] < 0.01; print(f'   T3s with P(fake) < 0.01: {top.sum()}, relative difference of P(fake) median {np.median(np.abs(F[top] / p[top, 0] - 1)):.1e}, 99 % {np.quantile(np.abs(F[top] / p[top, 0] - 1), .99):.1e}')
i, j, nu, nv = match(key(R['cpu'][0], R['cpu'][2]), key(R['cuda'][0], R['cuda'][2])); print('CPU/CUDA matched', len(i), 'of', len(R['cpu'][2]), len(R['cuda'][2]), 'unique', nu, nv); cmp('CUDA - CPU', sc(R['cuda'][1])[j], sc(R['cpu'][1])[i])
# (1) inputs against the exploration dump: same events and today's cut in both; compared as sorted columns per event through radius
f = uproot.open(I + 'v_feat.root')['tree'].arrays(['t3_radius', 't3_betaIn', 't3x_rzResidual'] + [f't3x_{q}{k}' for q in ('mdDirW', 'nMDMod') for k in range(3)] + ['sim_pt']); g = uproot.open(I + 'v_tool.root')['tree'].arrays(['t3x_radius', 't3x_betaIn', 't3x_pull0', 't3x_pull1', 't3x_pull2', 't3x_nMD0', 't3x_nMD1', 't3x_nMD2'])
A, B = [], []; ng = [(len(q), float(np.sum(np.sort(q)))) for q in g['t3x_radius']]; used = set()
for k in range(len(f)):
    r = np.array(f['t3_radius'][k].tolist()); c = [m for m, (n, u) in enumerate(ng) if n == len(r) and m not in used]
    for m in c:
        q = np.array(g['t3x_radius'][m].tolist()); a = np.lexsort((f['t3_betaIn'][k].to_numpy(), r)); z = np.lexsort((g['t3x_betaIn'][m].to_numpy(), q))
        if np.array_equal(r[a], q[z]): used.add(m); break
    else: print('event without partner', k, len(r)); continue
    A.append(np.stack([f[f't3x_mdDirW{u}'][k].to_numpy() for u in range(3)] + [f[f't3x_nMDMod{u}'][k].to_numpy() for u in range(3)], 1)[a]); B.append(np.stack([-np.log(np.maximum(1 - np.abs(g[f't3x_pull{u}'][m].to_numpy()) * 0.40824829, .05)) for u in range(3)] + [g[f't3x_nMD{u}'][m].to_numpy() for u in range(3)], 1)[z])
A, B = np.concatenate(A), np.concatenate(B); d = np.abs(A - B); print('inputs, train build - exploration dump: rows', len(A), 'max |dW|', d[:, :3].max(0), '< 1e-3', (d[:, :3] < 1e-3).mean(0), '| MDs per module equal', (d[:, 3:] == 0).mean(0))
