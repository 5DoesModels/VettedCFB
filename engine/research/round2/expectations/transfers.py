# Question 3: are transfers calibrated under their original (pre-enrollment) expectation?
from common import *
ORD = {'nonFBS': 0, 'G5': 1, 'Power': 2}
TS = json.load(open('/home/claude/concept/tshare.json'))
def classify(df, level):
    out = []; share = []
    for r in df.itertuples():
        mv = [m for m in r.mv if m[1]]
        if not r.mv: out.append('non-transfer')
        elif not mv: out.append('portal, no FBS destination listed')
        else:
            y, s = mv[0]; a = level(r.committedTo, y) if level(r.committedTo, y) != 'nonFBS' else r.level; b = level(s, y)
            out.append('up a level' if ORD[b] > ORD[a] else 'down a level' if ORD[b] < ORD[a] else 'lateral')
        sh = TS.get(f'{r.name}|{r.year}|{r.committedTo}'); share.append(sh.get(r.committedTo, 0.0) if sh else np.nan)
    return pd.Series(out, index=df.index), pd.Series(share, index=df.index)
def table(d, mu, level):
    g, sh = classify(d, level); rows = []
    for lev in ['non-transfer', 'lateral', 'up a level', 'down a level', 'portal, no FBS destination listed']:
        m = (g == lev).values
        if m.sum() == 0: continue
        r, lo, hi = ratio_ci(d.y.values[m], mu[m])
        rows.append((lev, int(m.sum()), round(float(mu[m].mean()), 2), round(float(d.y.values[m].mean()), 2), r, lo, hi, np.nanmean(sh.values[m]) if np.isfinite(sh.values[m]).any() else np.nan))
    return pd.DataFrame(rows, columns=['group', 'n', 'exp/player', 'pts/player', 'ratio', 'lo', 'hi', 'signing-school credit share'])
if __name__ == '__main__':
    df, X, conf, level = load()
    O = pd.read_csv('oof_proj.csv').set_index('i').loc[df.i]
    v = df.year.between(2007, 2012).values; d = df[v]
    print('moves recorded by class (dev):', d.groupby('year').mv.apply(lambda s: (s.str.len() > 0).mean()).round(3).to_dict())
    for k in ('A_current', 'K1_pct_df6_monotone'):
        print(k); print(table(d, O[k].values[v], level).round(3).to_string())
