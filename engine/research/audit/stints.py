"""Coach development by stint: does it follow the coach (skill) or the school (program level)? Methodology audit, Dec. 2026."""
from common import *
import json
P4C = {'SEC','Big Ten','Big 12','ACC','Pac-12','Pac-10','Big East'}
CONF = D['CONF']
def lvl(s, y):
    cf = CONF.get((s, y)) or CONF.get((s, y+1)) or CONF.get((s, y-1)) or ''
    if s == 'Notre Dame': return 'P4'
    if cf == 'Big East' and y > 2012: return 'G5'
    if cf in ('Pac-12','Pac-10') and y > 2023: return 'G5'
    return 'P4' if cf in P4C else ('G5' if cf else None)
def last(r):
    d = [m[1] for m in (r['mv'] or []) if m[1]]; return d[-1] if d else r['committedTo']
def cred(r): return r.get('_cs') or (r['draftTeam'] if r['draftYear'] else last(r))
# level factor: actual/expected by (level of the school he signed with, stars), mature classes only
P = json.load(open('/home/claude/vetted-cfb/engine/data/pool2.json'))['players']
a = collections.defaultdict(lambda: [0, 0])
for r in P:
    if r['exp'] is None or r['k'] < 8: continue
    L = lvl(r['committedTo'], r['year'])
    if L: x = a[(L, min(4, r['stars'] or 0))]; x[0] += r['pts']; x[1] += r['exp']
LF = {k: (v[0]+20)/(v[1]+20) for k, v in a.items()}
def adj_exp(r):
    L = lvl(cred(r), r['year']+1) or 'G5'
    return r['exp']*LF.get((L, min(4, r['stars'] or 0)), 1)
# stints
S = collections.defaultdict(list)
for c, rows in D['byc'].items():
    for r in graded(rows): S[(c, cred(r))].append(r)
def m(rs, adj=False):
    w = sum(r.get('_w') or 1 for r in rs); e = sum(adj_exp(r) if adj else r['exp'] for r in rs)
    return (sum(r['pts'] for r in rs)-e)/w
seasons = {}
for c in D['coaches']:
    for s in c['st']: seasons[(c['name'], s[0])] = (s[1], s[2])
MINW = 20
good = {k: v for k, v in S.items() if sum(r.get('_w') or 1 for r in v) >= MINW}
# school baseline: same school, all other coaches
bys = collections.defaultdict(list)
for (c, s), v in S.items(): bys[s].append((c, v))
def base(c, s, adj=False):
    rs = [r for cc, v in bys[s] if cc != c for r in v]
    return m(rs, adj) if sum(r.get('_w') or 1 for r in rs) >= MINW else None
out = {}
for adj in (False, True):
    lab = 'level-adjusted' if adj else 'current (raw)'
    pairs = []; sb = []
    byc_ = collections.defaultdict(list)
    for (c, s), v in good.items(): byc_[c].append((seasons.get((c, s), (0,))[0], s, v))
    for c, L in byc_.items():
        L.sort()
        for i in range(len(L)-1):
            pairs.append((m(L[i][2], adj), m(L[i+1][2], adj), lvl(L[i][1], L[i][0] or 2010), lvl(L[i+1][1], L[i+1][0] or 2010)))
    for (c, s), v in good.items():
        b = base(c, s, adj)
        if b is not None: sb.append((m(v, adj), b))
    r1 = corr([p[0] for p in pairs], [p[1] for p in pairs]); r2 = corr([q[0] for q in sb], [q[1] for q in sb])
    cross = [p for p in pairs if p[2] != p[3]]
    out[lab] = dict(coach_persistence=round(r1, 2), ci=ci_r(r1, len(pairs)), pairs=len(pairs), school_effect=round(r2, 2), ci_s=ci_r(r2, len(sb)), stints=len(sb),
                    cross_level_pairs=len(cross), cross_level_r=round(corr([p[0] for p in cross], [p[1] for p in cross]), 2) if len(cross) > 4 else None)
    print(lab, out[lab])
print('level factors', {k: round(v, 2) for k, v in sorted(LF.items())})
json.dump(out, open('/tmp/aud/stints.json', 'w'), indent=1)
