"""Raw-data exposure check (Dec. 23, 2026): no publicly served file may carry player-level recruiting data in bulk.

Usage: python3 tests/exposure_check.py SITE_DIR [URL]
  Static part: every file outside SITE_DIR/_private (the generated coach/ and program/ SEO pages and index.html excepted)
    must have at most 300 distinct player names, and no bulk composite ratings or hometowns.
  With URL (the local or live Worker): /_private/ paths must not be served, no API answer may exceed 200 player rows or return a
    whole shard of unrelated rows, and 400 rapid requests must trip the rate limit (429).
Player names come from the encrypted SITE_DIR/_private/names/ list (engine/bootstrap/privatize.py; needs the data key)."""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
URL = (sys.argv[2].rstrip('/') + '/') if len(sys.argv) > 2 else None
MAXN, MAXROWS = 300, 200
bad = []

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'bootstrap'))
import privatize   # decrypts the private names list (needs the data key)
if not os.path.exists(os.path.join(SITE, '_private', 'names', 'meta.json')):
    sys.exit('FAIL: no _private/names (run engine/bootstrap/privatize.py first)')
NAMES = set(n for n in privatize.read_names(SITE) if len(n) >= 5 and ' ' in n)
STR = re.compile(r'"((?:[^"\\]|\\.){5,60})"')
RATING = re.compile(r'(?<![\d.])0\.[5-9]\d{3}(?!\d)')
HOMETOWN = re.compile(r'"[A-Z][A-Za-z .\'-]{1,30}, [A-Z]{2}"|"[A-Z]{2}",\s*"[A-Z][A-Za-z .\'-]{1,30}"')
SKIP_DIRS = {'_private', 'coach', 'program'}

def strings(s, is_json):
    """Every string value and key in a JSON file (keys like 'Name|2019' split on '|'); quoted strings otherwise."""
    if not is_json: return set(STR.findall(s))
    out = set()
    def walk(o):
        if isinstance(o, str): out.update(o.split('|'))
        elif isinstance(o, list): [walk(x) for x in o]
        elif isinstance(o, dict):
            for k, v in o.items(): out.update(k.split('|')); walk(v)
    try: walk(json.loads(s))
    except ValueError: return set(STR.findall(s))
    return out

checked = 0
for root, dirs, files in os.walk(SITE):
    rel = os.path.relpath(root, SITE)
    if rel.split(os.sep)[0] in SKIP_DIRS:
        dirs[:] = []
        continue
    for f in files:
        p = os.path.join(root, f)
        if os.path.relpath(p, SITE) == 'index.html' or not f.endswith(('.json', '.txt', '.csv', '.js', '.xml', '.html', '.bin')):
            continue
        s = open(p, encoding='utf-8', errors='ignore').read()
        checked += 1
        found = strings(s, f.endswith('.json')) & NAMES
        r, h = len(RATING.findall(s)), len(HOMETOWN.findall(s))
        name = os.path.relpath(p, SITE)
        if len(found) > MAXN: bad.append(f'{name}: {len(found)} distinct player names (max {MAXN})')
        if r > MAXN: bad.append(f'{name}: {r} composite-rating values')
        if h > MAXN: bad.append(f'{name}: {h} hometown values')
print(f'static: {checked} public files checked against {len(NAMES):,} player names')

