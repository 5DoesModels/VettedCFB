# Q5b: which winning measure follows a coach to his next school? Stints starting 2003-2014 (seasons through 2018).
from common2 import *
SRS={}
for n,car in CAREER.items():
    for s in car:
        if s.get('srs') is not None and (s['games'] or 0)>0 and HC.get((s['school'],s['year']))==n: SRS[(s['school'],s['year'])]=(s['srs'],s['games'])
def stints(n):
    out=collections.OrderedDict()
    for (s,y),c in sorted(HC.items(),key=lambda kv:kv[0][1]):
        if c==n and (s,y) in SRS and y<=2018: out.setdefault(s,[]).append(y)
    return out
def meas(sch,ys,kind):
    F=ys[0]
    if kind=='raw': use=ys
    elif kind=='skip1': use=[y for y in ys if y>F]
    elif kind=='w12half': use=ys
    if kind=='impr':
        base=[SRS[(sch,y)][0] for y in range(F-3,F) if (sch,y) in SRS]
        if len(base)<2: return None
        b=np.mean(base); g=sum(SRS[(sch,y)][1] for y in ys); return sum((SRS[(sch,y)][0]-b)*SRS[(sch,y)][1] for y in ys)/g
    if not use: return None
    wt=lambda y:(0.5 if kind=='w12half' and y-F<=1 else 1)*SRS[(sch,y)][1]
    return sum(SRS[(sch,y)][0]*wt(y) for y in use)/sum(wt(y) for y in use)
res={}
for kind in ('raw','skip1','w12half','impr'):
    a=[];b=[]
    for n in CO:
        st=stints(n); ks=list(st)
        for i in range(len(ks)-1):
            s1,s2=ks[i],ks[i+1]
            if not (2003<=st[s1][0]<=2014 and 2003<=st[s2][0]<=2014+4): continue
            if len(st[s1])<2 or len(st[s2])<2: continue
            x=meas(s1,st[s1],kind); y=meas(s2,st[s2],kind)
            if x is not None and y is not None: a.append(x); b.append(y)
    res[kind]=rci(a,b)
print(res); json.dump(res,open('out/a5b.json','w'),indent=1,default=str)
