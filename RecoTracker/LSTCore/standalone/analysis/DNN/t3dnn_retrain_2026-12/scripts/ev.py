"""ev.py: common evaluation helpers. Pools of T3s (rows of prep.py), networks of trn.py, leftover candidates against a fake budget, creation at today's fakes."""
import sys, os, glob, numpy as np, torch
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, N + '/scripts'); import fx
FR = (0, 1, 2, 3, 5, 7, 10, 13, 17, 23, 30, 40, 50, 60, 75, 100); GN = ('B1/B2', 'B3/B4', 'endcap'); BUD = (5, 10, 17, 30, 60, 100)
ONLY_ON = os.environ.get('POOLS', 'pass') == 'pass'  # the pool of T3s that pass today's creation cut
def pool(name):
    """leftover T3s of one evaluation sample, cached as npy files"""
    if ONLY_ON and os.path.exists(N + f'/samples/npz/on_{name}_nev.npy'): b = N + f'/samples/npz/on_{name}_'; return derive({k: np.load(b + k + '.npy') for k in ('X', 'S', 'M', 'sim', 'tc')} | {'nev': int(np.load(b + 'nev.npy'))})
    P = {'RV': ['rv3000/c*.npz'], 'ttbar': ['d121a_ttbar/c*.npz', 'd121b_ttbar/c*.npz'], 'qcd': ['d121a_qcd/c*.npz', 'd121b_qcd/c*.npz']}[name]; b = N + f'/samples/npz/left_{name}_'
    if not os.path.exists(b + 'nev.npy'):
        d = load(P, lambda M: (M[:, 4] & 2) > 0, raw=True)
        for k in ('X', 'S', 'M', 'sim', 'tc', 'nev'): np.save(b + k + '.npy', d[k])
    return derive({k: np.load(b + k + '.npy') for k in ('X', 'S', 'M', 'sim', 'tc')} | {'nev': int(np.load(b + 'nev.npy'))})
def load(pats, mask=None, maxev=None, raw=False):
    """concatenated rows of several npz patterns; entries made unique; sim row index made global"""
    X, S, M, SIM, TC, ne, oe, os_ = [], [], [], [], [], 0, 0, 0
    for p in pats:
        for f in sorted(glob.glob(N + '/samples/npz/' + p)):
            z = np.load(f); m = z['M']; ent = z['entries']
            sel = np.ones(len(m), bool) if mask is None else mask(m)
            m = m[sel].copy(); idx = np.searchsorted(ent, m[:, 0]) + oe; m[:, 0] = idx; m[:, 2] = np.where(m[:, 2] >= 0, m[:, 2] + os_, -1); s = z['sim'].copy(); s[:, 0] = np.searchsorted(ent, s[:, 0]) + oe; t = z['tc'].copy(); t[:, 0] = np.searchsorted(ent, t[:, 0]) + oe
            X.append(z['X'][sel]); S.append(z['S'][sel]); M.append(m); SIM.append(s); TC.append(t); oe += len(ent); os_ += len(s)
            if maxev and oe >= maxev: break
    d = dict(X=np.concatenate(X), S=np.concatenate(S), M=np.concatenate(M), sim=np.concatenate(SIM), tc=np.concatenate(TC), nev=oe); return d if raw else derive(d)
def derive(d):
    s = d['sim']; r = d['M'][:, 2]; d['row'] = r; d['ent'] = d['M'][:, 0]
    d['true'] = r >= 0; d['bx0'] = (r >= 0) & (s[np.maximum(r, 0), 9] == 0); d['fake'] = ~d['bx0']; d['vxy'] = np.where(r >= 0, s[np.maximum(r, 0), 5], -1); l0 = d['M'][:, 1] & 15; d['l0'] = l0; d['grp'] = np.where(l0 <= 2, 0, np.where(l0 <= 4, 1, 2))
    d['pull'] = np.abs(d['X'][:, 14:17]).max(1); d['mdW'] = -np.log(np.maximum(1 - np.abs(d['X'][:, 14:17]) * 0.40824829, .05)).mean(1); d['pt'] = 2 * 2.99792458e-3 * 1.9 * 10**d['X'][:, 12]; d['eta'] = d['X'][:, 0] * 2.5; d['on'] = (d['M'][:, 4] & 1) > 0; d['left'] = (d['M'][:, 4] & 2) > 0; d['md'] = d['M'][:, 5:8]
    sg = (s[:, 8] == 0) & (s[:, 9] == 0) & (s[:, 7] != 0) & (np.abs(s[:, 6]) < 30); d['den'] = sg & (s[:, 2] > 0.9) & (np.abs(s[:, 3]) < 3.5) & (s[:, 5] < 60); d['denP'] = d['den'] & (np.abs(s[:, 3]) < 2.5) & (s[:, 5] < 2.5); d['noTC'] = s[:, 11] == 0
    return d
