"""conv.py <official tag> ...: official checkpoint -> exploration format models/o_<tag>.pt (same inputs, other names)"""
import sys, torch
import os; N = os.environ['LANE']
want = ["eta1", "absPhi1", "z1", "r1"] + [f"{q}{b}{a}" for a, b in [(1, 2), (2, 3)] for q in ("dEta", "dPhi", "dZ", "dR")] + ["logR", "betaIn", "mdDirW0", "mdDirW1", "mdDirW2", "asinh_rzResidual", "log1p_nMDMod0", "log1p_nMDMod1", "log1p_nMDMod2", "log1p_dcaXY"]
for t in sys.argv[1:]:
    c = torch.load(f'{N}/official/models/t3dnn_{t}.pt', map_location='cpu', weights_only=False); assert c['feature_names'] == want, c['feature_names']
    torch.save(dict(state=c['state_dict'], names=['b%d' % i for i in range(14)] + ['w0', 'w1', 'w2', 'rz', 'lMD0', 'lMD1', 'lMD2', 'ldca'], mu=c['mean'], sd=c['std'], hidden=c['arch'][1], layers=2), f'{N}/models/o_{t}.pt'); print('o_' + t, 'epoch', c['best_epoch'])
