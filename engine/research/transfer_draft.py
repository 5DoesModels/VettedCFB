"""Does transferring cost you the draft? (JC Dec. 3, 2026). High school signees, 2010-2021 classes (every one had 5+ years to be drafted
by the 2026 draft). Transfer = a move to another school in our transfer records (portal and team rosters). Comparable players: same
star level, rating band, position group, class and level of first school (power conference or not), who never transferred.
Usage: transfer_draft.py <pool2.json> <coaches.json> <out.json>"""
import json, sys, collections, math, random
P=json.load(open(sys.argv[1]))['players']; C=json.load(open(sys.argv[2])); OUT=sys.argv[3]
CONF={}
for c in C:
    for s in c['seasons']: CONF[(s['school'],s['year'])]=s['conference']
def power(s,y):
    cf=next((CONF[(s,y+d)] for d in (0,1,-1,2) if (s,y+d) in CONF),None)
    if cf is None: return None
    if cf in ('SEC','Big Ten','Big 12','ACC','Pac-10'): return True
    if cf=='Pac-12': return y<=2023
    if cf=='Big East': return y<=2012
    return s=='Notre Dame'
S=[]
for p in P:
    if p['recruitType']!='HighSchool' or not (2010<=p['year']<=2021) or not p['stars']: continue
    pw=power(p['committedTo'],p['year'])
    if pw is None: continue
    mv=[m for m in p['mv'] if m[1]]
    t=None
    if mv:
        m=mv[0]; y=m[0]-p['year']; pw2=power(m[1],m[0])
        t=dict(when='after 1 year or less' if y<=1 else 'after 2 years' if y==2 else 'after 3+ years',
               dir='lateral' if pw2==pw or pw2 is None else ('up' if pw2 else 'down'),n=len(mv))
    rb=min(9,int(((p['rating'] or .7)-.70)*30)) if p['stars']<5 else 9
    S.append(dict(cell=(p['stars'],rb,p['pg'],p['year'],pw),st=p['stars'],pw=pw,cls=p['year'],t=t,d=1 if p['draftTeam'] else 0,
                  pk=p.get('overall'),yrs=(p['draftYear']-p['year']) if p['draftTeam'] else None,r1=1 if p['draftTeam'] and p.get('round')==1 else 0))
# expected rate for each transferred player from never-transferred players in the same cell (fallback: drop rating band, then class)
def keyf(c,lvl): return c if lvl==0 else (c[0],c[2],c[3],c[4]) if lvl==1 else (c[0],c[2],c[4])
NT=[collections.defaultdict(lambda:[0,0]) for _ in range(3)]
for s in S:
    if not s['t']:
        for l in range(3): a=NT[l][keyf(s['cell'],l)]; a[0]+=1; a[1]+=s['d']
def exp(s):
    for l in range(3):
        a=NT[l].get(keyf(s['cell'],l))
        if a and a[0]>=10: return a[1]/a[0]
    return None
for s in S:
    if s['t']: s['e']=exp(s)
def ci(k,n):  # Wilson 95%
    if not n: return [None,None]
    p=k/n; z=1.96; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return [round(100*(c-h),1),round(100*(c+h),1)]
def grp(f):
    T=[s for s in S if s['t'] and f(s) and s.get('e') is not None]; N=[s for s in S if not s['t'] and f(s)]
    k=sum(s['d'] for s in T); e=sum(s['e'] for s in T)
    # bootstrap 95% range for actual - expected (points)
    random.seed(7); bs=[]
    for _ in range(400):
        smp=[random.choice(T) for _ in T]; bs.append(100*(sum(x['d'] for x in smp)-sum(x['e'] for x in smp))/max(1,len(smp)))
    bs.sort()
    return dict(nt=len(T),kt=k,rt=round(100*k/len(T),1) if T else None,et=round(100*e/len(T),1) if T else None,gap=round(100*(k-e)/len(T),1) if T else None,
                gci=[round(bs[10],1),round(bs[389],1)] if T else None,nn=len(N),rn=round(100*sum(s['d'] for s in N)/len(N),1) if N else None,ci_t=ci(k,len(T)))
R=dict(n=len(S),nt=sum(1 for s in S if s['t']))
R['stars']=[[st,grp(lambda s,st=st:s['st']==st)] for st in (5,4,3,2)]
R['all']=grp(lambda s:True)
R['when']=[[w,grp(lambda s,w=w:s['t'] is None or s['t']['when']==w)] for w in ('after 1 year or less','after 2 years','after 3+ years')]
R['dir']=[[d,grp(lambda s,d=d:s['t'] is None or s['t']['dir']==d)] for d in ('up','lateral','down')]
R['era']=[[lab,grp(lambda s,a=a,b=b:a<=s['cls']<=b)] for lab,a,b in (('2010-2015 classes',2010,2015),('2016-2021 classes',2016,2021))]
R['multi']=grp(lambda s:s['t'] is None or s['t']['n']>=2)
R['start']=[[lab,grp(lambda s,v=v:s['pw']==v)] for lab,v in (('Started at a power school',True),('Started at a Group of Five school',False))]
# drafted only: average pick, all vs years in college
D=[s for s in S if s['d'] and s['pk']]
def pick(f):
    a=[s['pk'] for s in D if s['t'] and f(s)]; b=[s['pk'] for s in D if not s['t'] and f(s)]
    return dict(nt=len(a),pt=round(sum(a)/len(a),1) if a else None,nn=len(b),pn=round(sum(b)/len(b),1) if b else None)
R['picks']=[['All drafted players',pick(lambda s:True)],['Drafted 3 years after signing',pick(lambda s:s['yrs']<=3)],['Drafted 4+ years after signing',pick(lambda s:s['yrs']>=4)]]
R['note']=__doc__.split('Usage')[0].strip()
json.dump(R,open(OUT,'w'),indent=0)
print(R['n'],R['nt']);print('all',R['all']);[print(x) for x in R['stars']+R['when']+R['dir']+R['era']+R['start']];print('multi',R['multi']);[print(x) for x in R['picks']]
