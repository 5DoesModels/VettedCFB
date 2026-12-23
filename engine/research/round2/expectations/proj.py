# H6 percentile spline made monotone by isotonic projection of its fitted curve (development folds only)
from tail import *
class Proj:
    def __init__(self, m): self.m = m
    def fit(self, tr):
        self.m.fit(tr); self.f = {}
        for nh in (0, 1):
            t = tr[(tr.nonhs == nh) & (tr.unr == 0) & (tr.ph == 0)]
            self.f[nh] = IsotonicRegression(increasing=True, out_of_bounds='clip').fit(t.pctf, self.m.predict(t))
        return self
    def predict(self, te):
        p = self.m.predict(te).copy()
        for nh in (0, 1):
            k = ((te.nonhs == nh) & (te.unr == 0) & (te.ph == 0)).values; p[k] = self.f[nh].predict(te.pctf[k])
        return p
MK = {'A_current': MODELS['A_current'], 'H6_pct_noFE': MM['H6_pct_noFE'], 'K1_pct_df6_monotone': lambda: Proj(GLM('cr(pctf, df=6)' + P, yearfe=False))}
if __name__ == '__main__': run(MK, 'proj')
