"""Playoff breakdown (JC Dec. 9, 2026): how every College Football Playoff roster was built, 2014-2026, and what history says.
No grade; descriptive only (no odds, no picks).

Roster = CFBD team roster for that season. A player is matched to his recruiting record through the roster's recruit IDs.
  Homegrown   = signed with this school out of high school (or prep school).
  Transfer    = on another college's roster in an earlier season, or signed out of high school with another school.
  JUCO        = signed with this school out of junior college.
  No record   = no recruiting record (walk-ons and players the recruiting data misses). If the roster has no recruit ID,
                we match on exact name when the recruit's committed school is in that player's own roster history.
  Blue-chip share = 4- and 5-star players among players with a high school star rating (the usual "blue-chip ratio").
Drafted later = picked in an NFL draft after that season (CFBD draft, matched on the college athlete ID); recent seasons are incomplete.
Contributors (2019 on, all positions) = players with a recorded stat in at least 4 games that season (CFBD box scores);
  CFBD has no defensive box-score stats before 2019, so the back-test uses whole rosters.
Usage: playoff.py <engine data dir> <ros dir> <raw box dir> <site data.json> <out json>"""
import json, sys, glob, collections, statistics as st, math
D, RD, BX, SD, OUT = sys.argv[1:6]

# Playoff fields and how far each team went (CFP results; sourced in the notes below)
F = {
 2014: {'Ohio State': 'Champion', 'Oregon': 'Final', 'Alabama': 'Semifinal', 'Florida State': 'Semifinal'},
 2015: {'Alabama': 'Champion', 'Clemson': 'Final', 'Michigan State': 'Semifinal', 'Oklahoma': 'Semifinal'},
 2016: {'Clemson': 'Champion', 'Alabama': 'Final', 'Ohio State': 'Semifinal', 'Washington': 'Semifinal'},
 2017: {'Alabama': 'Champion', 'Georgia': 'Final', 'Clemson': 'Semifinal', 'Oklahoma': 'Semifinal'},
 2018: {'Clemson': 'Champion', 'Alabama': 'Final', 'Notre Dame': 'Semifinal', 'Oklahoma': 'Semifinal'},
 2019: {'LSU': 'Champion', 'Clemson': 'Final', 'Ohio State': 'Semifinal', 'Oklahoma': 'Semifinal'},
 2020: {'Alabama': 'Champion', 'Ohio State': 'Final', 'Clemson': 'Semifinal', 'Notre Dame': 'Semifinal'},
 2021: {'Georgia': 'Champion', 'Alabama': 'Final', 'Michigan': 'Semifinal', 'Cincinnati': 'Semifinal'},
 2022: {'Georgia': 'Champion', 'TCU': 'Final', 'Michigan': 'Semifinal', 'Ohio State': 'Semifinal'},
 2023: {'Michigan': 'Champion', 'Washington': 'Final', 'Texas': 'Semifinal', 'Alabama': 'Semifinal'},
 2024: {'Ohio State': 'Champion', 'Notre Dame': 'Final', 'Texas': 'Semifinal', 'Penn State': 'Semifinal',
        'Oregon': 'Quarterfinal', 'Georgia': 'Quarterfinal', 'Boise State': 'Quarterfinal', 'Arizona State': 'Quarterfinal',
        'Tennessee': 'First round', 'Indiana': 'First round', 'SMU': 'First round', 'Clemson': 'First round'},
 2025: {'Indiana': 'Champion', 'Miami': 'Final', 'Oregon': 'Semifinal', 'Ole Miss': 'Semifinal',
        'Ohio State': 'Quarterfinal', 'Georgia': 'Quarterfinal', 'Texas Tech': 'Quarterfinal', 'Alabama': 'Quarterfinal',
        'Oklahoma': 'First round', 'Texas A&M': 'First round', 'Tulane': 'First round', 'James Madison': 'First round'},
 2026: {'Georgia': 1, 'Utah': 2, 'Notre Dame': 3, 'Wake Forest': 4, 'Texas': 5, 'Tennessee': 6, 'Miami': 7, 'BYU': 8,
        'Indiana': 9, 'Texas Tech': 10, 'Iowa': 11, 'Boise State': 12},
}
SEED = {2024: {'Oregon': 1, 'Georgia': 2, 'Boise State': 3, 'Arizona State': 4, 'Texas': 5, 'Penn State': 6, 'Notre Dame': 7,
               'Ohio State': 8, 'Tennessee': 9, 'Indiana': 10, 'SMU': 11, 'Clemson': 12},
        2025: {'Indiana': 1, 'Ohio State': 2, 'Georgia': 3, 'Texas Tech': 4, 'Oregon': 5, 'Ole Miss': 6, 'Texas A&M': 7,
               'Oklahoma': 8, 'Alabama': 9, 'Miami': 10, 'Tulane': 11, 'James Madison': 12}}
