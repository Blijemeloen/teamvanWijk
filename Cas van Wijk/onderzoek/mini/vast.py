# Ronde 124: informatie die achteraf niet verandert (bitcoin-netwerk, hefboomkosten van BTC-futures, rentebesluiten) naast de eigen trades van 1.3.
# python3 -B mini/vast.py <trades BTC echt> <trades BTC benadering 2014-2017> <trades goudtrend> <netwerk.json> <map fundingRate> <rente.csv> [nieuw]
#   trades: leer/oud.cjs (tin,tout,nr,R in servertijd). netwerk.json: Coin Metrics, CapMVRVCur CapMrktCurUSD AdrBalCnt AdrActCnt FeeTotNtv TxTfrCnt per dag. rente.csv: land,dag,rente (BIS).
#   Ronde 125: meter <maketo.csv> in plaats van 'nieuw' = de netwerkmeter met buren en tweede bron (bitcoin_addresses_daily.csv van Maketo, CC BY 4.0).
#   Zonder 'nieuw' alleen trades tot en met 2022. In plaats van 'nieuw': poort <uit.json> <naam> [<naam> ...] = de stand per uur voor o2/p38.cjs (optie poort, TVW_PREMIE).
# python3 -B mini/vast.py koers <map kraken> <5_EURUSD.npz> <uit BTC_M15.csv> = de BTC-benadering vanaf oktober 2013 uit uurslotkoersen; daarna: TVW_OUD=<map daarvan> node leer/oud.cjs B oud <uitmap> 2014 2.2
import sys, glob, json, io, zipfile, numpy as np, pandas as pd
UUR, DAG = pd.Timedelta(hours=1), pd.Timedelta(days=1)


def utc(ms):                                                                # servertijd (New York + 7 uur) naar UTC
    t = (pd.to_datetime(np.asarray(ms), unit='ms') - 7 * UUR).tz_localize('America/New_York', ambiguous=np.zeros(len(ms), bool), nonexistent='shift_forward'); return t.tz_convert('UTC').tz_localize(None)


def netwerk(f):
    d = pd.DataFrame(json.load(open(f))['data']); d.index = pd.to_datetime(d.pop('time').str[:10]); return d.drop(columns='asset').astype(float).sort_index()


def hefboom(map_):                                                          # betaling van kopers aan verkopers, elke acht uur
    r = []
    for f in sorted(glob.glob(map_ + '/*.zip')): z = zipfile.ZipFile(f); r.append(pd.read_csv(io.BytesIO(z.read(z.namelist()[0]))))
    d = pd.concat(r); s = pd.Series(d.last_funding_rate.to_numpy(float), pd.to_datetime(d.calc_time, unit='ms').dt.round('h')); return s[~s.index.duplicated()].sort_index()


def besluiten(f):                                                           # per dag het aantal verlagingen min verhogingen, per land
    d = pd.read_csv(f, header=None, names=['l', 'd', 'r'], parse_dates=['d']).drop_duplicates(['l', 'd']).pivot(index='d', columns='l', values='r').sort_index(); d = d.reindex(pd.date_range(d.index[0], d.index[-1])).ffill(); return -np.sign(d.diff().fillna(0))


def signalen(net, fr, rente):
    S = {}; late = lambda s, k=2 * DAG: s.dropna().set_axis(s.dropna().index + k)
    groei = lambda x, a, b: np.log(x / x.shift(a)) / a - np.log(x / x.shift(b)) / b; druk = lambda x, a, b=90: np.log(x.rolling(a).mean() / x.rolling(b).mean())
    n = netwerk(net); G = n.CapMrktCurUSD / n.CapMVRVCur
    S['G nieuw geld 7 dagen'] = late(groei(G, 7, 90)); S['G buur 3 dagen'] = late(groei(G, 3, 90)); S['G buur 14 dagen'] = late(groei(G, 14, 90)); S['G buur groter dan nul'] = late(np.log(G / G.shift(7)))
    S['H nieuwe houders 7 dagen'] = late(groei(n.AdrBalCnt, 7, 90)); S['H buur 14 dagen'] = late(groei(n.AdrBalCnt, 14, 90)); S['H buur 7 tegen 30'] = late(groei(n.AdrBalCnt, 7, 30))
    S['N drukte 7 dagen'] = late(druk(n.AdrActCnt, 7)); S['N buur 14 dagen'] = late(druk(n.AdrActCnt, 14)); S['N buur overboekingen'] = late(druk(n.TxTfrCnt, 7)); S['N buur kosten'] = late(druk(n.FeeTotNtv, 7))
    f = hefboom(fr); m = f.rolling(270).median()
    S['F lage hefboom 3 dagen'] = late(m - f.rolling(9).mean(), UUR); S['F buur 1 dag'] = late(m - f.rolling(3).mean(), UUR); S['F buur 7 dagen'] = late(m - f.rolling(21).mean(), UUR); S['F buur onder 0,01%'] = late(1e-4 - f.rolling(9).mean(), UUR)
    b = besluiten(rente); S['R verlagingen 90 dagen'] = late(b.sum(axis=1).rolling(90).sum(), DAG); S['R buur 180 dagen'] = late(b.sum(axis=1).rolling(180).sum(), DAG); S['R buur vier grote'] = late(b[['US', 'XM', 'JP', 'GB']].sum(axis=1).rolling(90).sum(), DAG)
    return S


