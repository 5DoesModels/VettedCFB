import json, collections, sys
import os as _os0
E=sys.argv[1]; O=_os0.environ.get('OUT','/home/claude/concept/')
X=json.load(open(E+'/data/pool2.json')); P=X['players']; C=json.load(open(E+'/data/coaches.json')); PO=json.load(open(E+'/data/portal.json'))
HC={}; HG={}; FBS=set(); CAREER={}; CONF={}; ZG={}
for c in C:
    nm=f"{c['firstName']} {c['lastName']}"; ss=[]
    for s in c['seasons']:
        g=s['games'] or 0; key=(s['school'],s['year']); CONF[key]=s.get('conference')
        if g>=1 or s['year']==2026:
            if g>HG.get(key,-1): HC[key]=nm; HG[key]=g
            ss.append(s)
        if s['year'] in (2025,2026): FBS.add(s['school'])
        if g==0 and s['year']<2026: ZG.setdefault(key,nm)
    if ss: CAREER[nm]=ss
# v1.79 (accuracy audit Dec. 22, sources in engine/fixes/canceled_seasons.json): a season the school canceled (0 games,
# e.g. Old Dominion 2020) belongs to that year's head coach, not the previous one. Only used when no coach played games.
# A canceled season has no playing time, so it carries no weight when credit is split by playing time (coach_shares).
CANCELED={k for k in ZG if k not in HC}
for k in CANCELED: HC[k]=ZG[k]
# v1.37 (JC, Nov. 22): interim head coaches. In a season with a mid-season change, a coach who took over and did not stay
# (no season at that school the year before or the year after) gets no credit; the head coach who started that season does.
_byk=collections.defaultdict(list); _cy=collections.defaultdict(set)
for c in C:
    nm=f"{c['firstName']} {c['lastName']}"
    for s in c['seasons']:
        g=s['games'] or 0
        if g>=1 or s['year']==2026: _cy[(nm,s['school'])].add(s['year'])
        if g>=1: _byk[(s['school'],s['year'])].append(nm)
INTERIM={}
for k,v in _byk.items():
    top=HC.get(k); sch,y=k
    if len(v)<2 or not top or y-1 in _cy[(top,sch)] or y+1 in _cy[(top,sch)]: continue
    st=[n for n in v if n!=top and y-1 in _cy[(n,sch)]]
    if st: INTERIM[k]=[top,st[0]]; HC[k]=st[0]
print('INTERIM seasons reassigned',len(INTERIM))
CUR={sch:HC[(sch,2026)] for (sch,y) in HC if y==2026}
def last(r):
    d=[m[1] for m in r['mv'] if m[1]]
    return d[-1] if d else r['committedTo']
def cred(r):
    if '_cs' in r: return r['_cs']
    return r['draftTeam'] if r['draftYear'] else last(r)
def _tenure_end(r,s):
    # last season a player spent at school s (from his moves); 9999 if he finished there
    per=[]; sch=r['committedTo']; st=r['year']
    for y,k in sorted(m for m in r['mv'] if m[1]):
        per.append((sch,y-1)); sch=k
    per.append((sch,9999))
    ends=[e for k,e in per if k==s]
    return max(ends) if ends else 9999
def coach(r):
    s=cred(r); y=r['year']+2
    arr=[m[0] for m in r['mv'] if m[1]==s]
    if arr: y=max(y,arr[-1])
    # v1.70 (JC, Dec. 16, Jordyn Tyson): with shared credit, a school's share goes to the head coach who had him there,
    # never to one hired after he left (Tyson left Colorado after 2022, so Colorado's share is Karl Dorrell's, not Deion Sanders').
    y=min(y,2026,_tenure_end(r,s))
    # v1.71 (bug audit Dec. 16, Jason Pierre-Paul): never a season after he left for the NFL, never one before he signed.
    if r.get('draftYear'): y=min(y,r['draftYear']-1)
    y=max(y,r['year'])
    return HC.get((s,y)) or HC.get((s,y-1))
# v1.78 (JC Dec. 16, "split like transfers"): a school's credit for a player is shared among the head coaches he played
# for there, by playing time in each season (cseason.json from tpp.py). Ed Oliver at Houston: 2016 Tom Herman, 2017-18
# Major Applewhite. No season data -> the old rule (one coach). COACHSPLIT=0 turns it off for tests.
CS={} if _os0.environ.get('COACHSPLIT','1')=='0' else (json.load(open('/home/claude/concept/cseason.json')) if _os0.path.exists('/home/claude/concept/cseason.json') else {})
def coach_shares(r):
    o=r.get('_o',r); s=r.get('_cs') or cred(r)
    ys=(CS.get(f"{o['name']}|{o['year']}|{o['committedTo']}") or {}).get(s)
    if ys:
        hi=min(2026,_tenure_end(o,s)); hi=min(hi,o['draftYear']-1) if o.get('draftYear') else hi
        w=collections.Counter()
        for y,x in ys:
            if o['year']<=y<=hi and (s,y) not in CANCELED:
                c=HC.get((s,y)) or HC.get((s,y-1))
                if c: w[c]+=x
        T=sum(w.values())
        if T>0: return {c:v/T for c,v in w.items()}
    c=coach(r); return {c:1.0} if c else {}
def coach_rows(r):
    for c,w in coach_shares(r).items():
        if w>=.999: yield c,r; continue
        x=dict(r); x['_w']=r.get('_w',1)*w; x.setdefault('_o',r)
        for f in ('pts','exp','pae'):
            if x[f] is not None: x[f]=r[f]*w
        yield c,x
SA_SCH={'Army','Navy','Air Force'}   # service academies: military commitment, so draft results don't measure development
SC=[r for r in P if r['exp'] is not None and not (not r['draftYear'] and any(m[1] and m[0]>=2025 for m in r['mv'])) and cred(r) not in SA_SCH]
# Transfer credit (approved by JC, Nov 2026): a transfer's development is shared across the schools he played for,
# by participation (season workload + games with a recorded stat; tshare.json from tpp.py). Uncertain paths keep last-school credit.
# v1.69 (JC, Dec. 15 2026: "do whatever's fair ... wherever he spent the time and actually got developed"): playing-time
# credit is now OFFICIAL. Each transfer's development is shared by participation (tshare.json from tpp.py; Joe Burrow:
# Ohio State 15%, LSU 85%). Non-transfers and uncertain paths keep 100% at their one school. CREDIT=last restores the old rule.
import os as _os
EXPERIMENTAL=_os.environ.get('CREDIT','share')!='last'
_TSH='/home/claude/concept/tshare.json'
SH=json.load(open(_TSH)) if EXPERIMENTAL and _os.path.exists(_TSH) else {}
print('credit rule:','playing-time share' if SH else 'last school')
def shares(r):
    sh=SH.get(f"{r['name']}|{r['year']}|{r['committedTo']}")
    # v1.71 (bug audit Dec. 16, Tyler Guyton): linemen have no usage stats, so one stray stat could give an earlier school 100%.
    # If the school he was drafted from would get nothing, the split isn't trustworthy: keep last-school credit.
    if sh and r.get('draftYear') and r.get('draftTeam') and sh.get(r['draftTeam'],0)<=0: return None
    return sh
def split(rs):
    out=[]
    for r in rs:
        sh=shares(r)
        if not sh: out.append(r); continue
        for k,w in sh.items():
            c=dict(r); c['_cs']=k; c['_w']=w; c['_o']=r
            for f in ('pts','exp','pae'):
                if c[f] is not None: c[f]=r[f]*w
            out.append(c)
    return out
SCX=split(SC)
_cnt=collections.Counter(r['year'] for r in P if r['recruitType'] in ('HighSchool','JUCO','PrepSchool') and r['committedTo'] in FBS)
COV={y:min(1.0,round(_cnt[y]/len(FBS)/24,2)) for y in _cnt}   # share of a typical class our data source lists
def wn(rs,f=lambda r:True): return round(sum(r.get('_w',1) for r in rs if f(r)),1)
def agg(rs):
    return [round(wn(rs)),round(wn(rs,lambda r:r['draftYear'])),round(wn(rs,lambda r:r['tier'] in('First round','Top 10 pick'))),round(sum(r['pts'] for r in rs),1),round(sum(r['exp'] for r in rs),1)]
def _stars(rs):
    # star-level counts are shares of players (transfers split by playing time); round them so they add up to the
    # program's rounded total (final launch audit Dec. 16: LSU showed 406 by stars vs 405 overall)
    out={s:agg([r for r in rs if (r['stars'] or 0)==s]) for s in (0,2,3,4,5)}
    fs=[lambda r:True,lambda r:r['draftYear'],lambda r:r['tier'] in('First round','Top 10 pick')]
    for j,f in enumerate(fs):
        raw={s:sum(r.get('_w',1) for r in rs if (r['stars'] or 0)==s and f(r)) for s in out}
        tot=round(round(sum(raw.values()),1)); base={s:int(v) for s,v in raw.items()}
        for s in sorted(raw,key=lambda s:-(raw[s]-int(raw[s])))[:max(0,tot-sum(base.values()))]: base[s]+=1
        for s in out: out[s][j]=base[s]
    return out
def path(r):
    return [[m[0],m[1]] for m in r['mv']]
def tag(r):
    r=r.get('_o',r); sh=shares(r)
    return dict(sh=[[k,round(100*w)] for k,w in sh.items()] if sh else None,n=r['name'],y=r['year'],s=r['stars'] or 0,rt=round(r['rating'] or 0,4),g=r['pg'],h=(r['city'] or '')+(', ' if r['city'] else '')+(r['stateProvince'] or ''),
      sg=r['committedTo'],dt=r['draftTeam'],dy=r['draftYear'],o=r['overall'],t=r['tier'],pts=r['pts'],e=None if r['exp'] is None else round(r['exp'],1),pae=None if r['pae'] is None else round(r['pae'],1),jc=r['recruitType']!='HighSchool',mv=path(r),np=r.get('dpos'))
tags={}
def addtag(r): tags[r['i']]=tag(r); return r['i']
G=['QB','RB','WR','TE','OL','DL','EDGE','LB','DB']
# portal raw counts by program
pin=collections.defaultdict(list); pout=collections.defaultdict(list)
for p in PO:
    if p['destination']: pin[p['destination']].append(p)
    pout[p['origin']].append(p)
def pstats(lst):
    by=collections.Counter(p['season'] for p in lst); st=[p['stars'] for p in lst if p['stars']]
    return dict(n=len(lst),by=[by.get(y,0) for y in range(2021,2027)],st=round(sum(st)/len(st),2) if st else None,s4=sum(1 for x in st if x>=4))
byp=collections.defaultdict(list)
for r in SCX: byp[cred(r)].append(r)
progs=[]
for k,rs in byp.items():
    if k not in FBS or wn(rs)<150: continue
    full=[r for r in rs if r['year']<=2020]; ip=[r for r in rs if r['year']>2020]
    co=collections.defaultdict(list)
    for r0 in rs:
        sh=list(coach_rows(r0)) or [('Unknown',r0)]
        for c_,r in sh: co[c_].append(r)
    cos=sorted([[c]+agg(v)+[min(r['year'] for r in v)+2,min(2026,max(r['year'] for r in v)+2)] for c,v in co.items() if wn(v)>=20],key=lambda x:x[-2])
    dr=[r for r in rs if r['draftYear']]
    best=[addtag(r) for r in sorted(dr,key=lambda r:-r['pae'])[:8]]
    miss=[addtag(r) for r in sorted([r for r in full if not r['draftYear']],key=lambda r:r['pae'])[:4]]
    portalDrafted=[addtag(r) for r in sorted([r for r in dr if r['mv'] and r['mv'][-1][1]==k],key=lambda r:-r['pts'])[:6]]
    progs.append(dict(name=k,cur=CUR.get(k),a=agg(rs),full=agg(full),ip=agg(ip),stars=_stars(rs),
      pos={g:agg([r for r in rs if r['pg']==g]) for g in G},coaches=cos,best=best,miss=miss,pin=pstats(pin[k]),pout=pstats(pout[k]),pdr=portalDrafted,
      pdrn=sum(1 for r in dr if r['mv'] and r['mv'][-1][1]==k)))
