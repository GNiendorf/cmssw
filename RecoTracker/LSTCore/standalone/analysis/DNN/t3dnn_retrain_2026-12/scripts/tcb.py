"""tc.py <arm dir>: LST track candidates of an arm (first argument) against another arm (second argument, column "today"), same events, paired. Efficiency (event 0, in time, charged, |vz| < 30), fakes and duplicates per event, by candidate type."""
import sys, glob, os, numpy as np, uproot, awkward as ak
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); arm = sys.argv[1]; SETS = {'RelVal': ['rv3000'], 'ttbar': ['d121a_ttbar', 'd121b_ttbar'], 'qcd': ['d121a_qcd', 'd121b_qcd']}
BR = ['sim_pt', 'sim_eta', 'sim_phi', 'sim_q', 'sim_event', 'sim_bunchCrossing', 'sim_vz', 'sim_vtxperp', 'sim_tcIdxAll', 'tc_type', 'tc_isFake', 'tc_isDuplicate', 'tc_pt', 'tc_eta', 'sim_trkNtupIdx']; TY = {7: 'pT5', 5: 'pT3', 4: 'T5', 8: 'pLS', 9: 'T4', 10: 'T3'}
def rd(p):
    a = uproot.open(p)['tree'].arrays(BR); k = [hash((len(q),) + tuple(np.round(np.array(q[:5].tolist()), 4))) for q in a['sim_pt']]; return a[np.argsort(k)], np.sort(k)
def core(x):
    # jet core: prompt track within 0.03 of the pT-weighted axis of the hard-scatter charged tracks in a cone of 0.1 that hold > 100 GeV
    m = (x['sim_event'] == 0) & (x['sim_bunchCrossing'] == 0) & (x['sim_q'] != 0) & (x['sim_pt'] > 0.9) & (x['sim_vtxperp'] < 2.5); out = []
    for e in range(len(x)):
        pt, eta, ph, k = (np.array(x[c][e].tolist(), float) for c in ('sim_pt', 'sim_eta', 'sim_phi', 'sim_q')); u = np.array(m[e].tolist(), bool); r = np.zeros(len(pt), bool); i = np.where(u)[0]
        if len(i):
            de = eta[i][:, None] - eta[i]; dp = np.remainder(ph[i][:, None] - ph[i] + np.pi, 2 * np.pi) - np.pi; w = (de ** 2 + dp ** 2 < 0.01) * pt[i]; S = w.sum(1)
            r[i] = (S > 100) & (np.hypot((w * de).sum(1) / S, (w * dp).sum(1) / S) < 0.03)
        out.append(r)
    return ak.Array(out)
BINS = [('prompt .9-2', lambda s: (s['v'] < 2.5) & (s['pt'] < 2)), ('prompt 2-10', lambda s: (s['v'] < 2.5) & (s['pt'] >= 2) & (s['pt'] < 10)), ('prompt >10', lambda s: (s['v'] < 2.5) & (s['pt'] >= 10)), ('jet core', lambda s: s['core'] > 0), ('jet core >10', lambda s: (s['core'] > 0) & (s['pt'] >= 10)), ('prompt all', lambda s: s['v'] < 2.5), ('2.5-10 cm', lambda s: (s['v'] >= 2.5) & (s['v'] < 10)), ('10-30 cm', lambda s: (s['v'] >= 10) & (s['v'] < 30)), ('30-60 cm', lambda s: (s['v'] >= 30) & (s['v'] < 60)), ('2.5-60 cm', lambda s: (s['v'] >= 2.5) & (s['v'] < 60))]
for nm, ds in SETS.items():
    A = {k: [] for k in ('t', 'n')}; T = {'t': [], 'n': []}; S = {'v': [], 'pt': [], 'eta': [], 'core': []}; ne = 0
    for d in ds:
        for f in sorted(glob.glob(f'{N}/samples/{arm}/{d}/on_*.root')):
            g = f'{N}/samples/{sys.argv[2]}/{d}/{os.path.basename(f)}'
            if not os.path.exists(f + '.done') or not os.path.exists(g): print('missing', g); continue
            (n, kn), (t, kt) = rd(f), rd(g); assert len(kn) == len(kt) and (kn == kt).all(), (f, len(kn), len(kt)); ne += len(n)
            m = (t['sim_event'] == 0) & (t['sim_bunchCrossing'] == 0) & (t['sim_q'] != 0) & (abs(t['sim_vz']) < 30) & (t['sim_pt'] > 0.9) & (abs(t['sim_eta']) < 3.5); m = m & ((t['sim_vtxperp'] >= 2.5) | (abs(t['sim_eta']) < 2.5))
            for k, x in (('n', n), ('t', t)): A[k].append(ak.to_numpy(ak.flatten((ak.num(x['sim_tcIdxAll'], axis=2) > 0)[m]))); T[k].append(np.stack([ak.to_numpy(ak.flatten(x[c])).astype(float) for c in ('tc_type', 'tc_isFake', 'tc_isDuplicate', 'tc_pt')], 1))
            for q, c in (('v', 'sim_vtxperp'), ('pt', 'sim_pt'), ('eta', 'sim_eta')): S[q].append(ak.to_numpy(ak.flatten(t[c][m])))
            S['core'].append(ak.to_numpy(ak.flatten(core(t)[m])))
    if not ne: continue
    a, b = (np.concatenate(A[k]) for k in ('n', 't')); s = {k: np.concatenate(v) for k, v in S.items()}; T = {k: np.concatenate(v) for k, v in T.items()}; print(f'== {nm}, {ne} events')
    for l, f in BINS: m = f(s); g, h = (a & ~b & m).sum(), (~a & b & m).sum(); c = max(m.sum(), 1); print(f'  eff {l:12s} today {100 * b[m].mean():6.2f}  new {100 * a[m].mean():6.2f}  change {100 * (g - h) / c:+5.2f} +- {100 * np.sqrt(max(g + h, 1)) / c:.2f}  (n {c}, gained {g}, lost {h})')
    print('  per event          ' + ' '.join(f'{x:>15s}' for x in list(TY.values()) + ['all', 'all pT>10']))
    for l, w in (('candidates', lambda x: np.ones(len(x), bool)), ('fakes', lambda x: x[:, 1] > 0), ('duplicates', lambda x: x[:, 2] > 0)):
        o = [];
        for ty in list(TY) + [None, 'hi']: sel = lambda x: w(x) & ((x[:, 0] == ty) if isinstance(ty, int) else (x[:, 3] > 10 if ty == 'hi' else True)); o.append(f"{sel(T['t']).sum() / ne:7.1f}>{sel(T['n']).sum() / ne:7.1f}")
        print(f'  {l:18s} ' + ' '.join(o))
    print(f"  fake rate {100 * (T['t'][:, 1] > 0).mean():.2f} > {100 * (T['n'][:, 1] > 0).mean():.2f} %, duplicate rate {100 * (T['t'][:, 2] > 0).mean():.2f} > {100 * (T['n'][:, 2] > 0).mean():.2f} %")
