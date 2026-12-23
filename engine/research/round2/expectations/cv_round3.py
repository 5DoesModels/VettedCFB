# Third pass inside development folds: fitting without outcome-selected hand-added records (lk = added only because drafted),
# plus position / recruit-type terms on the percentile model.
from cv import *
df['pc'] = df.pctf - 0.5
import cv as C; C.df = df
class NoLK:
    def __init__(self, m): self.m = m
    def fit(self, tr): self.m.fit(tr[tr.lk == 0]); return self
    def predict(self, te): return self.m.predict(te)
class PF:
    """multiplies a base model by current-style position x star factors, shrunk with 50 points (as model2.py)."""
    def __init__(self, m): self.m = m
    def fit(self, tr):
        self.m.fit(tr); e = self.m.predict(tr); bp = collections.defaultdict(lambda: [0., 0.])
        for pg, st, y, ee in zip(tr.pg, tr.st, tr.y, e): x = bp[(pg, st)]; x[0] += y; x[1] += ee
        self.F = {k: (a + 50) / (b + 50) for k, (a, b) in bp.items()}; return self
    def predict(self, te): return self.m.predict(te) * np.array([self.F.get(k, 1) for k in zip(te.pg, te.st)])
P = 'cr(pctf, df=6) + unr + ph'
M3 = {'A_current': MODELS['A_current'], 'D1_percentile': MODELS['D1_percentile'],
 'A_nolkfit': lambda: NoLK(Buckets()),
 'D1_nolkfit': lambda: NoLK(GLM(P + ' + nonhs')),
 'D2_nolkfit': lambda: NoLK(MODELS['D2_natrank']()),
 'C1_nolkfit': lambda: NoLK(MODELS['C1_spline_noFE']()),
 'H1_pct_types': lambda: GLM(P + ' + juco + prep + juco:pc'),
 'H2_pct_pos': lambda: GLM(P + ' + nonhs + C(pg)'),
 'H3_pct_PF': lambda: PF(GLM(P + ' + nonhs')),
 'H4_pct_types_nolk': lambda: NoLK(GLM(P + ' + juco + prep + juco:pc')),
 'H5_pct_pos_types_nolk': lambda: NoLK(GLM(P + ' + juco + prep + juco:pc + C(pg)')),
 'H6_pct_noFE': lambda: GLM(P + ' + nonhs', yearfe=False),
}
if __name__ == '__main__': run(M3, 'round3')
