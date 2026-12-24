"""Site-wide accuracy audit. Checks published facts against independent sources and the site's own rules.
Usage: python3 tests/accuracy_audit.py [SITE_DIR]   (default site/). Needs the workspace from engine/bootstrap (pool2.json,
nflverse draft picks). Prints confirmed problems with examples; exit code 1 if any check fails.
  1. Draft facts: every drafted player in the pool vs. the nflverse draft list (year, overall pick, name).
  2. Coach credit: every player on a coach's position lists was at that school while the coach was there.
  3. Duplicates: the same name, class and signing school more than once.
  4. Current head coaches: program pages vs. the coaching-carousel list (hires.json).
  5. Consistency: program letters run in order down the rankings; coach letters match their scores.
  6. Freshness: the dates the site states, and how old they are."""
import collections, csv, datetime, glob, json, os, re, sys, unicodedata

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'bootstrap'))
import privatize
POOL = '/home/claude/vetted-cfb/engine/data/pool2.json'
NFLV = '/home/claude/nfl/draft_picks.csv'
D = json.load(open(f'{SITE}/data.json'))
res = collections.OrderedDict()


def nn(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?', '', s); s = re.sub(r'\s*\(.*?\)', '', s)
    return re.sub(r'[^a-z]', '', s)


def add(name, problems, checked, note=''):
    res[name] = dict(checked=checked, problems=len(problems), examples=problems[:12], note=note)


# 1. draft facts vs nflverse
# Same player at the same pick and college, listed under another name by nflverse (checked Dec. 22, 2026). Anything else that
# differs is reported. 'unverified' entries still need a second source.
NAME_VARIANTS = {(2019, 39): 'Sean Murphy-Bunting', (2021, 61): "Carlos 'Boogie' Basham", (2007, 79): 'Mike Sims-Walker',
                 (2015, 248): 'Ryan Murphy', (2023, 182): "Tre'Vius Hodges-Tomlinson", (2022, 140): 'Zach Tom (nflverse: Zach Bako-Bewele; verified Dec. 22, engine/fixes/verified_dec22.json)'}
P = json.load(open(POOL))['players']
NV = {(int(r['season']), int(r['pick'])): r for r in csv.DictReader(open(NFLV))}
prob = []; n = 0
for r in P:
    if not r.get('draftYear'): continue
    n += 1; v = NV.get((r['draftYear'], r['overall']))
    if not v: prob.append(f"{r['name']} {r['draftYear']} #{r['overall']}: no such pick in nflverse"); continue
    a, b = nn(r['name']), nn(v['pfr_player_name'])
    la, lb = re.sub(r'[^a-z ]', '', (r['name'] or '').lower()).split()[-1:], re.sub(r'[^a-z ]', '', v['pfr_player_name'].lower()).split()[-1:]
    if a != b and la != lb and not (a in b or b in a) and (r['draftYear'], r['overall']) not in NAME_VARIANTS:
        prob.append(f"{r['name']} ({r['committedTo']} {r['year']}) shown as {r['draftYear']} #{r['overall']}, nflverse has {v['pfr_player_name']} ({v['college']})")
add('draft facts vs nflverse', prob, n, 'name mismatches at the same draft slot')

# 2. coach credit within tenure
# Coaches whose tenure continued outside FBS (CFBD lists FBS seasons only); sources in engine/fixes/verified_dec22.json.
VF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'fixes', 'verified_dec22.json')))
EXTRA = collections.defaultdict(list)
for t in VF['non_fbs_tenure']: EXTRA[(t['coach'], t['school'])].append((t['start'], t['end']))   # coach position files list each credited player and the school
C = {c['name']: c for c in D['coaches'] + D.get('pcoaches', [])}
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
prob = []; n = 0
for name, c in C.items():
    f = f'cp/{slug(name)}.json'   # coach position player lists: encrypted in site/_private since Dec. 23 (needs the data key)
    if not os.path.exists(os.path.join(SITE, '_private', f)): continue
    st = collections.defaultdict(list)
    for s in c.get('st') or []: st[s[0]].append((s[1], s[2]))
    for (cn, sc), v in EXTRA.items():
        if cn == name: st[sc] += v
    for g, rows in privatize.read_json(SITE, f).items():
        for x in rows:
            n += 1; nm, cls, school, dy = x[0], x[1], x[3], x[4]
            spans = st.get(school)
            if not spans: prob.append(f'{name}: {nm} ({cls}) credited at {school}, where he never coached'); continue
            last = (dy - 1) if dy else 2026
            if not any(a <= last and b >= cls for a, b in spans):
                prob.append(f'{name}: {nm} (class {cls}, {school}, last season {last}) outside his tenure {spans}')
add('coach credit within tenure', prob, n)

# 3. duplicates
cnt = collections.Counter((nn(r['name']), r['year'], r['committedTo']) for r in P)
prob = [f'{k[0]} {k[1]} {k[2]} x{v}' for k, v in cnt.items() if v > 1]
add('duplicate player records (name, class, school)', prob, len(P))

