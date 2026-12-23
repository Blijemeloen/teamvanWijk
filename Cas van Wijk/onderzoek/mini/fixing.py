# Ronde 120 B: extra toets voor de 24 uur na de maandfixing. python3 -B mini/fixing.py <map npz ronde 99> [nieuw]
# python3 -B mini/fixing.py <map npz ronde 99> stroom <uit.json>  schrijft de dagwinst van A2 (mini/stromen.py) en B4 per serverdag, voor de optie stroom in o2/p38.cjs.
# Koop de munt van het land waarvan de beurs die maand sterker was dan de andere (grootte = verschil / spreiding t/m 2014, hoogstens 2), vanaf 16.00 uur Londen op de laatste handelsdag.
import sys, os, datetime as D, numpy as np
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'breed'))
from markt import BRON, SW, SLIP
U, NIEUW = sys.argv[1], 'nieuw' in sys.argv[2:]; PER = [(2007, 2014), (2015, 2022)] + ([(2023, 2026)] if NIEUW else []); LO = ZoneInfo('Europe/London'); NUL = D.date(1970, 1, 1)
BEURS = {'EUR': 'EU50', 'USD': 'US500', 'GBP': 'UK100', 'JPY': 'JP225', 'AUD': 'AUS200'}; BASIS = ('EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD')
def dag(n):
    z = np.load(f'{U}/D_{n}.npz'); d = (z['t'] + 3 * 3600) // 86400; g = (d + 3) % 7 < 5; d, c = d[g], z['c'][g]; _, i = np.unique(d, return_index=True); return d[i], c[i]
IX = {m: dag(n) for m, n in BEURS.items()}; DP, M5 = {}, {}
for p in BASIS + ('EURJPY', 'GBPJPY', 'EURGBP'):
    d, c = dag(p); r = np.r_[0, np.diff(np.log(c))]; s = np.r_[0, np.cumsum(r * r)]; v = np.full(len(r), np.nan); v[59:] = np.sqrt((s[60:] - s[:-60]) / 60); DP[p] = (d, v, BRON[p][1] / float(c[-1]) + SLIP); z = np.load(f'{U}/5_{p}.npz'); M5[p] = (z['t'], z['o'])
def prijs(p, t): T, O = M5[p]; i = np.searchsorted(T, t); return O[i] if i < len(T) and T[i] - t < 3600 else None
def werk(d, n):                                                         # n handelsdagen verder
    while n: d += D.timedelta(1); n -= d.weekday() < 5
    return d
def rijen(paren, uren=24, later=0, moment=None):
    uit = []
    for p in paren:
        a, b = p[:3], p[3:]; d, v, k = DP[p]
        for y in range(2006, 2027):
            for m in range(1, 13):
                if moment: L = werk(D.date(y, m, 1) - D.timedelta(1), moment)
                else:
                    L = D.date(y + (m == 12), m % 12 + 1, 1) - D.timedelta(1)
                    while L.weekday() > 4 or (L.month, L.day) == (12, 25): L -= D.timedelta(1)
                nL = (L - NUL).days; begin = (D.date(y, m, 1) - NUL).days
                if moment: begin = nL - 30                               # zelfde lengte: de maand ervoor
                def beurs(x): e, c = IX[x]; i, j = np.searchsorted(e, begin) - 1, np.searchsorted(e, nL) - 1; return np.log(c[j] / c[i]) if i >= 0 and j > i else None
                q = np.searchsorted(d, nL) - 1; ea, eb = beurs(a), beurs(b); t0 = int(D.datetime.combine(L, D.time(16 + later), LO).timestamp()); E = werk(L, max(1, uren // 24)) if uren >= 24 else L
                t1 = int(D.datetime.combine(E, D.time(16 + later), LO).timestamp()) if uren >= 24 else t0 + uren * 3600
                if L.weekday() == 4 and uren < 24: t1 += 0; E = L
                x0, x1 = prijs(p, t0), prijs(p, t1)
                if x1 is None and uren < 24: x1 = prijs(p, int(D.datetime.combine(werk(L, 1), D.time(1), LO).timestamp()))   # vrijdag: eerste koers na het weekend
                if q < 80 or None in (ea, eb, x0, x1) or not v[q] > 0: continue
                n = max(1, (E - L).days); uit.append((y, m, p, ea - eb, np.log(x1 / x0) / v[q] * .01, (k + SW[p][0] * n) / v[q] * .01))
    return uit
def reeks(R):
    s = np.std([r[3] for r in R if r[0] < 2015]); J = {}
    for y, m, _, e, g, c in R: w = np.clip(e / s, -2, 2); J.setdefault((y, m), []).append(w * g - abs(w) * c)
    K = sorted(J); return np.array([k[0] for k in K]), np.array([np.mean(J[k]) for k in K])
def S(R):
    y, x = reeks(R); u = []
    for a, b in PER: q = x[(y >= a) & (y <= b)]; u.append(q.mean() / q.std() * np.sqrt(len(q) / (b - a + 1)))
    return np.array(u)
def stroom(uit):
    import json, stromen as M
    a, _ = M.index(np.nan_to_num(M.laatste())); W = {}; J = {}; R = rijen(BASIS); s = np.std([r[3] for r in R if r[0] < 2015])
    for i in np.nonzero(a[:-1])[0]: W.setdefault(int(M.G[i + 1]) + 1, [0, 0])[0] = round(float(a[i]), 7)
    for y, m, _, e, g, c in R: w = np.clip(e / s, -2, 2); J.setdefault((y, m), []).append(w * g - abs(w) * c)
    for (y, m), v in J.items():
        L = D.date(y + (m == 12), m % 12 + 1, 1) - D.timedelta(1)
        while L.weekday() > 4 or (L.month, L.day) == (12, 25): L -= D.timedelta(1)
        W.setdefault((werk(L, 1) - NUL).days + 1, [0, 0])[1] = round(float(sum(v) / 4), 7)
    json.dump({k: W[k] for k in sorted(W)}, open(uit, 'w'), separators=(',', ':'))
if __name__ == '__main__' and sys.argv[2:3] == ['stroom']: stroom(sys.argv[3])
elif __name__ == '__main__':
    toon = lambda n, s: print(f'{n:34}' + ' | '.join(f'{x:+.2f}' for x in s), flush=True); B = rijen(BASIS); toon('B4', S(B))
    for u in (12, 48, 72): toon(f'1. {u} uur', S(rijen(BASIS, u)))
    toon('2. een uur later', S(rijen(BASIS, later=1))); toon('3. EURJPY, GBPJPY, EURGBP', S(rijen(('EURJPY', 'GBPJPY', 'EURGBP'))))
    for p in BASIS: toon(f'4. zonder {p}', S([r for r in B if r[2] != p]))
    for p in BASIS: toon(f'   alleen {p}', S([r for r in B if r[2] == p]))
    G = [S(rijen(BASIS, moment=n)) for n in (5, 10, 15, 20)]
    for n, g in zip((5, 10, 15, 20), G): toon(f'5. na handelsdag {n}', g)
    toon('5. gemiddeld', np.mean(G, 0)); y, x = reeks(B)
    for j in range(2007, 2023): print(j, f'{100 * x[y == j].sum():+.2f}%', end='  ')
    print()
