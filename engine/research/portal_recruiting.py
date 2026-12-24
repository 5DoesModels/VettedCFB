"""Research (no site change): does a big portal haul lift a school's next high school class?
JC Dec. 9 (Texas Tech "inverse NBA rebuild" argument).

Unit: FBS team-season Y, 2021-2026 (portal era).
  Portal haul in Y: CFBD portal entries with that school as destination, portal season Y (count, and count of 4-5 star transfers).
  Winning in Y: CFBD coach seasons (2021-2025); 2026 from site/season.json (regular season + title games so far).
  Outcome: the high school class recruited DURING season Y = class Y+1 (early signing in December of Y).
    Class strength = sum of the 25 best HS signee ratings (247 Composite via CFBD; same "class score" as the Roster Center),
    turned into a percentile among FBS schools that year (classes differ in size year to year).
    2027 class = commitments as of Nov. 30, 2026 (site/roster27.json), so provisional.
  Baseline: the same school's classes Y-1 and Y (both signed before season Y was played).
  Change = class Y+1 percentile minus baseline percentile.
Not measured: money. Transfer counts are not NIL spending; no figures are invented.
Usage: python3 portal_recruiting.py <engine data dir> <site dir> <out json>"""
import json, sys, collections, statistics as st
import numpy as np
D, SITE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.load(open(D + '/portal.json')); C = json.load(open(D + '/coaches.json')); R = json.load(open(D + '/recruits.json'))
S = json.load(open(SITE + '/season.json')); R27 = json.load(open(SITE + '/roster27.json'))
if 'c' not in next(iter(R27['teams'].values())):   # Dec. 23: player lists are private (engine/bootstrap/privatize.py)
    import os, re; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bootstrap')); import privatize
    for t, v in R27['teams'].items(): v.update(privatize.read_json(SITE, 'r27/' + privatize.slug(t) + '.json'))

inc = collections.Counter(); inc4 = collections.Counter()
for x in P:
    d = x.get('destination')
    if not d: continue
    inc[(x['season'], d)] += 1
    if (x.get('stars') or 0) >= 4: inc4[(x['season'], d)] += 1

W = collections.defaultdict(lambda: [0, 0])
for c in C:
    for s in c['seasons']:
        if 2018 <= s['year'] <= 2025 and s['games']:
            W[(s['year'], s['school'])][0] += s['wins']; W[(s['year'], s['school'])][1] += s['losses']
for t, (w, l) in S['t'].items(): W[(2026, t)] = [w, l]
hc = {}
for c in C:
    for s_ in c['seasons']:
        if s_['games'] and (s_['year'], s_['school']) not in hc or (s_['games'] and s_['games'] > hc[(s_['year'], s_['school'])][1]):
            hc[(s_['year'], s_['school'])] = (c['firstName'] + ' ' + c['lastName'], s_['games'])
fbs = {t for (y, t), (w, l) in W.items() if y >= 2021 and w + l >= 8}

rat = collections.defaultdict(list)
for r in R:
    if r['recruitType'] == 'HighSchool' and r.get('committedTo') and 2019 <= r['year'] <= 2026:
        rat[(r['year'], r['committedTo'])].append(r.get('rating') or 0)
for t, v in R27['teams'].items():
    rat[(2027, t)] = [c[3] or 0 for c in v['c']]
score = {k: sum(sorted(v, reverse=True)[:25]) for k, v in rat.items()}
pct = {}
for y in range(2019, 2028):
    g = sorted(((score.get((y, t), 0)), t) for t in fbs)
    n = len(g)
    for i, (s, t) in enumerate(g): pct[(y, t)] = 100 * i / (n - 1)
rank = {}
for y in range(2019, 2028):
    g = sorted(fbs, key=lambda t: -score.get((y, t), 0))
    for i, t in enumerate(g): rank[(y, t)] = i + 1

rows = []
for (y, t), (w, l) in W.items():
    if not (2021 <= y <= 2026) or t not in fbs or w + l < 8: continue
    pw = W.get((y - 1, t)); pwp = pw[0] / sum(pw) if pw and sum(pw) >= 8 else None
    base = (pct[(y - 1, t)] + pct[(y, t)]) / 2
    rows.append(dict(y=y, t=t, n=inc.get((y, t), 0), n4=inc4.get((y, t), 0), wp=w / (w + l), w=w, l=l, pwp=pwp,
                     newc=int(y <= 2025 and (y - 1, t) in hc and (y, t) in hc and hc[(y - 1, t)][0] != hc[(y, t)][0]),
                     base=base, nxt=pct[(y + 1, t)], d=pct[(y + 1, t)] - base))