def get(path, raw=False):
    req = urllib.request.Request(URL + path.lstrip('/'), headers={'user-agent': 'vetted-exposure-check'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            b = r.read()
            return r.status, (b if raw else json.loads(b or b'null')), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, None, dict(e.headers)

def rows_of(j):
    """Largest list (or id-keyed map) of player rows anywhere in an API answer. A player row is a list or object that
    carries a player name; group totals (programs, coaches) are aggregates and do not count."""
    def is_player(x):
        if isinstance(x, list): return any(isinstance(v, str) and v in NAMES for v in x)
        if isinstance(x, dict): return isinstance(x.get('n'), str) and x['n'] in NAMES
        return False
    best = 0
    def walk(o):
        nonlocal best
        if isinstance(o, list):
            best = max(best, sum(1 for x in o if is_player(x))); [walk(x) for x in o]
        elif isinstance(o, dict):
            if o and all(re.fullmatch(r'\d+', k) for k in o): best = max(best, sum(1 for v in o.values() if is_player(v)))
            [walk(v) for v in o.values()]
    walk(j); return best

if URL:
    for p in ['_private/names/0.txt', '_private/t/search/h.json', '_private/pl/0.json', '_private/', '_private/../_private/names/0.txt', '%5Fprivate/names/0.txt', '_PRIVATE/pl/0.json',
              'search.json', 'players.json', 'tags.json', 'f/QB.json', 'cp/kirby-smart.json', 'pred.json', 'tr.json', 'juco.json', 'lb.json', 'dp4.json']:
        st, j, _ = get(p, raw=True)
        if st == 200 and (p.startswith(('_private', '%5F')) or p.endswith('.json') and p not in ('pred.json', 'tags.json')):
            bad.append(f'/{p} is served (HTTP 200)')
    # every endpoint, with parameters chosen to ask for as much as possible
    probes = ['api/search?q=aaa', 'api/search?q=smith', 'api/players?ids=' + ','.join(str(i) for i in range(0, 4000, 10)),
              'api/plist?n=100000', 'api/plist?n=100000&off=0&q=a', 'api/plist?s=Alabama&n=5000', 'api/class?s=Alabama&y=2017',
              'api/finder?pos=&star=&y0=2002&y1=2026&fcs=1', 'api/finder/rows?pos=&star=&y0=2002&y1=2026&fcs=1&k=Alabama&n=100000',
              'api/lb?pos=&star=&y0=2002&y1=2023', 'api/juco?y0=2002&y1=2023', 'api/tr?y0=2021&y1=2025', 'api/pred?c=2026&n=100000',
              'api/predcard?i=1', 'api/r27?t=Alabama', 'api/dp4?s=Houston', 'api/cp?c=Nick%20Saban', 'api/nfl', 'api/nfl/schools?y0=2003&y1=2026&sort=np',
              'api/nfl/school?k=Alabama', 'api/wall', 'api/player?n=Cam%20Ward&y=2020&g=QB']
    for p in probes:
        st, j, h = get(p)
        if st != 200 or not isinstance(j, dict):
            bad.append(f'/{p}: HTTP {st}'); continue
        n = rows_of(j)
        if n > MAXROWS: bad.append(f'/{p}: {n} rows (max {MAXROWS})')
        if 'noindex' not in h.get('x-robots-tag', h.get('X-Robots-Tag', '')): bad.append(f'/{p}: no x-robots-tag noindex')
    # a search must return only matching names, never a shard's worth of unrelated rows
    st, j, _ = get('api/search?q=zzqx')
    if st == 200 and j and j.get('p'): bad.append(f'/api/search?q=zzqx returned {len(j["p"])} unrelated rows')
    st, j, _ = get('api/class?s=Iowa&y=2015')
    if st == 200 and j and any(r[1] != 2015 for r in j.get('p', [])): bad.append('/api/class returned rows from other classes')
    st, j, _ = get('api/players?ids=' + ','.join(str(i) for i in range(1000)))
    if st == 200 and j and len(j.get('p', {})) > 60: bad.append('/api/players returned more than 60 records')
    # limiter: 400 rapid requests must produce a 429
    hit = False
    for i in range(400):
        st, _, _ = get(f'api/search?q=smi{i % 7}')
        if st == 429: hit = True; break
    if not hit: bad.append('400 rapid requests did not produce a 429')
    else: print(f'limiter: 429 after {i + 1} rapid requests')
    time.sleep(0)

for b in bad: print('FAIL', b)
print('exposure_check:', 'FAIL' if bad else 'PASS', f'({len(bad)} problems)')
sys.exit(1 if bad else 0)
