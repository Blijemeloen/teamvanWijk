# Ronde 90: leert uit eigen gesloten trades welke uren goed zijn. Per kwartaal opnieuw getraind, alleen op trades die al gesloten waren.
# Gebruik: python model.py <datamap> <kosten> <uitmap> <placebo's>. Schrijft per model een factorkaart {tag|richting|uur: f}.
import sys, json, os, numpy as np, pandas as pd
D, cost, OUT, NP = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
HERE = os.path.dirname(os.path.abspath(__file__)); HR, DAY = 3600000, 86400000
FRED, EXT = HERE + '/../data/fred/', HERE + '/../../marktdata-extern/'
NUM = ['atr', 'er48', 'er240', 'ema', 'm20', 'm60', 'pos60', 'hs', 'hc', 'ma', 'vr', 'eur', 'gvz', 'vix', 'rr', 'xag', 'recent']

def h1ext(f):
    x = pd.read_csv(EXT + f, sep='\t'); t = pd.to_datetime(x['<DATE>'] + ' ' + x['<TIME>'], format='%Y.%m.%d %H:%M:%S')
    c = x['<CLOSE>']; c.index = t; c = c.resample('1h').last().dropna()
    # waarde bekend op het slot van het uur; verandering over 20 kalenderdagen
    old = c.reindex(c.index - pd.Timedelta(days=20), method='ffill').values
    return pd.Series(np.log(c.values / old), index=(c.index.as_unit('ms').astype('int64') + HR))

def fred(f, lag, fn):
    s = pd.read_csv(FRED + f + '.csv'); s.columns = ['d', 'v']; s.v = pd.to_numeric(s.v, errors='coerce'); s = s.dropna()
    r = fn(s.v); r.index = pd.to_datetime(s.d).values.astype('datetime64[ms]').astype('int64') + lag * DAY
    return r

def asof(s, t, maxage):
    s = s.dropna(); i = np.searchsorted(s.index.values, t, side='right') - 1; ok = i >= 0; v = np.full(len(t), np.nan); v[ok] = s.values[i[ok]]
    v[ok & (t - s.index.values[np.maximum(i, 0)] > maxage * DAY)] = np.nan; return v

EUR, XAG = h1ext('EURUSD-dukascopy_M5_servertijd.csv'), h1ext('XAGUSD-oanda_M5_servertijd.csv')
rel = lambda v: np.log(v / v.rolling(250).median())
GVZ, VIX, RR = fred('GVZ', 1, rel), fred('VIX', 1, rel), fred('DFII10', 2, lambda v: v - v.shift(20))

