"""Ontwerp van het plein, de paden, de kapotte poort en het bos. Maaiveld (gras) ligt op y = 63."""
import math
import random

from bouwen import Tekening, draai_xz

GROND = 63
STRAAL = 27
PALEN = [math.radians(90 * k + g) for k in range(4) for g in (12, 45, 78)]
BAKKEN = [math.radians(45 * k + 22.5) for k in range(8)]
# Midden van elke toren (x, z) en het aantal kwartslagen; op volgorde met de klok mee
TORENS = [(-13, -41, 0), (13, -41, 0), (41, -13, 1), (41, 13, 1),
          (13, 41, 2), (-13, 41, 2), (-41, 13, 3), (-41, -13, 3)]


def vloer(r, t):
    if r > 25.5:
        return "polished_deepslate"
    if 20.5 < r <= 21.5 or 12.5 < r <= 13.5:
        return ["deepslate_tiles"] * 5 + ["amethyst_block"]
    if r <= 9:
        return ["deepslate_bricks"] * 4 + ["cracked_deepslate_bricks"]
    if r > 21.5:
        return ["stone_bricks"] * 4 + ["cracked_stone_bricks", "mossy_stone_bricks"]
    return ["polished_andesite"] * 3 + ["andesite", "stone_bricks"]


def plein():
    t = Tekening(5)
    for x in range(-56, 57):
        for z in range(-56, 57):
            r = math.hypot(x, z)
            if r <= STRAAL + .4:
                t.zet(x, GROND, z, vloer(r, t))
    for tx, tz, k in TORENS:                 # paden naar de torens
        for d in range(11, 24):
            for b in range(-3, 4):
                x, z = draai_xz(b, d, k)
                x, z = x + tx, z + tz
                if math.hypot(x, z) > STRAAL + .4:
                    rand = abs(b) == 3
                    if not rand or d < 18:
                        t.zet(x, GROND, z, "polished_deepslate" if rand else
                              ["stone_bricks", "cracked_stone_bricks", "andesite", "polished_andesite"])
    for i, h in enumerate(PALEN):            # lantaarnpalen, naast de paden
        lantaarn(t, round(23.5 * math.cos(h)), round(23.5 * math.sin(h)), i)
    for i, h in enumerate(BAKKEN):           # plantenbakken
        plantenbak(t, round(17 * math.cos(h)), round(17 * math.sin(h)), i)
    poort(t)
    return t


def lantaarn(t, x, z, i):
    y = GROND + 1
    glas = ["purple", "magenta", "light_blue"][i % 3]
    t.zet(x, y, z, "chiseled_deepslate")
    t.vul(x, y + 1, z, x, y + 3, z, "deepslate_brick_wall")
    t.zet(x, y + 4, z, "sea_lantern")
    t.zet(x, y + 5, z, "deepslate_tile_slab[type=bottom]")
    for dx, dz, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
        t.zet(x + dx, y + 4, z + dz, f"{glas}_stained_glass_pane")
        t.zet(x + dx, y + 3, z + dz, f"deepslate_tile_stairs[facing={f},half=top]")


def plantenbak(t, x, z, i):
    y = GROND + 1
    bloem = [["allium", "azure_bluet"], ["blue_orchid", "cornflower"], ["pink_tulip", "lily_of_the_valley"],
             ["torchflower", "orange_tulip"]][i % 4]
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) == 2 and abs(dz) == 2:
                continue
            if abs(dx) == 2 or abs(dz) == 2:
                t.zet(x + dx, y, z + dz, "stone_brick_slab[type=bottom]" if (dx + dz) % 2 else "stone_bricks")
            else:
                t.zet(x + dx, y, z + dz, "moss_block")
                t.zet(x + dx, y + 1, z + dz, bloem + ["fern", "pink_petals[flower_amount=4]"])
    if i % 2 == 0:
        t.zet(x, y + 1, z, "flowering_azalea")
    else:
        t.vul(x, y + 1, z, x, y + 3, z, "cherry_log[axis=y]")
        for dx in range(-2, 3):
            for dy in range(3, 6):
                for dz in range(-2, 3):
                    if dx * dx + dz * dz + (dy - 4) ** 2 * 1.6 <= 5.2 and (dx, dz) != (0, 0) or (dx, dz) == (0, 0) and dy > 3:
                        t.zet(x + dx, y + dy, z + dz, "cherry_leaves[persistent=true]")


def poort_voet(t):
    """De trap van drie ringen waar de poort op staat."""
    y = GROND + 1
    for h, straal in ((0, 7.4), (1, 6.3)):
        for x in range(-9, 10):
            for z in range(-9, 10):
                d = math.hypot(x, z * 1.35)
                if d <= straal + 2:
                    rand = d > straal + 1
                    t.zet(x, y + h, z, "deepslate_tile_slab[type=bottom]" if rand else "deepslate_tiles")


