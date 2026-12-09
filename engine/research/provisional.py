"""Provisional coach grades (JC Dec. 9, 2026). Coaches with 15-39 graded players get a grade by the same method,
compared with the official pools (they never enter them), marked provisional and kept out of every ranking.
Takes the official data.json and a second prep3 run with CMIN=15; adds data.json 'pcoaches' (and their player tags).
Official grades are untouched. Usage: python3 provisional.py <official data.json> <CMIN=15 data.json>"""
import json, sys
O, P = sys.argv[1], sys.argv[2]
a = json.load(open(O)); b = json.load(open(P))
off = {c['name'] for c in a['coaches']}
for c in a['coaches']: c.pop('prov', None)
pc = [c for c in b['coaches'] if c.get('prov') and c['name'] not in off]
for c in pc:
    c.pop('prov', None); c.pop('peer', None)   # peer ranks would put him in a ranking
    for i in (c.get('best') or []) + (c.get('miss') or []):
        if str(i) in b['tags'] and str(i) not in a['tags']: a['tags'][str(i)] = b['tags'][str(i)]
a['pcoaches'] = pc
open(O, 'w').write(json.dumps(a, separators=(',', ':')))
print('provisional coaches', len(pc), 'with overall grade', sum(1 for c in pc if c['g'].get('all')))
