# Ronde 127: alle zwakke signalen samen laten stemmen (goudmeter 14 stemmen, bitcoinmeter 12) naast de eigen trades van 1.3.
# python3 -B mini/meter.py <bronnen.json> dekking                     per stem: vanaf wanneer bekend en hoe vaak voor (geen uitkomsten)
# python3 -B mini/meter.py <bronnen.json> toets [nieuw]               A goudtrend, B Azië, C BTC-trend, D goud los; zonder 'nieuw' alleen tot en met 2022
# python3 -B mini/meter.py <bronnen.json> poort <uit.json>            de stand per uur voor o2/p38.cjs (optie poort, TVW_PREMIE)
# bronnen.json: paden naar de cijfers (niet in de repo): npz (D_*.npz van ronde 99), dfii, infl (FRED), ust (map met jaarbestanden van treasury.gov), rente (BIS, 17 banken), omloop (map van mini/omloop.py),
#   gld (archief van api.spdrgoldshares.com), cot (mini/cot.py lees), gpr (gpr.dta), tr (map van leer/oud.cjs T en A plus premie.pkl van mini/eigen.py), sh (lijst csv van flow/shtoets.py), nem (parquet), zilver (map parquet per uur),
#   mand (mini/mand.py), kraken (map), net (Coin Metrics btc), fr (map fundingRate), fng (alternative.me), stabiel (Coin Metrics SplyCur usdt en usdc), btc (trades echt), btckr (trades benadering 2014-2017)
import sys, os, glob, json, re, zipfile, numpy as np, pandas as pd
from xml.etree import ElementTree as ET
from pandas.tseries.holiday import USFederalHolidayCalendar
from pandas.tseries.offsets import CustomBusinessDay
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vast import utc, netwerk, hefboom, besluiten
UUR, DAG, USD2 = pd.Timedelta(hours=1), pd.Timedelta(days=1), 2 * CustomBusinessDay(calendar=USFederalHolidayCalendar())
BR = json.load(open(sys.argv[1])); KAS = {}
OUD = 45 * DAG                                                              # een cijfer ouder dan dit telt als onbekend


def een(naam, maak):
    if naam not in KAS: KAS[naam] = maak()
    return KAS[naam]


def dagkoers(n):                                                            # slot van de dag (17.00 uur New York), op het moment dat hij bekend is
    def m():
        z = np.load(f"{BR['npz']}/D_{n}.npz"); t = pd.to_datetime(z['t'], unit='s'); d = (z['t'] + 3 * 3600) // 86400; g = (d + 3) % 7 < 5
        s = pd.Series(z['c'][g].astype(float), t[g] + DAG); return s[~s.index.duplicated(keep='last')].sort_index()
    return een('D' + n, m)


def omloop(naam):                                                           # de functies van ronde 116, met hun eigen wachttijden
    def m():
        a, sys.argv = sys.argv, ['x', 'standen', BR['omloop'], '']
        import omloop as o
        sys.argv = a; s = {'dollars': o.dollars, 'kracht': o.kracht}[naam](); s.index = pd.DatetimeIndex(s.index); return s.dropna()
    return een(naam, m)


def blad(pad, deel):                                                        # xlsx zonder extra pakket: rijen als {kolom: tekst}
    N = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'; z = zipfile.ZipFile(pad)
    tekst = [''.join(t.text or '' for t in s.iter(N + 't')) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    for r in ET.fromstring(z.read(deel)).iter(N + 'row'):
        yield {re.match('[A-Z]+', c.get('r'))[0]: tekst[int(c.find(N + 'v').text)] if c.get('t') == 's' else c.find(N + 'v').text for c in r if c.find(N + 'v') is not None}


def goudfonds():
    d = {}
    for r in blad(BR['gld'], 'xl/worksheets/sheet2.xml'):
        try: d[pd.to_datetime(r['A'], format='%d-%b-%Y')] = float(r['J'].replace(',', ''))
        except (KeyError, ValueError): pass                                 # kop en feestdagen
    s = pd.Series(d).sort_index(); return s[s > 0]


def fred(f): d = pd.read_csv(f); return pd.to_numeric(d.iloc[:, 1], errors='coerce').set_axis(pd.to_datetime(d.iloc[:, 0])).dropna()
def tweejaars(): d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(BR['ust'] + '/*.csv'))]); return pd.to_numeric(d['2 Yr'], errors='coerce').set_axis(pd.to_datetime(d.Date, format='%m/%d/%Y')).dropna().sort_index()
def laat(s, hoe): s = s.dropna(); return s.set_axis(pd.DatetimeIndex([x + hoe for x in s.index]))
def uurgoud(): u = pd.read_csv(BR['tr'] + '/T-oud-uur.csv'); s = pd.Series(u.c.to_numpy(), utc(u.t) + UUR); return s[~s.index.duplicated(keep='last')].sort_index()


