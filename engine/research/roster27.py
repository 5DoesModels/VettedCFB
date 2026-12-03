# v1.52 (JC Dec. 2: "ship it all"): 2027 Roster Center data. Counts only, no grades.
# Inputs: CFBD 2027 recruits (commitments), flips_2027.json, CFBD 2026 team rosters, CFBD transfer portal (2026 season).
import json, sys, collections
E, OUT = sys.argv[1], sys.argv[2]
POS={'PRO':'QB','DUAL':'QB','QB':'QB','RB':'RB','APB':'RB','FB':'RB','WR':'WR','TE':'TE','OT':'OL','OG':'OL','OC':'OL','IOL':'OL','OL':'OL','C':'OL','G':'OL','DT':'DL','DL':'DL','NT':'DL','SDE':'EDGE','WDE':'EDGE','EDGE':'EDGE','DE':'EDGE',
     'ILB':'LB','OLB':'LB','LB':'LB','CB':'DB','S':'DB','DB':'DB','ATH':'ATH','K':'ST','P':'ST','LS':'ST','PK':'ST'}
FBS=json.load(open(E+'/season/cfbd_2026/fbs_teams_2026.json')); CONF={t['school']:t['conference'] for t in FBS}
FL={f['name']:f for f in json.load(open(E+'/flips_2027.json'))['flips']}
R27=json.load(open('/root/cfbd_pull/r2027.json')); ROS=json.load(open('/root/cfbd_pull/ros_2026.json'))
P=json.load(open(sys.argv[3]))   # portal.json
T={s:dict(conf=CONF[s],commits=[],ros=collections.Counter(),tin=[],tout=[]) for s in CONF}
for x in R27:
    s=x.get('committedTo'); f=FL.get(x['name'])
    if f and s==f['from']: s=f['to']
    if s in T: T[s]['commits'].append([x['name'],POS.get(x.get('position'),'ATH'),x.get('stars') or 0,round(x.get('rating') or 0,4),x.get('stateProvince') or ''])
for x in ROS:
    if x['team'] in T: T[x['team']]['ros'][POS.get(x.get('position'),'ATH')]+=1
for p in P:
    if p['season']!=2026: continue
    g=POS.get(p.get('position'),'ATH'); row=[f"{p['firstName']} {p['lastName']}",g,p.get('stars') or 0,p.get('rating') or 0]
    if p.get('destination') in T: T[p['destination']]['tin'].append(row+[p['origin']])
    if p.get('origin') in T: T[p['origin']]['tout'].append(row+[p.get('destination') or ''])
out={}
for s,t in T.items():
    c=sorted(t['commits'],key=lambda r:-r[3]); rs=[r[3] for r in c if r[3]]
    out[s]=dict(conf=t['conf'],c=c,n=len(c),s5=sum(r[2]==5 for r in c),s4=sum(r[2]==4 for r in c),s3=sum(r[2]==3 for r in c),avg=round(sum(rs)/len(rs),4) if rs else None,
                pts=round(sum(sorted(rs,reverse=True)[:25]),2),ros=dict(t['ros']),rn=sum(t['ros'].values()),tin=sorted(t['tin'],key=lambda r:-r[3]),tout=sorted(t['tout'],key=lambda r:-r[3]))
rk=sorted(out,key=lambda s:-out[s]['pts'])
for i,s in enumerate(rk): out[s]['rank']=i+1
json.dump(dict(v=1,asof=dict(commits='2026-11-30',roster='2026',portal='2026 season'),teams=out),open(OUT,'w'),separators=(',',':'))
print(len(out),'teams; top',[(s,out[s]['n'],out[s]['pts']) for s in rk[:5]])
