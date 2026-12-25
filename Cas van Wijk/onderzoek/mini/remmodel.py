# Ronde 137 (7) en N: dagmodel van hoogstens drie challenges na elkaar in 180 dagen, met een eigen rem per fase.
# python3 -B mini/remmodel.py <stap> <map met paden>      stap: ijk, kwaliteit, kaart, dagen, opgeven, uitstel, plafond
# Paden: <map>/oud-ftmo/P.json en <map>/nieuw-ftmo/P.json van o2/p38.cjs ("D":180, "pad":true, "duur":...), zie ronde 130 F. Alleen de resultaatlijn wordt gebruikt.
# Grof: een rekening beweegt een keer per dag, geen stops binnen de dag, een dag kost nooit meer dan 4,6% (plafond 4,5% gepland risico). Goed voor verschillen tussen regels, niet voor de slagingskans zelf.
import json, sys, datetime as dt
import numpy as np
GR = np.array([94, 96, 98, 99.5])                                       # grenzen van de rem, in % van de start
NU, H8, N1 = [1, .7, .4, .25, .1], [1] * 5, [1, 1, 1, .5, .1]           # rem vanaf 99,5 / 98 / 96 / 94 / daaronder
G, W = 90 + .05 * np.arange(401), np.array([.2, .35, .5, .65, .8, 1.])     # standen en risico's van het berekende plan
PERIODE = (('2018-2022', 'oud-ftmo', range(2018, 2023)), ('2023-2026', 'nieuw-ftmo', range(2023, 2027)))


def lijn(M, m):
    """Dagresultaat bij volle grootte met het filter erin (deel van de rekening), per kalenderdag."""
    L = json.load(open(f'{M}/{m}/P.json'))['lijn']; d = np.array([x[0] for x in L]); v = np.array([x[1] for x in L], float)
    X = np.zeros(d[-1] - d[0] + 1); X[d[1:] - d[0]] = v[1:] / v[:-1] - 1
    for i in range(60, len(d)):                                         # uit vorm: gisteren onder het gemiddelde van de 60 regels ervoor
        if v[i - 1] < v[i - 60:i].mean(): X[d[i] - d[0]] /= 2
    return d[0], X


def speel(P, r1, r2, vrij=3, na=60, grens=100, op2=0, uitstel=0, K=3, H=180):
    """P = (n, H) dagresultaten. r1, r2 = rem per fase, r2 alleen bij de eerste `vrij` challenges (daarna NU). na/grens = fase 1 zoveel dagen onder deze stand: nieuwe challenge. op2 = in fase 2 opgeven onder deze stand. uitstel = zoveel dagen voor een nieuwe challenge begint.
    Geeft geslaagd %, alles kwijt %, rekeningen kwijt per 100 in fase 1 en 2, opgegeven per 100, gekocht."""
    n = len(P); b = np.full(n, 100.); fase, k = np.ones(n, int), np.ones(n, int); dag, wacht, uit = (np.zeros(n, int) for _ in range(3)); w1 = w2 = weg = 0
    r1, r2, nu = (np.array(r[::-1], float) for r in (r1, r2, NU))
    for t in range(H):
        a = (uit == 0) & (wacht == 0); i = np.searchsorted(GR, b, side='right'); r = np.where(fase == 1, r1[i], np.where(k <= vrij, r2[i], nu[i]))
        b = np.where(a, b + np.maximum(P[:, t] * 100 * r, -4.6), b); dag = dag + a
        kw = a & (b <= 90); w1 += (kw & (fase == 1)).sum(); w2 += (kw & (fase == 2)).sum(); uit = np.where(kw & (k >= K), -1, uit)
        op = a & ~kw & (b >= np.where(fase == 1, 110, 105)); uit = np.where(op & (fase == 2), 1, uit); naar2 = op & (fase == 1)
        stop = a & ~kw & ~op & (fase == 2) & (b < op2) & (k < K); weg += stop.sum()
        nieuw = (kw & (k < K)) | stop | (a & ~kw & ~op & (fase == 1) & (dag >= na) & (b < grens) & (k < K))
        wacht = np.where(naar2, 2, np.where(nieuw, uitstel, np.maximum(0, wacht - 1))); fase = np.where(naar2, 2, np.where(nieuw, 1, fase)); b = np.where(naar2 | nieuw, 100., b); dag = np.where(naar2 | nieuw, 0, dag); k = k + nieuw
    return (uit == 1).mean() * 100, (uit == -1).mean() * 100, w1 / n * 100, w2 / n * 100, weg / n * 100, k.mean()


