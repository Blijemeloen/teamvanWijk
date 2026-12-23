# Ronde 118 B: twee verwante markten tegen elkaar op dagkoersen. python3 mini/paren.py <map met D_*.npz (ronde 99)> [nieuw]
# Zonder 'nieuw' alleen 2007-2014 en 2015-2022. Verhouding = koers A / koers B (bij een kruispaar de koers zelf). z = afstand tot het gemiddelde van N dagen, in keren de spreiding.
# Terug: instap bij |z| >= drempel tegen de uitslag in; uit bij z = 0, na N/2 handelsdagen, of als z nog 2 verder weg is. Mee: elke dag met het teken van z mee (tegenproef).
# Beslist op het slot van dag i, verdient de verandering van dag i naar i+1. Kosten: spread en commissie van allebei de markten, en rente per nacht op allebei de kanten.
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'breed'))
from markt import BRON, FX, SW, SLIP
U, NIEUW = sys.argv[1], 'nieuw' in sys.argv[2:]; DAG = 86400
PAREN = [('US500', 'US100'), ('US500', 'US30'), ('US500', 'US2000'), ('GER40', 'FRA40'), ('GER40', 'EU50'), ('EU50', 'UK100'), ('XAU', 'ZILVER'), ('PLATINA', 'PALLADIUM'), ('WTI', 'BRENT'), ('MAIS', 'TARWE'), ('MAIS', 'SOJA'), ('EURGBP',), ('AUDNZD',), ('EURCHF',)]
SPREAD = {'XAU': .00016, 'ZILVER': .0005, 'PLATINA': .002, 'PALLADIUM': .006, 'MAIS': .002, 'TARWE': .002, 'SOJA': .002}   # heen en terug, deel van de prijs (ronde 99 en 110)
RENTE = {'XAU': (.00017, .00005), **{k: (.0002, .0002) for k in ('ZILVER', 'PLATINA', 'PALLADIUM', 'MAIS', 'TARWE', 'SOJA')}, **SW}
PER = [(2007, 2014), (2015, 2022)] + ([(2023, 2026)] if NIEUW else [])


def koers(n):
    z = np.load(f'{U}/D_{n}.npz'); d = (z['t'] + 3 * 3600) // DAG                # balk begint om 21 of 22 uur UTC: hoort bij de volgende dag
    g = (d + 3) % 7 < 5; d, c = d[g], z['c'][g]; _, i = np.unique(d, return_index=True); return d[i], c[i], (SPREAD[n] if n in SPREAD else BRON[n][1] / float(z['c'][-1])) + SLIP


def paar(P):
    d, a, k = koers(P[0])
    if len(P) == 1:
        return d, np.log(a), k, RENTE[P[0]][0], RENTE[P[0]][1]
    e, b, m = koers(P[1]); g, i, j = np.intersect1d(d, e, return_indices=True)
    return g, np.log(a[i]) - np.log(b[j]), k + m, RENTE[P[0]][0] + RENTE[P[1]][1], RENTE[P[0]][1] + RENTE[P[1]][0]   # koop verhouding = koop A, verkoop B


def reeks(P, N, dr, mee=False):
    d, x, k, rl, rs = paar(P); n = len(x); c1 = np.r_[0, np.cumsum(x)]; c2 = np.r_[0, np.cumsum(x * x)]; z = np.zeros(n)
    m = (c1[N:] - c1[:-N]) / N; s = np.sqrt(np.maximum((c2[N:] - c2[:-N]) / N - m * m, 1e-12)); z[N - 1:] = (x[N - 1:] - m) / s
    p = np.zeros(n); st = 0; sinds = 0
    if mee:
        p = np.sign(z)
    else:
        for i in range(N - 1, n):
            if st and (z[i] * st >= 0 or i - sinds >= N // 2 or -z[i] * st >= dr + 2):
                weg = -z[i] * st >= dr + 2; st = 0
                if weg: rust = i + N // 2
            if not st and abs(z[i]) >= dr and abs(z[i]) < dr + 2 and i >= locals().get('rust', 0):
                st = -int(np.sign(z[i])); sinds = i
            p[i] = st
    dx = np.diff(x); v = np.full(n, np.nan); r2 = np.r_[0, np.cumsum(np.r_[0, dx] ** 2)]; v[60:] = np.sqrt((r2[61:] - r2[1:-60]) / 60)   # beweeglijkheid van de laatste 60 dagen t/m vandaag
    w = np.where(np.isfinite(v) & (v > 0), p * .01 / np.maximum(v, 1e-4), 0)       # elke open positie beweegt ongeveer 1% per dag
    kst = np.abs(np.diff(np.r_[0, w])) * k / 2; nacht = np.diff(d)
    bruto = w[:-1] * dx; netto = bruto - kst[:-1] - np.where(w[:-1] > 0, w[:-1] * rl, -w[:-1] * rs) * nacht
    return d[1:], bruto, netto, int((np.diff(np.r_[0, p]) != 0).sum())


def sharpe(d, r, a, b):
    j = d.astype('datetime64[D]').astype('datetime64[Y]').astype(int) + 1970; q = r[(j >= a) & (j <= b)]; return q.mean() / q.std() * 252 ** .5 if q.std() > 0 else 0


if __name__ == '__main__':
    # proef: de toekomst veranderen verandert het verleden niet
    d, br, ne, _ = reeks(PAREN[0], 20, 2); alle = np.arange(d.min() * 0 + 12000, 21000)
    print('Sharpe na kosten (zonder kosten) per periode, alle 14 paren samen met gelijk risico; daarna hoeveel paren positief zijn in elke periode')
    for mee, N, dr in [(0, N, x) for N in (20, 60, 120) for x in (1.5, 2, 2.5)] + [(1, N, 0) for N in (20, 60, 120)]:
        B, T, pos = np.zeros(len(alle)), np.zeros(len(alle)), []
        for P in PAREN:
            d, br, ne, nt = reeks(P, N, dr, bool(mee)); i = d - alle[0]; B[i] += br; T[i] += ne; pos.append([sharpe(d, ne, a, b) for a, b in PER])
        g = (alle + 3) % 7 < 5; pos = np.array(pos)
        print('mee  ' if mee else 'terug', f'N{N:<4} {dr if not mee else "":<4}', ' | '.join(f'{a}-{b}: {sharpe(alle[g], T[g], a, b):+.2f} ({sharpe(alle[g], B[g], a, b):+.2f}) {int((pos[:, q] > 0).sum())}/14' for q, (a, b) in enumerate(PER)))
        if not mee and N == 60 and dr == 2: print('      per paar:', ', '.join('-'.join(P) + ' ' + '/'.join(f'{v:+.2f}' for v in pos[q]) for q, P in enumerate(PAREN)))
