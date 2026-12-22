#!/usr/bin/env python3
"""trn.py: exploration trainer (recipe of train_T5_DNN.py: classes fake / prompt / displaced at vxy 1 cm, fakes 1, trues n_f/n_t, displaced x8 / x16 on the
pileup sample, shares jet and gun, Adam cosine, selection by the smallest AUC over the samples). Rows from prep.py."""
import argparse, glob, json, time, numpy as np, torch, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fx
ap = argparse.ArgumentParser(); A = ap.add_argument
A('--lab', action='append', required=True); A('--ref', default='pu'); A('--share', action='append', default=[]); A('--flat', action='append', default=[]); A('--groups', required=True); A('--pop', default='all'); A('--tag', required=True)
A('--epochs', type=int, default=300); A('--batch', type=int, default=16384); A('--lr', type=float, default=3e-3); A('--hidden', type=int, default=32); A('--layers', type=int, default=2); A('--seed', type=int, default=42); A('--dev', default='cuda:0'); A('--tier', default='8,16')
A('--truew', type=float, default=0, help='weight of a true row relative to a fake (0: n_fake / n_true)'); A('--sel', default='loss', help='auc | loss (weighted validation loss of the ref sample) | last'); A('--dispw', type=float, default=1); A('--minpt', type=float, default=0, help='true T3s of particles below this pT get weight 0'); A('--leftw', type=float, default=1, help='extra weight of leftover rows'); A('--oot', type=int, default=0, help='1: out-of-time matches are fakes'); A('--out', default=None); A('--epf', type=float, default=1.0, help='fraction of the train rows seen per epoch'); a = ap.parse_args()
T0 = time.time(); log = lambda m: print('[%6.0fs] %s' % (time.time() - T0, m), flush=True); N = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = a.out or N + '/models'
torch.manual_seed(a.seed); dev = torch.device(a.dev); names = fx.names(a.groups.split(',')); shares = {k: float(v) for k, v in (s.split('=') for s in a.share)}; tier = [float(t) for t in a.tier.split(',')]
S = {}
for l in a.lab:
    nm, pat = l.split('=', 1); xs, ys, vs, ps, qs = [], [], [], [], []; fl = sorted(glob.glob(pat)); assert fl, pat
    ents = np.concatenate([np.load(f)['entries'] for f in fl]); rng = np.random.default_rng(42); pm = rng.permutation(np.unique(ents)); nt, nv = int(.6 * len(pm)), int(.2 * len(pm)); val = pm[nt:nt + nv]; tst = pm[nt + nv:]
    for f in fl:
        z = np.load(f); M = z['M']; part = np.isin(M[:, 0], val).astype(np.int8) + 2 * np.isin(M[:, 0], tst); sel = part < 2
        has = (M[:, 4] & 2).any()  # the gun has no candidate run: all its T3s are used
        if a.pop == 'left' and has: sel &= (M[:, 4] & 2) > 0
        if a.pop == 'leftpass' and has: sel &= (M[:, 4] & 3) == 3
        qw = z['w'].copy() if 'w' in z.files else np.ones(len(M), np.float32); qw[(M[:, 4] & 2) > 0] *= a.leftw; qw[(M[:, 2] >= 0) & (z['sim'][np.maximum(M[:, 2], 0), 2] < a.minpt)] = 0
        M = M[sel]; sim = z['sim']; r = M[:, 2]; tr = r >= 0
        if a.oot: tr &= sim[np.maximum(r, 0), 9] == 0
        vxy = np.where(tr, sim[np.maximum(r, 0), 5], 0); X = fx.build(z['X'][sel], M[:, 1], names); good = np.isfinite(X).all(1); xs.append(X[good]); ys.append(np.where(tr, np.where(vxy >= 1, 2, 1), 0)[good].astype(np.int8)); vs.append(vxy[good].astype(np.float32)); ps.append(part[sel][good]); qs.append(qw[sel][good])
    S[nm] = dict(X=np.concatenate(xs), y=np.concatenate(ys), vxy=np.concatenate(vs), part=np.concatenate(ps), q=np.concatenate(qs)); c = np.bincount(S[nm]['y'], minlength=3); log(f'{nm}: {len(ents)} events, rows {c.sum()} (fake {c[0]}, prompt {c[1]}, displaced {c[2]})')
W = {}
for nm, s in S.items():
    tr = s['part'] == 0; w = s['q'].copy()
    if nm not in a.flat:
        w[s['y'] > 0] *= a.truew or w[tr & (s['y'] == 0)].sum(dtype=np.float64) / max(w[tr & (s['y'] > 0)].sum(dtype=np.float64), 1)
        w[s['y'] == 2] *= a.dispw
        if nm == a.ref: d = s['y'] == 2; w[d & (s['vxy'] < 5)] *= tier[0]; w[d & (s['vxy'] >= 5)] *= tier[1]
    W[nm] = w
