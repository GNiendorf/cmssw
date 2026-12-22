"""disjoint.py: run/lumi/event of every evaluation / training ntuple against the held-out HLT set (HOS)."""
import glob, os, sys, numpy as np, uproot
LD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')) + '/'
def ids(fn):
    f = uproot.open(fn); t = f['trackingNtuple/tree'] if 'trackingNtuple' in f else f['tree']
    k = [b for b in ('run', 'lumi', 'event') if b in t.keys()]; a = t.arrays(k, library='np'); return set(zip(*[a[b].tolist() for b in k])), t.num_entries
hos = {}
for s in ('ttbar', 'qcd'):
    fs = sorted(glob.glob(LD + f'dispt3_2026-12-21/out/hlt/{s}/jobs/*/loss.root'))
    a = set(); n = 0
    for f in fs:
        try: i, k = ids(f); a |= i; n += k
        except Exception as e: pass
    hos[s] = a; print(f'HOS {s}: {len(fs)} files, {n} entries, {len(a)} distinct run/lumi/event')
for nm, pat in [(a.split('=')[0], a.split('=')[1]) for a in sys.argv[1:]]:
    for f in sorted(glob.glob(pat)):
        i, n = ids(f); print(f'{nm} {os.path.basename(f)}: {n} entries, {len(i)} distinct, in HOS ttbar {len(i & hos["ttbar"])}, in HOS qcd {len(i & hos["qcd"])}')
