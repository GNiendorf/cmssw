"""v1.py <net> [fraction of today's fakes ...]: first C++ version. Output-bias offsets that align the new scores with today's ones (they are inputs of the T5 and T4 networks),
and the creation table 1 - P(fake) > kWp per bin (today's bins) at a fraction of today's fakes; true T3s kept in ttbar and QCD next to today's."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['POOLS'] = 'all'; from ev import *; import json
t = sys.argv[1]; FF = [float(x) for x in sys.argv[2:]] or [1, .9, .8, .7, .6, .5]
P = {'RV': load(['rv3000/c[012].npz']), 'ttbar': load(['d121b_ttbar/c*.npz']), 'qcd': load(['d121b_qcd/c[01].npz'])}; nt = Net(t, os.environ.get('DEV', 'cuda:1')); O = {n: nt(d) for n, d in P.items()}; x = P['RV']
# offsets a (prompt), b (displaced): cross entropy of the shifted new scores against today's scores, T3s that pass today's cut
z = np.log(np.maximum(O['RV'][x['on']], 1e-12)); s = x['S'][x['on']].astype(np.float64); print('stored scores: rows', len(s), 'not finite', int((~np.isfinite(s)).any(1).sum()), 'sum min/max', np.nanmin(s.sum(1)), np.nanmax(s.sum(1))); s = np.nan_to_num(s); off = np.zeros(3)
def sm(z, off): q = z + off; q = np.exp(q - q.max(1, keepdims=True)); return q / q.sum(1, keepdims=True)
for it in range(60):
    q = sm(z, off); g = (q - s).mean(0)[1:]; H = np.array([[(q[:, 1] * (1 - q[:, 1])).mean(), -(q[:, 1] * q[:, 2]).mean()], [-(q[:, 1] * q[:, 2]).mean(), (q[:, 2] * (1 - q[:, 2])).mean()]]); d = np.clip(np.linalg.solve(H + 1e-9 * np.eye(2), g), -.5, .5); off[1:] -= d
    if np.abs(d).max() < 1e-9: break
print('offsets prompt, displaced', off[1:], '| mean scores fake prompt displaced: today', s.mean(0).round(4), 'new', sm(z, 0 * off).mean(0).round(4), 'shifted', sm(z, off).mean(0).round(4))
for c, m in (('fake', x['fake'][x['on']]), ('true prompt', x['bx0'][x['on']] & (x['vxy'][x['on']] < 1)), ('true displaced', x['bx0'][x['on']] & (x['vxy'][x['on']] >= 1))): print(f'  {c}: today', s[m].mean(0).round(3), 'new', sm(z, 0 * off)[m].mean(0).round(3), 'shifted', sm(z, off)[m].mean(0).round(3))
for d in P.values(): d['bin'] = (d['pt'] > 5) * 10 + np.minimum((d['eta'] * 4).astype(int), 9); r = np.maximum(d['row'], 0); d['tpt'] = np.where(d['true'], d['sim'][r, 2], 0); d['sig'] = d['bx0'] & d['den'][r]
cats = [('prompt', lambda d: d['sig'] & (d['vxy'] < 1)), ('p 0.9-2', lambda d: d['sig'] & (d['vxy'] < 1) & (d['tpt'] < 2)), ('p 2-10', lambda d: d['sig'] & (d['vxy'] < 1) & (d['tpt'] >= 2) & (d['tpt'] < 10)), ('p > 10', lambda d: d['sig'] & (d['vxy'] < 1) & (d['tpt'] >= 10)), ('v 1-10', lambda d: d['sig'] & (d['vxy'] >= 1) & (d['vxy'] < 10)), ('v 10-30', lambda d: d['sig'] & (d['vxy'] >= 10) & (d['vxy'] < 30)), ('v 30-60', lambda d: d['sig'] & (d['vxy'] >= 30))]
W = {n: [f(d) for _, f in cats] for n, d in P.items()}; print(' ' * 24 + 'ttbar ' + ' '.join(f'{c:>7s}' for c, _ in cats) + '  | qcd ' + ' '.join(f'{c:>7s}' for c, _ in cats) + ' | T3s/ev RelVal ttbar qcd, fakes RelVal')
def row(nm, k): print(f'{nm:24s}      ' + ' '.join(f'{100 * k["ttbar"][w].mean():7.2f}' for w in W['ttbar']) + '  |     ' + ' '.join(f'{100 * k["qcd"][w].mean():7.2f}' for w in W['qcd']) + ' | ' + ' '.join(f"{k[n].sum() / P[n]['nev']:.0f}" for n in P) + f" {(k['RV'] & x['fake']).sum() / x['nev']:.0f}")
row('today', {n: d['on'] for n, d in P.items()}); out = {}
for nm, o in (('unshifted', 0 * off), ('shifted', off)):
    sc = {n: 1 - sm(np.log(np.maximum(p, 1e-12)), o)[:, 0] for n, p in O.items()}
    for f in FF:
        c = np.zeros(20)
        for b in range(20): m = x['bin'] == b; v = np.sort(sc['RV'][m & x['fake']])[::-1]; k = int(f * (x['on'] & m & x['fake']).sum()); c[b] = v[min(k, len(v) - 1)]
        k = {n: sc[n] > c[d['bin']] for n, d in P.items()}; row(f'{nm} {f:g} x fakes', k); out[f'{nm}_{f:g}'] = c.reshape(2, 10).tolist()
json.dump(dict(net=t, offsets=off.tolist(), tables=out), open(N + f'/ana/v1_{t}.json', 'w'), indent=1)
