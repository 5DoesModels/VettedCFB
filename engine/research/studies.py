"""Research studies for the library (JC Dec. 9, 2026): best development classes, position switches, five-star hit rates.
Usage: studies.py <engine dir> <site dir>  -> site/studies.json"""
import json, sys, collections
E,S=sys.argv[1],sys.argv[2]
P=json.load(open(E+'/data/pool2.json'))['players']; D=json.load(open(E+'/data/draft.json'))
data=json.load(open(S+'/data.json'))
DI={(d['year'],d['overall']):d for d in D}
# 1. best development classes: finished classes 2002-2019, 10+ graded players
rows=[]
for p in data['progs']:
    for y,v in zip(p['fy'],p['py']):
        if y<=2019 and v[0]>=10: rows.append([p['name'],y,v[0],v[1],v[2],v[3],round(v[4],1)])
rows.sort(key=lambda r:-(r[5]-r[6]))
best=rows[:50]; worst=sorted(rows,key=lambda r:r[5]-r[6])[:15]
# 2. position switches: HS signees linked to a pick, recruiting group != draft group
DP={'Quarterback':'QB','Running Back':'RB','Fullback':'RB','Wide Receiver':'WR','Tight End':'TE','Offensive Tackle':'OL','Offensive Guard':'OL','Center':'OL','Offensive Line':'OL','Defensive Tackle':'DL','Defensive End':'EDGE','Defensive Edge':'EDGE','Outside Linebacker':'LB','Inside Linebacker':'LB','Linebacker':'LB','Cornerback':'DB','Safety':'DB','Defensive Back':'DB'}
NEAR={frozenset(x) for x in (('DL','EDGE'),('EDGE','LB'))}
sw=[]
for p in P:
    if not p.get('draftYear') or p['recruitType']!='HighSchool': continue
    d=DI.get((p['draftYear'],p['overall']))
    if not d: continue
    a=p['pg'];b=DP.get(d['position'])
    if not b or a==b or a=='ATH' or frozenset((a,b)) in NEAR: continue
    sw.append([p['name'],p['year'],p['stars'],p['position'],a,d['position'],b,p['draftYear'],p['overall'],p['round'],p['draftTeam'] or p['committedTo']])
sw.sort(key=lambda r:(r[7],r[8]))
pairs=collections.Counter((r[4],r[6]) for r in sw).most_common()
# 3. five-stars by position, HS, classes 2002-2020
c=collections.defaultdict(lambda:[0,0,0])
for p in P:
    if p['recruitType']=='HighSchool' and p['stars']==5 and 2002<=p['year']<=2020 and p['pg']!='ATH':
        x=c[p['pg']];x[0]+=1;x[1]+=bool(p.get('draftYear'));x[2]+=bool(p.get('round')==1)
five=sorted([[k]+v for k,v in c.items()],key=lambda r:-r[2]/r[1])
tot=[sum(r[i] for r in five) for i in (1,2,3)]
json.dump(dict(best=best,worst=worst,sw=sw,pairs=[[a,b,n] for (a,b),n in pairs],five=five,fivetot=tot),open(S+'/studies.json','w'),separators=(',',':'))
print(len(best),len(sw),tot,best[0])
