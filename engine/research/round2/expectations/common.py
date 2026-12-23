# Shared data prep, candidate expectation models and scoring (round 2, questions 1-2).
import json, collections, warnings, numpy as np, pandas as pd
import statsmodels.formula.api as smf, statsmodels.api as sm
from sklearn.isotonic import IsotonicRegression
warnings.filterwarnings('ignore')
DATA = '/home/claude/vetted-cfb/engine/data/'
POWER = {'SEC', 'Big Ten', 'Big 12', 'ACC'}
ACADEMY = {'Army', 'Navy', 'Air Force'}

def load():
    X = json.load(open(DATA + 'pool2.json'))
    df = pd.DataFrame(X['players'])
    conf = {}
    for c in json.load(open(DATA + 'coaches.json')):
        for s in c['seasons']: conf[(s['school'], s['year'])] = s['conference']
    def level(school, y):
        c = conf.get((school, y))
        if c is None: return 'nonFBS'
        if c in POWER or school == 'Notre Dame' or (c in ('Pac-10', 'Pac-12') and y <= 2023) or (c == 'Big East' and y <= 2012): return 'Power'
        return 'G5'
    df['st'] = df.stars.fillna(0).astype(int)
    df['unr'] = df.rating.isna().astype(int)
    df['ph'] = ((df.rating == 0.7) & (df.st == 2)).astype(int)          # 0.7000 placeholder floor
    df['r'] = df.rating.fillna(0.70).clip(lower=0.70)
    df['rt'] = df.recruitType.map({'HighSchool': 'HS', 'JUCO': 'JUCO', 'PrepSchool': 'Prep'})
    df['nonhs'] = (df.rt != 'HS').astype(int)
    df['juco'] = (df.rt == 'JUCO').astype(int); df['prep'] = (df.rt == 'Prep').astype(int)
    df['lk'] = df.lk.notna().astype(int) if 'lk' in df else 0
    df['level'] = [level(s, y) for s, y in zip(df.committedTo, df.year)]
    df['power'] = (df.level == 'Power').astype(int); df['g5'] = (df.level == 'G5').astype(int)
    df['academy'] = df.committedTo.isin(ACADEMY).astype(int)
    # within-year national rank and percentile among rated recruits (pre-enrollment information only)
    rated = df.rating.notna() & (df.ph == 0)
    df['rank'] = np.nan; df['pct'] = np.nan
    df.loc[rated, 'rank'] = df[rated].groupby('year').rating.rank(ascending=False, method='average')
    df.loc[rated, 'pct'] = df[rated].groupby('year').rating.rank(pct=True)
    df['lrank'] = np.log(df['rank']).fillna(np.log(4000))
    df['pctf'] = df['pct'].fillna(0.0)
    df['rc'] = df.r - 0.85
    df['y'] = df.pts.astype(float)
    df['conf_lookup'] = [conf.get((s, y)) for s, y in zip(df.committedTo, df.year)]
    return df, X, conf, level

# ---------- current model (faithful rebuild of engine/model2.py) ----------
def bucket(row, five_bands=False):
    st = row.st
    if st < 5:
        b = -1 if (row.rating == 0.7 and st == 2) else min(9, int(((row.rating if row.rating == row.rating else 0.7) - 0.70) * 30))
    else:
        b = 9
        if five_bands: b = 9 if row.r < 0.99 else 10 if row.r < 0.995 else 11
    return (bool(row.nonhs), st, b)

class Buckets:
    def __init__(self, five_bands=False, K=150, KP=50): self.fb, self.K, self.KP = five_bands, K, KP
    def fit(self, tr):
        b = [bucket(r, self.fb) for r in tr.itertuples()]
        by = collections.defaultdict(list); bys = collections.defaultdict(list)
        for bb, y in zip(b, tr.y): by[bb].append(y); bys[bb[:2]].append(y)
        self.by = {k: (sum(v), len(v)) for k, v in by.items()}; self.bys = {k: np.mean(v) for k, v in bys.items()}
        self.allm = tr.y.mean()
        e = np.array([self.e0(bb) for bb in b])
        bp = collections.defaultdict(lambda: [0., 0.])
        for pg, bb, y, ee in zip(tr.pg, b, tr.y, e): x = bp[(pg, bb[1])]; x[0] += y; x[1] += ee
        self.PF = {k: (a + self.KP) / (c + self.KP) for k, (a, c) in bp.items()}
        return self
    def e0(self, bb):
        s, n = self.by.get(bb, (0, 0)); sm_ = self.bys.get(bb[:2], self.allm)
        return (s + self.K * sm_) / (n + self.K)
    def predict(self, te):
        return np.array([self.e0(bucket(r, self.fb)) * self.PF.get((r.pg, r.st), 1) for r in te.itertuples()])