def cot():
    g = pd.read_csv(BR['cot'], parse_dates=['dag']); g = g[g.markt == 'goud'].drop_duplicates('dag').set_index('dag').sort_index()
    from cot import STIL
    b = pd.Series(g.index + 7 * DAG, index=g.index)
    for a, z, k in STIL: w = (g.index >= a) & (g.index <= z); b[w] = b[w].clip(lower=pd.Timestamp(k))
    return (g['Noncommercial Positions-Long (All)'] - g['Noncommercial Positions-Short (All)']) / g['Open Interest (All)'], b


def zilver():
    x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(BR['zilver'] + '/*.parquet'))]).drop_duplicates('time').sort_values('time')
    return pd.Series(x['high'].to_numpy(float), pd.to_datetime(x['time'], unit='s') if np.issubdtype(x['time'].dtype, np.number) else pd.DatetimeIndex(x['time']).tz_localize(None))


def mijn():
    n = pd.read_parquet(BR['nem'], columns=['ts', 'close']); t = pd.DatetimeIndex(n.ts).tz_convert('America/New_York'); m = t.hour * 60 + t.minute; g = (m >= 570) & (m < 960)
    c = pd.Series(n.close.to_numpy()[g], t[g].normalize() + 16 * UUR).groupby(level=0).last(); c.index = c.index.tz_convert('UTC').tz_localize(None); r = np.log(c) - np.log(een('uurgoud', uurgoud).reindex(c.index, method='ffill', tolerance=4 * UUR))
    return r.where(r.diff().abs() < .25).dropna()                           # splitsing van het aandeel eruit


def munten():                                                               # dagslot van de munten van ronde 123
    a, sys.argv = sys.argv, ['x', BR['kraken'], '', '']
    from premie import kraken
    sys.argv = a; C = {}
    for n in 'ETH LTC XRP DASH XMR ADA DOT XDG SOL AVAX LINK UNI XLM ALGO GRT IMX FET ICP NEAR XTZ MANA SAND BCH ETC AAVE'.split():
        for q in (n + 'USD', 'X' + n + 'ZUSD'):
            try: C[n] = kraken(q, '1d'); break
            except ValueError: pass
    K = pd.DataFrame({n: c[~c.index.duplicated()] for n, c in C.items()}); return K.reindex(pd.date_range(K.index[0], K.index[-1])).ffill(limit=3)


def stabiel():
    d = pd.DataFrame(json.load(open(BR['stabiel']))['data']); d['t'] = pd.to_datetime(d.time.str[:10]); p = d.pivot(index='t', columns='asset', values='SplyCur').astype(float); return p.usdt + p.usdc.fillna(0)


def sentiment(): d = json.load(open(BR['fng']))['data']; return pd.Series({pd.Timestamp(int(x['timestamp']), unit='s').normalize(): float(x['value']) for x in d}).sort_index()


