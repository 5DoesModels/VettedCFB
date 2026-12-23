"""Independent strict out-of-sample test of v1.6 vs v1.5 coach development (written from scratch, Dec. 23 2026).
Everything (expected points, class factors, position factors, maturity curve, level factors, shrinkage K) is fitted on
signing classes 2002-2012 only. Test = classes 2013-2018 (main) and 2013-2020 (sensitivity).
Usage: python3 oos_test.py  -> writes results.json next to this file."""
import json, pickle, collections, math, os, sys
import numpy as np
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__))
POOL = json.load(open('/home/claude/vetted-cfb/engine/data/pool2.json'))
PL = POOL['players']; LAST = POOL['last']
D = pickle.load(open('/tmp/aud/dump.pkl', 'rb'))
CONF = D['CONF']; CAREER = D['CAREER']
TR = range(2002, 2013)
rng = np.random.default_rng(20261223)

# ---------- level of a school in a season ----------
P4 = {'SEC', 'Big Ten', 'Big 12', 'ACC', 'Pac-12', 'Pac-10', 'Big East'}
def level(s, y):
    if s == 'Notre Dame': return 'P'
    cf = CONF.get((s, y)) or CONF.get((s, y + 1)) or CONF.get((s, y - 1)) or ''
    if cf == 'Big East' and y > 2012: return 'G'
    if cf in ('Pac-12', 'Pac-10') and y > 2023: return 'G'
    return 'P' if cf in P4 else ('G' if cf else None)
def sg(st): return min(4, st or 0) if (st or 0) >= 2 else 0   # star groups 0/2/3/4+ (1-star folded into 0)

# ---------- expected-points model, fitted on training classes only ----------
def bucket(p):
    s = p['stars'] or 0
    if s < 5:
        band = -1 if (p.get('rating') == 0.7 and s == 2) else min(9, max(0, int(((p['rating'] or 0.7) - 0.70) * 30)))
    else: band = 9
    return (p['recruitType'] != 'HighSchool', s, band)
def fit_expected(train, test_cf_mode):
    by = collections.defaultdict(list); bys = collections.defaultdict(list)
    for p in train: b = bucket(p); by[b].append(p['pts']); bys[b[:2]].append(p['pts'])
    allm = np.mean([p['pts'] for p in train])
    def e0(b):
        n = len(by.get(b, [])); sm = np.mean(bys[b[:2]]) if bys.get(b[:2]) else allm
        return (sum(by.get(b, [])) + 150 * sm) / (n + 150)
    bp = collections.defaultdict(lambda: [0., 0.])
    for p in train: x = bp[(p['pg'], bucket(p)[1])]; x[0] += p['pts']; x[1] += e0(bucket(p))
    PF = {k: (a + 50) / (b + 50) for k, (a, b) in bp.items()}
    # maturity curve (share of draft points by draft-year offset), training classes only
    off = collections.Counter()
    for p in train:
        if p['draftYear'] and p['pts']: off[p['draftYear'] - p['year']] += p['pts']
    T = sum(off.values()); M = [sum(off[j] for j in range(1, k + 1)) / T for k in range(9)]
    def full(p): return e0(bucket(p)) * PF.get((p['pg'], bucket(p)[1]), 1)
    # class factors on training classes (training data only)
    cl = collections.defaultdict(lambda: [0., 0.])
    for p in train: cl[p['year']][0] += p['pts']; cl[p['year']][1] += full(p)
    CF = {y: a / b for y, (a, b) in cl.items()}
    return full, M, CF
def score_pool(full, M, CF, test_cf_mode):
    """expected points for every player 2002-2020. test classes get: 'none' (1.0), 'last3' (mean of 2010-2012 factors,
    a forecastable value), or 'leak' (each test class scaled to its own actual total: uses test outcomes)."""
    E = {}
    for p in PL:
        if not 2002 <= p['year'] <= 2020: continue
        k = min(8, LAST - p['year']); E[p['i']] = full(p) * M[k]
    last3 = np.mean([CF[y] for y in (2010, 2011, 2012)])
    tc = collections.defaultdict(lambda: [0., 0.])
    for p in PL:
        if 2013 <= p['year'] <= 2020: tc[p['year']][0] += p['pts']; tc[p['year']][1] += E[p['i']]
    for p in PL:
        if p['i'] not in E: continue
        y = p['year']
        if y in TR: f = CF[y]
        elif test_cf_mode == 'none': f = 1.0
        elif test_cf_mode == 'last3': f = last3
        else: f = tc[y][0] / tc[y][1]
        E[p['i']] *= f
    return E

