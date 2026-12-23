# monotone variants of the percentile model (development folds only)
from cv_round3 import *
class IsoP(Iso):
    """isotonic in within-year percentile, high school vs non-high-school; flags get group means"""
    def fit(self, tr): return super().fit(tr.assign(r=tr.pctf))
    def predict(self, te): return super().predict(te.assign(r=te.pctf))
P = ' + unr + ph + nonhs'
MM = {'A_current': MODELS['A_current'], 'H6_pct_noFE': lambda: GLM('cr(pctf, df=6)' + P, yearfe=False),
      'I1_pct_isotonic': lambda: IsoP(),
      'I2_pct_df4': lambda: GLM('cr(pctf, df=4)' + P, yearfe=False),
      'I3_pct_df5': lambda: GLM('cr(pctf, df=5)' + P, yearfe=False),
      'I4_pct_df3': lambda: GLM('cr(pctf, df=3)' + P, yearfe=False)}
if __name__ == '__main__':
    g = pd.DataFrame(dict(pctf=np.linspace(0.005, 1, 400), unr=0, ph=0, nonhs=0, r=0))
    for (a, b), _ in FOLDS + [((2002, 2012), None)]:
        tr = df[df.year.between(a, b)]
        for k in ('H6_pct_noFE', 'I2_pct_df4', 'I3_pct_df5', 'I4_pct_df3'):
            p = MM[k]().fit(tr).predict(g); dd = np.diff(p)
            print(a, b, k, 'monotone', bool((dd >= -1e-9).all()), 'worst dip at pct', round(g.pctf[np.argmin(dd)], 3), round(dd.min(), 3))
    run(MM, 'mono')
