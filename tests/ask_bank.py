"""Ask Vetted test bank: asks every question in tests/ask_bank.json through the real Ask box in a browser and checks
the answer against an oracle computed straight from the data files (not from the site's own answer code where possible).
Usage: python3 tests/ask_bank.py [BASE_URL]   (default: the local Worker, run  npx --yes wrangler@4 dev --port 8797 --local  first)
Exit code 1 on any failure. A failure prints the question, what Ask said and what was expected."""
import json, os, re, sys, urllib.request
from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith('http')), 'http://localhost:8797/')
BASE = BASE if BASE.endswith('/') else BASE + '/'
BANK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ask_bank.json')))['cases']
D = json.load(urllib.request.urlopen(BASE + 'data.json', timeout=60))
PROG = {p['name']: p for p in D['progs']}
BAD = re.compile(r'\bundefined\b|\bNaN\b|\[object|\bnull\b|Infinity')
ANSWERED = re.compile(r'has the higher|leads eligible|ranks higher|effectively tied|drafted;|not a large advantage|published program development grade|not enough graded evidence|Not enough graded data')


def oracle_compare(teams):
    g = [PROG[t] for t in teams if t in PROG and PROG[t].get('g') and PROG[t].get('npp')]
    if len(g) < 2: return None
    a, b = sorted(g, key=lambda p: -p['dpp'])
    return 'tie' if abs(a['dpp'] - b['dpp']) < .005 else a['name']


def check(c, html, text):
    k = c['kind']; v = text.split('\n')[0]
    if BAD.search(text): return 'bad text (NaN/undefined/null) in answer'
    if k == 'coach':   # answer must show each named coach with his data.json letter; provisional coaches say so and are unranked
        C = {c['name']: c for c in D['coaches']}; P = {c['name']: c for c in D.get('pcoaches', [])}
        for n in c['coaches']:
            x = C.get(n) or P.get(n)
            if n not in text: return f'{n} missing from answer'
            if n in P and 'Provisional grade' not in text: return f'{n} is provisional but not labeled'
            if n in C and x['g'].get('all') and f"Official national grade" not in text: return f'{n} official grade missing'
            if x['g'].get('all') and x['g']['all'][0] not in text: return f"expected letter {x['g']['all'][0]} for {n}"
        for n in c.get('not', []):
            if n in text.split('\n')[0] + ' ': return f'wrong extra coach {n.strip()} in answer'
        return None
    if k == 'notcoach':
        return 'coach card shown for a non-coach question' if ('Official national grade' in text or 'Provisional grade' in text) else None
    if k == 'decline':
        return None if not (ANSWERED.search(text) or 'Official national grade' in text or 'Provisional grade' in text) else 'answered a question it should decline'
    if not ANSWERED.search(text): return 'no answer (expected one)'
    if k in ('compare', 'alias'):
        want = oracle_compare(c['teams'])
        if want == 'tie': return None if 'tied' in v else f'expected a tie'
        return None if want and v.startswith(want + ' ') else f'expected {want} to lead (data.json dpp)'
    if k == 'position':
        m = re.match(r'(?:For [^,]+, )?(.+?) (?:leads|ranks higher|has an eligible)', v)
        rows = re.findall(r'href="#p/([^"]+)"', html)
        lead = m.group(1) if m else None
        if 'not enough graded evidence' in v or 'effectively tied' in v: return None
        if not lead: return 'could not read the leader in the verdict'
        if c.get('teams') and lead not in c['teams']: return f'leader {lead} is not one of the two schools asked about'
        return None
    if k == 'starrate':
        for s in c['stars']:
            m = re.search(rf'{s}-star: ([0-9.]+)% drafted', text); want = float(D['meta']['sr'][s][1])
            if not m or abs(float(m.group(1)) - want) > 1e-9: return f'expected {s}-star {want}% drafted (data.json meta.sr)'
        return None
    if k == 'home':
        i = D['instate']; want = f"{100 * i['all'][0] / i['all'][1]:.1f}%"
        return None if want in text else f'expected in-state share {want} (data.json instate)'
    return 'unknown kind'


def main():
    fails = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1366, 'height': 900})
        pg.goto(BASE + '#home'); pg.wait_for_timeout(3500)
        n_asked = 0
        for c in BANK:
            if n_asked and n_asked % 9 == 0: pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(3000)
            pg.evaluate('localStorage.clear()')                       # the box allows 10 questions a day per browser
            n_asked += 1
            if not pg.is_hidden('#avpanel'): pg.click('#avclose')
            pg.click('#avtoggle')                                     # reopening refreshes the daily count
            pg.fill('#avquestion', c['q']); pg.click('#avsubmit'); pg.wait_for_timeout(1200)
            out = pg.query_selector('#avanswer'); html, text = out.inner_html(), out.inner_text().strip()
            why = check(c, html, text)
            if why: fails.append((c['q'], why, text[:160].replace('\n', ' | ')))
        b.close()
    print(f'Ask Vetted bank: {len(BANK) - len(fails)} of {len(BANK)} passed')
    for f in fails: print('  FAIL', f)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
