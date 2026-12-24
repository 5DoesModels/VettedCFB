"""Move player records (data.json 'tags', ~1.7 MB) into players.json so the first page doesn't wait for them (Dec. 23, 2026).
Usage: split_players.py SITE_DIR. Idempotent: a data.json without 'tags' is left as is."""
import json, sys
S = sys.argv[1]; d = json.load(open(f'{S}/data.json'))
if 'tags' in d:
    json.dump(d.pop('tags'), open(f'{S}/players.json', 'w'), separators=(',', ':'))
    json.dump(d, open(f'{S}/data.json', 'w'), separators=(',', ':'))
print('players split', 'players.json' if 'tags' not in d else 'skipped')
