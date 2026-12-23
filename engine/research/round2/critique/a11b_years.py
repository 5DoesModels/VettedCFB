# Q11b: program card "Seasons" column vs actual head-coach seasons; non-contiguous stints merged into one span.
from common2 import *
S=json.load(open('/home/claude/vettedcfb/site/data.json'))
tot=bad=0; ex=[]
for p in S['progs']:
    for x in p['coaches']:
        hy=sorted(y for (s,y),c in HC.items() if s==p['name'] and c==x[0] and y<=2026)
        if not hy: continue
        tot+=1
        if (x[6],x[7])!=(hy[0],hy[-1]):
            bad+=1
            if len(ex)<8 and abs(x[6]-hy[0])+abs(x[7]-hy[-1])>=3: ex.append((p['name'],x[0],f"shown {x[6]}-{x[7]}",f"actual {hy[0]}-{hy[-1]}"))
gap=[]
for c in S['coaches']+S.get('pcoaches',[]):
    for x in c['st']:
        ys=sorted({s['year'] for s in CAREER.get(c['name'],[]) if s['school']==x[0]})
        if ys and len(ys)!=ys[-1]-ys[0]+1: gap.append((c['name'],x[0],f"{x[1]}-{x[2]}",len(ys)))
res=dict(program_coach_rows=tot,seasons_shown_wrong=bad,examples=ex,merged_noncontiguous_stints=gap)
print(json.dumps(res,indent=1)); json.dump(res,open('out/a11b.json','w'),indent=1)
