import json,collections,re,unicodedata,glob
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
E='/home/claude/vetted-cfb/engine'
A=json.load(open('/home/claude/vettedcfb/site/data.json'));XA=json.load(open('nv_stage_xa/data.json'));XC=json.load(open('nv_stage/data.json'))
def nn(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s); return re.sub(r'[^a-z]','',s)
# X list (same rule as model2 NV=X)
R=json.load(open(E+'/data/recruits.json')); A1={(a[0],a[1]) for a in json.load(open(E+'/data/a1_filled.json'))}
F={};N=collections.defaultdict(set)
for f in sorted(glob.glob('/root/cfbd_pull/ros_*.json')):
    y=int(f[-9:-5])
    for x in json.load(open(f)):
        q=str(x['id']); N[nn(f"{x.get('firstName') or ''} {x.get('lastName') or ''}")].add(q)
        if q not in F or y<F[q][0]: F[q]=(y,x['team'])
sg=collections.defaultdict(set)
for r in R:
    if r['committedTo'] or (r['name'],r['year']) in A1: sg[nn(r['name'])].add(r['year'])
D=json.load(open(E+'/data/draft.json'));DN=collections.defaultdict(list)
for d in D: DN[nn(d['name'])].append(d)
X=[]
for r in R:
    if r['committedTo'] or (r['name'],r['year']) in A1 or not (2005<=r['year']<=2008) or r['recruitType']!='HighSchool': continue
    c=[q for q in N.get(nn(r['name']),()) if F[q][0]==2009]
    if len(c)!=1 or any(r['year']-5<=y<=r['year']+1 for y in sg.get(nn(r['name']),())): continue
    dd=[d for d in DN.get(nn(r['name']),[]) if r['year']+2<=d['year']<=r['year']+6]
    X.append([r['name'],r['year'],r.get('stars'),r['position'],F[c[0]][1],f"{dd[0]['year']} #{dd[0]['overall']}" if dd else 'Undrafted'])
NV=json.load(open(E+'/data/nv_links.json'))
wb=Workbook();H=Font(bold=True,name='Arial');B=Font(name='Arial');Y=PatternFill('solid',fgColor='FFF2CC')
def sheet(ws,head,rows,w=None):
    ws.append(head)
    for c in ws[1]: c.font=H
    for r in rows: ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=B
    for i,col in enumerate(ws.columns):
        ws.column_dimensions[col[0].column_letter].width=(w[i] if w else min(50,max(10,max(len(str(c.value or '')) for c in col)+2)))
    ws.freeze_panes='A2'
ws=wb.active;ws.title='Summary'
pa={p['name']:p for p in A['progs']};pxa={p['name']:p for p in XA['progs']};pxc={p['name']:p for p in XC['progs']}
ca={c['name']:c for c in A['coaches']};cxa={c['name']:c for c in XA['coaches']};cxc={c['name']:c for c in XC['coaches']}
L=lambda c:(c['g'].get('all') or [None])[0]
npx=sum(pa[n]['g']!=pxa[n]['g'] for n in pa);npc=sum(pa[n]['g']!=pxc[n]['g'] for n in pa)
ncx=sum(L(ca[n])!=L(cxa[n]) for n in ca);ncc=sum(L(ca[n])!=L(cxc[n]) for n in ca)
rows=[['Missing-recruit fix: approval package (Dec. 4, 2026)'],[''],
['Part','What it does','How many','Recommendation'],
['X','Recruits from the 2005–2008 classes our source lists with no school: placed at the school whose 2009 roster lists the same full name (2009 is the first roster year, so players already in college show up first there). Exactly one such roster player, and no other recruit with that name. Places drafted and undrafted players alike, so it is fair.',f'{len(X)} recruits ({sum(1 for x in X if x[5]!="Undrafted")} drafted)','Approve'],
['A','Draft picks matched to a recruit at the same school listed under another form of the name (Jim Marten = James Marten), same or close position.',f"{sum(1 for u in NV if u['cat']=='A')} picks",'Approve'],
['C','Recruits our source lists with no school, whose exact, uncommon name matches a draft pick 2–6 years later: the draft record gives the school. Caution: only drafted players can be placed this way (mostly 2002–2004 classes, before rosters), so these schools gain hits without their undrafted misses. That tilts their grades up a little.',f"{sum(1 for u in NV if u['cat']=='C')} picks (A.J. Hawk, Shawne Merriman, D'Brickashaw Ferguson, Mario Williams)",'Your call: approve (credits real picks) or hold (no tilt)'],
['Review','Uncertain matches: common names, more than one possible recruit, different school with no roster proof, or a position that doesn\'t fit. Nothing here is applied. Mark Yes/No in the "Review list" sheet.',f"{sum(1 for u in NV if u['cat']=='R')} picks",'You decide each'],
[''],['Effect on official letters','X + A only','X + A + C'],
['Program letters changed (of 127)',npx,npc],['Coach overall letters changed (of 345)',ncx,ncc],
['Program top 10','unchanged','unchanged'],[''],
['Not touched: walk-ons and players nobody rated stay out of grades for now; recruited players missing from our source are not guessed at.']]
for r in rows: ws.append(r)
for c in ws[1]: c.font=Font(bold=True,name='Arial',size=13)
for r in ws.iter_rows(min_row=2):
    for c in r: c.font=B; c.alignment=Alignment(wrap_text=True,vertical='top')
