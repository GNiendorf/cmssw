"""fx.py: derived network inputs from the rows of prep.py, by group."""
import numpy as np
def rows(z): return dict(X=z['X'], S=z['S'], M=z['M'], sim=z['sim'])
G = {'base': ['b%d' % i for i in range(14)], 'mdw': ['w0', 'w1', 'w2'], 'mdsum': ['wMean', 'wMax'], 'mds': ['as0', 'as1', 'as2'], 'mdp': ['lpMax'],
     'nmd': ['lMD0', 'lMD1', 'lMD2'], 'nmd0': ['lMD0'], 'nseg': ['lS0', 'lS1', 'lS2'], 'nconn': ['lCin', 'lCout'], 'nseg2': ['lS2'], 'rz': ['rz'], 'dca': ['ldca'], 'z0': ['z0'], 'cot': ['cot'], 'type': ['ps0', 'ps1', 'ps2', 'ti0', 'ti1', 'ti2']}
def build(X, lay, names):
    c = {n: i for i, n in enumerate(['b%d' % i for i in range(14)] + ['pull0', 'pull1', 'pull2', 'nMD0', 'nMD1', 'nMD2', 'nSeg0', 'nSeg1', 'nSeg2', 'nConnIn', 'nConnOut', 'rzRes', 'cot', 'dca', 'z0', 'phiRel'])}
    x = lambda n: X[:, c[n]]; lw = lambda p: -np.log(np.maximum(1 - np.abs(p) * 0.40824829, 0.05)); out = []; W = None
    for n in names:
        if n[0] == 'b' and n[1:].isdigit(): v = x(n)
        elif n in ('w0', 'w1', 'w2'): v = lw(x('pull' + n[1]))
        elif n in ('wMean', 'wMax'):
            if W is None: W = np.stack([lw(x('pull%d' % i)) for i in range(3)], 1)
            v = W.mean(1) if n == 'wMean' else W.max(1)
        elif n[:2] == 'as': v = np.arcsinh(x('pull' + n[2]))
        elif n == 'lpMax': v = np.log1p(np.abs(X[:, c['pull0']:c['pull0'] + 3]).max(1))
        elif n[:3] == 'lMD': v = np.log10(1 + x('nMD' + n[3]))
        elif n[:2] == 'lS': v = np.log10(1 + x('nSeg' + n[2]))
        elif n == 'lCin': v = np.log10(1 + x('nConnIn'))
        elif n == 'lCout': v = np.log10(1 + x('nConnOut'))
        elif n == 'rz': v = np.arcsinh(x('rzRes') / 0.1)
        elif n == 'ldca': v = np.clip(np.log10(1 + x('dca')), 0, 1.4913617)
        elif n == 'z0': v = np.arcsinh(x('z0') / 15)
        elif n == 'cot': v = np.arcsinh(x('cot'))
        elif n[:2] == 'ps': v = ((lay >> (6 * int(n[2]) + 4)) & 1)
        elif n[:2] == 'ti': v = ((lay >> (6 * int(n[2]) + 5)) & 1)
        out.append(np.asarray(v, np.float32))
    return np.stack(out, 1)
def names(groups): return [n for g in groups for n in G[g]]
