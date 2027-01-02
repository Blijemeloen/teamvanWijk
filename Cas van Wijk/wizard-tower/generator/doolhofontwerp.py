"""Het Levende Doolhof: een zwevende tuin in de Leegte met heggen die schuiven.

Elf bij elf vakken van drie blokken breed. Het doolhof is een kwartslag gedraaid steeds hetzelfde, dus vanuit elke hoek is het
even ver naar de beker. Er zijn acht standen; van de ene naar de volgende stand zakken er heggen weg en komen er nieuwe op.
In elke stand is elk vak bereikbaar.
"""
import math
import random

from bouwen import Tekening
from leegte import rots

N, STAP, HALF = 11, 4, 22
PLEK, Y = (-256, 0), 90                       # midden van het doolhof in de Leegte en de hoogte van de vloer
LAADT = (-48, -48, 47, 47)
STANDEN, WISSELS = 8, 6                      # per stap gaan er zes keer vier heggen open en zes keer vier dicht
HOOG = 4
LAAG = ["moss_block", "moss_block", "azalea_leaves[persistent=true]"]
MIDDEN = {(i, j) for i in (4, 5, 6) for j in (4, 5, 6)}
HOEKEN = [(0, 0), (N - 1, 0), (N - 1, N - 1), (0, N - 1)]


def draai(v):
    return N - 1 - v[1], v[0]


def rand(a, b):
    return tuple(sorted((a, b)))


def baan(r):
    """De vier heggen die een kwartslag van elkaar verschillen."""
    uit, (a, b) = [], r
    for _ in range(4):
        uit.append(rand(a, b))
        a, b = draai(a), draai(b)
    return tuple(sorted(set(uit)))


VAKKEN = [(i, j) for i in range(N) for j in range(N)]
RANDEN = [rand((i, j), (i + a, j + b)) for i, j in VAKKEN for a, b in ((1, 0), (0, 1)) if i + a < N and j + b < N and not ({(i, j), (i + a, j + b)} <= MIDDEN)]
BANEN = sorted({baan(r) for r in RANDEN})
knoop = lambda v: "midden" if v in MIDDEN else v


def afstand(open_, van):
    """Aantal vakken lopen naar elk vak."""
    buur = {}
    for b in open_:
        for a, c in b:
            buur.setdefault(knoop(a), []).append(knoop(c)), buur.setdefault(knoop(c), []).append(knoop(a))
    ver, rij = {van: 0}, [van]
    for v in rij:
        for w in buur.get(v, ()):
            if w not in ver:
                ver[w] = ver[v] + 1
                rij.append(w)
    return ver


def heel(open_):
    return len(afstand(open_, "midden")) == N * N - 8


def eerste(r):
    """Steeds vier tegelijk een heg weghalen, zolang dat nieuwe vakken verbindt."""
    groep = {knoop(v): knoop(v) for v in VAKKEN}
    def wie(v):
        while groep[v] != v:
            v = groep[v]
        return v
    open_, rij = set(), BANEN[:]
    r.shuffle(rij)
    for b in rij:
        if all(wie(knoop(a)) != wie(knoop(c)) for a, c in b):
            for a, c in b:
                groep[wie(knoop(a))] = wie(knoop(c))
            open_.add(b)
    return open_


def route(open_):
    """De baan-stukken op de kortste weg van een hoek naar het midden."""
    ver, v, uit = afstand(open_, "midden"), (0, 0), set()
    while v != "midden":
        v, b = next((knoop(y if knoop(x) == v else x), b) for b in open_ for x, y in b if v in (knoop(x), knoop(y)) and ver[knoop(y if knoop(x) == v else x)] == ver[v] - 1)
        uit.add(b)
    return uit


def standen():
    for zaad in range(400):
        r = random.Random(zaad)
        uit = [eerste(r)]
        if not heel(uit[0]) or not 17 <= afstand(uit[0], "midden")[(0, 0)] <= 30:
            continue
        while len(uit) < STANDEN:
            for _ in range(300):
                nu, weg = set(uit[-1]), route(uit[-1])
                nieuw = r.sample([b for b in BANEN if b not in nu], WISSELS)
                nu |= set(nieuw)
                dicht = []
                for b in sorted(uit[-1], key=lambda b: (b not in weg, r.random())):          # het liefst sluit de weg die je net zocht
                    if len(dicht) < WISSELS and heel(nu - {b}):
                        nu.discard(b)
                        dicht.append(b)
                if len(dicht) == WISSELS and 16 <= afstand(nu, "midden")[(0, 0)] <= 30 and len(route(nu) - weg) >= 7:
                    uit.append(nu)
                    break
            else:
                break
        if len(uit) == STANDEN:
            return uit
    raise AssertionError("geen goed doolhof gevonden")


def heg(r):
    """Van een rand naar zijn plek: (x, z, breed, diep) vanaf het midden, plus een vak waar je heen kunt."""
    (i, j), (k, m) = r
    x, z = -HALF + STAP * i, -HALF + STAP * j
    return (x + STAP, z + 1, 1, 3, vak((i, j))) if k > i else (x + 1, z + STAP, 3, 1, vak((i, j)))


def vak(v):
    return -HALF + STAP * v[0] + 2, -HALF + STAP * v[1] + 2


def blad(laag, x, z):
    return LAAG[laag] if laag < 3 else ("flowering_azalea_leaves[persistent=true]" if (x * 7 + z * 13) % 3 == 0 else "azalea_leaves[persistent=true]")


