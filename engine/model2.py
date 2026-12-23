# Vetted CFB model v2: classes 2008-2026, expected-to-date for young classes, transfer portal links.
import json, collections, re, unicodedata
R=json.load(open('data/recruits.json')); D=json.load(open('data/draft.json')); 
# hand-checked draft-source fixes (nflverse / Pro Football Reference): college he was actually drafted from
for _d in D:
    if (_d['year'],_d['overall'])==(2013,186) and _d['name']=='Justin Brown': _d['collegeTeam']='Oklahoma'
    if (_d['year'],_d['overall'])==(2007,91) and _d['name']=='Mario Henderson': _d['position']='Offensive Tackle'
L={int(k):v for k,v in json.load(open('data/links.json')).items()}
PO=json.load(open('data/portal.json')); LAST=max(d['year'] for d in D)  # last draft in the data (2026)
for i,r in enumerate(R): r['i']=i
POS={'PRO':'QB','DUAL':'QB','QB':'QB','RB':'RB','APB':'RB','FB':'RB','WR':'WR','TE':'TE','OT':'OL','OG':'OL','OC':'OL','IOL':'OL','DT':'DL','DL':'DL','SDE':'EDGE','WDE':'EDGE','EDGE':'EDGE',
     'ILB':'LB','OLB':'LB','LB':'LB','CB':'DB','S':'DB','ATH':'ATH','K':'ST','P':'ST','LS':'ST'}
import os as _osT, math as _mT
_SCALE=_osT.environ.get('PTSCALE','av')   # v3 (JC, Dec. 16 2026): official = 'av', NFL career value by draft slot; 'cur' = old v2 scale
_FSP=[(1,3000),(5,2184),(10,1833),(16,1595),(32,1244),(33,1228),(50,1018),(64,892),(80,779),(100,666),(130,533),(150,461),(180,368),(200,315),(224,258),(250,202),(300,150)]
def _fs(o):
    for (a,va),(b,vb) in zip(_FSP,_FSP[1:]):
        if a<=o<=b: return _mT.exp(_mT.log(va)+(_mT.log(vb)-_mT.log(va))*(o-a)/(b-a))
    return 150
_FS10=sum(_fs(i) for i in range(1,11))/10
def tier(d):
    t=_tier0(d)
    if d is None or _SCALE=='cur': return t
    if _SCALE=='fs': return t[0],round(100*_fs(d['overall'])/_FS10,1)
    if _SCALE=='floor40': return t[0],round(40+0.6*t[1],1)
    if _SCALE=='binary': return t[0],100
    if _SCALE=='av':   # test: average NFL career value (Pro Football Reference weighted AV) by draft slot, 2003-2016 drafts, top 10 = 100
        o=d['overall']; r=d['round']
        v=100 if o<=10 else 84 if o<=22 else 72 if r==1 else {2:54,3:37,4:29,5:21,6:14}.get(r,12)
        return t[0],v
    if _SCALE=='fsfloor': return t[0],round(20+0.8*100*_fs(d['overall'])/_FS10,1)
    return t
def _tier0(d):
    if d is None: return 'Undrafted',0
    o=d['overall']
    # Vetted draft points v2 (approved by JC Nov. 20, 2026)
    if o<=10: return 'Top 10 pick',100
    if o<=22: return 'First round',90
    if d['round']==1: return 'First round',80
    if d['round']==2: return 'Second round',50
    if d['round']==3: return 'Third round',30
    if d['round']==4: return 'Fourth round',20
    if d['round']==5: return 'Fifth round',12
    if d['round']==6: return 'Sixth round',8
    return 'Seventh round',5
# Wrong draft-pick matches found in JC's review (linkfix.json): drop them
FIX=json.load(open('linkfix.json')); BAD={(u['name'],u['year'],u['school'],u['draftYear'],u['overall']) for u in FIX['unlink']}
nb=len(L); L={k:v for k,v in L.items() if (R[v]['name'],R[v]['year'],R[v]['committedTo'],D[k]['year'],D[k]['overall']) not in BAD}
print('unlinked',nb-len(L),'of',len(BAD))
# Manual links from linkfix.json (checked by hand; the automatic matcher skipped them)
for u in FIX.get('link',[]):
    k=next(i for i,d in enumerate(D) if d['year']==u['draftYear'] and d['overall']==u['overall'])
    v=next(i for i,r in enumerate(R) if r['name']==u['name'] and r['year']==u['year'] and r['committedTo']==u['school'])
    L[k]=v; print('manual link',u['name'],u['draftYear'],u['overall'])
# A recruit can pick up two draft picks with the same name (e.g. Robert Griffin III and guard Robert Griffin, both Baylor 2012).
# Keep the pick whose position fits the recruit's, then the one from his signing school, then the earlier pick.
DPOS={'Quarterback':'QB','Running Back':'RB','Fullback':'RB','Wide Receiver':'WR','Tight End':'TE','Offensive Tackle':'OL','Offensive Guard':'OL','Center':'OL','Offensive Line':'OL',
      'Defensive Tackle':'DL','Defensive End':'EDGE','Defensive Edge':'EDGE','Outside Linebacker':'LB','Inside Linebacker':'LB','Linebacker':'LB','Cornerback':'DB','Safety':'DB','Defensive Back':'DB',
      'Kicker':'ST','Punter':'ST','Long Snapper':'ST'}