TRAIN = [p for p in PL if p['year'] in TR]
assert all(min(8, LAST - p['year']) == 8 for p in TRAIN)

# ---------- coach rows ----------
KEY = {(p['name'], p['year'], p['committedTo']): p for p in PL}
def cred(r):
    if r.get('_cs'): return r['_cs']
    if r['draftYear']: return r['draftTeam']
    d = [m[1] for m in (r['mv'] or []) if m[1]]; return d[-1] if d else r['committedTo']
ROWS = {}
for c in D['coaches']:
    rs = []
    for r in D['byc'].get(c['name'], []):
        p = KEY[(r['name'], r['year'], r['committedTo'])]
        w = r['_w'] if r['_w'] is not None else 1.0
        assert abs(r['pts'] - p['pts'] * w) < 1e-6
        rs.append(dict(p=p, w=w, y=r['year'], school=cred(r), stars=p['stars']))
    ROWS[c['name']] = rs
NS = {c['name']: c['ns'] for c in D['coaches']}
def seasons(c, lo, hi):
    return sum(1 for s in CAREER.get(c, []) if lo <= s['year'] <= hi and 2004 <= s['year'] <= 2025 and (s.get('games') or 0) > 0)

# ---------- level factors (training only), then shrinkage K (training only) ----------
def fit_LF(E):
    a = collections.defaultdict(lambda: [0., 0.])
    for p in TRAIN:
        L = level(p['committedTo'], p['year'])
        if L: x = a[(L, sg(p['stars']))]; x[0] += p['pts']; x[1] += E[p['i']]
    return {k: (u + 20) / (v + 20) for k, (u, v) in a.items()}
def pae(row, E, LF, adj):
    e = E[row['p']['i']]
    if adj: e *= LF.get((level(row['school'], row['y'] + 1) or 'G', sg(row['stars'])), 1)
    return row['p']['pts'] - e   # per full player; contribution = w * pae
def fit_K(E, LF, adj):
    """method of moments: y_ij = theta_i + e_ij with Var(e_ij) = s2 / w_ij. K = s2 / tau2."""
    groups = []
    for c, rs in ROWS.items():
        t = [r for r in rs if r['y'] in TR and r['w'] > 0]
        W = sum(r['w'] for r in t)
        if W < 5: continue
        v = np.array([pae(r, E, LF, adj) for r in t]); w = np.array([r['w'] for r in t])
        groups.append((v, w))
    num = sum((w * (v - (w * v).sum() / w.sum()) ** 2).sum() for v, w in groups)
    den = sum(len(v) - 1 for v, w in groups)
    s2 = num / den
    m = np.array([(w * v).sum() / w.sum() for v, w in groups]); W = np.array([w.sum() for v, w in groups])
    mu = (W * m).sum() / W.sum()
    # E[sum W_i (m_i - mu)^2] = (n-1) s2 + tau2 (sum W - sum W^2/sum W)
    tau2 = ((W * (m - mu) ** 2).sum() - (len(m) - 1) * s2) / (W.sum() - (W ** 2).sum() / W.sum())
    return s2 / tau2, s2, tau2, len(groups)

# ---------- measures ----------
def measure(kind, rs, E, LF, K, ns):
    W = sum(r['w'] for r in rs)
    adj = kind in ('level only', 'v1.6', 'level per-player')
    s = sum(r['w'] * pae(r, E, LF, adj) for r in rs)
    if kind == 'v1.5 career-ns': return s / ns['career']
    if kind == 'v1.5 period-seasons': return s / max(1, ns['period'])
    if kind in ('v1.5 per-player', 'level per-player'): return s / W
    if kind in ('shrink only', 'v1.6'): return s / (W + K[adj])
    if kind == 'level only': return s / ns['career']   # level adjustment on the current per-season scale
KINDS = ['v1.5 career-ns', 'v1.5 period-seasons', 'v1.5 per-player', 'level only', 'level per-player', 'shrink only', 'v1.6']

def boot_r(x, y, B=2000):
    n = len(x[KINDS[0]]); idx = rng.integers(0, n, size=(B, n)); out = {}
    for k in KINDS:
        a = np.array(x[k]); b = np.array(y[k]); out[k] = np.array([np.corrcoef(a[i], b[i])[0, 1] for i in idx])
    return out, idx
