# Ronde 124: informatie die achteraf niet verandert (bitcoin-netwerk, hefboomkosten van BTC-futures, rentebesluiten) naast de eigen trades van 1.3.
# python3 -B mini/vast.py <trades BTC echt> <trades BTC benadering 2014-2017> <trades goudtrend> <netwerk.json> <map fundingRate> <rente.csv> [nieuw]
#   trades: leer/oud.cjs (tin,tout,nr,R in servertijd). netwerk.json: Coin Metrics, CapMVRVCur CapMrktCurUSD AdrBalCnt AdrActCnt FeeTotNtv TxTfrCnt per dag. rente.csv: land,dag,rente (BIS).
#   Zonder 'nieuw' alleen trades tot en met 2022. In plaats van 'nieuw': poort <uit.json> <naam> [<naam> ...] = de stand per uur voor o2/p38.cjs (optie poort, TVW_PREMIE).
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
    B, K, T, NET, FR, RE, *rest = sys.argv[1:]; S = signalen(NET, FR, RE)
    if rest[:1] == ['poort']: poort(rest[1], S, rest[2:]); sys.exit()
    b, k, g = map(pd.read_csv, (B, K, T)); nieuw = 'nieuw' in rest; tb = utc(b.tin); tk = utc(k.tin); m = tk < pd.Timestamp('2018-01-01'); w = tb >= pd.Timestamp('2018-01-01')
    lang = (tk[m].append(tb[w]), np.r_[k.R.to_numpy()[m], b.R.to_numpy()[w]]); kort = (tb, b.R.to_numpy()); goud = (utc(g.tin), g.R.to_numpy())
    D = {'G': (lang, [('2014-01-01', '2018-01-01'), ('2018-01-01', '2021-01-01'), ('2021-01-01', '2023-01-01')]), 'F': (kort, [('2020-04-01', '2021-07-01'), ('2021-07-01', '2023-01-01')]), 'R': (goud, [('2007-01-01', '2015-01-01'), ('2015-01-01', '2023-01-01')])}; D['H'] = D['N'] = D['G']
    for n, s in S.items():
        (t, R), H = D[n[0]]; h, e, p = toets(s, t, R, H if not nieuw else [('2023-01-01', '2027-01-01')])
        print(f"{n:26} verschil {' / '.join(f'{x[0]:+.2f}R' for x in h)} | samen {e:+.2f}R, kans op toeval {p:5.1%} | aan in {' / '.join(f'{100 * x[1]:.0f}%' for x in h)} van {' / '.join(str(x[2]) for x in h)} trades | aan {' / '.join(f'{x[3]:+.2f}' for x in h)}, uit {' / '.join(f'{x[4]:+.2f}' for x in h)}")
