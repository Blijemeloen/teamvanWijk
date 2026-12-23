# Ronde 115 C: posities van grote handelaren (COT, weekcijfers van de CFTC) als voorwaarde voor de goud- en BTC-trend.
# Bron: Hugging Face dragonlimited/Dragon-Finance-Commodities, data/cftc/0000.tar (openbaar werk van de Amerikaanse overheid). Koersen en cijfers staan niet in de repo.
# python3 -I cot.py lees <map met deacot*.zip> <cot.csv>
# python3 -I cot.py standen|buren <cot.csv> <map>     schrijft <map>/<stap>-goud.json en -btc.json (voor TVW_PREMIE) en <stap>-*-lijst.json (voor o2/p110k.cjs)
# python3 -I cot.py week <cot.csv> <XAU_M5.csv> <BTC_M15.csv>     alleen ter informatie: koers van de week erna, t/m 2022
import sys, glob, io, json, os, zipfile
import numpy as np, pandas as pd

CODES = {'088691': 'goud', '133741': 'btc'}
# Stilstand bij de CFTC: cijfers van die weken gelden pas vanaf de laatste datum (streng).
STIL = [('2013-10-01', '2013-10-22', '2013-11-01'), ('2018-12-24', '2019-03-05', '2019-03-12'), ('2023-01-31', '2023-03-14', '2023-03-21'), ('2025-09-30', '2026-01-20', '2026-01-27')]
KOL = {'Open Interest (All)': 'oi', 'Noncommercial Positions-Long (All)': 'sl', 'Noncommercial Positions-Short (All)': 'ss', 'Nonreportable Positions-Long (All)': 'kl', 'Nonreportable Positions-Short (All)': 'ks'}


def lees(map_, uit):
    d = []
    for z in sorted(glob.glob(map_ + '/deacot*.zip')):
        if int(os.path.basename(z)[6:10]) < 2006:
            continue
        with zipfile.ZipFile(z) as f:
            x = pd.read_csv(io.BytesIO(f.read(f.namelist()[0])), low_memory=False, dtype={'CFTC Contract Market Code': str})
        x.columns = [c.strip() for c in x.columns]; k = x['CFTC Contract Market Code'].str.strip().map(CODES); x = x[k.notna()]
        d.append(x[['As of Date in Form YYYY-MM-DD', *KOL]].rename(columns={'As of Date in Form YYYY-MM-DD': 'dag', **KOL}).assign(markt=k[k.notna()]))
    d = pd.concat(d).sort_values(['markt', 'dag']); d.to_csv(uit, index=False)
    for m, g in d.groupby('markt'):
        print(m, len(g), 'weken', g.dag.min(), 't/m', g.dag.max(), 'dubbel', int(g.dag.duplicated().sum()))


def reeks(bestand, markt):
    g = pd.read_csv(bestand, parse_dates=['dag']); g = g[g.markt == markt].drop_duplicates('dag').set_index('dag').sort_index()
    bekend = pd.Series(g.index + pd.Timedelta(days=7), index=g.index)             # cijfer van dinsdag, gebruikt vanaf de dinsdag erna
    for a, z, k in STIL:
        w = (g.index >= a) & (g.index <= z); bekend[w] = bekend[w].clip(lower=pd.Timestamp(k))
    assert (bekend.values[1:] >= bekend.values[:-1]).all()
    return (g.sl - g.ss) / g.oi, (g.kl - g.ks) / g.oi, g.oi.astype(float), bekend


def plek(x, n):                                                                   # deel van de vorige n-1 weken dat lager was; nan = te weinig weken
    return x.rolling(n).apply(lambda z: (z[-1] > z[:-1]).mean(), raw=True)


def midden(x, n):
    r = plek(x, n); return np.where(r.isna(), 0, np.sign(r - .5))


def verschil(x, n): return np.sign(x.diff(n)).fillna(0).values


def zet(d, bekend, map_, naam):                                                   # d = {naam voorwaarde: (standen per week, extra weken wachten)}
    uren = pd.date_range('2006-01-10', '2026-12-31 23:00', freq='h'); X = []
    for v, later in d.values():
        s = pd.Series(v, index=bekend.values + np.timedelta64(7 * later, 'D')); X.append(s[~s.index.duplicated(keep='last')].reindex(uren, method='ffill').fillna(0).astype(int).values)
    pad = os.path.join(map_, naam); json.dump({'n': list(range(1, len(d) + 1)), 't': dict(zip(uren.as_unit('ms').asi8.tolist(), np.array(X).T.tolist()))}, open(pad + '.json', 'w'))
    json.dump([{'naam': 'nu'}] + [{'naam': f'{n} {doe}', 'poort': {'premie': i, 'doe': doe}} for i, n in enumerate(d, 1) for doe in ('hoger', 'lager')], open(pad + '-lijst.json', 'w'))


def zes(net, klein, oi):
    r = plek(net, 52); return {'midden 52 weken': midden(net, 52), 'niet te vol': np.where(r.isna(), 0, np.where(r <= .8, 1, -1)), 'erbij 4 weken': verschil(net, 4), 'erbij 13 weken': verschil(net, 13), 'klein erbij 4 weken': verschil(klein, 4), 'contracten erbij 4 weken': verschil(oi, 4)}


def week(cot, goud, btc):
    for m, f, van in (('goud', goud, '2007'), ('btc', btc, '2019')):
        d = pd.read_csv(f, header=None); p = pd.Series(d[4].values, index=pd.to_datetime(d[0], unit='ms')).resample('D').last().dropna()
        net, klein, oi, b = reeks(cot, m); S = pd.DataFrame(zes(net, klein, oi), index=b.values); S = S[~S.index.duplicated(keep='last')]
        q = p.reindex(p.index.union(S.index)).ffill(); r = np.log(q.reindex(S.index + pd.Timedelta(days=7), method='ffill').values / q.reindex(S.index).values) * 1e4
        k = (S.index >= van) & (S.index < '2022-12-25'); S, r = S[k], r[k]; print(m, len(r), 'weken')
        for c in S:
            a, z = r[S[c].values > 0], r[S[c].values < 0]; t = (a.mean() - z.mean()) / np.sqrt(a.var(ddof=1) / len(a) + z.var(ddof=1) / len(z))
            print(f'  {c:<26} hoger {a.mean():+5.0f} bp per week ({len(a)}) lager {z.mean():+5.0f} ({len(z)}) t {t:+.2f}')


if __name__ == '__main__':
    stap, a = sys.argv[1], sys.argv[2:]
    if stap == 'lees':
        lees(*a)
    elif stap == 'week':
        week(*a)
    elif stap in ('standen', 'buren'):
        for m in ('goud', 'btc'):
            net, klein, oi, b = reeks(a[0], m)
            d = {n: (v, 0) for n, v in zes(net, klein, oi).items()} if stap == 'standen' else {**{f'erbij {n} weken': (verschil(net, n), 0) for n in (2, 3, 4, 5, 6, 8)}, 'erbij 4 weken, week later': (verschil(net, 4), 1), **{f'midden {n} weken': (midden(net, n), 0) for n in (26, 39, 52, 78, 104, 156)}, 'midden 52 weken, week later': (midden(net, 52), 1)}
            zet(d, b, a[1], f'{stap}-{m}')
    else:
        sys.exit('stap: lees, standen, buren of week')
