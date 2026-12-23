# (d) does the rating scale drift across signing years? development classes only.
from common import *
df, *_ = load(); d = df[(df.year <= 2012)]
r = d[(d.unr == 0) & (d.ph == 0) & (d.rt == 'HS')]
print('HS rating at national percentiles by class (99, 95, 90, 75, 50):')
print(r.groupby('year').rating.quantile([.99, .95, .90, .75, .5]).unstack().round(3).to_string())
print('HS recruits ranked by year:', r.groupby('year').size().to_dict())
t = d.assign(yc=d.year - 2007)
m0 = smf.glm('y ~ cr(r, df=6) + unr + ph + nonhs + C(year)', t, family=sm.families.Poisson()).fit(scale='X2')
m1 = smf.glm('y ~ cr(r, df=6) + unr + ph + nonhs + C(year) + rc:yc', t, family=sm.families.Poisson()).fit(scale='X2')
print('rating slope drift per year (rc:yc):', m1.params['rc:yc'].round(3), 'CI', m1.conf_int().loc['rc:yc'].round(3).tolist())
m2 = smf.glm('y ~ cr(pctf, df=6) + unr + ph + nonhs + C(year) + pc:yc', t.assign(pc=t.pctf - .5), family=sm.families.Poisson()).fit(scale='X2')
print('percentile slope drift per year (pc:yc):', m2.params['pc:yc'].round(3), 'CI', m2.conf_int().loc['pc:yc'].round(3).tolist())
h = GLM('cr(pctf, df=6) + unr + ph + nonhs', yearfe=False).fit(d)
g = pd.DataFrame(dict(pctf=np.linspace(0.01, 1, 100), unr=0, ph=0, nonhs=0)); p = h.predict(g)
print('H6 monotone on grid (fit 2002-2012):', bool(np.all(np.diff(p) >= -1e-9)), 'min diff', np.diff(p).min().round(4))
print('H6 curve at pct .5,.8,.9,.95,.98,.99,.999:', [round(float(h.predict(g.assign(pctf=q).iloc[:1])[0]), 2) for q in (.5, .8, .9, .95, .98, .99, .999)])
