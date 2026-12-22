"""Build /root/cfbd_pull/box_YYYY.json from the cached raw game stats in /home/claude/foundation/raw_box/ instead of
calling the API a second time. Same aggregation as engine/pull_box.py (regular weeks 1-16 plus postseason week 1,
games with a recorded stat and the same usage counts), so the output is identical to a fresh pull_box run.
Usage: python3 engine/bootstrap/box_from_games.py [year ...]   (default 2009-2025)"""
import json, os, sys

BOX = '/home/claude/foundation/raw_box/'
OUT = '/root/cfbd_pull/'
KEEP = {('passing', 'C/ATT'), ('rushing', 'CAR'), ('receiving', 'REC'), ('defensive', 'TOT'), ('defensive', 'SACKS'), ('defensive', 'PD'),
        ('interceptions', 'INT'), ('kicking', 'FG'), ('punting', 'NO'), ('kickReturns', 'NO'), ('puntReturns', 'NO')}
for y in [int(a) for a in sys.argv[1:]] or range(2009, 2026):
    path = f'{OUT}box_{y}.json'
    if os.path.exists(path): continue
    agg = {}
    for st, weeks in (('regular', range(1, 17)), ('postseason', (1,))):
        for w in weeks:
            for g in json.load(open(f'{BOX}gp_{y}_{st}_{w}.json')):
                for t in g['teams']:
                    seen = set()
                    for c in t['categories']:
                        for ty in c['types']:
                            for a in ty['athletes']:
                                k = f"{a['id']}|{t['team']}"
                                x = agg.setdefault(k, [a['name'], t['team'], 0, {}])
                                if (g['id'], k) not in seen: seen.add((g['id'], k)); x[2] += 1
                                if (c['name'], ty['name']) in KEEP:
                                    s = a['stat']
                                    try: v = float(s.split('/')[1]) if '/' in s else float(s)
                                    except Exception: v = 0
                                    key = c['name'] + ':' + ty['name']; x[3][key] = x[3].get(key, 0) + v
    json.dump(agg, open(path, 'w'), separators=(',', ':'))
    print(y, len(agg), 'player-seasons', flush=True)
