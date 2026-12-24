# Ronde 116: twee challenges na elkaar, elk met een eigen tactiek. Leest de paden van o2/p38.cjs ("duur", zie mini/optijd.py) met "D":365, zodat ook na 90 dagen nog te meten is.
# python3 tweede.py <map> <oud|nieuw> [versie voor challenge 2 ...]      versie = bestandsnaam zonder .json; challenge 1 is altijd b125 (de snelle versie). Met a+b: challenge 1 = a, challenge 2 = b. Met 1:a = maar één challenge met tactiek a (ronde 117).
# Uitkomst: geslaagd binnen 90 dagen per jaar (van 183), allebei kwijt binnen 90 dagen, en voor starts met een heel jaar koersen: geslaagd en allebei kwijt binnen 365 dagen.
import sys, datetime as dt
from pathlib import Path
from optijd import Basis, Q, DAG, tijd, verlies, keten as stopketen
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


# Ronde 130: een half jaar met een tweede challenge achter de hand. python3 -B tweede.py half <map met paden, "D":365 en "pad":true> [termijn, standaard 180] > uit.txt , daarna python3 -B half.py twee uit.txt 183
# Naam van een versie: tactiek van challenge 1 > wanneer daarmee stoppen (geen = pas als hij kwijt is) > tactiek van challenge 2. basis = 1.3 Plus met één challenge.
# Tactieken (bestanden): P = 1.3 Plus; R1 = P met mildere rem ("b1" en "b2" [1,0.7,0.4,0.1]); D = P zonder filter ("eg":1); S1 en S = vast risico 1 en 1,25 keer zonder rem en filter (S = de snelle versie).
STOP = {'geen': None, **{f'{n}d': tijd(n, 0) for n in (30, 45, 60, 90)}, **{f'-{x}': verlies(x) for x in (3, 4, 5, 6)}}
TAC = ('P', 'R1', 'D', 'S1', 'S')


def versies():
    """naam -> (challenge 1, stopregel, challenge 2), en per naam de buren: de tactiek of de stopregel ernaast."""
    V = {'basis': ('P', 'geen', None), **{f'{a}>{s}>{b}': (a, s, b) for a in TAC for s in STOP for b in TAC}}; N = {n: set() for n in V}
    lijn = lambda *x: list(zip(x, x[1:])); tac = [('P', 'R1'), ('P', 'D'), ('R1', 'S1'), ('D', 'S1'), ('S1', 'S')]; stop = lijn('30d', '45d', '60d', '90d', 'geen', '-6', '-5', '-4', '-3')
    for n, (a, s, b) in V.items():
        if b:
            for p, q in [(f'{y}>{s}>{b}', x == a) for x, y in tac] + [(f'{a}>{s}>{y}', x == b) for x, y in tac] + [(f'{a}>{y}>{b}', x == s) for x, y in stop]:
                if q: N[n].add(p); N[p].add(n)
    return V, N


def half(M, H=180):
    V, _ = versies()
    for m in ('oud-ftmo', 'oud-eigen', 'nieuw-ftmo', 'nieuw-eigen', 'nieuw-glij'):
        B = {t: Basis(M / m / f'{t}.json') for t in TAC}
        for j in B['P'].jaren:
            D0 = rooster(B['P'], j, H)
            for n, (a, s, b) in (V.items() if D0 else ()):
                r = [stopketen([B[a], B[b]] if b else B[a], d, 2 if b else 1, STOP[s], H=H) for d in D0]; d1 = sorted(x[3] for x in r if x[3] is not None)
                print(f"{n} {m} {j} {len(d1)} | {sum(x[1] for x in r) / Q:.2f} challenges, {sum(x[2] for x in r) / Q:.2f} kwijt, midden dag {d1[len(d1) // 2] if d1 else 0:.0f} \u00b7 verlies {sum(x[0] == 'op' for x in r) / Q:.1%}")


# Ronde 130 D: hoe groot in welke challenge, en wat doen als de tactiek uit vorm is. python3 -B tweede.py vorm <map> [termijn] > uit.txt , daarna python3 -B half.py vorm uit.txt 183
# Naam: a/b@u>T@v. Challenge 1 = vast risico a in fase 1 en b in fase 2, uit vorm keer u; challenge 2 = tactiek T, uit vorm keer v. Bestanden heten v<risico>@<u>, P@<v>, R1@<v> en V@<v> (V = 0,75 met rem vanaf -6%, zie "hand" in o2/p107.cjs).
UIT = ('0', '0.25', '0.5', '1'); TW = ('P', 'R1', 'V', 'v0.75', 'v1', 'v1.25'); F2 = ('0.5', '0.75', '1', '1.25')


def vormen(geen=False):   # geen = alleen versies zonder de vormregel (u en v 1), plus 1.3 Plus zoals hij is (P@0.5) als tweede challenge
    V = {'basis': None, **{f'{a}/{b}@{u}>{T}@{v}': (a, b, u, T, v) for a in ('1', '1.25') for b in F2 for u in UIT for T in TW for v in UIT}}; N = {n: set() for n in V}
    lijn = lambda *x: list(zip(x, x[1:])); stap = (lijn('1', '1.25'), lijn(*F2), lijn(*UIT), lijn('P', 'R1', 'v1', 'v1.25') + lijn('P', 'V', 'v0.75', 'v1'), lijn(*UIT)); naam = lambda a, b, u, T, v: f'{a}/{b}@{u}>{T}@{v}'
    for n, x in V.items():
        for i, L in enumerate(stap if x else ()):
            for p, q in L:
                if x[i] == p: m = naam(*x[:i], q, *x[i + 1:]); N[n].add(m); N[m].add(n)
    if geen: V = {n: x for n, x in V.items() if not x or x[2] == '1' and (x[4] == '1' or x[3:] == ('P', '0.5'))}; N = {n: N[n] & V.keys() for n in V}
    return V, N