def goud(k=1):                                                              # positief = goed voor goud; k = zoveel keer het venster
    n = lambda x: max(1, round(x * k)); S = {}
    p = pd.DataFrame({q: s * np.log(dagkoers(q)) for q, s in dict(EURUSD=1, GBPUSD=1, AUDUSD=1, NZDUSD=1, USDJPY=-1, USDCAD=-1, USDCHF=-1).items()}).ffill().dropna().mean(axis=1); S['dollar'] = laat(p.diff(n(20)), UUR)
    S['echte rente'] = laat(-een('dfii', lambda: fred(BR['dfii'])).diff(n(20)), USD2); S['inflatie'] = laat(een('infl', lambda: fred(BR['infl'])).diff(n(20)), USD2); S['tweejaarsrente'] = laat(-een('ust', tweejaars).diff(n(20)), USD2)
    S['verlagingen'] = laat(een('rente', lambda: besluiten(BR['rente']).sum(axis=1)).rolling(n(90)).sum(), DAG); S['dollars in omloop'] = omloop('dollars').diff(n(28)).dropna(); S['goudfonds'] = laat(een('gld', goudfonds).diff(n(20)), USD2)
    c, b = een('cot', cot); v = c.diff(n(4)); v.index = pd.DatetimeIndex(b.values); v = v.dropna(); S['speculanten'] = v[~v.index.duplicated(keep='last')]
    g = een('gpr', lambda: pd.read_stata(BR['gpr'], columns=['date', 'GPRD']).set_index('date').GPRD); m = g.rolling(7).mean(); m = (m - m.rolling(n(60)).median()).dropna(); S['onrust'] = laat(m[m.index.dayofweek == 6], 2 * DAG)
    P = een('premie', lambda: pd.read_pickle(BR['tr'] + '/premie.pkl')); S['China-premie'] = laat((P - P.rolling(n(60)).mean()) / P.rolling(n(60)).std(), UUR)
    d = een('sh', lambda: pd.concat([pd.read_csv(f, usecols=['dag', 'tot']) for f in BR['sh']]).drop_duplicates('dag').set_index('dag').tot); d = d.set_axis(pd.to_datetime(d.index, unit='ms')).sort_index(); x = d.rolling(n(5)).mean(); w = x.shift(1).rolling(60, min_periods=30); S['Shanghai'] = laat((x - w.mean()) / w.std(), 8 * UUR)
    r = een('mijn', mijn); S['goudmijn'] = laat(r - r.shift(n(20)), UUR)
    h = een('zilver', zilver); nieuw = (h >= h.rolling(48).max().shift(1)).to_numpy(); j = np.arange(len(h)); q = np.maximum.accumulate(np.where(nieuw, j, -1)); S['zilver'] = pd.Series(np.where((q >= 0) & (j - q < n(24)), 1., -1.), h.index + UUR)[100:]
    m = een('mand', lambda: pd.read_csv(BR['mand'], header=None, names=['t', 'h', 'l', 'c', 'usd']).set_index('t')); a = n(48); hi, lo = m.h.rolling(a + 1).max(), m.l.rolling(a + 1).min(); s = pd.Series(np.where(m.c >= hi - .25 * (hi - lo), 1., -1.), utc(m.index) + UUR)[a + 1:]; S['mand'] = s[~s.index.duplicated(keep='last')].sort_index()
    return S


def bitcoin(k=1):                                                           # positief = goed voor bitcoin
    n = lambda x: max(1, round(x * k)); S = {}; late = lambda s, w=2 * DAG: laat(s, w); c = dagkoers('US100'); S['US100'] = laat(c - c.rolling(n(20)).mean(), UUR)
    S['dollars in omloop'] = omloop('dollars').diff(n(28)).dropna(); r = omloop('kracht'); S['rekenkracht'] = (r.rolling(n(30)).mean() - r.rolling(n(60)).mean()).dropna()
    A = een('munten', munten); h = A.rolling(n(20)).mean(); S['breedte'] = laat((A > h).where(h.notna() & A.notna()).astype(float).mean(axis=1).where(h.notna().sum(axis=1) >= 5) - .4999, DAG + UUR)
    N = een('net', lambda: netwerk(BR['net'])); G = N.CapMrktCurUSD / N.CapMVRVCur; a = n(7); groei = lambda x: np.log(x / x.shift(a)) / a - np.log(x / x.shift(90)) / 90
    S['nieuw geld'] = late(groei(G)); S['nieuwe houders'] = late(groei(N.AdrBalCnt)); S['drukte'] = late(np.log(N.AdrActCnt.rolling(a).mean() / N.AdrActCnt.rolling(90).mean()))
    f = een('fr', lambda: hefboom(BR['fr'])); S['lage hefboom'] = laat(f.rolling(270).median() - f.rolling(n(9)).mean(), UUR)
    u = pd.date_range('2012-12-01', '2026-12-31'); slecht = np.zeros(len(u), bool)
    for x in ('2012-11-28', '2016-07-09', '2020-05-11', '2024-04-20'): slecht |= (u >= pd.Timestamp(x) + pd.DateOffset(months=18)) & (u < pd.Timestamp(x) + pd.DateOffset(months=30))
    S['halvering'] = pd.Series(np.where(slecht, -1., 1.), u); m = N.CapMVRVCur; S['MVRV'] = late(m - m.rolling(n(180)).mean())
    S['sentiment'] = laat(een('fng', sentiment).rolling(n(30), min_periods=max(1, n(30) - 5)).mean() - 49.9999, DAG); s = een('stabiel', stabiel); S['stablecoins'] = late(np.log(s / s.shift(n(30))).clip(-5, 5) + 1e-12)
    return S


