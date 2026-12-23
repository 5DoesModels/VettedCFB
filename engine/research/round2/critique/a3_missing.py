# Q3: draft picks with no recruiting record (walk-ons, unrated, missing coverage). Pure data-integrity counts, draft years 2006-2016.
from common2 import *
DR=json.load(open('/home/claude/vetted-cfb/engine/data/draft.json')); P=D['P']; FBS=D['FBS']
res={}
link=collections.Counter(r['draftTeam'] for r in P if r['draftYear'] and 2006<=r['draftYear']<=2016)
picks=collections.Counter(d['collegeTeam'] for d in DR if 2006<=d['year']<=2016)
lv=lambda s: 'P' if pw(s,2012) else 'G'
agg=collections.defaultdict(lambda:[0,0])
for s in FBS:
    if s in ('Army','Navy','Air Force'): continue
    a=agg[lv(s)]; a[0]+=picks.get(s,0); a[1]+=min(link.get(s,0),picks.get(s,0))
res['linked_share_by_level']={k:dict(picks=v[0],linked=v[1],share=round(v[1]/v[0],3)) for k,v in agg.items()}
# by draft year
by=collections.defaultdict(lambda:[0,0])
lk=collections.Counter((r['draftTeam'],r['draftYear']) for r in P if r['draftYear'])
pk=collections.Counter((d['collegeTeam'],d['year']) for d in DR)
for (s,y),n in pk.items():
    if s in FBS and s not in ('Army','Navy','Air Force'): by[y][0]+=n; by[y][1]+=min(n,lk.get((s,y),0))
res['linked_share_by_draft_year']={y:round(v[1]/v[0],3) for y,v in sorted(by.items()) if 2004<=y<=2026}
# unlinked picks by round (are they mid/late picks?), draft 2006-2016
lkset=collections.Counter((r['draftTeam'],r['draftYear'],r['overall']) for r in P if r['draftYear'])
ur=collections.Counter(); tr=collections.Counter()
for d in DR:
    if 2006<=d['year']<=2016 and d['collegeTeam'] in FBS:
        tr[d['round']]+=1
        if not lkset.get((d['collegeTeam'],d['year'],d['overall'])): ur[d['round']]+=1
res['unlinked_by_round']={k:[ur[k],tr[k],round(ur[k]/tr[k],2)] for k in sorted(tr)}
# program-level: unlinked share vs published program development (per player), FBS programs with 15+ picks
S=json.load(open('/home/claude/vettedcfb/site/data.json')); PG={p['name']:p for p in S['progs']}
x=[];y=[];z=[]
for s in FBS:
    if picks.get(s,0)>=15 and s in PG and PG[s].get('dpp') is not None:
        x.append(1-min(link.get(s,0),picks[s])/picks[s]); y.append(PG[s]['dpp']); z.append(lv(s))
res['program_unlinked_vs_dpp']=rci(x,y)
xs=np.array(x); zz=np.array(z)
res['program_unlinked_mean_by_level']={k:round(float(xs[zz==k].mean()),3) for k in ('P','G')}
# signees listed per FBS team per class, by level
cnt=collections.Counter((r['committedTo'],r['year']) for r in P if r['committedTo'] in FBS)
for k in ('P','G'):
    for yy in ((2002,2006),(2007,2012),(2016,2020)):
        v=[n for (s,y),n in cnt.items() if yy[0]<=y<=yy[1] and lv(s)==k]
        res.setdefault('signees_per_team',{})[f'{k} {yy[0]}-{yy[1]}']=round(float(np.mean(v)),1)
# stars of listed signees by period (are early-era lists skewed to higher-rated recruits?)
for yy in ((2002,2006),(2007,2012),(2016,2020)):
    v=[r['stars'] or 0 for r in P if yy[0]<=r['year']<=yy[1] and r['committedTo'] in FBS and not pw(r['committedTo'],r['year']+1)]
    c=collections.Counter(v); T=sum(c.values())
    res.setdefault('G5_star_mix',{})[f'{yy[0]}-{yy[1]}']={k:round(c[k]/T,3) for k in sorted(c)}
json.dump(res,open('out/a3.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
