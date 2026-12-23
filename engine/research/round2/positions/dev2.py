"""Development classes only, part 2. Writes dev2_results.json.
Q3: player-level validation deviance and calibration, pooled vs position-specific rating curves (3 rolling folds).
MixedLM cross-check of the hierarchical result (Pearson residuals, coach intercept + coach:position component).
Interval check: coverage of the proposed display intervals when coach labels are shuffled within position (no true
coach differences), and the share of real coach-position units whose interval excludes 1."""
import json, collections, warnings
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from lib import *
warnings.filterwarnings('ignore')
DEV = range(2002, 2013)
FOLDS = [(range(2002, 2007), range(2007, 2009)), (range(2002, 2009), range(2009, 2011)), (range(2002, 2011), range(2011, 2013))]
rng = np.random.default_rng(3); OUT = {}

OUT0=None
# ---- Q3: player-level deviance and calibration ----
q3 = {}
for oc in ('pts', 'drafted'):
    tot = collections.defaultdict(float); cal = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))
    for fy, vy in FOLDS:
        for name, ps in (('pooled curve', False), ('position curves', True)):
            efn = fit_exp(fy, oc, ps)
            val = [r for r in P if r['year'] in vy and r['pg'] in POS9]
            y = np.array([y_of(r, oc) for r in val]); e = np.array([efn(r) for r in val])
            if oc == 'drafted':
                e = np.clip(e, 1e-6, 1 - 1e-6); d = -2 * np.sum(y * np.log(e) + (1 - y) * np.log(1 - e))
            else: d = poisson_dev(y, e)
            tot[name] += d
            for r, yy, ee in zip(val, y, e): x = cal[name][r['pg']]; x[0] += yy; x[1] += ee
    q3[oc] = dict(validation_deviance={k: round(v, 1) for k, v in tot.items()},
                  calibration_actual_over_expected={k: {g: round(a / b, 3) for g, (a, b) in sorted(v.items())} for k, v in cal.items()})
    print(oc, q3[oc])
OUT['Q3_player_level'] = q3

# ---- MixedLM cross-check on Pearson residuals ----
efn = fit_exp(DEV, 'pts', False); phi = phi_of(DEV, efn, 'pts', {g: g for g in POS9})
rows = []
for c, L in D['byc'].items():
    for r in L:
        if r['year'] in DEV and r['pg'] in POS9 and W(r) >= 0.5:
            e = efn(r); rows.append(dict(coach=c, pg=r['pg'], z=(y_of(r, 'pts') - e) / np.sqrt(phi[r['pg']] * e)))
df = pd.DataFrame(rows)
m = smf.mixedlm('z ~ C(pg)', df, groups='coach', re_formula='1', vc_formula={'cp': '0 + C(pg)'}).fit(reml=True, method=['lbfgs'])
OUT['mixedlm_pearson'] = dict(rows=len(df), coaches=int(df.coach.nunique()), coach_var=float(m.cov_re.iloc[0, 0]), coach_x_position_var=float(m.vcomp[0]),
                              residual_var=float(m.scale))
try: OUT['mixedlm_pearson']['se_params_tail'] = [float(x) for x in np.asarray(m.bse)[-2:]]
except Exception as ex: OUT['mixedlm_pearson']['se_note'] = str(ex)[:80]
print(OUT['mixedlm_pearson'])

# ---- display intervals: scaled-Poisson (points) and Poisson (drafted count) ----
def garwood(x, a=0.05):
    lo = 0.0 if x <= 0 else stats.chi2.ppf(a / 2, 2 * x) / 2; hi = stats.chi2.ppf(1 - a / 2, 2 * x + 2) / 2; return lo, hi
def interval(u, oc):
    """95% interval for the actual/expected ratio of one coach-position unit."""
    k = u['s2'] / u['E']          # model variance per unit of expectation: phi*w for points, w*(1-e) for drafted counts
    lo, hi = garwood(u['A'] / k); return lo * k / u['E'], hi * k / u['E']
cov = {}
for oc in ('pts', 'drafted'):
    efn = fit_exp(DEV, oc, False); grp = {g: g for g in POS9}; phi = phi_of(DEV, efn, oc, grp)
    if oc == 'drafted': phi = {g: 1.0 for g in POS9}
    real = units(DEV, efn, oc, grp, phi)
    # shuffled: permute coach labels among credited rows within position
    rowsby = collections.defaultdict(list)
    for c, L in D['byc'].items():
        for r in L:
            if r['year'] in DEV and r['pg'] in POS9: rowsby[r['pg']].append((c, r))
    res = collections.defaultdict(lambda: [0, 0, 0, 0])   # n-band -> [units, covered(shuffled), units real, excl real]
    for rep in range(20):
        for g, L in rowsby.items():
            labs = [c for c, _ in L]; rng.shuffle(labs); U = {}
            for c, r in zip(labs, L):
                r = r[1]; w = W(r); e = efn(r); y = y_of(r, oc); u = U.setdefault(c, dict(A=0.0, E=0.0, n=0.0, s2=0.0))
                u['A'] += w * y; u['E'] += w * e; u['n'] += w; u['s2'] += w * w * (e * (1 - min(e, .999)) if oc == 'drafted' else phi[g] * e)
            mu = sum(u['A'] for u in U.values()) / sum(u['E'] for u in U.values())
            for u in U.values():
                if u['n'] < 5: continue
                b = '5-9' if u['n'] < 10 else '10-19' if u['n'] < 20 else '20+'
                lo, hi = interval(u, oc); res[b][0] += 1; res[b][1] += (lo <= mu <= hi)
    for (c, g), u in real.items():
        if u['n'] < 5: continue
        b = '5-9' if u['n'] < 10 else '10-19' if u['n'] < 20 else '20+'
        lo, hi = interval(u, oc); res[b][2] += 1; res[b][3] += not (lo <= 1 <= hi)
    cov[oc] = {b: dict(shuffled_coverage=round(v[1] / v[0], 3), real_units=v[2], real_share_excluding_1=round(v[3] / v[2], 3)) for b, v in sorted(res.items())}
    print(oc, cov[oc])
OUT['interval_check_dev'] = cov
json.dump(OUT, open('/home/claude/vettedcfb/engine/research/round2/positions/dev2_results.json', 'w'), indent=1, default=float)
