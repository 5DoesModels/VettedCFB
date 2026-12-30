"""v1.74 (Dec. 16, 2026): bring 'current head coach' fields in data.json up to date with the coaching carousel
(site/hires.json, official school announcements). Grades are not touched: only who is the school's head coach now.
Usage: python3 apply_hires.py site"""
import json, sys, os
site = sys.argv[1]
D = json.load(open(os.path.join(site, 'data.json')))
H = json.load(open(os.path.join(site, 'hires.json')))
P = {p['name']: p for p in D['progs']}
ALIAS = {'Cal': 'California', 'Miami (FL)': 'Miami', 'Ole Miss': 'Ole Miss', 'UConn': 'UConn', 'Southern Miss': 'Southern Miss'}
for h in H['hires']: h['school'] = ALIAS.get(h['school'], h['school'])
for o in H.get('open', []): o['school'] = ALIAS.get(o['school'], o['school'])
unknown = [x['school'] for x in H['hires'] + H.get('open', []) if x['school'] not in P and x['school'] not in D['fbs']]
if unknown: sys.exit(f'hires.json: not an FBS school name on the site: {unknown}')   # 'ULM' was only a warning, and UL Monroe kept showing its departed coach
ALLC = D['coaches'] + D.get('pcoaches', [])
C = {}
for c in ALLC: C.setdefault(c['name'], c)
log = []
def leave(name, school):
    c = C.get(name)
    if c and (c.get('cur') == school or c.get('now') == school):
        c['active'] = False; c['cur'] = None; c['now'] = None; log.append(f'{name} left {school}')
# departures first (a coach can leave one job and take another in the same carousel)
for h in H['hires']:
    leave(h['departing'], h['school'])
for o in H.get('open', []):
    for c in ALLC:
        if c.get('cur') == o['school'] and c.get('active'):
            leave(c['name'], o['school'])
    if o['school'] in P:
        P[o['school']]['cur'] = 'Open' + (f" (interim: {o['interim']})" if o.get('interim') else ''); log.append(f"{o['school']} open")
for h in H['hires']:
    if h['school'] in P: P[h['school']]['cur'] = h['coach']
    c = C.get(h['coach'])
    if c:
        c['active'] = True; c['cur'] = h['school']; c['now'] = h['school']; log.append(f"{h['coach']} now at {h['school']}")
    else:
        log.append(f"{h['coach']} at {h['school']} (first FBS head job, no report card yet)")
import datetime as _dt
_a = _dt.date.fromisoformat(H['asof']); D['meta']['carousel'] = ['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.'][_a.month-1] + f' {_a.day}, {_a.year}'
# G5 Coaches to Watch (rising.json, list as of Nov. 29): mark coaches the carousel has since moved
RP = os.path.join(site, 'rising.json'); R = json.load(open(RP))
HB = {h['coach']: h for h in H['hires']}; LEFT = {h['departing']: h['school'] for h in H['hires']}
for r in R['rows']:
    r.pop('next', None); r.pop('up', None); r.pop('nyr', None); r.pop('gone', None)
    h = HB.get(r['name'])
    if h and h['school'] != r['school']:
        r['next'] = h['school']; r['nyr'] = 2027; r['up'] = h.get('group') == 'up'; log.append(f"watch list: {r['name']} hired by {h['school']}")
    elif LEFT.get(r['name']) == r['school']:
        r['gone'] = True; log.append(f"watch list: {r['name']} left {r['school']}")
json.dump(R, open(RP, 'w'), separators=(',', ':'))
json.dump(D, open(os.path.join(site, 'data.json'), 'w'), separators=(',', ':'))
print('carousel applied', H.get('asof'), len(log)); print('\n'.join(log))
