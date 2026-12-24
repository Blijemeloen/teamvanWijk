# Ronde 115: op tijd opnieuw beginnen. Rijgt challenges aan elkaar uit de paden van o2/p38.cjs ("duur" samen met "pad").
# Invoer, voorbeeld 1.3 bij FTMO-kosten op de oude jaren (TVW_OUD = map met oude koersen):
#   node mini/firma.cjs '{"oud":true,"years":[2018,2019,2020,2021,2022],"r":1,"r2":0.8,"cap":4.5,"ef":60,"eg":0.5,"shCap":6.428571428571429,"D":90,"pad":true,"duur":"<map>/oud-ftmo/v13.json"}' 1.45 .14 .5 6.5 hoog 1.7 8.3
# Metingen (mappen): oud-ftmo, oud-eigen (o2/p38.cjs met "sw7":true), nieuw-ftmo, nieuw-eigen, oanda-ftmo ("oud":true met 2023-2026), nieuw-glij (x3 in plaats van hoog).
# Basis (bestanden): v13 = 1.3; b125 = snelle versie, "r":1,"r2":1,"poging":{"K":1,"b":1.25},"idee":{"max":2}; b100 = zelfde met b 1;
#   b<risico>c<plafond>i<grens per idee> = varianten van ronde 115 A4; f<n> = snelle versie met "r2" n/100 (A5).
# python3 optijd.py <stap> <map>   stap: ijk, a1, a2, a3, a4, a5, a6, plafond (oude jaren; plafond ook nieuw), controle en a4controle (2023-2026)
import json, sys, datetime as dt
from pathlib import Path
DAG = 864e5; Q = 183


