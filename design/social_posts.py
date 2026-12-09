import os
F='file:///home/claude/work/social/node_modules/@fontsource'
INK='#14213D';BG='#F6F3EC';RED='#B23A2E';GOLD='#D4A72C';MUTE='#5B6170';LINE='#E2DCCD';TRACK='#E9E3D4'
def page(eyebrow,title,big,bigsub,body,note):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Inter;font-weight:400;src:url({F}/inter/files/inter-latin-400-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:600;src:url({F}/inter/files/inter-latin-600-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:700;src:url({F}/inter/files/inter-latin-700-normal.woff2)}}
@font-face{{font-family:Serif;font-weight:700;src:url({F}/source-serif-4/files/source-serif-4-latin-700-normal.woff2)}}
body{{margin:0}}*{{box-sizing:border-box}}
</style></head><body>
<div style="width:1080px;height:1350px;background:{BG};color:{INK};font-family:Inter;padding:64px 72px 52px;display:flex;flex-direction:column;font-feature-settings:'tnum' 1">
<div style="display:flex;align-items:center;gap:10px;font-weight:700;font-size:22px;letter-spacing:.06em"><svg width="30" height="30" viewBox="0 0 26 26"><path d="M3 14 L10 21" stroke="{INK}" stroke-width="4" stroke-linecap="round"/><path d="M10 21 L23 4" stroke="{RED}" stroke-width="4" stroke-linecap="round"/></svg>VETTED <span style="color:{MUTE};font-weight:600;letter-spacing:.02em;font-size:18px;margin-left:8px">CFB research</span></div>
<div style="margin-top:44px;font-size:17px;font-weight:700;letter-spacing:.12em;color:{RED}">{eyebrow}</div>
<div style="margin-top:10px;font-family:Serif;font-weight:700;font-size:62px;line-height:1.05">{title}</div>
<div style="margin-top:26px;display:flex;align-items:baseline;gap:18px"><span style="font-family:Serif;font-weight:700;font-size:96px;line-height:1">{big}</span><span style="font-size:22px;color:{MUTE};max-width:560px;line-height:1.3">{bigsub}</span></div>
<div style="margin-top:34px;flex:1;display:flex;flex-direction:column;justify-content:center;padding-bottom:30px">{body}</div>
<div style="border-top:2px solid {INK};padding-top:16px;display:flex;justify-content:space-between;gap:24px;font-size:15px;color:{MUTE}"><span style="max-width:760px;line-height:1.35">{note}</span><span style="font-weight:700;color:{INK};white-space:nowrap">@Prod5CFB · Vetted CFB</span></div>
</div></body></html>'''
def hbar(label,sub,val,mx,txt,color=INK,marker=None):
    m=f'<span style="position:absolute;left:{100*marker/mx:.1f}%;top:-5px;width:4px;height:32px;background:{RED}"></span>' if marker is not None else ''
    return f'<div style="display:grid;grid-template-columns:300px 1fr 120px;gap:18px;align-items:center;padding:9px 0"><div><div style="font-weight:700;font-size:21px">{label}</div><div style="font-size:15px;color:{MUTE}">{sub}</div></div><div style="position:relative;height:22px;background:{TRACK};border-radius:11px"><span style="position:absolute;left:0;top:0;height:22px;width:{100*val/mx:.1f}%;background:{color};border-radius:11px"></span>{m}</div><div style="font-family:Serif;font-weight:700;font-size:28px;text-align:right">{txt}</div></div>'
out={}
# --- #2 best classes
C=[('Alabama',2017,23,13,8,886,326.1),('Ohio State',2013,24,8,6,660,227.8),('LSU',2017,26,14,4,559,192.4),('Alabama',2008,31,10,5,590,224.5),('Alabama',2009,25,10,5,574,214.3),('Alabama',2016,22,10,3,520,161.2),('Illinois',2008,21,5,3,350,67.8),('Clemson',2013,19,9,2,387,111.4),('NC State',2014,27,8,2,332,59.6),('Washington',2014,20,7,1,320,48.2)]
b=''.join(hbar(f'{s} {y}',f'{d} drafted · {r} first-rounder'+('s' if r!=1 else ''),p,900,f'+{p-e:.0f}',GOLD if i==0 else INK,e) for i,(s,y,n,d,r,p,e) in enumerate(C))
b+=f'<div style="margin-top:12px;font-size:16px;color:{MUTE}">Bar: Vetted draft points the class produced. <b style="color:{RED}">Red line:</b> what its recruiting rankings predicted. Number: points above expected.</div>'
out['best_classes']=page('BEST DEVELOPMENT CLASSES SINCE 2002','Which recruiting classes beat their rankings the most?','2.7×','Alabama\'s 2017 class produced 886 draft points. Its recruiting rankings predicted 326.',b,'Signing classes 2002–2019 with 10+ graded players. Draft points: top-10 pick 100 down to round 7 = 5. Expected from each player\'s 247Sports Composite rating, position and class.')
# --- #6 position switches
S=[('WR → DB',53),('DB → LB',44),('TE → OL',25),('DL → OL',24),('WR → TE',21),('EDGE → OL',19),('OL → DL',16),('RB → DB',15),('DB → WR',14),('LB → DB',11)]
b='<div style="display:grid;grid-template-columns:1fr 1fr;gap:40px">'
b+='<div>'+''.join(f'<div style="display:grid;grid-template-columns:140px 1fr 48px;gap:12px;align-items:center;padding:12px 0"><b style="font-size:22px">{a}</b><div style="height:20px;background:{TRACK};border-radius:10px"><div style="height:20px;width:{100*n/53:.0f}%;background:{INK};border-radius:10px"></div></div><b style="font-family:Serif;font-size:26px;text-align:right">{n}</b></div>' for a,n in S)+f'<div style="margin-top:8px;font-size:15px;color:{MUTE}">Recruited → drafted</div></div>'
F1=[('Devin White','RB → LB','#5 · 2019 · LSU'),('Isaiah Simmons','DB → LB','#8 · 2020 · Clemson'),('Ted Ginn Jr.','DB → WR','#9 · 2007 · Ohio State'),('Nate Solder','TE → OT','#17 · 2011 · Colorado'),('Evan Engram','WR → TE','#23 · 2017 · Ole Miss'),('Xavier Rhodes','WR → CB','#25 · 2013 · Florida State'),('Tyler Linderbaum','DL → C','#25 · 2022 · Iowa')]
b+='<div><div style="font-size:17px;font-weight:700;letter-spacing:.08em;color:'+RED+';margin-bottom:8px">FIRST-ROUNDERS WHO SWITCHED</div>'+''.join(f'<div style="padding:14px 0;border-bottom:1px solid {LINE}"><div style="display:flex;justify-content:space-between"><b style="font-size:21px">{n}</b><b style="font-size:19px">{s}</b></div><div style="font-size:15px;color:{MUTE}">Pick {p}</div></div>' for n,s,p in F1)+'</div></div>'
out['position_switches']=page('POSITION SWITCHES','Recruited at one position. Drafted at another.','369','draft picks since 2005 were taken at a different position than they were recruited at.',b,'High school signees, 2002+ classes, linked to their draft pick. Not counted: recruits listed as "athlete," and DL / edge / LB label overlaps. Position groups: recruiting position vs. NFL Draft listing.')
# --- #7 five-stars
R=[('Defensive line',63,63,22),('Defensive back',89,63,25),('Tight end',16,62,19),('Edge rusher',80,61,21),('Offensive line',76,54,24),('Quarterback',57,53,25),('Wide receiver',76,51,17),('Running back',82,49,15),('Linebacker',68,47,13)]
b=f'<div style="display:flex;gap:28px;font-size:17px;color:{MUTE};margin-bottom:6px"><span><span style="display:inline-block;width:16px;height:16px;background:{INK};border-radius:3px;vertical-align:-2px"></span> Drafted</span><span><span style="display:inline-block;width:16px;height:16px;background:{RED};border-radius:3px;vertical-align:-2px"></span> First round</span></div>'
for pos,n,dr,fr in R:
    b+=f'<div style="display:grid;grid-template-columns:260px 1fr 150px;gap:18px;align-items:center;padding:14px 0"><div><b style="font-size:23px">{pos}</b><div style="font-size:15px;color:{MUTE}">{n} five-stars</div></div><div style="display:flex;flex-direction:column;gap:5px"><div style="height:16px;background:{TRACK};border-radius:8px"><div style="height:16px;width:{dr}%;background:{INK};border-radius:8px"></div></div><div style="height:16px;background:{TRACK};border-radius:8px"><div style="height:16px;width:{fr}%;background:{RED};border-radius:8px"></div></div></div><div style="text-align:right"><b style="font-family:Serif;font-size:28px">{dr}%</b> <span style="font-size:18px;color:{RED};font-weight:700">{fr}%</span></div></div>'
out['five_stars']=page('DID THE FIVE-STARS HIT?','How often do five-star recruits get drafted?','56%','of 607 high school five-stars were drafted. Only 1 in 5 went in the first round.',b,'High school five-stars (247Sports Composite), signing classes 2002–2020, so every career is finished. Recruits listed as "athlete" not included. Drafted = any round of the NFL Draft through 2026.')
# --- #8 transfers long run
T=[('Five-stars',77,23.4,69.7),('Four-stars',1159,8.9,34.1),('Three-stars',4439,3.3,8.3),('Two-stars',875,3.2,2.1)]
b=f'<div style="display:flex;gap:28px;font-size:17px;color:{MUTE};margin-bottom:6px"><span><span style="display:inline-block;width:16px;height:16px;background:{RED};border-radius:3px;vertical-align:-2px"></span> Transferred</span><span><span style="display:inline-block;width:16px;height:16px;background:{INK};border-radius:3px;vertical-align:-2px"></span> Similar players who stayed</span></div>'
for lab,n,t,e in T:
    b+=f'<div style="display:grid;grid-template-columns:240px 1fr 190px;gap:18px;align-items:center;padding:24px 0;border-bottom:1px solid {LINE}"><div><b style="font-size:25px">{lab}</b><div style="font-size:15px;color:{MUTE}">{n:,} transfers</div></div><div style="display:flex;flex-direction:column;gap:6px"><div style="height:18px;background:{TRACK};border-radius:9px"><div style="height:18px;width:{100*t/70:.1f}%;background:{RED};border-radius:9px"></div></div><div style="height:18px;background:{TRACK};border-radius:9px"><div style="height:18px;width:{100*e/70:.1f}%;background:{INK};border-radius:9px"></div></div></div><div style="text-align:right"><b style="font-family:Serif;font-size:28px;color:{RED}">{t}%</b> <b style="font-family:Serif;font-size:28px">{e}%</b></div></div>'
b+=f'<div style="margin-top:18px;font-size:19px;line-height:1.4"><b>The exception:</b> players who moved <b>up</b> from the Group of Five to a power school were drafted 10.4% of the time, vs. 2.2% for similar players who stayed put.</div>'
out['transfers_long_run']=page('TRANSFERS AND THE DRAFT','Are transfers better? Depends what you measure.','4.5%','of transfers were drafted. Similar players who never left: 12.7%.',b,'31,252 high school signees, 2010–2021 classes; each transfer matched to never-transferred players with the same stars, rating, position, class and first-school level. Shows what happened, not what transferring causes.')
for k,v in out.items(): open(k+'.html','w').write(v)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1350},device_scale_factor=2)
    for k in out:
        pg.goto('file:///home/claude/work/social/'+k+'.html');pg.wait_for_timeout(600);pg.screenshot(path=k+'.png')
print('done')
