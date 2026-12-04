"""Name-variant pass (JC Dec. 3, 2026): FBS draft picks not tied to any recruit, matched to recruits listed under another
form of the name (Jim/James Marten) or at another school (transfers). Produces a review list; nothing is linked until JC approves.
Usage: name_variants.py <engine dir> <out.json>"""
import json, sys, re, collections, glob, unicodedata
E,OUT=sys.argv[1],sys.argv[2]
def nn(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s); return re.sub(r'[^a-z ]','',s).split()
NICK={'jim':'james','jimmy':'james','jamie':'james','pat':'patrick','mike':'michael','mikey':'michael','chris':'christopher','matt':'matthew','dan':'daniel','danny':'daniel',
 'will':'william','bill':'william','billy':'william','willie':'william','rob':'robert','bob':'robert','bobby':'robert','robbie':'robert','tom':'thomas','tommy':'thomas',
 'tony':'anthony','andy':'andrew','drew':'andrew','alex':'alexander','ben':'benjamin','nick':'nicholas','sam':'samuel','joe':'joseph','joey':'joseph','josh':'joshua',
 'jon':'jonathan','johnny':'john','jack':'john','zach':'zachary','zack':'zachary','dave':'david','steve':'steven','stephen':'steven','ed':'edward','eddie':'edward',
 'greg':'gregory','jake':'jacob','cam':'cameron','ken':'kenneth','kenny':'kenneth','ron':'ronald','ronnie':'ronald','don':'donald','donnie':'donald','tim':'timothy',
 'timmy':'timothy','jeff':'jeffrey','geoff':'jeffrey','rick':'richard','rich':'richard','ricky':'richard','dick':'richard','larry':'lawrence','jerry':'gerald',
 'terry':'terrence','terrance':'terrence','fred':'frederick','freddie':'frederick','charlie':'charles','chuck':'charles','vince':'vincent','nate':'nathan','nathaniel':'nathan',
 'tj':'tj','dj':'dj','aj':'aj','cj':'cj','jj':'jj','ty':'tyler','trey':'trey','zeke':'ezekiel','manny':'emmanuel','gabe':'gabriel','lenny':'leonard','len':'leonard',
 'doug':'douglas','phil':'philip','phillip':'philip','mo':'maurice','reggie':'reginald','dre':'andre','cory':'corey','jeremiah':'jeremy','marc':'mark','sean':'shawn','shaun':'shawn'}
def fk(f): return NICK.get(f,f)
R=json.load(open(E+'/data/recruits.json')); P=json.load(open(E+'/data/pool2.json'))['players']; D=json.load(open(E+'/data/draft.json'))
FBS={p['name'] for p in json.load(open('/home/claude/vettedcfb/site/data.json'))['progs']}
taken={(p['name'],p['year'],p['committedTo']) for p in P if p.get('draftYear')}
linked={(p['draftYear'],p['overall']) for p in P if p.get('draftYear')}
ROS=collections.defaultdict(set)
for f in glob.glob('/root/cfbd_pull/ros_*.json'):
    for x in json.load(open(f)): ROS[str(x['id'])].add(x['team'])
POS={'PRO':'QB','DUAL':'QB','QB':'QB','RB':'RB','APB':'RB','FB':'RB','WR':'WR','TE':'TE','OT':'OL','OG':'OL','OC':'OL','IOL':'OL','DT':'DL','DL':'DL','SDE':'EDGE','WDE':'EDGE','EDGE':'EDGE','ILB':'LB','OLB':'LB','LB':'LB','CB':'DB','S':'DB','ATH':'ATH'}
DPOS={'Quarterback':'QB','Running Back':'RB','Fullback':'RB','Wide Receiver':'WR','Tight End':'TE','Offensive Tackle':'OL','Offensive Guard':'OL','Center':'OL','Offensive Line':'OL','Defensive Tackle':'DL','Defensive End':'EDGE','Defensive Edge':'EDGE','Outside Linebacker':'LB','Inside Linebacker':'LB','Linebacker':'LB','Cornerback':'DB','Safety':'DB','Defensive Back':'DB'}
NEAR={frozenset(x) for x in (('EDGE','LB'),('EDGE','DL'),('DB','LB'),('RB','WR'),('WR','TE'),('TE','OL'),('DL','OL'))}
BYL=collections.defaultdict(list)
for r in R:
    w=nn(r['name'])
    if len(w)>=2 and r['recruitType'] in ('HighSchool','JUCO','PrepSchool'): BYL[w[-1]].append(r)
