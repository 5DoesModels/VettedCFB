"""Check of the MixedLM (Pearson-residual) cross-check: simulate development-class outcomes where every coach has ONE
ratio effect at all positions (no position-specific signal; coach SD 0.27 as estimated), then refit the same MixedLM.
If it still reports a coach x position variance, that component reflects roster mix, not position-specific coaching."""
import json, warnings, numpy as np, pandas as pd
import statsmodels.formula.api as smf
from lib import *
warnings.filterwarnings('ignore'); rng = np.random.default_rng(9); DEV = range(2002, 2013)
efn = fit_exp(DEV, 'pts', False); phi = phi_of(DEV, efn, 'pts', {g: g for g in POS9})
coaches = list(D['byc']); dc = dict(zip(coaches, rng.normal(0, 0.27, len(coaches))))
out = []
for rep in range(3):
    rows = []
    for c, L in D['byc'].items():
        for r in L:
            if r['year'] in DEV and r['pg'] in POS9 and W(r) >= 0.5:
                e = efn(r); mu = max(0.01, e * (1 + dc[c])); y = phi[r['pg']] * rng.poisson(mu / phi[r['pg']])
                rows.append(dict(coach=c, pg=r['pg'], z=(y - e) / np.sqrt(phi[r['pg']] * e)))
    df = pd.DataFrame(rows)
    m = smf.mixedlm('z ~ C(pg)', df, groups='coach', re_formula='1', vc_formula={'cp': '0 + C(pg)'}).fit(reml=True, method=['lbfgs'])
    out.append(dict(coach_var=float(m.cov_re.iloc[0, 0]), coach_x_position_var=float(m.vcomp[0]))); print(out[-1])
json.dump(out, open('mixsim_results.json', 'w'), indent=1)
