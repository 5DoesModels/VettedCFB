import json
INK='#14213D';BG='#F6F3EC';CARD='#FFFFFF';LINE='#E2DCCD';MUTE='#5B6170';FAINT='#737985';RED='#B23A2E';GOLD='#D4A72C'
D=json.load(open('/home/claude/vettedcfb/site/data.json'))
SERIF="'Source Serif 4',Georgia,serif"
def badge(g,size=30):
    fs=int(size*.42)
    if g=='S': st=f'background:{GOLD};color:{INK};border:2px solid {GOLD}'
    elif g.startswith('A'): st=f'background:{INK};color:#FFFFFF;border:2px solid {INK}'
    elif g.startswith('B'): st=f'background:{CARD};color:{INK};border:2px solid {INK}'
    elif g.startswith('C'): st=f'background:{CARD};color:{MUTE};border:2px solid #B9B4A8'
    else: st=f'background:{CARD};color:{RED};border:2px solid {RED}'
    return f'<span style="display:inline-flex;align-items:center;justify-content:center;width:{size}px;height:{size}px;border-radius:50%;font-weight:700;font-size:{fs}px;flex:none;{st}">{g}</span>'
def head(title,active,eyebrow,h1,sub,right=''):
    nav=''.join(f'<a href="#" style="padding:12px 0;font-weight:600;color:{INK if n==active else MUTE};border-bottom:2px solid {RED if n==active else "transparent"}">{n}</a>' for n in ['Programs','Coaches','Players','Classes','Recruiting','Research'])
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
body{{margin:0;background:{BG}}}
a{{color:{INK};text-decoration:none}}a:hover{{color:{RED}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes rise{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
</style>
</helmet>
<div style="font-family:Inter,system-ui,sans-serif;font-size:14px;line-height:1.5;color:{INK};background:{BG};font-feature-settings:'tnum' 1">
<header style="border-bottom:1px solid {LINE};background:{BG}">
<div style="max-width:1280px;margin:0 auto;padding:12px 24px 0;display:flex;align-items:center;gap:20px;flex-wrap:wrap">
<a href="#" style="display:flex;align-items:center;gap:8px;font-weight:700;font-size:17px;letter-spacing:.05em"><svg width="22" height="22" viewBox="0 0 26 26" aria-hidden="true"><path d="M3 14 L10 21" stroke="{INK}" stroke-width="4" stroke-linecap="round"/><path d="M10 21 L23 4" stroke="{RED}" stroke-width="4" stroke-linecap="round"/></svg>VETTED</a>
<label style="flex:1;min-width:240px;max-width:460px;display:flex;align-items:center;gap:8px;background:{CARD};border:1px solid {LINE};border-radius:8px;padding:0 12px;min-height:38px;color:{FAINT}"><svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M11 11l3.5 3.5" stroke="currentColor" stroke-width="1.7"/></svg><input aria-label="Search" placeholder="Search a program, coach, player or class" style="border:0;outline:0;font:inherit;color:{INK};width:100%;background:transparent"></label>
<span style="flex:1"></span><span style="font-size:12px;color:{FAINT}">Updated Dec. 9, 2026 · drafts through 2026</span>
<button style="font:inherit;font-size:13px;font-weight:600;border:1px solid {LINE};background:{CARD};color:{INK};border-radius:999px;padding:6px 14px;min-height:34px">☾ Night</button>
</div>
<nav style="max-width:1280px;margin:0 auto;padding:0 24px;display:flex;gap:26px;flex-wrap:wrap">{nav}<span style="flex:1"></span><a href="#" style="padding:12px 0;color:{MUTE};font-weight:600">How it works</a></nav>
</header>
<section style="max-width:1280px;margin:0 auto;padding:28px 24px 8px;display:flex;align-items:end;gap:24px;flex-wrap:wrap">
<div style="flex:1;min-width:320px"><p style="margin:0 0 6px;font-size:12px;font-weight:700;letter-spacing:.1em;color:{RED}">{eyebrow}</p><h1 style="margin:0;font-family:{SERIF};font-weight:700;font-size:40px;line-height:1.08">{h1}</h1><p style="margin:8px 0 0;color:{MUTE};font-size:15px;max-width:680px">{sub}</p></div>{right}
</section>
'''
def tail(h,script='renderVals() { return {}; }'):
    return f'''<footer style="border-top:1px solid {LINE};margin-top:28px"><div style="max-width:1280px;margin:0 auto;padding:20px 24px;display:flex;gap:32px;flex-wrap:wrap;font-size:13px;color:{MUTE}"><span><b style="color:{INK}">Vetted CFB</b> · the college football development research platform</span><span>Ratings: 247Sports Composite via CollegeFootballData.com</span><a href="#">How it works</a><a href="#">Data coverage</a><a href="#">@Prod5CFB</a></div></footer>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":{h}}}}}'>
class Component extends DCLogic {{
  {script}
}}
</script>
</body>
</html>
'''
def tabs(items,act): return '<div style="display:flex;gap:22px;border-bottom:1px solid '+LINE+'">'+''.join(f'<a href="#" style="padding:10px 0;font-weight:600;color:{INK if i==act else MUTE};border-bottom:2px solid {RED if i==act else "transparent"};margin-bottom:-1px">{i}</a>' for i in items)+'</div>'
def seg(opts,a): return '<span style="display:inline-flex;border:1px solid '+LINE+';border-radius:8px;overflow:hidden;background:'+CARD+'">'+''.join(f'<span style="padding:7px 12px;font-weight:600;{"background:"+INK+";color:#FFFFFF" if o==a else "color:"+MUTE}">{o}</span>' for o in opts)+'</span>'
def lab(t,ctrl): return f'<label style="display:flex;flex-direction:column;gap:4px"><span style="font-size:11px;font-weight:600;letter-spacing:.06em;color:{FAINT}">{t}</span>{ctrl}</label>'
def sel(t): return f'<span style="display:inline-flex;align-items:center;gap:8px;border:1px solid {LINE};background:{CARD};border-radius:8px;padding:7px 12px;font-weight:500">{t} <span style="color:{FAINT}">▾</span></span>'
def h2(t,right=''): return f'<div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px"><h2 style="margin:0;font-family:{SERIF};font-weight:700;font-size:21px">{t}</h2>{right}</div>'
def bar(pct,color=INK,h=8,delay=0): return f'<span style="display:block;height:{h}px;background:#ECE7DA;border-radius:4px;overflow:hidden"><span style="display:block;height:{h}px;width:{pct:.0f}%;background:{color};border-radius:4px;transform-origin:left;animation:grow 1s cubic-bezier(.2,.7,.2,1) {delay:.2f}s both"></span></span>'
def ratiobar(r,delay=0,mx=3.0):
    w=min(r,mx)/mx*100;col=GOLD if r>=2 else INK if r>=1 else '#A9A49A'
    return f'<span style="position:relative;display:block;height:10px;background:#ECE7DA;border-radius:5px"><span style="position:absolute;left:0;top:0;height:10px;width:{w:.0f}%;background:{col};border-radius:5px;transform-origin:left;animation:grow 1s cubic-bezier(.2,.7,.2,1) {delay:.2f}s both"></span><span style="position:absolute;left:{100/mx:.1f}%;top:-3px;width:2px;height:16px;background:{RED}"></span></span>'
