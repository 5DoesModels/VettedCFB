# Q5/Q9 extras: overall grade's dependence on recruiting; recent-class reliance for current coaches.
from common2 import *
S=json.load(open('/home/claude/vettedcfb/site/data.json')); cs=[c for c in S['coaches'] if c['g'].get('all')]
res={}
rec=[c['g']['rec'][2] if c['g'].get('rec') else np.nan for c in cs]
for k in ('dev','win','lift','port'):
    res[f'r_rec_{k}']=rci(rec,[c['g'][k][1] if c['g'].get(k) else np.nan for c in cs])
res['r_rec_base']=rci(rec,[c['base'] for c in cs])
res['r_rec_overall_with_honors']=rci(rec,[c['raw'] for c in cs])
# no-dev overall letters
nd=[c for c in cs if not c['g'].get('dev')]
res['overall_letters_without_development']=dict(n=len(nd),current=[c['name'] for c in nd if c.get('now')])
res['r_rec_base_nodev']=rci([c['g']['rec'][2] if c['g'].get('rec') else np.nan for c in nd],[c['base'] for c in nd])
# current coaches: share of graded weight from 2019+ classes (timing-curve projected, portal/NIL era)
cur=[c for c in cs if c.get('now')]
sh=[]
for c in cur:
    rs=byc[c['name']]; T=sum(w(r) for r in rs); R=sum(w(r) for r in rs if r['year']>=2019)
    sh.append((c['name'],round(R/T,2),round(T)))
a=np.array([x[1] for x in sh]); res['current_coaches']=len(cur)
res['current_share_2019plus']=dict(median=round(float(np.median(a)),2),over50=int((a>.5).sum()),over75=int((a>.75).sum()),examples=sorted(sh,key=lambda x:-x[1])[:8])
json.dump(res,open('out/a9.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
