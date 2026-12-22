"""lost.py <arm>: type of the candidate that today's particles lose / the arm's particles gain, QCD prompt pT > 10 GeV, with the hardest-jet density proxy (other sim tracks within 0.1)"""
import sys; sys.argv = [sys.argv[0], sys.argv[1]]; import glob, os, numpy as np, uproot, awkward as ak
N = os.environ['LANE']; arm = sys.argv[1]; from collections import Counter; L, G, A = Counter(), Counter(), Counter(); TY = {7: 'pT5', 5: 'pT3', 4: 'T5', 8: 'pLS', 9: 'T4'}; B = ['sim_pt', 'sim_eta', 'sim_q', 'sim_event', 'sim_bunchCrossing', 'sim_vz', 'sim_vtxperp', 'sim_tcIdxAll', 'tc_type']
def rd(p): a = uproot.open(p)['tree'].arrays(B); k = [hash((len(q),) + tuple(np.round(np.array(q[:5].tolist()), 4))) for q in a['sim_pt']]; return a[np.argsort(k)]
for d in ('d121a_qcd', 'd121b_qcd'):
    for f in sorted(glob.glob(f'{N}/samples/{arm}/{d}/on_*.root')):
        n, t = rd(f), rd(f'{N}/samples/{d}/{os.path.basename(f)}')
        for e in range(len(t)):
            s = t[e]; m = np.array((s['sim_event'] == 0) & (s['sim_bunchCrossing'] == 0) & (s['sim_q'] != 0) & (abs(s['sim_vz']) < 30) & (s['sim_pt'] > 10) & (abs(s['sim_eta']) < 2.5) & (s['sim_vtxperp'] < 2.5))
            for i in np.nonzero(m)[0]:
                ty = lambda x: '+'.join(sorted({TY[int(x['tc_type'][e][j])] for j in x['sim_tcIdxAll'][e][i]})) or 'none'
                a, b = ty(t), ty(n); A[a] += 1
                if a != 'none' and b == 'none': L[a] += 1
                if a == 'none' and b != 'none': G[b] += 1
print('today, particles by candidate types', dict(A.most_common(7))); print('lost, by the types they had', dict(L.most_common(7))); print('gained, by the types they get', dict(G.most_common(7)))
