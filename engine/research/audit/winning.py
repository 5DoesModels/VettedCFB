"""Winning: raw schedule-adjusted margin (SRS, current) vs margin above roster talent (WAT). Which follows the coach?"""
from common import *
import json
ct = D['ct']; byyear = collections.defaultdict(list)
for (s, y), v in ct.items(): byyear[y].append(v)
def tp(s, y):
    v = byyear[y]; x = ct.get((s, y), 0); return 100*(sum(1 for a in v if a < x)+.5*sum(1 for a in v if a == x))/len(v)
def rost(s, y):
    v = [tp(s, yy) for yy in range(y-3, y+1) if (s, yy) in ct]; return sum(v)/len(v) if len(v) >= 3 else None
pts = []
for n, car in D['CAREER'].items():
    for x in car:
        if 2002 <= x['year'] <= 2025 and x.get('srs') is not None and x['games']:
            t = rost(x['school'], x['year'])
            if t is not None: pts.append((t, x['srs']))
mx = st.mean(p[0] for p in pts); my = st.mean(p[1] for p in pts)
B = sum((a-mx)*(b-my) for a, b in pts)/sum((a-mx)**2 for a, _ in pts); A = my-B*mx
r_t = corr([p[0] for p in pts], [p[1] for p in pts])
print('SRS vs roster talent: r = %.2f (talent explains %.0f%% of season SRS)' % (r_t, 100*r_t**2))
stints = collections.defaultdict(lambda: [0, 0, 0, 2100])
for n, car in D['CAREER'].items():
    for x in car:
        if 2002 <= x['year'] <= 2025 and x.get('srs') is not None and x['games'] and D['HC'].get((x['school'], x['year'])) == n:
            t = rost(x['school'], x['year'])
            if t is None: continue
            s = stints[(n, x['school'])]; s[0] += x['games']; s[1] += x['srs']*x['games']; s[2] += (x['srs']-(A+B*t))*x['games']; s[3] = min(s[3], x['year'])
good = {k: v for k, v in stints.items() if v[0] >= 24}
byc = collections.defaultdict(list)
for (n, s), v in good.items(): byc[n].append((v[3], v[1]/v[0], v[2]/v[0]))
pairs = []
for n, L in byc.items():
    L.sort(); pairs += [(L[i], L[i+1]) for i in range(len(L)-1)]
out = dict(srs_talent_r=round(r_t, 2), pairs=len(pairs))
for j, lab in ((1, 'raw SRS (current)'), (2, 'above roster talent')):
    r = corr([p[0][j] for p in pairs], [p[1][j] for p in pairs]); out[lab] = dict(persistence=round(r, 2), ci=ci_r(r, len(pairs)))
# overlap with recruiting part
rec = {c['name']: c['g']['rec'][1] for c in SITE['coaches'] if c['g'].get('rec')}
cw = {}
for (n, s), v in good.items():
    a = cw.setdefault(n, [0, 0, 0]); a[0] += v[0]; a[1] += v[1]; a[2] += v[2]
nm = [n for n in cw if n in rec]
out['raw SRS vs recruiting part'] = round(spear([cw[n][1]/cw[n][0] for n in nm], [rec[n] for n in nm]), 2)
out['above talent vs recruiting part'] = round(spear([cw[n][2]/cw[n][0] for n in nm], [rec[n] for n in nm]), 2)
print(json.dumps(out, indent=1)); json.dump(out, open('/tmp/aud/winning.json', 'w'), indent=1)