out=[]
for d in D:
    if d['year']<2005 or d['collegeTeam'] not in FBS or (d['year'],d['overall']) in linked or DPOS.get(d['position']) is None: continue
    w=nn(d['name'])
    if len(w)<2: continue
    f,l=w[0],w[-1]; cands=[]
    for r in BYL.get(l,[]):
        if not (d['year']-7<=r['year']<=d['year']-1) or (r['name'],r['year'],r['committedTo']) in taken: continue
        rf=nn(r['name'])[0]
        exact=rf==f; nick=not exact and fk(rf)==fk(f); pre=not exact and not nick and len(f)>=3 and len(rf)>=3 and (rf.startswith(f) or f.startswith(rf))
        if not (exact or nick or pre): continue
        same=r.get('committedTo')==d['collegeTeam']; ros=bool(r.get('committedTo')) and r['committedTo'] in ROS.get(str(d.get('collegeAthleteId')),())
        a,b=POS.get(r['position'],'ATH'),DPOS[d['position']]; pf='same' if a==b else 'athlete' if a=='ATH' else 'close' if frozenset((a,b)) in NEAR else 'different'
        if not (same or ros or not r.get('committedTo')): 
            if not exact: continue
        how='exact name' if exact else 'nickname' if nick else 'name starts the same'
        where='same school' if same else 'roster shows him at the signing school (transfer)' if ros else 'recruit has no school listed' if not r.get('committedTo') else 'different school, no roster evidence'
        conf='High' if (same or ros) and pf in ('same','athlete','close') and (exact or nick) else 'Medium' if (same or ros or not r.get('committedTo')) and pf!='different' else 'Low'
        cands.append(dict(conf=conf,how=how,where=where,pos=pf,r=[r['name'],r['year'],r.get('committedTo'),r.get('stars'),r.get('rating'),r['position'],r['recruitType'],r.get('stateProvince')]))
    if cands:
        o={'High':0,'Medium':1,'Low':2}; cands.sort(key=lambda c:o[c['conf']])
        if len(cands)>1 and cands[0]['conf']==cands[1]['conf']:
            for c in cands: c['conf']='Low' if c['conf']!='High' else 'Medium'; c['note']='more than one possible recruit'
        out.append(dict(d=[d['year'],d['overall'],d['round'],d['name'],d['collegeTeam'],d['position']],c=cands))
# categories for the approval package
for x in out:
    c=x['c'][0]; amb=len(x['c'])>1
    if amb: x['cat']='review: more than one possible recruit'
    elif c['where']=='same school' and c['how']!='name starts the same' and c['pos']!='different': x['cat']='A: name variant, same school'
    elif c['where'].startswith('roster shows') and c['how']!='name starts the same' and c['pos']!='different': x['cat']='B: transfer, roster confirms'
    elif c['where']=='recruit has no school listed' and c['how']=='exact name' and c['pos']!='different': x['cat']='C: recruit had no school; draft record places him'
    else: x['cat']='review: '+c['how']+'; '+c['where']+('; position '+c['pos'] if c['pos']=='different' else '')
json.dump(out,open(OUT,'w'),indent=0)
print(collections.Counter(x['cat'] for x in out))
cc=collections.Counter(x['c'][0]['conf'] for x in out); print(len(out),'picks with a candidate',dict(cc))
for k in ('High','Medium','Low'):
    print(k,[f"{x['d'][3]} ({x['d'][4]} {x['d'][0]} #{x['d'][1]}) = {x['c'][0]['r'][0]} {x['c'][0]['r'][1]} {x['c'][0]['r'][2]} [{x['c'][0]['how']}; {x['c'][0]['where']}]" for x in out if x['c'][0]['conf']==k][:10])