RANKR = {'Champion': 5, 'Final': 4, 'Semifinal': 3, 'Quarterfinal': 2, 'First round': 1}

_RECS = json.load(open(D + '/recruits.json'))
REC = {r['id']: r for r in _RECS if r.get('id')}
# Fallback (Dec. 10): CFBD rosters often carry no recruit ID (BYU 2026: 53 of 76 "no record" players were in the recruiting data).
# Match on exact name when the recruit's committed school appears in that player's own roster history; skip ambiguous names.
NAME = collections.defaultdict(list)
for r in _RECS: NAME[(r.get('name') or '').lower().replace('.', '').strip()].append(r)
DR = collections.defaultdict(list)
for d in json.load(open(D + '/draft.json')):
    if d.get('collegeAthleteId'): DR[str(d['collegeAthleteId'])].append(d)
ROS = {}; HIST = collections.defaultdict(list)
for f in sorted(glob.glob(RD + '/ros_*.json')):
    y = int(f[-9:-5]); ROS[y] = json.load(open(f))
    for x in ROS[y]: HIST[str(x['id'])].append((y, x['team']))

def games(y):
    """games with a recorded stat per (athleteId, team), from raw box scores; team game counts."""
    g = collections.Counter(); tg = collections.Counter()
    for f in glob.glob(f'{BX}/gp_{y}_*.json'):
        for gm in json.load(open(f)):
            for t in gm['teams']:
                tg[t['team']] += 1; seen = set()
                for c in t['categories']:
                    for ty in c['types']:
                        for a in ty['athletes']:
                            if a.get('id') and a['id'] not in seen: seen.add(a['id'])
                for a in seen: g[(a, t['team'])] += 1
    return g, tg

def profile(y, team, G=None):
    P = [x for x in ROS[y] if x['team'] == team]
    out = collections.Counter(); stars = collections.Counter(); rat = []; drafted = []; contrib = collections.Counter()
    for x in P:
        q = str(x['id']); r = None
        for rid in (x.get('recruitIds') or []):
            if rid in REC: r = REC[rid]; break
        if r is None:
            nm = f"{x.get('firstName','')} {x.get('lastName','')}".lower().replace('.', '').strip()
            mine = {t for (_, t) in HIST[q]}
            c = [z for z in NAME.get(nm, []) if (z.get('year') or 0) <= y and z.get('committedTo') in mine]
            if len(c) == 1: r = c[0]
        earlier = [t for (yy, t) in HIST[q] if yy < y and t != team]
        if r is None: o = 'none'
        elif earlier or (r.get('committedTo') and r['committedTo'] != team and r['recruitType'] != 'JUCO'): o = 'transfer'
        elif r['recruitType'] == 'JUCO': o = 'juco'
        else: o = 'home'
        out[o] += 1
        hs = r and r['recruitType'] in ('HighSchool', 'PrepSchool')
        if hs:
            s = r.get('stars') or 0; stars[min(s, 5)] += 1
            if r.get('rating'): rat.append(r['rating'])
        dd = [d for d in DR.get(q, []) if d['year'] > y]
        if dd:
            d = min(dd, key=lambda d: d['overall']); drafted.append([f"{x['firstName']} {x['lastName']}", d['year'], d['round'], d['overall'], (r or {}).get('stars'), o])
        if G is not None and G[0].get((q, team), 0) >= 4: contrib[o] += 1; contrib['_n'] += 1; contrib['_bc'] += int(bool(hs and (r.get('stars') or 0) >= 4)); contrib['_hs'] += int(bool(hs))
    nhs = sum(stars.values()); n = len(P)
    res = dict(y=y, t=team, n=n, home=out['home'], transfer=out['transfer'], juco=out['juco'], none=out['none'],
               s5=stars[5], s4=stars[4], s3=stars[3], s2=stars[2] + stars[1] + stars[0], nhs=nhs,
               bc=round(100 * (stars[5] + stars[4]) / nhs, 1) if nhs else None, avg=round(st.mean(rat), 4) if rat else None,
               tr=round(100 * out['transfer'] / max(1, n - out['none']), 1),
               dr=len(drafted), dr1=sum(1 for d in drafted if d[2] == 1), dr23=sum(1 for d in drafted if d[4] and d[4] <= 3),
               drl=sorted(drafted, key=lambda d: d[3])[:12])
    if G is not None and contrib['_n']:
        res['c'] = dict(n=contrib['_n'], home=contrib['home'], transfer=contrib['transfer'], juco=contrib['juco'], none=contrib['none'],
                        bc=round(100 * contrib['_bc'] / max(1, contrib['_hs']), 1), tr=round(100 * contrib['transfer'] / max(1, contrib['_n'] - contrib['none']), 1))
    return res

