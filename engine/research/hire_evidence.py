"""Rebuild descriptive evidence from the existing public Vetted data snapshots.
Run from repo root with site/ as path, or pass the source dir and base hires file.
Does not change any grades or generated site data other than the designated output.
"""
import json,sys
from pathlib import Path
from statistics import mean
p=Path(sys.argv[1] if len(sys.argv)>1 else 'site')
h=Path(sys.argv[2]) if len(sys.argv)>2 else p/'hires.json'
out=Path(sys.argv[3]) if len(sys.argv)>3 else h
def read(n):return json.loads((p/n).read_text())
H=json.loads(h.read_text());A=read('an2.json');P=read('portalwin.json');S=read('season.json');R=read('rising.json')
states=set('AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split())
def known(d):return {k:v for k,v in (d or {}).items() if k in states and isinstance(v,int) and v>0}
def top(d):return sorted(d.items(),key=lambda z:(-z[1],z[0]))[:3]
def footprint(coach,school,prior):
    c=A['cheat'].get(coach,{}); dest=A['heat'].get(school,{})
    d=known(dest.get('h5')); a=known(c.get('h'));kind='coach';label=coach
    if sum(a.values())<20 and prior:
        a=known(A['heat'].get(prior,{}).get('h5'));kind='school';label=prior
    n=sum(a.values());m=sum(d.values());st=dest.get('st')
    f=dict(state=st,dest_n=m,dest_top=top(d),dest_home=d.get(st,0))
    if n>=20 and m>=20:
        f.update(kind=kind,label=label,origin_n=n,origin_top=top(a),origin_home=a.get(st,0),
                 overlap=round(100*sum(min(a.get(k,0)/n,d.get(k,0)/m) for k in states),1))
    return f
# Only facts from the official hiring announcements or linked official bios.
# These statistics are not pooled with FBS head-coach grades; scope is explicit.
experience={
 'Nick Benedetto':('Fresno State defensive coordinator','2025 Fresno State defense ranked 10th nationally in yards allowed (285.7 per game) and 16th in scoring (18.8); previously Northern Illinois defensive coordinator.',None),
 'Luke Olson':('Louisiana Tech defensive coordinator','2026 Louisiana Tech led the Sun Belt in takeaways (30) and interceptions (18) through the title game; earlier defensive coordinator at Tulsa and Jacksonville State.',None),
 'Brent Vigen':('Montana State head coach (FCS)','74–13 as FCS head coach; 2025 FCS national title; four conference titles.',None),
 'Shannon Dawson':('Miami offensive coordinator','2024 Miami offense: 43.9 points and 537.2 yards per game, both No. 1 nationally; Cam Ward went No. 1 in the 2025 NFL Draft.',None),
 'Matt Powledge':('North Texas defensive coordinator','2026 North Texas went 8–5 and reached the American title game; former Sam Houston player and captain.',None),
 'Donté Williams':('Georgia associate head coach / defensive backs','Official bio credits 30 NFL draft picks, including five first-rounders, across his coaching career; 2021 USC interim head coach.',None),
 'Jay Hill':('Michigan defensive coordinator; former Weber State head coach','68–39 at Weber State (FCS, 2014–22); Michigan 2026 regular-season defense allowed 295.4 yards and 19.8 points per game.','https://gobearcats.com/staff/jay-hill'),
 'Colby Carthel':('Stephen F. Austin head coach (FCS)','114–57 across 14 seasons at FCS and Division II; 2017 Division II national championship at East Texas A&M.',None),
 'Philip Vigil':('CSU Pueblo head coach (Division II)','48–22 across two Division II jobs; 34–2 in RMAC play at CSU Pueblo; previously coached at Western New Mexico.',None),
 'Ron Rivera':('Cal general manager; former NFL head coach','13 seasons as NFL head coach (Carolina and Washington); twice NFL Coach of the Year; Cal general manager since March 2025.',None),
 'Pete Rossomando':('Lamar head coach (FCS)','Four seasons at Lamar, with a higher win total each year; 10 wins and the 2026 Southland championship.','https://niuhuskies.com/sports/football/roster/coaches/pete-rossomando/2700'),
 'Tim Tyrrell':('Archbishop Hoban high school head coach','Northeast Ohio high school coaching roots; previously 39–18 at Chaminade-Madonna in Florida.',None),
 'Glenn Schumann':('Georgia defensive coordinator','Official hiring announcement credits 37 NFL draft picks (12 first-rounders) across his assistant coaching career; six national titles as a staff member.',None),
 'Philip Rivers':('St. Michael Catholic High School head coach','48–20 from 2021–26; four playoff appearances in six seasons; 17 seasons as an NFL player.',None)
}
prior_overrides={'Jason Eck':'New Mexico','Zach Kittley':'Florida Atlantic'}
prior_staff={'Shannon Dawson':'Miami','Matt Powledge':'North Texas','Donté Williams':'Georgia','Jay Hill':'Michigan','Glenn Schumann':'Georgia'}
for x in H['hires']:
    coach=x['coach'];school='California' if x['school']=='Cal' else x['school'];x['schoolKey']=school
    prior=x.get('prior') or prior_overrides.get(coach)
    x['prior']=prior
    r=next((a for a in R['rows'] if a['name']==coach and (not prior or a['school']==prior)),None)
    season=S['c'].get(coach)
    team=P['team'].get(school,{})
    records=[[y,w,l] for y,t,w,l in team.get('r',[]) if y in (2025,2026)]
    f=footprint(coach,school,prior or prior_staff.get(coach))
    ev=dict(destination=records,footprint=f)
    if r:ev['recent']={k:r[k] for k in ('school','w','l','rw','rl','wp','turn','before','rank','prior','lift') if k in r}
    elif season:ev['season']={k:season[k] for k in ('s','r') if k in season}
    if coach in experience:
        role,facts,src=experience[coach];ev['experience']=dict(role=role,facts=facts,source=src or x['source'])
    if x['group']=='up' and prior and len(records)==2 and all(w+l>0 for _,w,l in records):
        baseline=mean(w/(w+l) for _,w,l in records)
        orig=A['heat'].get(prior,{}).get('st');dest=f.get('state')
        if orig in states and dest in states:
            same=orig==dest;M=[]
            for m in R['moves']:
                if not 2015<=m['y']<=2023 or len(m.get('nb',[]))!=2 or any(not isinstance(v,(int,float)) for v in m['nb']+[m.get('n1'),m.get('n2'),m.get('n3')]):continue
                o=A['heat'].get(m['old'],{}).get('st');d=A['heat'].get(m['new'],{}).get('st')
                if o not in states or d not in states or (o==d)!=same:continue
                b=mean(m['nb']);M.append(dict(coach=m['c'],old=m['old'],new=m['new'],year=m['y'],before=round(100*b,1),results=[round(100*m[f'n{i}'],1) for i in (1,2,3)],distance=abs(b-baseline)))
            M.sort(key=lambda m:(m['distance'],m['year'],m['coach']))
            ev['comparables']=dict(same_state=same,pool=len(M),baseline=round(100*baseline,1),matches=[{k:v for k,v in m.items() if k!='distance'} for m in M[:3]])
    x['evidence']=ev
H['evidence_asof']=S['asof'];H['evidence_sources']={'records':'site/portalwin.json, site/season.json','G5':'site/rising.json','recruiting':'site/an2.json'}
out.write_text(json.dumps(H,ensure_ascii=False,indent=2)+'\n')
