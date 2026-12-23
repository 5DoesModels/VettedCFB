# Q10: uncertainty of published coach letters. Bootstrap over players (development), seasons (winning) and classes
# (recruiting, lift) within each coach; transfers and honors held fixed. Describes the PUBLISHED letters, so it uses all
# graded classes (deviation from the development-classes rule, noted in REPORT.md). Seed fixed.
from common2 import *
ct=D['ct']; by=collections.defaultdict(list)
for (s,y),v in ct.items(): by[y].append(v)
def pct(vals,v,hi=True):
    if v is None or not vals: return None
    b=sum(1 for x in vals if (x<v if hi else x>v)); e=sum(1 for x in vals if x==v); return 100*(b+.5*e)/len(vals)
def tp(s,y): return pct(by[y],ct.get((s,y),0))
CUT=[(99,'S'),(96,'A+'),(90,'A'),(85,'A-'),(80,'B+'),(72,'B'),(65,'B-'),(58,'C+'),(45,'C'),(35,'C-'),(27,'D+'),(18,'D'),(10,'D-'),(0,'F')]
ORD=[l for _,l in CUT]
L=lambda p:next(l for c,l in CUT if p>=c)
names=[n for n in CO]
# per-coach resampling units
units={}
for n in names:
    c=CO[n]; rs=[r for r in byc[n] if r['exp'] is not None]
    grp=collections.defaultdict(list)
    for r in rs: grp[r['_o'] or (r['name'],r['year'],r['committedTo'])].append(r)
    pl=[(sum(x['pts']-aexp(x) for x in g),sum(w(x) for x in g)) for g in grp.values()]
    se=[(s['srs'],s['games']) for s in CAREER.get(n,[]) if 2002<=s['year']<=2025 and s['games'] and s.get('srs') is not None]
    cl=[]
    for k in c['cls']:
        mine={(kk[0],kk[1]) for kk in c['cls']}
        oth=[tp(s_,y) for (s_,y) in ct if s_==k[1] and (y,k[1]) not in mine]
        cl.append((k[3], (k[3]-np.mean(oth)) if len(oth)>=3 else None))
    units[n]=dict(pl=np.array(pl) if pl else np.zeros((0,2)),se=np.array(se) if se else np.zeros((0,2)),cl=cl,ns=c['ns'],port=(c['pl'][3]/c['pl'][4] if c.get('pl') and c['pl'][2]>=10 and c['pl'][4]>=8 else None),hb=c['hon'][0])
W=dict(dev=.45,rec=.075,lift=.15,win=.25,port=.075)
def comps(n,rng=None):
    u=units[n]; o={}
    pl=u['pl']; se=u['se']; cl=u['cl']
    if rng is not None:
        if len(pl): pl=pl[rng.integers(0,len(pl),len(pl))]
        if len(se): se=se[rng.integers(0,len(se),len(se))]
        if len(cl): cl=[cl[i] for i in rng.integers(0,len(cl),len(cl))]
    o['dev']=(pl[:,0].sum()/(pl[:,1].sum()+DEVK)) if u['ns']>=4 and len(pl) else None
    o['win']=(np.sum(se[:,0]*se[:,1])/se[:,1].sum()) if len(se) and se[:,1].sum()>=24 else None
    o['rec']=np.mean([a for a,b in cl]) if len(cl)>=2 else None
    d=[b for a,b in cl if b is not None]; o['lift']=np.mean(d) if len(cl)>=2 and d else None
    o['port']=u['port']; return o
def score(C):
    pools={k:[C[n][k] for n in names if C[n][k] is not None] for k in W}
    out={}
    for n in names:
        ps=ws=0
        for k,wt in W.items():
            v=C[n][k]
            if v is None: continue
            p=pct(pools[k],v); ps+=p*wt; ws+=wt
        out[n]=max(0,min(100,ps/ws+units[n]['hb'])) if ws>=.45 else None
    return out
base=score({n:comps(n) for n in names})
pub={n:CO[n]['g']['all'][0] if CO[n]['g'].get('all') else None for n in names}
mis=[(n,pub[n],L(base[n])) for n in names if base[n] is not None and L(base[n])!=pub[n]]
print('reproduction mismatches',len(mis),mis[:5])
rng=np.random.default_rng(20261223); B=400
S=collections.defaultdict(list)
for b in range(B):
    sc=score({n:comps(n,rng) for n in names})
    for n in names:
        if sc[n] is not None: S[n].append(sc[n])
res={}
diff=[];steps2=[];inband=0;lo_hi={}; tot=0; ranks=[]
for n in names:
    if base[n] is None or not S[n]: continue
    tot+=1; a=np.array(S[n]); li=ORD.index(L(base[n]))
    lets=[ORD.index(L(x)) for x in a]
    diff.append(np.mean([l!=li for l in lets])); steps2.append(np.mean([abs(l-li)>=2 for l in lets]))
    lo,hi=np.percentile(a,[2.5,97.5]); lo_hi[n]=(round(lo,1),round(hi,1),L(base[n]))
    if L(lo)==L(hi): inband+=1
    ranks.append((n,L(base[n]),L(lo),L(hi)))
res['coaches']=tot
res['mean_prob_letter_differs']=round(float(np.mean(diff)),3)
res['median_prob_letter_differs']=round(float(np.median(diff)),3)
res['mean_prob_two_plus_steps']=round(float(np.mean(steps2)),3)
res['letters_whose_95pct_interval_stays_in_band']=inband
res['median_interval_width_points']=round(float(np.median([v[1]-v[0] for v in lo_hi.values()])),1)
res['median_letters_spanned']=float(np.median([ORD.index(r[2])-ORD.index(r[3])+1 for r in ranks]))
# by letter
byl=collections.defaultdict(list)
for (n,l,lo,hi),d in zip(ranks,diff): byl[l].append(d)
res['prob_differs_by_letter']={l:[round(float(np.mean(v)),2),len(v)] for l,v in sorted(byl.items(),key=lambda kv:ORD.index(kv[0]))}
# named examples (current coaches)
ex=['Kirby Smart','Ryan Day','Kalen DeBoer','Mario Cristobal','Kalani Sitake','Lance Leipold','Kenny Dillingham','Greg Schiano','Billy Napier','Mike Elko']
res['examples']={n:lo_hi.get(n) for n in ex if n in lo_hi}
# adjacent distinguishability: pairs of coaches with neighbouring letters whose bootstrap scores overlap
json.dump(dict(res=res,intervals=lo_hi),open('out/a10.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
