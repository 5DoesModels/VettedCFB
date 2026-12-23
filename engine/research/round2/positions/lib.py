"""Position-evaluation reliability study (round 2, question 3 of reports/prereg-dec23.md).
Shared code: training-only expectation fits, coach-position units, variance-component estimators, hierarchical BLUP.
Reimplements engine/research/audit/strict_oos.py, with one deliberate change: credited expectation = w * e(player),
matching credited points (byc 'pts' is already w * full points). strict_oos subtracts the unweighted expectation."""
import json, math, pickle, collections
import numpy as np
from scipy import optimize

D = pickle.load(open('/tmp/aud/dump.pkl', 'rb'))
P = json.load(open('/home/claude/vetted-cfb/engine/data/pool2.json'))['players']
CONF = D['CONF']
POS9 = ['QB', 'RB', 'WR', 'TE', 'OL', 'DL', 'EDGE', 'LB', 'DB']
GROUPINGS = {
    'position (9)': {g: g for g in POS9},
    'unit (5)': {'QB': 'SKILL', 'RB': 'SKILL', 'WR': 'SKILL', 'TE': 'SKILL', 'OL': 'OL', 'DL': 'FRONT', 'EDGE': 'FRONT', 'LB': 'LB', 'DB': 'DB'},
    'position room (7)': {'QB': 'QB', 'RB': 'RB', 'WR': 'REC', 'TE': 'REC', 'OL': 'OL', 'DL': 'DLINE', 'EDGE': 'DLINE', 'LB': 'LB', 'DB': 'DB'},
    'side (2)': {'QB': 'OFF', 'RB': 'OFF', 'WR': 'OFF', 'TE': 'OFF', 'OL': 'OFF', 'DL': 'DEF', 'EDGE': 'DEF', 'LB': 'DEF', 'DB': 'DEF'},
}
_PP = {(r['name'], r['year'], r['committedTo']): r for r in P}
for r in P: r['_w'] = 1.0

def W(r): return r.get('_w') or 1.0
def y_of(r, outcome):
    q = _PP[(r['name'], r['year'], r['committedTo'])]
    if outcome == 'pts': return q['pts']
    if outcome == 'drafted': return 1.0 if q['pts'] > 0 else 0.0
    if outcome == 'round': return (8 - q['round']) if q['pts'] > 0 else 0.0
    raise ValueError(outcome)

def lvl(s, y):
    cf = CONF.get((s, y - 1)) or CONF.get((s, y)) or ''
    return s == 'Notre Dame' or cf in ('SEC', 'Big Ten', 'Big 12', 'ACC') or (cf in ('Pac-10', 'Pac-12') and y - 1 <= 2023) or (cf == 'Big East' and y - 1 <= 2012)
def last(r):
    d = [m[1] for m in (r.get('mv') or []) if m[1]]; return d[-1] if d else r['committedTo']
def cred(r): return r.get('_cs') or (r['draftTeam'] if r['draftYear'] else last(r))
def bucket(r):
    s = r['stars'] or 0
    return (r['recruitType'] != 'HighSchool', s, 9 if s >= 5 else (-1 if (r.get('rating') == 0.7 and s == 2) else min(9, int(((r.get('rating') or 0.7) - 0.70) * 30))))

