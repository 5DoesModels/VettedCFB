"""Shared loaders for the methodology audit (Dec. 2026). Run engine/research/audit/dump.py first (writes /tmp/aud/dump.pkl)."""
import pickle, json, math, statistics as st, collections
D = pickle.load(open('/tmp/aud/dump.pkl', 'rb'))
SITE = json.load(open('/home/claude/vettedcfb/site/data.json'))
GC = {c['name']: c for c in SITE['coaches']}
def corr(x, y):
    n = len(x); mx, my = sum(x)/n, sum(y)/n
    sx = math.sqrt(sum((a-mx)**2 for a in x)); sy = math.sqrt(sum((b-my)**2 for b in y))
    return sum((a-mx)*(b-my) for a, b in zip(x, y))/(sx*sy) if sx and sy else float('nan')
def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0]*len(v); i = 0
    while i < len(o):
        j = i
        while j+1 < len(o) and v[o[j+1]] == v[o[i]]: j += 1
        for k in range(i, j+1): r[o[k]] = (i+j)/2
        i = j+1
    return r
def spear(x, y): return corr(rank(x), rank(y))
def ci_r(r, n):
    if n < 4 or abs(r) >= 1: return (float('nan'),)*2
    z = math.atanh(r); s = 1/math.sqrt(n-3); return (round(math.tanh(z-1.96*s), 2), round(math.tanh(z+1.96*s), 2))
def graded(rows): return [r for r in rows if r['exp'] is not None]
