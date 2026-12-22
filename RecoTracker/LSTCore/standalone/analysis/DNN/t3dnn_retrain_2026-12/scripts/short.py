"""short.py <left.txt> [name filter]: per arm the curve against the fake budget: ttbar / QCD / RelVal gain at 2.5-60 cm, prompt pT > 10, duplicates, new true T3s, unmatched QCD T3s with pT > 10."""
import sys, re
b = None; R = {}; one = False
for l in open(sys.argv[1]):
    if l.startswith('####'): b = int(l.split()[1]); one = False
    elif '1 cut' in l or 'one cut' in l: one = True
    elif b and '|' in l and 'DIFF' not in l:
        p = [x.strip() for x in l.split('|')]; g = lambda i: re.findall(r'([\d.]+)\+-\s*([\d.]+)', p[i]); q = re.findall(r'[\d.]+', p[-1].split('pT>10')[1])[0]
        R.setdefault(p[0], {})[b] = (re.findall(r'\((.*?)\)', p[1])[0], re.findall(r'dup +([\d.]+)', p[1])[0], re.findall(r'new +([\d.]+)', p[1])[0], g(2), g(3), g(4), g(5), g(6), q, re.findall(r'unmatched/ev ([\d.]+)', p[-1])[0])
B = sorted({b for r in R.values() for b in r}); flt = sys.argv[2:]
for title, f in (('ttbar 2.5-60 cm (+- %s)', lambda r: r[3][3][0]), ('QCD 2.5-60 cm', lambda r: r[4][3][0]), ('RelVal ttbar 2.5-60 cm', lambda r: r[5][3][0]), ('ttbar 30-60 cm', lambda r: r[3][2][0]), ('QCD 30-60 cm', lambda r: r[4][2][0]), ('prompt ttbar pT > 10', lambda r: r[6][2][0]), ('prompt QCD pT > 10', lambda r: r[7][2][0]), ('prompt QCD pT 0.9-2', lambda r: r[7][0][0]), ('duplicates/ev', lambda r: r[1]), ('new true T3s/ev (pileup included)', lambda r: r[2]), ('QCD unmatched T3s/ev, T3 pT > 10', lambda r: r[8]), ('fakes by start B1/B2, B3/B4, endcap', lambda r: r[0])):
    e = ''
    if '%s' in title: title = title % ' '.join(list(R.values())[0][b][3][3][1] for b in B)
    print(f'-- {title}'); print(f"{'fakes/ev':28s}" + ' '.join(f'{b:>8d}' for b in B))
    for n, r in R.items():
        if not flt or any(x in n for x in flt): print(f'{n:28s}' + ' '.join(f'{f(r[b]):>8s}' if b in r else '       -' for b in B))