for c in ws[3]+ws[9]: c.font=H
ws.column_dimensions['A'].width=34;ws.column_dimensions['B'].width=80;ws.column_dimensions['C'].width=34;ws.column_dimensions['D'].width=34
P=[[n,pa[n]['g'],pxa[n]['g'],pxc[n]['g'],round(pa[n]['dpp'],3),round(pxa[n]['dpp'],3),round(pxc[n]['dpp'],3)] for n in pa if pa[n]['g']!=pxa[n]['g'] or pa[n]['g']!=pxc[n]['g']]
P.sort(key=lambda x:-abs(x[6]-x[4]))
sheet(wb.create_sheet('Program letters'),['Program','Now','X + A','X + A + C','Per player now','Per player X + A','Per player X + A + C'],P)
C=[[n,cxc[n].get('now') or '',L(ca[n]),L(cxa[n]),L(cxc[n])] for n in ca if L(ca[n])!=L(cxa[n]) or L(ca[n])!=L(cxc[n])]
C.sort(key=lambda x:(x[1]=='',x[0]))
sheet(wb.create_sheet('Coach letters'),['Coach','2026 job','Now','X + A','X + A + C'],C)
sheet(wb.create_sheet('A name variants'),['Draft','Pick','Player (draft)','College','Recruit (our data)','Class','Stars','Recruit position','Draft position'],[[u['draftYear'],u['overall'],u['pick'],u['college'],u['rname'],u['ryear'],u['stars'],u['rpos'],u['dpos']] for u in NV if u['cat']=='A'])
sheet(wb.create_sheet('C no-school picks'),['Draft','Pick','Player','College (from draft)','Recruit class','Stars','Recruit position','Draft position'],sorted([[u['draftYear'],u['overall'],u['pick'],u['college'],u['ryear'],u['stars'],u['rpos'],u['dpos']] for u in NV if u['cat']=='C']))
sheet(wb.create_sheet('X 2009 rosters'),['Recruit','Class','Stars','Position','School (2009 roster)','Draft'],sorted(X,key=lambda x:(x[5]=='Undrafted',x[1],x[0])))
rv=wb.create_sheet('Review list')
sheet(rv,['Approve? (Yes/No)','Draft','Pick','Player (draft)','College','Draft position','Best recruit match','Class','School listed','Stars','Recruit position','Why it needs review','Other possible recruits'],
  [['',u['draftYear'],u['overall'],u['pick'],u['college'],u['dpos'],u['rname'],u['ryear'],u['rschool'] or '(none)',u['stars'],u['rpos'],u['why'].replace('review: ',''),'; '.join(f"{a[0]} {a[1]} {a[2] or '(none)'}" for a in u['alts'])] for u in NV if u['cat']=='R'])
for r in range(2,rv.max_row+1): rv.cell(r,1).fill=Y
rv.column_dimensions['A'].width=18
wb.save('/mnt/user-data/outputs/Missing_recruit_fix_approval.xlsx');print('ok',npx,npc,ncx,ncc,len(X))
