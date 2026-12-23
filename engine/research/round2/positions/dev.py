"""Development-class analysis (signing classes 2002-2012 only). Writes dev_results.json.
A: variance components and reliability on all development classes. B: odd/even split-half.
C: rolling-origin chronological folds (fit 2002-06 -> 07-08, 2002-08 -> 09-10, 2002-10 -> 11-12)."""
import json, sys, random, collections
import numpy as np
from scipy import stats
from lib import *

DEV = range(2002, 2013)
FOLDS = [(range(2002, 2007), range(2007, 2009)), (range(2002, 2009), range(2009, 2011)), (range(2002, 2011), range(2011, 2013))]
OUTCOMES = ['pts', 'drafted', 'round']; VARIANTS = {'pooled curve': False, 'position curves': True}
GR = dict(GROUPINGS); GR['overall (all players)'] = {g: 'ALL' for g in POS9 + ['ATH', 'ST']}
quick = len(sys.argv) > 1 and sys.argv[1] == 'quick'
SITE = json.load(open('/home/claude/vettedcfb/site/data.json'))
random.seed(11); rng = np.random.default_rng(11)

def site_counts(grp):
    out = collections.defaultdict(list)
    for c in SITE['coaches']:
        tot = collections.Counter()
        for pg, v in (c.get('pos') or {}).items():
            if pg in grp: tot[grp[pg]] += v[0]
        for g in set(grp.values()): out[g].append(tot[g])
    return out

