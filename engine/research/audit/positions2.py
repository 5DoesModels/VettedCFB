"""Position grades, part 2: predict a coach's 2013-2018 per-player result at a position from (a) his 2002-2012 result at that
position (current position grade), (b) his 2002-2012 overall development (all positions), (c) a blend that pulls the position
toward his overall development with K players (hierarchical shrinkage). Training-only expectations."""
import sys; sys.argv = ['x', '2018']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from strict_oos import *
G = ['QB','RB','WR','TE','OL','DL','EDGE','LB','DB']
def pp(rs, adj): w = sum(W(r) for r in rs); return sum(pae(r, adj) for r in rs)/w if w else 0
out = {}
for adj in (False, True):
    zs = collections.defaultdict(list)
    for g in G:
        X = collections.defaultdict(list); Y = []
        for c, rows in D['byc'].items():
            a = [r for r in rows if r['year'] in TR and r['pg'] == g]; b = [r for r in rows if r['year'] in TEST and r['pg'] == g]
            al = [r for r in rows if r['year'] in TR]
            wa = sum(W(r) for r in a)
            if wa < 5 or sum(W(r) for r in b) < 5 or sum(W(r) for r in al) < 15: continue
            pos = pp(a, adj); ov = pp(al, adj)*sum(r['exp'] for r in a)/max(1e-9, wa) / max(1e-9, sum(r['exp'] for r in al)/sum(W(r) for r in al))
            # ov: overall per-player development rescaled to this position's expected scale for him
            Y.append(pp(b, adj)); X['position only (current)'].append(pos); X['overall only'].append(ov)
            for K in (10, 25, 50):
                X[f'blend K={K}'].append((wa*pos + K*ov)/(wa+K))
        for k, xs in X.items(): zs[k].append((math.atanh(max(-.99, min(.99, corr(xs, Y)))), len(Y)))
    out['level-adjusted' if adj else 'raw'] = {k: round(math.tanh(sum(z*(n-3) for z, n in v)/sum(n-3 for z, n in v)), 3) for k, v in zs.items()}
    print('level-adjusted' if adj else 'raw', out['level-adjusted' if adj else 'raw'])
json.dump(out, open('/tmp/aud/positions2.json', 'w'), indent=1)
