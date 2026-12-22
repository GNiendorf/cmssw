"""dup2.py <budgets> <nets...>: duplicates per event of the kept T3s by the type of the candidate their particle already has (RelVal), and gains, with today's overlap rule
(rule A: dropped with >= 3 hits on a candidate or >= 2 on a pT5 / pT3) and the stricter one (rule B: dropped with >= 2 hits on any candidate)."""
import sys, os; os.environ['POOLS'] = 'pass'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ev import *
B = [int(b) for b in sys.argv[1].split(',')]; P = {n: pool(n) for n in ('RV', 'ttbar', 'qcd')}; own = np.load(N + '/samples/npz/on_RV_own.npy'); d = P['RV']; ne = d['nev']; bit = {1: 'pT5', 2: 'pT3', 4: 'T5', 8: 'T4', 16: 'pLS'}
assert len(own) == len(d['sim']); strict = {n: (x['M'][:, 4] >> 2) < 2 for n, x in P.items()}
print('leftover T3s/ev that rule B drops in addition: ' + ', '.join(f"{n} fake {(~strict[n] & x['fake']).sum() / x['nev']:.0f} of {x['fake'].sum() / x['nev']:.0f}, true in time {(~strict[n] & x['bx0']).sum() / x['nev']:.0f} of {x['bx0'].sum() / x['nev']:.0f}" for n, x in P.items() if n == 'RV'))
def cand(kind, s, pre):
    if kind == 'hand': return Cand(P, pre, {n: -x['mdW'] for n, x in P.items()}, s)
    f = s['RV'][pre['RV'] & d['fake']]; c = np.partition(f, len(f) - 500 * ne)[len(f) - 500 * ne]; return Cand(P, {n: pre[n] & (s[n] > c) for n in s}, s, s)
A = {'hand cut': ('hand', {n: x['S'][:, 2] for n, x in P.items()}, {n: x['on'] & (x['pull'] < 1.2) for n, x in P.items()})}
for t in sys.argv[2:]:
    nt = Net(t, os.environ.get('DEV', 'cuda:1')); o = {n: nt(x) for n, x in P.items()}
    for sn, c in (('dF', 0), ('c0.1', .1), ('c0.3', .3)): A[f'{t} {sn}'] = ('net', {n: np.log(np.maximum(p[:, 2], 1e-12) / np.maximum(p[:, 0] + c * p[:, 1], 1e-12)) for n, p in o.items()}, {n: x['on'] for n, x in P.items()})
def line(nm, c, cut):
    h = {n: c.hit(n, cut) for n in P}; a = h['RV'][1]; tr = a[~d['fake'][a]]; r = d['row'][tr]; o = own[r]; q = c.sc['RV'][np.isin(c.k['RV'], tr)]; du = o > 0
    # further T3s of a particle without a candidate: all but the best one
    nr = r[~du]; extra = len(nr) - len(np.unique(nr)); T = {k: ((o == b)).sum() / ne for b, k in bit.items()}; mix = (du & ~np.isin(o, list(bit))).sum() / ne
    pv = d['sim'][r[du], 5]; g = {n: h[n][0] & P[n]['noTC'] for n in P}
    G = ' '.join(f"{pm((g[n] & band(P[n], 2.5, 60)).sum(), band(P[n], 2.5, 60).sum())}" for n in ('ttbar', 'qcd', 'RV')); x = P['qcd']; s = x['sim'][:, 2]; pp = x['denP'] & (s > 10)
    print(f"{nm:26s} fakes {d['fake'][a].sum() / ne:5.1f} | gain ttbar, QCD, RelVal {G} | QCD prompt pT>10 {pm((g['qcd'] & pp).sum(), pp.sum())} | dup {du.sum() / ne:5.1f}+-{np.sqrt(du.sum()) / ne:.1f}: T5 {T['T5']:.1f} pLS {T['pLS']:.1f} pT3 {T['pT3']:.1f} pT5 {T['pT5']:.1f} T4 {T['T4']:.1f} several types {mix:.1f}; another T3 {extra / ne:.1f} | dup particles prompt (vxy<1) {(pv < 1).mean():.2f} | new particles {len(np.unique(nr)) / ne:.1f}")
for b in B:
    print(f'\n#### {b} fakes per event')
    for nm, (k, s, pre) in A.items():
        cA = cand(k, s, pre); cut, _ = cA.best(b, 'ttbar'); line(nm + ' A', cA, cut); cB = cand(k, s, {n: pre[n] & strict[n] for n in pre}); line(nm + ' B same cut', cB, cut); cut, _ = cB.best(b, 'ttbar'); line(nm + ' B same fakes', cB, cut)
