#!/usr/bin/env python3
"""prep_sub.py = prep.py + unbiased thinning for training: fakes with max |pull| >= 4 kept with probability 0.1 and weight 10 (column w). <sample dir> <tracking ntuple> <out dir> [nproc] [geom tag]: rows of every T3 of the creation step (network off), one npz per chunk.
off_k.root (T3NET_OFF) gives inputs, scores of today's network and truth; on_k.root (today's chain) the candidates' OT hits for the leftover flag."""
import sys, os, glob, math, numpy as np, uproot, multiprocessing as mp, scipy.sparse as sp
KR = 2.99792458e-3 * 3.8 / 2; SMAX = 0.95
WP_P = np.array([[0.4957, 0.5052, 0.5201, 0.5340, 0.4275, 0.4708, 0.4890, 0.4932, 0.5400, 0.5449], [0.0302, 0.0415, 0.0994, 0.1791, 0.1960, 0.2467, 0.3227, 0.3242, 0.2367, 0.2187]])
WP_D = np.array([[0.0334, 0.0504, 0.0748, 0.0994, 0.1128, 0.1123, 0.1118, 0.1525, 0.1867, 0.1847], [0.0091, 0.0075, 0.0350, 0.0213, 0.0435, 0.0676, 0.1957, 0.1649, 0.1080, 0.1046]])
T3F = ['pull0', 'pull1', 'pull2', 'nMD0', 'nMD1', 'nMD2', 'nSeg0', 'nSeg1', 'nSeg2', 'nConnIn', 'nConnOut', 'radius', 'betaIn', 'sFake', 'sPrompt', 'sDisp']
XN = ['eta1', 'absPhi1', 'z1', 'r1', 'dEta21', 'dPhi21', 'dZ21', 'dR21', 'dEta32', 'dPhi32', 'dZ32', 'dR32', 'logR', 'betaIn'] + T3F[:11] + ['rzRes', 'cot', 'dca', 'z0', 'phiRel']
MN = ['entry', 'lay', 'sim', 'nm', 'flag', 'mdA', 'mdB', 'mdC']
def feats(P, rad, beta):
    """P: (n, 3, 3) anchors. Today's 14 inputs as in t3dnn::runInference, plus r-z residual, cot(theta), dcaXY, z0."""
    x, y, z = [P[:, :, i].astype(np.float64) for i in range(3)]; r = np.hypot(x, y); eta = np.abs(np.arcsinh(z / r)); phi = np.arctan2(y, x); az = np.abs(z); w = lambda a: np.remainder(a + math.pi, 2 * math.pi) - math.pi
    X = [eta[:, 0] / 2.5, np.abs(phi[:, 0]) / math.pi, az[:, 0] / 224.149505, r[:, 0] / 98.932365]
    for a in (0, 1): X += [eta[:, a + 1] - eta[:, a], w(phi[:, a + 1] - phi[:, a]) / math.pi, (az[:, a + 1] - az[:, a]) / 224.149505, (r[:, a + 1] - r[:, a]) / 98.932365]
    X += [np.log10(rad), beta]
    # circle through the anchors, exact
    ax, ay = x - x[:, :1], y - y[:, :1]; d = 2 * (ax[:, 1] * ay[:, 2] - ay[:, 1] * ax[:, 2]); s1, s2 = ax[:, 1]**2 + ay[:, 1]**2, ax[:, 2]**2 + ay[:, 2]**2
    with np.errstate(all='ignore'):
        cx = (ay[:, 2] * s1 - ay[:, 1] * s2) / d; cy = (ax[:, 1] * s2 - ax[:, 2] * s1) / d; R = np.hypot(cx, cy); ok = np.isfinite(R) & (R < 1e6)
        arc = lambda c: np.where(ok, 2 * R * np.arcsin(np.minimum(c / (2 * R), 1)), c)
        s12, s23, s01 = arc(np.hypot(ax[:, 1], ay[:, 1])), arc(np.hypot(x[:, 2] - x[:, 1], y[:, 2] - y[:, 1])), arc(r[:, 0])
        cot = (z[:, 2] - z[:, 0]) / (s12 + s23); sg = np.where(z[:, 0] < 0, -1., 1.)
        dca = np.where(ok, np.abs(np.hypot(cx + x[:, 0], cy + y[:, 0]) - R), np.abs(x[:, 0] * ay[:, 2] - y[:, 0] * ax[:, 2]) / np.sqrt(s2))
    phir = w(phi[:, 2] - phi[:, 0])
    return X, [sg * (z[:, 1] - z[:, 0] - cot * s12), sg * cot, dca, sg * (z[:, 0] - cot * s01), phir], r[:, 0], eta[:, 0], cot, s12, x, y, z
