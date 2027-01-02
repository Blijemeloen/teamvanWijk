"""Het strijdveld van de reus: de resten van een oude toverkring, zwevend in de Leegte. Aan de noordkant komt hij omhoog."""
import math
import random

from bouwen import Tekening

PLEK = (0, 512)                              # midden van het veld in de Leegte
LAADT = (-32, -48, 31, 31)
Y = 90                                       # vloer; je loopt op 91
STRAAL, RAND = 21, -13                       # ten noorden van de rand is het veld afgebroken
REUS_Z = -25                                 # hier staat de reus
ZONES = {"l": (-11, -5), "m": (0, -5), "r": (11, -5)}                                                        # waar zijn vuisten neerkomen
VUIST = 6.6                                  # zo ver om een vuist heen raakt hij je
KLAP_Z = -11                                 # midden van de schokgolf
STOP = (0, 18)
START = [(x, 10 + (x * x) % 3) for x in range(-8, 9, 2)]


def op_veld(x, z):
    return math.hypot(x, z) <= STRAAL * (1 + .03 * math.sin(5 * math.atan2(z, x) + 1)) and z >= RAND + round(1.3 * math.sin(x * .8) + .8 * math.sin(x * 1.9 + 1))


def veld():
    t, r = Tekening(77), random.Random(77)
    for x in range(-STRAAL - 2, STRAAL + 3):
        for z in range(RAND - 3, STRAAL + 3):
            if not op_veld(x, z):
                continue
            d = math.hypot(x, z) / STRAAL
            rand = min(1, max(0, (z - RAND + 1) / 7))
            diep = max(2, round(17 * (1 - d ** 2) * (.45 + .55 * rand) + 2 * math.sin(x * .8 + 1) * math.cos(z * .7)))
            for y in range(Y - diep, Y):
                t.zet(x, y, z, ["end_stone", "end_stone", "end_stone_bricks"] if y > Y - 3 else ["blackstone", "deepslate", "basalt", "blackstone"] if y > Y - diep + 2 else ["crying_obsidian", "obsidian", "blackstone"])
            a, hoek = math.hypot(x, z), math.atan2(z, x)
            if round(a) in (7, 14):
                b = "purpur_block"
            elif round(a) == 20:
                b = "chiseled_polished_blackstone" if (x + z) % 2 else "polished_blackstone"
            elif a > 7 and abs(math.sin(4 * hoek)) * a < .75 * 2.2:
                b = "purpur_pillar[axis=y]"
            elif a < 2.5:
                b = "crying_obsidian" if a > 1 else "sea_lantern"
            else:
                b = ["end_stone_bricks"] * 6 + ["end_stone", "cracked_stone_bricks"]
            t.zet(x, Y, z, b)
    for k in range(9):                       # afgebroken zuilen langs de zuidrand, met licht
        h = math.radians(8 + 20.5 * k)
        x, z, hoog = round(18.6 * math.cos(h)), round(18.6 * math.sin(h)), (9, 4, 7, 10, 2, 10, 6, 8, 5)[k]
        if k == 4:
            continue
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            x2, z2 = x + dx - (x > 0), z + dz - (z > 0)
            for y in range(1, hoog + r.randint(-1, 1)):
                t.zet(x2, Y + y, z2, "chiseled_polished_blackstone" if y == 1 else "purpur_pillar[axis=y]" if y % 4 else "purpur_block")
        t.zet(x, Y + hoog + 1, z, "light[level=15]")
        for dx, dz in ((-2, 0), (2, 0)):
            if op_veld(x + dx, z + dz) and r.random() < .7:
                t.zet(x + dx, Y + 1, z + dz, "soul_lantern")
    for x, z in ((-17, -6), (17, -6), (-19, 2), (19, 2)):                      # vuurkorven opzij
        if op_veld(x, z):
            t.zet(x, Y + 1, z, "polished_blackstone_wall"), t.zet(x, Y + 2, z, "soul_lantern")
    for x in range(-12, 13, 6):
        for z in (-8, 0, 8):
            t.zet(x, Y + 5, z, "light[level=14]")
    for _ in range(26):                      # losse brokken die om het veld heen zweven
        h, a, y = r.uniform(0, math.tau), r.uniform(25, 30), Y + r.randint(-14, 12)
        x, z = round(a * math.cos(h)), round(a * math.sin(h))
        if z < 2 or z > 29:
            continue
        for dx in range(-1, 2):
            for dy in range(-2, 1):
                for dz in range(-1, 2):
                    if abs(dx) + abs(dy) * .7 + abs(dz) <= 1.6:
                        t.zet(x + dx, y + dy, z + dz, "end_stone_bricks" if dy == 0 else ["end_stone", "blackstone"])
    x, z = STOP
    t.zet(x, Y, z, "gold_block"), t.zet(x, Y + 1, z, "warped_pressure_plate")
    return t


def controle():
    t = veld()
    xs, ys, zs = zip(*t.b)
    assert LAADT[0] <= min(xs) and max(xs) <= LAADT[2] and LAADT[1] <= min(zs) and max(zs) <= LAADT[3], (min(xs), max(xs), min(zs), max(zs))
    for x, z in [*START, *ZONES.values(), STOP]:
        assert (x, Y, z) in t.b and t.b.get((x, Y + 2, z), "air") in ("air",), (x, z)
    return len(t.b)


if __name__ == "__main__":
    print(controle(), "blokken")
