# Ronde 116: twee challenges na elkaar, elk met een eigen tactiek. Leest de paden van o2/p38.cjs ("duur", zie mini/optijd.py) met "D":365, zodat ook na 90 dagen nog te meten is.
# python3 tweede.py <map> <oud|nieuw> [versie voor challenge 2 ...]      versie = bestandsnaam zonder .json; challenge 1 is altijd b125 (de snelle versie). Met a+b: challenge 1 = a, challenge 2 = b. Met 1:a = maar één challenge met tactiek a (ronde 117).
# Uitkomst: geslaagd binnen 90 dagen per jaar (van 183), allebei kwijt binnen 90 dagen, en voor starts met een heel jaar koersen: geslaagd en allebei kwijt binnen 365 dagen.
import sys, datetime as dt
from pathlib import Path
from optijd import Basis, Q, DAG
METING = {'oud': ['oud-ftmo', 'oud-eigen'], 'nieuw': ['nieuw-ftmo', 'nieuw-eigen', 'oanda-ftmo', 'nieuw-glij']}


def keten(L, d0, H, wacht=2):
    """L = een tactiek per challenge. Geeft (uitslag ok/tijd/op, aantal challenges, dag van slagen). op = allebei kwijt."""
    e = d0 + H; t = d0
    for n, B in enumerate(L, 1):
        if t >= e:
            return 'tijd', n - 1, None
        f = B.d[t][0]
        if f[0] == 1 and f[1] < e * DAG:
            t2 = int(f[2] // DAG) + 1 + wacht
            if t2 >= e:
                return 'tijd', n, None
            f = B.d[t2][1]
            if f[0] == 1 and f[1] < e * DAG:
                return 'ok', n, f[1] / DAG - d0
        if f[0] < 0 and f[1] < e * DAG:
            t = int(f[1] // DAG) + 1; continue
        return 'tijd', n, None
    return 'op', len(L), None


def rooster(B, jaar, H):                      # zelfde startdagen als p38: 183 per jaar, de laatste H dagen voor het einde van de koersen
    a = int(dt.datetime(jaar, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000 // DAG); b = int(min(dt.datetime(jaar, 12, 31, tzinfo=dt.timezone.utc).timestamp() * 1000, B.endT - H * DAG) // DAG)
    return [a + int((b - a) * q / (Q - 1) + .5) for q in range(Q)] if b > a else []


def meet(L, H):
    per, op, n = [], [], 0
    for j in L[0].jaren:
        r = [keten(L, d, H) for d in rooster(L[0], j, H)]
        if len(r) < Q or H > 90 and dt.datetime.fromtimestamp(rooster(L[0], j, H)[-1] * 86400, dt.timezone.utc).month < 6:
            continue                          # te weinig starts met zoveel dagen koersen
        per.append(sum(x[0] == 'ok' for x in r)); op.append(sum(x[0] == 'op' for x in r)); n += sum(x[1] for x in r)
    return per, op, n / (Q * len(per))


def main():
    M, w, V = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]; mem = {}
    lees = lambda m, b: mem.setdefault((m, b), Basis(M / m / f'{b}.json'))
    print('metingen:', ' | '.join(METING[w]), '· per meting: geslaagd per jaar binnen 90 dagen, allebei kwijt, challenges per start; daarna binnen 365 dagen')
    for v in V:
        solo = v.startswith('1:'); een, twee = v.split('+') if '+' in v else ('1' if solo else 'b125', v[2 * solo:]); r9, r365 = [], []
        for m in METING[w]:
            L = [lees(m, twee)] if solo else [lees(m, een), lees(m, twee)]; r9.append(meet(L, 90)); r365.append(meet(L, 365))
        N = sum(len(p) for p, _, _ in r9) * Q; N3 = sum(len(p) for p, _, _ in r365) * Q
        print(f'{een}{":" if solo else "+"}{twee:<7}{sum(sum(p) for p, _, _ in r9):>5} van {N} ({sum(sum(p) for p, _, _ in r9) / N:.0%}), kwijt {sum(sum(o) for _, o, _ in r9) / N:4.0%} | na een jaar {sum(sum(p) for p, _, _ in r365) / N3:.0%}, kwijt {sum(sum(o) for _, o, _ in r365) / N3:.0%} | '
              + ' | '.join('/'.join(map(str, p)) + f' ({sum(o) / len(p) / Q:.0%}, {n:.2f})' for p, o, n in r9))


if __name__ == '__main__':
    main()