def ols(rows, cols):
    X = np.array([[1] + [r[c] for c in cols] for r in rows]); yv = np.array([r['d'] for r in rows])
    b, *_ = np.linalg.lstsq(X, yv, rcond=None)
    res = yv - X @ b; s2 = res @ res / (len(yv) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return {c: [round(float(b[i + 1]), 3), round(float(se[i + 1]), 3)] for i, c in enumerate(cols)}, len(rows)

full = [r for r in rows if r['pwp'] is not None]
for r in full: r['dwp'] = r['wp'] - r['pwp']
m1 = ols(full, ['n']); m2 = ols(full, ['n', 'wp']); m3 = ols(full, ['n', 'n4', 'wp', 'dwp'])
done = [r for r in full if r['y'] <= 2025]; m4 = ols(done, ['n', 'n4', 'wp', 'dwp'])
m5 = ols(done, ['n', 'wp', 'base', 'newc']); m6 = ols(full, ['n', 'wp', 'base'])
bc = collections.Counter()
for (y, t), v in rat.items(): bc[(y, t)] = sum(1 for x in v if x >= .89)
bcr = {}
for y in range(2019, 2028):
    g = sorted(fbs, key=lambda t: -bc[(y, t)])
    for i, t in enumerate(g): bcr[(y, t)] = (bc[(y, t)], 1 + sum(1 for u in fbs if bc[(y, u)] > bc[(y, t)]))

def grp(G):
    if not G: return None
    return dict(k=len(G), d=round(st.mean(r['d'] for r in G), 1), up=round(100 * sum(r['d'] > 0 for r in G) / len(G)),
                base=round(st.mean(r['base'] for r in G), 1), wp=round(100 * st.mean(r['wp'] for r in G), 1))
cut = {y: sorted((r['n'] for r in rows if r['y'] == y), reverse=True)[max(0, len([r for r in rows if r['y'] == y]) // 10 - 1)] for y in range(2021, 2027)}
big = [r for r in rows if r['n'] >= cut[r['y']]]; rest = [r for r in rows if r['n'] < cut[r['y']]]
groups = dict(top10pct_portal=grp(big), others=grp(rest),
              big_and_won=grp([r for r in big if r['wp'] >= .75]), big_not_won=grp([r for r in big if r['wp'] < .75]),
              others_won=grp([r for r in rest if r['wp'] >= .75]), others_not_won=grp([r for r in rest if r['wp'] < .75]))
# Biggest single-season rises in winning (+.25 win %) split by portal size
jump = [r for r in full if r['dwp'] >= .25]
groups['win_jump_big_portal'] = grp([r for r in jump if r['n'] >= 25]); groups['win_jump_small_portal'] = grp([r for r in jump if r['n'] < 25])

tt = []
for y in range(2019, 2028):
    w = W.get((y, 'Texas Tech'))
    tt.append(dict(y=y, n=inc.get((y, 'Texas Tech'), 0), n4=inc4.get((y, 'Texas Tech'), 0), rec=w, cls=round(score.get((y, 'Texas Tech'), 0), 2),
                   rank=rank.get((y, 'Texas Tech')), pct=round(pct.get((y, 'Texas Tech'), 0), 1),
                   hs=len(rat.get((y, 'Texas Tech'), [])), hs4=bcr[(y, 'Texas Tech')], avg=round(st.mean(rat[(y, 'Texas Tech')]), 4) if rat.get((y, 'Texas Tech')) else None))
tops = sorted(big, key=lambda r: -r['d'])
out = dict(note=__doc__.split('Usage')[0], n=len(rows), cuts=cut, models=dict(controls_base_newcoach_thru2025=m5, controls_base_all=m6, portal_only=m1, portal_win=m2, full=m3, full_through_2025=m4),
           groups=groups, texas_tech=tt,
           big_rows=[[r['y'], r['t'], r['n'], r['n4'], f"{r['w']}-{r['l']}", round(r['base']), round(r['nxt']), round(r['d'])] for r in sorted(big, key=lambda r: (r['y'], -r['n']))])
json.dump(out, open(OUT, 'w'), indent=1)
print(json.dumps(dict(n=out['n'], cuts=cut, models=out['models'], groups=groups), indent=1))
for r in tt: print(r)
print('top rises among big portal teams:', [[r['y'], r['t'], r['n'], f"{r['w']}-{r['l']}", round(r['d'])] for r in tops[:12]])
print('bottom:', [[r['y'], r['t'], r['n'], f"{r['w']}-{r['l']}", round(r['d'])] for r in tops[-10:]])