SOORT = {'goud': {'dollar': 'dollar', 'echte rente': 'rente', 'inflatie': 'rente', 'tweejaarsrente': 'rente', 'verlagingen': 'rente', 'dollars in omloop': 'geld', 'goudfonds': 'geld', 'speculanten': 'speculanten', 'onrust': 'onrust', 'China-premie': 'China', 'Shanghai': 'China', 'goudmijn': 'metaal', 'zilver': 'metaal', 'mand': 'mand'},
         'btc': {'US100': 'beurs', 'dollars in omloop': 'geld', 'stablecoins': 'geld', 'rekenkracht': 'netwerk', 'nieuw geld': 'netwerk', 'nieuwe houders': 'netwerk', 'drukte': 'netwerk', 'breedte': 'munten', 'sentiment': 'munten', 'lage hefboom': 'hefboom', 'halvering': 'cyclus', 'MVRV': 'cyclus'}}


def op(s, u):                                                               # laatste bekende waarde op elk moment u
    i = np.searchsorted(s.index.values, u.values, 'right') - 1; g = i >= 0; v = np.full(len(u), np.nan); v[g] = s.to_numpy(float)[i[g]]; v[g] = np.where(u.values[g] - s.index.values[i[g]] <= OUD.to_timedelta64(), v[g], np.nan); return v


def meter(S, u, hoe='stem', soort=None, zonder=None):
    """gemiddelde stem per moment u; hoe='sterkte': elk gedeeld door de eigen spreiding van het jaar ervoor; soort: eerst per soort bron"""
    K = {}
    for n, s in S.items():
        if n == zonder: continue
        if hoe == 'sterkte' and not set(np.unique(s.dropna())) <= {-1., 1.}: s = (s / s.shift(1).rolling('365D', min_periods=20).std()).replace([np.inf, -np.inf], np.nan).dropna()
        v = op(s, u); K[n] = v if hoe == 'sterkte' else np.where(v == 0, np.nan, np.sign(v))
    M = pd.DataFrame(K); M = M.T.groupby(soort).mean().T if soort else M
    return M.mean(axis=1).to_numpy()


def buren(maak, markt, zes=None):                                           # naam: (stemmen, instelling van meter)
    kies = lambda k=1: {n: s for n, s in maak(k).items() if not zes or n in zes}
    B = kies(); V = {'hoofdversie': (B, {}), 'vensters half': (kies(.5), {}), 'vensters dubbel': (kies(2), {}), 'vensters driedubbel': (kies(3), {}), 'sterkte': (B, {'hoe': 'sterkte'}), 'per soort': (B, {'soort': SOORT[markt]})}
    return {**V, **{f'zonder {n}': (B, {'zonder': n}) for n in B}}


def toets(S, o, delen, seed=127, N=2000):
    """delen: [(begin, einde, tijden UTC, R, richting)]; verschil in R per trade tussen aan en uit per deel, en kans op toeval met de meter op een andere plek in de tijd"""
    u = pd.date_range(delen[0][0], delen[-1][1], freq='h', inclusive='left'); m = meter(S, u, **o); I, R, D, uit = [], [], [], []
    for a, b, t, r, d in delen:
        g = (t >= pd.Timestamp(a)) & (t < pd.Timestamp(b)); i = np.searchsorted(u.values, t[g].values, 'right') - 1; aan = np.nan_to_num(m[i]) * d[g] > 0; y, n = r[g][aan], r[g][~aan]
        uit.append((y.mean() - n.mean() if len(y) and len(n) else np.nan, aan.mean(), len(aan), y.mean() if len(y) else np.nan, n.mean() if len(n) else np.nan)); I.append(i); R.append(r[g]); D.append(d[g])
    i, r, d = map(np.concatenate, (I, R, D)); v = np.nan_to_num(m); L = len(u); f = lambda a: r[a].mean() - r[~a].mean() if 0 < a.sum() < len(a) else np.nan
    e = f(v[i] * d > 0); z = np.array([f(v[(i + x) % L] * d > 0) for x in np.random.default_rng(seed).integers(1440, L - 1440, N)]); return uit, e, float(np.nanmean(z >= e))