# FBS teams each season (teams with a full roster that appear in our coach data)
S = json.load(open(SD))
FBS = {}
for y in range(2014, 2027):
    teams = collections.Counter(x['team'] for x in ROS[y])
    FBS[y] = sorted(t for t, c in teams.items() if c >= 70)
ALL = {}; GM = {}
for y in range(2014, 2027):
    G = games(y) if y >= 2019 else None; GM[y] = G
    for t in FBS[y]:
        if G is not None and G[1].get(t, 0) < 8: continue
        ALL[(y, t)] = profile(y, t, G)
for y, tm in F.items():
    for t in tm:
        if (y, t) not in ALL: ALL[(y, t)] = profile(y, t, GM.get(y))
# keep FBS-sized teams only for comparisons: drop FCS rosters by requiring a CFBD box-score presence or a playoff team
fbsset = set()
for c in S['coaches']:
    for s_ in c.get('st', []):
        for y in range(s_[1], s_[2] + 1): fbsset.add((y, s_[0]))
for c in S.get('pcoaches', []):
    for s_ in c.get('st', []):
        for y in range(s_[1], s_[2] + 1): fbsset.add((y, s_[0]))
def isfbs(y, t): return (y, t) in fbsset or (min(y, 2025), t) in fbsset or t in F.get(y, {})

def pct(vals, v):
    vals = [x for x in vals if x is not None]
    return round(100 * sum(1 for x in vals if x < v) / max(1, len(vals))) if v is not None else None
rows = []
for (y, t), p in ALL.items():
    if not isfbs(y, t): continue
    yrs = [q for (yy, tt), q in ALL.items() if yy == y and isfbs(yy, tt)]
    p['bcp'] = pct([q['bc'] for q in yrs], p['bc']); p['trp'] = pct([q['tr'] for q in yrs], p['tr'])
    p['cfp'] = F.get(y, {}).get(t); p['seed'] = SEED.get(y, {}).get(t) or (F[y].get(t) if y == 2026 else None)
    rows.append(p)

def summ(G):
    G = [g for g in G if g['bc'] is not None]
    return dict(k=len(G), bc=round(st.mean(g['bc'] for g in G), 1), bcmin=min(g['bc'] for g in G), tr=round(st.mean(g['tr'] for g in G), 1),
                dr=round(st.mean(g['dr'] for g in G), 1), dr23=round(st.mean(g['dr23'] for g in G), 1), home=round(st.mean(100 * g['home'] / max(1, g['n'] - g['none']) for g in G), 1))
