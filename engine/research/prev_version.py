"""Attach the previous methodology's letters (archive/v15_grades.json) to site data.json so cards can show
"Before the Dec. 23 update (v1.5): X" where a grade changed. Usage: prev_version.py SITE_DIR"""
import json, os, sys
S = sys.argv[1]; A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'archive', 'v15_grades.json')))
d = json.load(open(f'{S}/data.json')); n = 0
for c in d['coaches'] + d.get('pcoaches', []):
    v = A['coaches'].get(c['name'])
    if v: c['v15'] = v; n += 1
for p in d['progs']:
    if p['name'] in A['programs']: p['v15'] = A['programs'][p['name']]
json.dump(d, open(f'{S}/data.json', 'w'), separators=(',', ':')); print('previous-version letters attached', n)