def one(a):
    sd, tn, od, k, nmx = a; T = uproot.open(sd + f'/off_{k}.root')['tree']; on = sd + f'/on_{k}.root'; hasOn = os.path.exists(on + '.done')
    C = {}
    if hasOn:
        t = uproot.open(on)['tree'].arrays(['t3x_entry', 'tcx_type', 'tcx_cand', 'tcx_hit', 'tc_simIdx'], library='np'); C = {int(e): (t['tcx_type'][i], t['tcx_cand'][i], t['tcx_hit'][i], np.asarray(t['tc_simIdx'][i])) for i, e in enumerate(t['t3x_entry'])}
    src = uproot.open(tn); src = src['trackingNtuple/tree'] if 'trackingNtuple' in src else src['tree']
    XX, MM, SS, SIM, TC, WW = [], [], [], [], [], []; ent = T['t3x_entry'].array(library='np')
    br = ['t3x_' + n for n in T3F] + [f't3x_h{i}' for i in range(6)] + ['t3x_lay', 't3x_sim', 't3x_nm']
    for i in np.argsort(ent):
        e = int(ent[i]); q = T.arrays(br, entry_start=i, entry_stop=i + 1, library='np'); g = lambda n: np.asarray(q['t3x_' + n][0]); h = np.stack([g(f'h{j}') for j in range(6)], 1); n = len(h)
        p = src.arrays(['ph2_x', 'ph2_y', 'ph2_z'], entry_start=e, entry_stop=e + 1, library='np'); xyz = np.stack([p['ph2_x'][0], p['ph2_y'][0], p['ph2_z'][0]], 1); nh = len(xyz)
        X0, X1, *_ = feats(xyz[h[:, ::2]], g('radius'), g('betaIn')); X = np.stack([np.asarray(v, np.float32) for v in X0 + [g(c) for c in T3F[:11]] + X1], 1)
        s = np.stack([g('sFake'), g('sPrompt'), g('sDisp')], 1).astype(np.float32); pt = g('radius') * KR * 2; ib = np.where(X[:, 0] * 2.5 > 2.5, 9, np.minimum((X[:, 0] * 10).astype(int), 9)); ip = (pt > 5).astype(int)
        on_ = (s[:, 1] > WP_P[ip, ib]) | (s[:, 2] > WP_D[ip, ib]); left = np.zeros(n, bool); mx = np.zeros(n, np.int8)
        if hasOn:
            ty, ci, hi, tsim = C[e]; nt = len(ty); assert len(tsim) == nt; A = sp.csr_matrix((np.ones(6 * n, np.int32), h.ravel(), np.arange(0, 6 * n + 1, 6)), shape=(n, nh)); B = sp.csr_matrix((np.ones(len(ci), np.int32), (hi, ci)), shape=(nh, nt)); B.data[:] = 1
            O = (A @ B).tocsr(); m1 = O.max(axis=1).toarray().ravel(); px = np.nonzero((ty == 7) | (ty == 5))[0]; m2 = O[:, px].max(axis=1).toarray().ravel() if len(px) else 0 * m1; left = (m1 < 3) & (m2 < 2); mx = m1
        # sim table of the particles matched by a T3 or usable as denominator
        sv = ['sim_pt', 'sim_eta', 'sim_phi', 'sim_q', 'sim_event', 'sim_bunchCrossing', 'sim_parentVtxIdx', 'simvtx_x', 'simvtx_y', 'simvtx_z', 'sim_pdgId']; v = {k_: x_[0] for k_, x_ in src.arrays(sv, entry_start=e, entry_stop=e + 1, library='np').items()}
        pv = v['sim_parentVtxIdx']; vx, vy, vz = v['simvtx_x'][pv], v['simvtx_y'][pv], v['simvtx_z'][pv]; vxy = np.hypot(vx, vy); sim = g('sim'); ks = np.unique(sim[sim >= 0]); sig = (v['sim_event'] == 0) & (v['sim_bunchCrossing'] == 0) & (v['sim_q'] != 0) & (v['sim_pt'] > 0.5); ks = np.union1d(ks, np.nonzero(sig)[0]).astype(int)
        ht = np.full(len(ks), -1.)
        if hasOn:
            ht = np.isin(ks, tsim[tsim >= 0]).astype(float); TC.append(np.stack([np.full(nt, e), ty, np.where(tsim >= 0, v['sim_bunchCrossing'][np.maximum(tsim, 0)] == 0, False)], 1))
        SIM.append(np.stack([np.full(len(ks), e), ks, v['sim_pt'][ks], v['sim_eta'][ks], v['sim_phi'][ks], vxy[ks], vz[ks], v['sim_q'][ks], v['sim_event'][ks], v['sim_bunchCrossing'][ks], v['sim_pdgId'][ks], ht], 1).astype(np.float64))
        row = np.where(sim >= 0, np.searchsorted(ks, np.maximum(sim, 0)), -1)
        fl = on_.astype(np.int32) | (left.astype(np.int32) << 1) | (mx.astype(np.int32) << 2)
        md = h[:, ::2].astype(np.int64) * nh + h[:, 1::2]; _, mi = np.unique(md, return_inverse=True); mi = mi.reshape(-1, 3)
        far = (row < 0) & ~(np.abs(X[:, 14:17]).max(1) < 4); u = np.random.default_rng(e + 100000 * int(k)).random(n); kp = ~far | (u < 0.1); WW.append(np.where(far, 10, 1)[kp].astype(np.float32)); X, s = X[kp], s[kp]
        XX.append(X); SS.append(s); MM.append(np.stack([np.full(n, e), g('lay'), row, g('nm'), fl, mi[:, 0], mi[:, 1], mi[:, 2]], 1).astype(np.int32)[kp])
    off = np.cumsum([0] + [len(s) for s in SIM[:-1]]); M = []
    for m, o in zip(MM, off): m[:, 2] = np.where(m[:, 2] >= 0, m[:, 2] + o, -1); M.append(m)
    np.savez(od + f'/c{k}.npz', w=np.concatenate(WW), X=np.concatenate(XX), S=np.concatenate(SS), M=np.concatenate(M), sim=np.concatenate(SIM), tc=np.concatenate(TC) if TC else np.zeros((0, 3)), XN=XN, MN=MN, entries=np.sort(ent)); return k, sum(map(len, XX)), len(ent), sum(int((m[:, 4] & 1).sum()) for m in MM), sum(int((m[:, 4] & 2 > 0).sum()) for m in MM)
if __name__ == '__main__':
    sd, tn, od = sys.argv[1:4]; npr = int(sys.argv[4]) if len(sys.argv) > 4 else 10; os.makedirs(od, exist_ok=True); ks = [os.path.basename(f)[4:-10] for f in sorted(glob.glob(sd + '/off_*.root.done')) if os.environ.get('ONLY') in (None, os.path.basename(f)[4:-10])]
    with mp.Pool(npr) as p:
        for r in p.imap_unordered(one, [(sd, tn, od, k, 0) for k in ks if not os.path.exists(od + f'/c{k}.npz')]): print('chunk %s: %d T3s, %d events, %d pass today\'s network, %d leftover' % r, flush=True)
