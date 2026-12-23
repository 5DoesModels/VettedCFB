"""Redundancy among grade parts and sensitivity of overall letters to the weights."""
from common import *
import random, json
K = ['dev', 'win', 'rec', 'lift', 'port']
W = {'dev': .45, 'win': .25, 'rec': .075, 'lift': .15, 'port': .075}
C = [c for c in SITE['coaches'] if c['g'].get('all') and sum(w for k, w in {'dev': .45, 'win': .25, 'rec': .075, 'lift': .15, 'port': .075}.items() if c['g'].get(k)) >= .45*1.3]
print('coaches with overall', len(C))
mat = {}
for a in K:
    for b in K:
        if a < b:
            xy = [(c['g'][a][1], c['g'][b][1]) for c in C if c['g'].get(a) and c['g'].get(b)]
            mat[f'{a}-{b}'] = round(corr([x for x, y in xy], [y for x, y in xy]), 2)
print('part correlations', mat)
CUT = [(99,'S'),(96,'A+'),(90,'A'),(85,'A-'),(80,'B+'),(72,'B'),(65,'B-'),(58,'C+'),(45,'C'),(35,'C-'),(27,'D+'),(18,'D'),(10,'D-'),(0,'F')]
def score(c, w):
    ps = ws = 0
    for k in K:
        if c['g'].get(k): ps += c['g'][k][1]*w[k]; ws += w[k]
    return ps/ws + c['hon'][0] if ws >= .45 else None
def letters(w):
    return {c['name']: next(l for cut, l in CUT if max(0, min(100, score(c, w))) >= cut) for c in C if score(c, w) is not None}
base = letters(W)
# check reproduction (part percentiles are rounded, so a few may differ)
same = sum(1 for c in C if base.get(c['name']) == c['g']['all'][0]); print('reproduced letters', same, 'of', len(C))
random.seed(1); flips = []; rhos = []
b0 = [score(c, W) for c in C]
for _ in range(500):
    w = {k: v*random.uniform(.7, 1.3) for k, v in W.items()}
    L = letters(w); flips.append(sum(1 for k in L if L[k] != base[k]))
    rhos.append(spear(b0, [score(c, w) for c in C]))
flips.sort(); rhos.sort()
out = dict(part_corr=mat, letter_flips_median=flips[250], letter_flips_90=flips[450], rank_rho_median=round(rhos[250], 3), rank_rho_5pct=round(rhos[25], 3))
# drop each part
for k in K:
    w = dict(W); w[k] = 0; L = letters(w); out[f'without {k}: letter changes'] = sum(1 for n in L if L[n] != base.get(n))
hon = [abs(c['hon'][0]) for c in C]; out['honors bonus |mean|'] = round(st.mean(hon), 2); out['honors bonus max'] = round(max(hon), 2)
L = {c['name']: next(l for cut, l in CUT if max(0, min(100, score(c, W)-c['hon'][0])) >= cut) for c in C}
out['letters changed without honors'] = sum(1 for n in L if L[n] != base[n])
print(json.dumps(out, indent=1)); json.dump(out, open('/tmp/aud/weights.json', 'w'), indent=1)