NEAR={frozenset(x) for x in (('EDGE','LB'),('EDGE','DL'),('DB','LB'),('RB','WR'),('WR','TE'),('TE','OL'),('DL','OL'))}
def pfit(r,d):
    a=POS.get(r['position'],'ATH'); b=DPOS.get(d['position'])
    if a=='ATH' or b is None: return 1
    return 2 if a==b else 1 if frozenset((a,b)) in NEAR else 0
byrec=collections.defaultdict(list)
for k,v in L.items(): byrec[v].append(k)
for v,ks in byrec.items():
    if len(ks)>1:
        keep=max(ks,key=lambda k:(pfit(R[v],D[k]),D[k]['collegeTeam']==R[v]['committedTo'],-D[k]['year'],-D[k]['overall']))
        print('two picks for',R[v]['name'],R[v]['year'],'-> kept',D[keep]['year'],D[keep]['overall'],D[keep]['name'])
        for k in ks:
            if k!=keep: del L[k]
drafted={v:D[k] for k,v in L.items()}
SA={(x['name'],x['year'],x['school']) for x in json.load(open('setaside.json'))['players']}   # passed away / career ended by a legal case
# A1 (v1.49, JC Dec. 2: "ship it all"): recruits our source lists with no signing school (Kuechly, Mariota, Evans) were left out
# everywhere. Fill the school from CFBD team rosters: same full name, exactly one roster ID first listed within a year of his class.
import os as _os1, glob as _glob1
A1=collections.Counter(); A1X=[]
if _os1.environ.get('A1','1')!='0':
    def _nn(s):
        s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
        s=re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s); return re.sub(r'[^a-z]','',s)
    _FIRST={}; _NM=collections.defaultdict(set)
    for f in sorted(_glob1.glob('/root/cfbd_pull/ros_*.json')):
        y=int(f[-9:-5])
        for x in json.load(open(f)):
            q=str(x['id']); _NM[_nn(f"{x.get('firstName') or ''} {x.get('lastName') or ''}")].add(q)
            if q not in _FIRST or y<_FIRST[q][0]: _FIRST[q]=(y,x['team'])
    _sig=collections.defaultdict(set)
    for r in R:
        if r['committedTo']: _sig[_nn(r['name'])].add(r['year'])
    for r in R:
        if r['committedTo'] or not (2002<=r['year']<=LAST) or r['recruitType'] not in ('HighSchool','JUCO','PrepSchool'): continue
        c=[q for q in _NM.get(_nn(r['name']),()) if r['year']-1<=_FIRST[q][0]<=r['year']+1]
        if len(c)!=1: A1['no unique roster match' if c else 'not on a roster']+=1; continue
        if any(r['year']-5<=y<=r['year'] for y in _sig.get(_nn(r['name']),())): A1['same name already a signee (likely same player re-recruited)']+=1; continue
        r['committedTo']=_FIRST[c[0]][1]; r['a1']=1; A1['school filled']+=1; A1X.append([r['name'],r['year'],r['committedTo']])
    print('A1',dict(A1)); json.dump(A1X,open('data/a1_filled.json','w'))
# v1.57 staged (JC Dec. 3: "do 1, 2 and 3"; NV=X,A,C to turn on, off until approved). Missing-recruit fixes:
# X: recruits with no school, classes 2005-2008: same full name on a 2009 roster (the first roster year, so a player already in
#    college shows up first in 2009), exactly one such roster ID, no same-name signee. Places drafted and undrafted players alike.
# A: draft picks matched to a recruit at the same school listed under another form of the name (Jim Marten = James Marten).
# C: recruits with no school whose exact, unique name matches a draft pick 2-6 years later: the draft record gives the school.
NVX=collections.Counter()
_nv=set(x for x in _os1.environ.get('NV','A').split(',') if x)  # A on since Dec. 15 (JC: "make visible ... both")
if _nv:
    if 'X' in _nv:
        if not A1: 
            def _nn(s):
                s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
                s=re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s); return re.sub(r'[^a-z]','',s)
        _F={};_N=collections.defaultdict(set)
        for f in sorted(_glob1.glob('/root/cfbd_pull/ros_*.json')):
            y=int(f[-9:-5])
            for x in json.load(open(f)):
                q=str(x['id']); _N[_nn(f"{x.get('firstName') or ''} {x.get('lastName') or ''}")].add(q)
                if q not in _F or y<_F[q][0]: _F[q]=(y,x['team'])
        _sg=collections.defaultdict(set)
        for r in R:
            if r['committedTo']: _sg[_nn(r['name'])].add(r['year'])
        for r in R:
            if r['committedTo'] or not (2005<=r['year']<=2008) or r['recruitType']!='HighSchool': continue
            c=[q for q in _N.get(_nn(r['name']),()) if _F[q][0]==2009]
            if len(c)!=1 or any(r['year']-5<=y<=r['year']+1 for y in _sg.get(_nn(r['name']),())): continue
            r['committedTo']=_F[c[0]][1]; r['a1']=2; r['athleteId']=r.get('athleteId') or c[0]; NVX['X: school from 2009 roster']+=1
    _DI={(d['year'],d['overall']):k for k,d in enumerate(D)}
    _used=set(L.values())
    _byn=collections.defaultdict(list)
    for r in R: _byn[(r['name'],r['year'])].append(r)
    for u in json.load(open('data/nv_links.json')):
        if u['cat'] not in _nv: continue
        k=_DI.get((u['draftYear'],u['overall']))
        if k is None: continue
        c=[r for r in _byn.get((u['rname'],u['ryear']),[]) if r['recruitType']==u['rtype'] and (r['committedTo']==u['rschool'] or (u['rschool'] is None and (not r['committedTo'] or r.get('a1'))))]
        if len(c)!=1: NVX['recruit not found']+=1; continue
        r=c[0]
        if k in L and L[k]!=r['i']: NVX['pick linked to someone else']+=1; continue
        if k not in L and r['i'] in _used: NVX['recruit already has a pick']+=1; continue
        if u['cat']=='C':
            if r['committedTo'] and r['committedTo']!=u['college']: NVX['C: roster school differs from draft school (skipped)']+=1; continue
            if not r['committedTo']: r['committedTo']=u['college']; r['a1']=3
        if u['cat']=='A' and u['pick'].strip().lower()!=r['name'].strip().lower(): r['name']=f"{r['name']} ({u['pick']})"; NVX['A: shown with both names']+=1
        NVX[u['cat']+(': school filled (pick already linked)' if k in L else ': linked')]+=1; L[k]=r['i']; _used.add(r['i'])
    drafted={v:D[k] for k,v in L.items()}
    print('NV',dict(NVX))
