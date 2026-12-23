"""Site-wide browser check: every page in the site's menus plus sample report cards, at desktop and phone sizes,
then every internal link found on those pages.
Fails on: page errors / console errors, 'undefined', 'NaN', 'null', '[object', 'Infinity' in visible text,
a blank page, horizontal overflow on a phone, and internal links that land on a "not found" page.
Usage:  python3 tests/live_check.py [BASE_URL] [--links N]
        BASE_URL defaults to the live site; for a local copy run the Worker (npx --yes wrangler@4 dev --port 8797 --local) and pass
        http://localhost:8797/ . Exit code 1 if anything fails. Needs: pip install playwright && playwright install chromium"""
import json, re, sys
from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith('http')), 'https://vettedcfb.5models.workers.dev/')
BASE = BASE if BASE.endswith('/') else BASE + '/'
NLINK = int(sys.argv[sys.argv.index('--links') + 1]) if '--links' in sys.argv else 400
BAD = re.compile(r'\bundefined\b|\bNaN\b|\[object|\bnull\b|\bInfinity\b')
SAMPLES = ['p/Alabama', 'p/Georgia', 'p/Ohio State', 'p/Houston', 'p/James Madison', 'c/Nick Saban', 'c/Kirby Smart', 'c/Major Applewhite',
           'c/Robb Akey', 'pl/Joe Burrow|2015|QB', 'pl/Cam Ward|2020|QB', 'pl/Jordan Davis|2018|DL', 'compare/Georgia/Alabama/all/any',
           'rankings/coaches', 'rankings/programs', 'rankings/rising', 'welcome']


def main():
    fails, links = [], set()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for vw in ({'width': 1366, 'height': 900}, {'width': 390, 'height': 844}):
            pg = b.new_page(viewport=vw); errs = []
            pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)[:160]))
            pg.goto(BASE + '#home'); pg.wait_for_timeout(3500)
            src = pg.evaluate("fetch('index.html').then(r=>r.text())")
            m = re.search(r'const GROUPS=(\{.*?\]\]\});', src)          # the site's menus: every top-level page
            groups = re.findall(r"\['([a-z0-9]+)','", m.group(1)) if m else []
            if not groups: fails.append(dict(route='(menus)', errors=['could not read GROUPS from index.html']))
            routes = ['home'] + groups + SAMPLES
            for r in routes:
                errs.clear()
                pg.evaluate(f"location.hash={json.dumps('#' + r)}"); pg.wait_for_timeout(1300)
                el = pg.query_selector('#app'); txt = el.inner_text() if el else pg.inner_text('body')
                bad = sorted(set(m.group(0) for m in BAD.finditer(txt)))
                over = vw['width'] < 500 and pg.evaluate("document.documentElement.scrollWidth>window.innerWidth+2")
                if errs or bad or over or len(txt) < 200:
                    fails.append(dict(view=vw['width'], route=r, errors=errs[:2], bad_text=bad, overflow=over, chars=len(txt)))
                if vw['width'] > 500:
                    links.update(h for h in pg.eval_on_selector_all('#app a[href^="#"]', 'e=>e.map(a=>a.getAttribute("href"))') if len(h) > 1)
            pg.close()
        pg = b.new_page(viewport={'width': 1366, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)[:160]))
        pg.goto(BASE + '#home'); pg.wait_for_timeout(3000)
        L = sorted(links)[:NLINK]
        for h in L:
            errs.clear(); pg.evaluate(f"location.hash={json.dumps(h)}"); pg.wait_for_timeout(700)
            txt = pg.inner_text('#app')
            if errs or len(txt) < 150 or re.search(r'No (program|coach|player) (called|found|named)', txt) or BAD.search(txt):
                pg.wait_for_timeout(1500); txt = pg.inner_text('#app')      # slow load: look once more before failing
                if errs or len(txt) < 150 or re.search(r'No (program|coach|player) (called|found|named)', txt) or BAD.search(txt):
                    fails.append(dict(link=h, errors=errs[:1], text=txt[:80].replace('\n', ' ')))
        b.close()
    print(f'pages checked: {len(routes)} x 2 sizes | links checked: {len(L)} of {len(links)} | failures: {len(fails)}')
    for f in fails[:40]: print(' ', f)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