def loo_mse(xv, yv):
    """standardize both, predict test from training by a linear map fitted leave-one-out; return MSE (lower = better)"""
    x = (np.array(xv) - np.mean(xv)) / np.std(xv); y = (np.array(yv) - np.mean(yv)) / np.std(yv); n = len(x); err = []
    for i in range(n):
        m = np.ones(n, bool); m[i] = False
        b, a = np.polyfit(x[m], y[m], 1); err.append((y[i] - (a + b * x[i])) ** 2)
    return float(np.mean(err))
def loo_mse_raw(xv, yv, wts=None):
    """predict a COMMON raw target (unstandardized) from each measure, LOO linear map, share-weighted MSE"""
    x = np.array(xv); y = np.array(yv); n = len(x); wts = np.ones(n) if wts is None else np.array(wts); err = []
    for i in range(n):
        m = np.ones(n, bool); m[i] = False
        b, a = np.polyfit(x[m], y[m], 1, w=np.sqrt(wts[m])); err.append(wts[i] * (y[i] - (a + b * x[i])) ** 2)
    return float(np.sum(err) / wts.sum())

def run(test_years, cf_mode, minw=15, label=''):
    full, M, CF = fit_expected(TRAIN, cf_mode); E = score_pool(full, M, CF, cf_mode); LF = fit_LF(E)
    K = {False: fit_K(E, LF, False), True: fit_K(E, LF, True)}; Kc = {a: K[a][0] for a in K}
    tlo, thi = test_years
    X = {k: [] for k in KINDS}; Y = {k: [] for k in KINDS}; names = []; WT = []; tgt = collections.defaultdict(list); movers = []
    for c, rs in ROWS.items():
        a = [r for r in rs if r['y'] in TR]; b = [r for r in rs if tlo <= r['y'] <= thi]
        Wa = sum(r['w'] for r in a); Wb = sum(r['w'] for r in b)
        if Wa < minw or Wb < minw: continue
        names.append(c); WT.append(Wb)
        nsa = dict(career=NS[c], period=seasons(c, 2003, 2016)); nsb = dict(career=NS[c], period=seasons(c, tlo + 1, thi + 4))
        for k in KINDS: X[k].append(measure(k, a, E, LF, Kc, nsa)); Y[k].append(measure(k, b, E, LF, Kc, nsb))
        # common targets: raw per-player test pae, and level-adjusted per-player test pae
        tgt['raw per-player'].append(sum(r['w'] * pae(r, E, LF, False) for r in b) / Wb)
        tgt['level-adj per-player'].append(sum(r['w'] * pae(r, E, LF, True) for r in b) / Wb)
        sa = collections.Counter(); sb = collections.Counter()
        for r in a: sa[r['school']] += r['w']
        for r in b: sb[r['school']] += r['w']
        top = sa.most_common(1)[0][0]; movers.append(sb[top] / Wb < 0.5)
    n = len(names); res = dict(label=label, test=test_years, class_factor_mode=cf_mode, coaches=n,
                               K={str(a): dict(K=round(K[a][0], 1), s2=round(K[a][1], 1), tau2=round(K[a][2], 2), coaches=K[a][3]) for a in K},
                               LF={f'{k[0]}{k[1]}': round(v, 3) for k, v in sorted(LF.items())}, train_class_factors={y: round(v, 3) for y, v in CF.items()},
                               measures={})
    bs, idx = boot_r(X, Y)
    for k in KINDS:
        r = stats.pearsonr(X[k], Y[k])[0]; rho = stats.spearmanr(X[k], Y[k])[0]
        res['measures'][k] = dict(pearson=round(r, 3), pearson_ci=[round(float(q), 3) for q in np.percentile(bs[k], [2.5, 97.5])],
                                  spearman=round(rho, 3), loo_mse_std=round(loo_mse(X[k], Y[k]), 3),
                                  common_target_mse={t: round(loo_mse_raw(X[k], v, WT), 2) for t, v in tgt.items()},
                                  common_target_r={t: round(stats.pearsonr(X[k], v)[0], 3) for t, v in tgt.items()})
    def diff(a, b):
        d = bs[a] - bs[b]; return dict(point=round(res['measures'][a]['pearson'] - res['measures'][b]['pearson'], 3),
                                       ci=[round(float(q), 3) for q in np.percentile(d, [2.5, 97.5])], p_le_0=round(float((d <= 0).mean()), 4))
    res['diffs'] = {f'{a} - {b}': diff(a, b) for a, b in [('v1.6', 'v1.5 career-ns'), ('v1.6', 'v1.5 period-seasons'), ('v1.6', 'v1.5 per-player'),
                    ('shrink only', 'v1.5 per-player'), ('level per-player', 'v1.5 per-player'), ('v1.6', 'shrink only'), ('level only', 'v1.5 career-ns')]}
    # bootstrap the common-target MSE difference (v1.6 vs v1.5 career-ns), raw target, without LOO (in-sample linear fit) for speed
    def mse_fit(x, y, w):
        b, a = np.polyfit(x, y, 1, w=np.sqrt(w)); return np.sum(w * (y - a - b * x) ** 2) / w.sum()
    for t, v in tgt.items():
        yv = np.array(v); w = np.array(WT); d = []
        for i in idx[:1000]:
            d.append(mse_fit(np.array(X['v1.6'])[i], yv[i], w[i]) - mse_fit(np.array(X['v1.5 career-ns'])[i], yv[i], w[i]))
        res['diffs'][f'MSE v1.6 - v1.5 career-ns, target {t}'] = dict(ci=[round(float(q), 2) for q in np.percentile(d, [2.5, 97.5])])
    mv = np.array(movers); res['movers'] = dict(n=int(mv.sum()))
    if mv.sum() >= 5:
        res['movers'].update({k: round(stats.pearsonr(np.array(X[k])[mv], np.array(Y[k])[mv])[0], 3) for k in KINDS})
        res['movers']['stayers_n'] = int((~mv).sum())
        res['movers']['stayers'] = {k: round(stats.pearsonr(np.array(X[k])[~mv], np.array(Y[k])[~mv])[0], 3) for k in KINDS}
    # talent dependence of the training measure (Spearman with mean expected points per player)
    return res

