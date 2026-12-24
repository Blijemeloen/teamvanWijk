# Ronde 126: de netwerkmeter van ronde 125 op elf andere munten met een eigen netwerk. Uitkomst: afgewezen.
# python3 -B mini/netwerk.py koers <map kraken> <5_EURUSD.npz> <werkmap>   maakt per munt <werkmap>/<munt>/BTC_M15.csv; daarna per munt: TVW_OUD=<werkmap>/<munt> node leer/oud.cjs B oud <werkmap>/<munt> 2014 2.2
# python3 -B mini/netwerk.py toets <werkmap> <map met <munt>.json van Coin Metrics>   A = elke munt met zichzelf, B = munten onderling in dezelfde maand
import sys, json, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vast
M, DAG, UUR = 'ada bch dash doge etc eth ltc xlm xrp xtz zec'.split(), vast.DAG, vast.UUR


def koers(kraken, eurusd, werk):
    for m in M:
        u, e = vast.paren(kraken, eurusd, {'doge': 'XDG'}.get(m, m.upper())); D, ok = [], []
        for y in range(2013, 2023):                                         # per jaar het volledigste paar, alleen jaren met minstens 90% van de uren tellen mee
            a = {q: (s[s.index.year == y] > 0).sum() / (8784 if y % 4 == 0 else 8760) for q, s in (('USD', u), ('EUR', e))}; q = max(a, key=a.get)
            if a[q] > 0: D.append((u if q == 'USD' else e)[lambda s: s.index.year == y])
            if a[q] >= .9: ok.append(y)
        s = pd.concat(D); s = s[s > 0]; i = pd.date_range(s.index[0].floor('D'), '2022-12-31 23:00', freq='h'); x = s.reindex(i); r = np.log(x.ffill()).diff(); x[(r.abs() > .25) & ((r + r.shift(-1)).abs() < .3 * r.abs())] = np.nan
        g = x.isna(); lang = g.groupby((~g).cumsum()).transform('sum') * g >= 6                                       # een gat van 6 uur of langer vloeiend vullen; trades daarin of binnen 48 uur erna vervallen
        x = pd.Series(np.where(lang, np.exp(np.log(x).interpolate()), x.ffill()), x.index).dropna(); fout = (lang.rolling(49, min_periods=1).max() > 0).to_numpy(); x *= 1e4 / x.median(); os.makedirs(f'{werk}/{m}', exist_ok=True); vast.m15(x, f'{werk}/{m}/BTC_M15.csv', 4)
        t = (i[fout].tz_localize('UTC').tz_convert('America/New_York').tz_localize(None) + 7 * UUR).as_unit('ms').asi8; json.dump({'jaren': ok, 'gat': [int(q) for q in t]}, open(f'{werk}/{m}/info.json', 'w')); print(m, 'jaren', ok)


def meter(f, a=7, los=None):                                                # zoals vast.meter zonder nieuwe adressen; minstens drie van de vijf tellingen
    n = vast.netwerk(f).reindex(columns=['CapMVRVCur', 'CapMrktCurUSD', 'AdrBalCnt', 'AdrActCnt', 'FeeTotNtv', 'TxTfrCnt']); n = n.where(n > 0); n = n.reindex(pd.date_range(n.index[0], n.index[-1])); G = n.CapMrktCurUSD / n.CapMVRVCur
    druk = lambda x: np.log(x.rolling(a, min_periods=max(2, a - 2)).mean() / x.rolling(90, min_periods=80).mean()); groei = lambda x: np.log(x / x.shift(a)) / a - np.log(x / x.shift(90)) / 90
    d = {'adressen': druk(n.AdrActCnt), 'boekingen': druk(n.TxTfrCnt), 'kosten': druk(n.FeeTotNtv), 'geld': groei(G), 'houders': groei(n.AdrBalCnt)}
    z = pd.DataFrame({k: v / v.shift(1).rolling(365, min_periods=300).std() for k, v in d.items() if los in (None, k)}).replace([np.inf, -np.inf], np.nan); s = z.mean(axis=1).where(z.notna().sum(axis=1) >= (1 if los else 3)).dropna(); s.index += 2 * DAG; return s


def groep(x, r, g):                                                         # verschil aan min uit binnen elke groep, gewogen naar aantallen
    k = pd.factorize(g)[0]; n = k.max() + 1; a, b, A, B = (np.bincount(k, q, n) for q in (x, ~x, r * x, r * ~x)); i = (a > 0) & (b > 0); w = a[i] * b[i] / (a[i] + b[i]); return (w * (A[i] / a[i] - B[i] / b[i])).sum() / w.sum() if i.any() else np.nan


def toets(werk, cm):
    T = []
    for j, m in enumerate(M):
        d = pd.read_csv(f'{werk}/{m}/B-oud-trades.csv'); o = json.load(open(f'{werk}/{m}/info.json')); w = (pd.to_datetime(d.tin, unit='ms').dt.year.isin(o['jaren']) & ~(d.tin // 3600000 * 3600000).isin(set(o['gat']))).to_numpy(); T.append(pd.DataFrame({'t': vast.utc(d.tin)[w], 'R': d.R.to_numpy()[w], 'j': j}))
    T = pd.concat(T, ignore_index=True); T = T[T.t < '2023-01-01']; K = pd.date_range('2016-01-01', '2023-01-01'); dag = np.searchsorted(K.values, T.t.dt.floor('D').values); j, R = T.j.to_numpy(), T.R.to_numpy(); jaar = T.t.dt.year.to_numpy(); maand = (T.t.dt.year * 12 + T.t.dt.month).to_numpy(); L = len(K); print('trades', len(R))
    for naam, o in (('METER 7 dagen', {}), ('buur 5 dagen', {'a': 5}), ('buur 10 dagen', {'a': 10}), ('buur 14 dagen', {'a': 14}), ('alleen adressen', {'los': 'adressen'}), ('alleen boekingen', {'los': 'boekingen'}), ('alleen nieuw geld', {'los': 'geld'})):
        for soort in 'AB':
            W = np.column_stack([meter(f'{cm}/{m}.json', **o).reindex(K).to_numpy() for m in M])
            if soort == 'B': n = np.isfinite(W).sum(1, keepdims=True); W = np.where(n >= 4, W - (np.nansum(W, 1, keepdims=True) - np.nan_to_num(W)) / np.maximum(n - 1, 1), np.nan)
            f = lambda q, sel=slice(None): (lambda v, i: groep(v[i] > 0, R[sel][i], (j if soort == 'A' else maand)[sel][i]))(*(lambda v: (v, np.isfinite(v)))(W[(dag[sel] + q) % L, j[sel]]))
            h = [f(0, (jaar >= a) & (jaar <= b)) for a, b in ((2016, 2019), (2020, 2022))]; e = f(0); z = np.array([f(q) for q in np.random.default_rng(126).integers(60, L - 60, 2000 if not o else 500)]); p = [f(0, j == q) if soort == 'A' else np.nan for q in range(len(M))]
            print(f"{naam:18} {soort} | 2016-2019 {h[0]:+.2f}R, 2020-2022 {h[1]:+.2f}R | samen {e:+.2f}R, kans op toeval {np.nanmean(z >= e):5.1%}" + (f" | {sum(x > 0 for x in p)} van {len(M)} positief: " + ' '.join(f'{m} {x:+.2f}' for m, x in zip(M, p)) if soort == 'A' and not o else ''))


if __name__ == '__main__':
    {'koers': koers, 'toets': toets}[sys.argv[1]](*sys.argv[2:])