# 4. current head coaches vs the carousel list
H = json.load(open(f'{SITE}/hires.json')); ALIAS = {'Cal': 'California'}
PR = {p['name']: p for p in D['progs']}; prob = []
for h in H['hires']:
    s = ALIAS.get(h['school'], h['school'])
    if s in PR and PR[s].get('cur') != h['coach']: prob.append(f"{s}: site shows {PR[s].get('cur')}, carousel list says {h['coach']}")
for o in H.get('open', []):
    s = ALIAS.get(o['school'], o['school'])
    if s in PR and not str(PR[s].get('cur', '')).startswith('Open'): prob.append(f"{s}: open job, site shows {PR[s].get('cur')}")
add('current head coaches vs carousel list', prob, len(H['hires']) + len(H.get('open', [])), f"carousel list as of {H.get('asof')}")

# 5. consistency of letters
ORDER = ['S', 'A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D+', 'D', 'D-', 'F']
GC = [(99, 'S'), (96, 'A+'), (90, 'A'), (85, 'A-'), (80, 'B+'), (72, 'B'), (65, 'B-'), (58, 'C+'), (45, 'C'), (35, 'C-'), (27, 'D+'), (18, 'D'), (10, 'D-'), (0, 'F')]
pr = sorted([p for p in D['progs'] if p.get('g')], key=lambda p: -p['dpp']); prob = []
for a, b in zip(pr, pr[1:]):
    if ORDER.index(a['g']) > ORDER.index(b['g']): prob.append(f"{a['name']} {a['g']} ranked above {b['name']} {b['g']}")
cs = sorted([c for c in D['coaches'] if isinstance(c.get('g'), dict) and isinstance(c['g'].get('all'), list) and c['g']['all'][1] is not None],
            key=lambda c: -c['g']['all'][1])          # coach letters come from percentiles, so they must run in score order
for a, b in zip(cs, cs[1:]):
    if ORDER.index(a['g']['all'][0]) > ORDER.index(b['g']['all'][0]) and a['g']['all'][1] > b['g']['all'][1]:
        prob.append(f"{a['name']} {a['g']['all']} ranked above {b['name']} {b['g']['all']}")
add('letter grades consistent', prob, len(pr) + len(D['coaches']))

# 5b. coach stints (display) agree with the coach's records: same schools, same wins/losses, inside the overall span
prob = []; n = 0
for c in D['coaches'] + D.get('pcoaches', []):
    if 'stx' not in c: continue
    for s_ in c['st']:
        n += 1; xs = [x for x in c['stx'] if x[0] == s_[0]]
        if not xs: prob.append(f"{c['name']}: {s_[0]} missing from stints"); continue
        if (sum(x[3] for x in xs), sum(x[4] for x in xs)) != (s_[3], s_[4]): prob.append(f"{c['name']} {s_[0]}: stints {sum(x[3] for x in xs)}-{sum(x[4] for x in xs)} vs record {s_[3]}-{s_[4]}")
        if min(x[1] for x in xs) != s_[1] or max(x[2] for x in xs) != s_[2]: prob.append(f"{c['name']} {s_[0]}: stint years outside {s_[1]}-{s_[2]}")
add('coach stints match records', prob, n)

# 5b. position view (no letters since Dec. 23, 2026): expected draftees must add up to actual across all coaches at each
# position (average coach = 1.0), ranges must contain the observed ratio, and the page must not bring position letters back
prob = []; tot = {}; n = 0
for c in D['coaches']:
    for g, v in (c.get('pv') or {}).items():
        n += 1; t = tot.setdefault(g, [0, 0]); t[0] += v[2]; t[1] += v[3]
        if v[4] is not None and v[3] > 0 and not (v[4] - .005 <= v[2] / v[3] <= v[5] + .005): prob.append(f"{c['name']} {g}: ratio outside its range")
for g, (a_, e_) in tot.items():
    if not (.95 <= a_ / e_ <= 1.05): prob.append(f'{g}: drafted {a_:.0f} vs expected {e_:.0f} across coaches')
if 'posGrades(c).find' in open(f'{SITE}/index.html', encoding='utf-8').read(): prob.append('page still uses position letters')
add('position view calibrated', prob, n)

# 6. freshness
today = datetime.date.today(); prob = []
src = open(f'{SITE}/index.html', encoding='utf-8').read()
m = re.search(r"date:'([A-Z][a-z]+\.? \d+, \d{4})'", src)
fresh = dict(latest_whats_new=m.group(1) if m else None, carousel=D['meta'].get('carousel'), hires_asof=H.get('asof'))
if H.get('asof'):
    age = (today - datetime.date.fromisoformat(H['asof'])).days
    if age > 14: prob.append(f'coaching carousel list is {age} days old')
add('data freshness', prob, 1, json.dumps(fresh))

bad = 0
for k, v in res.items():
    flag = 'OK  ' if not v['problems'] else 'FAIL'; bad += bool(v['problems'])
    print(f"{flag} {k}: {v['problems']} problems in {v['checked']} checked {('· ' + v['note']) if v['note'] else ''}")
    for e in v['examples']: print('      ', e)
if '--json' in sys.argv: json.dump(res, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
sys.exit(1 if bad else 0)