def sanity():
    """reproduce the original (leaky) 0.36 / 0.48 from the dump's current-model values"""
    import importlib
    xs = collections.defaultdict(list); ys = collections.defaultdict(list)
    for c in D['coaches']:
        if c['ns'] < 4: continue
        rs = [r for r in D['byc'][c['name']] if r['exp'] is not None]
        a = [r for r in rs if r['year'] <= 2012]; b = [r for r in rs if 2013 <= r['year'] <= 2020]
        wa = sum(r['_w'] or 1 for r in a); wb = sum(r['_w'] or 1 for r in b)
        if wa < 15 or wb < 15: continue
        xs['ps'].append(sum(r['pae'] for r in a) / c['ns']); ys['ps'].append(sum(r['pae'] for r in b) / c['ns'])
    return dict(coaches=len(xs['ps']), per_season_r_leaky=round(stats.pearsonr(xs['ps'], ys['ps'])[0], 3))

if __name__ == '__main__':
    out = dict(sanity=sanity(), runs=[])
    for ty, mode, lab in [((2013, 2018), 'last3', 'MAIN strict: test 2013-18, test class factor = mean 2010-12 (forecastable)'),
                          ((2013, 2018), 'none', 'strict: test 2013-18, no class factor on test'),
                          ((2013, 2018), 'leak', 'semi-strict: test 2013-18, each test class scaled to its own total (uses test totals)'),
                          ((2013, 2020), 'last3', 'sensitivity: test 2013-20 (2019-20 not fully observed; training maturity curve)'),
                          ((2013, 2020), 'leak', 'sensitivity: test 2013-20 with own-class factors (closest to original setup)')]:
        r = run(ty, mode, label=lab); out['runs'].append(r)
        print('\n==', lab, '| coaches', r['coaches'], '| K', r['K'])
        for k, v in r['measures'].items(): print(f"  {k:22s} r={v['pearson']:.3f} {v['pearson_ci']} rho={v['spearman']:.3f} mseStd={v['loo_mse_std']} cmn={v['common_target_mse']} cr={v['common_target_r']}")
        for k, v in r['diffs'].items(): print('  ', k, v)
        print('  movers', r['movers'])
    print('LF', out['runs'][0]['LF'])
    print('sanity', out['sanity'])
    json.dump(out, open(os.path.join(HERE, 'results.json'), 'w'), indent=1)