NCL=len(range(2002,2024))
# eligible FBS signing seasons per program (seasons it played FBS football, 2002-2023)
FY=collections.defaultdict(set)
for _c in C:
    for _s in _c['seasons']:
        if 2002<=_s['year']<=2023 and (_s['games'] or 0)>0: FY[_s['school']].add(_s['year'])
def dpe(name,rs,yrs=None):
    E=FY.get(name,set()) if yrs is None else (FY.get(name,set())&set(yrs))
    if not E: return 0.0
    return sum(r['pts']-r['exp'] for r in rs if r['year'] in E)/len(E)
progs.sort(key=lambda p:-(p['a'][3]-p['a'][4]))
# coaches
byc=collections.defaultdict(list)
for r0 in SCX:
    for c,r in coach_rows(r0): byc[c].append(r)
coaches=[]; CPOS={}
for c,rs in byc.items():
    if wn(rs)<int(_os.environ.get('CMIN','40')): continue  # grade-test switch (default 40 = official)
    car=CAREER.get(c,[]); stints=collections.OrderedDict()
    for s in sorted(car,key=lambda s:s['year']):
        x=stints.setdefault(s['school'],[s['year'],s['year'],0,0]); x[1]=s['year']; x[2]+=s['wins'] or 0; x[3]+=s['losses'] or 0
    # Display-only (critique, Dec. 23): separate tenures at the same school were merged in 'st' (Petrino, Louisville 2003-2018).
    # 'stx' lists each continuous stint [school, first, last, W, L, partial]; partial = some season he wasn't the main head coach.
    # 'st' is unchanged because grade code reads it.
    stx=[]
    for s in sorted(car,key=lambda s:s['year']):
        if stx and stx[-1][0]==s['school'] and s['year']==stx[-1][2]+1: x=stx[-1]; x[2]=s['year']
        else: x=[s['school'],s['year'],s['year'],0,0,0]; stx.append(x)
        x[3]+=s['wins'] or 0; x[4]+=s['losses'] or 0
        if HC.get((s['school'],s['year']))!=c: x[5]=1
    sch=collections.defaultdict(list)
    for r in rs: sch[cred(r)].append(r)
    dr=[r for r in rs if r['draftYear']]
    CPOS[c]={g:sorted([[r['name'],r['year'],r['stars'] or 0,cred(r),r['draftYear'],r.get('round'),r.get('overall'),round(r['pts'],1),round(r['exp'],1),round(r.get('_w',1),2)] for r in rs if r['pg']==g],key=lambda x:-(x[7]-x[8])) for g in G}
    coaches.append(dict(name=c,a=agg(rs),st=[[k]+v for k,v in stints.items()],stx=[x[:5]+([1] if x[5] else []) for x in stx],sch=sorted([[k]+agg(v) for k,v in sch.items()],key=lambda x:-x[1]),
      pos={g:agg([r for r in rs if r['pg']==g]) for g in G},posn={g:[len({(x[0],x[1]) for x in v}),len({(x[0],x[1]) for x in v if x[4]}),len({(x[0],x[1]) for x in v if x[5]==1}),len({(x[0],x[1]) for x in v if x[4] and x[9]>=.25})] for g,v in CPOS[c].items()},best=[addtag(r) for r in sorted(dr,key=lambda r:-r['pae'])[:15]],miss=[addtag(r) for r in sorted([r for r in rs if r['k']==8 and not r['draftYear']],key=lambda r:r['pae'])[:12]],
      w=sum(v[2] for v in stints.values()),l=sum(v[3] for v in stints.values()),cur=car[-1]['school'] if car else '',active=any(s['year']==2026 for s in car)))
coaches.sort(key=lambda c:-(c['a'][3]-c['a'][4]))
for _c in coaches: _c['prov']=_c['a'][0]<40
for c in coaches:
    _r=byc[c['name']]; c['cov']=round(sum(COV.get(r['year'],1) for r in _r)/max(1,len(_r)),2)
# attribution transparency + data coverage on report cards
_D=json.load(open(E+'/data/draft.json'))
_picks=collections.Counter(d['collegeTeam'] for d in _D if 2003<=d['year']<=2026)
_link=collections.Counter(r['draftTeam'] for r in P if r['draftYear'])
for c in coaches:
    _r=byc[c['name']]; first={}
    for x in c['st']: first.setdefault(x[0],x[1])
    inh=round(wn(_r,lambda r:r['year']<first.get(cred(r),r['year']) and cred(r)==r['committedTo']))
    tin=round(wn(_r,lambda r:cred(r)!=r['committedTo']))
    ys=sorted({r['year'] for r in _r})
    c['attr']=[round(wn(_r)),inh,tin,ys[0] if ys else None,ys[-1] if ys else None,len(ys)]
for p in progs:
    _r=byp[p['name']]; ys=sorted({r['year'] for r in _r})
    p['attr']=[round(wn(_r)),ys[0] if ys else None,ys[-1] if ys else None,_picks.get(p['name'],0),_link.get(p['name'],0)]
for p in progs:
    _r=byp[p['name']]; p['cov']=round(sum(COV.get(r['year'],1) for r in _r)/max(1,len(_r)),2)
for c in coaches: c['now']=next((s['school'] for s in CAREER.get(c['name'],[]) if s['year']==2026),None)
# v1.36 (JC, Nov. 22): context only, not graded. Last season coached (games played) and recent form (last 3 finished seasons, 2023-2025).
for c in coaches:
    car=sorted([s for s in CAREER.get(c['name'],[]) if (s['games'] or 0)>=1],key=lambda s:s['year'])
    _cr=[s for s in car if HC.get((s['school'],s['year']))==c['name']] or car   # v1.47 B5: skip interim-only seasons (Bob Stoops, 2021 bowl)
    c['last']=[_cr[-1]['school'],_cr[-1]['year']] if _cr else None
    c['lastint']=[car[-1]['school'],car[-1]['year']] if car and _cr and car[-1]['year']>_cr[-1]['year'] else None   # later interim-only stint (Robb Akey, Oregon State 2025)
    r=[s for s in car if 2023<=s['year']<=2025]
    c['rf']=[sum(s['wins'] for s in r),sum(s['losses'] for s in r),[[s['year'],s['wins'],s['losses'],s['school']] for s in r]] if r else None
# leaderboards: program x position x stars (graded classes)
LB=collections.defaultdict(lambda:collections.defaultdict(list))
for r in SCX:
    k=cred(r)
    if k in FBS: LB[k][(r['pg'],r['stars'] or 0)].append(r)
lb=[[k,g,st]+agg(v) for k,d in LB.items() for (g,st),v in d.items()]
# transfer study: classes 2020-2022 (careers inside the portal data window)
P4={'SEC','Big Ten','Big 12','ACC','Pac-12'}
TS=[r for r in P if 2020<=r['year']<=2022]
def p4(r): return CONF.get((r['committedTo'],r['year'])) in P4 or CONF.get((r['committedTo'],r['year']+1)) in P4
stay=collections.defaultdict(lambda:[0,0,0,0])
for r in TS:
    tr=any(m[1] and m[1]!=r['committedTo'] for m in r['mv']); keys=[('ALL',r['pg'])]+([('P4',r['pg'])] if p4(r) else [])+[(r['committedTo'],r['pg'])]
    for k in keys:
        for kk in (k,(k[0],'ALL')):
            x=stay[kk]; x[2 if tr else 0]+=1; x[3 if tr else 1]+=bool(r['draftYear'])
stayd=[[a,b]+v for (a,b),v in stay.items() if a in FBS or a in ('ALL','P4')]
# who develops transfers best: players who finished at a school they transferred into
tx=collections.defaultdict(list)
# v1.47 B8: transfers still in college (on a 2026 roster, not drafted) are "in progress" and left out of transfer outcomes
import re as _re
_ros=json.load(open('/root/cfbd_pull/ros_2026.json'))
_nm=lambda s:_re.sub(r'[^a-z]','',_re.sub(r'\b(jr|sr|ii|iii|iv|v)\b','',(s or '').lower()))
_ONID={str(x['id']) for x in _ros}; _ONNM={_nm((x.get('firstName') or '')+' '+(x.get('lastName') or '')) for x in _ros}
def inprog(r): return not r['draftYear'] and r['year']>=2019 and (str(r.get('athleteId')) in _ONID or _nm(r['name']) in _ONNM)
def into(r):
    if EXPERIMENTAL: return r['mv'] and cred(r)!=r['committedTo'] and any(m[1]==cred(r) for m in r['mv'])
    return r['mv'] and cred(r)==last(r) and cred(r)!=r['committedTo']   # official: finished at a school he transferred into
for r in SCX:
    if into(r): tx[cred(r)].append(r)
txd=[]
for k,v in tx.items():
    ip_=[r for r in v if inprog(r)]; v=[r for r in v if not inprog(r)]   # v1.47 B7/B8: 2+ finished transfers, in-progress players counted separately
    if k not in FBS or len(v)<2: continue
    txd.append([k,len(v),sum(1 for r in v if r['draftYear']),sum(1 for r in v if r['tier'] in('First round','Top 10 pick')),round(sum(r['pts'] for r in v),1),round(sum(r['exp'] for r in v),1)]+[[addtag(r) for r in sorted([r for r in v if r['draftYear']],key=lambda r:-r['pae'])[:3]],len(ip_)])
txd.sort(key=lambda x:-(x[4]-x[5]))
# ---- transfer finder rows (tr.json): players who transferred in and finished at that school
def lvl(sch,y):
    cf=CONF.get((sch,y)) or CONF.get((sch,y-1))
    if sch not in FBS and not cf: return 2
    if sch=='Notre Dame' or cf in ('SEC','Big Ten','Big 12','ACC') or (cf=='Pac-12' and y<=2023): return 0
    return 1 if (sch in FBS or cf) else 2
TRS=[r for r in SCX if into(r)]
TS=sorted({cred(r) for r in TRS}|{r['committedTo'] for r in TRS}); TCn=sorted({(HC.get((cred(r),[m for m in r['mv'] if m[1]==cred(r)][-1][0])) or '') for r in TRS})
trows=[]
for r in TRS:
    arr=[m for m in r['mv'] if m[1]==cred(r)][-1][0]; prev=[m[1] for m in r['mv'] if m[1] and m[0]<arr]; frm=prev[-1] if prev else r['committedTo']
    c_=HC.get((cred(r),arr)) or ''
    trows.append([arr,TS.index(cred(r)),TCn.index(c_),r['pg'],round(r['pts'],2),round(r['exp'],2),1 if r['draftYear'] else 0,1 if r['tier'] in ('First round','Top 10 pick') else 0,addtag(r) if r['draftYear'] else -1,lvl(frm,arr-1),r['stars'] or 0,TS.index(frm) if frm in TS else -1,1 if cred(r) in FBS else 0,lvl(cred(r),arr),1 if inprog(r) else 0])