class Basis:
    def __init__(s, bestand):
        d = json.loads(Path(bestand).read_text()); s.jaren = d['jaren']; s.D = d['D']; s.endT = d['endT']; s.d = {int(k): v for k, v in d['dagen'].items()}

    def starts(s, jaar, Q=Q):                # zelfde rooster als p38
        a = int(dt.datetime(jaar, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000 // DAG); b = int(min(dt.datetime(jaar, 12, 31, tzinfo=dt.timezone.utc).timestamp() * 1000, s.endT - s.D * DAG) // DAG)
        return [a + int((b - a) * q / (Q - 1) + .5) for q in range(Q)]


def keten(B, d0, K, regel=None, wacht=2, uitstel=0, H=None):
    """Eén start: hoogstens K challenges na elkaar binnen D dagen (of H dagen, met paden die minstens zo lang zijn). B = één basis, of een lijst met een basis per challenge (de laatste geldt ook voor alle volgende).
    regel(i, stand) -> True = nu stoppen (alleen in fase 1, nooit bij de laatste). Geeft (uitslag, aantal challenges, aantal echt kwijt, dag van slagen)."""
    L = B if isinstance(B, list) else [B]; e = d0 + (H or L[0].D); t = d0; n = kwijt = 0
    while t < e and n < K:
        n += 1; B = L[min(n, len(L)) - 1]; f = B.d[t][0]; pad = f[-2]; weg = None
        if n < K and regel and (len(L) == 1 or n < len(L)):  # bij een lijst geldt de stopregel alleen voor de eerste challenges
            for i, v in pad:
                if i > 0 and t + i < e and regel(i, v):
                    weg = t + i; break
        if weg is not None:                  # het pad loopt tot de dag waarop fase 1 eindigt, dus stoppen gaat altijd voor
            t = weg + uitstel; continue
        if f[0] == 1 and f[1] < e * DAG:
            d2 = int(f[2] // DAG) + 1 + wacht
            if d2 >= e:
                return 'tijd', n, kwijt, None
            g = B.d[d2][1]
            if g[0] == 1 and g[1] < e * DAG:
                return 'ok', n, kwijt, g[1] / DAG - d0
            if g[0] < 0 and g[1] < e * DAG:
                kwijt += 1; t = int(g[1] // DAG) + 1; continue
            return 'tijd', n, kwijt, None
        if f[0] < 0 and f[1] < e * DAG:
            kwijt += 1; t = int(f[1] // DAG) + 1; continue
        return 'tijd', n, kwijt, None
    return 'op' if n >= K else 'tijd', n, kwijt, None


def tel(B, K, regel=None, wacht=2, uitstel=0):
    per, n, kw = [], 0, 0; B0 = B[0] if isinstance(B, list) else B
    for j in B0.jaren:
        r = [keten(B, d, K, regel, wacht, uitstel) for d in B0.starts(j)]; per.append(sum(x[0] == 'ok' for x in r)); n += sum(x[1] for x in r); kw += sum(x[2] for x in r)
    N = Q * len(B0.jaren); return per, n / N, kw / N * 100


verlies = lambda X: (lambda i, v: v <= 100 - X)
tijd = lambda N, G: (lambda i, v: i >= N and v < 100 + G)
beide = lambda a, b: (lambda i, v: a(i, v) or b(i, v))
A1 = {f'-{x}%': verlies(x) for x in (1, 2, 3, 4, 5, 6, 8)}; A2 = {f'{n}d<{g}': tijd(n, g) for n in (15, 20, 30, 40) for g in (0, 2, 4)}


def rij(naam, r): return f'{naam:<34}' + ' | '.join('/'.join(map(str, p)) + f' = {sum(p)} ({n:.2f} gekocht, {k:.0f}% kwijt)' for p, n, k in r)


def main():
    stap, M = sys.argv[1], Path(sys.argv[2]); OUD = [M / 'oud-ftmo', M / 'oud-eigen']; NU = [M / m for m in ('nieuw-ftmo', 'nieuw-eigen', 'oanda-ftmo', 'nieuw-glij')]; lees = lambda ms, b: [Basis(m / f'{b}.json') for m in ms]
    if stap == 'ijk':
        for m in OUD + NU:
            for b in ('v13', 'b125'):
                if (m / f'{b}.json').exists():
                    B = Basis(m / f'{b}.json'); print(f'{m.name:<12}{b:<6}', 'één challenge zonder wachten', tel(B, 1, wacht=0)[0], '| met 2 dagen', tel(B, 1)[0], '| hoogstens 5 na verlies', tel(B, 5)[0])
    if stap in ('a1', 'a2'):
        R = {'wachten tot verlies': None, **(A1 if stap == 'a1' else A2)}
        for b in ('v13', 'b100', 'b125'):
            BB = lees(OUD, b)
            for K in (2, 3, 5):
                uit = [(n, [tel(B, K, r) for B in BB]) for n, r in R.items()]; print(f'\n{b}, hoogstens {K} (FTMO | eigen broker), 1 challenge = {sum(sum(tel(B, 1)[0]) for B in BB)}')
                for n, r in uit:
                    print(f'{sum(sum(x[0]) for x in r):>5} ', rij(n, r))

    if stap == 'a3':
        KEUS = {('v13', 2): (('-4%', '-5%'), ('40d<0', '40d<2')), ('v13', 3): (('-3%', '-4%'), ('30d<0', '30d<2')), ('v13', 5): (('-2%', '-3%'), ('15d<0', '20d<0')), ('b125', 2): (('-8%', '-6%'), ('40d<0', '30d<0')), ('b125', 3): (('-8%', '-6%'), ('40d<0', '30d<0')), ('b125', 5): (('-4%', '-3%'), ('15d<0', '20d<0'))}
        for (b, K), (xs, ts) in KEUS.items():
            BB = lees(OUD, b); print(f'\n{b}, hoogstens {K}')
            for n, r in [('wachten tot verlies', None)] + [(f'{x} of {t}', beide(A1[x], A2[t])) for x in xs for t in ts]:
                u = [tel(B, K, r) for B in BB]; print(f'{sum(sum(x[0]) for x in u):>5} ', rij(n, u))
    if stap == 'controle':
        KEUS = [('v13', 2, '40d<0', A2['40d<0']), ('v13', 3, '30d<0', A2['30d<0']), ('v13', 5, '-3% of 15d<0', beide(A1['-3%'], A2['15d<0'])), ('b125', 2, '40d<0', A2['40d<0']), ('b125', 3, '40d<0', A2['40d<0']), ('b125', 5, '-4% of 15d<0', beide(A1['-4%'], A2['15d<0']))]
        print('metingen:', ' | '.join(m.name for m in NU), '(van 183 per jaar, 732 per meting)')
        for b in ('v13', 'b125'):
            BB = lees(NU, b); u = [tel(B, 1) for B in BB]; print(f'\n{b}\n{sum(sum(x[0]) for x in u):>5} ', rij('één challenge', u))
            for bb, K, n, r in KEUS:
                if bb == b:
                    for naam, q in ((f'max {K}, wachten tot verlies', None), (f'max {K}, {n}', r)):
                        u = [tel(B, K, q) for B in BB]; print(f'{sum(sum(x[0]) for x in u):>5} ', rij(naam, u))
    if stap == 'plafond':                    # achteraf per start de beste dag kiezen: bestaat er een startdag s >= d0 waarvan een verse challenge alles binnen de termijn haalt?
        for m in OUD + NU[:3]:
            for b in ('v13', 'b125'):
                if not (m / f'{b}.json').exists():
                    continue
                B = Basis(m / f'{b}.json'); klaar = {}
                for s in B.d:
                    f = B.d[s][0]
                    if f[0] == 1:
                        g = B.d.get(int(f[2] // DAG) + 3)
                        if g and g[1][0] == 1:
                            klaar[s] = g[1][1] / DAG
                per = [sum(any(klaar.get(s, 1e9) < d0 + B.D for s in range(d0, d0 + B.D)) for d0 in B.starts(j)) for j in B.jaren]; print(f'{m.name:<12}{b:<6}', dict(zip(B.jaren, per)), f'samen {sum(per) / Q / len(per):.0%}', 'zwakste', f'{min(per) / Q:.0%}')

    if stap == 'a4':                         # snelle versie zonder rem: risico (125/150/180), plafond open risico en grens per idee; na verlies een nieuwe
        for i in (2, 3):
            for r in (125, 150, 180):
                for c in ('45', '6', '75'):
                    n = 'b125' if (r, c, i) == (125, '45', 2) else f'b{r}c{c}i{i}'; BB = lees(OUD, n); print(f'\nrisico {r / 100} plafond {c} per idee {i}%')
                    for K in (1, 2, 3, 5):
                        u = [tel(B, K) for B in BB]; print(f'{sum(sum(x[0]) for x in u):>5} ', rij(f'hoogstens {K}', u))

    if stap == 'a4controle':                 # gekozen op de oude jaren: 3% in plaats van 2% per idee
        for b in ('b125', 'b125c45i3'):
            BB = lees(NU, b); print(f'\n{b}')
            for K in (1, 2, 3, 5):
                u = [tel(B, K) for B in BB]; print(f'{sum(sum(x[0]) for x in u):>5} ', rij(f'hoogstens {K}', u))

    if stap == 'a5':                         # snelle versie met minder risico in fase 2 (f80 = 0,8 keer)
        for b in ('b125', 'f80', 'f65', 'f50'):
            BB = lees(OUD, b); print(f'\n{b}')
            for K in (1, 2, 3, 5):
                u = [tel(B, K) for B in BB]; print(f'{sum(sum(x[0]) for x in u):>5} ', rij(f'hoogstens {K}', u))

    if stap == 'a6':                         # eerste challenge 1.3 met stopregel, daarna de snelle versie
        V, F = lees(OUD, 'v13'), lees(OUD, 'b125')
        for K in (2, 3):
            print(f'\nhoogstens {K}: eerst 1.3, daarna snel'); u = [tel(B, K) for B in F]; print(f'{sum(sum(x[0]) for x in u):>5} ', rij('snel + snel', u))
            for n, r in {'alleen na verlies': None, **A1, **A2}.items():
                u = [tel([v, w], K, r) for v, w in zip(V, F)]; print(f'{sum(sum(x[0]) for x in u):>5} ', rij(n, u))


if __name__ == '__main__':
    main()