# v1.63 (JC Dec. 11: "push the update to the website now"). Hand lookup of 783 draft picks missing from our recruiting data
# (/home/claude/work/lookup, merged into data/lookup_merged.json). Applied: rows whose signing school and class year are
# Confirmed or Single source. Held: Conflict, Not found, Not sure it's him, not searched. If our suggested candidate is the
# same player (match yes, or unsure with the same name and class), the pick links to that record and gets his school;
# otherwise a new record: class = high-school year, stars = the star count found (None = unrated, walk-ons included),
# rating = the 247 Composite if found, else the middle of that star band. School credit: the FBS school he signed with;
# JUCO, lower-division, other-sport and non-FBS starts are credited to the school he was drafted from.
LK=collections.Counter()
_DP0={'Quarterback':'QB','Running Back':'RB','Fullback':'FB','Wide Receiver':'WR','Tight End':'TE','Offensive Tackle':'OT','Offensive Guard':'OG','Center':'OC','Offensive Line':'OT','Defensive Tackle':'DT','Defensive End':'SDE','Defensive Edge':'EDGE','Outside Linebacker':'OLB','Inside Linebacker':'ILB','Linebacker':'LB','Cornerback':'CB','Safety':'S','Defensive Back':'S','Kicker':'K','Punter':'P','Long Snapper':'LS'}
if _os1.environ.get('LOOKUP','1')!='0':
    _FBS=set()
    for f in _glob1.glob('/root/cfbd_pull/ros_*.json'):
        for x in json.load(open(f)): _FBS.add(x['team'])
    _DI2={(d['year'],d['overall']):k for k,d in enumerate(D)}
    _used2=set(L.values())
    _byny=collections.defaultdict(list)
    for r in R: _byny[(r['name'],r['year'])].append(r)
    _MID={5:.99,4:.93,3:.845,2:.75}
    _TYPE={'JUCO':'JUCO','PrepSchool':'PrepSchool'}
    _LKS={}
    for x in json.load(open('data/lookup_merged.json')):
        if x['grp'] not in ('Confirmed','Single source') or not x['school'] or not isinstance(x['cls'],int): LK['held: '+x['grp']]+=1; continue
        k=_DI2.get((x['dy'],x['pick']))
        if k is None: LK['pick not in draft data']+=1; continue
        cy=x['cls']; d=D[k]
        if k in L:
            r0=R[L[k]]
            if r0['committedTo'] and r0['recruitType'] in ('HighSchool','JUCO','PrepSchool') and 2002<=r0['year']<=LAST: LK['pick already linked and counted']+=1; continue
            if r0['recruitType'] not in ('HighSchool','JUCO','PrepSchool'): LK['linked record is a '+str(r0['recruitType'])+' (left as is)']+=1; continue
            if not (2002<=r0['year']<=LAST): LK['linked record outside 2002+ (left)']+=1; continue
            same=abs(r0['year']-cy)<=1
            if same:
                r0['committedTo']=x['school'] if x['school'] in _FBS and x['route'] not in ('JUCO','FCS/D2 transfer','Other') else d['collegeTeam']; r0['lk']=1; LK['school filled on linked record']+=1; continue
            del L[k]; LK['linked to wrong record: relinked']+=1
        if not (cy+1<=d['year']<=cy+8): LK['class too far from draft (held)']+=1; continue
        cand=None
        if x['cand'] and x['match'] in ('yes','unsure'):
            import re as _re2
            m=_re2.match(r'(.+?) \(class (\d{4})',x['cand'])
            if m:
                cn,cyy=m.group(1),int(m.group(2))
                if x['match']=='yes' or cyy==cy:
                    c=[r for r in _byny.get((cn,cyy),[]) if (not r['committedTo'] or r.get('a1')) and r['i'] not in _used2]
                    if len(c)==1: cand=c[0]
        sch=x['school'] if x['school'] in _FBS and x['route'] not in ('JUCO','FCS/D2 transfer','Other') else d['collegeTeam']
        _LKS[k]=x['school'] if x['school'] and x['school']!=d['collegeTeam'] and not (x['school'] in _FBS and x['route'] not in ('JUCO','FCS/D2 transfer','Other')) else None
        if cand is not None:
            cand['committedTo']=cand['committedTo'] or sch; cand['lk']=1; L[k]=cand['i']; _used2.add(cand['i']); LK['linked to existing record']+=1; continue
        st=x['stars'] if isinstance(x['stars'],int) and 0<=x['stars']<=5 else None
        if st==0: st=None
        rt=_TYPE.get(x['route'],'HighSchool')
        r=dict(name=x['name'],year=cy,recruitType=rt,stars=st,rating=_MID.get(st) if st else None,position=_DP0.get(d['position'],'ATH'),committedTo=sch,
               stateProvince=x['state'] or None,city=None,athleteId=d.get('collegeAthleteId'),id=None,lk=1,i=len(R))
        R.append(r); L[k]=r['i']; _used2.add(r['i']); LK['new record added']+=1; LK['  of which '+(f'{st}-star' if st else 'unrated')]+=1
    drafted={v:D[k] for k,v in L.items()}
    print('LOOKUP',dict(LK))
