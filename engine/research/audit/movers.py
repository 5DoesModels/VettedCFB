"""Same coach, both levels: does his development percentile jump when he changes level? A jump = the measure is crediting the level, not the coach."""
from stints import *
out = {}
for adj in (False, True):
    vals = {k: m(v, adj) for k, v in good.items()}
    allv = sorted(vals.values())
    pct = lambda x: 100*sum(1 for a in allv if a < x)/len(allv)
    byc_ = collections.defaultdict(lambda: collections.defaultdict(list))
    for (c, s), v in good.items():
        y0 = seasons.get((c, s), (2010,))[0]; L = lvl(s, y0)
        if L: byc_[c][L].append(pct(vals[(c, s)]))
    both = [(st.mean(d['G5']), st.mean(d['P4'])) for c, d in byc_.items() if d.get('G5') and d.get('P4')]
    g5only = [st.mean(d['G5']) for c, d in byc_.items() if d.get('G5') and not d.get('P4')]
    p4only = [st.mean(d['P4']) for c, d in byc_.items() if d.get('P4') and not d.get('G5')]
    lab = 'level-adjusted' if adj else 'current (raw)'
    out[lab] = dict(coaches_both=len(both), same_coach_G5_pct=round(st.mean(b[0] for b in both)), same_coach_P4_pct=round(st.mean(b[1] for b in both)),
                    G5_only_pct=round(st.mean(g5only)), P4_only_pct=round(st.mean(p4only)))
    print(lab, out[lab])
json.dump(out, open('/tmp/aud/movers.json', 'w'), indent=1)
