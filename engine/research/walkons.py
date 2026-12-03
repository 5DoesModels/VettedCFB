"""Walk-ons and other players not in recruiting data (JC Dec. 3, 2026: "if you don't have a rank, what's a good place to go?").
From CFBD team rosters 2009-2026: players with no recruiting record (no recruit ID on the roster, no match to our recruit pool),
first on a roster 2010-2026 (2009 is the first roster year, so players already there can't be told apart from upperclassmen).
Draft picks matched by CFBD athlete ID. Display only: these players are never part of any official grade.
Usage: walkons.py <engine dir> <site dir>"""
import json, sys, collections, sys as _s
def tier(d):  # Vetted draft points v2 (same as model2.tier)
    if d is None: return 'Undrafted',0
    o,r=d['overall'],d['round']
    if o<=10: return '',100
    if o<=22: return '',90
    return '',{1:80,2:50,3:30,4:20,5:12,6:8}.get(r,5)
E,SITE=sys.argv[1],sys.argv[2]
P=json.load(open(E+'/data/pool2.json'))['players']
known={str(p['athleteId']) for p in P if p.get('athleteId')}
# also every roster ID the foundation linked to a recruit, and any name that matches a recruit (any recruit type) within a year of his class
for v in json.load(open('/home/claude/foundation/link_recruit_roster.json')).values():
    for x in v: known.add(str(x[2]))
import re
nz=lambda s:re.sub(r'[^a-z]','',re.sub(r'\b(jr|sr|ii|iii|iv)\b','',(s or '').lower()))
RN=collections.defaultdict(set)
for x in json.load(open(E+'/data/recruits.json')): RN[nz(x['name'])].add(x['year'])
DR={}
for d in json.load(open(E+'/data/draft.json')):
    if d.get('collegeAthleteId'): DR[str(d['collegeAthleteId'])]=d
MAP={'QB':'QB','RB':'RB','FB':'RB','WR':'WR','TE':'TE','OL':'OL','OT':'OL','G':'OL','C':'OL','DL':'DL','DT':'DL','NT':'DL','DE':'EDGE','EDGE':'EDGE',
     'LB':'LB','OLB':'LB','ILB':'LB','DB':'DB','CB':'DB','S':'DB','ATH':'ATH'}
S=collections.defaultdict(list); info={}; rec=set()
for y in range(2009,2027):
    for r in json.load(open(f'/root/cfbd_pull/ros_{y}.json')):
        i=str(r['id']); S[i].append((y,r['team']))
        if r.get('recruitIds'): rec.add(i)
        info[i]=r if i not in info else info[i]
        if r.get('position') in MAP: info[i]['_pos']=MAP[r['position']]
coaches=json.load(open(E+'/data/coaches.json')); HC={}
for c in coaches:
    for s in c['seasons']:
        k=(s['school'],s['year'])
        if k not in HC or s['games']>HC[k][1]: HC[k]=(f"{c['firstName']} {c['lastName']}",s['games'])
HC={k:v[0] for k,v in HC.items()}
data=json.load(open(SITE+'/data.json')); CI={c:i for i,c in enumerate(data['cn'])}
out=collections.defaultdict(list); n=0
for i,ss in S.items():
    if i in rec or i in known: continue
    ss=sorted(set(ss)); first=ss[0][0]
    if first<2010: continue
    r0=info[i]
    if any(abs(first-y)<=2 for y in RN.get(nz(f"{r0['firstName']} {r0['lastName']}"),())): continue
    r=info[i]; g=r.get('_pos')
    if not g: continue
    teams=[]; [teams.append(t) for _,t in ss if not teams or teams[-1]!=t]
    last=teams[-1]; d=DR.get(i)
    if d and d['year']<first: d=None
    pts=tier(d)[1]
    yrs_last=[y for y,t in ss if t==last]; cy=min(yrs_last)+1 if len(yrs_last)>1 else min(yrs_last)
    coach=HC.get((last,cy)) or HC.get((last,min(yrs_last)))
    still=ss[-1][0]==2026
    mv=[[y,t] for k,(y,t) in enumerate(ss) if k and t!=ss[k-1][1]]
    nm=f"{r['firstName']} {r['lastName']}".strip()
    out[g].append([nm,first,-1,0,r.get('homeState') or '',r.get('homeCity') or '',teams[0],last,pts,None,d['overall'] if d else None,d['year'] if d else None,d['round'] if d else None,mv,CI.get(coach,-1),1 if still and not d else 0,None])
    n+=1
# expected = walk-on draft points per player at his position, finished careers (first roster season 2010-2020)
for g,rows in out.items():
    fin=[r for r in rows if r[1]<=2020]; e=sum(r[8] for r in fin)/max(1,len(fin))
    for r in rows:
        if r[1]<=2020: r[9]=round(e,3)
    print(g,len(rows),'finished',len(fin),'drafted',sum(1 for r in fin if r[10]),'exp/player',round(e,3))
json.dump(out,open(SITE+'/f/WO.json','w'),separators=(',',':'))
print('total',n,'drafted',sum(1 for g in out.values() for r in g if r[10]))
