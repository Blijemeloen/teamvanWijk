"""Tekeningen van de eindmachine: tien onderdelen, en het standbeeld op het plein. y = 0 is het looppad."""
import math

from bouwen import Tekening

PILAAR = [(-8, -8), (8, -8), (-8, 8), (8, 8)]
KERN = 13                                    # hoogte van het hart van de kern


def schijf(t, y, straal, blok, rand=None, binnen=0):
    g = math.ceil(straal)
    for x in range(-g, g + 1):
        for z in range(-g, g + 1):
            d = math.hypot(x, z)
            if binnen <= d <= straal:
                t.zet(x, y, z, rand if rand and d > straal - 1 else blok)


def fundament(t):
    schijf(t, 0, 13.4, ["polished_blackstone_bricks"] * 5 + ["cracked_polished_blackstone_bricks"], "gilded_blackstone")
    schijf(t, 1, 11.4, ["polished_blackstone_bricks"] * 5 + ["obsidian"], "polished_blackstone")
    schijf(t, 2, 6.4, "polished_blackstone", "gold_block")
    for i in range(24):                      # runen van goud in de rand
        h = math.radians(15 * i)
        t.zet(round(11 * math.cos(h)), 1, round(11 * math.sin(h)), "gold_block" if i % 2 else "amethyst_block")
    for a in range(-5, 6):
        for x, z in ((a, a), (a, -a), (a, 0), (0, a)):
            if math.hypot(x, z) < 5.5:
                t.zet(x, 2, z, "amethyst_block" if abs(a) % 2 else "crying_obsidian")


def pilaren(t):
    for x, z in PILAAR:
        t.vul(x - 1, 2, z - 1, x + 1, 19, z + 1, "obsidian")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
            t.vul(x + dx, 2, z + dz, x + dx, 19, z + dz, "crying_obsidian")
        for y in (2, 10, 19):
            t.vul(x - 1, y, z - 1, x + 1, y, z + 1, "gold_block")
        for dx, dz, f in ((2, 0, "west"), (-2, 0, "east"), (0, 2, "north"), (0, -2, "south")):
            t.zet(x + dx, 2, z + dz, f"polished_blackstone_brick_stairs[facing={f}]")


def kern(t):
    t.vul(-1, 3, -1, 1, 6, 1, "polished_blackstone")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
        t.vul(dx, 3, dz, dx, 8, dz, "amethyst_block")
    for x in range(-5, 6):
        for y in range(-5, 6):
            for z in range(-5, 6):
                d = math.sqrt(x * x + y * y + z * z)
                if d <= 2.3:
                    t.zet(x, KERN + y, z, "pearlescent_froglight[axis=y]")
                elif 3.6 < d <= 4.6:
                    naad = x == 0 or z == 0 or y == 0
                    t.zet(x, KERN + y, z, "gold_block" if naad and (abs(x) + abs(y) + abs(z)) % 2 == 0 else "amethyst_block" if naad else "purple_stained_glass")


def spoelen(t):
    for x, z in PILAAR:
        for y in (4, 7, 13, 16):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if max(abs(dx), abs(dz)) == 2 and abs(dx) + abs(dz) < 4:
                        t.zet(x + dx, y, z + dz, "amethyst_block" if (dx + dz) % 2 else "magenta_stained_glass")
            for dx, dz, f in ((3, 0, "east"), (-3, 0, "west"), (0, 3, "south"), (0, -3, "north")):
                t.zet(x + dx, y, z + dz, f"amethyst_cluster[facing={f}]")


def tandwielen(t):
    for x in (-8, 8):
        for z, kant in ((11, 1), (-11, -1)):
            for dx in range(-7, 8):
                for dy in range(-7, 8):
                    d, h = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 45
                    if 4.2 < d <= 5.6:
                        t.zet(x + dx, 10 + dy, z, ["waxed_cut_copper", "waxed_copper_block", "waxed_cut_copper"])
                    elif 5.6 < d <= 6.9 and (h < 12 or h > 33):
                        t.zet(x + dx, 10 + dy, z, "waxed_copper_block")
                    elif d <= 1.5:
                        t.zet(x + dx, 10 + dy, z, "gold_block")
                    elif d <= 4.2 and (dx == 0 or dy == 0):
                        t.zet(x + dx, 10 + dy, z, "waxed_exposed_cut_copper")
            t.vul(x, 10, z - kant, x, 10, z - 2 * kant, "waxed_copper_block")
            t.zet(x, 10, z + kant, f"end_rod[facing={'south' if kant > 0 else 'north'}]")