wr = W[a.ref][S[a.ref]['part'] == 0].sum(dtype=np.float64); ss = sum(shares.values())
for nm in S:
    if nm != a.ref: W[nm] = W[nm] * np.float32(shares.get(nm, 0) / (1 - ss) * wr / W[nm][S[nm]['part'] == 0].sum(dtype=np.float64))
Xr = S[a.ref]['X'][S[a.ref]['part'] == 0]; mu, sd = Xr.mean(0, dtype=np.float64), Xr.std(0, dtype=np.float64); sd[sd < 1e-12] = 1; mu, sd = mu.astype(np.float32), sd.astype(np.float32); del Xr
cat = lambda f: torch.from_dlpack(np.concatenate([f(nm) for nm in S])).to(dev)
Xt = cat(lambda nm: ((S[nm]['X'][S[nm]['part'] == 0] - mu) / sd)); yt = cat(lambda nm: S[nm]['y'][S[nm]['part'] == 0].astype(np.int64)); wt = cat(lambda nm: W[nm][S[nm]['part'] == 0]); wt = wt / wt.mean()
V = {}
for nm in S:
    v = np.nonzero(S[nm]['part'] == 1)[0]; v = v if len(v) < 3000000 else np.random.default_rng(3).choice(v, 3000000, replace=False); V[nm] = (torch.from_dlpack(np.ascontiguousarray((S[nm]['X'][v] - mu) / sd)).to(dev), torch.from_dlpack(S[nm]['y'][v].astype(np.int64)).to(dev), torch.from_dlpack(W[nm][v].copy()).to(dev))
info = {nm: np.bincount(S[nm]['y'][S[nm]['part'] == 0], minlength=3).tolist() for nm in S}; del S, W
log(f'{len(names)} inputs, train rows {len(yt)}, val ' + str({k: len(v[1]) for k, v in V.items()}))
L = []; ni = len(names)
for _ in range(a.layers): L += [torch.nn.Linear(ni, a.hidden), torch.nn.ReLU()]; ni = a.hidden
model = torch.nn.Sequential(*L, torch.nn.Linear(ni, 3)).to(dev); opt = torch.optim.Adam(model.parameters(), lr=a.lr); n = len(yt); nb = int(n * a.epf / a.batch); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=a.epochs, eta_min=1e-5); ce = torch.nn.CrossEntropyLoss(reduction='none')
def auc(s, p):
    n1, n0 = int(p.sum()), int((~p).sum())
    if min(n1, n0) < 500: return float('nan')
    o = torch.argsort(s); r = torch.empty(len(s), dtype=torch.float64, device=dev); r[o] = torch.arange(1, len(s) + 1, device=dev, dtype=torch.float64); return float((r[p].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
@torch.no_grad()
def ev():
    R = {}
    for nm, (x, y, w) in V.items():
        z = torch.cat([model(x[i:i + 1000000]) for i in range(0, len(x), 1000000)]); p, d = y != 2, y != 1; R[nm] = (auc((z[:, 1] - z[:, 0])[p], (y == 1)[p]), auc((z[:, 2] - z[:, 0])[d], (y == 2)[d]), float((ce(z, y) * w).sum(dtype=torch.float64) / w.sum(dtype=torch.float64)))
    return R
best, st, be, hist = -1e9, None, -1, []; every = max(1, a.epochs // 60)
for ep in range(a.epochs):
    perm = torch.randint(0, n, (nb * a.batch,), device=dev) if a.epf < 1 else torch.randperm(n, device=dev); tl = torch.zeros((), device=dev)
    for i in range(nb):
        k = perm[i * a.batch:(i + 1) * a.batch]; loss = (ce(model(Xt[k]), yt[k]) * wt[k]).mean(); opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); tl += loss.detach()
    sch.step()
    if ep % every == every - 1 or ep == a.epochs - 1:
        R = ev(); sel = np.nanmin([v for r in R.values() for v in r[:2]]) if a.sel == 'auc' else (-R[a.ref][2] if a.sel == 'loss' else ep); hist.append((ep, float(tl) / nb, sel, R))
        if sel > best: best, be, st = sel, ep, {k: v.detach().clone() for k, v in model.state_dict().items()}
        if len(hist) % 6 == 1 or ep == a.epochs - 1: log(f'ep {ep} loss {float(tl) / nb:.5f} sel {sel:.5f} best {best:.5f}@{be} | ' + ' '.join(f'{k} P{v[0]:.4f} D{v[1]:.4f} L{v[2]:.5f}' for k, v in R.items()))
os.makedirs(out, exist_ok=True); torch.save(dict(state=st, names=names, mu=mu.tolist(), sd=sd.tolist(), hidden=a.hidden, layers=a.layers, args=vars(a), best=best, best_epoch=be, hist=hist, info=info), out + f'/{a.tag}.pt'); log(f'saved {a.tag}: best {best:.5f} at epoch {be}')
