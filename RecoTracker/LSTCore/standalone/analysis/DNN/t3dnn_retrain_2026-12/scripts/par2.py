"""par2.py <bin>: CUDA against CPU, T3s whose key is unique in both files (a), and key extended with the MD-direction inputs (b)"""
import sys; sys.argv = [sys.argv[0], None, sys.argv[1]]
src = open(__file__.replace('par2', 'par1')).read(); src = src[:src.index("ck = torch.load")]; exec(src)
b = sys.argv[2]; sc = lambda x: np.stack([x['t3_fakeScore'], x['t3_promptScore'], x['t3_displacedScore']], 1); R = {w: rd(f'p_{b}_{w}.root') for w in ('cpu', 'cuda')}
for nm, ext in (('(a) anchors', []), ('(b) anchors + MD direction', ['t3x_mdDirW0', 't3x_mdDirW1', 't3x_mdDirW2'])):
    K = {}
    for w, (H, x, e) in R.items(): k = np.concatenate([key(H, e)[0][:, None], key(H, e)[1]] + [np.round(x[c], 3)[:, None] for c in ext], 1).astype(np.float32) + 0.0; K[w] = np.array([hash(r.tobytes()) for r in k])
    U = {}
    for w in K: u, i, c = np.unique(K[w], return_index=True, return_counts=True); U[w] = u[c == 1], i[c == 1]
    _, i, j = np.intersect1d(U['cpu'][0], U['cuda'][0], return_indices=True); i, j = U['cpu'][1][i], U['cuda'][1][j]; d = np.abs(sc(R['cpu'][1])[i] - sc(R['cuda'][1])[j]).max(1); bad = d > 1e-3
    print(f"{nm}: unique in cpu {len(U['cpu'][0])}, cuda {len(U['cuda'][0])}, matched {len(i)}; |CUDA - CPU| median {np.median(d):.1e} max {d.max():.1e}, > 1e-3: {bad.sum()} ({bad.mean():.1e})")
    if bad.any():
        for c in ('t3_radius', 't3_betaIn', 't3x_rzResidual', 't3x_mdDirW0', 't3x_nMDMod0'): q = np.abs(R['cpu'][1][c][i][bad] - R['cuda'][1][c][j][bad]); print(f'   {c}: largest input difference in the differing rows {q.max():.2e}, median {np.median(q):.1e}')
