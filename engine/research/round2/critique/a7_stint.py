# Q7: school-level (stint) grades use raw win %, the overall grade uses schedule-adjusted SRS. How many school letters move?
from common2 import *
CUT=[(99,'S'),(96,'A+'),(90,'A'),(85,'A-'),(80,'B+'),(72,'B'),(65,'B-'),(58,'C+'),(45,'C'),(35,'C-'),(27,'D+'),(18,'D'),(10,'D-'),(0,'F')]
L=lambda q:next(l for c,l in CUT if q>=c)
def pct(vals,v): return 100*(sum(1 for x in vals if x<v)+.5*sum(1 for x in vals if x==v))/len(vals)
STW={'dev':.45,'win':.25,'rec':.075,'lift':.15}
ent=[]
for n,c in CO.items():
    for s_ in c['st']:
        sch=s_[0]; g=c.get('stg',{}).get(sch)
        if not g: continue
        se=[(x['srs'],x['games']) for x in CAREER.get(n,[]) if x['school']==sch and 2002<=x['year']<=2025 and x['games'] and x.get('srs') is not None and s_[1]<=x['year']<=s_[2]]
        gg=sum(b for a,b in se); srs=sum(a*b for a,b in se)/gg if gg>=24 else None
        ent.append(dict(n=n,sch=sch,g=g,srs=srs,wp=g[2].get('win',[None,None,None])[2]))
sv=[e['srs'] for e in ent if e['srs'] is not None]
mv=0;tot=0;ex=[]
print('r(win%,SRS) stints', pearson([e['wp'] for e in ent if e['wp'] is not None and e['srs'] is not None],[e['srs'] for e in ent if e['wp'] is not None and e['srs'] is not None]))
for e in ent:
    g=e['g']
    if not g[0]: continue
    tot+=1; parts=dict(g[2])
    if 'win' in parts and e['srs'] is not None: parts['win']=[None,pct(sv,e['srs']),None]
    ps=sum(parts[k][1]*w_ for k,w_ in STW.items() if k in parts); ws=sum(w_ for k,w_ in STW.items() if k in parts)
    nl=L(ps/ws)
    if nl!=g[0]: mv+=1; ex.append((e['n'],e['sch'],g[0],nl))
res=dict(school_letters=tot,would_change=mv,examples=ex[:12])
print(res); json.dump(res,open('out/a7.json','w'),indent=1,default=str)
