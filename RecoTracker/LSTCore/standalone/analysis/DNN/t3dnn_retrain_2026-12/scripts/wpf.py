"""wpf.py <net tag of models/> <kWp header file>: working points of the leftover T3s for the final network (no bias offsets). Pool: network-off leftovers that pass the candidate's own creation table, stricter overlap rule.
Scores in terms of the C++ outputs F, P, D: T = 1 - F (the creation score), DF = D / (D + F), Cx = D / (D + F + k P) with k = 0.3 of the unshifted P."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['POOLS'] = 'all'; from ev import *
nt = Net(sys.argv[1], os.environ.get('DEV', 'cuda:1')); off = np.zeros(3); kP = 0.3
s = open(sys.argv[2]).read(); s = s[s.index('kWp['):]; wp = np.array([float(x) for x in re.findall(r'([\d.e+-]+)f', s[:s.index('};')])]).reshape(2, 10); print('creation table', wp.tolist(), 'kP', kP)
P = {n: pool(n) for n in ('RV', 'ttbar', 'qcd')}; SC = {'T': {}, 'DF': {}, 'Cx': {}}; pre = {}
for n, d in P.items():
    z = np.log(np.maximum(nt(d), 1e-30).astype(np.float64)) + off; q = np.exp(z - z.max(1, keepdims=True)); q /= q.sum(1, keepdims=True); F, Pr, D = q.T
    b = (d['pt'] > 5).astype(int), np.minimum((d['eta'] * 4).astype(int), 9); pre[n] = (1 - F > wp[b]) & ((d['M'][:, 4] >> 2) < 2)
    SC['T'][n] = np.log((D + Pr) / F); SC['DF'][n] = np.log(D / F); SC['Cx'][n] = np.log(D / (F + kP * Pr)); print(n, f"leftover T3s/ev {len(F) / d['nev']:.0f}, in the pool {pre[n].sum() / d['nev']:.0f}")
f2 = lambda c: np.exp(c); PT = ((0.9, 2), (2, 10), (10, 1e9))
hc = {n: d['on'] & ((d['M'][:, 4] >> 2) < 2) & (d['pull'] < 1.2) for n, d in P.items()}
arms = {'hand cut': (Cand(P, hc, {n: -d['mdW'] for n, d in P.items()}, {n: d['S'][:, 2] for n, d in P.items()}), lambda c: c)}
for k, v in SC.items(): arms[k] = (Cand(P, pre, v, v), f2)
print('thresholds = smallest ratio: T (P + D) / F, DF D / F, Cx D / (F + 0.3 P)'); print('columns: thresholds B1/B2, B3/B4, endcap | fakes/ev by group, duplicates, new trues | gains 2.5-60 cm ttbar, qcd, RelVal | prompt ttbar pT .9-2, 2-10, >10 | prompt qcd the same | qcd unmatched/ev, of them pT > 10')
for bud in (5, 10, 17, 30, 60, 100):
    print(f'\n#### {bud} fakes per event')
    for split in ('groups', 'one cut'):
        for nm, (c, f) in arms.items():
            cut = c.best(bud, 'ttbar')[0] if split == 'groups' else c.one(bud); x = P['RV']; _, a = c.hit('RV', cut); fk = x['fake'][a]; tr = a[~fk]; dup = (~x['noTC'][x['row'][tr]]).sum() / x['nev']; o = [f"{split:7s} {nm:8s} {' '.join(f'{f(v):.5f}' for v in cut)} | {fk.sum() / x['nev']:5.1f} ({'/'.join(f'{(fk & (x['grp'][a] == q)).sum() / x['nev']:.0f}' for q in range(3))}) dup {dup:4.1f} new {len(tr) / x['nev'] - dup:4.1f} | fakes by T3 pT <2, 2-5, 5-20, >20: {' '.join(f'{(fk & (x['pt'][a] >= l) & (x['pt'][a] < h)).sum() / x['nev']:.1f}' for l, h in ((0, 2), (2, 5), (5, 20), (20, 1e9)))}"]
            g = {n: c.hit(n, cut)[0] & P[n]['noTC'] for n in P}; o.append(' '.join(pm((g[n] & band(P[n], 2.5, 60)).sum(), band(P[n], 2.5, 60).sum()) for n in ('ttbar', 'qcd', 'RV')))
            for n in ('ttbar', 'qcd'): x = P[n]; p = x['sim'][:, 2]; o.append(' '.join(pm((g[n] & x['denP'] & (p >= l) & (p < h)).sum(), (x['denP'] & (p >= l) & (p < h)).sum()) for l, h in PT))
            x = P['qcd']; a = c.hit('qcd', cut)[1]; u = x['row'][a] < 0; o.append(f"{u.sum() / x['nev']:.1f} {(u & (x['pt'][a] > 10)).sum() / x['nev']:.2f}"); print(' | '.join(o))
