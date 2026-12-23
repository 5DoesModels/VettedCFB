# Q8: program grades. Pure descriptive counts on published data.
from common2 import *
S=json.load(open('/home/claude/vettedcfb/site/data.json')); ps=[p for p in S['progs'] if p['npp']]
FB=json.load(open('/home/claude/vettedcfb/engine/season/cfbd_2026/fbs_teams_2026.json'))
names={p['name'] for p in S['progs']}
res={}
res['fbs_2026_without_program_grade']=sorted(x['school'] for x in FB if x['school'] not in names or not next((p for p in S['progs'] if p['name']==x['school']),{}).get('npp'))
cs=[];lv=[];pc=[]
CUT=[(99,'S'),(96,'A+'),(90,'A'),(85,'A-'),(80,'B+'),(72,'B'),(65,'B-'),(58,'C+'),(45,'C'),(35,'C-'),(27,'D+'),(18,'D'),(10,'D-'),(0,'F')]
vals=[p['dpp'] for p in ps]
for p in ps:
    tot=sum(c[1] for c in p['coaches']); cur=sum(c[1] for c in p['coaches'] if c[0]==p.get('cur'))
    cs.append(cur/tot if tot else 0)
    l=pw(p['name'],2026); lv.append(l); pc.append(100*sum(1 for v in vals if v<p['dpp'])/len(vals))
cs=np.array(cs); lv=np.array(lv); pc=np.array(pc)
res['share_of_program_credit_belonging_to_current_coach']=dict(median=round(float(np.median(cs)),2),under25=int((cs<.25).sum()),zero=int((cs==0).sum()),n=len(cs))
res['program_percentile_by_level']=dict(P=round(float(pc[lv].mean()),1),G=round(float(pc[~lv].mean()),1),nP=int(lv.sum()),nG=int((~lv).sum()))
res['G5_programs_in_bottom_quarter']=[int(((pc<25)&~lv).sum()),int((pc<25).sum())]
# program letter uncertainty: bootstrap over players (rows of byp not in dump; approximate with coach rows credited to the school)
rows=collections.defaultdict(list)
for n,rs in byc.items():
    for r in rs:
        if r['exp'] is not None: rows[cred(r)].append((r['pts']-r['exp'],w(r),r['year']))
fy={p['name']:set(p['fy']) for p in ps}
rng=np.random.default_rng(7); B=300; boot={}
arr={k:np.array([(a,b) for a,b,y in v if y in fy.get(k,())]) for k,v in rows.items() if k in fy}
pts={k:(v[:,0].sum()/v[:,1].sum()) for k,v in arr.items() if len(v)}
print('approx vs published dpp r', pearson([pts[p['name']] for p in ps if p['name'] in pts],[p['dpp'] for p in ps if p['name'] in pts]))
keys=list(pts); same=collections.Counter()
L=lambda q:next(l for c,l in CUT if q>=c)
for b in range(B):
    v={k:(lambda x:x[:,0].sum()/x[:,1].sum())(arr[k][rng.integers(0,len(arr[k]),len(arr[k]))]) for k in keys}
    vv=list(v.values())
    for k in keys:
        q=100*(sum(1 for x in vv if x<v[k])+.5)/len(vv); same[k]+=(L(q)==next(p['g'] for p in ps if p['name']==k))
res['program_prob_letter_differs_mean']=round(1-np.mean([same[k]/B for k in keys]),2)
json.dump(res,open('out/a8.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
