"""More team than talent (2026): roster talent, transfers included, vs schedule-adjusted results, Power 4 + Notre Dame.
Display only (not part of any grade). Inputs: CFBD 2026 rosters (ros_2026.json), official recruits.json (247Sports Composite
ratings), CFBD SRS 2026, CFBD FBS teams 2026, site season.json (records).
Talent = average 247 Composite rating of a team's 55 highest-rated players on its 2026 roster, wherever they signed out of
high school or JUCO. Results = CFBD SRS (point margin adjusted for schedule). 'vs talent' = SRS minus the SRS expected from
talent alone (straight-line fit across the 68 teams).
Roster-to-recruit match: CFBD recruit ID on the roster entry, else the same athlete ID with a matching last name, else a
unique full-name match (classes 2019+).
Usage: python3 talent_results.py <engine data dir> <ros_2026.json> <srs_2026.json> <fbs_teams_2026.json> <season.json> <out talent26.json>"""
import json, sys, re, unicodedata, collections, statistics as st
D, ROS, SRS, TM, SZ, OUT = sys.argv[1:7]
R = json.load(open(D + '/recruits.json'))
def nn(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?', '', s); return re.sub(r'[^a-z]', '', s)
byid = {str(r['id']): r for r in R}; byath = collections.defaultdict(list); byname = collections.defaultdict(list)
for r in R:
    if r.get('athleteId'): byath[str(r['athleteId'])].append(r)
    if r['year'] >= 2019: byname[nn(r['name'])].append(r)
T = json.load(open(TM)); CONF = {t['school']: t['conference'] for t in T}; CONF['Notre Dame'] = 'Independent'
P4 = [k for k, v in CONF.items() if v in ('SEC', 'Big Ten', 'ACC', 'Big 12')] + ['Notre Dame']
out = collections.defaultdict(list); how = collections.Counter()
for x in json.load(open(ROS)):
    if x['team'] not in P4: continue
    nm = f"{x.get('firstName','')} {x.get('lastName','')}"; rec = None
    for q in x.get('recruitIds') or []:
        if str(q) in byid: rec = byid[str(q)]; how['recruit id'] += 1; break
    if not rec and str(x['id']) in byath:
        c = [r for r in byath[str(x['id'])] if nn(x.get('lastName', '')) and nn(x.get('lastName', '')) in nn(r['name'])]
        if c: rec = max(c, key=lambda r: (r['recruitType'] == 'HighSchool', r['year'])); how['athlete id'] += 1
    if not rec:
        c = byname.get(nn(nm), [])
        own = [r for r in c if r['committedTo'] == x['team']]
        if len(own) == 1: rec = own[0]
        elif len({(r['year'], r['committedTo']) for r in c}) == 1: rec = c[0]
        if rec: how['name'] += 1
    if not rec: how['no recruiting record'] += 1; continue
    if rec.get('rating'): out[x['team']].append((rec['rating'], rec['committedTo'] == x['team'], nm, rec['committedTo'], rec['year'], rec.get('stars')))
S = {s['team']: s['rating'] for s in json.load(open(SRS))}; G = json.load(open(SZ))['t']
N = 55; rows = []
for t in P4:
    v = sorted(out[t], key=lambda p: -p[0])[:N]
    rows.append(dict(t=t, c=CONF[t], tal=sum(p[0] for p in v) / len(v), tr=sum(1 for p in v if not p[1]), srs=S[t], w=G[t][0], l=G[t][1],
                     top=[[p[2], p[3], round(p[0], 4), p[5]] for p in v if not p[1]][:8]))
x = [r['tal'] for r in rows]; y = [r['srs'] for r in rows]; mx, my = st.mean(x), st.mean(y)
b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x); a0 = my - b * mx
corr = sum((a - mx) * (c - my) for a, c in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((c - my) ** 2 for c in y)) ** .5
for q in rows: q['res'] = round(q['srs'] - (a0 + b * q['tal']), 1); q['tal'] = round(q['tal'], 4)
for k, nm in (('tal', 'rt'), ('srs', 'rs')):
    for i, q in enumerate(sorted(rows, key=lambda q: -q[k])): q[nm] = i + 1
json.dump(dict(v=1, asof=json.load(open(SZ))['asof'], N=N, corr=round(corr, 3), a=a0, b=b, match=dict(how), rows=rows), open(OUT, 'w'), separators=(',', ':'))
print('talent26.json', len(rows), 'teams, corr', round(corr, 3), dict(how))
