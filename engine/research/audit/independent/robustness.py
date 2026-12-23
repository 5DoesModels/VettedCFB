"""Robustness add-ons for oos_test.py (main strict setup: test 2013-18, forecastable test class factor):
Spearman bootstrap of the difference, production K=50, influence (drop most influential coaches), talent dependence."""
import numpy as np, json, collections
from scipy import stats
import oos_test as T
full, M, CF = T.fit_expected(T.TRAIN, 'last3'); E = T.score_pool(full, M, CF, 'last3'); LF = T.fit_LF(E)
Kfit = {a: T.fit_K(E, LF, a)[0] for a in (False, True)}
def collect(K, lo=2013, hi=2018):
    X = collections.defaultdict(list); Y = collections.defaultdict(list); nm = []; tal = []
    for c, rs in T.ROWS.items():
        a = [r for r in rs if r['y'] in T.TR]; b = [r for r in rs if lo <= r['y'] <= hi]
        Wa = sum(r['w'] for r in a); Wb = sum(r['w'] for r in b)
        if Wa < 15 or Wb < 15: continue
        nm.append(c); tal.append(sum(r['w'] * E[r['p']['i']] for r in a) / Wa)
        nsa = dict(career=T.NS[c], period=T.seasons(c, 2003, 2016)); nsb = dict(career=T.NS[c], period=T.seasons(c, lo + 1, hi + 4))
        for k in T.KINDS: X[k].append(T.measure(k, a, E, LF, K, nsa)); Y[k].append(T.measure(k, b, E, LF, K, nsb))
    return {k: np.array(v) for k, v in X.items()}, {k: np.array(v) for k, v in Y.items()}, nm, np.array(tal)
out = {}
rng = np.random.default_rng(7)
for lab, K in (('K fitted on training (71/86)', Kfit), ('K=50 as shipped (fitted on all data)', {False: 50, True: 50}), ('K=25', {False: 25, True: 25}), ('K=150', {False: 150, True: 150})):
    X, Y, nm, tal = collect(K); n = len(nm); idx = rng.integers(0, n, (2000, n))
    sp = lambda a, b: stats.spearmanr(a, b)[0]
    d = np.array([sp(X['v1.6'][i], Y['v1.6'][i]) - sp(X['v1.5 career-ns'][i], Y['v1.5 career-ns'][i]) for i in idx])
    o = dict(pearson={k: round(stats.pearsonr(X[k], Y[k])[0], 3) for k in ('v1.5 career-ns', 'shrink only', 'v1.6')},
             spearman={k: round(sp(X[k], Y[k]), 3) for k in ('v1.5 career-ns', 'v1.5 per-player', 'shrink only', 'level per-player', 'v1.6')},
             spearman_diff_v16_v15=dict(point=round(sp(X['v1.6'], Y['v1.6']) - sp(X['v1.5 career-ns'], Y['v1.5 career-ns']), 3), ci=[round(q, 3) for q in np.percentile(d, [2.5, 97.5])]),
             talent_spearman_train={k: round(sp(tal, X[k]), 3) for k in ('v1.5 career-ns', 'v1.5 per-player', 'shrink only', 'v1.6')})
    if lab.startswith('K fitted'):
        # influence: drop coaches one at a time, find the 5 whose removal lowers v1.6-v1.5 Pearson gap... report r without top-5 |z| products
        for k in ('v1.5 career-ns', 'v1.6'):
            zx = (X[k] - X[k].mean()) / X[k].std(); zy = (Y[k] - Y[k].mean()) / Y[k].std(); top = np.argsort(-np.abs(zx * zy))[:5]
            keep = np.setdiff1d(np.arange(n), top)
            o.setdefault('drop_top5_influential', {})[k] = dict(dropped=[nm[i] for i in top], r=round(stats.pearsonr(X[k][keep], Y[k][keep])[0], 3))
        # same 5 dropped for both (union)
        u = set()
        for k in ('v1.5 career-ns', 'v1.6'): u |= set(o['drop_top5_influential'][k]['dropped'])
        keep = np.array([i for i in range(n) if nm[i] not in u])
        o['drop_union'] = {k: round(stats.pearsonr(X[k][keep], Y[k][keep])[0], 3) for k in ('v1.5 career-ns', 'v1.5 per-player', 'shrink only', 'v1.6')}
        o['drop_union_n'] = len(keep)
    out[lab] = o; print(lab, json.dumps(o, indent=0))
json.dump(out, open(T.HERE + '/robustness.json', 'w'), indent=1)