open(O+'tr.json','w').write(json.dumps(dict(S=TS,C=TCn,rows=trows),separators=(',',':')))
print('TR rows',len(trows),'drafted',sum(t[6] for t in trows),'by arrival',sorted(collections.Counter(t[0] for t in trows).items()))
for r in sorted([r for r in SC if r['draftYear']],key=lambda r:-r['pae'])[:60]: addtag(r)
for nm in ['Shazz Preston','Aaron Anderson','Jack Bech']:
    for r in P:
        if r['name']==nm and r['year']>=2020: addtag(r)
for r in sorted([r for r in SC if r['draftYear'] and r['year']>2020],key=lambda r:-r['pae'])[:25]: addtag(r)
for nm in ["Ja'Marr Chase","Joe Burrow","Justin Jefferson","DeVonta Smith","Kyle Pitts","Brock Purdy","Aaron Donald","Malik Nabers","Caleb Williams","Jayden Daniels","Travis Hunter","Khalil Mack"]:
    for r in SC:
        if r['name']==nm and r['draftYear']: addtag(r)
# finder files: HS signees, every class, by position group
fin=collections.defaultdict(list); states=collections.Counter()
for r in P:
    if r['recruitType']!='HighSchool': continue
    fin[r['pg']].append([r['name'],r['year'],r['stars'] or 0,round(r['rating'] or 0,4),r['stateProvince'] or '',r['city'] or '',r['committedTo'],cred(r) if r['exp'] is not None else r['committedTo'],r['pts'],None if r['exp'] is None else round(r['exp'],2),r['overall'],r['draftYear'],r['round'],path(r)])
    states[r['stateProvince']]+=1
for g,rows in fin.items():
    if g in G or g=='ATH': open(O+f'f/{g}.json','w').write(json.dumps(rows,separators=(',',':')))   # v1.47 B6: athletes get cards too
yrs=sorted({p['year'] for p in P})
meta=dict(classes=[yrs[0],yrs[-1]],scored=[2002,2023],complete=[2002,2020],draft=[2003,X['last']],portal=[2021,2026],n=len(P),nsc=len(SC),dr=sum(1 for r in SC if r['draftYear']),ncl=NCL,
   pl=sum(1 for r in P if r['mv']),pn=len(PO))
HSF=[r for r in SC if r['recruitType']=='HighSchool' and r['year']<=2020]
meta['sr']={st:[len(v),round(100*sum(1 for r in v if r['draftYear'])/len(v),1),round(100*sum(1 for r in v if r['tier'] in('First round','Top 10 pick'))/len(v),2),round(sum(r['pts'] for r in v)/len(v),2)] for st in (2,3,4,5) for v in [[r for r in HSF if r['stars']==st]]}
# who reaches FBS: our signees per class (2022-2026) vs national pools
_FY=collections.defaultdict(set)
for _c in C:
    for _s in _c['seasons']:
        if (_s['games'] or 0)>0: _FY[_s['year']].add(_s['school'])
_inf=lambda r:r['committedTo'] in (_FY.get(r['year'],set())|_FY.get(r['year']-1,set()))
_hs=sum(1 for r in P if 2022<=r['year']<=2026 and r['recruitType'] in('HighSchool','PrepSchool') and _inf(r))/5
_ju=sum(1 for r in P if 2022<=r['year']<=2026 and r['recruitType']=='JUCO' and _inf(r))/5
_g=lambda t:[r for r in P if r['recruitType']==t and 2010<=r['year']<=2020 and r['exp'] is not None]
_pe=[p for p in PO]; _pf=sum(1 for p in _pe if p['destination'] in (_FY.get(p['season'],set())|_FY.get(p['season']-1,set())))
meta['path']=dict(hs=round(_hs),ju=round(_ju),hsdr=round(100*sum(1 for r in _g('HighSchool') if r['draftYear'])/len(_g('HighSchool')),1),
   judr=round(100*sum(1 for r in _g('JUCO') if r['draftYear'])/len(_g('JUCO')),1),pe=len(_pe),pf=_pf,pl=sum(1 for p in _pe if p['destination']))
print('PATH',meta['path'])
yc=[r for r in P if 2021<=r['year']<=2023]; meta['psh']=round(100*sum(1 for r in yc if r['mv'])/len(yc),1); meta['pmv']=round(100*sum(1 for r in yc if any(m[1] and m[1]!=r['committedTo'] for m in r['mv']))/len(yc),1)
# states: HS signees, graded classes
stx=collections.defaultdict(list)
for r in SC:
    if r['recruitType']=='HighSchool' and r['stateProvince']: stx[r['stateProvince']].append(r)
states={}
for k,v in stx.items():
    pr=collections.defaultdict(list)
    for r in v: pr[cred(r)].append(r)
    top=sorted([[pk]+agg(pv) for pk,pv in pr.items() if len(pv)>=5],key=lambda x:-(x[4]-x[5]))[:3]
    states[k]=agg(v)+[top]
# search index: every signee
import re as _re
_ros=json.load(open('/root/cfbd_pull/ros_2026.json'))
_nm=lambda s:_re.sub(r'[^a-z]','',_re.sub(r'\b(jr|sr|ii|iii|iv|v)\b','',(s or '').lower()))
ONID={str(x['id']) for x in _ros}; ONNM={_nm((x.get('firstName') or '')+' '+(x.get('lastName') or '')) for x in _ros}
def incol(r): return 0 if r['draftYear'] else int(r['year']>=2026 or (r['year']>=2020 and (str(r.get('athleteId')) in ONID or _nm(r['name']) in ONNM)))
SCH=sorted({r['committedTo'] for r in P}|{cred(r) for r in P if r['exp'] is not None}|{last(r) for r in P}); SI={k:i for i,k in enumerate(SCH)}
GL=G+['ATH','ST']
idx=[[r['name'],r['year'],GL.index(r['pg']) if r['pg'] in GL else 9,SI[r['committedTo']],SI[cred(r) if r['exp'] is not None else last(r)],r['overall'] or 0,r['stars'] or 0,r['stateProvince'] or '',1 if any(m[1] and m[1]!=r['committedTo'] for m in r['mv']) else 0,r['round'] or 0,round(r['pae'],1) if r['exp'] is not None and r['k']>=3 else None,incol(r)] for r in P]
open(O+'search.json','w').write(json.dumps(dict(s=SCH,g=GL,p=idx),separators=(',',':')))
s=json.dumps(dict(states=states,meta=meta,progs=progs,coaches=coaches,tags=tags,lb=lb,stay=stayd,tx=txd),separators=(',',':'))
open(O+'data.json','w').write(s)
import os
print(len(progs),len(coaches),len(tags),len(s)//1024,'KB',{g:os.path.getsize(O+f'f/{g}.json')//1024 for g in G},meta)
print([(p['name'],round((p['a'][3]-p['a'][4])/NCL)) for p in progs[:6]],[(p['name'],round((p['a'][3]-p['a'][4])/NCL)) for p in progs[-4:]])
print([(c['name'],c['a'][0],round(c['a'][3]/c['a'][4],2)) for c in coaches[:8]])
# ================= v4 additions =================
import math
EARLY=range(2002,2016); RECENT=range(2016,2024)
tr={}
for p in progs:
    rs=byp[p['name']]
    e=[r for r in rs if r['year'] in EARLY]; l=[r for r in rs if r['year'] in RECENT]
    pe=(sum(r['pts'] for r in e)-sum(r['exp'] for r in e))/8; pl=(sum(r['pts'] for r in l)-sum(r['exp'] for r in l))/8
    p['early']=round(pe,1); p['recent']=round(pl,1); p['conf']=CONF.get((p['name'],2026)) or CONF.get((p['name'],2025))
# wins: seasons 2012-2025 per school
W=collections.defaultdict(lambda:[0,0,[],[]])
for c in C:
    for s_ in c['seasons']:
        if 2012<=s_['year']<=2025 and (s_['games'] or 0)>0:
            w=W[s_['school']]; w[0]+=s_['wins'] or 0; w[1]+=s_['losses'] or 0
            if s_.get('srs') is not None: w[2].append(s_['srs'])
            if s_.get('spOverall') is not None: w[3].append(s_['spOverall'])
ana=[]
for p in progs:
    w=W.get(p['name'])
    if not w or w[0]+w[1]<60: continue
    ana.append([p['name'],round(dpe(p['name'],byp[p['name']]),1),round(p['a'][4]/NCL,1),round(w[0]/(w[0]+w[1]),3),round(sum(w[2])/len(w[2]),1) if w[2] else None,p['conf']])
def corr(x,y):
    n=len(x);mx=sum(x)/n;my=sum(y)/n;sx=math.sqrt(sum((a-mx)**2 for a in x));sy=math.sqrt(sum((b-my)**2 for b in y))
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sx*sy)
def r2(X,y):
    # least squares with intercept, X list of columns
    import itertools
    n=len(y);cols=[[1]*n]+X;k=len(cols)
    A=[[sum(cols[i][t]*cols[j][t] for t in range(n)) for j in range(k)] for i in range(k)];b=[sum(cols[i][t]*y[t] for t in range(n)) for i in range(k)]
    for i in range(k):
        piv=A[i][i]
        for j in range(i,k): A[i][j]/=piv
        b[i]/=piv
        for r_ in range(k):
            if r_!=i:
                f=A[r_][i]
                for j in range(i,k): A[r_][j]-=f*A[i][j]
                b[r_]-=f*b[i]
    pred=[sum(b[i]*cols[i][t] for i in range(k)) for t in range(n)];my=sum(y)/n
    return 1-sum((y[t]-pred[t])**2 for t in range(n))/sum((v-my)**2 for v in y), b
dev=[a[1] for a in ana]; tal=[a[2] for a in ana]; wp=[a[3] for a in ana]
srsr=[a for a in ana if a[4] is not None]
R2t,_=r2([tal],wp); R2td,bb=r2([tal,dev],wp)
stats=dict(n=len(ana),r_dev_win=round(corr(dev,wp),2),r_tal_win=round(corr(tal,wp),2),r_dev_srs=round(corr([a[1] for a in srsr],[a[4] for a in srsr]),2),r_tal_srs=round(corr([a[2] for a in srsr],[a[4] for a in srsr]),2),
   r2_tal=round(R2t,3),r2_both=round(R2td,3),b_dev=round(bb[2],4),b_tal=round(bb[1],4),avg_dev=0,avg_draft=round(sum(p['a'][1] for p in progs)/len(progs)/NCL,2))
# conferences (2026 membership)
cf=collections.defaultdict(list)
for p in progs:
    if p['conf']: cf[p['conf']].append(p)
confs=[[k,len(v),round(sum(dpe(p['name'],byp[p['name']]) for p in v)/len(v),1),round(sum(p['a'][3] for p in v)/sum(p['a'][4] for p in v),2),round(sum(p['recent'] for p in v)/len(v),1),round(sum(p['early'] for p in v)/len(v),1),
        round(sum(W[p['name']][0] for p in v)/max(1,sum(W[p['name']][0]+W[p['name']][1] for p in v)),3),[p['name'] for p in sorted(v,key=lambda p:-(p['a'][3]-p['a'][4]))]] for k,v in cf.items() if len(v)>=6]
confs.sort(key=lambda x:-x[2])
# coach portal lean (seasons 2021-2026)
_VP={}
for c in coaches:
    car=CAREER.get(c['name'],[]); ten=[(s_['school'],s_['year']) for s_ in car if s_['year']>=2021]
    tin=sum(1 for p_ in PO if p_['destination'] and (p_['destination'],p_['season']) in set(ten))
    sg=sum(1 for r in P if (r['committedTo'],r['year']-1) in set(ten) and r['recruitType']=='HighSchool')
    mine=[r for r in byc.get(c['name'],[])]
    vp=[r for r in mine if (into(r) if EXPERIMENTAL else (r['mv'] and cred(r)!=r['committedTo']))]; vs=[r for r in mine if r not in vp]
    _VP[c['name']]=vp
    c['pl']=[tin,sg,len(vp),round(sum(r['pts'] for r in vp),1),round(sum(r['exp'] for r in vp),1),len(vs),round(sum(r['pts'] for r in vs),1),round(sum(r['exp'] for r in vs),1),len(set(ten))]
