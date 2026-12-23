# Ronde 117 C: leert van alle eerdere eigen trades (goud vanaf 2007, BTC vanaf 2018) hoe groot de volgende mag zijn. Elk jaar opnieuw, alleen op trades die toen al gesloten waren.
# python leer/lang.py <T|B> <map met trades en uurkoersen, bron oud> <eerste voorspeljaar> <laatste jaar> <model: ridge|boost> <seed: 0 = echt, >0 = geschudde uitkomsten> <uit.json>
import sys, json, numpy as np, pandas as pd
k, D, a, b, model, seed, uit = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], int(sys.argv[6]), sys.argv[7]
HR, DAG = 3600000, 86400000
u = pd.read_csv(f'{D}/{k}-oud-uur.csv'); tr = pd.read_csv(f'{D}/{k}-oud-trades.csv').sort_values('tin').reset_index(drop=True)
c = u.c; rng = np.maximum(u.h, c.shift()) - np.minimum(u.l, c.shift()); at = rng.rolling(240).mean(); f = pd.DataFrame({'atr': np.log(rng.rolling(24).mean() / at), 'atr5': np.log(at / rng.rolling(2400).mean())})
for n in (48, 240, 1200): f[f'er{n}'] = (c - c.shift(n)) / c.diff().abs().rolling(n).sum(); f[f'm{n}'] = (c - c.shift(n)) / at / np.sqrt(n)
for n in (240, 1440, 5760): hi, lo = u.h.rolling(n, min_periods=n // 2).max(), u.l.rolling(n, min_periods=n // 2).min(); f[f'plek{n}'] = (c - lo) / (hi - lo) - .5
f['kanaal'] = (u.h.rolling(48).max() - u.l.rolling(48).min()) / at
tk = u.t.values + HR; h = tk // HR % 24; wd = (tk // DAG + 4) % 7; f['us'], f['uc'] = np.sin(h / 12 * np.pi), np.cos(h / 12 * np.pi)
for d, n in ((1, 'ma'), (5, 'vr'), (0, 'we')): f[n] = ((wd == d) | ((n == 'we') & (wd == 6))) * 1.
o = tr.sort_values('tout'); rec = pd.Series(o.R.clip(-2, 6).rolling(10).mean().values, index=o.tout.values).groupby(level=0).last()
i = np.searchsorted(rec.index.values, tk, side='right') - 1; f['vorm'] = np.where(i >= 0, rec.values[np.maximum(i, 0)], np.nan)
X = f.values.astype(float); NR = 4 if k == 'T' else 3
met = lambda M, nr: np.column_stack([M] + [(nr == j) * 1. for j in range(1, NR)])
j = np.searchsorted(u.t.values, tr.tin.values // HR * HR) - 1; XT = met(X[j], tr.nr.values); y = tr.R.clip(-2, 6).values
class Ridge:
    def fit(s, X, y): s.m, s.s = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-9; Z = s.z(X); s.b = y.mean(); s.w = np.linalg.solve(Z.T @ Z + 300 * np.eye(Z.shape[1]), Z.T @ (y - s.b)); return s
    def z(s, X): return np.clip(np.nan_to_num((X - s.m) / s.s), -3, 3)
    def predict(s, X): return s.b + s.z(X) @ s.w
def maak():
    if model == 'ridge': return Ridge()
    from sklearn.ensemble import HistGradientBoostingRegressor as B
    return B(max_iter=60, learning_rate=.05, max_depth=3, min_samples_leaf=40, l2_regularization=10, random_state=1)
uitk, oos = {}, np.full(len(tr), np.nan); ms = lambda j: int(pd.Timestamp(j, 1, 1).timestamp() * 1000)
for jaar in range(a, b + 1):
    q = np.where(tr.tout.values < ms(jaar))[0]; yy = y[q].copy()
    if seed: yy = np.random.default_rng(seed * 100 + jaar).permutation(yy)
    m = maak().fit(XT[q], yy); ref = np.sort(m.predict(XT[q])); fac = lambda v: np.round(.5 + .78 * np.searchsorted(ref, v) / len(ref), 3)
    te = np.where((tr.tin.values >= ms(jaar)) & (tr.tin.values < ms(jaar + 1)))[0]
    if len(te): oos[te] = fac(m.predict(XT[te]))
    r = np.where((tk >= ms(jaar)) & (tk < ms(jaar + 1)))[0]
    for n in range(NR):
        for t, v in zip(u.t.values[r], fac(m.predict(met(X[r], np.full(len(r), n))))): uitk[f'{t}|{n}'] = float(v)
json.dump(uitk, open(uit, 'w'))
if not seed:
    jr = pd.to_datetime(tr.tin, unit='ms').dt.year.values
    for p, z in ([(2010, 2014), (2015, 2022)] if k == 'T' else [(2020, 2020), (2021, 2022)]):
        q = (jr >= p) & (jr <= z) & ~np.isnan(oos); print(k, model, f'{p}-{z}', 'trades', q.sum(), 'rangcorrelatie %.3f' % pd.Series(oos[q]).corr(pd.Series(tr.R.values[q]), method='spearman'))
