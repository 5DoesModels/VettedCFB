# Calibration tables on pooled out-of-fold predictions (2007-2012) and the "worsened group" rule.
import sys
from common import *
df, X, conf, level = load()
O = pd.read_csv('oof_main.csv').merge(pd.read_csv('oof_round2.csv').drop(columns=['A_current','D1_percentile','D2_natrank']), on='i').merge(pd.read_csv('oof_round3.csv').drop(columns=['A_current','D1_percentile']), on='i').merge(pd.read_csv('oof_mono.csv').drop(columns=['A_current','H6_pct_noFE']), on='i').merge(pd.read_csv('oof_q2.csv').drop(columns=['A_current','H6_pct_noFE']), on='i').merge(pd.read_csv('oof_tail.csv')[['i','J1_lq_df4','J2_lq_df5','J3_lq_df3']], on='i').merge(pd.read_csv('oof_proj.csv')[['i','K1_pct_df6_monotone']], on='i')
O = O.set_index('i').loc[df.i]; v = df.year.between(2007, 2012).values; d = df[v]
cands = sys.argv[1:] or ['B_5star_bands', 'C1_spline_noFE', 'C2_isotonic', 'D1_percentile', 'D2_natrank', 'G2_rank_df4', 'G10_rank_raw_rating']
base = caltable(d, O['A_current'].values[v]); out = base.rename(columns={'ratio': 'A', 'lo': 'A_lo', 'hi': 'A_hi'})
for c in cands:
    t = caltable(d, O[c].values[v]); out[c] = t.ratio; out[c + '_lo'] = t.lo; out[c + '_hi'] = t.hi
    hw = (np.log(base.hi) - np.log(base.lo)) / 2
    worse = (np.abs(np.log(t.ratio)) - np.abs(np.log(base.ratio))) > hw
    out[c + '_worse'] = worse
    print(c, 'groups worsened:', list(zip(base.group[worse], base.level[worse])))
out.to_csv('calibration_dev.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
print(out[['group', 'level', 'n', 'actual', 'A', 'A_lo', 'A_hi'] + [c for c in cands]].round(2).to_string())
