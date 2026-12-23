# POST HOC, exploratory only (run after confirmation; not used to choose or change the frozen spec).
# Why do unrated players and Confirmation B calibration look so bad for BOTH models?
from proj import *
for a, b in ((2002, 2012), (2013, 2016), (2017, 2020), (2002, 2018)):
    u = df[df.year.between(a, b) & (df.unr == 1)]
    print(f'{a}-{b}: unrated n={len(u)}, of which hand-added draft picks (lk)={u.lk.sum()}, pts/player={u.y.mean():.2f}, FBS share={(u.level!="nonFBS").mean():.2f}')
print('production expectation for an unrated HS signee (fit 2002-2018):', round(df[(df.unr == 1) & (df.rt == 'HS')].full.iloc[0], 2))
dev = df[df.year.between(2002, 2012)]
mods = {'A_current': Buckets().fit(dev), 'K1': Proj(GLM('cr(pctf, df=6) + unr + ph + nonhs', yearfe=False)).fit(dev)}
for a, b in ((2013, 2016), (2017, 2020)):
    te = df[df.year.between(a, b) & (df.unr == 0)]; y = te.y.values
    P_ = {k: classnorm(te, m.predict(te)) for k, m in mods.items()}
    dA, dK = devc(y, P_['A_current']), devc(y, P_['K1']); idx = np.random.default_rng(5).integers(0, len(y), (2000, len(y)))
    bd = (dK - dA)[idx].mean(1)
    print(f'rated players only, {a}-{b}: dev current {dA.mean():.3f}, K1 {dK.mean():.3f}, diff {dK.mean()-dA.mean():.3f} [{np.percentile(bd,2.5):.3f}, {np.percentile(bd,97.5):.3f}]')
    cA, cK = caltable(te, P_['A_current']), caltable(te, P_['K1'])
    hw = (np.log(cA.hi) - np.log(cA.lo)) / 2; w = (np.abs(np.log(cK.ratio)) - np.abs(np.log(cA.ratio))) > hw
    t = cA[['group', 'level', 'n']].assign(A=cA.ratio.round(2), K1=cK.ratio.round(2), worse=w)
    print(t[t.group.isin(['stars', 'rating fifth', 'level', 'type'])].to_string())
