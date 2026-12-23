"""No coach or program may rank worse within its level (Power 4 / Group of Five) than nationally. Mirrors index.html
rankIn / lvlRank / progTop (same score, same tie rule). Usage: python3 tests/rank_consistency.py [SITE_DIR]"""
import json, sys
S = sys.argv[1] if len(sys.argv) > 1 else 'site'
d = json.load(open(f'{S}/data.json')); bad = []
C = [c for c in d['coaches'] if c.get('g') and c['g'].get('all')]
for c in C:
    v = c['g']['all'][1]; nat = 1 + sum(1 for o in C if o['g']['all'][1] > v)
    if c.get('peer'):
        pool = [o for o in C if o.get('peer') and o['peer'][0] == c['peer'][0]]; lv = 1 + sum(1 for o in pool if o['g']['all'][1] > v)
        if lv > nat: bad.append(f"coach {c['name']}: national #{nat}, level #{lv}")
G = sorted([p for p in d['progs'] if p.get('g') and p.get('dpp') is not None], key=lambda p: -p['dpp'])
for p in G:
    if p.get('peer'):
        nat = G.index(p) + 1; lv = 1 + sum(1 for o in G if o.get('peer') and o['peer'][0] == p['peer'][0] and o['dpp'] > p['dpp'])
        if lv > nat: bad.append(f"program {p['name']}: national #{nat}, level #{lv}")
k = next(c for c in C if c['name'] == 'Kirby Smart'); v = k['g']['all'][1]
print('Kirby Smart national #%d, Power 4 #%d' % (1 + sum(1 for o in C if o['g']['all'][1] > v), 1 + sum(1 for o in C if o.get('peer') and o['peer'][0] == 'P4' and o['g']['all'][1] > v)))
print(f'rank consistency: {len(bad)} problems', bad[:5]); sys.exit(1 if bad else 0)
