"""Freeze predictions for the fresh-data test (reports/prereg-fresh-2027.md). Run ONCE before the 2027 NFL Draft.
Inputs: the v1.7 production pool (DIR/pool2.json, LKSEP off) and the same model with LKSEP on (POOL_LK), both from model2.py.
Output: round3/frozen_2026-12-23.json.gz with, per recruit in classes 2017-2024, an anonymous key and four career expectations:
  cur (v1.7), lk (drafted-only records left out of fits), k1 (percentile curve, frozen spec), k1lk (k1 fitted without lk records),
plus each model's timing curves. No names or ratings are stored (derived values only)."""
import sys, os, json, gzip, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'round2', 'expectations'))
import common
from proj import Proj, GLM
DIR, POOL_LK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]   # DIR holds pool2.json (v1.7) and coaches.json
def key(n, y, s): return hashlib.sha256(f'{n}|{y}|{s}'.encode()).hexdigest()[:16]
common.DATA = DIR.rstrip('/') + '/'
df, X, _, _ = common.load()
LK = {(p['name'], p['year'], p['committedTo']): p for p in json.load(open(POOL_LK))['players']}
XL = json.load(open(POOL_LK))
mat = df[df.k == 8]
k1 = Proj(GLM('cr(pctf, df=6) + unr + ph + nonhs', yearfe=False)).fit(mat).predict(df)
k1lk = Proj(GLM('cr(pctf, df=6) + unr + ph + nonhs', yearfe=False)).fit(mat[mat.lk == 0]).predict(df)
rows = []
for i, r in enumerate(df.itertuples()):
    if not 2017 <= r.year <= 2024: continue
    q = LK[(r.name, r.year, r.committedTo)]
    rows.append(dict(key=key(r.name, r.year, r.committedTo), year=int(r.year), hs=int(r.recruitType == 'HighSchool'), st=int(r.st),
                     lk=int(r.lk), lvl=r.level, pos=r.pg, k=int(r.k), pts=float(r.y), drafted=int(r.y > 0),
                     cur=round(float(r.full), 4), lkf=round(float(q['full']), 4), k1=round(float(k1[i]), 4), k1lk=round(float(k1lk[i]), 4)))
assert len(rows) > 20000 and all(r['k'] <= 8 for r in rows)
out = dict(frozen='2026-12-23', last_draft=X['last'], note='Predictions frozen before the 2027 NFL Draft. Do not refit.',
           timing=dict(cur=dict(M=X['M'], MS=X['MS']), lk=dict(M=XL['M'], MS=XL['MS'])), classFactor=dict(cur=X['classFactor'], lk=XL['classFactor']), rows=rows)
raw = json.dumps(out, separators=(',', ':')).encode()
gzip.open(OUT, 'wb').write(raw); print('frozen', len(rows), 'rows sha256', hashlib.sha256(raw).hexdigest())
