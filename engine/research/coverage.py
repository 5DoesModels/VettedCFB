"""How complete is our data? (JC Dec. 3, 2026: show coverage by year, to be honest about the data.) Display only.
Per signing class: high school, JUCO and prep signees our source lists per FBS program. Per draft: share of FBS draft picks
tied to a recruit in our data. Usage: coverage.py <engine dir> <site dir>"""
import json, sys, collections
E,S=sys.argv[1],sys.argv[2]
P=json.load(open(E+'/data/pool2.json'))['players']; D=json.load(open(E+'/data/draft.json'))
data=json.load(open(S+'/data.json')); FBS={p['name'] for p in data['progs']}
cls=collections.Counter(p['year'] for p in P if p['committedTo'] in FBS and p['recruitType']=='HighSchool' and not p.get('wo'))
classes=[[y,round(cls[y]/len(FBS),1)] for y in range(2002,2027)]
linked={(p['draftYear'],p['overall']) for p in P if p.get('draftYear') and not p.get('wo')}
dr=collections.defaultdict(lambda:[0,0])
for d in D:
    if d['collegeTeam'] in FBS and d['year']>=2007:
        a=dr[d['year']]; a[0]+=1; a[1]+=(d['year'],d['overall']) in linked
drafts=[[y,a[0],a[1]] for y,a in sorted(dr.items())]
json.dump(dict(classes=classes,drafts=drafts,nprog=len(FBS),typical=21),open(S+'/coverage.json','w'),separators=(',',':'))
print(classes);print(drafts)
