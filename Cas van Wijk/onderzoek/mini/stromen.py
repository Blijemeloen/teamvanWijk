# Ronde 120 A-C: geldstromen die moeten handelen, op dagkoersen en 5-minutenkoersen van ronde 99.
# python3 -B mini/stromen.py <map met D_*.npz en 5_*.npz (ronde 99)> <rente.csv: land,datum,procent (BIS, centrale banken)> [nieuw]
# Zonder 'nieuw' alleen 2007-2014 en 2015-2022. Beslist op het slot van dag i, verdient dag i+1. Kosten: spread, commissie, glijden en rente per nacht uit breed/markt.py.
import sys, os, csv, datetime as D, numpy as np
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'breed'))
from markt import BRON, SW, SLIP
U, RENTE, NIEUW = sys.argv[1], sys.argv[2], 'nieuw' in sys.argv[3:]
PER = [(2007, 2014), (2015, 2022)] + ([(2023, 2026)] if NIEUW else [])
dat = lambda d: D.date(1970, 1, 1) + D.timedelta(int(d))


def dag(n):
    z = np.load(f'{U}/D_{n}.npz'); d = (z['t'] + 3 * 3600) // 86400      # balk begint om 17.00 uur New York: hoort bij de volgende dag
    g = (d + 3) % 7 < 5; d, c = d[g], z['c'][g]; _, i = np.unique(d, return_index=True)
    return d[i], c[i]


kost = lambda n, c: BRON[n][1] / float(c[-1]) + SLIP
def spreiding(r, N=60):                                                   # beweeglijkheid van de laatste N dagen t/m vandaag
    s = np.r_[0, np.cumsum(r * r)]; v = np.full(len(r), np.nan); v[N - 1:] = np.sqrt((s[N:] - s[:-N]) / N); return v


def sharpe(j, x, per):
    m = (j >= per[0]) & (j <= per[1]) & np.isfinite(x); y = x[m]
    return y.mean() / y.std() * np.sqrt(len(y) / (per[1] - per[0] + 1)) if m.sum() > 20 and y.std() > 0 else np.nan


def toon(naam, j, x, b):
    print(f'{naam:34}' + ' | '.join(f'{p[0]}-{p[1]} {sharpe(j, x, p):+.2f} (zonder kosten {sharpe(j, b, p):+.2f})' for p in PER), flush=True)


# ---- A. mix van 60% aandelen en 40% obligaties
da, sa = dag('US500'); db, sb = dag('US10'); G, ia, ib = np.intersect1d(da, db, return_indices=True); sa, sb = sa[ia], sb[ib]
rs, rb = np.r_[0, sa[1:] / sa[:-1] - 1], np.r_[0, sb[1:] / sb[:-1] - 1]; jr = np.array([dat(d).year for d in G]); mnd = np.array([dat(d).year * 12 + dat(d).month for d in G])
eind = np.r_[mnd[1:] != mnd[:-1], False]                                   # laatste handelsdag van de maand
def afwijking(delta=None):                                                 # afwijking van 60% op het slot; terug na het raken van de grens, of na de maandwissel
    a, b, uit = .6, .4, np.zeros(len(G)); terug = False
    for i in range(len(G)):
        if terug: a, b = .6, .4; terug = False
        a *= 1 + rs[i]; b *= 1 + rb[i]; w = a / (a + b) - .6; uit[i] = w
        terug = abs(w) >= delta if delta else bool(eind[i])
    return uit
def z(x, N=252):
    s = np.full(len(x), np.nan)
    c1, c2 = np.r_[0, np.cumsum(x)], np.r_[0, np.cumsum(x * x)]; m = (c1[N:] - c1[:-N]) / N; s[N - 1:] = np.sqrt(np.maximum((c2[N:] - c2[:-N]) / N - m * m, 1e-14)); return np.clip(x / s, -2, 2)
nr = np.zeros(len(G), int); over = np.zeros(len(G), int)                    # nr = zoveelste handelsdag van de maand, over = handelsdagen die nog komen (vaste beurskalender)
for m in np.unique(mnd): q = np.where(mnd == m)[0]; nr[q] = np.arange(1, len(q) + 1); over[q] = len(q) - np.arange(1, len(q) + 1)
MARKT = {}
for n in ('US500', 'US100', 'US30', 'US2000'):
    d, c = dag(n); _, i, k = np.intersect1d(G, d, return_indices=True); x = np.full(len(G), np.nan); x[i] = c[k]
    for q in range(1, len(x)): x[q] = x[q - 1] if np.isnan(x[q]) else x[q]
    MARKT[n] = (x, kost(n, c))
