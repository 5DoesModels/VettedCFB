"""Which development measure is most reliable and least tied to roster talent? Split-half (odd vs even signing classes) per coach."""
from stints import *
def split_half(metric, adj=False, minw=15):
    xs = []; ys = []
    for c in D['coaches']:
        if c.get('prov') or c['ns'] < 4: continue
        rs = graded(D['byc'][c['name']])
        o = [r for r in rs if r['year'] % 2]; e = [r for r in rs if not r['year'] % 2]
        wo = sum(r.get('_w') or 1 for r in o); we = sum(r.get('_w') or 1 for r in e)
        if wo < minw or we < minw: continue
        xs.append(metric(o, c, adj)); ys.append(metric(e, c, adj))
    r = corr(xs, ys); return round(r, 2), len(xs), round(2*r/(1+r), 2)   # Spearman-Brown: full-length reliability
def per_season(rs, c, adj): return sum(r['pts']-(adj_exp(r) if adj else r['exp']) for r in rs)/c['ns']
def per_player(rs, c, adj): return m(rs, adj)
def shrunk(rs, c, adj, K=40):   # per player, pulled toward 0 by K phantom average players
    w = sum(r.get('_w') or 1 for r in rs); return sum(r['pts']-(adj_exp(r) if adj else r['exp']) for r in rs)/(w+K)
def ratio(rs, c, adj):
    e = sum(adj_exp(r) if adj else r['exp'] for r in rs); return (sum(r['pts'] for r in rs)+10)/(e+10)
res = {}
for nm, f in (('per season (current)', per_season), ('per player', per_player), ('per player, shrunk', shrunk), ('actual ÷ expected', ratio)):
    for adj in (False, True):
        k = nm + (' · level-adjusted' if adj else '')
        # talent dependence
        tx = []; vy = []
        for c in D['coaches']:
            if c.get('prov') or c['ns'] < 4: continue
            rs = graded(D['byc'][c['name']]); w = sum(r.get('_w') or 1 for r in rs)
            tx.append(sum(r['exp'] for r in rs)/w); vy.append(f(rs, c, adj))
        res[k] = dict(split_half=split_half(f, adj), talent_spearman=round(spear(tx, vy), 2))
        print(k, res[k])
json.dump(res, open('/tmp/aud/devmetric.json', 'w'), indent=1)