open(O+'data.json','w').write(json.dumps(dict(states=states,meta=meta,progs=progs,coaches=coaches,tags=tags,lb=lb,stay=stayd,tx=txd,ana=ana,stats=stats,confs=confs),separators=(',',':')))
print('STATS',stats)
pr=sorted(progs,key=lambda p:-p['recent']);print('HOT',[(p['name'],p['recent']) for p in pr[:5]],'COLD',[(p['name'],p['recent']) for p in pr[-5:]])
d=sorted(progs,key=lambda p:-(p['recent']-p['early']));print('RISE',[(p['name'],p['early'],p['recent']) for p in d[:6]],'SINK',[(p['name'],p['early'],p['recent']) for p in d[-5:]])
print('CONF',[(c[0],c[1],c[2],c[3]) for c in confs])
ac=[c for c in coaches if c['now'] and c['pl'][8]>=2]
print('LEAN',[(c['name'],c['pl'][0],c['pl'][1],round(c['pl'][0]/max(1,c['pl'][0]+c['pl'][1]),2)) for c in sorted(ac,key=lambda c:-c['pl'][0]/max(1,c['pl'][0]+c['pl'][1]))[:6]])
# ================= v5 additions =================
import sys as _s; _s.path.insert(0,'/home/claude/concept'); from schoolstate import SS
# last five graded classes
R5=range(2019,2024); PRIOR=range(2002,2019)
for p in progs:
    rs=byp[p['name']]; a=[r for r in rs if r['year'] in R5]; b=[r for r in rs if r['year'] in PRIOR]
    p['r5']=round(dpe(p['name'],rs,R5),1); p['p11']=round(dpe(p['name'],rs,PRIOR),1); p['r5a']=agg(a)
# coaches: last five, per season, school-adjusted
schoolC=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
for c_,rs in byc.items():
    for r in rs: x=schoolC[cred(r)][c_]; x[0]+=r['pts']; x[1]+=r['exp']
for c in coaches:
    rs=byc[c['name']]; a=[r for r in rs if r['year'] in R5]; c['r5']=agg(a)
    seas=[s_ for s_ in CAREER.get(c['name'],[]) if 2004<=s_['year']<=2025 and (s_['games'] or 0)>0]; c['ns']=len(seas)
    adj=0
    for sname,v in collections.Counter(cred(r) for r in rs).items():
        op=sum(x[0] for cc,x in schoolC[sname].items() if cc!=c['name']); oe=sum(x[1] for cc,x in schoolC[sname].items() if cc!=c['name'])
        norm=min(1.5,max(0.7,(op+200)/(oe+200)))
        mine=[r for r in rs if cred(r)==sname]; adj+=sum(r['pts'] for r in mine)-norm*sum(r['exp'] for r in mine)
    c['adj']=round(adj,1); c['ps']=round((c['a'][3]-c['a'][4])/max(1,c['ns']),1); c['adjps']=round(adj/max(1,c['ns']),1)
# in-state study
HSall=[r for r in P if r['recruitType']=='HighSchool' and r['stateProvince'] and SS.get(r['committedTo'])]
home=collections.defaultdict(lambda:[0,0])
for r in HSall: x=home[r['stateProvince']]; x[0]+=SS[r['committedTo']]==r['stateProvince']; x[1]+=1
T4=[r for r in HSall if 2020<=r['year']<=2023]
def mvd(r): return [m[1] for m in r['mv'] if m[1] and m[1]!=r['committedTo']]
ins=[r for r in T4 if SS[r['committedTo']]==r['stateProvince']]; outs=[r for r in T4 if SS[r['committedTo']]!=r['stateProvince']]
outs_tr=[r for r in outs if mvd(r)]; ins_tr=[r for r in ins if mvd(r)]
comehome=sum(1 for r in outs_tr if SS.get(mvd(r)[-1])==r['stateProvince'])
leavehome=sum(1 for r in ins_tr if SS.get(mvd(r)[-1]) and SS.get(mvd(r)[-1])!=r['stateProvince'])
G8=[r for r in HSall if r['exp'] is not None and r['year']<=2020]
gi=[r for r in G8 if SS[r['committedTo']]==r['stateProvince']]; go=[r for r in G8 if SS[r['committedTo']]!=r['stateProvince']]
instate=dict(home={k:v for k,v in home.items() if v[1]>=30},all=[sum(v[0] for v in home.values()),sum(v[1] for v in home.values())],
  ins=len(ins),ins_tr=len(ins_tr),leave=leavehome,outs=len(outs),outs_tr=len(outs_tr),come=comehome,
  dr_in=[len(gi),sum(1 for r in gi if r['draftYear']),round(sum(r['pts'] for r in gi)/sum(r['exp'] for r in gi),2)],dr_out=[len(go),sum(1 for r in go if r['draftYear']),round(sum(r['pts'] for r in go)/sum(r['exp'] for r in go),2)])
# finder rows: add head coach credited (index into coach list)
CN=sorted({c for c in (coach(r) for r in SC) if c}); CI={c:i for i,c in enumerate(CN)}
for g,rows in fin.items():
    pass
fin2=collections.defaultdict(list)
for r in P:
    if r['recruitType']!='HighSchool': continue
    c_=coach(r) if r['exp'] is not None else None
    fin2[r['pg']].append([r['name'],r['year'],r['stars'] or 0,round(r['rating'] or 0,4),r['stateProvince'] or '',r['city'] or '',r['committedTo'],cred(r) if r['exp'] is not None else last(r),r['pts'],None if r['exp'] is None else round(r['exp'],2),r['overall'],r['draftYear'],r['round'],path(r),CI.get(c_,-1),incol(r),[[k,round(100*w)] for k,w in shares(r).items()] if shares(r) else None])
for g,rows in fin2.items():
    if g in G or g=='ATH': open(O+f'f/{g}.json','w').write(json.dumps(rows,separators=(',',':')))   # v1.47 B6: athletes get cards too
open(O+'data.json','w').write(json.dumps(dict(states=states,meta=meta,progs=progs,coaches=coaches,tags=tags,lb=lb,stay=stayd,tx=txd,ana=ana,stats=stats,confs=confs,instate=instate,cn=CN),separators=(',',':')))
print('INSTATE',{k:v for k,v in instate.items() if k!='home'})
print('top home',sorted([(k,round(v[0]/v[1],2),v[1]) for k,v in instate['home'].items() if v[1]>=300],key=lambda x:-x[1])[:6])
print('HOT5',[(p['name'],p['r5']) for p in sorted(progs,key=lambda p:-p['r5'])[:5]])
print('ADJ',[(c['name'],c['adjps'],c['ns']) for c in sorted(coaches,key=lambda c:-c['adjps'])[:8]])
print('PS',[(c['name'],c['ps']) for c in sorted(coaches,key=lambda c:-c['ps'])[:6]])
# ================= v6: per-year aggregates for custom year ranges =================
YRS=list(range(2002,2024))
def peryear(rs):
    d=collections.defaultdict(list)
    for r in rs: d[r['year']].append(r)
    return [agg(d[y]) if d.get(y) else [0,0,0,0,0] for y in YRS]
for p in progs: p['py']=peryear(byp[p['name']])
for c in coaches: c['py']=peryear(byc[c['name']])
lby=collections.defaultdict(lambda:[0,0,0,0,0])
for r in SCX:
    k=cred(r)
    if k in FBS:
        x=lby[(k,r['pg'],r['stars'] or 0,r['year'])]; a=agg([r])
        for i in range(5): x[i]+=a[i]
