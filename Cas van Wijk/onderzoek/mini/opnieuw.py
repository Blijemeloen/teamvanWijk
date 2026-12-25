# Ronde 131: opnieuw beginnen met meer dan twee challenges, op een slimmer moment, ook in fase 2, of met goud en bitcoin op eigen rekeningen.
# python3 -B mini/opnieuw.py <stap> <map met paden> [map met paden G en B, of van de 1-Step]     stap: meer, naast, moment, grens, fase2, over, tussen, eenstap, vast (ronde 132), snel (ronde 133), rem2 (ronde 137), los
# Paden: zie ronde 130 F ("D":180, "pad":true, "kijk":1, hele lots), bestanden <map>/<meting>/P.json (naast ook S.json). G en B met "goldOnly":"M15" en met "tw":0,"aw":0,"bw":0.72.
import sys, json, random
from pathlib import Path
from optijd import Basis, DAG, Q
from tweede import rooster
H, WACHT = 180, 2
NU, OUD = ('nieuw-ftmo', 'nieuw-eigen', 'nieuw-glij'), ('oud-ftmo', 'oud-eigen')
dagen = lambda N, G=100: (lambda B, d, i, v: i >= N and v < G)          # vanaf dag N onder stand G


def start(B, d0, K, r1=dagen(60), r2=None, H=H, wacht=lambda B, d: WACHT, een=False, vrij=None):
    """Een start: hoogstens K challenges na elkaar binnen H dagen. r1 en r2 zeggen in fase 1 en 2 wanneer je stopt (nooit bij de laatste), wacht hoeveel dagen er tussen fase 1 en 2 zitten, een = de 1-Step (alleen fase 1). Geeft (uitslag, gekocht, keer kwijt, dagen over bij stoppen in fase 2)."""
    e = d0 + H; t = d0; n = kw = 0; over = []
    while t < e and n < K:
        n += 1; weg = None
        for fase, regel in ((0, r1), (1, r2)):
            if fase and t >= e: return 'tijd', n, kw, over
            f = (vrij[0] if vrij and fase and n <= vrij[1] else B).d[t][fase]   # vrij = (andere paden, N): fase 2 daaruit bij de eerste N challenges
            if n < K and regel:
                weg = next((t + i for i, v in f[-2] if i > 0 and t + i < e and regel(B, t, i, v)), None)
                if weg is not None:
                    if fase: over.append(e - weg)
                    t = weg; break
            if f[0] < 0 and f[1] < e * DAG: kw += 1; t = int(f[1] // DAG) + 1; weg = t; break
            if not (f[0] == 1 and f[1] < e * DAG): return 'tijd', n, kw, over
            if fase or een: return 'ok', n, kw, over
            t = int(f[2] // DAG) + 1; t += wacht(B, t)
    return ('op' if n >= K else 'tijd'), n, kw, over


def lees(M, naam, ms=NU + OUD):
    uit = {}
    for m in ms:
        p = Path(M) / m / f'{naam}.json'
        if not p.exists(): continue
        B = uit[m] = Basis(p); L = json.loads(p.read_text())['lijn']; v = [x[1] for x in L]
        B.vorm = {L[i][0]: v[i - 1] >= sum(v[i - 60:i]) / 60 for i in range(60, len(L))}   # in vorm = resultaatlijn van gisteren boven haar gemiddelde van 60 dagen
    return uit


def tel(naam, f, BB):
    """f(meting, dag) -> (gelukt, gekocht, alles kwijt)"""
    r = []
    for w, ms in (('2023-2026', NU), ('2018-2022', OUD)):
        x = [(m, j, f(m, d)) for m in ms if m in BB for j in BB[m].jaren for d in rooster(BB[m], j, H)]
        if x: r.append(f"{w}: {sum(y[0] for *_, y in x) / len(x):.1%} ({sum(y[1] for *_, y in x) / len(x):.2f} gekocht, alles kwijt {sum(y[2] for *_, y in x) / len(x):.1%}) " +
                       '; '.join(m.split('-')[1] + ' ' + '/'.join(str(sum(y[0] for a, b, y in x if a == m and b == j)) for j in BB[m].jaren if rooster(BB[m], j, H)) for m in ms if m in BB))
    print(f'{naam:<34}', ' | '.join(r))


def keer(BB, *a, **k): return lambda m, d: (lambda u: (u[0] == 'ok', u[1], u[0] == 'op'))(start(BB[m], d, *a, **k))
def samen(*F): return lambda m, d: (lambda U: (any(u[0] for u in U), sum(u[1] for u in U), all(u[2] for u in U)))([f(m, d) for f in F])


def meer(M):
    P = lees(M, 'P'); tel('1 challenge', keer(P, 1), P)
    for N in (45, 60, 75, 90):
        for K in (2, 3): tel(f'hoogstens {K}, na {N} dagen', keer(P, K, dagen(N)), P)
    tel('hoogstens 4, na 45 dagen', keer(P, 4, dagen(45)), P)
    tel('plafond: onbeperkt, beste dag', lambda m, d: (any(start(P[m], t, 1, H=d + H - t)[0] == 'ok' for t in range(d, d + H) if t in P[m].d), 0, 0), P)


def naast(M):
    P, S = lees(M, 'P'), lees(M, 'S'); een, twee, s1, s2 = keer(P, 1), keer(P, 2), keer(S, 1), keer(S, 2, None)
    for n, F in (('P', [een]), ('S', [s1]), ('P>60d>P', [twee]), ('S>geen>S', [s2]), ('P naast S', [een, s1]), ('P>60d>P naast S', [twee, s1]), ('P>60d>P naast S>geen>S', [twee, s2])): tel(n, samen(*F), P)


def moment(M):
    P = lees(M, 'P'); vorm = lambda B, d: B.vorm.get(d, True)
    e1 = lambda N, X: lambda B, d, i, v: v < 100 and (i >= N and vorm(B, d + i) or i >= X)
    e2 = lambda N, X: lambda B, d, i, v: v < 100 and (i >= N and vorm(B, d + i) and not vorm(B, d + i - 1) or i >= X)
    tel('nu: 60 dagen', keer(P, 2), P)
    for N, X in ((60, 90), (45, 75), (45, 90), (60, 75), (60, 120), (75, 105)): tel(f'E1 in vorm {N}/{X}', keer(P, 2, e1(N, X)), P)
    for N, X in ((30, 75), (20, 75), (30, 60), (30, 90)): tel(f'E2 de draai {N}/{X}', keer(P, 2, e2(N, X)), P)


def grens(M):
    """E3: de beste stopgrens per dag, achteraf gekozen op alle jaren samen (knopen op dag 20, 40, 60, 90 en 120)."""
    import numpy as np
    P = lees(M, 'P'); V, S, basis, nieuw = [], [], [], []
    for m, B in P.items():
        for d in (d for j in B.jaren for d in rooster(B, j, H)):
            v, s = np.full(H, 1e9), np.zeros(H, bool)
            for i, x in B.d[d][0][-2]:
                if 0 < i < H: v[i] = x; s[i] = start(B, d + i, 1, H=H - i)[0] == 'ok'
            V.append(v); S.append(s); basis.append(start(B, d, 2, None)[0] == 'ok'); nieuw.append(m in NU)
    V, S, basis, nieuw = map(np.array, (V, S, basis, nieuw)); dag = np.arange(H); KN = (20, 40, 60, 90, 120)
    lijn = lambda g: np.where(dag < 20, -1e9, np.interp(dag, KN, g))
    def som(L): A = V < L; u = np.where(A.any(1), S[np.arange(len(V)), A.argmax(1)], basis); return u[nieuw].mean(), u[~nieuw].mean()
    random.seed(1)
    for n, doel in (('alle jaren samen', lambda L: sum(som(L)) / 2), ('alleen 2023-2026', lambda L: som(L)[0]), ('alleen 2018-2022', lambda L: som(L)[1])):
        beste = (0, None)
        for _ in range(12):
            g = [random.randint(90, 108) for _ in KN]; w = doel(lijn(g)); beter = True
            while beter:
                beter = False
                for k in random.sample(range(5), 5):
                    for x in range(90, 109):
                        h = g[:k] + [x] + g[k + 1:]; y = doel(lijn(h))
                        if y > w + 1e-9: g, w, beter = h, y, True
            beste = max(beste, (w, g))
        a, b = som(lijn(beste[1])); print(f'beste achteraf, {n}: grens {beste[1]} op dag {KN}: {a:.1%} | {b:.1%}')


def fase2(M):
    P = lees(M, 'P')
    for K in (2, 3):
        tel(f'hoogstens {K}, fase 2 niet', keer(P, K), P)
        for N in (30, 45, 60, 75, 90):
            for G in (100, 98, 97, 96, 95, 94): tel(f'hoogstens {K}, fase 2 na {N} onder {G}', keer(P, K, r2=dagen(N, G)), P)


def over(M):
    """Hoe lang is er nog en hoe vaak lukt het, als je in fase 2 opnieuw begint (60 dagen onder 97, hoogstens drie)."""
    P = lees(M, 'P')
    for w, ms in (('2023-2026', NU), ('2018-2022', OUD)):
        r = [(start(P[m], d, 3, r2=dagen(60, 97)), start(P[m], d, 3)[0] == 'ok') for m in ms if m in P for j in P[m].jaren for d in rooster(P[m], j, H)]; x = sorted((u[3][0], u[0] == 'ok', z) for u, z in r if u[3])
        if x: print(f'{w}: {len(x)} van {len(r)} starts stoppen in fase 2, dan nog {x[len(x) // 4][0]} / {x[len(x) // 2][0]} / {x[3 * len(x) // 4][0]} dagen over (kwart, helft, driekwart), {sum(k for _, k, _ in x) / len(x):.0%} haalt het nog, zonder stoppen {sum(z for *_, z in x) / len(x):.0%}')


def tussen(M):
    P = lees(M, 'P'); vorm = lambda X: lambda B, d: next((n for n in range(WACHT, X) if B.vorm.get(d + n, True)), X)
    for K in (2, 3):
        for n in (2, 5, 9, 16, 23, 30): tel(f'hoogstens {K}, {n} dagen ertussen', keer(P, K, wacht=lambda B, d, n=n: n), P)
        for X in (14, 30): tel(f'hoogstens {K}, tot in vorm, max {X}', keer(P, K, wacht=vorm(X)), P)


def eenstap(M, D):
    """H: de FTMO 1-Step. Bestanden <D>/<meting>/E<risico>c<plafond><start|top>.json, gemaakt met "one":true (en "trail":0 voor start)."""
    P = lees(M, 'P')
    for K in (1, 2, 3): tel(f'2-Step, hoogstens {K}', keer(P, K), P)
    for n in sorted({f.stem for f in Path(D).glob('*/E*.json')}):
        E = lees(D, n)
        for K in (1, 2, 3): tel(f'{n}, hoogstens {K}', keer(E, K, een=True), E)


def ernaast(B, d0, e, K, N, G):
    """Ronde 132 D: zoals start, maar vast in fase 2 (vanaf dag N onder G) = de oude laten doorlopen en er een nieuwe naast. Geeft (gelukt, gekocht)."""
    if d0 >= e: return False, 0
    f = B.d[d0][0]
    weg = next((d0 + i for i, v in f[-2] if i >= 60 and d0 + i < e and v < 100), None) if K > 1 else None
    if weg is None and f[0] < 0 and f[1] < e * DAG: weg = int(f[1] // DAG) + 1
    if weg is not None:
        if K < 2: return False, 1
        ok, n = ernaast(B, weg, e, K - 1, N, G); return ok, n + 1
    if not (f[0] == 1 and f[1] < e * DAG): return False, 1
    t = int(f[2] // DAG) + 1 + WACHT
    if t >= e: return False, 1
    g = B.d[t][1]; ok = g[0] == 1 and g[1] < e * DAG
    weg = next((t + i for i, v in g[-2] if i >= N and t + i < e and v < G), None) if K > 1 and N else None
    if weg is None and K > 1 and g[0] < 0 and g[1] < e * DAG: weg = int(g[1] // DAG) + 1
    if weg is None: return ok, 1
    ok2, n = ernaast(B, weg, e, K - 1, N, G); return ok or ok2, n + 1


def vast(M):
    P = lees(M, 'P'); f = lambda K, N, G: lambda m, d: (lambda u: (u[0], u[1], 0))(ernaast(P[m], d, d + H, K, N, G))
    for K in (2, 3):
        tel(f'hoogstens {K}, zonder', f(K, 0, 0), P)
        for N in (45, 60, 75):
            for G in (100, 97, 95): tel(f'hoogstens {K}, na {N} onder {G}', f(K, N, G), P)


def snel(M):
    """Ronde 133 D: 1.3 Plus na 60 dagen opnieuw, hoogstens drie; is er bij de derde minder dan L dagen over, dan met de snelle versie (S)."""
    P, S = lees(M, 'P'), lees(M, 'S'); een = lambda B, d, e: start(B, d, 1, H=e - d)
    def doe(m, d, L):
        e = d + H; t = d
        for k in range(3):                                     # k-de challenge; de eerste twee mogen na 60 dagen stoppen
            B = S[m] if k == 2 and e - t < L else P[m]
            if k == 2: u = een(B, t, e); return u[0] == 'ok', 3, u[0] == 'op'
            f = B.d[t][0]; weg = next((t + i for i, v in f[-2] if i >= 60 and t + i < e and v < 100), None)
            if weg is None:
                u = start(B, t, 1, H=e - t)
                if u[2] == 0: return u[0] == 'ok', k + 1, False
                u = start(B, t, 3 - k, H=e - t); return u[0] == 'ok', k + u[1], u[0] == 'op'   # eerder kwijt: gewoon door met P
            t = weg
    for n, L in (('altijd 1.3 Plus', 0), ('derde snel bij minder dan 45 dagen', 45), ('60 dagen', 60), ('75 dagen', 75), ('90 dagen', 90), ('altijd snel als derde', 999)): tel(n, lambda m, d, L=L: doe(m, d, L), P)


def rem2(M, D):
    """Ronde 137 H en L: bij de eerste N challenges geen rem in fase 2 (paden D, gemaakt met "b2":[1,1,1,1]), daarna de gewone (paden M)."""
    P, V = lees(M, 'P'), lees(D, 'P')
    for K in (1, 2, 3):
        for N in range(K + 1): tel(f'hoogstens {K}, zonder rem bij de eerste {N}', lambda m, d, K=K, N=N: (lambda u: (u[0] == 'ok', u[1], u[0] == 'op'))(start(P[m], d, K, vrij=(V[m], N))), P)


def los(M, D):
    P, G, B = lees(M, 'P'), lees(D, 'G'), lees(D, 'B')
    for n, F in (('P, hoogstens 2', [keer(P, 2)]), ('G', [keer(G, 1)]), ('B', [keer(B, 1)]), ('G naast B', [keer(G, 1), keer(B, 1)]), ('G naast B, elk hoogstens 2', [keer(G, 2), keer(B, 2)]), ('P, hoogstens 2, naast G', [keer(P, 2), keer(G, 1)]), ('P, hoogstens 2, naast B', [keer(P, 2), keer(B, 1)])): tel(n, samen(*F), P)


if __name__ == '__main__':
    {f.__name__: f for f in (meer, naast, moment, grens, fase2, over, tussen, eenstap, vast, snel, rem2, los)}[sys.argv[1]](*sys.argv[2:])
