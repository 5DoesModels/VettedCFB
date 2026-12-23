"""Static, crawlable summary pages for search engines (prepared Dec. 23, 2026; hidden until JC says go public).
The app uses #hash routes, which search engines treat as one page. This writes /coach/<slug>/ and /program/<slug>/ pages
(title, description, the official grade, likely range and key facts in plain HTML, each linking into the full report card)
plus sitemap.xml. Derived values only.
Usage: seo_pages.py SITE_DIR   env PUBLIC=1 (indexable; default 0 = noindex), BASE=https://... (default the workers.dev URL)"""
import json, os, re, sys, html, shutil
S = sys.argv[1]; PUBLIC = os.environ.get('PUBLIC') == '1'; BASE = os.environ.get('BASE', 'https://vettedcfb.5models.workers.dev').rstrip('/')
D = json.load(open(f'{S}/data.json'))
for d in ('coach', 'program'): shutil.rmtree(f'{S}/{d}', ignore_errors=True)   # no stale pages for coaches or programs that drop out
import unicodedata
def slug(s): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())).strip('-')   # San José -> san-jose
def page(path, title, desc, body, app):
    robots = '' if PUBLIC else '<meta name="robots" content="noindex,nofollow">'
    os.makedirs(f'{S}/{path}', exist_ok=True)
    open(f'{S}/{path}/index.html', 'w').write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{robots}
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{BASE}/{path}/">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{BASE}/{path}/"><meta property="og:image" content="{BASE}/og.png">
<style>body{{font:17px/1.55 system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 18px;color:#14213D;background:#FBF9F4}}a{{color:#14213D}}.g{{font-size:2rem;font-weight:800}}.btn{{display:inline-block;margin-top:14px;padding:10px 16px;background:#14213D;color:#fff;border-radius:8px;text-decoration:none}}</style></head>
<body><p><a href="/">Vetted CFB</a></p>{body}<p><a class="btn" href="/{app}">Open the full report card</a></p>
<p style="font-size:14px;color:#5B6170">Grades compare players' NFL Draft results with what their recruiting rankings predicted. They describe what happened under a coach or program, not proof of what caused it. <a href="/#methods">How grades work</a></p></body></html>''')
    return path
urls = []
for c in D['coaches']:
    G = (c.get('g') or {}).get('all')
    if not G: continue
    rb = '' if (c['g'].get('dev')) else ' (record-based: development not graded yet)'
    ci = c.get('ci'); rng = f" Likely range {ci[0]} to {ci[1]}." if ci and ci[0] != ci[1] else ''
    schools = ', '.join(s[0] for s in c['st'])
    desc = f"{c['name']} head coach report card: official grade {G[0]}{rb}.{rng} {c['a'][0]} graded players, {c['a'][1]} drafted. Coached {schools}."
    body = f"<h1>{html.escape(c['name'])}: head coach report card</h1><p class='g'>{G[0]}</p><p>Official national grade{html.escape(rb)}.{html.escape(rng)}</p><p>{c['a'][0]} graded players · {c['a'][1]} drafted · {c['a'][2]} first-round · record {c['w']}–{c['l']}</p><p>Head coach at: {html.escape(schools)}</p>"
    urls.append(page(f"coach/{slug(c['name'])}", f"{c['name']} coach report card · Vetted CFB", desc, body, f"#c/{c['name'].replace(' ', '%20')}"))
for p in D['progs']:
    if not p.get('g'): continue
    desc = f"{p['name']} football player development report card: grade {p['g']}. NFL Draft results of its signees vs. what their recruiting rankings predicted, since 2002."
    body = f"<h1>{html.escape(p['name'])}: program development report card</h1><p class='g'>{p['g']}</p><p>{p['npp']:,} graded players since 2002.</p>"
    urls.append(page(f"program/{slug(p['name'])}", f"{p['name']} development report card · Vetted CFB", desc, body, f"#p/{p['name'].replace(' ', '%20')}"))
open(f'{S}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{BASE}/{u}/</loc></url>\n' for u in [''] + urls).replace(f'{BASE}//', f'{BASE}/') + '</urlset>\n')
assert len(urls) > 400, len(urls)
print('seo pages', len(urls), 'public' if PUBLIC else 'noindex')