def los(S, o, delen):                                                       # D: goud kopen als de meter boven nul staat, verkopen eronder
    g = een('uurgoud', uurgoud); x = dagkoers('EURUSD').index; x = x[(x >= g.index[0]) & (x <= g.index[-1])]; p = g.reindex(x, method='ffill', tolerance=6 * UUR).dropna(); r = np.log(p.shift(-1) / p); v = r.shift(1).rolling(60).std()
    w = pd.Series(np.sign(np.nan_to_num(meter(S, p.index, **o))), p.index) * .01 / v; w = w.where(v.notna(), 0); nacht = pd.Series(np.r_[np.diff(p.index.values) / np.timedelta64(1, 'D'), 1], p.index).round()
    y = (w * r - w.clip(lower=0) * nacht * 1.7e-4 - (w - w.shift(1).fillna(0)).abs() * 1.25e-4).dropna(); q = lambda a, b: (lambda z: z.mean() / z.std() * 252 ** .5)(y[(y.index >= a) & (y.index < b)]); return [q(a, b) for a, b in delen]


if __name__ == '__main__':
    stap, rest = sys.argv[2], sys.argv[3:]
    if stap == 'dekking':
        u = pd.date_range('2007-01-01', '2026-12-20', freq='h')
        for markt, maak in (('goud', goud), ('btc', bitcoin)):
            S = maak(); print(markt, len(S), 'stemmen')
            for n, s in S.items(): v = op(s, u); g = ~np.isnan(v); print(f"  {n:18} bekend vanaf {s.index[0]} t/m {s.index[-1]} | voor {100 * (v[g] > 0).mean():3.0f}% van de uren, onbekend {100 * (~g).mean():3.0f}%")
        sys.exit()
    if stap == 'poort':                                                     # kolom 1-6 bitcoinmeter, 7-12 goudmeter: hoofdversie, vensters half, dubbel, driedubbel, sterkte, per soort
        u = pd.date_range('2017-06-01', '2026-12-24', freq='h'); ms = u.as_unit('ms').asi8; t = utc(ms) + UUR; W = [meter(X, t, **o) for V in (buren(bitcoin, 'btc'), buren(goud, 'goud')) for n, (X, o) in V.items() if n[:7] != 'zonder ']
        json.dump({'n': list(range(1, len(W) + 1)), 't': {str(int(a)): [round(float(x), 4) if x == x else 0 for x in q] for a, q in zip(ms, np.column_stack(W))}}, open(rest[0], 'w'), separators=(',', ':')); sys.exit()
    nieuw = 'nieuw' in rest; NW = [('2023-01-01', '2027-01-01')]; PG = NW if nieuw else [('2007-01-01', '2015-01-01'), ('2015-01-01', '2023-01-01')]
    lees = lambda f: (lambda d: (utc(d.tin), d.R.to_numpy(), d.nr.to_numpy()))(pd.read_csv(f)); T, A, B, K = map(lees, (BR['tr'] + '/T-oud-trades.csv', BR['tr'] + '/A-oud-trades.csv', BR['btc'], BR['btckr'])); een_ = lambda x: np.ones(len(x[0]))
    dag12 = [n for n in goud() if n not in ('zilver', 'mand')]; GT, GA, BT = buren(goud, 'goud'), buren(goud, 'goud', dag12), buren(bitcoin, 'btc')
    DEEL = {'A goudtrend': (GT, [(a, b, T[0], T[1], een_(T)) for a, b in PG]), 'B Azië': (GA, [(a, b, *A[:2], A[2].astype(float)) for a, b in PG]),
            'C BTC-trend': (BT, [('2023-01-01', '2027-01-01', *B[:2], een_(B))] if nieuw else [('2014-01-01', '2018-01-01', *K[:2], een_(K)), ('2018-01-01', '2021-01-01', *B[:2], een_(B)), ('2021-01-01', '2023-01-01', *B[:2], een_(B))])}
    for naam, (V, delen) in DEEL.items():
        print(naam)
        for n, (S, o) in V.items():
            h, e, p = toets(S, o, delen, N=2000 if n[:7] != 'zonder ' else 200)
            print(f"  {n:26} verschil {' / '.join(f'{x[0]:+.2f}R' for x in h)} | samen {e:+.2f}R, kans op toeval {p:5.1%} | aan in {' / '.join(f'{100 * x[1]:.0f}%' for x in h)} van {' / '.join(str(x[2]) for x in h)} trades | aan {' / '.join(f'{x[3]:+.2f}' for x in h)}, uit {' / '.join(f'{x[4]:+.2f}' for x in h)}", flush=True)
    print('D goud los, Sharpe na kosten')
    for n, (S, o) in GA.items(): print(f"  {n:26} {' / '.join(f'{x:+.2f}' for x in los(S, o, PG))}", flush=True)