def index(pos):                                                            # pos = gewenste stand op het slot; gelijk risico over vier indexen, 1% beweging per dag bij stand 1
    netto = np.zeros(len(G)); bruto = np.zeros(len(G)); nacht = np.r_[np.diff(G), 1]
    for n, (x, k) in MARKT.items():
        r = np.r_[0, np.diff(np.log(x))]; w = np.nan_to_num(pos * .01 / np.maximum(spreiding(r), 1e-4)); b = np.r_[w[:-1] * r[1:], 0]
        g = b - np.abs(np.diff(np.r_[0, w])) * k / 2 - np.where(w > 0, w * SW[n][0], -w * SW[n][1]) * nacht
        netto += np.nan_to_num(g) / 4; bruto += np.nan_to_num(b) / 4
    return netto, bruto
GR = (.005, .01, .015, .02, .025); M = afwijking(); mz = z(M); maandslot = np.zeros(len(G)); vorige = 0.
for i in range(len(G)):
    maandslot[i] = vorige
    if eind[i]: vorige = np.nan_to_num(mz[i]); maandslot[i] = vorige
grensregel = lambda f=1: -z(np.mean([afwijking(g * f) for g in GR], 0))
laatste = lambda n=5: np.where((over <= n) & (over >= 1), -mz, 0)
eerste = lambda n=5: np.where(eind | (nr < n), maandslot, 0)
if __name__ == '__main__':
    print('A. pensioenfondsen, vier Amerikaanse indexen')
    for naam, p in (('A1 grens', grensregel()), ('A2 laatste 5 dagen', laatste()), ('A3 eerste 5 dagen terug', eerste()), ('A4 A1 en A2 samen', (np.nan_to_num(grensregel()) + np.nan_to_num(laatste())) / 2),
                    ('  buur: grenzen half', grensregel(.5)), ('  buur: grenzen dubbel', grensregel(2)), ('  buur: laatste 3 dagen', laatste(3)), ('  buur: laatste 7 dagen', laatste(7)), ('  buur: eerste 3 dagen', eerste(3)), ('  buur: eerste 7 dagen', eerste(7))):
        a, b = index(np.nan_to_num(p)); toon(naam, jr, a, b)

    print('B. valuta-afdekking op de laatste handelsdag')
    LO, NY = ZoneInfo('Europe/London'), ZoneInfo('America/New_York'); SCHERM = {'EURUSD': ('EU50', 1), 'GBPUSD': ('UK100', 1), 'USDJPY': ('JP225', -1), 'AUDUSD': ('AUS200', 1)}
    sec = lambda d, u, z_: int(D.datetime.combine(d, D.time(u), z_).timestamp()); us, uc = dag('US500'); uit = {}
    for paar, (ix, teken) in SCHERM.items():
        m5 = np.load(f'{U}/5_{paar}.npz'); T, O = m5['t'], m5['o']; di, ci = dag(ix); dp, cp = dag(paar); k = kost(paar, cp); v = spreiding(np.r_[0, np.diff(np.log(cp))])
        prijs = lambda t: O[i] if (i := np.searchsorted(T, t)) < len(T) and T[i] - t < 3600 else None
        for y in range(2006, 2027):
            for m in range(1, 13):
                L = D.date(y + (m == 12), m % 12 + 1, 1) - D.timedelta(1)
                while L.weekday() > 4 or (L.month, L.day) == (12, 25): L -= D.timedelta(1)
                nL = (L - D.date(1970, 1, 1)).days; V = L - D.timedelta(3 if L.weekday() == 0 else 1); VV = V - D.timedelta(3 if V.weekday() == 0 else 1); begin = (D.date(y, m, 1) - D.date(1970, 1, 1)).days
                def rend(d, c, tot): a, b = np.searchsorted(d, begin) - 1, np.searchsorted(d, tot) - 1; return np.log(c[b] / c[a]) if a >= 0 and b > a else None
                q = np.searchsorted(dp, nL) - 1; W = D.timedelta(3 if L.weekday() == 4 else 1)
                if q < 80: continue
                for naam, t0, t1, tot, nachten, om in (('slot', sec(V, 17, NY), sec(L, 16, LO), nL, 1, 1), ('8uur', sec(L, 8, LO), sec(L, 16, LO), nL, 0, 1), ('dagvroeg', sec(VV, 17, NY), sec(L, 16, LO), nL - (nL - (V - D.date(1970, 1, 1)).days), 2, 1), ('terug', sec(L, 16, LO), sec(L + W, 16, LO), nL, W.days, -1)):
                    p0, p1, e, u = prijs(t0), prijs(t1), rend(di, ci, tot), rend(us, uc, tot)
                    if None in (p0, p1, e, u) or not v[q] > 0: continue
                    b = -(e - u) * teken * om; g = np.log(p1 / p0)                                 # beurs sterker dan Amerika: munt verkopen (USDJPY: dollar kopen)
                    uit.setdefault(naam, []).append((y, m, paar, np.sign(b), b, g / v[q] * .01, (k + SW[paar][0] * nachten) / v[q] * .01))
    def valuta(naam, grootte):
        R = uit[naam]; s = np.std([r[4] for r in R if r[0] < 2015]); J = {}
        for y, m, _, t, b, g, c in R: w = np.clip(b / s, -2, 2) if grootte else t; J.setdefault((y, m), []).append((w * g - abs(w) * c, w * g))
        K = sorted(J); return np.array([a[0] for a in K]), *(np.array([np.mean([x[i] for x in J[a]]) for a in K]) for i in (0, 1))
    for naam, s, g in (('B1 vanaf slot, richting', 'slot', 0), ('B2 vanaf slot, grootte', 'slot', 1), ('B3 24 uur terug, richting', 'terug', 0), ('B4 24 uur terug, grootte', 'terug', 1), ('  buur: vanaf 8 uur, richting', '8uur', 0), ('  buur: vanaf 8 uur, grootte', '8uur', 1), ('  buur: dag eerder, richting', 'dagvroeg', 0), ('  buur: dag eerder, grootte', 'dagvroeg', 1)):
        toon(naam, *valuta(s, g))

    print('C. renteverschil')
    LAND = {'USD': 'US', 'EUR': 'XM', 'JPY': 'JP', 'GBP': 'GB', 'CHF': 'CH', 'CAD': 'CA', 'AUD': 'AU', 'NZD': 'NZ'}; ruw = {}
    for a, d, v in csv.reader(open(RENTE)): ruw.setdefault(a, []).append(((D.date.fromisoformat(d) - D.date(1970, 1, 1)).days, float(v)))
    V28 = [p for p in SW if len(p) == 6 and p[:3] in LAND and p[3:] in LAND]; KP = {p: dag(p) for p in V28}; Dg = KP['EURUSD'][0]; Dg = Dg[Dg >= (D.date(2005, 6, 1) - D.date(1970, 1, 1)).days]; J = np.array([dat(d).year for d in Dg])
    def bij(d, x, om): i = np.searchsorted(d, om, 'right') - 1; return x[np.maximum(i, 0)]
    RT = {m: bij(np.array([q[0] for q in sorted(ruw[a])]) + 1, np.array([q[1] for q in sorted(ruw[a])]), Dg) for m, a in LAND.items()}   # rente telt vanaf de dag erna
    PR = {p: np.log(bij(*KP[p], Dg)) for p in V28}; KK = {p: kost(p, KP[p][1]) for p in V28}; nacht = np.r_[np.diff(Dg), 1]
    naar = {m: (f'{m}USD', 1) if f'{m}USD' in V28 else (f'USD{m}', -1) for m in LAND if m != 'USD'}; dr = {p: np.r_[0, np.diff(PR[p])] for p in V28}; vv = {p: spreiding(dr[p]) for p in V28}
    def mandje(kies, elke):                                                                       # kies(i) -> {paar: gewicht}; hele mandje op 1% beweging per dag
        W = {p: np.zeros(len(Dg)) for p in V28}; nu = {}; per = np.array([dat(d).isocalendar()[1] if elke == 'week' else dat(d).month for d in Dg])
        for i in range(130, len(Dg)):
            if per[i] != per[i - 1]:
                w = kies(i); h = sum((w[p] * dr[p][i - 59:i + 1] for p in w), np.zeros(60)); s = h.std(); nu = {p: x * .01 / s for p, x in w.items()} if s > 0 else {}
            for p, x in nu.items(): W[p][i] = x
        n = np.zeros(len(Dg)); b = np.zeros(len(Dg))
        for p in V28:
            w = W[p]; g = np.r_[w[:-1] * dr[p][1:], 0]; r = w * (RT[p[:3]] - RT[p[3:]]) / 36500 * nacht; b += g + r; n += g + r - np.abs(w) * SW[p][0] * nacht - np.abs(np.diff(np.r_[0, w])) * KK[p] / 2
        return J, n, b
    def rang(N, trend=False):
        def f(i):
            o = sorted(LAND, key=lambda m: RT[m][i]); w = {}
            for t, L in ((1, o[-N:]), (-1, o[:N])):
                for m in L:
                    if m == 'USD': continue
                    p, s = naar[m]; x = t * s
                    if not trend or (PR[p][i] - PR[p][i - 63]) * x > 0: w[p] = x / N
            return w
        return f
    def beste(N):
        def f(i):
            q = sorted(((abs(RT[p[:3]][i] - RT[p[3:]][i]) - 1) / vv[p][i], p) for p in V28); return {p: np.sign(RT[p[:3]][i] - RT[p[3:]][i]) / vv[p][i] for x, p in q[-N:] if x > 0}
        return f
    for naam, f, e in (('C1 drie tegen drie, maand', rang(3), 'maand'), ('C2 vijf beste paren, maand', beste(5), 'maand'), ('C3 C1 met trend mee', rang(3, True), 'maand'), ('  buur: twee tegen twee', rang(2), 'maand'), ('  buur: drie tegen drie, week', rang(3), 'week'), ('  buur: drie beste paren', beste(3), 'maand'), ('  buur: acht beste paren', beste(8), 'maand'), ('  buur: twee met trend mee', rang(2, True), 'maand'), ('  buur: C3 per week', rang(3, True), 'week')):
        toon(naam, *mandje(f, e))
