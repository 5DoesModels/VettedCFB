# Q3b: does a thin recruiting list (missing signees) inflate per-player development? Classes 2002-2012, team and year fixed effects.
from common2 import *
import pandas as pd, statsmodels.formula.api as smf
P=D['P']; FBS=D['FBS']
rows=[]
g=collections.defaultdict(list)
for r in P:
    if r['committedTo'] in FBS and 2002<=r['year']<=2012 and r['exp'] is not None and r['committedTo'] not in ('Army','Navy','Air Force'): g[(r['committedTo'],r['year'])].append(r)
for (s,y),rs in g.items():
    rows.append(dict(s=s,y=y,n=len(rs),pae=np.mean([r['pts']-r['exp'] for r in rs]),drafted=np.mean([bool(r['draftYear']) for r in rs]),stars=np.mean([r['stars'] or 0 for r in rs])))
df=pd.DataFrame(rows)
m=smf.ols('pae ~ n + stars + C(s) + C(y)',data=df).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(df.s)[0]})
m2=smf.ols('drafted ~ n + stars + C(s) + C(y)',data=df).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(df.s)[0]})
res=dict(n_teamclasses=len(df),pae_per_extra_signee=[round(m.params['n'],3),[round(x,3) for x in m.conf_int().loc['n']]],
  drafted_rate_per_extra_signee=[round(m2.params['n'],4),[round(x,4) for x in m2.conf_int().loc['n']]],
  mean_pae_sd=round(float(df.pae.std()),2), n_sd=round(float(df.n.std()),1))
print(res); json.dump(res,open('out/a3b.json','w'),indent=1)
