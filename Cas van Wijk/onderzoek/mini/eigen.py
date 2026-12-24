# Ronde 123: nieuwe informatie over goud en BTC zelf (China-premie, goudmijnen, breedte van de cryptomarkt, bitcoins van en naar beurzen) naast de eigen trades van 1.3.
# python3 -B mini/eigen.py <map trades van leer/oud.cjs> <map Shanghai M5 per dag> <map USDCNH H1> <NEM.parquet> <map kraken> <beursstromen.csv> [nieuw]
# Zonder 'nieuw' alleen trades tot en met 2022. Signaal positief = aan. Elk signaal draagt het moment (UTC) vanaf wanneer het bekend is.
# In plaats van 'nieuw': poort <uit.json> [venster:dagen later bekend[:dagen verschoven] ...] = de voorwaarde uit bron D per uur voor o2/p38.cjs (optie poort, TVW_PREMIE); standaard 7:2 14:2 30:2.
import sys, os, glob, re, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TR, SH, CNH, NEM, KR, BS = sys.argv[1:7]; NIEUW = 'nieuw' in sys.argv[7:]; a_ = sys.argv; sys.argv = ['x', KR, '', '']; from premie import kraken; sys.argv = a_
UUR, DAG = pd.Timedelta(hours=1), pd.Timedelta(days=1)


def utc(ms):                                                                # servertijd (New York + 7 uur) naar UTC
    t = (pd.to_datetime(np.asarray(ms), unit='ms') - 7 * UUR).tz_localize('America/New_York', ambiguous=np.zeros(len(ms), bool), nonexistent='shift_forward'); return t.tz_convert('UTC').tz_localize(None)


def uren(k): u = pd.read_csv(f'{TR}/{k}-oud-uur.csv'); s = pd.Series(u.c.to_numpy(), utc(u.t) + UUR); return s[~s.index.duplicated(keep='last')].sort_index()   # slot van het uur, op het moment dat het bekend is
GOUD = uren('T')


def china():
    kas = f'{TR}/premie.pkl'
    if os.path.exists(kas): return pd.read_pickle(kas)
    f = sorted(glob.glob(f'{CNH}/*.parquet')); d = pd.concat([x for x in map(pd.read_parquet, f) if len(x)]).drop_duplicates('time').sort_values('time'); cn = pd.Series(d.close.to_numpy(), pd.to_datetime(d.time, unit='s') + UUR); uit = {}
    for p in sorted(glob.glob(f'{SH}/*.csv')):
        dag = pd.Timestamp(re.search(r'(\d{8})', os.path.basename(p))[1]); x = pd.read_csv(p, header=None, usecols=[0, 1, 5, 6, 9]); x.columns = ['t', 'c', 'slot', 'vol', 'oi']; t = pd.to_datetime(x.t, unit='ms'); x = x[(t >= dag + 5.5 * UUR) & (t < dag + 7 * UUR) & (x.vol > 0)]
        if not len(x): continue
        q = x.groupby('c').agg(slot=('slot', 'last'), oi=('oi', 'last')); q = q[q.oi >= .1 * q.oi.max()]; tau = np.array([(pd.Timestamp(2000 + int(c[2:4]), int(c[4:6]), 15) - dag).days / 365 for c in q.index]); y = np.log(q.slot.to_numpy()); w = q.oi.to_numpy(float)
        uit[dag + 7 * UUR] = (y[0], tau[0], np.nan) if len(q) < 2 else (lambda b: (np.average(y, weights=w), np.average(tau, weights=w), b))(np.polyfit(tau, y, 1, w=np.sqrt(w))[0])
    z = pd.DataFrame(uit, index=['y', 'tau', 'b']).T; b = z.b.clip(-.02, .1).rolling(5, min_periods=1).median().ffill().fillna(.03); wissel = cn.reindex(z.index, method='ffill', tolerance=4 * UUR); g = GOUD.reindex(z.index, method='ffill', tolerance=4 * UUR)
    P = ((z.y - b * z.tau) + np.log(31.1034768) - np.log(wissel) - np.log(g)).dropna(); P.to_pickle(kas); return P