hist = [r for r in rows if r['cfp'] and r['y'] <= 2025]
champs = [r for r in hist if r['cfp'] == 'Champion']; finals = [r for r in hist if r['cfp'] in ('Champion', 'Final')]
fbsall = [r for r in rows if not r['cfp'] and r['y'] <= 2025]
by_year = []
for y in range(2014, 2027):
    Y = [r for r in rows if r['y'] == y]
    by_year.append(dict(y=y, fbs_tr=round(st.mean(r['tr'] for r in Y if not r['cfp']), 1), cfp_tr=round(st.mean(r['tr'] for r in Y if r['cfp']), 1),
                        fbs_bc=round(st.mean(r['bc'] for r in Y if not r['cfp'] and r['bc'] is not None), 1), cfp_bc=round(st.mean(r['bc'] for r in Y if r['cfp'] and r['bc'] is not None), 1),
                        champ=next((r['t'] for r in Y if r['cfp'] == 'Champion'), None),
                        champ_tr=next((r['tr'] for r in Y if r['cfp'] == 'Champion'), None), champ_bc=next((r['bc'] for r in Y if r['cfp'] == 'Champion'), None)))
# does roster build line up with how far teams went? (12-team era + 4-team era separately)
def corr(G, a, b):
    xs = [g[a] for g in G]; ys = [RANKR[g['cfp']] for g in G]
    mx, my = st.mean(xs), st.mean(ys); sx = math.sqrt(sum((x - mx) ** 2 for x in xs)); sy = math.sqrt(sum((v - my) ** 2 for v in ys))
    return round(sum((x - mx) * (v - my) for x, v in zip(xs, ys)) / (sx * sy), 2) if sx and sy else None
twelve = [r for r in hist if r['y'] >= 2024]
# 2026 field: nearest past playoff teams on blue-chip share, transfer share and average rating
def z(v, vals): m = st.mean(vals); s = st.pstdev(vals) or 1; return (v - m) / s
H = [r for r in hist if r['bc'] is not None and r['avg']]
BCs = [r['bc'] for r in H]; TRs = [r['tr'] for r in H]; AVs = [r['avg'] for r in H]
field = []
for t, seed in F[2026].items():
    p = next(r for r in rows if r['y'] == 2026 and r['t'] == t)
    if p['bc'] is not None and p['avg']:
        d = sorted(H, key=lambda h: (z(h['bc'], BCs) - z(p['bc'], BCs)) ** 2 + (z(h['tr'], TRs) - z(p['tr'], TRs)) ** 2 + (z(h['avg'], AVs) - z(p['avg'], AVs)) ** 2)
        p['like'] = [[h['y'], h['t'], h['cfp'], h['bc'], h['tr']] for h in d[:3]]
    p['below_all_champs'] = p['bc'] is not None and p['bc'] < min(c['bc'] for c in champs)
    field.append(p)
out = dict(note=__doc__.split('Usage')[0], field=sorted(field, key=lambda p: p['seed']), hist=sorted(hist, key=lambda r: (r['y'], -RANKR[r['cfp']])),
           champs=summ(champs), finalists=summ(finals), playoff=summ(hist), fbs=summ(fbsall), by_year=by_year,
           corr=dict(bc_all=corr(hist, 'bc', 'cfp'), tr_all=corr(hist, 'tr', 'cfp'), bc_12=corr(twelve, 'bc', 'cfp'), tr_12=corr(twelve, 'tr', 'cfp'), avg_all=corr([h for h in hist if h['avg']], 'avg', 'cfp')),
           champ_list=[[c['y'], c['t'], c['bc'], c['tr'], c['dr'], c['dr23']] for c in sorted(champs, key=lambda c: c['y'])])
json.dump(out, open(OUT, 'w'), separators=(',', ':'))
print(json.dumps({k: out[k] for k in ('champs', 'finalists', 'playoff', 'fbs', 'corr')}, indent=0))
for b in by_year: print(b)
for p in out['field']: print(p['seed'], p['t'], 'bc', p['bc'], 'pct', p['bcp'], 'tr', p['tr'], 'home', p['home'], 'n', p['n'], 'none', p['none'], 'c', p.get('c'), 'like', p.get('like'), 'below champs', p['below_all_champs'])
for c in out['champ_list']: print('champ', c)
