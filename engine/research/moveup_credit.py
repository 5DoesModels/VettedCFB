"""Developed for the Power 4 (JC Dec. 3, 2026; under test, not official).
A Group of Five signee (high school, JUCO or prep) who later transfers to a Power 4 school and plays there counts as a move-up.
'Plays there' = at least one game with a recorded stat for that school (CFBD game box scores); offensive linemen have no box-score
stats in our source, so for them a roster listing at that school is used instead (flagged).
Each move-up is compared with the expected move-up rate for G5 signees of the same recruit type, star level and class.
Credit goes to the signing school and the head coach there in the season before he moved.
Usage: moveup_credit.py <pool2.json> <coaches.json> <raw box dir> <ros dir> <out mu.json>"""
import json, sys, glob, re, unicodedata, collections
POOL, COA, BOX, ROS, OUT = sys.argv[1:6]
def nn(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s); return re.sub(r'[^a-z]','',s)
C=json.load(open(COA)); CONF={}; HC={}
for c in C:
    nm=f"{c['firstName']} {c['lastName']}"
    for s in c['seasons']:
        CONF[(s['school'],s['year'])]=s['conference']
        if s['games'] and ((s['school'],s['year']) not in HC or s['games']>HC[(s['school'],s['year'])][1]): HC[(s['school'],s['year'])]=(nm,s['games'])
def conf(s,y):
    for d in (0,-1,1,-2): 
        if (s,y+d) in CONF: return CONF[(s,y+d)]
def power(s,y):
    cf=conf(s,y)
    if cf is None: return None
    if cf in ('SEC','Big Ten','Big 12','ACC','Pac-10'): return True
    if cf=='Pac-12': return y<=2023
    if cf=='Big East': return y<=2012
    return s=='Notre Dame'
# appearances: (name, team, year) with any recorded stat
APP=set()
for f in glob.glob(BOX+'/gp_20*_*.json'):
    y=int(f.split('gp_')[1][:4])
    if y<2016: continue
    for g in json.load(open(f)):
        for t in g.get('teams',[]):
            for cat in t.get('categories',[]):
                for ty in cat.get('types',[]):
                    for a in ty.get('athletes',[]): APP.add((nn(a.get('name')),t.get('team') or t.get('school'),y))
ROSN=set()
for f in glob.glob(ROS+'/ros_20*.json'):
    y=int(f[-9:-5])
    if y<2016: continue
    for x in json.load(open(f)): ROSN.add((nn(f"{x.get('firstName') or ''} {x.get('lastName') or ''}"),x['team'],y))
P=json.load(open(POOL))['players']
el=[]
for r in P:
    if r['recruitType'] not in ('HighSchool','JUCO','PrepSchool') or not (2016<=r['year']<=2025): continue
    s=r['committedTo']; pw=power(s,r['year'])
    if pw is None or pw or s in ('Army','Navy','Air Force'): continue   # not FBS in our data, a power school, or a service academy (left out of every grade)
    ev=None; n=nn(r['name'])
    for m in r['mv']:
        if m[1] and power(m[1],m[0]):
            yrs=range(m[0],2027)
            if r['pg']=='OL': ok=any((n,m[1],y) in ROSN for y in yrs); how='roster (OL)'
            else: ok=any((n,m[1],y) in APP for y in yrs); how='game stats'
            ev=dict(to=m[1],y=m[0],played=ok,how=how); break
    if ev: coach=HC.get((s,ev['y']-1),HC.get((s,ev['y']),('',0)))[0]
    else: coach=HC.get((s,min(2026,r['year']+2)),HC.get((s,min(2026,r['year']+1)),('',0)))[0]
    el.append(dict(n=r['name'],c=r['year'],s=s,t=r['recruitType'],st=r['stars'] or 0,pg=r['pg'],mu=1 if ev and ev['played'] else 0,ev=ev,mc=coach))
# expected rate by (type, stars, class), shrunk toward (type, stars)
g1=collections.defaultdict(list); g2=collections.defaultdict(list)
for e in el: g1[(e['t']!='HighSchool',e['st'],e['c'])].append(e['mu']); g2[(e['t']!='HighSchool',e['st'])].append(e['mu'])
for e in el:
    a=g1[(e['t']!='HighSchool',e['st'],e['c'])]; b=g2[(e['t']!='HighSchool',e['st'])]; base=sum(b)/len(b); K=50
    e['e']=round((sum(a)+K*base)/(len(a)+K),4)
st=collections.Counter((e['ev'] is not None, e['mu']) for e in el)
print('eligible G5 signees',len(el),'moved to P4',sum(1 for e in el if e['ev']),'counted (played)',sum(e['mu'] for e in el),
      'moved but no game found',sum(1 for e in el if e['ev'] and not e['mu']),'OL via roster',sum(1 for e in el if e['mu'] and e['pg']=='OL'))
json.dump(dict(rule=__doc__.split('Usage')[0].strip(),rows=el),open(OUT,'w'))
