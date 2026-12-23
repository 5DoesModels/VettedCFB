# Q6: honors bonus. Descriptive on published coaches + regression-to-mean test of the 'worse' penalty (stints starting 2005-2014).
from common2 import *
H=json.load(open('/home/claude/vetted-cfb/engine/data/coach_honors.json'))['coaches']
S=json.load(open('/home/claude/vettedcfb/site/data.json')); SC={c['name']:c for c in S['coaches']}
res={}
hb=[];pts=[];ns=[];base=[];win=[]
for n,c in SC.items():
    if not c['g'].get('all'): continue
    hb.append(c['hon'][0]); pts.append(c['hon'][1]); ns.append(c['ns']); base.append(c['base'])
    win.append(c['g']['win'][1] if c['g'].get('win') else np.nan)
hb=np.array(hb); res['n']=len(hb); res['at_cap_pos']=int((hb>=5).sum()); res['at_cap_neg']=int((hb<=-5).sum()); res['abs_ge3']=int((np.abs(hb)>=3).sum())
res['honor_points_vs_seasons']=rci(pts,ns); res['bonus_vs_win_pct']=rci(list(hb),win); res['bonus_vs_base']=rci(list(hb),base)
# letter changes without honors (published scores)
CUT=[(99,'S'),(96,'A+'),(90,'A'),(85,'A-'),(80,'B+'),(72,'B'),(65,'B-'),(58,'C+'),(45,'C'),(35,'C-'),(27,'D+'),(18,'D'),(10,'D-'),(0,'F')]
L=lambda p:next(l for c,l in CUT if p>=c)
ch=sum(1 for n,c in SC.items() if c['g'].get('all') and L(max(0,min(100,c['base'])))!=c['g']['all'][0])
res['letters_that_depend_on_honors']=ch
# 'worse' penalty vs predecessor's 3-year win pct (regression to the mean)
pen={(n,x[3]) for n,l in H.items() for x in l if x[1]=='worse'}
rec={}
for n,car in CAREER.items():
    for s in car:
        if HC.get((s['school'],s['year']))==n: rec[(s['school'],s['year'])]=(s['wins'] or 0,s['losses'] or 0)
bins=collections.defaultdict(lambda:[0,0])
for n in CO:
    seen=set()
    for (s,y),c in sorted(HC.items(),key=lambda kv:kv[0][1]):
        if c!=n or s in seen: continue
        seen.add(s)
        if not (2005<=y<=2014) or HC.get((s,y-1))==n: continue
        pre=[rec.get((s,yy)) for yy in range(y-3,y)]
        if None in pre: continue
        pw_=sum(a for a,b in pre)/max(1,sum(a+b for a,b in pre))
        b=min(3,int(pw_*4)); bins[b][0]+=1; bins[b][1]+=((n,s) in pen)
res['worse_penalty_rate_by_predecessor_winpct']={['<25%','25-50%','50-75%','75%+'][k]:[v[1],v[0],round(v[1]/v[0],2)] for k,v in sorted(bins.items())}
# w10 is raw wins: 10-win seasons by level, per season (2002-2012)
lv=collections.defaultdict(lambda:[0,0])
for (s,y),(w_,l_) in rec.items():
    if 2002<=y<=2012: k='P' if pw(s,y+1) else 'G'; lv[k][0]+=1; lv[k][1]+=(w_>=10)
res['ten_win_rate_by_level_2002_2012']={k:round(v[1]/v[0],3) for k,v in lv.items()}
json.dump(res,open('out/a6.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