def feats(name):  # rij = uurbalk; alles bekend op het slot van die balk (tk)
    b = pd.read_csv(f'{D}/h1-{name}.csv'); c = b.c; tr = np.maximum(b.h, c.shift()) - np.minimum(b.l, c.shift()); f = pd.DataFrame({'t': b.t}); tk = b.t.values + HR
    a = tr.rolling(240).mean(); f['atr'] = np.log(tr.rolling(24).mean() / a); dc = c.diff().abs()
    for n in (48, 240): f[f'er{n}'] = (c - c.shift(n)) / dc.rolling(n).sum()
    f['ema'] = (c - c.ewm(span=200).mean()) / a; f['m20'] = np.log(c / c.shift(480)); f['m60'] = np.log(c / c.shift(1440))
    hi, lo = b.h.rolling(1440).max(), b.l.rolling(1440).min(); f['pos60'] = (c - lo) / (hi - lo) - .5
    h = (tk // HR) % 24; f['hs'] = np.sin(h / 24 * 2 * np.pi); f['hc'] = np.cos(h / 24 * 2 * np.pi)
    wd = (tk // DAY + 4) % 7; f['ma'] = (wd == 1) * 1.; f['vr'] = (wd == 5) * 1.
    f['eur'], f['xag'] = asof(EUR, tk, 5), asof(XAG, tk, 5)
    f['gvz'], f['vix'], f['rr'] = asof(GVZ, tk, 7), asof(VIX, tk, 7), asof(RR, tk, 7)
    return f
F = {'XAU': feats('XAU'), 'BTC5': feats('BTC5')}; MKT = {'T': 'XAU', 'A': 'XAU', 'B': 'BTC5'}
SIGNED = ['er48', 'er240', 'ema', 'm20', 'm60', 'pos60', 'eur', 'rr', 'xag']
TR = pd.read_csv(f'{D}/trades-{cost}.csv').sort_values('tin').reset_index(drop=True)
REC = {}
for g, x in TR.groupby('tag'):
    x = x.sort_values('tout'); REC[g] = pd.Series(x.R.clip(-2, 6).rolling(10).mean().values, index=x.tout.values).groupby(level=0).last()

def table(tag, d, idx):
    x = F[MKT[tag]].iloc[idx].copy(); x[SIGNED] = x[SIGNED].mul(d, axis=0); x['recent'] = asof(REC[tag], x.t.values + HR, 9999)
    x['tT'], x['tB'] = float(tag == 'T'), float(tag == 'B'); return x
rows = []
for g, x in TR.groupby('tag'):
    t = F[MKT[g]].t.values; i = np.searchsorted(t, x.tin.values // HR * HR) - 1  # laatste uurbalk die vóór de instap sloot
    y = table(g, x.dir.values, i); y.index = x.index; rows.append(y)
X = pd.concat(rows).sort_index(); COL = NUM + ['tT', 'tB']; Y0 = TR.R.clip(-2, 6).values

class Ridge:
    def __init__(s, lam): s.lam = lam
    def fit(s, X, y):
        s.m, s.s = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-9; Z = s.z(X); s.b0 = y.mean(); s.w = np.linalg.solve(Z.T @ Z + s.lam * np.eye(Z.shape[1]), Z.T @ (y - s.b0)); return s
    def z(s, X): return np.clip(np.nan_to_num((X - s.m) / s.s), -3, 3)
    def predict(s, X): return s.b0 + s.z(X) @ s.w
class PerTag:
    def fit(s, X, y):
        s.k = {}
        for k in {tuple(r) for r in X[:, -2:]}: q = (X[:, -2:] == k).all(1); s.k[k] = Ridge(300).fit(X[q][:, :-2], y[q])
        return s
    def predict(s, X):
        o = np.zeros(len(X))
        for k, m in s.k.items(): q = (X[:, -2:] == k).all(1); o[q] = m.predict(X[q][:, :-2])
        return o
def boost():
    from sklearn.ensemble import HistGradientBoostingRegressor as H
    return H(max_iter=60, learning_rate=.05, max_depth=3, min_samples_leaf=40, l2_regularization=10, random_state=1)
MODELS = {'ridge': lambda: Ridge(300), 'pertag': PerTag, 'boost': boost}
Q = [int(p.start_time.timestamp() * 1000) for p in pd.period_range('2024Q1', '2027Q1', freq='Q')]
GRID = [(g, d) for g in 'TAB' for d in ((1, -1) if g == 'A' else (1,))]; LIVE = {}
for g, d in GRID:
    t = F[MKT[g]].t.values; i = np.where(t >= Q[0] - 7 * DAY)[0]; LIVE[g, d] = table(g, d, i)

def run(mk, seed=None):
    fmap, oos = {}, np.full(len(TR), np.nan)
    for a, b in zip(Q, Q[1:]):
        tr = np.where(TR.tout.values < a)[0]; y = Y0[tr].copy(); g = TR.tag.values[tr]
        if seed is not None:
            r = np.random.default_rng(seed * 1000 + Q.index(a))
            for k in 'TAB': q = np.where(g == k)[0]; y[q] = r.permutation(y[q])
        XT = X[COL].values[tr].astype(float); m = mk().fit(XT, y); pt = m.predict(XT); ref = {k: np.sort(pt[g == k]) for k in 'TAB'}
        fac = lambda k, p: .5 + np.searchsorted(ref[k], p) / len(ref[k])
        te = np.where((TR.tin.values >= a) & (TR.tin.values < b))[0]
        for k in 'TAB':
            q = te[TR.tag.values[te] == k]
            if len(q): oos[q] = fac(k, m.predict(X[COL].values[q].astype(float)))
        for (k, d), x in LIVE.items():
            q = (x.t.values + HR >= a) & (x.t.values + HR < b)
            if q.any():
                for t, f in zip(x.t.values[q], fac(k, m.predict(x[COL].values[q].astype(float)))): fmap[f'{k}|{d}|{t}'] = round(float(f), 3)
    return fmap, oos, m
os.makedirs(OUT, exist_ok=True); yr = pd.to_datetime(TR.tin, unit='ms').dt.year.values
def report(name, f):
    o = [f'{cost} {name:9s}']
    for y in (2024, 2025, 2026):
        q = (yr == y) & ~np.isnan(f); ic = pd.Series(f[q]).corr(pd.Series(TR.R.values[q]), method='spearman'); R = TR.R.values[q]; h = f[q] >= 1
        o.append(f'{y}: rang {ic:+.3f}, R hoog {R[h].mean():+.2f} laag {R[~h].mean():+.2f}, gewogen {(f[q]*R).sum()/f[q].sum():+.3f} tegen {R.mean():+.3f}')
    print(' | '.join(o))
for n, mk in MODELS.items():
    fm, o, m = run(mk); json.dump(fm, open(f'{OUT}/{cost}-{n}.json', 'w')); report(n, o)
    if n == 'ridge': print('  gewichten laatste kwartaal:', ', '.join(f'{c} {w:+.2f}' for c, w in sorted(zip(COL, m.w), key=lambda z: -abs(z[1]))[:8]))
for s in range(1, NP + 1):
    fm, o, _ = run(MODELS['ridge'], s); json.dump(fm, open(f'{OUT}/{cost}-placebo{s}.json', 'w'))
