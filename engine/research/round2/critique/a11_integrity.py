# Q11: internal-consistency spot-check of 30 random published facts (20 coaches, 10 programs). Pure data-integrity counts.
from common2 import *
import random
S=json.load(open('/home/claude/vettedcfb/site/data.json')); SC={c['name']:c for c in S['coaches']}; SP={p['name']:p for p in S['progs']}
RAW=json.load(open('/home/claude/vetted-cfb/engine/data/coaches.json'))
RC=collections.defaultdict(list)
for c in RAW:
    for s in c['seasons']: RC[f"{c['firstName']} {c['lastName']}"].append(s)
random.seed(1223); cn=random.sample(sorted(SC),20); pn=random.sample(sorted(p for p in SP if SP[p]['npp']),10)
out=[]
def chk(what,ok,detail): out.append(dict(item=what,ok=bool(ok),detail=detail))
for n in cn:
    c=SC[n]; raw=RC[n]
    W=sum(x[3] for x in c['st']); Lo=sum(x[4] for x in c['st'])
    rw=sum(s['wins'] or 0 for s in raw); rl=sum(s['losses'] or 0 for s in raw)
    chk(f'{n}: career W-L {c["w"]}-{c["l"]}', c['w']==W==rw and c['l']==Lo==rl, f'stints {W}-{Lo}; CFBD seasons {rw}-{rl}')
    bad=[]
    for x in c['st']:
        ys=[s['year'] for s in raw if s['school']==x[0]]
        if (min(ys),max(ys))!=(x[1],x[2]) or len(ys)!=x[2]-x[1]+1: bad.append((x[0],x[1],x[2],min(ys),max(ys),len(ys)))
    chk(f'{n}: tenure years', not bad, bad or 'match')
    chk(f'{n}: graded players {c["a"][0]}', c['a'][0]==round(sum(w(r) for r in byc[n])) and c['attr'][0]==c['a'][0], f"byc {round(sum(w(r) for r in byc[n]),1)}, attr {c['attr'][0]}")
    sch_sum=sum(x[1] for x in c['sch'])
    chk(f'{n}: school rows add up', abs(sch_sum-c['a'][0])<=len(c['sch']), f'sum by school {sch_sum} vs {c["a"][0]}')
    if c.get('rf'):
        r3=[s for s in raw if 2023<=s['year']<=2025 and (s['games'] or 0)>0]
        chk(f'{n}: recent form {c["rf"][0]}-{c["rf"][1]}', (c['rf'][0],c['rf'][1])==(sum(s['wins'] for s in r3),sum(s['losses'] for s in r3)), f'CFBD {sum(s["wins"] for s in r3)}-{sum(s["losses"] for s in r3)}')
for n in pn:
    p=SP[n]
    st=p['stars']; tot=sum(v[0] for v in st.values())
    chk(f'{n}: star rows add to {p["a"][0]}', tot==p['a'][0], f'{tot}')
    cs=sum(x[1] for x in p['coaches'])
    chk(f'{n}: coach rows vs program players', abs(cs-p['a'][0])<=max(3,.03*p['a'][0]), f'coach rows {cs} vs {p["a"][0]} (program counts all classes, coach rows only graded coaches)')
    bad=[]
    for x in p['coaches']:
        hy=[y for (s,y),c in HC.items() if s==n and c==x[0]]
        if hy and (min(hy)>x[6]+1 or max(hy)<x[7]-1): bad.append((x[0],x[6],x[7],min(hy),max(hy)))
    chk(f'{n}: coach years on program card', not bad, bad or 'match')
fails=[o for o in out if not o['ok']]
res=dict(checks=len(out),failures=len(fails),fail_list=fails,coaches=cn,programs=pn)
json.dump(res,open('out/a11.json','w'),indent=1,default=str); print(json.dumps(dict(checks=len(out),failures=len(fails),fail_list=fails),indent=1,default=str))