def fit_exp(years, outcome='pts', pos_specific=False, level=True):
    """Expectation e(r) per (full-credit) player, fitted on pool classes in `years` only. Same structure and prior
    strengths as strict_oos (150 players per bucket; 50 and 20 points for position and level factors, rescaled to the
    outcome's mean). pos_specific adds a bucket-within-position curve shrunk (100 players) toward the pooled curve."""
    tr = [r for r in P if r['year'] in years]
    ys = {id(r): y_of(r, outcome) for r in tr}
    allm = np.mean(list(ys.values())); ptsm = np.mean([r['pts'] for r in tr]); sc = allm / ptsm
    by = collections.defaultdict(list); bys = collections.defaultdict(list)
    for r in tr: b = bucket(r); by[b].append(ys[id(r)]); bys[b[:2]].append(ys[id(r)])
    E0 = {}
    for b, v in by.items():
        sm = np.mean(bys[b[:2]]) if bys[b[:2]] else allm; E0[b] = (sum(v) + 150 * sm) / (len(v) + 150)
    def e0(r):
        b = bucket(r)
        if b in E0: return E0[b]
        return np.mean(bys[b[:2]]) if bys.get(b[:2]) else allm
    pf = collections.defaultdict(lambda: [0.0, 0.0])
    for r in tr: x = pf[(r['pg'], bucket(r)[1])]; x[0] += ys[id(r)]; x[1] += e0(r)
    PF = {k: (a + 50 * sc) / (b + 50 * sc) for k, (a, b) in pf.items()}
    def e1(r): return e0(r) * PF.get((r['pg'], bucket(r)[1]), 1.0)
    if pos_specific:
        pb = collections.defaultdict(lambda: [0.0, 0.0, 0])
        for r in tr: x = pb[(r['pg'],) + bucket(r)]; x[0] += ys[id(r)]; x[1] += e1(r); x[2] += 1
        PB = {k: (a + 100 * (b / n)) / (b + 100 * (b / n)) if b > 0 else 1.0 for k, (a, b, n) in pb.items()}
        def e2(r): return e1(r) * PB.get((r['pg'],) + bucket(r), 1.0)
    else: e2 = e1
    if not level: return e2
    lf = collections.defaultdict(lambda: [0.0, 0.0])
    for r in tr: x = lf[(lvl(cred(r), r['year'] + 1), min(4, r['stars'] or 0))]; x[0] += ys[id(r)]; x[1] += e2(r)
    LF = {k: (a + 20 * sc) / (b + 20 * sc) for k, (a, b) in lf.items()}
    def e3(r): return e2(r) * LF.get((lvl(cred(r), r['year'] + 1), min(4, r['stars'] or 0)), 1.0)
    return e3

def timing_share(dev_years=range(2002, 2013), last_draft=2026):
    """Share of eventual outcome realized within k draft years of signing, fitted on development classes only."""
    out = {}
    for oc in ('pts', 'drafted', 'round'):
        cnt = collections.Counter(); tot = 0.0
        for r in P:
            if r['year'] in dev_years and r['pts'] > 0:
                v = y_of(r, oc); cnt[r['draftYear'] - r['year']] += v; tot += v
        out[oc] = lambda yr, cnt=cnt, tot=tot: sum(v for k, v in cnt.items() if k <= last_draft - yr) / tot
    return out

def phi_of(years, efn, outcome, grp):
    """Pearson dispersion by group, on training classes: var(y) = phi * e (pts, round) or e(1-e) (drafted)."""
    num = collections.defaultdict(float); n = collections.Counter()
    for r in P:
        if r['year'] in years and r['pg'] in grp:
            e = max(efn(r), 1e-6); y = y_of(r, outcome)
            vv = e * (1 - min(e, .999)) if outcome == 'drafted' else e
            num[grp[r['pg']]] += (y - e) ** 2 / vv; n[grp[r['pg']]] += 1
    return {g: num[g] / n[g] for g in num}

def units(years, efn, outcome, grp, phi, scale=None, coaches=None):
    """Coach x group units over classes in `years`: A (credited actual), E (credited expected), n (credited players),
    V (sampling variance of R=A/E). scale(year) multiplies e for immature classes."""
    U = {}
    for c, rows in D['byc'].items():
        if coaches is not None and c not in coaches: continue
        for r in rows:
            if r['year'] not in years or r['pg'] not in grp: continue
            g = grp[r['pg']]; w = W(r); e = efn(r) * (scale(r['year']) if scale else 1.0); y = y_of(r, outcome)
            u = U.setdefault((c, g), dict(A=0.0, E=0.0, n=0.0, s2=0.0, players=0))
            u['A'] += w * y; u['E'] += w * e; u['n'] += w; u['players'] += 1
            u['s2'] += w * w * (e * (1 - min(e, .999)) if outcome == 'drafted' else phi[g] * e)
    for u in U.values():
        u['R'] = u['A'] / u['E'] if u['E'] > 0 else float('nan'); u['V'] = u['s2'] / u['E'] ** 2 if u['E'] > 0 else float('inf')
    return U

