"""Out-of-sample test: a coach's development from his 2002-2012 classes vs his 2013-2020 classes (all finished)."""
from stints import *
from devmetric import per_season, per_player, shrunk
out = {}
for nm, f in (('per season (current)', per_season), ('per player, shrunk', shrunk)):
    for adj in (False, True):
        xs = []; ys = []
        for c in D['coaches']:
            if c.get('prov') or c['ns'] < 4: continue
            rs = graded(D['byc'][c['name']]); a = [r for r in rs if r['year'] <= 2012]; b = [r for r in rs if 2013 <= r['year'] <= 2020]
            if sum(r.get('_w') or 1 for r in a) < 15 or sum(r.get('_w') or 1 for r in b) < 15: continue
            xs.append(f(a, c, adj)); ys.append(f(b, c, adj))
        r = corr(xs, ys); k = nm+(' · level-adjusted' if adj else ''); out[k] = dict(r=round(r, 2), ci=ci_r(r, len(xs)), coaches=len(xs)); print(k, out[k])
json.dump(out, open('/tmp/aud/forward.json', 'w'), indent=1)
