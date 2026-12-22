"""left.py <out txt tag> <net tags...>: T3s left over by today's candidates, kept as candidates of their own: hand cut against networks at the same fakes per event.
Fakes: RelVal ttbar PU200, held-out file (MTV: no in-time match). Gains: particles without a true candidate today, non-HOS events."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ev import *
tag, tags = sys.argv[1], sys.argv[2:]; m = lambda M: (M[:, 4] & 2) > 0; dev = os.environ.get('DEV', 'cuda:0')
P = {n: pool(n) for n in ('RV', 'ttbar', 'qcd')}
print('events: ' + ', '.join(f"{n} {d['nev']}" for n, d in P.items()) + '; leftover T3s/ev (of them passing today\'s network): ' + ', '.join(f"{n} {len(d['X']) / d['nev']:.0f} ({d['on'].sum() / d['nev']:.0f})" for n, d in P.items()))
d = P['RV']; print(f"RelVal candidates today/ev {len(d['tc']) / d['nev']:.0f}, fake {(d['tc'][:, 2] == 0).sum() / d['nev']:.1f}; leftover fakes/ev {d['fake'].sum() / d['nev']:.0f}, true in-time {d['bx0'].sum() / d['nev']:.0f}")
_o = lambda x, p: np.log(np.maximum(x, 1e-12) / np.maximum(p[:, 0], 1e-12))
SC = {**{f'c{c}': (lambda p, c=c: np.log(np.maximum(p[:, 2], 1e-12) / np.maximum(p[:, 0] + c * p[:, 1], 1e-12))) for c in (0.03, 0.1, 0.3, 1)}, 'disp': lambda p: p[:, 2], 'true': lambda p: _o(p[:, 1] + p[:, 2], p), 'dF': lambda p: _o(p[:, 2], p), 'mix': lambda p: _o(p[:, 2] + 0.2 * p[:, 1], p)}
arms = {}
OV = {n: (d['M'][:, 4] >> 2) < 2 if os.environ.get('STRICT') else np.ones(len(d['on']), bool) for n, d in P.items()}  # STRICT: lane route's overlap rule, dropped with 2 or more hits on any candidate
if os.environ.get('STRICT'): print('overlap rule: dropped with >= 2 hits on any candidate')
def top(s, pre, nf=500):
    """only the T3s above the score of the 500th fake per event before the cleaning: lower ones cannot change the result"""
    f = s['RV'][pre['RV'] & P['RV']['fake']]; k = nf * P['RV']['nev']; c = np.partition(f, len(f) - k)[len(f) - k]; return Cand(P, {n: pre[n] & (s[n] > c) for n in s}, s, s)
for pl in (1.2, 1.5): arms[f'hand cut pull<{pl}'] = Cand(P, {n: d['on'] & OV[n] & (d['pull'] < pl) for n, d in P.items()}, {n: -d['mdW'] for n, d in P.items()}, {n: d['S'][:, 2] for n, d in P.items()})
for t in tags:
    nt = Net(t, dev); o = {n: nt(d) for n, d in P.items()}
    for pool in (os.environ.get('POOLS', 'pass').split(',')):
        pre = {n: OV[n] & (d['on'] if pool == 'pass' else np.ones(len(d['on']), bool)) for n, d in P.items()}
        for sn, sf in [(k, v) for k, v in SC.items() if k in os.environ.get('SCORES', 'true,dF').split(',')]: arms[f'{t} {pool} {sn}'] = top({n: sf(p) for n, p in o.items()}, pre)
BA = ((2.5, 10), (10, 30), (30, 60), (2.5, 60)); PT = ((0.9, 2), (2, 10), (10, 1e9)); R = {}
def line(nm, c, cut, act):
    o = []; h = {n: c.hit(n, cut) for n in P}; x = P['RV']; a = h['RV'][1]; f = x['fake'][a].sum() / x['nev']; tr = a[~x['fake'][a]]; dup = (~x['noTC'][x['row'][tr]]).sum() / x['nev']
    o.append(f"{nm:32s} | {f:5.1f} ({'/'.join(f'{(x['fake'][a] & (x['grp'][a] == q)).sum() / x['nev']:.0f}' for q in range(3))}) dup {dup:4.1f} new {len(tr) / x['nev'] - dup:5.1f}"); R[nm] = {n: h[n][0] for n in P}
    for n in ('ttbar', 'qcd', 'RV'): x = P[n]; g = h[n][0] & x['noTC']; o.append(f"{n} " + ' '.join(pm((g & band(x, *b)).sum(), band(x, *b).sum()) for b in BA))
    for n in ('ttbar', 'qcd'): x = P[n]; g = h[n][0] & x['noTC']; s = x['sim'][:, 2]; o.append(f"prompt {n} " + ' '.join(pm((g & x['denP'] & (s >= b[0]) & (s < b[1])).sum(), (x['denP'] & (s >= b[0]) & (s < b[1])).sum()) for b in PT))
    x = P['qcd']; a = h['qcd'][1]; o.append(f"qcd unmatched/ev {(x['row'][a] < 0).sum() / x['nev']:.1f}, T3 pT>10 {((x['row'][a] < 0) & (x['pt'][a] > 10)).sum() / x['nev']:.2f}; ttbar unmatched/ev {(P['ttbar']['row'][h['ttbar'][1]] < 0).sum() / P['ttbar']['nev']:.1f}")
    return ' | '.join(o)
for n in ('ttbar', 'qcd', 'RV'): x = P[n]; print(f"without a candidate today, {n}: " + ', '.join(f"{b[0]}-{b[1]} cm {pm((x['noTC'] & band(x, *b)).sum(), band(x, *b).sum())} of {band(x, *b).sum()}" for b in BA) + '; prompt ' + ', '.join(f"pT {b[0]}-{b[1]:g}: {pm((x['noTC'] & x['denP'] & (x['sim'][:, 2] >= b[0]) & (x['sim'][:, 2] < b[1])).sum(), (x['denP'] & (x['sim'][:, 2] >= b[0]) & (x['sim'][:, 2] < b[1])).sum())}" for b in PT))
print('\ncolumns: fakes/ev RelVal (by start B1/B2, B3/B4, endcap), duplicates and new true in-time T3s/ev | gains in points for vxy 2.5-10, 10-30, 30-60, 2.5-60 cm: ttbar | qcd | RelVal ttbar | prompt (vxy < 2.5) pT 0.9-2, 2-10, > 10 GeV')
import json
for b in [int(x) for x in os.environ.get('BUDS', '5,10,17,30,60,100').split(',')]:
    print(f'\n#### {b} fakes per event, split over the start groups chosen for the ttbar gain at 2.5-60 cm')
    for nm, c in arms.items(): cut, o = c.best(b, 'ttbar'); print(line(nm, c, cut, o))
    h0 = R['hand cut pull<1.2']
    for nm in arms:
        if not nm.startswith('hand'):
            o = []
            for n in ('ttbar', 'qcd', 'RV'):
                x = P[n]
                for bb in BA: k = band(x, *bb) & x['noTC']; N_ = band(x, *bb).sum(); g, l = (R[nm][n] & ~h0[n] & k).sum(), (~R[nm][n] & h0[n] & k).sum(); o.append(f'{100 * (g - l) / N_:+5.2f}+-{100 * np.sqrt(max(g + l, 1)) / N_:4.2f}')
            print(f'     DIFF to hand cut 1.2, {nm}: ' + ' / '.join(' '.join(o[4 * i:4 * i + 4]) for i in range(3)))
    print(f'     -- one cut for all start groups')
    for nm, c in arms.items() if not os.environ.get('NO1') else (): print(line(nm + ' 1cut', c, c.one(b), None))
