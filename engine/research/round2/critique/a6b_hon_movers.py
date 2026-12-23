# Q6b: do honors at school 1 predict school-2 winning beyond school-1 winning? Stints starting 2003-2014, seasons <=2018.
from common2 import *
import statsmodels.api as sm
H=json.load(open('/home/claude/vetted-cfb/engine/data/coach_honors.json'))['coaches']
SRS={}
for n,car in CAREER.items():
    for s in car:
        if s.get('srs') is not None and (s['games'] or 0)>0 and HC.get((s['school'],s['year']))==n: SRS[(s['school'],s['year'])]=(s['srs'],s['games'])
X=[];Y=[]
for n in CO:
    st=collections.OrderedDict()
    for (s,y),c in sorted(HC.items(),key=lambda kv:kv[0][1]):
        if c==n and (s,y) in SRS and y<=2018: st.setdefault(s,[]).append(y)
    ks=list(st)
    for i in range(len(ks)-1):
        s1,s2=ks[i],ks[i+1]
        if not (2003<=st[s1][0]<=2014) or len(st[s1])<2 or len(st[s2])<2: continue
        w1=np.average([SRS[(s1,y)][0] for y in st[s1]],weights=[SRS[(s1,y)][1] for y in st[s1]])
        w2=np.average([SRS[(s2,y)][0] for y in st[s2]],weights=[SRS[(s2,y)][1] for y in st[s2]])
        hp=sum(x[4] for x in H.get(n,[]) if x[3]==s1 and x[0] in st[s1])/len(st[s1])
        X.append((w1,hp)); Y.append(w2)
X=np.array(X); m=sm.OLS(np.array(Y),sm.add_constant(X)).fit()
res=dict(n=len(Y),coef_srs1=[round(m.params[1],2),[round(q,2) for q in m.conf_int()[1]]],coef_honors_per_season=[round(m.params[2],2),[round(q,2) for q in m.conf_int()[2]]],r_honors_srs2=rci(list(X[:,1]),Y))
print(res); json.dump(res,open('out/a6b.json','w'),indent=1,default=str)