# ---------- GLM family ----------
class GLM:
    """Poisson (quasi-likelihood) GLM. yearfe=True estimates class fixed effects in training so the rating shape is net of era
    level; prediction then uses the average training-year effect (class normalization removes the level anyway)."""
    def __init__(self, rhs, yearfe=True): self.rhs, self.yearfe = rhs, yearfe
    def fit(self, tr):
        f = 'y ~ ' + self.rhs + (' + C(year)' if self.yearfe else '')
        self.m = smf.glm(f, tr, family=sm.families.Poisson()).fit(); self.years = sorted(tr.year.unique()); return self
    def predict(self, te):
        if not self.yearfe: return np.asarray(self.m.predict(te))
        lp = 0
        for y in self.years: lp = lp + np.log(np.asarray(self.m.predict(te.assign(year=y))))
        return np.exp(lp / len(self.years))

class Iso:
    """Monotone (isotonic) curve in rating, separately for high school and non-high-school; flags get group means."""
    def fit(self, tr):
        self.f = {}; self.g = {}
        for nh in (0, 1):
            t = tr[(tr.nonhs == nh) & (tr.unr == 0) & (tr.ph == 0)]
            self.f[nh] = IsotonicRegression(increasing=True, out_of_bounds='clip').fit(t.r, t.y)
            for fl in ('unr', 'ph'):
                s = tr[(tr.nonhs == nh) & (tr[fl] == 1)].y; self.g[(nh, fl)] = s.mean() if len(s) else tr[tr[fl] == 1].y.mean()
        return self
    def predict(self, te):
        out = np.zeros(len(te))
        for nh in (0, 1):
            m = (te.nonhs == nh).values
            out[m] = self.f[nh].predict(te.r[m])
            for fl in ('unr', 'ph'):
                mm = m & (te[fl] == 1).values; out[mm] = self.g[(nh, fl)]
        return np.maximum(out, 0.05)

S = 'cr(r, df=6) + unr + ph'
MODELS = {
    'A_current': lambda: Buckets(),
    'B_5star_bands': lambda: Buckets(five_bands=True),
    'C1_spline_noFE': lambda: GLM(S + ' + nonhs', yearfe=False),
    'C2_isotonic': lambda: Iso(),
    'C3_spline_yearFE': lambda: GLM(S + ' + nonhs'),
    'D1_percentile': lambda: GLM('cr(pctf, df=6) + unr + ph + nonhs'),
    'D2_natrank': lambda: GLM('cr(lrank, df=6) + unr + ph + nonhs'),
    'E_position': lambda: GLM(S + ' + nonhs + C(pg) + C(pg):rc'),
    'F1_3types': lambda: GLM(S + ' + juco + prep + juco:rc'),
    'F2_prep_as_HS': lambda: GLM(S + ' + juco + juco:rc'),
    'F3_prep_as_JUCO': lambda: GLM(S + ' + nonhs + nonhs:rc'),
}
LEVEL_MODELS = {   # question 2 only: signing-school level inside the expectation
    'Q2_level': 'power + g5',
    'Q2_level_x_rating': 'power + g5 + power:rc + g5:rc',
}

# ---------- scoring ----------
def classnorm(te, p):
    p = p.copy()
    for y in te.year.unique():
        m = (te.year == y).values; p[m] *= te.y.values[m].sum() / p[m].sum()
    return p
def devc(y, mu):
    mu = np.maximum(mu, 1e-6); t = np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0)
    return 2 * (t - (y - mu))
def calslope(y, mu):
    r = sm.GLM(y, sm.add_constant(np.log(np.maximum(mu, 1e-6))), family=sm.families.Poisson()).fit(cov_type='HC0')
    b, se = r.params[1], r.bse[1]; return b, b - 1.96 * se, b + 1.96 * se
def ratio_ci(y, mu, B=1000, rng=np.random.default_rng(1)):
    n = len(y)
    if n == 0: return (np.nan,) * 3
    r = y.sum() / mu.sum(); idx = rng.integers(0, n, (B, n))
    bs = y[idx].sum(1) / mu[idx].sum(1); return r, *np.percentile(bs, [2.5, 97.5])
def groups(df):
    q = pd.qcut(df.r.where((df.unr == 0) & (df.ph == 0)), 5, labels=['r1 low', 'r2', 'r3', 'r4', 'r5 high'])
    return {'stars': df.st.astype(str) + '*', 'rating fifth': q.astype(object).where(q.notna(), 'unrated/0.70'),
            'type': df.rt, 'position': df.pg, 'level': df.level, 'class': df.year.astype(str)}
def caltable(df, mu):
    rows = []
    for gname, g in groups(df).items():
        g = g.astype(object).astype(str)
        for lev in sorted(g.unique()):
            m = (g == lev).values
            r, lo, hi = ratio_ci(df.y.values[m], mu[m]); rows.append((gname, lev, int(m.sum()), round(df.y.values[m].sum()), r, lo, hi))
    return pd.DataFrame(rows, columns=['group', 'level', 'n', 'actual', 'ratio', 'lo', 'hi'])
def fmt(x): return f'{x:.3f}'