def variance_block(U, grp, nmin=5, boot=300):
    res = {}; SC = site_counts(grp) if 'ALL' not in grp.values() else None
    for g in sorted(set(grp.values())):
        L = [u for (c, gg), u in U.items() if gg == g and u['n'] >= nmin and u['E'] > 0]
        if len(L) < 15: continue
        R = np.array([u['R'] for u in L]); V = np.array([u['V'] for u in L])
        mom = tau2_mom(R, V); reml = tau2_reml(R, V); ci = reml_profile_ci(R, V, reml)
        bs = []
        for _ in range(boot):
            ix = rng.integers(0, len(L), len(L)); bs.append(tau2_mom(R[ix], V[ix]))
        s2bar = sum(u['s2'] for u in L) / sum(u['n'] for u in L); ebar = sum(u['E'] for u in L) / sum(u['n'] for u in L)
        v1 = s2bar / ebar ** 2   # sampling variance of the ratio for ONE typical full-credit player
        rel = lambda n, t: t / (t + v1 / n) if t > 0 else 0.0
        nstar = v1 / reml if reml > 0 else float('inf'); nstar_hi = v1 / ci[0] if ci[0] > 0 else float('inf'); nstar_lo = v1 / ci[1]
        row = dict(units=len(L), mean_ratio=round(float(np.sum(R / V) / np.sum(1 / V)), 3), sd_true_ratio_reml=round(reml ** .5, 3),
                   tau2_mom=round(mom, 4), tau2_mom_boot95=[round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
                   tau2_reml=round(reml, 4), tau2_reml_profile95=[round(ci[0], 4), round(ci[1], 4)],
                   one_player_sampling_var=round(v1, 3), expected_per_player=round(ebar, 3),
                   reliability={n: [round(rel(n, reml), 2), round(rel(n, ci[0]), 2), round(rel(n, ci[1]), 2)] for n in (5, 10, 20, 40)},
                   players_for_rel_0_5=[round(x) if np.isfinite(x) else None for x in (nstar, nstar_lo, nstar_hi)])
        if SC is not None and np.isfinite(nstar):
            arr = np.array(SC[g]); row['site_coaches_with_n_ge_nstar'] = f"{int((arr >= nstar).sum())} of {int((arr >= 5).sum())} with 5+"
        res[g] = row
    return res

def split_half(efn, outcome, grp, phi):
    U1 = units([y for y in DEV if y % 2], efn, outcome, grp, phi); U0 = units([y for y in DEV if not y % 2], efn, outcome, grp, phi)
    res = {}
    for g in sorted(set(grp.values())):
        ks = [k for k in U1 if k[1] == g and k in U0 and U1[k]['n'] >= 3 and U0[k]['n'] >= 3 and U1[k]['E'] > 0 and U0[k]['E'] > 0]
        if len(ks) < 15: continue
        a = np.array([U1[k]['R'] for k in ks]); b = np.array([U0[k]['R'] for k in ks])
        cap = np.percentile(np.r_[a, b], 99); a2, b2 = np.minimum(a, cap), np.minimum(b, cap)
        r = np.corrcoef(a2, b2)[0, 1]; rs = stats.spearmanr(a, b)[0]
        bs = []
        for _ in range(500):
            ix = rng.integers(0, len(ks), len(ks)); bs.append(np.corrcoef(a2[ix], b2[ix])[0, 1])
        sb = lambda x: 2 * x / (1 + x) if x > -1 else float('nan')
        res[g] = dict(units=len(ks), r_half=round(r, 3), r_half_boot95=[round(float(np.nanpercentile(bs, 2.5)), 3), round(float(np.nanpercentile(bs, 97.5)), 3)],
                      spearman_half=round(rs, 3), spearman_brown_full=round(sb(r), 3))
    return res

def chrono(outcome, grp, pos_specific, fit_nmin=5, folds=None, vscale=None):
    """Pooled over the three development folds. Predict each validation unit's ratio (relative to the validation
    window's group mean) from fit-window data with five predictors."""
    preds = ['P0 average', 'P1 coach overall', 'P2 position only (shrunk)', 'P3 hierarchical', 'P4 position raw (today)']
    rec = []; fitpars = []
    for fy, vy in (folds or FOLDS):
        efn = fit_exp(fy, outcome, pos_specific); phi = phi_of(fy, efn, outcome, grp)
        Uf = units(fy, efn, outcome, grp, phi); Uv = units(vy, efn, outcome, grp, phi, scale=vscale)
        mu = {}; t2 = {}
        for g in set(grp.values()):
            L = [u for (c, gg), u in Uf.items() if gg == g and u['n'] >= fit_nmin]
            R = np.array([u['R'] for u in L]); V = np.array([u['V'] for u in L]); mu[g] = float(np.sum(R / V) / np.sum(1 / V)); t2[g] = tau2_reml(R, V)
        C = by_coach({k: u for k, u in Uf.items() if u['n'] >= 3 and u['E'] > 0}, mu)
        (tc2, td2), _ = hier_fit(C); (tc0, _), _ = optimize_tc_only(C)
        B3 = blup(C, tc2, td2); B1 = blup(C, tc0, 0.0)
        cval = {g: sum(u['A'] for (c, gg), u in Uv.items() if gg == g) / sum(u['E'] for (c, gg), u in Uv.items() if gg == g) for g in set(grp.values())}
        fitpars.append(dict(fit=f'{min(fy)}-{max(fy)}', tc2=round(tc2, 4), td2=round(td2, 4), tc2_only=round(tc0, 4)))
        for k, uv in Uv.items():
            c, g = k; uf = Uf.get(k)
            if uf is None or uf['n'] < fit_nmin or uv['E'] <= 0 or k not in B3: continue
            m = {'P0 average': 1.0, 'P1 coach overall': (mu[g] + B1[k]) / mu[g], 'P3 hierarchical': (mu[g] + B3[k]) / mu[g],
                 'P2 position only (shrunk)': 1 + t2[g] / (t2[g] + uf['V']) * (uf['R'] - mu[g]) / mu[g], 'P4 position raw (today)': uf['R'] / mu[g]}
            rec.append(dict(c=c, g=g, fold=min(vy), A=uv['A'], E=uv['E'] * cval[g], n=uv['n'], Rv=uv['A'] / (uv['E'] * cval[g]),
                            spec=(B3[k] - B1[k]) / mu[g], **{p: max(0.02, v) for p, v in m.items()}))
    out = dict(validation_units=len(rec), folds=fitpars)
    A = np.array([r['A'] for r in rec]); E = np.array([r['E'] for r in rec]); dev0 = poisson_dev(A, E)
    coaches = sorted(set((r['fold'], r['c']) for r in rec)); idx = collections.defaultdict(list)
    for i, r in enumerate(rec): idx[(r['fold'], r['c'])].append(i)
    BI = [np.concatenate([idx[coaches[j]] for j in rng.integers(0, len(coaches), len(coaches))]) for _ in range(400)]
    for p in preds:
        mu_ = np.array([r[p] for r in rec]) * E; d = poisson_dev(A, mu_)
        bs = [100 * (1 - poisson_dev(A[ix], mu_[ix]) / poisson_dev(A[ix], E[ix])) for ix in BI]
        x = np.array([r[p] for r in rec]); yv = np.array([r['Rv'] for r in rec]); sel = np.array([r['n'] >= 3 for r in rec])
        out[p] = dict(deviance_gain_pct=round(100 * (1 - d / dev0), 2), gain_boot95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)],
                      corr_E_weighted=round(wcorr(x, yv, E), 3) if p != 'P0 average' else None,
                      spearman_val_n3=round(stats.spearmanr(x[sel], yv[sel])[0], 3) if p != 'P0 average' else None)
    # position-specific part of the hierarchical prediction vs what is left after the overall prediction
    s = np.array([r['spec'] for r in rec]); left = np.array([r['Rv'] - r['P1 coach overall'] for r in rec])
    out['position-specific part vs leftover, corr_E_weighted'] = round(wcorr(s, left, E), 3) if np.std(s) > 0 else None
    # per-group forward correlation of the raw (today's) position measure
    pg = {}
    for g in sorted(set(grp.values())):
        ii = [i for i, r in enumerate(rec) if r['g'] == g and r['n'] >= 3]
        if len(ii) >= 15: pg[g] = dict(units=len(ii), spearman_raw=round(stats.spearmanr([rec[i]['P4 position raw (today)'] for i in ii], [rec[i]['Rv'] for i in ii])[0], 3),
                                      spearman_hier=round(stats.spearmanr([rec[i]['P3 hierarchical'] for i in ii], [rec[i]['Rv'] for i in ii])[0], 3))
    out['by_group'] = pg
    return out

