# monotone curves on log(rank / class size): percentile scale with the top tail stretched (development folds only)
from mono import *
n = df[(df.unr == 0) & (df.ph == 0)].groupby('year').size()
df['lq'] = np.log(df['rank'] / df.year.map(n)).fillna(0.0)
C.df = df
P = ' + unr + ph + nonhs'
MJ = {'A_current': MODELS['A_current'], 'I2_pct_df4': MM['I2_pct_df4'], 'H6_pct_noFE': MM['H6_pct_noFE'],
      'J1_lq_df4': lambda: GLM('cr(lq, df=4)' + P, yearfe=False), 'J2_lq_df5': lambda: GLM('cr(lq, df=5)' + P, yearfe=False),
      'J3_lq_df3': lambda: GLM('cr(lq, df=3)' + P, yearfe=False)}
if __name__ == '__main__':
    g = pd.DataFrame(dict(lq=np.linspace(np.log(1/2500), 0, 400), unr=0, ph=0, nonhs=0))
    for (a, b), _ in FOLDS + [((2002, 2012), None)]:
        tr = df[df.year.between(a, b)]
        for k in ('J1_lq_df4', 'J2_lq_df5', 'J3_lq_df3'):
            p = MJ[k]().fit(tr).predict(g); dd = -np.diff(p)   # lq increases = worse rank, expectation must fall
            print(a, b, k, 'monotone', bool((dd >= -1e-9).all()), round(dd.min(), 3))
    run(MJ, 'tail')