STAND = standen()
STAPPEN = [(sorted(b - a), sorted(a - b)) for a, b in zip(STAND, STAND[1:])]                 # (gaat open, gaat dicht)


def tuin():
    """De tekening rond (0, 0): een rots met gras, de buitenheg, de paaltjes en de heggen van stand 0."""
    t, r = Tekening(77), random.Random(77)
    rots(t, 0, Y, 0, 36, 15, r, lambda x, z, d, q: "moss_block" if q.random() < .55 else "grass_block", ["dirt", "rooted_dirt", "stone", "deepslate", "obsidian", "crying_obsidian"])
    for x in range(-HALF, HALF + 1):
        for z in range(-HALF, HALF + 1):
            t.zet(x, Y, z, r.choices(["calcite", "diorite", "polished_diorite", "mossy_cobblestone"], [5, 3, 2, 1])[0])
            if max(abs(x), abs(z)) == HALF:
                for h in range(5):
                    t.zet(x, Y + 1 + h, z, LAAG[0] if h < 3 else LAAG[2])
    for i in range(N + 1):                   # paaltjes van heg, hier en daar met een lantaarn
        for j in range(N + 1):
            x, z = -HALF + STAP * i, -HALF + STAP * j
            if max(abs(x), abs(z)) < 6:
                continue
            binnen = max(abs(x), abs(z)) < HALF
            if binnen:
                for h in range(HOOG):
                    t.zet(x, Y + 1 + h, z, blad(h, x, z))
            if (i + j) % 3 == 0:
                t.zet(x, Y + (HOOG + 1 if binnen else 6), z, "lantern" if (i * j) % 2 else "soul_lantern")
    for v in VAKKEN:                         # onzichtbaar licht, zodat je kunt zien waar je loopt
        x, z = vak(v)
        t.zet(x, Y + 3, z, "light[level=14]")
    for b in BANEN:
        for q in b:
            x, z, dx, dz, _ = heg(q)
            for a in range(dx):
                for c in range(dz):
                    for h in range(HOOG):
                        t.zet(x + a, Y + 1 + h, z + c, "air" if b in STAND[0] else blad(h, x, z))
    for x in range(-5, 6):                   # de open plek met het voetstuk
        for z in range(-5, 6):
            d = math.hypot(x, z)
            t.zet(x, Y, z, "gold_block" if 2.5 < d < 3.2 and (x + z) % 2 == 0 else "polished_deepslate" if d < 3.2 else "chiseled_tuff_bricks" if 4.2 < d < 5.2 else "tuff_bricks" if d < 5.6 else "moss_block")
            t.zet(x, Y + 1, z, "air"), t.zet(x, Y + 3, z, "light[level=15]" if (x, z) in ((3, 3), (-3, 3), (3, -3), (-3, -3)) else "air")
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        t.zet(x, Y + 1, z, f"polished_blackstone_brick_stairs[facing={ {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[(x, z)] }]")
    t.zet(0, Y + 1, 0, "chiseled_polished_blackstone")
    for x, z in ((5, 5), (-5, 5), (5, -5), (-5, -5)):
        t.zet(x, Y + 1, z, "flowering_azalea"), t.zet(x, Y, z, "rooted_dirt")
    for k in range(26):                      # bomen en bloemen op de rand van het eiland
        h = math.tau * k / 26 + .1
        x, z = round(28.5 * math.cos(h) * (1 + .08 * (k % 3))), round(28.5 * math.sin(h) * (1 + .08 * (k % 3)))
        if max(abs(x), abs(z)) <= HALF + 1 or t.b.get((x, Y, z)) is None:
            continue
        if k % 3 == 0:
            for q in range(1, 5):
                t.zet(x, Y + q, z, "cherry_log")
            for a in range(-2, 3):
                for c in range(-2, 3):
                    for q in range(4, 7):
                        if abs(a) + abs(c) + 2 * abs(q - 5) < 5 and max(abs(x + a), abs(z + c)) > HALF and (x + a, Y + q, z + c) not in t.b:
                            t.zet(x + a, Y + q, z + c, "cherry_leaves[persistent=true]")
        else:
            t.zet(x, Y + 3, z, "light[level=13]")
            t.zet(x, Y + 1, z, ["flowering_azalea", "azalea", "pink_petals[flower_amount=4]", "blue_orchid"][k % 4])
    return t


def controle():
    lengte = [afstand(s, "midden")[(0, 0)] for s in STAND]
    assert all(heel(s) for s in STAND) and all(all(baan(q) == b for q in b) for b in BANEN)
    for s in STAND:
        ver = afstand(s, "midden")
        assert len({ver[h] for h in HOEKEN}) == 1, "niet eerlijk"
    for (op, dicht), a in zip(STAPPEN, STAND):
        assert len(op) == len(dicht) == WISSELS and heel(set(a) | set(op))
    return lengte, len(tuin().b)


if __name__ == "__main__":
    print("vakken lopen per stand, blokken:", controle())
    for z in range(-HALF, HALF + 1):
        b = tuin().b if z == -HALF else b
        print("".join("█" if "leaves" in b.get((x, Y + 1, z), "") else "·" if b.get((x, Y + 1, z)) in (None, "air", "moss_carpet") else "o" for x in range(-HALF, HALF + 1)))
