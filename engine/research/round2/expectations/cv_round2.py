# Second pass inside development folds: combinations (g) built on the year-normalized ratings.
from cv import *
df['lrc'] = df.lrank - 6
import cv as C; C.df = df
R = 'cr(lrank, df=6) + unr + ph'
M2 = {'A_current': MODELS['A_current'], 'D1_percentile': MODELS['D1_percentile'], 'D2_natrank': MODELS['D2_natrank'],
 'G1_rank_noFE': lambda: GLM(R + ' + nonhs', yearfe=False),
 'G2_rank_df4': lambda: GLM('cr(lrank, df=4) + unr + ph + nonhs'),
 'G3_rank_df8': lambda: GLM('cr(lrank, df=8) + unr + ph + nonhs'),
 'G4_rank_pct': lambda: GLM(R + ' + cr(pctf, df=4) + nonhs'),
 'G5_rank_pos': lambda: GLM(R + ' + nonhs + C(pg)'),
 'G6_rank_posxrank': lambda: GLM(R + ' + nonhs + C(pg) + C(pg):lrc'),
 'G7_rank_types': lambda: GLM(R + ' + juco + prep + juco:lrc'),
 'G8_rank_prepHS': lambda: GLM(R + ' + juco + juco:lrc'),
 'G9_rank_pos_types': lambda: GLM(R + ' + juco + prep + juco:lrc + C(pg)'),
 'G10_rank_raw_rating': lambda: GLM(R + ' + cr(r, df=4) + nonhs'),
}
run(M2, 'round2')