def buis(t, punten, glas):
    """Glazen buis door een rij punten, met om de drie blokken licht."""
    n, vorig = 0, None
    for a, b in zip(punten, punten[1:]):
        stap = max(1, round(max(abs(b[i] - a[i]) for i in range(3)) * 2))
        for i in range(stap + 1):
            q = tuple(round(a[k] + (b[k] - a[k]) * i / stap) for k in range(3))
            if q != vorig and q not in t.b:
                t.zet(*q, "sea_lantern" if n % 3 == 0 else f"{glas}_stained_glass")
                n, vorig = n + 1, q


def buizen(t):
    for dx, dz, glas in ((1, 0, "light_blue"), (-1, 0, "light_blue"), (0, -1, "magenta")):
        for zij in (-1, 1):
            zx, zz = dz * zij * 2, dx * zij * 2
            buis(t, [(12 * dx + zx, 1, 12 * dz + zz), (12 * dx + zx, 7, 12 * dz + zz), (9 * dx + zx, 11, 9 * dz + zz), (5 * dx + zx // 2, KERN, 5 * dz + zz // 2)], glas)
    for x, z in PILAAR:
        s = lambda v, q: q if v > 0 else -q
        buis(t, [(s(x, 6), 18, s(z, 6)), (s(x, 4), 18, s(z, 4)), (s(x, 2), 17, s(z, 2))], "magenta")


def ring(t):
    for x in range(-17, 18):
        for z in range(-17, 18):
            d, h = math.hypot(x, z), math.degrees(math.atan2(z, x)) % 30
            if 14.6 <= d <= 16.1:
                t.zet(x, KERN, z, "sea_lantern" if h < 4 or h > 26 else "gold_block")
            elif 13.6 <= d < 14.6 and 9 < h < 21:
                t.zet(x, KERN, z, "amethyst_block")
            if 14.9 <= d <= 15.8 and (h < 2.5 or h > 27.5):
                t.zet(x, KERN + 1, z, "amethyst_cluster[facing=up]"), t.zet(x, KERN - 1, z, "amethyst_cluster[facing=down]")


def spiegels(t):
    for x, z in PILAAR:
        for y, a, b, blok in ((20, 0, 1.5, "smooth_quartz"), (21, 1.5, 2.6, "smooth_quartz"), (22, 2.6, 3.7, ["quartz_block", "smooth_quartz"]), (23, 3.5, 4.3, "gold_block")):
            for dx in range(-5, 6):
                for dz in range(-5, 6):
                    if a <= math.hypot(dx, dz) <= b:
                        t.zet(x + dx, y, z + dz, blok)
        t.zet(x, 21, z, "sea_lantern")
        t.zet(x, 22, z, "end_rod[facing=up]")


def kroon(t):
    for x, z in PILAAR:
        for i in range(61):
            f = i / 60
            a = 1 - f
            q = (round(x * .72 * a ** .8), round(21 + 13 * math.sin(f * math.pi / 2)), round(z * .72 * a ** .8))
            for dy in (0, 1):
                t.zet(q[0], q[1] - dy, q[2], "gold_block" if i % 15 == 0 else "polished_blackstone_bricks")
    schijf(t, 34, 3.4, "polished_blackstone", "gold_block")
    schijf(t, 35, 1.5, "gold_block")
    t.vul(0, 36, 0, 0, 37, 0, "amethyst_block")
    for h in range(8):
        x, z = round(3 * math.cos(h * math.pi / 4)), round(3 * math.sin(h * math.pi / 4))
        t.zet(x, 35, z, "amethyst_cluster[facing=up]")


def sterrenhart(t):
    for x in range(-8, 9):
        for y in range(-8, 9):
            for z in range(-8, 9):
                a, b, c = sorted((abs(x), abs(y), abs(z)))
                d = math.sqrt(x * x + y * y + z * z)
                if d <= 2.7:
                    t.zet(x, 45 + y, z, "ochre_froglight[axis=y]")
                elif c <= 7 and a + b <= (7 - c) / 3:              # lange punten
                    t.zet(x, 45 + y, z, "gold_block" if c < 6 else "sea_lantern")
                elif a == 0 and b == c and c <= 4:                 # korte punten schuin
                    t.zet(x, 45 + y, z, "sea_lantern" if c == 4 else "gold_block")


DELEN = [fundament, pilaren, kern, spoelen, tandwielen, buizen, ring, spiegels, kroon, sterrenhart]


def delen():
    uit = []
    for i, f in enumerate(DELEN):
        t = Tekening(40 + i)
        f(t)
        uit.append(t)
    return uit


def standbeeld():
    """Tovenaar van kwarts op een hoge sokkel; kijkt naar het zuiden. y = 0 is het looppad."""
    t = Tekening(8)
    t.vul(-3, 0, -2, 3, 0, 2, "polished_deepslate"), t.vul(-3, 1, -2, 3, 3, 2, "deepslate_tiles"), t.vul(-3, 4, -2, 3, 4, 2, "polished_deepslate")
    for x in (-3, 3):
        for z in (-2, 2):
            t.vul(x, 1, z, x, 3, z, "gold_block"), t.zet(x, 5, z, "amethyst_cluster[facing=up]")
    b = Tekening()
    w, p = "smooth_quartz", "amethyst_block"
    b.vul(-1, 0, -1, 1, 3, 1, w)             # mantel, onderaan wijd
    for z, f in ((2, "north"), (-2, "south")):
        b.vul(-1, 0, z, 1, 0, z, f"smooth_quartz_stairs[facing={f}]")
    for x, f in ((2, "west"), (-2, "east")):
        b.vul(x, 0, -1, x, 0, 1, f"smooth_quartz_stairs[facing={f}]")
    b.vul(0, 1, 1, 0, 3, 1, "purpur_pillar[axis=y]"), b.vul(-1, 2, 1, 1, 2, 1, "gold_block")
    b.vul(-1, 4, -1, 1, 4, 1, w), b.vul(-2, 4, 0, -2, 4, 0, w), b.vul(2, 4, 0, 2, 4, 0, w)
    b.zet(-2, 3, 0, w), b.zet(-2, 2, 0, "quartz_slab[type=top]")
    b.zet(3, 4, 0, w), b.zet(3, 4, 1, "quartz_slab[type=top]")
    b.vul(-1, 5, -1, 1, 6, 1, w)             # hoofd met ogen en baard
    b.zet(-1, 6, 1, "polished_blackstone"), b.zet(1, 6, 1, "polished_blackstone")
    b.vul(-1, 5, 2, 1, 5, 2, "quartz_slab[type=top]"), b.zet(0, 4, 2, "quartz_slab[type=top]"), b.zet(0, 3, 2, "quartz_slab[type=top]")
    for x in range(-3, 4):                   # hoed met rand en scheve punt
        for z in range(-3, 4):
            if math.hypot(x, z) < 3.2:
                b.zet(x, 7, z, "purpur_slab[type=bottom]" if math.hypot(x, z) > 2.3 else p)
    b.vul(-1, 8, -1, 1, 8, 1, "gold_block"), b.vul(-1, 9, -1, 1, 10, 1, p)
    for x, y, z in ((0, 11, 0), (-1, 11, 0), (0, 11, -1), (-1, 11, -1), (-1, 12, -1), (-1, 12, 0), (-1, 13, -1), (-2, 13, -1)):
        b.zet(x, y, z, p)
    b.zet(-2, 14, -1, "sea_lantern")
    b.vul(3, 0, 2, 3, 8, 2, "polished_blackstone_wall"), b.zet(3, 9, 2, "sea_lantern"), b.zet(3, 10, 2, "amethyst_cluster[facing=up]")       # staf
    return t.plak(b, 0, 0, 5, 0)