def loot(M, m, N, zaad=7):
    """N halve jaren uit blokken van 20 dagen; geeft ook de gemiddelde winst per dag."""
    Y = lijn(M, m)[1][60:]; i = np.random.default_rng(zaad).integers(0, len(Y) - 20, (N, 9))
    return Y[(i[:, :, None] + np.arange(20)).reshape(N, -1)][:, :180], Y.mean()


def toon(naam, *U): print(f'{naam:<34}', ' | '.join('%.1f%% (alles kwijt %.1f, kwijt fase 1/2 %.1f/%.1f, opgegeven %.0f, gekocht %.2f)' % u for u in U), flush=True)


def echt(M, m, J):
    """Per startjaar 183 halve jaren in de echte volgorde van de dagen."""
    d0, Y = lijn(M, m); dag = lambda *x: (dt.date(*x) - dt.date(1970, 1, 1)).days; S = []
    for j in J:
        a, b = dag(j, 1, 1), min(dag(j, 12, 31), dag(2026, 12, 1) - 180); s = [a + round((b - a) * q / 182) - d0 for q in range(183)]; S.append(np.array([Y[x:x + 180] for x in s if 0 <= x and x + 180 <= len(Y)]))
    return [P for P in S if len(P)]


def ijk(M):
    for naam, m, J in PERIODE:
        S = echt(M, m, J)
        for n, r in (('nu', (NU, NU)), ('zonder rem bij de eerste twee', (NU, H8, 2)), ('H8', (NU, H8)), ('N1', (N1, H8)), ('nergens een rem', (H8, H8))): toon(f'{naam} {n}', tuple(np.mean([speel(P, *r) for P in S], axis=0)))


def kwaliteit(M):
    for naam, m, _ in PERIODE:
        P, mu = loot(M, m, 40000)
        for f in (1.25, 1, .75, .5, .25, 0, -.5): toon(f'{naam} winst x {f}: nu, H8, N1', *(speel(P - mu * (1 - f), *r) for r in ((NU, NU), (NU, H8), (N1, H8))))


def kaart(M):
    F1 = {'nu': NU, 'N1': N1, 'N2': [1, 1, .7, .4, .1], 'N3': [1, 1, 1, 1, .1], 'N4': [1, 1, .7, .4, .25], '1/1/.5/.25/.1': [1, 1, .5, .25, .1], '1/1/1/.4/.25': [1, 1, 1, .4, .25], 'H3': [1, 1, 1, .7, .4], 'geen': H8}
    P = [loot(M, m, 10000, 11)[0] for _, m, _ in PERIODE]
    for n2, r2 in (('nu', NU), ('H2', [1, 1, .7, .5, .25]), ('H3', F1['H3']), ('H8', H8)):
        for n1, r1 in F1.items(): toon(f'fase 1 {n1}, fase 2 {n2}', *(speel(p, r1, r2) for p in P))


def dagen(M):
    P = [loot(M, m, 15000, 5)[0] for _, m, _ in PERIODE]
    for na in (30, 40, 50, 60, 70, 80, 90):
        for g in (103, 100, 98, 96): toon(f'N1, na {na} dagen onder {g}', *(speel(p, N1, H8, na=na, grens=g) for p in P))


