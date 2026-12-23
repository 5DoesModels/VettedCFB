# Question 5: program development per player under the current model vs. K1 (production-style: fit on all mature classes,
# production timing curve, class factor over each class 2002-2023). FBS signees only, service academies excluded.
from proj import *
from scipy.stats import spearmanr
mat = df[df.k == 8]
K1 = Proj(GLM('cr(pctf, df=6) + unr + ph + nonhs', yearfe=False)).fit(mat)
sc = df.year.between(2002, 2023).values; d = df[sc].copy()
d['exp_cur'] = d.exp                                   # production values (pool2), already class-factored
cf = d.year.astype(str).map(X['classFactor']).values; t_i = d.exp.values / (d.full.values * cf)   # production per-player timing share
d['exp_K1'] = classnorm(d, K1.predict(d) * t_i)
assert np.allclose(classnorm(d, d.full.values * t_i), d.exp_cur.values, atol=1e-6)   # rebuild = production
g = d[(d.level != 'nonFBS') & (d.academy == 0)]
P = g.groupby('committedTo').agg(n=('y', 'size'), pts=('y', 'mean'), cur=('exp_cur', 'mean'), k1=('exp_K1', 'mean'))
P['dev_cur'] = P.pts - P.cur; P['dev_K1'] = P.pts - P.k1
lv = g.groupby('committedTo')['level'].agg(lambda s: s.value_counts().index[0]); P['level'] = lv
P = P[P.n >= 150]
P['rank_cur'] = P.dev_cur.rank(ascending=False).astype(int); P['rank_K1'] = P.dev_K1.rank(ascending=False).astype(int); P['move'] = P.rank_cur - P.rank_K1
rho = spearmanr(P.dev_cur, P.dev_K1)[0]
bs = [spearmanr(*P.sample(len(P), replace=True, random_state=s)[['dev_cur', 'dev_K1']].T.values)[0] for s in range(1000)]
print(f'programs={len(P)}, Spearman={rho:.3f} [{np.percentile(bs,2.5):.3f}, {np.percentile(bs,97.5):.3f}]')
for lev in ('Power', 'G5'): q = P[P.level == lev]; print(lev, len(q), 'Spearman', round(spearmanr(q.dev_cur, q.dev_K1)[0], 3), 'mean dev cur', round(q.dev_cur.mean(), 3), 'K1', round(q.dev_K1.mean(), 3))
print('rank moves: median |move|', P.move.abs().median(), ' >=10 places:', (P.move.abs() >= 10).sum(), ' >=20:', (P.move.abs() >= 20).sum())
print('corr of change with mean expected (talent):', round(spearmanr(P.dev_K1 - P.dev_cur, P.cur)[0], 3))
P = P.sort_values('rank_K1'); P.round(3).to_csv('program_ranks.csv')
cols = ['n', 'level', 'cur', 'k1', 'dev_cur', 'dev_K1', 'rank_cur', 'rank_K1', 'move']
print('top 15 under K1'); print(P[cols].head(15).round(2).to_string())
print('biggest risers'); print(P.sort_values('move', ascending=False)[cols].head(8).round(2).to_string())
print('biggest fallers'); print(P.sort_values('move')[cols].head(8).round(2).to_string())
