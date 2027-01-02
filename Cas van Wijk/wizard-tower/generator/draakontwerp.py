"""Het drakenhol: een langgerekt rotseiland in de Leegte, met reuzenribben, rotsen om achter te schuilen en een berg goud."""
import math
import random

from bouwen import Tekening

PLEK = (0, -256)                             # midden van het eiland in de Leegte
LAADT = (-32, -48, 31, 47)
Y = 90                                       # vloer; je loopt op 91
DRAAK = (0, -20)                             # zijn lijf ligt hier, gezien vanaf het midden
EI = (-2, -8)
START_Z = 23                                 # de streep; hier sta je achter
STOP = (6, 27)                               # knop om te stoppen
ROTSEN = [(-9, 15, 2), (1, 14, 3), (10, 16, 2), (-3, 8, 2), (7, 7, 3), (-12, 6, 2), (12, 2, 2), (2, 1, 2), (-8, 0, 3), (7, -5, 2), (-11, -7, 2)]
BREED, LANG = 18, 33


def rand(x, z):
    h = math.atan2(z / LANG, x / BREED)
    return math.hypot(x / BREED, z / LANG) / (1 + .05 * math.sin(3 * h + 1) + .04 * math.sin(7 * h + 2) + .03 * math.sin(11 * h))


def grot():
    t = Tekening(51)
    r = random.Random(51)
    donker = ["blackstone"] * 5 + ["basalt[axis=y]", "deepslate[axis=y]", "deepslate[axis=y]", "cobbled_deepslate"]
    for x in range(-BREED - 3, BREED + 4):
        for z in range(-LANG - 3, LANG + 4):
            d = rand(x, z)
            if d > 1:
                continue
            n = max(1, round(21 * (1 - d ** 1.7) + 2 * math.sin(x * .8 + 1) * math.cos(z * .6)))
            for y in range(Y - n, Y):
                t.zet(x, y, z, donker if y > Y - n + 2 else ["blackstone", "magma_block", "basalt[axis=y]"])
            goud = math.hypot(x - EI[0], (z - EI[1]) * 1.1) / 7 + .5 * r.random()
            vlek = math.sin(x * .45 + 2) * math.cos(z * .37) + .4 * r.random()
            t.zet(x, Y, z, ["gold_block", "raw_gold_block"] if goud < .62 else "gilded_blackstone" if goud < .95 else "polished_blackstone" if vlek > .8 else "smooth_basalt" if vlek < -.35 else ["blackstone"] * 4 + ["cobbled_deepslate", "tuff"])
    for x in range(-BREED, BREED + 1):       # de startstreep
        if rand(x, START_Z) < .95:
            t.zet(x, Y, START_Z, "gold_block" if x % 2 else "polished_blackstone_bricks")
    for x, z, n in ((-5, 18, 3), (5, 11, 3), (-7, 4, 3), (3, -2, 2), (-4, -2, 2), (10, -1, 2), (13, 10, 2), (-13, 12, 2)):        # botten: daar sta je niet stil
        for k in range(n):
            t.zet(x + k, Y, z + (k % 2), "bone_block[axis=x]")
    for x, z, b in ROTSEN:                   # schuilrotsen: drie hoog, dus je kunt erachter staan
        for dx in range(-b, b + 1):
            for dz in range(-1, 2):
                hoog = 3.6 - .55 * abs(dx) ** 1.3 - .9 * abs(dz) + .7 * r.random()
                for y in range(1, round(max(0, hoog)) + 1):
                    t.zet(x + dx, Y + y, z + dz, ["blackstone", "blackstone", "cobbled_deepslate", "basalt[axis=y]"])
        for y in (1, 2, 3):
            for dx in (-1, 0, 1):
                t.zet(x + dx, Y + y, z, "blackstone" if y < 3 else ["blackstone", "polished_blackstone"])
        if x % 2:
            t.zet(x, Y + 4, z, "amethyst_cluster[facing=up]")
    stekels(t, r)
    ribben(t)
    schat(t, r)
    for x, z in ((-8, 25), (8, 25), (-14, 9), (14, -6), (-14, -12)):       # vuurkorven
        if rand(x, z) < .97:
            t.zet(x, Y + 1, z, "polished_blackstone_wall"), t.zet(x, Y + 2, z, "shroomlight"), t.zet(x, Y + 3, z, "end_rod[facing=up]")
    for x, z, n in ((-2, -9, 13), (4, -12, 12), (-6, -14, 11), (6, -20, 11), (-6, -22, 10), (0, 5, 8), (-9, 10, 8), (9, 9, 8), (0, 19, 11), (0, 26, 12)):
        if t.b.get((x, Y + 5, z), "air") == "air":
            t.zet(x, Y + 5, z, f"light[level={n}]")
    t.zet(STOP[0], Y, STOP[1], "gold_block"), t.zet(STOP[0], Y + 1, STOP[1], "light_weighted_pressure_plate")
    return t