def vorm(M, H=180, wat=None):
    V, _ = vormen(); V = {n: V[n] for n in wat or V}; nodig = {'P@0.5'} | {f for x in V.values() if x for f in (f'v{x[0]}@{x[2]}', f'v{x[1]}@{x[2]}', f'{x[3]}@{x[4]}')}
    for m in ('oud-ftmo', 'oud-eigen', 'nieuw-ftmo', 'nieuw-eigen', 'nieuw-glij'):
        B = {}
        for f in nodig:
            b = B[f] = Basis(M / m / f'{f}.json'); b.d = {d: [g[:3] for g in x[:2]] for d, x in b.d.items()}   # de paden zelf zijn hier niet nodig
        for j in B['P@0.5'].jaren:
            D0 = rooster(B['P@0.5'], j, H)
            for n, x in (V.items() if D0 else ()):
                L = [(B[f'v{x[0]}@{x[2]}'], B[f'v{x[1]}@{x[2]}']), (B[f'{x[3]}@{x[4]}'],) * 2] if x else [(B['P@0.5'],) * 2]
                r = [tweekans(L, d, H) for d in D0]; d1 = sorted(q[3] for q in r if q[3] is not None)
                print(f"{n} {m} {j} {len(d1)} | {sum(q[1] for q in r) / len(r):.2f} challenges, {sum(q[2] for q in r) / len(r):.2f} kwijt, midden dag {d1[len(d1) // 2] if d1 else 0:.0f} \u00b7 verlies {sum(q[0] == 'op' for q in r) / len(r):.1%}")


def tweekans(L, d0, H, wacht=2):
    """Als keten van optijd.py zonder stopregel, maar met een eigen bestand per fase: L = [(fase 1, fase 2) van challenge 1, (fase 1, fase 2) van challenge 2]."""
    e, t, kw = d0 + H, d0, 0
    for n, (A, B) in enumerate(L, 1):
        if t >= e: return 'tijd', n - 1, kw, None
        f = A.d[t][0]
        if f[0] == 1 and f[1] < e * DAG:
            t2 = int(f[2] // DAG) + 1 + wacht
            if t2 >= e: return 'tijd', n, kw, None
            f = B.d[t2][1]
            if f[0] == 1 and f[1] < e * DAG: return 'ok', n, kw, f[1] / DAG - d0
        if f[0] < 0 and f[1] < e * DAG: kw += 1; t = int(f[1] // DAG) + 1; continue
        return 'tijd', n, kw, None
    return 'op', len(L), kw, None


# Ronde 130 F: losse versies naast elkaar, bijvoorbeeld met hele lots. python3 -B tweede.py naast <map> <termijn>[+<dagen later beginnen aan challenge 2>] <versie> ...
# versie = P (één challenge) of a>stop>b met stop = geen, 60d, -5 of 60d<98 (vanaf dag 60 onder 98). a en b zijn bestandsnamen zonder .json; elke meting (map) die beide heeft telt mee.
def naast(M, H, uitstel, V):
    regel = lambda s: STOP[s] if s in STOP else tijd(int(s.split('d')[0]), int(s.partition('<')[2] or 100) - 100)
    for v in V:
        a, s, b = v.split('>') if '>' in v else (v, 'geen', None); som = {}
        for m in ('nieuw-ftmo', 'nieuw-eigen', 'nieuw-glij', 'oud-ftmo', 'oud-eigen'):
            if all((M / m / f'{t}.json').exists() for t in (a, b or a)):
                L = [Basis(M / m / f'{t}.json') for t in ((a, b) if b else (a,))]; e = som.setdefault(m.split('-')[0], [0, 0, 0, 0, []]); per = []
                for D0 in filter(None, (rooster(L[0], j, H) for j in L[0].jaren)):
                    r = [stopketen(L, d, len(L), regel(s), uitstel=uitstel, H=H) for d in D0]; per.append(sum(x[0] == 'ok' for x in r))
                    for i, w in enumerate((per[-1], sum(x[0] == 'op' for x in r), sum(x[1] for x in r), len(r))): e[i] += w
                e[4].append(m.split('-')[1] + ' ' + '/'.join(map(str, per)))
        print(f'{v:12}', ' | '.join(f"{w}: {o / n:.1%}, alles kwijt {k / n:.1%}, {g / n:.2f} gekocht ({'; '.join(t)})" for w, (o, k, g, n, t) in som.items()))


def main():
    if sys.argv[1:2] == ['naast']:
        return naast(Path(sys.argv[2]), *map(int, (sys.argv[3] + '+0').split('+')[:2]), sys.argv[4:])
    if sys.argv[1:2] in (['half'], ['vorm']):
        return {'half': half, 'vorm': vorm}[sys.argv[1]](Path(sys.argv[2]), int((sys.argv[3:] or [180])[0]))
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