# ---------- between-coach variance: method of moments and REML (normal-normal, known sampling variances) ----------
def tau2_mom(R, V):
    w = 1 / V; mu = np.sum(w * R) / np.sum(w); Q = np.sum(w * (R - mu) ** 2)
    return max(0.0, (Q - (len(R) - 1)) / (np.sum(w) - np.sum(w ** 2) / np.sum(w)))
def reml_nll(t2, R, V):
    s = t2 + V; w = 1 / s; mu = np.sum(w * R) / np.sum(w)
    return 0.5 * (np.sum(np.log(s)) + np.sum(w * (R - mu) ** 2) + math.log(np.sum(w)))
def tau2_reml(R, V):
    hi = max(1.0, 10 * np.var(R))
    r = optimize.minimize_scalar(lambda t: reml_nll(t, R, V), bounds=(0, hi), method='bounded', options={'xatol': 1e-7})
    return float(r.x) if reml_nll(r.x, R, V) < reml_nll(0.0, R, V) else 0.0
def reml_profile_ci(R, V, t2hat):
    f0 = reml_nll(t2hat, R, V); hi = max(1.0, 10 * np.var(R)); g = lambda t: reml_nll(t, R, V) - f0 - 1.92
    lo = 0.0 if g(0.0) <= 0 else optimize.brentq(g, 0.0, max(t2hat, 1e-12))
    up = optimize.brentq(g, max(t2hat, 1e-12), hi) if g(hi) > 0 else hi
    return lo, up

# ---------- hierarchical: theta_cg = mu_g + a_c + d_cg, a ~ N(0, tc2), d ~ N(0, td2) ----------
def by_coach(U, mu):
    C = collections.defaultdict(list)
    for (c, g), u in U.items(): C[c].append((g, u['R'] - mu[g], u['V']))
    return C
def hier_nll(params, C):
    tc2, td2 = params; tot = 0.0
    for c, L in C.items():
        r = np.array([x[1] for x in L]); v = np.array([x[2] for x in L]); S = tc2 * np.ones((len(L), len(L))) + np.diag(td2 + v)
        sign, ld = np.linalg.slogdet(S); tot += 0.5 * (ld + r @ np.linalg.solve(S, r))
    return tot
def hier_fit(C):
    best = None
    for x0 in ([0.01, 0.01], [0.05, 0.001], [0.001, 0.05]):
        r = optimize.minimize(hier_nll, x0, args=(C,), method='L-BFGS-B', bounds=[(0, 5), (0, 5)])
        if best is None or r.fun < best.fun: best = r
    return best.x, best.fun
def hier_profile_td2(C, td2hat, f0):
    def prof(td2): return optimize.minimize_scalar(lambda tc: hier_nll([tc, td2], C), bounds=(0, 5), method='bounded').fun
    g = lambda t: prof(t) - f0 - 1.92
    lo = 0.0 if g(0.0) <= 0 else optimize.brentq(g, 0.0, max(td2hat, 1e-9))
    hi = 0.5; up = optimize.brentq(g, max(td2hat, 1e-9), hi) if g(hi) > 0 else hi
    return lo, up, prof(0.0) - f0
def blup(C, tc2, td2):
    """Predicted true ratio deviation (from mu_g) for every (coach, group) in C, given all that coach's units."""
    out = {}
    for c, L in C.items():
        r = np.array([x[1] for x in L]); v = np.array([x[2] for x in L]); k = len(L)
        S = tc2 * np.ones((k, k)) + np.diag(td2 + v); a = np.linalg.solve(S, r)
        for i, (g, _, _) in enumerate(L):
            cov = tc2 * np.ones(k); cov[i] += td2; out[(c, g)] = float(cov @ a)
        out[(c, '__overall__')] = float(tc2 * np.ones(k) @ a)
    return out

def poisson_dev(A, mu):
    A = np.asarray(A); mu = np.maximum(np.asarray(mu), 1e-9)
    t = np.where(A > 0, A * np.log(np.where(A > 0, A, 1) / mu), 0.0)
    return 2 * np.sum(t - (A - mu))
def wcorr(x, y, w):
    x, y, w = map(np.asarray, (x, y, w)); mx = np.sum(w * x) / np.sum(w); my = np.sum(w * y) / np.sum(w)
    return np.sum(w * (x - mx) * (y - my)) / math.sqrt(np.sum(w * (x - mx) ** 2) * np.sum(w * (y - my) ** 2))
