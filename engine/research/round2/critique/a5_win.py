# Q5: winning (raw SRS) in years 1-2, lift vs inherited recruiting. Stints that start 2003-2012.
from common2 import *
res={}
SRS={}
for n,car in CAREER.items():
    for s in car:
        if s.get('srs') is not None and (s['games'] or 0)>0 and HC.get((s['school'],s['year']))==n: SRS[(s['school'],s['year'])]=s['srs']
st=[]
for n in CO:
    for sch in {s['school'] for s in CAREER.get(n,[])}:
        ys=sorted(y for (s,y),c in HC.items() if s==sch and c==n and (s,y) in SRS)
        if not ys: continue
        F=ys[0]
        if not (2003<=F<=2012): continue
        pre=SRS.get((sch,F-1)); y1=SRS.get((sch,F)); y2=SRS.get((sch,F+1))
        later=[SRS[(sch,y)] for y in ys if y>=F+3]
        st.append(dict(n=n,sch=sch,F=F,pre=pre,y1=y1,y2=y2,later=np.mean(later) if len(later)>=2 else None,nl=len(later)))
def R(a,b,f=lambda x:True):
    v=[(x[a],x[b]) for x in st if x[a] is not None and x[b] is not None and f(x)]
    return rci([p[0] for p in v],[p[1] for p in v])
res['y1_vs_predecessor_last']=R('pre','y1'); res['y1_vs_own_years4plus']=R('y1','later')
res['y2_vs_predecessor_last']=R('pre','y2'); res['y2_vs_own_years4plus']=R('y2','later')
res['pre_vs_own_years4plus']=R('pre','later')
# partial: does y1 predict later after controlling for predecessor?
import statsmodels.api as sm
v=np.array([(x['pre'],x['y1'],x['later']) for x in st if None not in (x['pre'],x['y1'],x['later'])])
m=sm.OLS(v[:,2],sm.add_constant(v[:,:2])).fit(); res['later_on_pre_and_y1']=dict(coef_pre=[round(m.params[1],2),[round(q,2) for q in m.conf_int()[1]]],coef_y1=[round(m.params[2],2),[round(q,2) for q in m.conf_int()[2]]],n=len(v))
# share of the career win component that comes from years 1-2 at a school (all coaches, games-weighted)
sh=[]
for n,c in CO.items():
    g=g12=0
    firsts={}
    for s in sorted(CAREER.get(n,[]),key=lambda s:s['year']):
        if HC.get((s['school'],s['year']))==n: firsts.setdefault(s['school'],s['year'])
    for s in CAREER.get(n,[]):
        if 2002<=s['year']<=2025 and s['games'] and s.get('srs') is not None:
            g+=s['games']
            if s['school'] in firsts and s['year']-firsts[s['school']]<=1: g12+=s['games']
    if g>=24: sh.append(g12/g)
res['share_of_win_games_in_years_1_2']=dict(median=round(float(np.median(sh)),2),over50=int(sum(1 for x in sh if x>=.5)),n=len(sh))
# lift: does inheriting a hot recruiting program lower a coach's lift? (classes 2002-2012 for both sides)
ct=D['ct']
by=collections.defaultdict(list)
for (s,y),v in ct.items(): by[y].append(v)
def tp(s,y):
    vals=by[y]; v=ct.get((s,y),0); return 100*(sum(1 for x in vals if x<v)+.5*sum(1 for x in vals if x==v))/len(vals)
L=[];H=[]
for x in st:
    n,sch,F=x['n'],x['sch'],x['F']
    cl=[k for k in CO[n]['cls'] if k[1]==sch and 2002<=k[0]<=2012]
    if len(cl)<2: continue
    mine={k[0] for k in cl}
    oth=[tp(sch,y) for (s,y) in ct if s==sch and y not in mine]
    if len(oth)<3: continue
    lift=np.mean([k[3]-np.mean(oth) for k in cl])
    prior=[tp(sch,y) for y in range(F-2,F+1) if (sch,y) in ct]
    allm=np.mean([tp(sch,y) for (s,y) in ct if s==sch])
    if len(prior)>=2: L.append(lift); H.append(np.mean(prior)-allm)
res['lift_vs_inherited_recruiting_heat']=rci(H,L)
import statsmodels.api as sm2
mm=sm2.OLS(np.array(L),sm2.add_constant(np.array(H))).fit(); res['lift_slope_on_heat']=[round(mm.params[1],2),[round(q,2) for q in mm.conf_int()[1]]]
json.dump(res,open('out/a5.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