def beurzen(): b = pd.read_csv(BS, parse_dates=['dag']).drop_duplicates('dag').set_index('dag').sort_index(); return (b.uit - b['in']) / b.voorraad   # netto bitcoins van beurzen af per dag, als deel van wat er op beurzen staat


def signalen():
    P = china(); z = lambda n: (P - P.rolling(n).mean()) / P.rolling(n).std(); S = {'A premie 60 dagen': z(60), 'A buur 20 dagen': z(20), 'A buur 120 dagen': z(120), 'A buur 5 dagen erbij': P - P.shift(5)}
    for s in S.values(): s.index = s.index + UUR
    n = pd.read_parquet(NEM, columns=['ts', 'close']); t = pd.DatetimeIndex(n.ts).tz_convert('America/New_York'); m = t.hour * 60 + t.minute; g = (m >= 570) & (m < 960); c = pd.Series(n.close.to_numpy()[g], t[g].normalize() + 16 * UUR).groupby(level=0).last(); c.index = c.index.tz_convert('UTC').tz_localize(None); r = np.log(c) - np.log(GOUD.reindex(c.index, method='ffill', tolerance=4 * UUR)); r = r.where(r.diff().abs() < .25)
    for k in (20, 10, 60): s = (r - r.shift(k)).dropna(); s.index = s.index + UUR; S[f"B {'mijnen' if k == 20 else 'buur'} {k} dagen"] = s
    M = 'ETH LTC XRP DASH XMR ADA DOT XDG SOL AVAX LINK UNI XLM ALGO GRT IMX FET ICP NEAR XTZ MANA SAND BCH ETC AAVE'.split(); C = {}
    for a in ['XBT', *M]:
        for q in (a + 'USD', 'X' + a + 'ZUSD'):
            try: C[a] = kraken(q, '1d'); break
            except ValueError: pass
    K = pd.DataFrame({a: c[~c.index.duplicated()] for a, c in C.items()}); K = K.reindex(pd.date_range(K.index[0], K.index[-1])).ffill(limit=3); A = K.drop(columns='XBT')
    for k in (20, 10, 50): h = A.rolling(k).mean(); s = (A > h).where(h.notna() & A.notna()).astype(float).mean(axis=1).where(h.notna().sum(axis=1) >= 5).dropna() - .4999; s.index = s.index + DAG + UUR; S[f"C {'breedte' if k == 20 else 'buur'} {k} dagen"] = s
    s = np.log(K.ETH / K.XBT); s = (s - s.shift(20)).dropna(); s.index = s.index + DAG + UUR; S['C buur ETH sterker dan BTC'] = s
    n = beurzen()
    for k in (7, 14, 30): s = n.rolling(k).sum().dropna(); s.index = s.index + 2 * DAG; S[f"D {'uitstroom' if k == 7 else 'buur'} {k} dagen"] = s
    return S, P


def toets(s, k, H, seed=123, N=2000):
    """verschil in R per trade tussen aan en uit; kans op toeval met hetzelfde signaal op een andere plek in de tijd."""
    d = pd.read_csv(f'{TR}/{k}-oud-trades.csv'); t = utc(d.tin); r = d.nr.to_numpy() if k == 'A' else np.ones(len(d)); s = s[s.index.year <= (2026 if NIEUW else 2022)]; g = (t >= s.index[0]) & (t.year >= H[0][0]) & (t.year <= H[-1][1]) & (t.year <= (2026 if NIEUW else 2022))
    t, R, r = t[g], d.R.to_numpy()[g], r[g]; i = np.searchsorted(s.index.values, t.values, 'right') - 1; v = np.sign(s.to_numpy()); f = lambda a: R[a].mean() - R[~a].mean()
    uit = []
    for a, b in H: m = (t.year >= a) & (t.year <= b); x = v[i][m] * r[m] > 0; uit.append((R[m][x].mean() - R[m][~x].mean(), x.mean(), m.sum()))
    e = f(v[i] * r > 0); q = np.random.default_rng(seed); L = len(v); z = np.array([f(v[(i + o) % L] * r > 0) for o in q.integers(60, L - 60, N)]); return uit, e, (z >= e).mean()


