# Rolling-origin validation on development classes 2002-2012 (prereg folds). Usage: python3 cv.py [extra model specs]
import sys, time
from common import *
df, X, conf, level = load()
FOLDS = [((2002, 2006), (2007, 2008)), ((2002, 2008), (2009, 2010)), ((2002, 2010), (2011, 2012))]
def run(models, tag, B=2000):
    rng = np.random.default_rng(7)
    oof = {k: np.full(len(df), np.nan) for k in models}; oofraw = {k: np.full(len(df), np.nan) for k in models}
    per = []; contrib = collections.defaultdict(dict)
    for fi, ((a, b), (c, d)) in enumerate(FOLDS):
        tr = df[df.year.between(a, b)]; vm = df.year.between(c, d).values; te = df[vm]
        idx = rng.integers(0, len(te), (B, len(te)))
        for k, mk in models.items():
            t0 = time.time(); p = mk().fit(tr).predict(te); pn = classnorm(te, p)
            oof[k][vm] = pn; oofraw[k][vm] = p
            y = te.y.values; dv = devc(y, pn); se = (y - pn) ** 2; dvr = devc(y, p)
            contrib[fi][k] = (dv, se)
            b_, lo, hi = calslope(y, pn)
            per.append(dict(model=k, fold=f'{c}-{d}', dev=dv.mean(), mse=se.mean(), dev_raw=dvr.mean(), raw_ratio=y.sum() / p.sum(), slope=b_, slo=lo, shi=hi,
                            dev_nolk=dv[te.lk.values == 0].mean(), sec=round(time.time() - t0, 1)))
    P = pd.DataFrame(per)
    # paired bootstrap of the fold-averaged difference vs. the current model
    summ = []
    for k in models:
        dd = []; dm = []
        for fi in range(3):
            n = len(contrib[fi][k][0]); idx = np.random.default_rng(100 + fi).integers(0, n, (B, n))
            dd.append((contrib[fi][k][0] - contrib[fi]['A_current'][0])[idx].mean(1))
            dm.append((contrib[fi][k][1] - contrib[fi]['A_current'][1])[idx].mean(1))
        dd = np.mean(dd, 0); dm = np.mean(dm, 0); g = P[P.model == k]
        summ.append(dict(model=k, dev=g.dev.mean(), d_dev=g.dev.mean() - P[P.model == 'A_current'].dev.mean(), d_lo=np.percentile(dd, 2.5), d_hi=np.percentile(dd, 97.5),
                         mse=g.mse.mean(), d_mse=g.mse.mean() - P[P.model == 'A_current'].mse.mean(), m_lo=np.percentile(dm, 2.5), m_hi=np.percentile(dm, 97.5),
                         slope=g.slope.mean(), dev_raw=g.dev_raw.mean(), dev_nolk=g.dev_nolk.mean(), folds_better=int((g.dev.values < P[P.model == 'A_current'].dev.values).sum())))
    S_ = pd.DataFrame(summ)
    P.to_csv(f'cv_folds_{tag}.csv', index=False); S_.to_csv(f'cv_summary_{tag}.csv', index=False)
    pd.DataFrame(oof).assign(i=df.i.values).to_csv(f'oof_{tag}.csv', index=False)
    pd.set_option('display.width', 250)
    print(P.round(4).to_string()); print(S_.round(4).to_string())
    return P, S_, oof
if __name__ == '__main__':
    run(MODELS, 'main')