def optimize_tc_only(C):
    r = optimize.minimize_scalar(lambda t: hier_nll([t, 0.0], C), bounds=(0, 5), method='bounded'); return (r.x, 0.0), r.fun

if __name__ == '__main__':
    R = {}
    for vname, ps in VARIANTS.items():
        for oc in OUTCOMES:
            if quick and (oc != 'pts'): continue
            efn = fit_exp(DEV, oc, ps); key = f'{vname} | {oc}'; R[key] = {}
            for gname, grp in GR.items():
                if quick and gname not in ('position (9)', 'overall (all players)'): continue
                phi = phi_of(DEV, efn, oc, grp); U = units(DEV, efn, oc, grp, phi)
                blk = dict(phi={k: round(v, 2) for k, v in phi.items()}, variance=variance_block(U, grp))
                blk['split_half'] = split_half(efn, oc, grp, phi)
                if 'ALL' not in grp.values():
                    mu = {g: 1.0 for g in set(grp.values())}
                    L = {k: u for k, u in U.items() if u['n'] >= 3 and u['E'] > 0}
                    mu = {g: float(sum(u['A'] for (c, gg), u in L.items() if gg == g) / sum(u['E'] for (c, gg), u in L.items() if gg == g)) for g in mu}
                    C = by_coach(L, mu); (tc2, td2), f0 = hier_fit(C); lo, up, lr = hier_profile_td2(C, td2, f0)
                    blk['hierarchical_dev'] = dict(coaches=len(C), sd_coach_overall=round(tc2 ** .5, 3), sd_position_deviation=round(td2 ** .5, 3),
                                                   td2=round(td2, 4), td2_profile95=[round(lo, 4), round(up, 4)], tc2=round(tc2, 4),
                                                   share_of_true_position_variance_that_is_position_specific=round(td2 / (tc2 + td2), 2) if tc2 + td2 > 0 else None,
                                                   LR_stat_td2_eq_0=round(2 * lr, 2))
                    blk['chronological'] = chrono(oc, grp, ps)
                R[key][gname] = blk
                print(key, gname, 'done', flush=True)
    json.dump(R, open('/home/claude/vettedcfb/engine/research/round2/positions/dev_results.json' if not quick else '/tmp/pos_quick.json', 'w'), indent=1, default=float)
