"""t4ev.py <model tags...>: T4 networks on event_3000 (500 events, no training): kept true T4s per event at the fakes per bin of master on the same events, and at 1.5x; plus master itself."""
import sys, os, glob, importlib.util, numpy as np, torch
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = N + '/wt/t45/RecoTracker/LSTCore/standalone/analysis/DNN/'
spec = importlib.util.spec_from_file_location('wp4', D + 'wp_T4_DNN.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w); t4 = w.t4
CL = [('fake', lambda k, v: k), ('prompt', lambda k, v: ~k & (v < .1)), ('.1-1', lambda k, v: ~k & (v >= .1) & (v < 1)), ('1-5', lambda k, v: ~k & (v >= 1) & (v < 5)), ('5-25', lambda k, v: ~k & (v >= 5) & (v < 25)), ('25+', lambda k, v: ~k & (v >= 25))]
def ld(d):
    H, f, e, _ = t4.load_sample(f'{N}/samples/ev3/{d}/chunk_*.root'); return H, f, e, w.bins((f['t4_innerRadius'] + f['t4_outerRadius']) * w.K2RINV1GEV, H[(0, 'eta')]), f['t4_isFake'] == 1, f['t4_sim_vxy']
def row(nm, s, k, v): print(f'{nm:22s}' + ''.join(f'{(s & c(k, v)).sum() / 500:9.2f}' for _, c in CL), flush=True)
Hr, fr, er, br, kr, vr = ld('ref'); H, f, e, b, k, v = ld('t4off'); print(' ' * 22 + ''.join(f'{n:>9s}' for n, _ in CL)); row('master', np.ones(len(kr), bool), kr, vr); row('new, no T4 cut', np.ones(len(k), bool), k, v)
tgt = w.wp5.count_bins(kr, *br); X = t4.build_features(H, f)
for t in sys.argv[1:]:
    ck = torch.load(f'{N}/official45/models/t4dnn_{t}.pt', map_location='cpu', weights_only=False); nm = ck['feature_names']; Xm = np.stack([X[n] for n in nm], 1); g = np.isfinite(Xm).all(1); a = ck['arch']
    m = torch.nn.Sequential(torch.nn.Linear(len(nm), a[1]), torch.nn.ReLU(), torch.nn.Linear(a[1], a[2]), torch.nn.ReLU(), torch.nn.Linear(a[2], 3)); m.load_state_dict(ck['state_dict'])
    with torch.no_grad(): p = np.array(torch.softmax(m(torch.tensor(np.ascontiguousarray(((Xm[g] - np.array(ck['mean'])) / np.array(ck['std'])).astype(np.float32)))), 1).tolist())
    s = np.full(len(k), -1.); s[g] = p[:, 2]
    for x in (1.0, 1.25, 1.5, 2.0): T, _ = w.wp5.table_at_fakes(s[g], k[g], b[0][g], b[1][g], x * tgt); row(f'{t} x{x}', s > T[b[0], b[1]], k, v)
