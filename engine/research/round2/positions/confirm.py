"""Confirmation, run ONCE after FROZEN_SPEC.md. Everything fitted on 2002-2012 classes; scored on
A = 2013-2016 (coach-level results there were previously examined in the Dec. 23 test) and B = 2017-2020 (never examined;
2019-2020 expectations scaled by development-fitted timing shares), plus B-mature = 2017-2018."""
import json, collections
import numpy as np
from scipy import stats
import dev
from lib import *
DEV = range(2002, 2013); TS = timing_share(DEV)
WIN = {'A 2013-2016': (range(2013, 2017), None), 'B 2017-2020': (range(2017, 2021), 'timing'), 'B-mature 2017-2018': (range(2017, 2019), None)}
rng = np.random.default_rng(21); OUT = {}
def garwood(x):
    lo = 0.0 if x <= 0 else stats.chi2.ppf(.025, 2 * x) / 2; return lo, stats.chi2.ppf(.975, 2 * x + 2) / 2
def interval(u):
    k = u['s2'] / u['E']; lo, hi = garwood(u['A'] / k); return lo * k / u['E'], hi * k / u['E']
for oc in ('drafted', 'pts'):
    efn = fit_exp(DEV, oc, False)
    for wname, (yrs, sc) in WIN.items():
        scale = (lambda y, oc=oc: TS[oc](y)) if sc else None
        key = f'{oc} | {wname}'; OUT[key] = {}
        for gname in ('position (9)', 'side (2)'):
            grp = GROUPINGS[gname]
            c = dev.chrono(oc, grp, False, folds=[(DEV, yrs)], vscale=scale)
            phi = phi_of(DEV, efn, oc, grp); U = units(yrs, efn, oc, grp, phi, scale=scale)
            vb = dev.variance_block(U, grp, boot=200)
            OUT[key][gname] = dict(chronological={p: c[p] for p in c if p.startswith('P')}, validation_units=c['validation_units'],
                                   position_specific_part_vs_leftover=c['position-specific part vs leftover, corr_E_weighted'],
                                   within_window_variance={g: dict(sd=v['sd_true_ratio_reml'], tau2=v['tau2_reml'], ci=v['tau2_reml_profile95'], rel20=v['reliability'][20], nstar=v['players_for_rel_0_5'], units=v['units']) for g, v in vb.items()})
            if gname == 'position (9)':
                rowsby = collections.defaultdict(list)
                for cc, L in D['byc'].items():
                    for r in L:
                        if r['year'] in yrs and r['pg'] in POS9: rowsby[r['pg']].append((cc, r))
                tot = cov = 0
                for rep in range(10):
                    for g, L in rowsby.items():
                        labs = [x for x, _ in L]; rng.shuffle(labs); UU = {}
                        for cc, (_, r) in zip(labs, L):
                            w = W(r); e = efn(r) * (scale(r['year']) if scale else 1); y = y_of(r, oc); u = UU.setdefault(cc, dict(A=0.0, E=0.0, n=0.0, s2=0.0))
                            u['A'] += w * y; u['E'] += w * e; u['n'] += w; u['s2'] += w * w * (e * (1 - min(e, .999)) if oc == 'drafted' else phi[g] * e)
                        mu = sum(u['A'] for u in UU.values()) / sum(u['E'] for u in UU.values())
                        for u in UU.values():
                            if u['n'] >= 5: lo, hi = interval(u); tot += 1; cov += lo <= mu <= hi
                real = [u for (cc, g), u in U.items() if u['n'] >= 5]
                mus = {g: sum(u['A'] for (cc, gg), u in U.items() if gg == g) / sum(u['E'] for (cc, gg), u in U.items() if gg == g) for g in POS9}
                excl = sum(1 for (cc, g), u in U.items() if u['n'] >= 5 and not (interval(u)[0] <= mus[g] <= interval(u)[1]))
                OUT[key]['interval'] = dict(shuffled_coverage=round(cov / tot, 3), real_units=len(real), real_share_excluding_window_mean=round(excl / len(real), 3),
                                            window_mean_ratio={g: round(v, 2) for g, v in mus.items()})
        print(key, json.dumps({g: {p: (v['chronological'][p]['deviance_gain_pct'], v['chronological'][p]['gain_boot95']) for p in v['chronological']} for g, v in OUT[key].items() if g != 'interval'}), OUT[key].get('interval'), flush=True)
json.dump(OUT, open('/home/claude/vettedcfb/engine/research/round2/positions/confirm_results.json', 'w'), indent=1, default=float)
