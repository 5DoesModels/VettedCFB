"""Letter-by-letter diff of a proposal build vs the published site (overall, development, transfers, school stints).
Usage: python3 variant_diff.py SITE_OLD SITE_NEW  -> JSON on stdout"""
import json, sys
O = json.load(open(sys.argv[1] + '/data.json')); N = json.load(open(sys.argv[2] + '/data.json'))
L = ['F', 'D-', 'D', 'D+', 'C-', 'C', 'C+', 'B-', 'B', 'B+', 'A-', 'A', 'A+', 'S']
def steps(a, b): return (L.index(b) - L.index(a)) if a in L and b in L else None
def idx(D): return {c['name']: c for c in D['coaches'] + D.get('pcoaches', [])}
o, n = idx(O), idx(N); out = dict(overall=[], gained=[], lost=[], port=[], stint=[])
for k, c in o.items():
    d = n.get(k)
    if not d: continue
    a, b = (c['g'].get('all') or [None])[0], (d['g'].get('all') or [None])[0]
    if a and b and a != b: out['overall'].append([k, a, b, steps(a, b), c['g']['all'][1], d['g']['all'][1], bool(c.get('now'))])
    elif a and not b: out['lost'].append([k, a, bool(c.get('now'))])
    elif b and not a: out['gained'].append([k, b])
    pa, pb = (c['g'].get('port') or [None])[0], (d['g'].get('port') or [None])[0]
    if pa != pb: out['port'].append([k, pa, pb])
    for s, v in (c.get('stg') or {}).items():
        w = (d.get('stg') or {}).get(s)
        if w and v[0] != w[0]: out['stint'].append([k, s, v[0], w[0]])
out['counts'] = {k: len(v) for k, v in out.items() if isinstance(v, list)}
out['overall'].sort(key=lambda r: -abs(r[3] or 0))
print(json.dumps(out))
