"""crea.py <net tags...>: the creation cut. All T3s with the network off; per bin (pT 5 GeV x |eta1|, the bins of today's working points) the cut of each network is set to
today's number of fakes in RelVal; true T3s kept (signal particles pT > 0.9). Second table: fakes left when the cut keeps today's fraction of true T3s per bin."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['POOLS'] = 'all'; from ev import *
dev = os.environ.get('DEV', 'cuda:0'); P = {'RV': load(['rv3000/c[012].npz']), 'ttbar': load(['d121b_ttbar/c*.npz']), 'qcd': load(['d121b_qcd/c[01].npz'])}
print('events ' + ', '.join(f"{n} {d['nev']}" for n, d in P.items()) + '; T3s/ev without network ' + ', '.join(f"{n} {len(d['ent']) / d['nev']:.0f}" for n, d in P.items()) + '; with today\'s ' + ', '.join(f"{n} {d['on'].sum() / d['nev']:.0f}" for n, d in P.items()))
for d in P.values(): d['bin'] = (d['pt'] > 5) * 10 + np.minimum((d['eta'] * 4).astype(int), 9); r = np.maximum(d['row'], 0); d['tpt'] = np.where(d['true'], d['sim'][r, 2], 0); d['sig'] = d['bx0'] & d['den'][r]
x = P['RV']; R = {"today's network": {n: d['on'] for n, d in P.items()}}; K = {}
good = {n: d['bx0'] & (d['tpt'] > 0.85) for n, d in P.items()}
for t in sys.argv[1:]:
    nt = Net(t, dev); o = {n: nt(d) for n, d in P.items()}
    for sn, a in (('P+D', 1.), ('D+.3P', .3)):
        s = {n: np.log(np.maximum(p[:, 2] + a * p[:, 1], 1e-12) / np.maximum(p[:, 0], 1e-12)) for n, p in o.items()}; cf, ct = np.zeros(20), np.zeros(20)
        for b in range(20):
            m = x['bin'] == b; f = np.sort(s['RV'][m & x['fake']])[::-1]; k = int((x['on'] & m & x['fake']).sum()); cf[b] = f[min(k, len(f) - 1)]; g = np.sort(s['RV'][m & good['RV']])[::-1]; k = int((x['on'] & m & good['RV']).sum()); ct[b] = g[min(k, len(g) - 1)] if len(g) else 0
        R[f'{t} {sn}'] = {n: s[n] > cf[d['bin']] for n, d in P.items()}; K[f'{t} {sn}'] = {n: s[n] > ct[d['bin']] for n, d in P.items()}
def row(q, w): return ' '.join(f'{100 * q[w].mean():6.2f}' for _ in (0,))
cats = [('prompt', lambda d: d['sig'] & (d['vxy'] < 1)), ('prompt pT 0.9-2', lambda d: d['sig'] & (d['vxy'] < 1) & (d['tpt'] < 2)), ('prompt pT 2-10', lambda d: d['sig'] & (d['vxy'] < 1) & (d['tpt'] >= 2) & (d['tpt'] < 10)), ('prompt pT > 10', lambda d: d['sig'] & (d['vxy'] < 1) & (d['tpt'] >= 10)), ('vxy 1-10', lambda d: d['sig'] & (d['vxy'] >= 1) & (d['vxy'] < 10)), ('vxy 10-30', lambda d: d['sig'] & (d['vxy'] >= 10) & (d['vxy'] < 30)), ('vxy 30-60', lambda d: d['sig'] & (d['vxy'] >= 30)), ('displ. |eta|<1', lambda d: d['sig'] & (d['vxy'] >= 1) & (d['eta'] < 1)), ('displ. |eta|>1', lambda d: d['sig'] & (d['vxy'] >= 1) & (d['eta'] >= 1)), ('leftover, vxy>2.5', lambda d: d['sig'] & d['left'] & (d['vxy'] >= 2.5))]
W = {n: [f(d) for _, f in cats] for n, d in P.items()}
print('\ntrue signal T3s kept, %, at today\'s fakes per bin (binomial error of a cell: see n)\n' + ' ' * 26 + ' '.join(f'{c[:17]:>17s}' for c, _ in cats) + '   all T3s/ev  fakes/ev RelVal')
for n in ('ttbar', 'qcd'):
    d = P[n]; print(f'{n}: n ' + ' ' * 18 + ' '.join(f'{w.sum():17d}' for w in W[n]))
    for a, r in R.items(): print(f'{a:26s}' + ' '.join(f'{100 * r[n][w].mean():17.2f}' for w in W[n]) + f"   {r[n].sum() / d['nev']:9.0f} {(r['RV'] & x['fake']).sum() / x['nev']:9.0f}")
print("\ncut set to today's kept fraction of true T3s (in time, pT > 0.85) per bin in RelVal: T3s per event left, fakes per event (RelVal), change")
b = R["today's network"]; print(f"{'today':26s}" + ' '.join(f"{n} {b[n].sum() / d['nev']:8.0f}" for n, d in P.items()) + f"  fakes {(b['RV'] & x['fake']).sum() / x['nev']:8.0f}")
for a, r in K.items(): print(f'{a:26s}' + ' '.join(f"{n} {r[n].sum() / d['nev']:8.0f}" for n, d in P.items()) + f"  fakes {(r['RV'] & x['fake']).sum() / x['nev']:8.0f} ({100 * ((r['RV'] & x['fake']).sum() / (b['RV'] & x['fake']).sum() - 1):+.0f} %) | kept ttbar " + ' '.join(f'{100 * r["ttbar"][w].mean():6.2f}' for w in W['ttbar']) + ' | qcd ' + ' '.join(f'{100 * r["qcd"][w].mean():6.2f}' for w in W['qcd']))
# front cut on the MD direction alone
print('\nMD-direction cut alone in front (max |pull| < c): % of true kept (columns as above) | all T3s removed')
for c in (3, 4, 6, 8, 10, 15): print(f'pull < {c:2d}: ttbar ' + ' '.join(f"{100 * (P['ttbar']['pull'][w] < c).mean():6.2f}" for w in W['ttbar']) + ' | qcd ' + ' '.join(f"{100 * (P['qcd']['pull'][w] < c).mean():6.2f}" for w in W['qcd']) + ' | removed RelVal, ttbar, qcd: ' + ' '.join(f"{100 * (d['pull'] >= c).mean():.1f}" for d in P.values()) + f" | of T3s passing today's network {100 * (x['pull'][x['on']] >= c).mean():.1f}")
