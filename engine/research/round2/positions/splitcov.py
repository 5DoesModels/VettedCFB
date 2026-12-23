"""Robustness check (development classes only): between-coach variance from the covariance of odd-class and
even-class ratios. Unlike method of moments / REML it does not rely on the modelled sampling variance, so it guards
against misspecified dispersion. Rank (Spearman) split-half correlations of raw ratios are NOT used: units with small
expected totals are mostly exact zeros in both halves, so ranks correlate through roster size alone."""
import json, numpy as np
from lib import *
DEV = range(2002, 2013); rng = np.random.default_rng(5)
GR = {'position (9)': GROUPINGS['position (9)'], 'unit (5)': GROUPINGS['unit (5)'], 'side (2)': GROUPINGS['side (2)'], 'overall': {g: 'ALL' for g in POS9 + ['ATH', 'ST']}}
out = {}
for oc in ('pts', 'drafted'):
    efn = fit_exp(DEV, oc, False)
    for gname, grp in GR.items():
        phi = phi_of(DEV, efn, oc, grp)
        U1 = units([y for y in DEV if y % 2], efn, oc, grp, phi); U0 = units([y for y in DEV if not y % 2], efn, oc, grp, phi)
        for g in sorted(set(grp.values())):
            ks = [k for k in U1 if k[1] == g and k in U0 and U1[k]['n'] >= 2 and U0[k]['n'] >= 2 and U1[k]['E'] > 0 and U0[k]['E'] > 0]
            a = np.array([U1[k]['R'] for k in ks]); b = np.array([U0[k]['R'] for k in ks]); w = 1 / np.array([U1[k]['V'] + U0[k]['V'] for k in ks])
            def est(ix):
                ww = w[ix]; ma = np.sum(ww * a[ix]) / ww.sum(); mb = np.sum(ww * b[ix]) / ww.sum(); return np.sum(ww * (a[ix] - ma) * (b[ix] - mb)) / ww.sum()
            t = est(np.arange(len(ks))); bs = [est(rng.integers(0, len(ks), len(ks))) for _ in range(1000)]
            out[f'{oc} | {gname} | {g}'] = dict(units=len(ks), tau2_crosshalf=round(t, 4), boot95=[round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)])
            print(oc, gname, g, out[f'{oc} | {gname} | {g}'])
json.dump(out, open('splitcov_results.json', 'w'), indent=1)
