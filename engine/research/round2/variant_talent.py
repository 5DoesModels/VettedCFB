"""How strongly each grade tracks recruiting (national recruiting percentile), published vs a proposal build.
Spearman correlation across coaches with both values. Usage: variant_talent.py SITE_OLD SITE_NEW"""
import json, sys
def rk(v):
    s = sorted(range(len(v)), key=lambda i: v[i]); r = [0]*len(v)
    for j, i in enumerate(s): r[i] = j
    return r
def sp(a, b):
    ra, rb = rk(a), rk(b); n = len(a); ma = sum(ra)/n; mb = sum(rb)/n
    num = sum((x-ma)*(y-mb) for x, y in zip(ra, rb)); den = (sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))**.5
    return round(num/den, 3)
for site in sys.argv[1:]:
    D = json.load(open(site + '/data.json')); out = {}
    for k in ('port', 'all', 'dev', 'win', 'lift'):
        pr = [(c['g'][k][1], c['g']['rec'][1]) for c in D['coaches'] if c['g'].get(k) and c['g'].get('rec') and c['g'][k][1] is not None]
        if k == 'all': pr = [(c['raw'], c['g']['rec'][1]) for c in D['coaches'] if c['g'].get('all') and c['g'].get('rec')]
        out[k] = (sp([a for a, _ in pr], [b for _, b in pr]), len(pr))
    print(site, out)