# v1.56 staged (JC Dec. 3: "walk-ons ... we're gonna treat them as 0 stars"; WALKON=1 to turn on, off until approved).
# (a) Team rosters 2010-2026: players with no recruiting record (no recruit ID, roster ID not tied to a recruit, and no recruit
#     with the same name within 6 years, which would be a transfer listed under a new ID, like Bo Nix at Oregon). Class = first
#     roster season, school = first roster school. (b) Draft picks 2007+ still tied to no recruit, not on a 2010+ roster: class =
#     draft year - 4. Both shown as 0-star; their expected draft points come from their own group (walk-ons), not from
#     unranked recruits.
WO=collections.Counter(); WOX=[]
if _os1.environ.get('WALKON','0')!='0':
    def _wn(s):
        s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
        s=re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s); return re.sub(r'[^a-z]','',s)
    _RY=collections.defaultdict(set)
    for r in R: _RY[_wn(r['name'])].add(r['year'])
    _known={str(r.get('athleteId')) for r in R if r.get('athleteId')}
    for v in json.load(open('/home/claude/foundation/link_recruit_roster.json')).values():
        for x in v: _known.add(str(x[2]))
    _S=collections.defaultdict(list); _I={}; _rec=set()
    for f in sorted(_glob1.glob('/root/cfbd_pull/ros_*.json')):
        y=int(f[-9:-5])
        for x in json.load(open(f)):
            q=str(x['id']); _S[q].append((y,x['team'])); _I.setdefault(q,x)
            if x.get('recruitIds'): _rec.add(q)
    _RP={'QB':'QB','RB':'RB','FB':'FB','WR':'WR','TE':'TE','OL':'OT','OT':'OT','G':'OG','C':'OC','DL':'DT','DT':'DT','NT':'DT','DE':'SDE','EDGE':'EDGE',
         'LB':'LB','OLB':'OLB','ILB':'ILB','DB':'S','CB':'CB','S':'S','ATH':'ATH','PK':'K','P':'P','LS':'LS'}
    _linkedD=set(L.keys()); _byAid=collections.defaultdict(list)
    for k,d in enumerate(D):
        if d.get('collegeAthleteId'): _byAid[str(d['collegeAthleteId'])].append(k)
    _onros=set()
    for q,ss in _S.items():
        if q in _rec or q in _known: continue
        ss=sorted(set(ss)); first=ss[0][0]
        if first<2010: _onros.add(q); continue
        x=_I[q]; nm=f"{x.get('firstName') or ''} {x.get('lastName') or ''}".strip()
        if any(first-6<=y<=first+1 for y in _RY.get(_wn(nm),())): WO['same name as a recruit (left out)']+=1; _onros.add(q); continue
        _onros.add(q)
        r=dict(name=nm,year=first,recruitType='HighSchool',stars=0,rating=None,position=_RP.get(x.get('position'),'ATH'),committedTo=ss[0][1],
               stateProvince=x.get('homeState'),city=x.get('homeCity'),athleteId=q,id=None,wo=1,i=len(R)); R.append(r); WO['walk-on from rosters']+=1
        for k in _byAid.get(q,[]):
            if k not in _linkedD and D[k]['year']>first: L[k]=r['i']; _linkedD.add(k); WO['walk-on drafted']+=1; WOX.append([nm,first,r['committedTo'],D[k]['year'],D[k]['overall']])
    _DP={'Quarterback':'QB','Running Back':'RB','Fullback':'FB','Wide Receiver':'WR','Tight End':'TE','Offensive Tackle':'OT','Offensive Guard':'OG','Center':'OC','Offensive Line':'OT',
         'Defensive Tackle':'DT','Defensive End':'SDE','Defensive Edge':'EDGE','Outside Linebacker':'OLB','Inside Linebacker':'ILB','Linebacker':'LB','Cornerback':'CB','Safety':'S','Defensive Back':'S',
         'Kicker':'K','Punter':'P','Long Snapper':'LS'}
    for k,d in enumerate(D):
        if k in _linkedD or d['year']<2007 or str(d.get('collegeAthleteId')) in _onros: continue
        if any(d['year']-7<=y<=d['year']-2 for y in _RY.get(_wn(d['name']),())): WO['pick with a same-name recruit (review list)']+=1; continue
        r=dict(name=d['name'],year=d['year']-4,recruitType='HighSchool',stars=0,rating=None,position=_DP.get(d['position'],'ATH'),committedTo=d['collegeTeam'],
               stateProvince=None,city=None,athleteId=d.get('collegeAthleteId'),id=None,wo=2,i=len(R)); R.append(r); L[k]=r['i']; _linkedD.add(k)
        WO['pick added (no recruiting record, before rosters)']+=1; WOX.append([d['name'],r['year'],d['collegeTeam'],d['year'],d['overall']])
    drafted={v:D[k] for k,v in L.items()}
    print('WALKON',dict(WO)); json.dump(WOX,open('data/walkon_picks.json','w'))