def meter(net, maketo, a=7, zonder=None, adressen='CM'):                    # ronde 125: zes tellingen van het netwerk samen, elk gedeeld door de eigen spreiding van het jaar ervoor
    n = netwerk(net); m = pd.read_csv(maketo, parse_dates=['date']).set_index('date').sort_index(); G = n.CapMrktCurUSD / n.CapMVRVCur
    druk = lambda x: np.log(x.rolling(a).mean() / x.rolling(90).mean()); groei = lambda x: np.log(x / x.shift(a)) / a - np.log(x / x.shift(90)) / 90
    d = {'adressen': druk(n.AdrActCnt if adressen == 'CM' else m.active_addresses.astype(float)), 'boekingen': druk(n.TxTfrCnt), 'kosten': druk(n.FeeTotNtv), 'nieuw': druk(m.new_addresses.astype(float)), 'geld': groei(G), 'houders': groei(n.AdrBalCnt)}
    z = pd.DataFrame({k: v / v.shift(1).rolling(365).std() for k, v in d.items() if k != zonder}).dropna(); s = z.mean(axis=1); s.index += 2 * DAG; return s


def m15(x, uit, rond=2):                                                    # uurslot in UTC naar M15 in servertijd: elk uur loopt in vier gelijke stappen van het vorige slot naar dit slot
    v = x.shift(1).fillna(x); t = (x.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None) + 7 * UUR).as_unit('ms').asi8; D = []
    for k in range(4): a, b = (v + (x - v) * q / 4 for q in (k, k + 1)); D.append(pd.DataFrame({'t': t + k * 900000, 'o': a.to_numpy(), 'h': np.maximum(a, b).to_numpy(), 'l': np.minimum(a, b).to_numpy(), 'c': b.to_numpy(), 'v': 1}))
    pd.concat(D).sort_values('t', kind='stable').drop_duplicates('t').round(rond).to_csv(uit, index=False, header=False)


def paren(map_, eurusd, naam):                                              # uurslot van Kraken in dollar, en het europaar keer EURUSD van het einde van dat uur
    sys.argv = ['x', map_, '', '']; sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'); from premie import kraken
    s, e = (x[~x.index.duplicated()].sort_index() for x in (kraken(naam + 'USD', '1h'), kraken(naam + 'EUR', '1h')))
    z = np.load(eurusd); w = pd.Series(z['c'], pd.to_datetime(z['t'], unit='s')); w = w[~w.index.duplicated()].sort_index(); return s, pd.Series(e.to_numpy() * w.reindex(e.index + UUR, method='ffill').to_numpy(), e.index)


def koers(map_, eurusd, uit):
    s, e = paren(map_, eurusd, 'XBT'); s = pd.concat([e[(e.index >= '2013-10-01') & (e.index < '2016-01-01')], s[s.index >= '2016-01-01']]).dropna()     # tot en met 2015 is het dollarpaar daar te stil
    i = pd.date_range(s.index[0].floor('D'), '2022-12-31 23:00', freq='h'); x = s.reindex(i); r = np.log(x.ffill()).diff(); x[(r.abs() > .25) & ((r + r.shift(-1)).abs() < .3 * r.abs())] = np.nan; m15(x.ffill().dropna(), uit)


