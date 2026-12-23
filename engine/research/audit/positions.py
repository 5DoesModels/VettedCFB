"""Position grades: should they get the same corrections as overall development? Strict test (fit on 2002-2012 classes,
score 2013-2018), per position group, plus odd/even split-half. Reuses strict_oos's training-only expectations."""
import sys; sys.argv = ['x', '2018']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from strict_oos import *
G = ['QB','RB','WR','TE','OL','DL','EDGE','LB','DB']
def Kpos(g, adj):
    cs = []
    for c, rows in D['byc'].items():
        rs = [r for r in rows if r['year'] in TR and r['pg'] == g]; w = sum(W(r) for r in rs)
        if w < 5: continue
        v = [(pae(r, adj)/W(r), W(r)) for r in rs]; mu = sum(a*b for a, b in v)/w; cs.append((mu, w, sum(b*(a-mu)**2 for a, b in v)/w))
    s2 = sum(x[2]*x[1] for x in cs)/sum(x[1] for x in cs); t2 = st.pvariance([x[0] for x in cs]) - st.mean(s2/x[1] for x in cs)
    return s2/t2 if t2 > 0 else float('inf')
def val(rs, adj, K): return sum(pae(r, adj) for r in rs)/(sum(W(r) for r in rs)+K)
res = {}; zs = collections.defaultdict(list)
for g in G:
    Ks = {a: Kpos(g, a) for a in (False, True)}; row = {'K raw': Ks[False] if Ks[False]==float('inf') else round(Ks[False]), 'K adj': Ks[True] if Ks[True]==float('inf') else round(Ks[True])}
    for lab, adj, sh in (('current', False, False), ('level', True, False), ('shrink', False, True), ('both', True, True)):
        xs = []; ys = []; ox = []; oy = []
        for c, rows in D['byc'].items():
            a = [r for r in rows if r['year'] in TR and r['pg'] == g]; b = [r for r in rows if r['year'] in TEST and r['pg'] == g]
            K = min(Ks[adj], 1e6) if sh else 0
            if sum(W(r) for r in a) >= 5 and sum(W(r) for r in b) >= 5: xs.append(val(a, adj, K)); ys.append(val(b, adj, K))
            al = [r for r in rows if r['pg'] == g and r['year'] <= 2018]; o = [r for r in al if r['year'] % 2]; e = [r for r in al if not r['year'] % 2]
            if sum(W(r) for r in o) >= 3 and sum(W(r) for r in e) >= 3: ox.append(val(o, adj, K)); oy.append(val(e, adj, K))
        rf = corr(xs, ys); rs_ = corr(ox, oy); row[lab] = (round(rf, 2), round(rs_, 2), len(xs))
        zs[lab].append((math.atanh(max(-.99, min(.99, rf))), len(xs)))
    res[g] = row; print(g, row)
pooled = {k: round(math.tanh(sum(z*(n-3) for z, n in v)/sum(n-3 for z, n in v)), 3) for k, v in zs.items()}
print('pooled forward r across positions (Fisher z, weighted):', pooled)
json.dump(dict(per_position=res, pooled_forward=pooled), open('/tmp/aud/positions.json', 'w'), indent=1)
