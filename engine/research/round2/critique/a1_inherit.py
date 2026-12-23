# Q1/Q2/Q4: inherited players, year-one credit, playing-time vs enrolled-time shares. Development classes 2002-2012 only.
from common2 import *
DEVY=range(2002,2013)
res={}
# 1. share of credit that is inherited, all coaches (descriptive)
rows=[]
for n,rs in byc.items():
    if n not in CO: continue
    inh=own=tr=0
    for r in rs:
        F=first_season(n,cred(r))
        if F is None: continue
        if r['year']<F: inh+=w(r)
        elif r['year']==F: tr+=w(r)
        else: own+=w(r)
    T=inh+own+tr
    if T: rows.append((n,inh/T,tr/T,own/T,T))
a=np.array([x[1] for x in rows]); res['inherited_share']=dict(median=round(float(np.median(a)),3),p90=round(float(np.percentile(a,90)),3),n=len(a),over30=int((a>.3).sum()),over50=int((a>.5).sum()))
# 2. does inherited credit predict own-recruit development? (classes 2002-2012)
inhd,ownd,ownA,ownB,pre=[],[],[],[],[]
for n,rs in byc.items():
    if n not in CO: continue
    I=[];O=[];OA=[];OB=[]
    for r in rs:
        if r['year'] not in DEVY or r['exp'] is None: continue
        F=first_season(n,cred(r))
        if F is None: continue
        if r['year']<F: I.append(r)
        elif r['year']>F:
            O.append(r); (OA if r['year']%2 else OB).append(r)
    ri,ni=raw_pp(I); ro,no=raw_pp(O)
    if ni>=10 and no>=30:
        inhd.append(dev2(I)); ownd.append(dev2(O))
    if raw_pp(OA)[1]>=20 and raw_pp(OB)[1]>=20: ownA.append(dev2(OA)); ownB.append(dev2(OB))
res['inherited_vs_own']=rci(inhd,ownd)
res['own_oddeven']=rci(ownA,ownB)
# 3. inherited credit vs predecessor's own-recruit development at that school
pi,pp=[],[]
for n,rs in byc.items():
    if n not in CO: continue
    bys=collections.defaultdict(list)
    for r in rs:
        if r['year'] in DEVY and r['exp'] is not None:
            F=first_season(n,cred(r))
            if F and r['year']<F: bys[(cred(r),F)].append(r)
    for (sch,F),I in bys.items():
        if raw_pp(I)[1]<8: continue
        prd=HC.get((sch,F-1))
        if not prd or prd==n: continue
        PO=[r for r in byc.get(prd,[]) if cred(r)==sch and r['year'] in DEVY and r['exp'] is not None and first_season(prd,sch) and r['year']>first_season(prd,sch)]
        if raw_pp(PO)[1]>=15: pi.append(dev2(I)); pp.append(dev2(PO))
res['inherited_vs_predecessor_own']=rci(pi,pp)
# 4. playing-time share vs enrolled-season share for players split between two coaches at one school
CS=D['CS']; P=D['P']
ptN=enN=0; gain=[]
for r in P:
    if r['exp'] is None or not (2002<=r['year']<=2012): continue
    ys=(CS.get(f"{r['name']}|{r['year']}|{r['committedTo']}") or {}).get(r['committedTo'])
    if not ys or r['mv']: continue
    hi=min(2026,(r['draftYear']-1) if r['draftYear'] else 2026)
    pt=collections.Counter(); en=collections.Counter()
    for y in range(r['year'],hi+1):
        c=HC.get((r['committedTo'],y))
        if c and (y<=r['year']+4): en[c]+=1
    for y,x in ys:
        if r['year']<=y<=hi:
            c=HC.get((r['committedTo'],y)) or HC.get((r['committedTo'],y-1))
            if c: pt[c]+=x
    if len(en)<2 or sum(pt.values())<=0: continue
    lastc=HC.get((r['committedTo'],min(hi,r['year']+4)))
    if lastc not in pt: continue
    ptN+=1
    gain.append((pt[lastc]/sum(pt.values()), en[lastc]/sum(en.values()), r['pts']-r['exp'], bool(r['draftYear'])))
g=np.array([x[:2] for x in gain]); dr=np.array([x[3] for x in gain])
res['split_players']=dict(n=ptN, later_coach_share_by_playtime=round(float(g[:,0].mean()),3), later_coach_share_by_years_enrolled=round(float(g[:,1].mean()),3),
   drafted_only_playtime=round(float(g[dr,0].mean()),3), drafted_only_enrolled=round(float(g[dr,1].mean()),3), drafted_n=int(dr.sum()))
json.dump(res,open('out/a1.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
