"""Transfer expectations from pre-transfer information (JC Dec. 23: "improve transfer evaluations where reliable pre-transfer data
is available"). Research only; nothing here changes a grade.
Question: does what was known when a player transferred (his workload at the first school, seasons played, direction of the move)
predict his draft outcome beyond his recruiting expectation? Only information dated before the move is used, so this is not
conditioning on an outcome of development at the new school.
Data: pool2 (recruits, moves, draft points, expectations), CFBD season stats 2009-2025 (workload). OL have no counting stats and
are left out. Train/evaluate: classes 2009-2018 (careers finished), leave-one-class-out. Freeze: classes 2019-2024 transfers not
yet drafted, for the 2027 draft (reports/prereg-fresh-2027.md, addendum T).
Usage: transfer_study.py ENGINE_DIR OUT_DIR"""
import json, sys, os, re, math, gzip, hashlib, collections
import numpy as np, statsmodels.api as sm
E, OUT = sys.argv[1], sys.argv[2]; CP = '/root/cfbd_pull/'
P = json.load(open(E + '/data/pool2.json'))['players']
CONF = {}
for c in json.load(open(E + '/data/coaches.json')):
    for s in c['seasons']: CONF[(s['school'], s['year'])] = s['conference']
def lvl(s, y):
    c = CONF.get((s, y))
    if c is None: return 0
    return 2 if c in ('SEC', 'Big Ten', 'Big 12', 'ACC') or s == 'Notre Dame' or (c in ('Pac-10', 'Pac-12') and y <= 2023) or (c == 'Big East' and y <= 2012) else 1
def nm(s): return re.sub(r'[^a-z]', '', re.sub(r'\b(jr|sr|ii|iii|iv|v)\b', '', (s or '').lower()))
MET = {'QB': ('passing', 'ATT'), 'RB': ('rushing', 'CAR'), 'WR': ('receiving', 'REC'), 'TE': ('receiving', 'REC'),
       'DL': ('defensive', 'TOT'), 'EDGE': ('defensive', 'TOT'), 'LB': ('defensive', 'TOT'), 'DB': ('defensive', 'TOT')}
pl = collections.defaultdict(float); team = collections.defaultdict(float)
for y in range(2009, 2026):
    f = f'{CP}stats_{y}.json'
    if not os.path.exists(f): continue
    for s in json.load(open(f)):
        try: v = float(s['stat'])
        except (TypeError, ValueError): continue
        k = (s['category'], s['statType'])
        if k in MET.values(): pl[(nm(s['player']), s['team'], y, k)] += v; team[(s['team'], y, k)] += v
def feats(r):
    """Pre-transfer features, or None if this isn't a usable transfer."""
    mv = sorted(m for m in r['mv'] if m[1] and m[1] != r['committedTo'])
    if not mv or r['pg'] not in MET or r['exp'] is None: return None
    ym, dest, orig = mv[0][0], mv[0][1], r['committedTo']
    if r['draftYear'] and r['draftYear'] <= ym: return None          # moved after the draft: not a transfer outcome
    k = MET[r['pg']]; sh = [pl[(nm(r['name']), orig, y, k)] / team[(orig, y, k)] for y in range(r['year'], ym) if team.get((orig, y, k))]
    if not any(team.get((orig, y, k)) for y in range(r['year'], ym)) : return None   # no stats coverage for his seasons there
    best = max(sh) if sh else 0.0
    d = lvl(dest, ym) - lvl(orig, ym - 1)
    return dict(share=best, tier=0 if best < .02 else 1 if best < .10 else 2 if best < .30 else 3, pre=min(4, ym - r['year']),
                up=int(d > 0), down=int(d < 0), ym=ym)
rows = []
for r in P:
    f = feats(r)
    if f: rows.append(dict(r=r, **f))
def X(rs, full=True):
    cols = [[1.0, math.log(max(.05, q['r']['full'])), q['tier'] == 1, q['tier'] == 2, q['tier'] == 3, q['pre'], q['up'], q['down']] for q in rs]
    a = np.array(cols, dtype=float); return a if full else a[:, :2]