def stekels(t, r):
    """Scherpe rotspunten langs de rand; alleen bij de start is het open."""
    for x in range(-BREED - 1, BREED + 2):
        for z in range(-LANG, LANG + 1):
            d = rand(x, z)
            if .9 < d <= 1 and not (abs(x - STOP[0]) < 2 and START_Z < z <= STOP[1]):      # bij de stopknop blijft het vrij
                piek = abs(math.sin(z * .55 + (1 if x > 0 else 0)) * math.cos(x * .5))
                hoog = round((3 + 7 * piek + 2 * r.random()) * (1 if z < 18 else .35))
                for y in range(1, hoog + 1):
                    t.zet(x, Y + y, z, ["blackstone", "basalt[axis=y]", "blackstone", "cobbled_deepslate"])
                if hoog > 7 and r.random() < .3:
                    t.zet(x, Y + hoog + 1, z, "pointed_dripstone[vertical_direction=up,thickness=tip]")


def ribben(t):
    """Vier bogen van bot over het pad, als de ribben van een nog veel grotere draak."""
    for z, breed, hoog in ((17, 15, 13), (9, 16, 15), (1, 16, 16), (-7, 16, 17)):
        for k in range(181):
            h = math.radians(k)
            if 84 < k < 96 and z != 1:       # een paar zijn gebroken
                continue
            x, y = round(breed * math.cos(h)), round(hoog * math.sin(h))
            zz = z - round(1.5 * math.sin(h))
            for dx, dy in ((0, 0), (1 if x < 0 else -1, 0)) if k % 180 < 150 else ((0, 0),):
                t.zet(x + dx, Y + y + dy, zz, "bone_block[axis=y]" if 25 > k or k > 155 else "bone_block[axis=x]")
    for z in range(-9, 18):                  # de ruggengraat bovenaan
        if z % 3:
            t.zet(0, Y + (16 if z < 5 else 15 if z < 12 else 13), z, "bone_block[axis=z]")


def schat(t, r):
    x0, z0 = EI
    for x in range(-3, 4):
        for z in range(-3, 4):
            a = math.hypot(x, z)
            if a < 2.3:
                t.zet(x0 + x, Y + 1, z0 + z, "gold_block" if a < 1.2 else ["waxed_cut_copper_slab[type=bottom]", "waxed_cut_copper_slab[type=bottom]", "raw_gold_block"])
    for _ in range(60):
        a, h = r.uniform(3.5, 9), r.uniform(0, 6.28)
        x, z = round(x0 + a * math.cos(h)), round(z0 + .8 * a * math.sin(h))
        if (x, Y + 1, z) not in t.b and z > -13 and abs(x - x0) > 2:
            t.zet(x, Y + 1, z, r.choice(["yellow_carpet", "yellow_carpet", "waxed_cut_copper_slab[type=bottom]", "yellow_candle[candles=2,lit=true]", "raw_gold_block", "amethyst_cluster[facing=up]", "orange_carpet"]))


def controle():
    """Van elke plek vlak achter een rots mag de draak je niet zien, en het pad ernaartoe moet vrij zijn."""
    b = grot().b
    vrij = lambda x, z: (x, Y, z) in b and all(b.get((x, Y + k, z), "air") in ("air", "yellow_carpet", "orange_carpet", "yellow_candle[candles=2,lit=true]", "waxed_cut_copper_slab[type=bottom]", "gold_block") for k in (1, 2))
    gezien, rij = {(0, START_Z + 2)}, [(0, START_Z + 2)]
    while rij:
        x, z = rij.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in gezien and vrij(*q):
                gezien.add(q), rij.append(q)
    assert EI in gezien, "het ei is niet te bereiken"
    assert any((STOP[0] + dx, STOP[1] + dz) in gezien for dx, dz in ((1, 0), (-1, 0), (0, -1))), "de stopknop is niet te bereiken"
    return len(b), len(gezien)


if __name__ == "__main__":
    print(controle())
