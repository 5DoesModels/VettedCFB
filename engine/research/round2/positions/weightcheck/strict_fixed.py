"""Strict out-of-sample test (JC, Dec. 23): everything fitted on 2002-2012 classes only, scored on 2013-2018 (and 2013-2020).
Fitted on training only: expected-points buckets + position factors, conference-level factors, shrinkage K.
No class factor in the test period (it uses each class's own outcomes)."""
import json, math, random, collections, statistics as st, pickle, sys
from common import corr, spear, ci_r
D = pickle.load(open('/tmp/aud/dump.pkl', 'rb'))
P = json.load(open('/home/claude/vetted-cfb/engine/data/pool2.json'))['players']
TR = range(2002, 2013)
TEST = range(2013, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 2019)
P4C = {'SEC','Big Ten','Big 12','ACC','Pac-12','Pac-10','Big East'}; CONF = D['CONF']
def lvl(s, y):
    cf = CONF.get((s, y-1)) or CONF.get((s, y)) or ''
    return s == 'Notre Dame' or cf in ('SEC','Big Ten','Big 12','ACC') or (cf in ('Pac-10','Pac-12') and y-1 <= 2023) or (cf == 'Big East' and y-1 <= 2012)
def bucket(r):
    s = r['stars'] or 0
    return (r['recruitType'] != 'HighSchool', s, 9 if s >= 5 else (-1 if (r.get('rating') == 0.7 and s == 2) else min(9, int(((r.get('rating') or 0.7)-0.70)*30))))
tr = [r for r in P if r['year'] in TR]
by = collections.defaultdict(list); bys = collections.defaultdict(list)
for r in tr: by[bucket(r)].append(r['pts']); bys[bucket(r)[:2]].append(r['pts'])
allm = st.mean(r['pts'] for r in tr)
def e0(b):
    n = len(by[b]); sm = st.mean(bys[b[:2]]) if bys[b[:2]] else allm
    return (sum(by[b]) + 150*sm)/(n + 150)
pf = collections.defaultdict(lambda: [0, 0])
for r in tr: x = pf[(r['pg'], bucket(r)[1])]; x[0] += r['pts']; x[1] += e0(bucket(r))
PF = {k: (a+50)/(b+50) for k, (a, b) in pf.items()}
def expv(r): return e0(bucket(r))*PF.get((r['pg'], bucket(r)[1]), 1)
lf = collections.defaultdict(lambda: [0, 0])
for r in tr: x = lf[(lvl(r['committedTo'], r['year']+1), min(4, r['stars'] or 0))]; x[0] += r['pts']; x[1] += expv(r)
LF = {k: (a+20)/(b+20) for k, (a, b) in lf.items()}
def last(r):
    d = [m[1] for m in (r['mv'] or []) if m[1]]; return d[-1] if d else r['committedTo']
def cred(r): return r.get('_cs') or (r['draftTeam'] if r['draftYear'] else last(r))
def pae(r, adj): e = expv(r)*W(r)*(LF.get((lvl(cred(r), r['year']+1), min(4, r['stars'] or 0)), 1) if adj else 1); return r['pts']-e
W = lambda r: r.get('_w') or 1
seas = {c['name']: c for c in D['coaches']}
def nseas(c, yrs):   # seasons he coached that touch these classes' college years (class y plays y..y+4)
    car = D['CAREER'].get(c, []); lo, hi = min(yrs), max(yrs)+4
    return max(1, sum(1 for s in car if lo <= s['year'] <= hi and (s['games'] or 0) > 0 and D['HC'].get((s['school'], s['year'])) == c))
def K_of(adj):   # empirical Bayes on training only
    cs = []
    for c, rows in D['byc'].items():
        rs = [r for r in rows if r['year'] in TR]; w = sum(W(r) for r in rs)
        if w < 15: continue
        v = [(pae(r, adj)/W(r), W(r)) for r in rs]; mu = sum(a*b for a, b in v)/w
        cs.append((mu, w, sum(b*(a-mu)**2 for a, b in v)/w))
    s2 = sum(x[2]*x[1] for x in cs)/sum(x[1] for x in cs)
    t2 = st.pvariance([x[0] for x in cs]) - st.mean(s2/x[1] for x in cs)
    return s2/t2
KS = {False: K_of(False), True: K_of(True)}
def measure(rs, c, yrs, kind):
    if kind == 'v1.5 per season': return sum(pae(r, False) for r in rs)/nseas(c, yrs)
    adj = kind in ('v1.6', 'level only'); K = KS[adj] if kind in ('v1.6', 'shrink only') else 0
    return sum(pae(r, adj) for r in rs)/(sum(W(r) for r in rs)+K)
KINDS = ['v1.5 per season', 'level only', 'shrink only', 'v1.6']
data = []
for c, rows in D['byc'].items():
    a = [r for r in rows if r['year'] in TR]; b = [r for r in rows if r['year'] in TEST]
    if sum(W(r) for r in a) < 15 or sum(W(r) for r in b) < 15: continue
    sa = collections.Counter(cred(r) for r in a).most_common(1)[0][0]; sb = collections.Counter(cred(r) for r in b).most_common(1)[0][0]
    data.append(dict(c=c, mover=sa != sb, **{k: (measure(a, c, TR, k), measure(b, c, TEST, k)) for k in KINDS},
                     target=(sum(pae(r, True) for r in b)/sum(W(r) for r in b), sum(pae(r, False) for r in b)/sum(W(r) for r in b))))
def r_of(rows, k): return corr([x[k][0] for x in rows], [x[k][1] for x in rows])
def loo_mse(rows, k, tgt):   # leave-one-out linear forecast of the test-period per-player value, standardized target
    xs = [x[k][0] for x in rows]; ys = [x['target'][tgt] for x in rows]; sy = st.pstdev(ys); err = 0
    for i in range(len(rows)):
        X = xs[:i]+xs[i+1:]; Y = ys[:i]+ys[i+1:]; mx, my = st.mean(X), st.mean(Y)
        b = sum((p-mx)*(q-my) for p, q in zip(X, Y))/sum((p-mx)**2 for p in X); err += ((my+b*(xs[i]-mx)) - ys[i])**2
    return err/len(rows)/sy**2
random.seed(7); out = dict(train='2002-2012', test=f'{min(TEST)}-{max(TEST)}', coaches=len(data), movers=sum(x['mover'] for x in data),
                         K={'raw': round(KS[False]), 'level-adjusted': round(KS[True])}, level_factors_train={str(k): round(v, 2) for k, v in sorted(LF.items())})
for k in KINDS:
    out[k] = dict(r=round(r_of(data, k), 3), ci=ci_r(r_of(data, k), len(data)), spearman=round(spear([x[k][0] for x in data], [x[k][1] for x in data]), 3),
                  mse_vs_adjusted_target=round(loo_mse(data, k, 0), 3), mse_vs_raw_target=round(loo_mse(data, k, 1), 3),
                  movers_r=round(r_of([x for x in data if x['mover']], k), 3))
B = []
for _ in range(2000):
    s = [random.choice(data) for _ in data]; B.append(r_of(s, 'v1.6')-r_of(s, 'v1.5 per season'))
B.sort(); out['v1.6 minus v1.5 r, 95% bootstrap'] = [round(B[50], 3), round(B[1950], 3)]; out['share of resamples where v1.6 wins'] = round(sum(1 for b in B if b > 0)/len(B), 3)
print(json.dumps(out, indent=1)); json.dump(out, open(f'/home/claude/vettedcfb/engine/research/round2/positions/weightcheck/fixed_{max(TEST)}.json', 'w'), indent=1)