pool=[r for r in R if 2002<=r['year']<=LAST and r['committedTo'] and r['recruitType'] in ('HighSchool','JUCO','PrepSchool') and (r['name'],r['year'],r['committedTo']) not in SA]
# hand-verified recruit positions where the recruiting feed is wrong (final launch audit Dec. 16, 2026; each with a source in
# data/pos_overrides.json, e.g. A'Shawn Robinson 2013: 5-star DT, feed says OT)
import os as _os2
if _os2.path.exists('data/pos_overrides.json'):
    _PO={(o['name'],o['cls'],o['school']):o['pos'] for o in json.load(open('data/pos_overrides.json'))}; _pon=0
    for r in pool:
        k=(r['name'],r['year'],r['committedTo'])
        if k in _PO and r['position']!=_PO[k]: r['position']=_PO[k]; _pon+=1
    print('position overrides',_pon,'of',len(_PO))
print('set aside',sum(1 for r in R if (r['name'],r['year'],r['committedTo']) in SA))
# v1.73 (launch bug audit Dec. 16): one player, two recruit records. Collapse twins before scoring so a school is never
# charged a "bust" for the same man it got a draft pick from (Leonard Floyd HS 2012 + Prep 2013; Owa/Owamagbe Odighizuwa).
# Same last name, compatible first name (exact, nickname or initials), classes within 4 years, compatible position, and the
# same athlete ID or a shared school plus the same home state/city or the draft school. Undrafted twin of a drafted record is
# dropped; two undrafted exact twins (same class, school, route) keep the better-rated one. Set DEDUPE=0 to turn off.
import unicodedata as _ud2
def _tk(s):
    s=_ud2.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower(); s=re.sub(r"[.'`]",'',s).replace('-',' ')
    return [t for t in re.split(r'[^a-z]+',s) if t and t not in ('jr','sr','ii','iii','iv','v')]
_NKL=['michael mike mikey','christopher chris','matthew matt','william will bill billy willie','robert rob bob bobby robbie','anthony tony',
 'joshua josh','nicholas nick','daniel dan danny','james jim jimmy jamie','joseph joe joey','thomas tom tommy','benjamin ben benny',
 'samuel sam sammy','alexander alex','andrew andy drew','zachary zach zack zac','jacob jake','kenneth ken kenny','ronald ron ronnie',
 'steven steve stephen stevie','gregory greg','jonathan jon johnny john johnathan jonathon','david dave','patrick pat','richard rich rick ricky',
 'edward ed eddie','cameron cam','timothy tim','jeffrey jeff jeffery','charles charlie chuck','lawrence larry','raymond ray','donald don',
 'douglas doug','phillip phil philip','nathaniel nate nathan','kristopher kris','theodore ted','vincent vince','reginald reggie','marcus marc',
 'victor vic','walter walt','christian chris','cedric ced','shaquelle shaq','owamagbe owa','dezmen dez','jaylon jay','dandre dre','demarcus marcus']
_NK=collections.defaultdict(set)
for _l in _NKL:
    _w=_l.split()
    for _a in _w: _NK[_a]|=set(_w)
# hand-checked spelling/nickname twins (final launch audit, Dec. 16, 2026)
_MANDUP={frozenset(x) for x in [('Leterrius Walton','L.T. Walton'),('Javorius Allen','Buck Allen'),('Ogbonnia Okoronkwo','Obo Okoronkwo'),('Joseph Noteboom','Joe Noteboom'),('Dawuane Smoot','Dawaune Smoot'),('Khalfani Muhammad','Khalfrani Muhammad'),('Joe Tryon-Shoyinka','Joe Tryon'),('Jordan Pugh','Jordon Pugh')]}
def _fcompat(a,b):
    if frozenset((a,b)) in _MANDUP: return True
    a=_tk(a); b=_tk(b)
    if not a or not b or a[-1]!=b[-1]: return False
    x,y=a[0],b[0]
    if x==y or x.startswith(y) or y.startswith(x) or y in _NK.get(x,()): return True
    if (len(x)<=2 or len(y)<=2) and x[0]==y[0]: return True   # initials: A.J. / Alonzo
    return False
for r in pool:   # wiki disambiguation left in a few names ("Montario Hardesty (player)")
    r['name']=re.sub(r'\s*\((?:player|American football|football|gridiron football)\)$','',r['name'])