def opgeven(M):
    P = [loot(M, m, 15000, 5)[0] for _, m, _ in PERIODE]
    for g in (0, 91, 92, 93, 94, 95): toon(f'N1, fase 2 opgeven onder {g}', *(speel(p, N1, H8, op2=g) for p in P))


def uitstel(M):
    P = [loot(M, m, 15000, 5)[0] for _, m, _ in PERIODE]
    for u in (0, 3, 7, 14):
        for n, r in (('nu', NU), ('H8', H8)): toon(f'{n}, nieuwe challenge {u} dagen later', *(speel(p, NU, r, uitstel=u) for p in P))


def leer(M, m, straf, extra=.02, H=180, K=3, Q=60):
    """Bovengrens: het beste risico per stand, fase, dagen over en challenges achter de hand (dynamisch programmeren op losse dagen). Opnieuw beginnen mag altijd en kost `extra`, een verloren rekening kost `straf`."""
    Y = lijn(M, m)[1][60:]; q = np.quantile(Y, (np.arange(Q) + .5) / Q); x = np.maximum((q - q.mean() + Y.mean())[None] * 100 * W[:, None], -4.6); B = G[None, :, None] + x[:, None]
    V = np.zeros((K, 2, H + 1, len(G))); A = np.zeros(V.shape, int)
    for k in range(K):
        for t in range(1, H + 1):
            her = V[k - 1, 0, t, 200] - extra if k else 0.
            for f in (1, 0):
                v = np.interp(B.ravel(), G, V[k, f, t - 1]).reshape(B.shape); v = np.where(B >= (105 if f else 110), 1. if f else V[k, 1, max(0, t - 3), 200], np.where(B <= 90, her - straf, v)).mean(2)
                a = v.argmax(0); V[k, f, t], A[k, f, t] = v[a, np.arange(len(G))], a
                if k: s = V[k, f, t] < her; A[k, f, t][s] = -1; V[k, f, t][s] = her
    return A


def volg(P, A, H=180, K=3):
    """Speel het geleerde plan na. Geeft hetzelfde als speel()."""
    n = len(P); b = np.full(n, 100.); f, wacht, uit, w1, w2, weg = (np.zeros(n, int) for _ in range(6)); k = np.full(n, K - 1)
    for d in range(H):
        a = A[k, f, H - d, np.clip(np.round((b - 90) / .05).astype(int), 0, 400)]; aan = (uit == 0) & (wacht == 0); op = aan & (a < 0) & (k > 0)
        b = np.where(aan & ~op, b + np.maximum(P[:, d] * 100 * W[np.maximum(a, 0)], -4.6), b); kw = aan & ~op & (b <= 90); w1 += kw & (f == 0); w2 += kw & (f == 1); weg += op; uit = np.where(kw & (k == 0), -1, uit)
        kl = aan & ~op & ~kw & (b >= np.where(f == 0, 110, 105)); uit = np.where(kl & (f == 1), 1, uit); naar2 = kl & (f == 0); nieuw = (kw & (k > 0)) | op
        wacht = np.where(naar2, 2, np.maximum(0, wacht - 1)); f = np.where(naar2, 1, np.where(nieuw, 0, f)); b = np.where(naar2 | nieuw, 100., b); k = k - nieuw
    return (uit == 1).mean() * 100, (uit == -1).mean() * 100, w1.mean() * 100, w2.mean() * 100, weg.mean() * 100, (K - k).mean()


def plafond(M):
    plan = {(m, st): leer(M, m, st) for _, m, _ in PERIODE for st in (.2, .5)}
    for naam, m, J in PERIODE:
        S = echt(M, m, J)
        for (g, st), A in plan.items(): toon(f'{naam} plan van {g}, straf {st}', tuple(np.mean([volg(P, A) for P in S], axis=0)))


if __name__ == '__main__':
    {f.__name__: f for f in (ijk, kwaliteit, kaart, dagen, opgeven, uitstel, plafond)}[sys.argv[1]](sys.argv[2])
