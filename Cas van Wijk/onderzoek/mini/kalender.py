# Ronde 118 C: vaste kalenderdagen voor goud en BTC, altijd kopen, richting vooraf gekozen. python3 mini/kalender.py <map oud (ronde 97)> <nieuws.csv (ronde 108)> <veilingen.json ...> [nieuw]
# Een trade = een aaneengesloten venster. Uitkomst in basispunten na FTMO-kosten en rente per nacht; t = gemiddelde gedeeld door de standaardfout.
import sys, json, datetime as dt, numpy as np
A = [x for x in sys.argv[1:] if x != 'nieuw']; NIEUW = 'nieuw' in sys.argv; OUD, NWS, VEIL = A[0], A[1], A[2:]; DAG = 86400000
dag = lambda s: (dt.date.fromisoformat(s) - dt.date(1970, 1, 1)).days
CNJ = '2007-02-18 2008-02-07 2009-01-26 2010-02-14 2011-02-03 2012-01-23 2013-02-10 2014-01-31 2015-02-19 2016-02-08 2017-01-28 2018-02-16 2019-02-05 2020-01-25 2021-02-12 2022-02-01 2023-01-22 2024-02-10 2025-01-29 2026-02-17'
DIW = '2007-11-09 2008-10-28 2009-10-17 2010-11-05 2011-10-26 2012-11-13 2013-11-03 2014-10-23 2015-11-11 2016-10-30 2017-10-19 2018-11-07 2019-10-27 2020-11-14 2021-11-04 2022-10-24 2023-11-12 2024-10-31 2025-10-20 2026-11-08'


def lees(f):
    z = np.loadtxt(f, delimiter=',', usecols=(0, 4)); z = z[np.argsort(z[:, 0], kind='stable')]; return z[:, 0].astype(np.int64), z[:, 1]


def slot(t, c, week):                         # laatste koers van elke serverdag (servertijd = New York + 7 uur)
    d = t // DAG; i = np.flatnonzero(np.r_[d[1:] != d[:-1], True]); d, c = d[i], c[i]; g = (d + 3) % 7 < 5 if not week else d > 0; return d[g], c[g]


def meet(naam, V, T, C, kost, rente, per):    # V = [(tijd in, tijd uit)] in ms servertijd; prijs = laatste koers op of voor dat moment
    uit = []
    for a, b in per:
        r = []
        for x, y in V:
            j = dt.datetime.fromtimestamp(x / 1000, dt.timezone.utc).year
            if not a <= j <= b or y > T[-1]: continue
            i, k = np.searchsorted(T, x, 'right') - 1, np.searchsorted(T, y, 'right') - 1
            if i < 0 or x - T[i] > 4 * DAG or k <= i: continue
            n = y // DAG - x // DAG; r.append((C[k] / C[i] - 1) * 1e4 - kost - rente * n)
        r = np.array(r); uit.append(f'{a}-{b}: {r.mean():+6.1f} bp, t {r.mean() / r.std(ddof=1) * len(r) ** .5:+.2f}, {len(r)} keer' if len(r) > 2 else f'{a}-{b}: te weinig')
    print(f'{naam:44}', ' | '.join(uit))


def maand(D):                                 # per maand de indexen van de handelsdagen
    q = {}
    for i, d in enumerate(D):
        x = dt.date(1970, 1, 1) + dt.timedelta(int(d)); q.setdefault((x.year, x.month), []).append(i)
    return q


E = lambda d: int(d) * DAG + DAG - 1          # einde van serverdag d
T, C = lees(OUD + '/XAU_M5.csv'); D, _ = slot(T, C, False); M = maand(D); per = [(2007, 2014), (2015, 2022)] + ([(2023, 2026)] if NIEUW else []); G = lambda n, V: meet('goud  ' + n, V, T, C, 1.59, 1.7, per)
mk = sorted(M); G('elke dag (ter vergelijking)', [(E(a), E(b)) for a, b in zip(D[:-1], D[1:])])
G('maandwissel: laatste dag t/m derde dag', [(E(D[M[a][-2]]), E(D[M[b][2]])) for a, b in zip(mk[:-1], mk[1:]) if len(M[a]) > 15 and len(M[b]) > 2])
G('vrijdag', [(E(a), E(b)) for a, b in zip(D[:-1], D[1:]) if (b + 3) % 7 == 4]); G('september en november', [(E(D[M[m][0] - 1]), E(D[M[m][-1]])) for m in mk if m[1] in (9, 11) and M[m][0] > 0 and len(M[m]) > 15])
srv = lambda u: int((dt.datetime.fromtimestamp(u / 1000, dt.timezone.utc).astimezone(__import__('zoneinfo').ZoneInfo('America/New_York')).replace(tzinfo=dt.timezone.utc) + dt.timedelta(hours=7)).timestamp() * 1000)
F = sorted({srv(int(l.split(',')[0])) for l in open(NWS) if 'FOMC Statement' in l or 'Federal Funds Rate' in l}); G('24 uur voor het rentebesluit', [(f - DAG, f - 300000) for f in F])
G('week na het aflopen van de goudopties', [(E(D[M[m][-4]]), E(D[M[m][-4] + 5])) for m in mk if len(M[m]) > 15 and M[m][-4] + 5 < len(D)])
for n, S in (('10 dagen voor Chinees Nieuwjaar', CNJ), ('10 dagen voor Diwali', DIW)):
    G(n, [(E(D[i - 11]), E(D[i - 1])) for i in (np.searchsorted(D, dag(s)) for s in S.split()) if 11 <= i < len(D)])
W = sorted({dag(r['auction_date']) for f in VEIL for r in json.load(open(f))['data'] if (r.get('original_security_term') if (r.get('original_security_term') or 'null') != 'null' else r['security_term']) in ('10-Year', '30-Year')})
G('dag na veiling 10- en 30-jaars leningen', [(E(d), E(D[np.searchsorted(D, d, 'right')])) for d in W if np.searchsorted(D, d, 'right') < len(D)])
T, C = lees(OUD + '/BTC_M15.csv'); D, _ = slot(T, C, True); M = maand(D); mk = sorted(M); per = [(2018, 2020), (2021, 2022)] + ([(2023, 2026)] if NIEUW else []); G = lambda n, V: meet('BTC   ' + n, V, T, C, 7, 8.3, per)
G('elke dag (ter vergelijking)', [(E(a), E(b)) for a, b in zip(D[:-1], D[1:])]); G('maandwissel: laatste dag t/m derde dag', [(E(D[M[a][-2]]), E(D[M[b][2]])) for a, b in zip(mk[:-1], mk[1:]) if len(M[a]) > 15 and len(M[b]) > 2])
G('maandag', [(E(a), E(b)) for a, b in zip(D[:-1], D[1:]) if (b + 3) % 7 == 0]); G('weekend (vrijdag slot t/m zondag slot)', [(E(d), E(d + 2)) for d in D if (d + 3) % 7 == 4])