def dev(y, mu): mu = np.maximum(mu, 1e-9); t = np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0.0); return 2 * np.mean(t - (y - mu))
tr = [q for q in rows if 2009 <= q['r']['year'] <= 2018 and q['r']['k'] == 8]
y = np.array([q['r']['pts'] for q in tr], float); cls = np.array([q['r']['year'] for q in tr])
res = dict(n=len(tr), drafted=int((y > 0).sum()), by_tier={t: [sum(1 for q in tr if q['tier'] == t), round(float(np.mean([q['r']['pts'] for q in tr if q['tier'] == t] or [0])), 2),
           round(float(np.mean([q['r']['full'] for q in tr if q['tier'] == t] or [0])), 2)] for t in range(4)})
o0 = np.zeros_like(y); o1 = np.zeros_like(y); o2 = np.zeros_like(y)
for c in sorted(set(cls)):   # leave one class out
    a, b = cls != c, cls == c
    o0[b] = np.array([q['r']['full'] for q in np.array(tr)[b]]) * y[a].sum() / sum(q['r']['full'] for q in np.array(tr)[a])   # today: recruiting expectation, rescaled
    m1 = sm.GLM(y[a], X([q for q, k in zip(tr, a) if k], False), family=sm.families.Poisson()).fit(); o1[b] = m1.predict(X([q for q, k in zip(tr, b) if k], False))
    m2 = sm.GLM(y[a], X([q for q, k in zip(tr, a) if k]), family=sm.families.Poisson()).fit(); o2[b] = m2.predict(X([q for q, k in zip(tr, b) if k]))
rng = np.random.default_rng(20261223); bs = []
for _ in range(2000):
    i = rng.integers(0, len(y), len(y)); bs.append(dev(y[i], o2[i]) - dev(y[i], o1[i]))
res['deviance'] = dict(today=round(dev(y, o0), 3), rating_refit=round(dev(y, o1), 3), pre_transfer=round(dev(y, o2), 3),
                       diff_vs_rating_refit=round(dev(y, o2) - dev(y, o1), 3), ci95=[round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)])
res['calibration_by_tier'] = {t: [round(float(y[[q['tier'] == t for q in tr]].sum() / max(1e-9, o0[[q['tier'] == t for q in tr]].sum())), 2),
                                  round(float(y[[q['tier'] == t for q in tr]].sum() / max(1e-9, o2[[q['tier'] == t for q in tr]].sum())), 2)] for t in range(4)}
M = sm.GLM(y, X(tr), family=sm.families.Poisson()).fit()
res['coef'] = dict(zip(['const', 'log_full', 'tier1', 'tier2', 'tier3', 'pre_seasons', 'up', 'down'], [round(float(v), 3) for v in M.params]))
fz = [q for q in rows if 2019 <= q['r']['year'] <= 2024 and not q['r']['draftYear']]
pred = M.predict(X(fz)) if fz else []
key = lambda r: hashlib.sha256(f"{r['name']}|{r['year']}|{r['committedTo']}".encode()).hexdigest()[:16]
frozen = dict(frozen='2026-12-23', note='Transfer career expectations from pre-transfer info, fit on 2009-2018 classes. Do not refit.', coef=res['coef'],
              rows=[dict(key=key(q['r']), year=q['r']['year'], pos=q['r']['pg'], tier=q['tier'], up=q['up'], down=q['down'], cur=round(q['r']['full'], 4), t=round(float(p), 4)) for q, p in zip(fz, pred)])
raw = json.dumps(frozen, separators=(',', ':')).encode(); gzip.open(f'{OUT}/frozen_transfers_2026-12-23.json.gz', 'wb').write(raw)
res['frozen'] = dict(rows=len(fz), sha256=hashlib.sha256(raw).hexdigest())
json.dump(res, open(f'{OUT}/transfer_study.json', 'w'), indent=1); print(json.dumps(res, indent=1))