def poort(uit, V):
    import json; n = beurzen(); u = pd.date_range('2017-06-01', '2026-12-24', freq='h'); ms = u.as_unit('ms').asi8; t = (utc(ms) + UUR).values; D = ms // 86400000; d, e = np.unique(D, return_index=True); W = []
    for k, later, *o in V:
        s = n.rolling(k).sum().dropna(); s.index = s.index + later * DAG; c = s.to_numpy()[np.searchsorted(s.index.values, t, 'right') - 1] * 1e4
        W.append(c[np.minimum(e + 12, len(c) - 1)][(np.searchsorted(d, D) + o[0]) % len(d)] if o else c)
    json.dump({'n': list(range(1, len(V) + 1)), 't': {str(int(a)): [round(float(x), 3) for x in r] for a, r in zip(ms, np.column_stack(W))}}, open(uit, 'w'), separators=(',', ':'))


if __name__ == '__main__' and sys.argv[7:8] == ['poort']: poort(sys.argv[8], [tuple(map(int, x.split(':'))) for x in sys.argv[9:] or ('7:2', '14:2', '30:2')]); sys.exit()
if __name__ == '__main__':
    S, P = signalen(); print('China-premie per jaar (midden, 10%, 90%, in %):', {y: tuple((100 * g.quantile([.5, .1, .9])).round(2)) for y, g in P[P.index.year <= (2026 if NIEUW else 2022)].groupby(P[P.index.year <= (2026 if NIEUW else 2022)].index.year)})
    HA, HB, HC = [(2014, 2018), (2019, 2022)], [(2016, 2018), (2019, 2022)], [(2018, 2020), (2021, 2022)]
    for n, s in S.items():
        for k in ('B',) if n[0] in 'CD' else ('T', 'A'):
            h, e, p = toets(s.dropna(), k, HC if k == 'B' else HA if n[0] == 'A' else HB); print(f"{n:28} {dict(T='goudtrend', A='Azië', B='BTC-trend')[k]:10} verschil {' / '.join(f'{x:+.2f}R' for x, _, _ in h)} | samen {e:+.2f}R, kans op toeval {p:5.1%} | aan in {' / '.join(f'{100 * a:.0f}%' for _, a, _ in h)} van {' / '.join(str(m) for *_, m in h)} trades", flush=True)
    d = GOUD.resample('D').last().dropna(); x = P.index + UUR; g = GOUD.reindex(x, method='ffill', tolerance=6 * UUR); r = np.log(g.shift(-1) / g); v = r.shift(1).rolling(60).std(); nacht = pd.Series(np.r_[np.diff(x.values) / np.timedelta64(1, 'D'), 1], x).round()
    for n in ('A premie 60 dagen', 'A buur 20 dagen', 'A buur 120 dagen', 'A buur 5 dagen erbij', 'altijd kopen'):
        w = ((S[n] if n != 'altijd kopen' else pd.Series(1., x)).reindex(x) > 0) * .01 / v; w = w.where(v.notna(), 0); y = (w * r - w * nacht * 1.7e-4 - (w - w.shift(1).fillna(0)).abs() * 1.25e-4).dropna(); q = lambda a, b: (lambda z: z.mean() / z.std() * 252 ** .5)(y[str(a):str(b)]); print(f"los goud kopen: {n:22} Sharpe {' / '.join(f'{q(*h):+.2f}' for h in [(2014, 2018), (2019, 2022)] + ([(2023, 2026)] if NIEUW else []))}")
