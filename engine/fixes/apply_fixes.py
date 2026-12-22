"""Apply the hand-verified corrections in engine/fixes/ to the freshly pulled data (idempotent).
Run after engine/bootstrap/pull_all.py and before the build. Every correction carries its source.
  pos_overrides.json  -> copied to engine data (model2.py reads data/pos_overrides.json)
  coach_seasons.json  -> head-coach seasons missing from CFBD, merged into data/coaches.json
Draft-record fixes (Justin Brown 2013 #186 from Oklahoma) live in model2.py next to the code that uses them."""
import json, os, shutil
F = os.path.dirname(os.path.abspath(__file__)) + '/'
ENG = '/home/claude/vetted-cfb/engine/data/'
shutil.copy(F + 'pos_overrides.json', ENG + 'pos_overrides.json')
C = json.load(open(ENG + 'coaches.json')); n = 0
for fx in json.load(open(F + 'coach_seasons.json')):
    c = next((c for c in C if c['firstName'] == fx['first'] and c['lastName'] == fx['last']), None)
    if c is None: raise SystemExit(f"coach not found: {fx['first']} {fx['last']}")
    for y, g, w, l, srs in fx['seasons']:
        s = next((s for s in c['seasons'] if s['school'] == fx['school'] and s['year'] == y), None)
        if s is None:
            s = dict(teamId=fx['teamId'], school=fx['school'], conference=fx['conference'], year=y, games=g, wins=w, losses=l, ties=0,
                     winPercentage=round(w / g, 3), preseasonRank=None, postseasonRank=None, srs=None, spOverall=None, spOffense=None,
                     spDefense=None, src='manual: Sports Reference (CFBD gap)')
            c['seasons'].append(s); n += 1
        if s.get('srs') is None: s['srs'] = srs
    c['seasons'].sort(key=lambda s: s['year'])
json.dump(C, open(ENG + 'coaches.json', 'w'))
print('fixes applied: positions', len(json.load(open(F + 'pos_overrides.json'))), '| coach seasons added', n)
