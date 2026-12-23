# Confirmation A (2013-2016) and B (2017-2020): scored ONCE with the frozen spec (FROZEN.md). Fit classes 2002-2012 only.
from proj import *
from transfers import table as ttable
dev = df[df.year.between(2002, 2012)]
mods = {'A_current': Buckets().fit(dev), 'K1': Proj(GLM('cr(pctf, df=6) + unr + ph + nonhs', yearfe=False)).fit(dev)}
# timing curve from development classes only (single curve, as model2.py)
off = collections.Counter()
for r in dev.itertuples():
    if r.y > 0 and r.draftYear == r.draftYear: off[int(r.draftYear) - r.year] += r.y
tot = sum(off.values()); Mdev = [sum(off[j] for j in range(1, k + 1)) / tot for k in range(9)]
print('timing curve (dev):', [round(x, 3) for x in Mdev])
res = []; cal = {}
for name, (a, b) in {'Conf A 2013-2016': (2013, 2016), 'Conf B 2017-2020': (2017, 2020), 'B part 2017-2018': (2017, 2018), 'B part 2019-2020': (2019, 2020)}.items():
    vm = df.year.between(a, b).values; te = df[vm]; y = te.y.values; tm = np.array([Mdev[k] for k in te.k])
    P_ = {k: classnorm(te, m.predict(te) * tm) for k, m in mods.items()}
    raw = {k: m.predict(te) * tm for k, m in mods.items()}
    dA, dK = devc(y, P_['A_current']), devc(y, P_['K1']); sA, sK = (y - P_['A_current']) ** 2, (y - P_['K1']) ** 2
    idx = np.random.default_rng(11).integers(0, len(y), (2000, len(y)))
    bd = (dK - dA)[idx].mean(1); bm = (sK - sA)[idx].mean(1); fbs = (te.level != 'nonFBS').values
    for k in mods:
        b_, lo, hi = calslope(y, P_[k])
        res.append(dict(set=name, model=k, n=len(y), dev=devc(y, P_[k]).mean(), mse=((y - P_[k]) ** 2).mean(), slope=b_, slo=lo, shi=hi,
                        raw_ratio=y.sum() / raw[k].sum(), dev_fbs=devc(y[fbs], P_[k][fbs]).mean(), dev_nolk=devc(y[te.lk.values == 0], P_[k][te.lk.values == 0]).mean()))
    res.append(dict(set=name, model='K1 - current', n=len(y), dev=dK.mean() - dA.mean(), dlo=np.percentile(bd, 2.5), dhi=np.percentile(bd, 97.5),
                    mse=sK.mean() - sA.mean(), mlo=np.percentile(bm, 2.5), mhi=np.percentile(bm, 97.5)))
    if name.startswith('Conf'):
        cA = caltable(te, P_['A_current']); cK = caltable(te, P_['K1'])
        hw = (np.log(cA.hi) - np.log(cA.lo)) / 2; w = (np.abs(np.log(cK.ratio)) - np.abs(np.log(cA.ratio))) > hw
        cal[name] = cA[['group', 'level', 'n', 'actual']].assign(A=cA.ratio, A_lo=cA.lo, A_hi=cA.hi, K1=cK.ratio, K1_lo=cK.lo, K1_hi=cK.hi, worse=w)
        print(name, 'groups worsened by K1:', list(zip(cA.group[w], cA.level[w])))
        # prep-school test: HS curve vs non-HS curve
        pm = (te.rt == 'Prep').values; pr = te[pm]
        for lab, nh in (('as high school', 0), ('as non-high-school (today)', 1)):
            e = classnorm(te, mods['K1'].predict(te.assign(nonhs=np.where(pm, nh, te.nonhs))) * tm)[pm]
            for sub, mm in (('all', np.ones(pm.sum(), bool)), ('feed records only', pr.lk.values == 0)):
                r, lo, hi = ratio_ci(pr.y.values[mm], e[mm]); print(f'  prep {sub} n={mm.sum()} pts={pr.y.values[mm].sum():.0f} expected {lab}: {e[mm].sum():.1f}, ratio {r:.2f} [{lo:.2f}, {hi:.2f}]')
        jm = (te.rt == 'JUCO').values
        print('  transfers under K1:'); print(ttable(te, P_['K1'], level).round(3).to_string())
R_ = pd.DataFrame(res); R_.to_csv('confirmation.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200); print(R_.round(4).to_string())
for k, v in cal.items(): v.to_csv(f"calibration_{k.split()[1]}.csv", index=False); print(k); print(v.round(2).to_string())
