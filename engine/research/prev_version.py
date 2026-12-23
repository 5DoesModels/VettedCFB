"""Attach the previous methodology's letters (archive/<PREV>_grades.json, default v16) to site data.json so cards can show
"Before the v1.7 update: X" where a grade changed. Older archives stay in archive/. Usage: prev_version.py SITE_DIR"""
import json, os, sys
S = sys.argv[1]; V = os.environ.get('PREV', 'v16')
A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'archive', f'{V}_grades.json')))
d = json.load(open(f'{S}/data.json')); n = 0
for c in d['coaches'] + d.get('pcoaches', []):
    v = A['coaches'].get(c['name'])
    if v: c['prev'] = v; n += 1
    c.pop('v15', None)
for p in d['progs']:
    p.pop('v15', None)
    if p['name'] in A['programs']: p['prev'] = A['programs'][p['name']]
d['meta']['prev'] = A['version']
json.dump(d, open(f'{S}/data.json', 'w'), separators=(',', ':')); print('previous-version letters attached', A['version'], n)