DUP=collections.Counter(); DUPX=[]
if _os1.environ.get('DEDUPE','1')!='0':
    _NEAR={frozenset(p) for p in (('DE','LB'),('DE','DL'),('DL','DT'),('DT','DE'),('OT','OL'),('OG','OL'),('OC','OL'),('CB','S'),('S','LB'),('WR','TE'),('RB','FB'),('WR','RB'),('QB','ATH'))}
    def _pc(a,b):
        pa,pb=a.get('position'),b.get('position')
        return not pa or not pb or pa==pb or 'ATH' in (pa,pb) or frozenset((POS.get(pa,pa),POS.get(pb,pb))) in _NEAR or POS.get(pa)==POS.get(pb)
    def _dv(r):
        d=drafted.get(r['i']); return d if d and r['year']+1<=d['year']<=r['year']+8 else None
    _bl=collections.defaultdict(list)
    for r in pool:
        t=_tk(r['name'])
        for x in set(t[1:] or t): _bl[x].append(r)   # every surname token, so Joe Tryon / Joe Tryon-Shoyinka meet
    _drop=set()
    for _ln,_L in _bl.items():
        if len(_L)<2: continue
        _L=sorted(_L,key=lambda r:r['year'])
        for ai,a in enumerate(_L):
            for b in _L[ai+1:]:
                if b['year']-a['year']>4: break
                if a['i'] in _drop or b['i'] in _drop or not _fcompat(a['name'],b['name']) or not (_pc(a,b) or frozenset((a['name'],b['name'])) in _MANDUP or (_tk(a['name'])==_tk(b['name']) and a['year']==b['year'] and a['committedTo']==b['committedTo'])): continue
                da,db=_dv(a),_dv(b)
                if da and db: continue                       # two different picks: two different men
                sa={a['committedTo']}|({da['collegeTeam']} if da else set()); sb={b['committedTo']}|({db['collegeTeam']} if db else set())
                sameid=a.get('athleteId') and str(a.get('athleteId'))==str(b.get('athleteId'))
                home=(a.get('city') and a.get('city')==b.get('city')) or (a.get('stateProvince') and a.get('stateProvince')==b.get('stateProvince'))
                dsch=(da and b['committedTo']==da['collegeTeam']) or (db and a['committedTo']==db['collegeTeam'])
                exact=_tk(a['name'])==_tk(b['name']) and a['year']==b['year']
                man=frozenset((a['name'],b['name'])) in _MANDUP
                if not (sameid or man or (sa&sb and (home or dsch or exact))): continue
                if da or db:
                    x=b if da else a; kind='undrafted twin of a drafted record'
                elif a['year']==b['year'] and a['committedTo']==b['committedTo'] and ((a['recruitType']==b['recruitType'] and (home or sameid)) or exact):
                    x=min((a,b),key=lambda r:((r['stars'] or 0),(r.get('rating') or 0))); kind='exact twin, both undrafted'
                else: continue
                _drop.add(x['i']); DUP[kind]+=1; k2=a if x is b else b
                DUPX.append([x['name'],x['year'],x['recruitType'],x['committedTo'],'kept',k2['name'],k2['year'],k2['recruitType'],k2['committedTo'],(da or db or {}).get('overall')])
    pool=[r for r in pool if r['i'] not in _drop]
    json.dump(DUPX,open('data/dedupe.json','w'))
print('DEDUPE',dict(DUP))
for r in pool:
    r['pg']=POS.get(r['position'],'ATH'); d=drafted.get(r['i'])
    if d and not (r['year']+1<=d['year']<=r['year']+8): d=None
    r['tier'],r['pts']=tier(d); r['d']=d
    r['k']=min(8,LAST-r['year'])          # draft years observed so far (0 = none yet)
    r['bucket']=(r['recruitType']!='HighSchool', r['stars'] or 0, -1 if (r.get('rating')==0.7 and (r['stars'] or 0)==2 and _os1.environ.get('R07','1')!='0') else min(9,int(((r['rating'] or 0.7)-0.70)*30)) if (r['stars'] or 0)<5 else 9)
    if r.get('wo'): r['bucket']=(False,'WO',0)   # v1.56 staged: walk-ons get their own expectation group   # v1.49: 2,112 two-stars sit at exactly 0.7000, a placeholder floor; they get their own bucket, which falls back to the 2-star average
# Fit expected points on MATURE classes only (all 8 draft years observed: 2008-2018)
mat=[r for r in pool if r['k']==8]
# v1.7 (JC Dec. 23): records that exist only because the player was drafted (hand lookup of missing picks, r['lk']: 765, every
# 2002-12 'unrated' signee) keep their facts, their own expectation and their credit, but are left out when expectations are
# fitted: a group made only of draftees would teach the model that such recruits are drafted far more often than they are.
if _os1.environ.get('LKSEP')=='1': mat=[r for r in mat if not r.get('lk')]
def mean(xs): return sum(xs)/len(xs) if xs else 0
by=collections.defaultdict(list); bys=collections.defaultdict(list)
for r in mat: by[r['bucket']].append(r['pts']); bys[r['bucket'][:2]].append(r['pts'])
K=150; allmean=mean([r['pts'] for r in mat])
def e0(b):
    n=len(by[b]); sm=mean(bys[b[:2]]) if bys[b[:2]] else allmean
    return (sum(by[b])+K*sm)/(n+K)
bpos=collections.defaultdict(lambda:[0,0])
for r in mat: x=bpos[(r['pg'],r['bucket'][1])]; x[0]+=r['pts']; x[1]+=e0(r['bucket'])
PF={k:(a+50)/(b+50) for k,(a,b) in bpos.items()}
# Maturity: share of a class's draft points earned by draft-year offset (from mature classes)
off=collections.Counter()
for r in mat:
    if r['d']: off[r['d']['year']-r['year']]+=r['pts']