def toets(s, t, R, H, seed=124, N=2000):
    """verschil in R per trade tussen aan en uit; kans op toeval met hetzelfde signaal op een andere plek in de tijd"""
    g = (t >= s.index[0]) & (t >= pd.Timestamp(H[0][0])) & (t < pd.Timestamp(H[-1][1])); t, R = t[g], R[g]; s = s[s.index < t.max() + DAG]; i = np.searchsorted(s.index.values, t.values, 'right') - 1; v = s.to_numpy() > 0
    f = lambda a: R[a].mean() - R[~a].mean() if 0 < a.sum() < len(a) else np.nan; uit = []
    for a, b in H: m = (t >= pd.Timestamp(a)) & (t < pd.Timestamp(b)); x = v[i][m]; y, n = R[m][x], R[m][~x]; uit.append((y.mean() - n.mean(), x.mean(), len(x), y.mean(), n.mean()) if len(y) and len(n) else (np.nan, x.mean(), len(x), np.nan, np.nan))
    e = f(v[i]); L = len(v); stap = max(1, round(L / ((s.index[-1] - s.index[0]) / DAG))) * 60; z = np.array([f(v[(i + o) % L]) for o in np.random.default_rng(seed).integers(stap, L - stap, N)]); return uit, e, float(np.nanmean(z >= e))


def poort(uit, S, namen):
    u = pd.date_range('2017-06-01', '2026-12-24', freq='h'); ms = u.as_unit('ms').asi8; t = (utc(ms) + UUR).values; W = []
    for n in namen: s = S[n]; W.append(s.to_numpy()[np.searchsorted(s.index.values, t, 'right') - 1] / s.abs().max())
    json.dump({'n': list(range(1, len(namen) + 1)), 't': {str(int(a)): [round(float(x), 6) for x in r] for a, r in zip(ms, np.column_stack(W))}}, open(uit, 'w'), separators=(',', ':'))


if __name__ == '__main__':
    if sys.argv[1:2] == ['koers']: koers(*sys.argv[2:5]); sys.exit()
    B, K, T, NET, FR, RE, *rest = sys.argv[1:]; S = signalen(NET, FR, RE)
    if rest[:1] == ['poort']: poort(rest[1], S, rest[2:]); sys.exit()
    b, k, g = map(pd.read_csv, (B, K, T)); nieuw = 'nieuw' in rest; tb = utc(b.tin); tk = utc(k.tin); m = tk < pd.Timestamp('2018-01-01'); w = tb >= pd.Timestamp('2018-01-01')
    lang = (tk[m].append(tb[w]), np.r_[k.R.to_numpy()[m], b.R.to_numpy()[w]]); kort = (tb, b.R.to_numpy()); goud = (utc(g.tin), g.R.to_numpy())
    D = {'G': (lang, [('2014-01-01', '2018-01-01'), ('2018-01-01', '2021-01-01'), ('2021-01-01', '2023-01-01')]), 'F': (kort, [('2020-04-01', '2021-07-01'), ('2021-07-01', '2023-01-01')]), 'R': (goud, [('2007-01-01', '2015-01-01'), ('2015-01-01', '2023-01-01')])}; D['H'] = D['N'] = D['G']
    if rest[:1] == ['meter']:
        V = {'M netwerkmeter 7 dagen': {}, **{f'M buur {a} dagen': {'a': a} for a in (5, 10, 14)}, **{f'M buur zonder {x}': {'zonder': x} for x in ('adressen', 'boekingen', 'kosten', 'nieuw', 'geld', 'houders')}, 'M adressen van Maketo': {'adressen': 'MK'}}
        S = {n: meter(NET, rest[1], **o) for n, o in V.items()}; D['M'] = D['G']
    for n, s in S.items():
        (t, R), H = D[n[0]]; h, e, p = toets(s, t, R, H if not nieuw else [('2023-01-01', '2027-01-01')])
        print(f"{n:26} verschil {' / '.join(f'{x[0]:+.2f}R' for x in h)} | samen {e:+.2f}R, kans op toeval {p:5.1%} | aan in {' / '.join(f'{100 * x[1]:.0f}%' for x in h)} van {' / '.join(str(x[2]) for x in h)} trades | aan {' / '.join(f'{x[3]:+.2f}' for x in h)}, uit {' / '.join(f'{x[4]:+.2f}' for x in h)}")