def poort(t):
    """Grote ronde poort, rechtsboven afgebroken, met puin eromheen."""
    poort_voet(t)
    y = GROND + 1
    r = random.Random(3)
    my = y + 8
    for dz in (-1, 0, 1):
        for x in range(-10, 11):
            for dy in range(-10, 12):
                d = math.hypot(x, dy)
                hoek = math.degrees(math.atan2(dy, x))
                if not 6.6 <= d <= (8.9 if dz == 0 else 8.3) or my + dy < y + 1:
                    continue
                if 18 < hoek < 72 or 128 < hoek < 146 or -32 < hoek < -18:
                    if r.random() > .09 or 30 < hoek < 60:
                        continue
                if (18 < hoek < 28 or 62 < hoek < 72 or 120 < hoek < 128 or 146 < hoek < 153) and r.random() < .5:
                    continue
                if d < 7.5:
                    blok = ["crying_obsidian", "crying_obsidian", "obsidian", "amethyst_block"]
                elif dz == 0 and d > 8.2:
                    blok = ["chiseled_stone_bricks", "stone_bricks"]
                else:
                    blok = ["stone_bricks", "stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks", "polished_blackstone_bricks"]
                t.zet(x, my + dy, dz, blok)
    for x, z, h in ((7, 4, 2), (8, 3, 1), (6, 5, 1), (9, -3, 1), (-7, 5, 1), (5, -5, 2), (-5, -5, 1), (10, 5, 1)):
        for i in range(h):                   # puin
            t.zet(x, y + i, z, ["cracked_stone_bricks", "mossy_stone_bricks", "crying_obsidian"])
    for x, dy, z in ((6, 7, 1), (8, 5, -1), (5, 9, 0), (-7, 8, 1)):   # zwevende brokken
        t.zet(x, my + dy, z, ["crying_obsidian", "chiseled_stone_bricks"])


def boom(soort):
    """Spar; oorsprong is het onderste stamblok. Vier maten."""
    t = Tekening(soort)
    hoog = [9, 12, 15, 18][soort]
    breed = [2.6, 3.2, 3.6, 4.2][soort]
    kaal = [2, 2, 3, 4][soort]
    t.vul(0, 0, 0, 0, hoog - 2, 0, "spruce_log[axis=y]")
    for y in range(kaal, hoog + 1):
        f = (y - kaal) / (hoog - kaal)
        s = breed * (1 - f) + .3 - (.9 if (y - kaal) % 2 else 0)
        for x in range(-5, 6):
            for z in range(-5, 6):
                if math.hypot(x, z) <= max(s, 0) + .2 and not (x == 0 and z == 0 and y <= hoog - 2):
                    t.zet(x, y, z, "spruce_leaves[persistent=true]")
    return t


def in_hoek(x, z):
    return max(abs(x), abs(z)) < 59


def bos(hoeken=False):
    """Plekken van de bomen: (x, z, soort). Dicht aan de rand, open bij de torens.

    In de vier hoeken stonden tot en met versie 3 ook bomen; daar liggen nu de banen. hoeken=True geeft juist die.
    """
    r = random.Random(11)
    plekken, uit = [], []
    for _ in range(9000):
        x, z = r.randint(-94, 94), r.randint(-94, 94)
        m = max(abs(x), abs(z))
        if m < 59 and not (34 < abs(x) < 54 and 34 < abs(z) < 54):
            continue
        ruim = 5.2 if m > 62 else 7
        if any((x - a) ** 2 + (z - b) ** 2 < ruim ** 2 for a, b in plekken):
            continue
        plekken.append((x, z))
        uit.append((x, z, r.choice([0, 0, 1, 1, 2, 3] if m < 66 else [1, 2, 2, 3, 3])))
    return [b for b in uit if in_hoek(*b[:2]) == hoeken]


def boomblokken(hoeken=False):
    return {(x + a, GROND + 1 + y, z + c) for x, z, s in bos(hoeken) for a, y, c in boom(s).b}


def ondergroei():
    r = random.Random(12)
    uit = []
    for _ in range(1400):
        x, z = r.randint(-90, 90), r.randint(-90, 90)
        if math.hypot(x, z) < 30 or any(abs(x - a) < 14 and abs(z - b) < 14 for a, b, _ in TORENS):
            continue
        uit.append((x, z, r.choice(["short_grass"] * 4 + ["fern"] * 4 + ["brown_mushroom", "red_mushroom", "blue_orchid", "allium"])))
    return uit