tot=sum(off.values()); M=[sum(off[j] for j in range(1,k+1))/tot for k in range(9)]
# Methodology audit (Dec. 22, 2026), proposal behind MATS=1 (off = current). Draft timing by recruit group: after 3 draft years a
# 5-star class has earned 58% of its draft value, a 2-star class 5% (one curve said 27% for everyone), so young classes
# over-credited schools with top recruits. Each group (high school/other x stars) gets its own curve, pulled toward the overall
# curve by 300 points of evidence.
MS={}
if _os1.environ.get('MATS')=='1':
    offg=collections.defaultdict(collections.Counter)
    for r in mat:
        if r['d']: offg[(r['recruitType']!='HighSchool',min(5,max(2,r['stars'] or 2)))][r['d']['year']-r['year']]+=r['pts']
    for g,o in offg.items():
        T=sum(o.values()); MS[g]=[(sum(o[j] for j in range(1,k+1))+300*M[k])/(T+300) for k in range(9)]
    print('MATS curves', {g:[round(x,2) for x in v[2:6]] for g,v in sorted(MS.items())})
for r in pool:
    _m=MS.get((r['recruitType']!='HighSchool',min(5,max(2,r['stars'] or 2))),M)
    r['full']=e0(r['bucket'])*PF.get((r['pg'],r['bucket'][1]),1); r['exp']=r['full']*_m[r['k']]; r['pae']=r['pts']-r['exp']
print('maturity by years observed',[round(m,3) for m in M])
# Transfer portal -> recruit links (name + origin school, transfer after signing)
def nn(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s); return re.sub(r'[^a-z]','',s)
byname=collections.defaultdict(list)
for r in pool: byname[nn(r['name'])].append(r)
moves=collections.defaultdict(list); hit=collections.Counter()
for p in sorted(PO,key=lambda p:p['season']):
    c=[r for r in byname.get(nn(f"{p['firstName']} {p['lastName']}"),[]) if r['year']<p['season']<=r['year']+7]
    if not c: hit['none']+=1; continue
    def sc(r): return 3*(r['committedTo']==p['origin'] or any(m[1]==p['origin'] for m in moves[r['i']]))+(r['stars']==p['stars'])+ (POS.get(r['position'])==POS.get(p['position']))
    c.sort(key=lambda r:-sc(r))
    if sc(c[0])<3 or (len(c)>1 and sc(c[1])==sc(c[0])): hit['weak']+=1; continue
    moves[c[0]['i']].append([p['season'],p['destination'] or '',p['origin']]); hit['ok']+=1