PN={p:i for i,p in enumerate(sorted({k[0] for k in lby}))}
lbY=dict(p=sorted(PN,key=PN.get),rows=[[PN[k[0]],G.index(k[1]) if k[1] in G else -1,k[2],k[3]-2002]+[round(v,1) if isinstance(v,float) else v for v in a] for k,a in lby.items() if k[1] in G])
open(O+'lb.json','w').write(json.dumps(lbY,separators=(',',':')))
open(O+'data.json','w').write(json.dumps(dict(states=states,meta=meta,progs=progs,coaches=coaches,tags=tags,lb=[],stay=stayd,tx=txd,ana=ana,stats=stats,confs=confs,instate=instate,cn=CN,yrs=YRS),separators=(',',':')))
import os; print('lb.json',os.path.getsize(O+'lb.json')//1024,'KB data.json',os.path.getsize(O+'data.json')//1024,'KB')
# ================= v7: distance, letter grades, class grades =================
from schoolstate import LL
import math as _m
RAW=json.load(open(E+'/data/recruits.json'))
HT={}
for x in RAW:
    h=x.get('hometownInfo') or {}
    if h.get('latitude') is not None: HT[(x['name'],x['year'],x.get('committedTo'))]=(h['latitude'],h['longitude'])
def miles(a,b):
    la1,lo1,la2,lo2=map(_m.radians,(a[0],a[1],b[0],b[1]));d=_m.sin((la2-la1)/2)**2+_m.cos(la1)*_m.cos(la2)*_m.sin((lo2-lo1)/2)**2
    return 3958.8*2*_m.asin(_m.sqrt(d))
for r in P:
    h=HT.get((r['name'],r['year'],r['committedTo'])); s=LL.get(r['committedTo'])
    r['mi']=round(miles(h,s)) if h and s and r['recruitType']=='HighSchool' else None
BANDS=[(0,100,'Under 100 miles'),(100,250,'100–250 miles'),(250,500,'250–500 miles'),(500,1000,'500–1,000 miles'),(1000,99999,'1,000+ miles')]
def band(m): return next(i for i,b in enumerate(BANDS) if b[0]<=m<b[1])
gd=[r for r in SC if r.get('mi') is not None and r['year']<=2020]
bandDraft=[[b[2],len(v),sum(1 for r in v if r['draftYear']),round(sum(r['pts'] for r in v)/max(.1,sum(r['exp'] for r in v)),2)] for i,b in enumerate(BANDS) for v in [[r for r in gd if band(r['mi'])==i]]]
td=[r for r in P if r.get('mi') is not None and 2020<=r['year']<=2023]
mvd_=lambda r:any(m[1] and m[1]!=r['committedTo'] for m in r['mv'])
bandMove=[[b[2],len(v),round(100*sum(1 for r in v if mvd_(r))/max(1,len(v)),1)] for i,b in enumerate(BANDS) for v in [[r for r in td if band(r['mi'])==i]]]
# per program radius (high school signees, all years)
rad={}
for p in progs:
    v=sorted(r['mi'] for r in P if r['committedTo']==p['name'] and r.get('mi') is not None)
    if len(v)<50: continue
    med=v[len(v)//2]; rad[p['name']]=[len(v),med,round(sum(v)/len(v)),round(100*sum(1 for x in v if x<200)/len(v)),round(100*sum(1 for x in v if x>=500)/len(v))]
    p['rad']=rad[p['name']]
dist=dict(bandDraft=bandDraft,bandMove=bandMove,n=len(gd),med=sorted(r['mi'] for r in P if r.get('mi') is not None)[len([r for r in P if r.get('mi') is not None])//2])
# ---- letter grades ----
def pctile(vals,v,hi=True):
    if v is None or not vals: return None
    below=sum(1 for x in vals if (x<v if hi else x>v)); eq=sum(1 for x in vals if x==v)
    return 100*(below+0.5*eq)/len(vals)
CUT=[(99,'S'),(96,'A+'),(90,'A'),(85,'A-'),(80,'B+'),(72,'B'),(65,'B-'),(58,'C+'),(45,'C'),(35,'C-'),(27,'D+'),(18,'D'),(10,'D-'),(0,'F')]
def letter(p): return None if p is None else next(l for c,l in CUT if p>=c)
# class talent: sum of full expected points of each school's signing class, ranked nationally per year
ct=collections.defaultdict(float); cn=collections.defaultdict(int)
for r in P:
    if r['committedTo'] in FBS: ct[(r['committedTo'],r['year'])]+=r['full']; cn[(r['committedTo'],r['year'])]+=1
byyear=collections.defaultdict(list)
for (s_,y),v in ct.items(): byyear[y].append(v)
def tpct(s_,y): return pctile(byyear[y],ct.get((s_,y),0))
# class development (signees anywhere, graded years)
cd=collections.defaultdict(lambda:[0,0,0,0,0])
for r in P:
    if r['committedTo'] in FBS:
        x=cd[(r['committedTo'],r['year'])]; x[0]+=1; x[1]+=bool(r['draftYear']); x[2]+=mvd_(r)
        if r['exp'] is not None and cred(r) not in SA_SCH and not (not r['draftYear'] and any(m[1] and m[0]>=2025 for m in r['mv'])): x[3]+=r['pts']; x[4]+=r['exp']
devy=collections.defaultdict(list)
for (s_,y),x in cd.items():
    if y<=2023 and x[4]>0: devy[y].append(x[3]-x[4])
# school talent norm for "vs school norm"
schoolT=collections.defaultdict(list)
for (s_,y),v in ct.items(): schoolT[s_].append(tpct(s_,y))
for c in coaches:
    car=CAREER.get(c['name'],[]); cls=[]
    for s_ in car:
        y=s_['year']+1   # class signed during this season
        if (s_['school'],y) in ct and HC.get((s_['school'],s_['year']))==c['name'] and 2002<=y<=2026:
            x=cd[(s_['school'],y)]; tp=tpct(s_['school'],y)
            dv=(x[3]-x[4]) if (y<=2023 and x[4]>0) else None
            cls.append([y,s_['school'],x[0],round(tp),x[1],x[2],None if dv is None else round(dv,1),letter(tp),None if dv is None else letter(pctile(devy[y],dv))])
    c['cls']=sorted({(k[0],k[1]):k for k in cls}.values())
# ---- Position development display (JC approved Dec. 23: no position letters; statistics with uncertainty) ----------------
# Spec and evidence: engine/research/round2/positions/positions_spec.json and REPORT.md. Expected chance of being drafted uses
# the same recruit groups as expected points (high school or not, stars, rating band; partial pooling toward the star level),
# fitted on finished classes, then scaled like expected points (credit share x draft-timing x class factor = exp / full).
from scipy.stats import chi2 as _chi2
_LKX=_os.environ.get('LKSEP')=='1'   # v1.7: drafted-only lookup records (r['lk']) are left out of every expectation fit
def _fit(r): return not (_LKX and r.get('lk'))
def _bk(r):
    st_=r['stars'] or 0
    return (r['recruitType']!='HighSchool',st_,9 if st_>=5 else max(0,min(9,int(((r.get('rating') or .70)-.70)*30))))
_dr=collections.defaultdict(lambda:[0,0]); _ds=collections.defaultdict(lambda:[0,0])
for r in P:
    if r['k']<8 or r['exp'] is None or not _fit(r): continue
    for d_,k_ in ((_dr,_bk(r)),(_ds,_bk(r)[:2])): d_[k_][0]+=1 if r['draftYear'] else 0; d_[k_][1]+=1
def p_draft(r):
    k_=_bk(r); a_,n_=_dr[k_]; sa,sn=_ds[k_[:2]]; base=(sa+1)/(sn+2); return (a_+150*base)/(n_+150)
# Draft-count timing: share of a group's eventual draftees already drafted k years after signing (finished classes), by
# (high school or not, stars). Points timing runs ahead of counts (early picks carry more points), so counts get their own curve.
_tc=collections.defaultdict(collections.Counter); _tt=collections.Counter()
for r in P:
    if r['k']>=8 and r['draftYear'] and _fit(r):
        g_=(r['recruitType']!='HighSchool',min(5,max(2,r['stars'] or 2))); _tc[g_][r['draftYear']-r['year']]+=1; _tt[r['draftYear']-r['year']]+=1
_TT=sum(_tt.values()); _MALL=[sum(_tt[j] for j in range(1,k+1))/_TT for k in range(9)]
_MD={g_:[(sum(o[j] for j in range(1,k+1))+50*_MALL[k])/(sum(o.values())+50) for k in range(9)] for g_,o in _tc.items()}
def m_draft(r): return _MD.get((r['recruitType']!='HighSchool',min(5,max(2,r['stars'] or 2))),_MALL)[min(8,r['k'])]
# Class factor for counts, as for points (model2): each class's expected draftees are scaled to its own actual count, because
# coverage grew over time (more listed signees per class after 2016) while the number of picks didn't.
_cfa=collections.defaultdict(lambda:[0.0,0.0])
for r in P:
    if r['exp'] is None: continue
    x=_cfa[r['year']]; x[0]+=1 if r['draftYear'] else 0; x[1]+=p_draft(r)*m_draft(r)
_CFD={y:(a_/e_ if e_>0 else 1.0) for y,(a_,e_) in _cfa.items()}
_phi={}
for g in G:
    xs=[(r['pts']-r['full'])**2/r['full'] for r in P if r['k']>=8 and r['pg']==g and r.get('full')]
    _phi[g]=sum(xs)/len(xs) if xs else 40.0
TAU2={'QB':.049,'RB':.044,'WR':0.0,'TE':.032,'OL':.034,'DL':0.0,'EDGE':.038,'LB':.122,'DB':.038}   # REML, 2002-12 classes (spec)
TAU2_ALL=.072
def _garwood(A,E,k):
    if E<=0 or k<=0: return None,None
    x=A/k; lo=0 if x<=0 else _chi2.ppf(.025,2*x)/2; hi=_chi2.ppf(.975,2*x+2)/2; return lo*k/E,hi*k/E
def posview(rs):
    out={}
    def unit(g_rows):
        n_=sum(r.get('_w',1) for r in g_rows); Ad=Ed=V=Ap=Ep=Vp=0.0
        for r in g_rows:
            w_=r.get('_w',1); e=min(.99,_e0(r)*_lsf(r)*_WF.get(r['pg'],1.0))   # per-player expected chance of being drafted by now
            Ad+=w_*(1 if r['draftYear'] else 0); Ed+=w_*e; V+=w_*w_*e*(1-e); Ap+=r['pts']; Ep+=r['exp']
        return n_,Ad,Ed,V,Ap,Ep
    for g in G:
        gr=[r for r in rs if r['pg']==g and r['exp'] is not None]
        if not gr: continue
        n_,Ad,Ed,V,Ap,Ep=unit(gr); n_=round(n_,1); hc=len({(r['name'],r['year']) for r in gr})   # round first: the page tests the stored value
        k=_PHI*V/Ed if Ed>0 else 0; lo,hi=_garwood(Ad,Ed,k) if n_>=5 else (None,None)   # widened by over-dispersion
        rel=TAU2[g]/(TAU2[g]+k/Ed) if Ed>0 and k>0 and TAU2[g]>0 else 0.0
        out[g]=[hc,round(n_,1),round(Ad,1),round(Ed,2),None if lo is None else round(lo,2),None if hi is None else round(hi,2),round(Ap,1),round(Ep,1),round(rel,2),len({(r['name'],r['year']) for r in gr if r.get('round')==1})]
    al=[r for r in rs if r['exp'] is not None]; n_,Ad,Ed,V,Ap,Ep=unit(al)
    R=Ad/Ed if Ed>0 else 1; Vo=(V/Ed)/Ed if Ed>0 else 1; B=TAU2_ALL/(TAU2_ALL+Vo) if Ed>0 else 0
    return out,round(1+B*(R-1),2)
print('position view: phi',{g:round(v,1) for g,v in _phi.items()})
POOL=lambda f:[f(c) for c in coaches if not c.get('prov') and f(c) is not None]
def devv(c):
    if DEV2: return c['dv2'] if c['ns']>=4 else None
    return (c['ps']+(MUV*MUC[c['name']][2]/max(1,c['ns']) if MUV and c['name'] in MUC else 0)) if c['ns']>=4 else None
_PWC=('SEC','Big Ten','Big 12','ACC')
def _pw(sch,y):
    cf=CONF.get((sch,y-1)) or CONF.get((sch,y)) or ''
    return sch=='Notre Dame' or cf in _PWC or (cf in ('Pac-10','Pac-12') and y-1<=2023) or (cf=='Big East' and y-1<=2012)
_byyl=collections.defaultdict(list)
for (s_,y),v in ct.items(): _byyl[(y,_pw(s_,y))].append(v)
def tlpct(s_,y): return pctile(_byyl[(y,_pw(s_,y))],ct.get((s_,y),0))
# Methodology audit (Dec. 22, 2026), proposal behind DEV2=1 (off = current formula). Development for COACHES:
#  (1) expectations adjusted for the level of the school (Power vs Group of Five): at the same star rating, Power-school recruits
#      produce more draft value whoever coaches them (3-stars: 1.25x vs 0.62x expected), so that gap is the level, not the coach;
#  (2) per graded player, shrunk toward average with DEVK (default 50, the empirical-Bayes value: player variance 142.5 / true coach variance 2.9) average players, so small samples aren't extreme and
#      seasons whose players aren't graded yet don't dilute recent coaches. Program grades are unchanged.
DEV2=_os.environ.get('DEV2')=='1'; DEVK=float(_os.environ.get('DEVK','50'))
_lfa=collections.defaultdict(lambda:[0.0,0.0])
for r in P:
    if r['exp'] is None or r['k']<8 or not _fit(r): continue
    # fit on the population the factor is applied to (code review, Dec. 23): FBS signees only (school in FBS that season),
    # no service academies (never graded)
    if r['committedTo'] in SA_SCH or not (CONF.get((r['committedTo'],r['year'])) or CONF.get((r['committedTo'],r['year']+1))): continue
    x=_lfa[(_pw(r['committedTo'],r['year']+1),min(4,r['stars'] or 0))]; x[0]+=r['pts']; x[1]+=r['exp']
LF={k:(v[0]+20)/(v[1]+20) for k,v in _lfa.items()}
def _aexp(r): return r['exp']*LF.get((_pw(cred(r),r['year']+1),min(4,r['stars'] or 0)),1)
def dev2(rs):
    g=[r for r in rs if r['exp'] is not None]
    return sum(r['pts']-_aexp(r) for r in g)/(sum(r.get('_w',1) for r in g)+DEVK)
if DEV2:
    for c in coaches: c['dv2']=round(dev2(byc[c['name']]),3)
print('DEV2', DEV2, 'level factors', {k:round(v,2) for k,v in sorted(LF.items())})
# Position view factors, fitted on the players they're applied to (every credited head-coach player, weighted by credit):
#  1) level and stars, as the development grade does (LF): at the same rating, Power-school players are drafted more whoever
#     coaches them, so without this every Group of Five coach reads about half of expected at every position;
#  2) position: credit is split by snaps, and drafted players play more, so credit-weighted draftees run ahead of the per-player
#     expectation. After both, all credited players together come out at 1.0 at each level, star group and position.
def _e0(r): return min(.99,p_draft(r)*m_draft(r)*_CFD.get(r['year'],1.0))
_lsa=collections.defaultdict(lambda:[0.0,0.0])
for _rs in byc.values():
    for r in _rs:
        if r['exp'] is None or not _fit(r): continue
        w_=r.get('_w',1); x=_lsa[(_pw(cred(r),r['year']+1),min(4,r['stars'] or 0))]; x[0]+=w_*(1 if r['draftYear'] else 0); x[1]+=w_*_e0(r)
_LSF={k:(a_+5)/(e_+5) for k,(a_,e_) in _lsa.items()}
def _lsf(r): return _LSF.get((_pw(cred(r),r['year']+1),min(4,r['stars'] or 0)),1.0)
_wf=collections.defaultdict(lambda:[0.0,0.0])
for _rs in byc.values():
    for r in _rs:
        if r['exp'] is None or not _fit(r): continue
        w_=r.get('_w',1); x=_wf[r['pg']]; x[0]+=w_*(1 if r['draftYear'] else 0); x[1]+=w_*min(.99,_e0(r)*_lsf(r))
_WF={g:(a_/e_ if e_>0 else 1.0) for g,(a_,e_) in _wf.items()}
print('position view factors: level/stars',{k:round(v,2) for k,v in sorted(_LSF.items(),key=str)},'position',{g:round(v,3) for g,v in _WF.items()})
# Over-dispersion (JC Dec. 23 check): players of one coach, class and team share outcomes, so real results vary more than
# independent draws. phi = sum (A-E)^2 / sum V over every coach-position with 5+ players (quasi-Poisson); ranges are widened by it.
def _units():
    out=[]
    for c in coaches:
        rs=[r for r in byc[c['name']] if r['exp'] is not None]
        for g in G:
            es=[(r.get('_w',1),min(.99,_e0(r)*_lsf(r)*_WF.get(g,1.0)),1 if r['draftYear'] else 0,r['year']) for r in rs if r['pg']==g]
            if round(sum(x[0] for x in es),1)>=5: out.append((g,es))
    return out
_U=_units()
_PHI=max(1.0,sum((sum(w*(d-e) for w,e,d,_ in es))**2 for _,es in _U)/sum(sum(w*w*e*(1-e) for w,e,_,_ in es) for _,es in _U))
print('position view dispersion phi',round(_PHI,3))
for c in coaches:
    c['pv'],c['pvf']=posview(byc[c['name']])
# Check each build: null false-flag rate (each player's draft drawn from his own chance; must be <= 5%), and the real flag rate.
import random as _rnd
_rnd.seed(20261223)
def _ivl(es,A):
    E=sum(w*e for w,e,_,_ in es); V=sum(w*w*e*(1-e) for w,e,_,_ in es); return _garwood(A,E,_PHI*V/E)
def _out(lo,hi): return (lo is not None and lo>1) or (hi is not None and hi<1)
_fl=_nt=0
for g,es in _U:
    for _ in range(40):
        lo,hi=_ivl(es,sum(w for w,e,_,_ in es if _rnd.random()<e)); _nt+=1; _fl+=_out(lo,hi)
PVCHECK=dict(units=len(_U),phi=round(_PHI,3),null_false_flag_rate=round(_fl/_nt,4),real_flag_rate=round(sum(_out(*_ivl(es,sum(w*d for w,e,d,_ in es))) for _,es in _U)/len(_U),4))
print('POSITION VIEW CHECK',json.dumps(PVCHECK))
json.dump(PVCHECK,open(E+'/data/pv_check.json','w'))   # workspace only
RECLVL=_os.environ.get('RECLVL')=='1'   # grade-test switch: recruiting ranked within level (Power 4 vs Group of Five)
def recv(c):
    if len(c['cls'])<2: return None
    return sum((tlpct(k[1],k[0]) if RECLVL else k[3]) for k in c['cls'])/len(c['cls'])
def liftv(c):
    if len(c['cls'])<2: return None
    d=[]
    for k in c['cls']:
        others=[tpct(k[1],y) for (s_,y) in ct if s_==k[1] and not any(kk[0]==y and kk[1]==k[1] for kk in c['cls'])]
        if len(others)>=3: d.append(k[3]-sum(others)/len(others))
    return sum(d)/len(d) if d else None
# v1.39 (JC, Nov. 23): winning is graded on schedule-adjusted strength (CFBD SRS, games-weighted over his 2002-2025 seasons),
# so winning big in a weaker conference counts less than winning big in a strong one. His win-loss record is still shown.
WINT=_os.environ.get('WINT')=='1'
def _rost(sch,y):
    v=[tpct(sch,yy) for yy in range(y-3,y+1) if (sch,yy) in ct]
    return sum(v)/len(v) if len(v)>=3 else None
_TS={}
for _n,_car in CAREER.items():
    for _x in _car:
        if 2002<=_x['year']<=2025 and _x.get('srs') is not None and _x['games']: _TS[(_x['school'],_x['year'])]=_x['srs']
_pts=[(_rost(k[0],k[1]),v) for k,v in _TS.items()]; _pts=[q for q in _pts if q[0] is not None]
_mx=sum(q[0] for q in _pts)/len(_pts); _my=sum(q[1] for q in _pts)/len(_pts)
_B=sum((q[0]-_mx)*(q[1]-_my) for q in _pts)/sum((q[0]-_mx)**2 for q in _pts); _A=_my-_B*_mx
print('WINT fit: SRS = %.2f + %.3f * roster talent pct (n=%d)'%(_A,_B,len(_pts)))
def winv(c):
    if WINT:
        g=s_=0
        for x in CAREER.get(c['name'],[]):
            if 2002<=x['year']<=2025 and x['games'] and x.get('srs') is not None:
                t=_rost(x['school'],x['year'])
                if t is None: continue
                g+=x['games']; s_+=(x['srs']-(_A+_B*t))*x['games']
        return s_/g if g>=24 else None
    return winv0(c)
def watv(c):
    g=s_=0
    for x in CAREER.get(c['name'],[]):
        if 2002<=x['year']<=2025 and x['games'] and x.get('srs') is not None:
            t=_rost(x['school'],x['year'])
            if t is None: continue
            g+=x['games']; s_+=(x['srs']-(_A+_B*t))*x['games']
    return (round(s_/g,2),g) if g>=24 else None
def winv0(c):
    g=s_=0
    for x in CAREER.get(c['name'],[]):
        if 2002<=x['year']<=2025 and x['games'] and x.get('srs') is not None: g+=x['games']; s_+=x['srs']*x['games']
    return s_/g if g>=24 else None
def mysg(c): return [r for r in P if 2020<=r['year']<=2024 and any(k[0]==r['year'] and k[1]==r['committedTo'] for k in c['cls'])]
def retv(c):
    # players who left: did they beat expectations elsewhere? (lower = his calls look right)
    mine={x['school'] for x in CAREER.get(c['name'],[])}
    gone=[r for r in mysg(c) if mvd_(r) and r['exp'] is not None and r['year']<=2023 and not any(m[1] in mine for m in r['mv'] if m[1]!=r['committedTo'])]
    return (sum(r['pts'] for r in gone)+5)/(sum(r['exp'] for r in gone)+5) if len(gone)>=8 else None
# Proposal switches from the Dec. 23 critique (all off = published v1.6). For the before-and-after report only; none is approved.
P_HONW=_os.environ.get('P_HONW','1')!='0'   # 0: drop the 'started 10+ points below the previous 3 seasons' penalty
P_TRLF=_os.environ.get('P_TRLF')=='1'       # 1: developing transfers judged with the same level factors as development
P_STSRS=_os.environ.get('P_STSRS')=='1'     # 1: school (stint) grades use schedule-adjusted SRS like the overall grade
P_DEVREQ=_os.environ.get('P_DEVREQ')=='1'   # 1: an overall letter needs a development grade
def portv(c):
    if not (c.get('pl') and c['pl'][2]>=10 and c['pl'][4]>=8): return None
    if P_TRLF:
        vp=[r for r in _VP.get(c['name'],[]) if r['exp'] is not None]; e_=sum(_aexp(r) for r in vp)
        return sum(r['pts'] for r in vp)/e_ if e_>0 else None
    return c['pl'][3]/c['pl'][4]
# v1.39 (JC, Nov. 22-23): honors and penalties (engine/awards/build_coach_honors.py -> data/coach_honors.json).
# Team results count most, player awards a little; penalties for being replaced mid-season, a job ending after a losing season,
# starting 10+ points below the program's previous 3 seasons, and losing seasons from his third year at a school.
# Net points P become a bonus of +/-6 at most: 6*(1-exp(-P/10)) (or the mirror for negative P), added to the overall score.
import math as _m
HON=json.load(open(E+'/data/coach_honors.json'))['coaches']
def honb(nm):
    p=sum(x[4] for x in HON.get(nm,[]) if P_HONW or x[1]!='worse'); return (6*(1-_m.exp(-p/10)) if p>=0 else -6*(1-_m.exp(p/10))),p
# v1.35 (JC, Nov. 22): 'Players who left' no longer counts toward the overall grade (shown as information only); its weight goes to Development and Developing transfers.
# Developed for the Power 4 (JC Dec. 3, under test): G5 signees who moved to a Power 4 school and played there, vs expected.
MUS=float(_os.environ.get('MUS','0'))   # share of the grade for coaches/programs that have it (0 = off)
MUB=float(_os.environ.get('MUB','0'))   # bonus variant: up to +MUB points for move-ups above expected, never a penalty
MUV=float(_os.environ.get('MUV','0'))   # draft-equivalent points per move-up, added to development (no expected offset)
MUD=json.load(open(E+'/data/mu.json'))['rows']
def mub(k,D_):
    a_=D_.get(k)
    if not MUB or not a_ or a_[1]<=0: return 0.0
    return MUB*(1-math.exp(-a_[1]/5))
MUC=collections.defaultdict(lambda:[0,0.0,0]); MUP=collections.defaultdict(lambda:[0,0.0,0])
for e_ in MUD:
    for D_,k_ in ((MUC,e_['mc']),(MUP,e_['s'])):
        if k_: a_=D_[k_]; a_[0]+=1; a_[1]+=e_['mu']-e_['e']; a_[2]+=e_['mu']
def muv(c):
    a_=MUC.get(c['name']); return a_[1]/a_[0] if a_ and a_[0]>=30 else None
CATS=([('mu','Developed for the Power 4',muv,MUS/(1-MUS))] if MUS else [])+[('dev','Development',devv,.45),('rec','Recruiting',recv,.075),('lift','Recruits above his school\'s norm',liftv,.15),('win','Winning',winv,.25),('ret','Players who left',retv,0),('port','Developing transfers',portv,.075)]   # v3 (JC, Dec. 16): recruiting and transfers weighted equally, 7.5% each
if _os.environ.get('CWJ'): _cw=json.loads(_os.environ['CWJ']); CATS=[(k,l,f,_cw.get(k,w)) for k,l,f,w in CATS]   # grade-test switch
LOWBETTER={'ret'}
vals={k:POOL(f) for k,_,f,_ in CATS}
for c in coaches:
    g={};ps=[];ws=0
    for k,lab,f,w in CATS:
        v=f(c); p=pctile(vals[k],v,hi=k not in LOWBETTER)
        g[k]=None if p is None else [letter(p),round(p),round(v,3) if isinstance(v,float) else v]
        if k=='port' and _os.environ.get('PORTS')=='1' and c.get('pl'): w=.10+.10*min(1,max(0,(c['pl'][2]-10)/30))
        if p is not None and w>0: ps.append(p*w); ws+=w
    _hb,_hp=honb(c['name']); _hb+=mub(c['name'],MUC)
    g['all']=[letter(max(0,min(100,sum(ps)/ws+_hb))),None] if ws>=.45 and (not P_DEVREQ or g.get('dev')) else None
    c['raw']=round(max(0,sum(ps)/ws+_hb),2) if ws>=.45 else None
    c['hon']=[round(_hb,2),round(_hp,2),[x for x in HON.get(c['name'],[]) if P_HONW or x[1]!='worse']]; c['base']=round(sum(ps)/ws,1) if ws>=.45 else None
    _wt=watv(c); c['wat']=list(_wt) if _wt else None
    c['g']=g; sg_=mysg(c); c['turn']=[sum(1 for r in sg_ if mvd_(r)),len(sg_)]
# v1.58 (JC Dec. 9): weights development 45, winning 25, recruiting 5 (was 15), above his school's norm 15 (was 10), developing
# transfers 10; an overall grade needs 45% of the weight available (was 50%) so coaches without a development grade keep one.
# v1.40 (JC, Nov. 22): the Saban scale. The overall score is shown as a share of Nick Saban's (base + honors), so Saban = 100
# and no one else reaches it (the 0-100 cap had tied four coaches at 100). Letters are unchanged: they still come from the
# capped score (S top 1%, etc.); only the number changed.
SABAN=next(c['raw'] for c in coaches if c['name']=='Nick Saban')
for c in coaches:
    if c['g'].get('all'): c['g']['all'][1]=round(100*c['raw']/SABAN,1)
# Likely range (JC Dec. 23: show grade uncertainty). 400 bootstrap resamples (fixed seed) of each coach's players (development),
# seasons (winning) and signing classes (recruiting, above his school's norm); developing transfers and honors are held fixed, so
# the range is a lower bound on the real uncertainty. Ported from round2/critique/a10_boot.py. Display only: no grade changes.
# c['ci'] = [letter at 2.5th percentile, letter at 97.5th percentile].
import numpy as _np
def _boot_units(c):
    g=collections.defaultdict(lambda:[0.0,0.0])
    for r in byc[c['name']]:
        if r['exp'] is None: continue
        k_=id(r['_o']) if r.get('_o') else (r['name'],r['year'],r['committedTo']); g[k_][0]+=r['pts']-_aexp(r); g[k_][1]+=r.get('_w',1)
    se=[(x['srs'],x['games']) for x in CAREER.get(c['name'],[]) if 2002<=x['year']<=2025 and x['games'] and x.get('srs') is not None]
    cl=[]
    for k in c['cls']:
        oth=[tpct(k[1],y) for (s_,y) in ct if s_==k[1] and not any(kk[0]==y and kk[1]==k[1] for kk in c['cls'])]
        cl.append((k[3],(k[3]-sum(oth)/len(oth)) if len(oth)>=3 else None))
    return dict(pl=_np.array(list(g.values())) if g else _np.zeros((0,2)),se=_np.array(se) if se else _np.zeros((0,2)),cl=cl,
                ns=c['ns'],port=portv(c),hb=c['hon'][0])
_BU={c['name']:_boot_units(c) for c in coaches}
_BW={k:w for k,_,_,w in CATS if w>0}
assert set(_BW)=={'dev','rec','lift','win','port'}, 'bootstrap mirrors these five components; update it if CATS changes'
def _bcomps(u,rng=None):
    pl,se,cl=u['pl'],u['se'],u['cl']
    if rng is not None:
        if len(pl): pl=pl[rng.integers(0,len(pl),len(pl))]
        if len(se): se=se[rng.integers(0,len(se),len(se))]
        if len(cl): cl=[cl[i] for i in rng.integers(0,len(cl),len(cl))]
    d=[b for a,b in cl if b is not None]
    return dict(dev=(pl[:,0].sum()/(pl[:,1].sum()+DEVK)) if DEV2 and u['ns']>=4 and len(pl) else None,
                win=(float((se[:,0]*se[:,1]).sum()/se[:,1].sum()) if len(se) and se[:,1].sum()>=24 else None),
                rec=(sum(a for a,b in cl)/len(cl) if len(cl)>=2 else None),lift=(sum(d)/len(d) if len(cl)>=2 and d else None),port=u['port'])
def _bscore(C):
    out={}
    pools={k:_np.sort(_np.array([C[c['name']][k] for c in coaches if not c.get('prov') and C[c['name']][k] is not None])) for k in _BW}
    for c in coaches:
        ps=ws=0.0
        for k,w in _BW.items():
            v=C[c['name']][k]
            if v is None or not len(pools[k]): continue
            lo_=_np.searchsorted(pools[k],v,'left'); eq=_np.searchsorted(pools[k],v,'right')-lo_
            ps+=100*(lo_+.5*eq)/len(pools[k])*w; ws+=w
        out[c['name']]=max(0,min(100,ps/ws+_BU[c['name']]['hb'])) if ws>=.45 else None
    return out
_b0=_bscore({n:_bcomps(u) for n,u in _BU.items()})
_bad=[c['name'] for c in coaches if c['g'].get('all') and (_b0[c['name']] is None or letter(_b0[c['name']])!=c['g']['all'][0])]
assert len(_bad)<=2, f'bootstrap does not reproduce published letters: {_bad[:5]}'
_rng=_np.random.default_rng(20261223); _BS=collections.defaultdict(list)
for _ in range(400):
    for n,v in _bscore({n:_bcomps(u,_rng) for n,u in _BU.items()}).items():
        if v is not None: _BS[n].append(v)
for c in coaches:
    if c['g'].get('all') and len(_BS[c['name']])>=200:
        lo,hi=_np.percentile(_BS[c['name']],[2.5,97.5]); c['ci']=[letter(lo),letter(hi)]
print('likely ranges', sum(1 for c in coaches if c.get('ci')), 'reproduction misses', _bad)
# v1.37 (JC, Nov. 22): grade at each school (program cards). Same blend as the overall grade (development 40, winning 25,
# recruiting 15, recruits above the school's norm 10; developing transfers isn't split by school), using only his seasons
# at that school, compared with every head coach stint since 2002. His career grade is unchanged.
def _stsrs(nm,sch,y0,y1):
    g=t=0
    for x in CAREER.get(nm,[]):
        if x['school']==sch and y0<=x['year']<=min(y1,2025) and x['year']>=2002 and x['games'] and x.get('srs') is not None: g+=x['games']; t+=x['srs']*x['games']
    return t/g if g>=24 else None
STW={'dev':.45,'win':.25,'rec':.075,'lift':.15}; STINT=[]   # v3 Dec. 16: recruiting 7.5%, same as the overall grade
for c in coaches:
    for s_ in c['st']:
        sch=s_[0]; a=next((x for x in c['sch'] if x[0]==sch),None)
        ns=max(0,min(s_[2],2025)-max(s_[1],2004)+1); cl=[k for k in c['cls'] if k[1]==sch]
        _sd=(dev2([r for r in byc[c['name']] if cred(r)==sch]) if DEV2 else (a[4]-a[5])/ns) if a and ns>=3 and a[1]>=10 else None
        STINT.append(dict(c=c,sch=sch,dev=_sd,
            win=(_stsrs(c['name'],sch,s_[1],s_[2]) if P_STSRS else (s_[3]/(s_[3]+s_[4]) if s_[3]+s_[4]>=24 else None)),
            rec=sum(k[3] for k in cl)/len(cl) if len(cl)>=2 else None,
            lift=liftv(dict(cls=cl)) if len(cl)>=2 else None))
_sv={k:[x[k] for x in STINT if x[k] is not None] for k in STW}
for x in STINT:
    parts={};ps=0;ws=0
    for k,w in STW.items():
        p=pctile(_sv[k],x[k])
        if p is not None: parts[k]=[letter(p),round(p),round(x[k],3)]; ps+=p*w; ws+=w
    x['c'].setdefault('stg',{})[x['sch']]=[letter(ps/ws),round(ps/ws),parts] if ws>=.45 and 'dev' in parts else [None,None,parts]   # a school grade needs his development there (as before Dec. 16)
print('STINT grades',len(STINT),sum(1 for x in STINT if x['c']['stg'][x['sch']][0]))
# programs: development grade from per-year score
for p in progs: p['dpe']=round(dpe(p['name'],byp[p['name']]),2); p['fy']=sorted(FY.get(p['name'],()))
# v1.49 (JC approved Dec. 1-2): the program grade is per player (draft points above expected per graded player in its FBS signing
# classes), so big and small rosters compare fairly. Per FBS season stays as a sort with its own letter (gse).
def dpp(name,rs):
    E=FY.get(name,set()); xs=[r for r in rs if r['year'] in E]
    # v1.71 (bug audit): with shared credit, count each player by his share (a 25% share is a quarter of a player)
    n=sum(r.get('_w',1) for r in xs)
    return (sum(r['pts']-r['exp'] for r in xs)/n if n else 0.0), round(n)
for p in progs: _v,_n=dpp(p['name'],byp[p['name']]); p['dpp']=round(_v,3); p['npp']=_n
if MUV:
    for p in progs:
        if p['name'] in MUP and p['npp']: p['mup']=MUP[p['name']][2]; p['dpp']=round(p['dpp']+MUV*MUP[p['name']][2]/p['npp'],3)
pv=[p['dpp'] for p in progs if p['npp']]; pse=[p['dpe'] for p in progs if p['npp']]
for p in progs:
    _pp=pctile(pv,p['dpp']); _mx=MUP.get(p['name'])
    if MUS and _mx and _mx[0]>=50: _pm=pctile([v[1]/v[0] for v in MUP.values() if v[0]>=50],_mx[1]/_mx[0]); p['mu']=[round(_mx[1]/_mx[0],4),_mx[0],_mx[2],round(_pm)]; _pp=(1-MUS)*_pp+MUS*_pm
    _pp=min(100,_pp+mub(p['name'],MUP)); p['g']=letter(_pp) if p['npp'] else None; p['gse']=letter(pctile(pse,p['dpe'])); p['g5']=letter(pctile([q['r5'] for q in progs],p['r5']))
# ---- player grade cutoffs (development = actual - expected draft points, all graded players)
pv_=sorted(r['pae'] for r in SC)
meta['pcut']=[[c_,round(pv_[min(len(pv_)-1,int(len(pv_)*c_/100))],2)] for c_,_ in CUT if c_>0]
meta['cov']=COV
# ---- JUCO development
JU=[r for r in SCX if r['recruitType']=='JUCO']
jp=collections.defaultdict(list); jc=collections.defaultdict(list); jpg=collections.defaultdict(list)
for r in JU:
    k=cred(r)
    if k in FBS: jp[k].append(r); jpg[(k,r['pg'])].append(r)
    c_=coach(r)
    if c_: jc[c_].append(r)
cnow={c['name']:c['now'] for c in coaches}
JS=sorted({cred(r) for r in JU}); JCn=sorted({coach(r) or '' for r in JU})
jrows=[[r['year'],JS.index(cred(r)),JCn.index(coach(r) or ''),r['pg'],round(r['pts'],2),round(r['exp'],2),1 if r['draftYear'] else 0,1 if r['tier'] in ('First round','Top 10 pick') else 0,addtag(r) if r['draftYear'] else -1,1 if cred(r) in FBS else 0,1 if cred(r)==r['committedTo'] else 0,r['stars'] or 0] for r in JU]   # v1.55: stars for the JUCO filter
jcs={}  # schools each coach led (FBS seasons)
for c in coaches: jcs[c['name']]=[[x[0],x[1],x[2]] for x in c['st']]
open(O+'juco.json','w').write(json.dumps(dict(S=JS,C=JCn,rows=jrows,cnow={k:cnow.get(k) for k in JCn if cnow.get(k)},cst={k:jcs.get(k,[]) for k in JCn},fbs=sorted(FBS)),separators=(',',':')))
juco=dict(n=round(wn(JU)),dr=round(wn(JU,lambda r:r['draftYear'])),
  progs=[[k]+agg(v)+[[addtag(r) for r in sorted([r for r in v if r['draftYear']],key=lambda r:-r['pae'])[:3]]] for k,v in jp.items() if len(v)>=8],
  pos=[[k[0],k[1]]+agg(v) for k,v in jpg.items() if len(v)>=3],
  coaches=[[c_,cnow.get(c_)]+agg(v)+[[addtag(r) for r in sorted([r for r in v if r['draftYear']],key=lambda r:-r['pae'])[:2]]] for c_,v in jc.items() if len(v)>=6],
  best=[addtag(r) for r in sorted([r for r in SC if r['recruitType']=='JUCO' and r['draftYear']],key=lambda r:-r['pae'])[:8]])
print('JUCO',juco['n'],'signees',juco['dr'],'drafted',len(juco['progs']),'programs',len(juco['coaches']),'coaches')
print('JUCO top progs',[(p[0],p[1],p[2],round(p[4]-p[5])) for p in sorted(juco['progs'],key=lambda p:-(p[4]-p[5]))[:6]])
print('JUCO top coaches',[(c[0],c[2],c[3],round(c[5]-c[6])) for c in sorted(juco['coaches'],key=lambda c:-(c[5]-c[6]))[:6]])
print('pcut',meta['pcut'])

# v1.53 (JC Dec. 3: "go with your recommendation"). Two additions that do NOT change any official letter:
# 1) Developed for the Power 4 (dp4): Group of Five signees who later transferred to a Power 4 school and played there,
#    vs the expected rate for G5 signees of the same type, stars and class. Letter = percentile among G5 programs (50+ signees
#    counted) or coaches (30+). Credit: signing school; the head coach there the season before he moved.
# 2) Peer letter: the same score as the national letter, ranked only against programs/coaches at the same level
#    (2026 conference for programs; 2026 school, or last school, for coaches).
P4C={'SEC','Big Ten','Big 12','ACC'}
FB26={x['school']:x['conference'] for x in json.load(open(E+'/../../vettedcfb/engine/season/cfbd_2026/fbs_teams_2026.json'))} if _os.path.exists(E+'/../../vettedcfb/engine/season/cfbd_2026/fbs_teams_2026.json') else {}
def lvl(sch): return 'P4' if (FB26.get(sch) in P4C or sch=='Notre Dame') else ('G5' if sch in FB26 else None)
def ltr_rank(vals,v):
    p=pctile(vals,v); return letter(p),round(p),1+sum(1 for x in vals if x>v),len(vals)
# dp4
_PN={p['name'] for p in progs}; _pm={k:v for k,v in MUP.items() if v[0]>=50 and lvl(k)=='G5' and k in _PN}; _pv=[v[1]/v[0] for v in _pm.values()]
for p in progs:
    v=_pm.get(p['name'])
    if v: L_,P_,rk,n=ltr_rank(_pv,v[1]/v[0]); p['dp4']=[L_,P_,v[2],v[0],round(v[1]+0,1),rk,n]
_CN={c['name'] for c in coaches}; _cm={k:v for k,v in MUC.items() if k and v[0]>=30 and k in _CN}; _cv=[v[1]/v[0] for v in _cm.values()]
for c in coaches:
    v=_cm.get(c['name'])
    if v: L_,P_,rk,n=ltr_rank(_cv,v[1]/v[0]); c['dp4']=[L_,P_,v[2],v[0],round(v[1],1),rk,n]
# peer letters
for lv in ('P4','G5'):
    ps_=[p for p in progs if lvl(p['name'])==lv and p['npp']]; vv=[p['dpp'] for p in ps_]
    for p in ps_: L_,P_,rk,n=ltr_rank(vv,p['dpp']); p['peer']=[lv,L_,rk,n]
def clvl(c):
    sch=c.get('now') or (c.get('last') or [None])[0]; return lvl(sch) if sch else None
for lv in ('P4','G5'):
    cs_=[c for c in coaches if c.get('raw') is not None and clvl(c)==lv]; vv=[c['raw'] for c in cs_]
    for c in cs_: L_,P_,rk,n=ltr_rank(vv,c['raw']); c['peer']=[lv,L_,rk,n]
MUROWS={}
for e_ in MUD:
    if e_['mu']: MUROWS.setdefault(e_['s'],[]).append([e_['n'],e_['c'],e_['ev']['to'],e_['ev']['y'],e_['pg'],e_['ev']['how']=='roster (OL)',e_['mc']])
open(O+'dp4.json','w').write(json.dumps(dict(rule='G5 signees (2016-2025 classes) who transferred to a Power 4 school and played there',rows=MUROWS),separators=(',',':')))
print('DP4 programs',len(_pm),'coaches',len(_cm),'peer progs',sum(1 for p in progs if p.get('peer')),'peer coaches',sum(1 for c in coaches if c.get('peer')))
# v1.69 (JC, Dec. 15 2026): development grades by era. Before the portal = 2002-2017 signing classes; portal era = 2018-2023
# classes (the first class that could use the transfer portal, which opened Oct. 2018). Per graded player: draft points above
# expected, with playing-time credit. Percentile within each era; portal-era samples are smaller and flagged as early.
ERAS={'pre':(range(2002,2018),100,30),'po':(range(2018,2024),40,20)}   # classes, min players (program, coach)
def _era(rs,yrs,elig=None):
    xs=[r for r in rs if r['year'] in yrs and (elig is None or r['year'] in elig)]
    n=sum(r.get('_w',1) for r in xs)
    return (sum(r['pts']-r['exp'] for r in xs)/n if n else None), n, sum(r.get('_w',1) for r in xs if r['draftYear'])
for k_,(yrs,pmin,cmin) in ERAS.items():
    pv2={};cv2={}
    for p in progs:
        v,n,d=_era(byp[p['name']],yrs,FY.get(p['name'],set()))
        if v is not None and n>=pmin: pv2[p['name']]=(v,n,d)
    for c in coaches:
        v,n,d=_era(byc[c['name']],yrs)
        if v is not None and n>=cmin: cv2[c['name']]=(v,n,d)
    pl=[x[0] for x in pv2.values()]; cl=[x[0] for x in cv2.values()]
    for p in progs:
        x=pv2.get(p['name'])
        if x: pc=pctile(pl,x[0]); p.setdefault('era',{})[k_]=[letter(pc),round(pc),round(x[0],2),round(x[1]),round(x[2])]
    for c in coaches:
        x=cv2.get(c['name'])
        if x: pc=pctile(cl,x[0]); c.setdefault('era',{})[k_]=[letter(pc),round(pc),round(x[0],2),round(x[1]),round(x[2])]
    print('ERA',k_,len(pv2),'programs',len(cv2),'coaches')
meta['eras']={'pre':[2002,2017],'po':[2018,2023],'credit':'playing-time share' if SH else 'last school'}
open(O+'data.json','w').write(json.dumps(dict(states=states,meta=meta,progs=progs,coaches=coaches,tags=tags,lb=[],stay=stayd,tx=txd,ana=ana,stats=stats,confs=confs,instate=instate,cn=CN,yrs=YRS,dist=dist,catn=[[k,l] for k,l,_,_ in CATS],juco=juco,fbs=sorted({_s['school'] for _c in C for _s in _c['seasons'] if _s['year']>=2002 and ((_s['games'] or 0)>0 or _s['year']==2026)})),separators=(',',':')))
print('DIST',dist['bandDraft'],dist['bandMove'],dist['med'])
print('RAD',sorted([(k,v[1]) for k,v in rad.items()],key=lambda x:x[1])[:4],sorted([(k,v[1]) for k,v in rad.items()],key=lambda x:-x[1])[:4])
cc=[c for c in coaches if c['g'].get('all')]
print('GRADES',[(c['name'],c['g']['all'][0],{k:(v[0] if v else None) for k,v in c['g'].items() if k!='all'}) for c in sorted(cc,key=lambda c:-c['g']['all'][1])[:5]])
print('KIRBY',[c['g'] for c in coaches if c['name']=='Kirby Smart'][0],[c['cls'][:3] for c in coaches if c['name']=='Kirby Smart'][0])
print('PROG',[(p['name'],p['g'],p['g5']) for p in progs[:5]])

# ---- recruiting heat map + portal adaptation (an2.json)
heat={}
for k in sorted(FBS):
    h=collections.Counter(r['stateProvince'] for r in P if r['committedTo']==k and r['recruitType']=='HighSchool' and r['stateProvince'])
    h5=collections.Counter(r['stateProvince'] for r in P if r['committedTo']==k and r['recruitType']=='HighSchool' and r['stateProvince'] and r['year']>=2022)
    t=collections.Counter(SS.get(p['origin']) or '?' for p in PO if p['destination']==k)
    t5=collections.Counter(SS.get(p['origin']) or '?' for p in PO if p['destination']==k and p['season']>=2024)
    heat[k]=dict(st=SS.get(k),h=dict(h),h5=dict(h5),t=dict(t),t5=dict(t5))
ad=collections.defaultdict(dict); nat={}
for Y in range(2021,2027):
    tin=collections.Counter(p['destination'] for p in PO if p['season']==Y and p['destination'])
    hs=collections.Counter(r['committedTo'] for r in P if r['year']==Y and r['recruitType']=='HighSchool')
    a_=b_=0
    for k in sorted(FBS):   # sorted: same output every run (Dec. 22 reproducibility fix)
        ti,hi=tin.get(k,0),hs.get(k,0)
        if ti+hi==0: continue
        a_+=ti; b_+=hi
        c_=HC.get((k,Y))
        if c_: ad[c_][Y]=[k,ti,hi]
    nat[Y]=round(a_/(a_+b_),3)
adapt=[[c_,[[y]+v for y,v in sorted(d.items())]] for c_,d in ad.items() if len(d)>=3]
cheat={}
HSk=collections.defaultdict(list)
for r in P:
    if r['recruitType']=='HighSchool' and r['stateProvince']: HSk[(r['committedTo'],r['year'])].append(r['stateProvince'])
POk=collections.defaultdict(list)
for p in PO:
    if p['destination']: POk[(p['destination'],p['season'])].append(SS.get(p['origin']) or '?')
for c in coaches:
    h=collections.Counter(); t=collections.Counter()
    for k in c.get('cls',[]): h.update(HSk.get((k[1],k[0]),[]))
    for x in c['st']:
        for y in range(max(2021,x[1]),x[2]+1): t.update(POk.get((x[0],y),[]))
    if sum(h.values())>=20: cheat[c['name']]=dict(st=SS.get(c['now'] or c['st'][-1][0]),sch=c['now'] or c['st'][-1][0],h=dict(h),t=dict(t),n=[x[0] for x in c['st']])
open(O+'an2.json','w').write(json.dumps(dict(heat=heat,adapt=adapt,nat=nat,cheat=cheat),separators=(',',':')))
print('AN2',len(heat),len(adapt),nat)


# v1.77 (JC Dec. 16): the players behind each coach's position grade, one small file per coach, loaded on tap
import re as _re3
_os0.makedirs(O+'cp',exist_ok=True)
def _slug(n): return _re3.sub(r'[^a-z0-9]+','-',n.lower()).strip('-')
for _c,_d in CPOS.items(): json.dump(_d,open(O+'cp/'+_slug(_c)+'.json','w'),separators=(',',':'))
print('coach position files',len(CPOS))