class Net:
    def __init__(self, tag, dev='cuda:0'):
        p = tag if tag.endswith('.pt') else N + f'/models/{tag}.pt'; q = torch.load(p, map_location=dev, weights_only=False); self.names, self.mu, self.sd, self.dev, self.tag = q['names'], np.array(q['mu'], np.float32), np.array(q['sd'], np.float32), dev, tag
        L, ni = [], len(self.names)
        for _ in range(q['layers']): L += [torch.nn.Linear(ni, q['hidden']), torch.nn.ReLU()]; ni = q['hidden']
        self.m = torch.nn.Sequential(*L, torch.nn.Linear(ni, 3)).to(dev); self.m.load_state_dict(q['state'])
    @torch.no_grad()
    def __call__(self, d):
        o = []; X, lay = d['X'], d['M'][:, 1]
        for i in range(0, len(X), 2000000):
            x = np.ascontiguousarray((fx.build(X[i:i + 2000000], lay[i:i + 2000000], self.names) - self.mu) / self.sd); o.append(np.array(np.from_dlpack(torch.softmax(self.m(torch.from_dlpack(x).to(self.dev)), 1).cpu())))
        o = np.concatenate(o); o[~np.isfinite(o).all(1)] = (1, 0, 0); return o
def greedy(evt, md, score):
    """best score first, one T3 per mini-doublet"""
    n = len(score); order = np.lexsort((np.arange(n), -score)); rank = np.empty(n, np.int64); rank[order] = np.arange(n)
    _, inv = np.unique(evt[:, None].astype(np.int64) * (1 << 32) + md, return_inverse=True); inv = inv.reshape(-1, 3); nm = inv.max() + 1 if n else 0; keep = np.zeros(n, bool); alive = np.arange(n)
    while len(alive):
        best = np.full(nm, n, np.int64)
        for k in range(3): np.minimum.at(best, inv[alive, k], rank[alive])
        win = (best[inv[alive]] == rank[alive, None]).all(1); keep[alive[win]] = True; used = np.zeros(nm, bool); used[inv[alive[win]].ravel()] = True; alive = alive[~win]; alive = alive[~used[inv[alive]].any(1)]
    return keep
def sub(d, m): return {k: (v[m] if isinstance(v, np.ndarray) and len(v) == len(m) else v) for k, v in d.items()}
def band(d, a, b): s = d['sim']; return d['den'] & (s[:, 5] >= a) & (s[:, 5] < b)
def pm(k, n): return f"{100 * k / max(n, 1):5.2f}+-{100 * np.sqrt(max(k, 1)) / max(n, 1):4.2f}"
class Cand:
    """T3 candidates kept from pools {name: dict} with a pre-cut, a cleaning order and a cut score; budgets counted in pool RV"""
    def __init__(self, P, pre, order, score, rv='RV', fr=FR):
        self.P = P; self.k = {}; self.sc = {}; self.fr = fr
        for n, d in P.items(): i = np.nonzero(pre[n])[0]; self.k[n] = i[greedy(d['ent'][i], d['md'][i], order[n][i])]; self.sc[n] = score[n][self.k[n]]
        d = P[rv]; k = self.k[rv]; f, g, s, ne = d['fake'][k], d['grp'][k], self.sc[rv], d['nev']; self.cut = np.full((3, len(fr)), np.inf); self.act = np.zeros((3, len(fr)))
        self.f1 = np.sort(s[f])[::-1]; self.ne = ne
        for q in range(3):
            sf = np.sort(s[f & (g == q)])[::-1]
            for j, b in enumerate(fr):
                if b: self.cut[q, j] = sf[int(b * ne)] if b * ne < len(sf) else -np.inf
                self.act[q, j] = (sf > self.cut[q, j]).sum() / ne
        self.need = {}
        for n, d in P.items():
            k = self.k[n]; r, g, s = d['row'][k], d['grp'][k], self.sc[n]; nd = np.full((3, len(d['sim'])), 99)
            for q in range(3):
                for j in range(len(fr) - 1, 0, -1): m = (g == q) & (s > self.cut[q, j]) & (r >= 0); nd[q, r[m]] = j
            self.need[n] = nd
    def best(self, bud, obj, a=2.5, b=60):
        """split of the budget over the start groups with the largest gain on pool obj"""
        d = self.P[obj]; n = self.need[obj][:, band(d, a, b) & d['noTC']]; F = range(len(self.fr)); o = None
        K = len(self.fr); m = np.minimum(n, K); h = np.zeros((K + 1,) * 3, np.int64); np.add.at(h, (m[0], m[1], m[2]), 1); u = h
        for ax in range(3): u = np.flip(np.cumsum(np.flip(u, ax), ax), ax)
        got = m.shape[1] - u[1:, 1:, 1:]; act = self.act[0][:, None, None] + self.act[1][None, :, None] + self.act[2][None, None, :]; got = np.where(act <= bud * 1.02, got, -1); i, j, l = np.unravel_index(np.argmax(got), got.shape); o = (got[i, j, l], i, j, l, act[i, j, l])
        return np.array([self.cut[0, o[1]], self.cut[1, o[2]], self.cut[2, o[3]]]), o[1:]
    def one(self, bud): c = self.f1[min(int(bud * self.ne), len(self.f1) - 1)]; return np.full(3, c)
    def hit(self, n, cut):
        """per sim row: matched by an accepted T3; accepted rows of the pool"""
        d = self.P[n]; k = self.k[n]; a = self.sc[n] > cut[d['grp'][k]]; h = np.zeros(len(d['sim']), bool); r = d['row'][k][a]; h[r[r >= 0]] = True; return h, k[a]