print('portal links',hit)
for r in pool: r['mv']=[[m[0],m[1]] for m in moves.get(r['i'],[])]
# Player update (approved by JC Dec. 1, 2026; set ROSTERMOVES=0 to turn off): team rosters fill in transfers the portal data
# misses (moves before 2021, wrong portal origins, blank destinations). Same CFBD source, read here in the official engine.
import os as _os, glob as _glob
RMV=collections.Counter(); RMX=[]
if _os.environ.get('ROSTERMOVES','1')!='0':
    ROS=collections.defaultdict(list); RID={}; RNM={}
    for f in sorted(_glob.glob('/root/cfbd_pull/ros_*.json')):
        y=int(f[-9:-5])
        for x in json.load(open(f)):
            ROS[str(x['id'])].append((y,x['team'],nn(x.get('lastName') or ''),nn(x.get('firstName') or '')))
            for q in x.get('recruitIds') or []: RID.setdefault(str(q),str(x['id']))
            RNM.setdefault(nn(f"{x.get('firstName') or ''} {x.get('lastName') or ''}"),set()).add(str(x['id']))
    # v1.71 (bug audit Dec. 16): a roster row counts only if the FIRST name matches too (prefix or first 3 letters);
    # last-name-only matching let a teammate's rows delete real transfers (Jameson Williams) or invent fake ones (Tyleik Williams).
    def firstn(n):
        w=[t for t in re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',(n or '').lower()).split() if t]
        return nn(w[0]) if w else ''
    def fok(a,b): return not a or not b or a.startswith(b) or b.startswith(a) or a[:3]==b[:3]
    def lastn(n): 
        w=[t for t in re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',(n or '').lower()).split() if t]
        return nn(w[-1]) if w else ''
    for r in pool:
        aid=str(r.get('athleteId') or '') or RID.get(str(r.get('id') or ''),'')
        ln=lastn(r['name']); dy=r['d']['year'] if r['d'] else 9999
        fn=firstn(r['name'])
        if aid in ROS and not any(l and (l==ln or ln.endswith(l) or l.endswith(ln)) and fok(fn,f) and r['year']<=y<dy for y,t,l,f in ROS[aid]): aid=''   # ID points at someone else
        if (not aid or aid not in ROS) and _os.environ.get('NAMEMATCH','1')!='0':
            # v1.49 (JC Dec. 2): no ID link -> same full name, listed at his signing school within a year of signing, exactly one such roster ID
            cand=[q for q in RNM.get(nn(r['name']),()) if min(ROS[q])[0]>=r['year']-1 and any(t==r['committedTo'] and r['year']-1<=y<=r['year']+1 for y,t,_,_f in ROS[q])]
            if len(cand)==1: aid=cand[0]; RMV['name-matched roster ID']+=1
        if not aid or aid not in ROS: continue
        ln=lastn(r['name']); dy=r['d']['year'] if r['d'] else 9999
        ss=sorted({(y,t) for y,t,l,f in ROS[aid] if l and (l==ln or ln.endswith(l) or l.endswith(ln)) and fok(fn,f) and r['year']<=y<dy})
        if not ss: continue
        seq=[]
        for y,t in ss:
            if not seq or seq[-1][1]!=t: seq.append([y,t])
        mv=[list(m) for m in r['mv']]; before=json.dumps(mv)
        cur=lambda: next((m[1] for m in reversed(mv) if m[1]),r['committedTo'])
        for y,t in seq:
            if t==cur(): continue
            if t==r['committedTo'] and not mv: continue
            blank=next((m for m in mv if not m[1] and m[0]<=y+1),None)
            if blank: blank[1]=t; RMV['filled blank destination']+=1; continue
            near=next((m for m in mv if m[1] and abs(m[0]-y)<=1 and m[1]!=t),None)
            if near and not any(t2==near[1] for _,t2 in seq): near[1]=t; RMV['portal destination corrected']+=1; continue
            if t==r['committedTo'] or any(m[1]==t for m in mv): continue   # no 'returns' from roster listings alone
            mv.append([y,t]); mv.sort(key=lambda m:m[0]); RMV['added from rosters']+=1
        # drop moves that 'go' to the school he was already at (left behind when a wrong portal destination is corrected)
        cl=[];prev=r['committedTo']
        for m in mv:
            if m[1] and m[1]==prev: continue
            cl.append(m); prev=m[1] or prev
        mv=cl
        if json.dumps(mv)!=before:
            RMX.append([r['name'],r['year'],r['committedTo'],json.loads(before),mv]); r['mv']=mv
    # v1.71 (bug audit Dec. 16, Cam Ward): a drafted player's final college season was at the school he was drafted from.
    # If his path ends somewhere else, add that last stop so credit and coach attribution see it.
    for r in pool:
        if not r['d']: continue
        dt=r['d']['collegeTeam']; mv=r['mv']; lastsch=next((m[1] for m in reversed(mv) if m[1]),r['committedTo'])
        if dt and lastsch!=dt and (mv or dt!=r['committedTo']):
            mv.append([max([r['year']]+[m[0] for m in mv]+[r['d']['year']-1]),dt]); RMV['final stop = draft school']+=1
    # v1.73 (launch bug audit Dec. 16, Cam Ward): hand-looked-up picks who signed outside FBS were stored as signees of the
    # school that drafted them. When the path shows his first move was to the school he really signed with, that school
    # becomes his signing school (Cam Ward: Incarnate Word -> Washington State -> Miami, not Miami 2020).
    _ri={r['i']:r for r in pool}
    for k,sx in (_LKS.items() if '_LKS' in globals() else []):
        r=_ri.get(L.get(k)) if sx else None
        if not r or not r.get('lk') or not r['mv']: continue
        m0=next((m for m in r['mv'] if m[1]),None)
        if m0 and m0[1]==sx and r['committedTo']!=sx:
            r['committedTo']=sx; r['mv']=[m for m in r['mv'] if m is not m0]; RMV['lookup signing school fixed']+=1
    # a portal entry with no new school, after which he played on and was drafted from the same school, was a withdrawal
    # (Amarius Mims, Georgia 2022): drop it so his path doesn't read "entered the portal" forever.
    for r in pool:
        if not r.get('mv') or not r.get('d'): continue
        out=[];cur=r['committedTo']
        for j,m in enumerate(r['mv']):
            if not m[1]:
                nxt=next((x[1] for x in r['mv'][j+1:] if x[1]),r['d']['collegeTeam'])
                if nxt==cur: RMV['portal withdrawal dropped']+=1; continue
            else: cur=m[1]
            out.append(m)
        r['mv']=out
    print('roster moves',dict(RMV),'players changed',len(RMX))
    json.dump(RMX,open('data/roster_moves_changed.json','w'))
json.dump(dict(M=M,MS={'%d_%d'%(int(g[0]),g[1]):v for g,v in MS.items()},last=LAST,players=[{k:r[k] for k in ('i','name','year','recruitType','stars','rating','position','pg','committedTo','stateProvince','city','tier','pts','exp','full','pae','k','mv','athleteId')}|({'wo':r['wo']} if r.get('wo') else {})|({'lk':1} if r.get('lk') else {})|{'dpos':r['d'].get('position') if r['d'] else None,'draftTeam':r['d']['collegeTeam'] if r['d'] else None,'draftYear':r['d']['year'] if r['d'] else None,'overall':r['d']['overall'] if r['d'] else None,'round':r['d']['round'] if r['d'] else None} for r in pool]),open(_osT.environ.get('POOLOUT','data/pool2.json'),'w'))
print('pool',len(pool),'by class',sorted(collections.Counter(r['year'] for r in pool).items())[:3],'...')
for y in (2002,2005,2008,2018,2020,2021,2022,2023,2024,2025,2026):
    g=[r for r in pool if r['year']==y]; print(y,len(g),'drafted',sum(1 for r in g if r['d']),'pts',sum(r['pts'] for r in g),'exp-to-date',round(sum(r['exp'] for r in g)))
# --- v2.1: compare each class to its own peers (handles COVID-era draft timing); 2024+ too early to score
X=json.load(open(_osT.environ.get('POOLOUT','data/pool2.json'))); SC=range(2002,2024)
cls=collections.defaultdict(lambda:[0,0])
for p in X['players']:
    if p['year'] in SC: cls[p['year']][0]+=p['pts']; cls[p['year']][1]+=p['exp']
F={y:(a/b if b else 1) for y,(a,b) in cls.items()}
for p in X['players']:
    if p['year'] in SC: p['exp']=p['exp']*F[p['year']]; p['pae']=p['pts']-p['exp']
    else: p['exp']=None; p['pae']=None
X['classFactor']={y:round(f,3) for y,f in F.items()}
json.dump(X,open(_osT.environ.get('POOLOUT','data/pool2.json'),'w')); print('class factors',X['classFactor'])
