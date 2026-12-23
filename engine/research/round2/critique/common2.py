import pickle,json,collections,math,numpy as np
D=pickle.load(open('/home/claude/vettedcfb/engine/research/round2/critique/out/dump_v16.pkl','rb'))
CONF=D['CONF']; LF=D['LF']; HC=D['HC']; CAREER=D['CAREER']; byc=D['byc']; DEVK=D['DEVK']
CO={c['name']:c for c in D['coaches']}
_PWC=('SEC','Big Ten','Big 12','ACC')
def pw(sch,y):
    cf=CONF.get((sch,y-1)) or CONF.get((sch,y)) or ''
    return sch=='Notre Dame' or cf in _PWC or (cf in ('Pac-10','Pac-12') and y-1<=2023) or (cf=='Big East' and y-1<=2012)
def last(r):
    d=[m[1] for m in r['mv'] if m[1]]; return d[-1] if d else r['committedTo']
def cred(r):
    if r.get('_cs'): return r['_cs']
    return r['draftTeam'] if r['draftYear'] else last(r)
def aexp(r): return r['exp']*LF.get((pw(cred(r),r['year']+1),min(4,r['stars'] or 0)),1)
def w(r): return r['_w'] if r['_w'] is not None else 1
def dev2(rs,K=None):
    K=DEVK if K is None else K
    g=[r for r in rs if r['exp'] is not None]
    return sum(r['pts']-aexp(r) for r in g)/(sum(w(r) for r in g)+K)
def raw_pp(rs):
    g=[r for r in rs if r['exp'] is not None]; n=sum(w(r) for r in g)
    return (sum(r['pts']-aexp(r) for r in g)/n if n else None), n
def first_season(name,sch):
    ys=[s['year'] for s in CAREER.get(name,[]) if s['school']==sch and (s['games'] or 0)>0 and HC.get((sch,s['year']))==name]
    return min(ys) if ys else None
def boot_ci(f,data,B=2000,seed=1):
    rng=np.random.default_rng(seed); n=len(data); out=[]
    for _ in range(B):
        idx=rng.integers(0,n,n); out.append(f([data[i] for i in idx]))
    out=np.array(out); return np.nanpercentile(out,[2.5,97.5])
def pearson(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); m=~(np.isnan(x)|np.isnan(y)); return float(np.corrcoef(x[m],y[m])[0,1]), int(m.sum())
def rci(x,y,B=2000):
    pairs=list(zip(x,y)); r,n=pearson(x,y)
    lo,hi=boot_ci(lambda d:pearson([a for a,b in d],[b for a,b in d])[0],pairs,B)
    return round(r,2),(round(lo,2),round(hi,2)),n
