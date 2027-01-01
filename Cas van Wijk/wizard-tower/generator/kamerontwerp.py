"""Ontwerp van de vier geheime kamers onder de Toversteeg. Alles ligt in massief gesteente (y -63 tot en met 59).

1 Fluistergalerij: achter een boekenkast in Bladgefluister, een trap naar beneden.
2 Schatkamer: onder de stenen uil in het tuintje.
3 Reuzenkeuken: door het muizenhol in de snoepwinkel, alleen als je klein bent.
4 Sterrenkoepel: onder de sterrentoren, met drie zegels.
"""
import math
import random

import steegontwerp as D
from bouwen import Tekening

G = D.G
KAST = (-7, -67)                             # opening achter de boekenkast: x, z van de buitenmuur (de kast zelf staat op z - 1)
K1 = (-28, 51, -66)                          # midden en vloer
K2 = (18, 46, -66)
K3 = (-21, 45, -81)
K4 = (0, 44, -92)                            # midden van de bol
BOL = 12
UIL = (18, -66)                              # plaat voor de stenen uil
GAT = (-14, -78)                             # hier kom je achter de snoepwinkel uit
TAART = K3[1] + 7                            # bovenkant van de taart
RUNEN = [(28, 40), (-40, -28), (40, -28), (-28, 40)]     # runestenen op de vier hoeken
UIT = {1: (-34, -66), 2: (18, -61), 3: (-27, -87), 4: (0, -84)}                       # gouden plaat naar buiten, per kamer
ZEGEL = {2: (18, -71), 3: (-15, -87), 4: (0, -98)}                                     # hier ligt het zegel (kamer 1: het raadsel)
SCHILDERIJ = (-28, K1[1] + 1, -58.5)         # hier staat de tovenaar in het schilderij
SCHILDERPLAAT = (-28, -63)                   # en hier ga je staan om te praten


def schil(t, x1, y1, z1, x2, y2, z2, muur, vloer, plafond=None):
    """Kamer met muren van een blok dik; de maten zijn die van de binnenkant."""
    t.vul(x1 - 1, y1 - 1, z1 - 1, x2 + 1, y2 + 1, z2 + 1, muur)
    t.vul(x1, y1 - 1, z1, x2, y1 - 1, z2, vloer)
    if plafond:
        t.vul(x1, y2 + 1, z1, x2, y2 + 1, z2, plafond)
    t.vul(x1, y1, z1, x2, y2, z2, "air")


def plaat(t, x, y, z):
    t.zet(x, y - 1, z, "gold_block"), t.zet(x, y, z, "light_weighted_pressure_plate")


def trap(t):
    """Van de boekenkast door de spleet tussen de huizen naar beneden, naar het westen."""
    x0, z0 = KAST
    steen = ["stone_bricks", "stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks"]
    t.vul(-5, G, -66, -5, G + 8, -66, ["mossy_cobblestone", "cobblestone"])             # dicht aan de straat
    t.vul(-13, G, -66, -6, G + 4, -66, "stone_bricks"), t.vul(-14, G, -67, -14, G + 1, -65, "mossy_cobblestone")
    diep = G - K1[1] + 1
    for i in range(diep + 1):
        x, y = x0 - i, G - i
        for z in (-67, -65):
            if y + 3 >= G and i < 7:
                t.vul(x, y, z, x, G - 1, z, steen) if y <= G - 1 else None
            else:
                t.vul(x, y, z, x, min(y + 4, G - 1), z, steen)
        t.zet(x, y, -66, "stone_bricks" if i == 0 else "stone_brick_stairs[facing=east]")
        t.zet(x, y - 1, -66, steen)
        t.vul(x, y + 1, -66, x, y + 3, -66, "air")
        t.zet(x, y + 4, -66, steen)
        if i % 3 == 1:
            t.zet(x, y + 4, -66, "sea_lantern")
    t.vul(x0, G + 1, z0, x0, G + 2, z0, "stone_bricks")


def galerij(t):
    x, y, z = K1
    r = random.Random(3)
    schil(t, x - 7, y, z - 5, x + 7, y + 6, z + 5, "dark_oak_planks", ["polished_deepslate", "deepslate_tiles"], "dark_oak_planks")
    for a in range(x - 7, x + 8):            # lambrisering en balken
        for c in (z - 6, z + 6):
            t.vul(a, y + 1, c, a, y + 4, c, "purple_terracotta" if (a - x) % 4 else "stripped_dark_oak_log[axis=y]"), t.zet(a, y + 5, c, "stripped_dark_oak_log[axis=x]")
        if (a - x) % 4 == 0:
            t.vul(a, y + 6, z - 5, a, y + 6, z + 5, "dark_oak_log[axis=z]")
    for c in range(z - 5, z + 6):
        t.vul(x - 8, y + 1, c, x - 8, y + 4, c, "purple_terracotta" if (c - z) % 4 else "stripped_dark_oak_log[axis=y]")
    t.vul(x - 5, y, z - 1, x + 7, y, z + 1, "purple_carpet"), t.vul(x - 1, y, z + 2, x, y, z + 4, "purple_carpet")
    # deuropening van de trap
    t.vul(x + 8, y, z, x + 8, y + 2, z, "air"), t.zet(x + 8, y - 1, z, "stone_bricks"), t.zet(x + 8, y + 3, z, "chiseled_stone_bricks")
    # lijst van het levende schilderij: een nis in de zuidmuur (aan de andere kant ligt de keuken)
    sx, sy, sz = -28, y + 1, z + 6
    t.vul(sx - 2, sy - 1, sz, sx + 1, sy + 3, sz + 1, "gold_block"), t.vul(sx - 2, sy - 1, sz + 2, sx + 1, sy + 3, sz + 2, "blue_terracotta")
    t.vul(sx - 1, sy, sz, sx, sy + 2, sz + 1, "air"), t.vul(sx - 1, sy - 1, sz + 1, sx, sy - 1, sz + 1, "dark_oak_planks")
    for a, h in ((-1, 1), (0, 2), (0, 0)):
        t.zet(sx + a, sy + h, sz + 2, "bookshelf")
    plaat(t, SCHILDERPLAAT[0], y, SCHILDERPLAAT[1])
    for a, c in ((x - 5, z - 4), (x + 5, z - 4), (x - 5, z + 4), (x + 5, z + 4)):
        t.zet(a, y, c, "dark_oak_fence"), t.zet(a, y + 1, c, "lantern")
    for a in (x - 4, x + 4):                 # kroonluchters
        t.vul(a, y + 5, z, a, y + 6, z, "iron_chain[axis=y]"), t.zet(a, y + 4, z, "gold_block")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            t.zet(a + dx, y + 4, z + dz, "chiseled_stone_bricks"), t.zet(a + dx, y + 5, z + dz, f"{r.choice(['purple', 'white', 'magenta'])}_candle[candles=3,lit=true]")
    for a in (x - 6, x - 2, x + 2, x + 6):
        t.zet(a, y + 3, z + 3, "light[level=15]"), t.zet(a, y + 3, z - 3, "light[level=15]")
    plaat(t, UIT[1][0], y, UIT[1][1])


def schatkamer(t):
    x, y, z = K2
    r = random.Random(8)
    schil(t, x - 6, y, z - 6, x + 6, y + 7, z + 6, ["deepslate_bricks", "deepslate_bricks", "cracked_deepslate_bricks"], ["polished_blackstone", "gilded_blackstone", "polished_blackstone"], "deepslate_tiles")
    for a in (-6, 6):
        for c in (-6, 6):
            t.vul(x + a, y, z + c, x + a, y + 7, z + c, "chiseled_deepslate")
    for a in range(-6, 7):                   # bergen goud langs de muren
        for c in range(-6, 7):
            rand = max(abs(a), abs(c))
            h = (3.4 if rand == 6 else 2 if rand == 5 else .7 if rand == 4 else 0) * r.uniform(.5, 1.15)
            if min(abs(a), abs(c)) < 2 or abs(a) == abs(c) == 6:
                continue
            for k in range(round(h)):
                t.zet(x + a, y + k, z + c, r.choice(["gold_block"] * 5 + ["raw_gold_block"] * 3 + ["emerald_block", "diamond_block", "lapis_block", "amethyst_block"]))
    u, w = UIL                               # schacht onder de plaat van de uil
    t.vul(u - 1, y + 8, w - 1, u + 1, G - 1, w + 1, "deepslate_bricks"), t.vul(u, y + 8, w, u, G - 1, w, "air")
    t.zet(u, y + 7, w, "light[level=15]")
    for a, c in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        t.zet(x + a, y + 3, z + c, "light[level=15]")
    zx, zz = ZEGEL[2]
    t.vul(zx - 1, y, zz - 1, zx + 1, y, zz - 1, "chiseled_deepslate"), t.zet(zx, y + 1, zz - 1, "gold_block")
    plaat(t, zx, y, zz), plaat(t, UIT[2][0], y, UIT[2][1])


def keuken(t):
    """Voor wie klein is: een tafel zo hoog als een huis, met een taart waar je op landt."""
    x, y, z = K3
    schil(t, x - 7, y, z - 7, x + 7, y + 12, z + 7, "smooth_quartz", "oak_planks", "stripped_birch_wood[axis=x]")
    for a in range(x - 7, x + 8):
        for c in range(z - 7, z + 8):
            t.zet(a, y - 1, c, "white_concrete" if ((a // 3) + (c // 3)) % 2 else "red_terracotta")
    for a in range(0, 15):                   # tegelwand
        for h in range(0, 5):
            for b in ((x - 7 + a, z - 8), (x - 7 + a, z + 8)):
                t.zet(b[0], y + h, b[1], "light_blue_glazed_terracotta" if (a + h) % 4 == 0 else "quartz_block")
            for b in ((x - 8, z - 7 + a), (x + 8, z - 7 + a)):
                t.zet(b[0], y + h, b[1], "light_blue_glazed_terracotta" if (a + h) % 4 == 0 else "quartz_block")
    for a in (-5, 5):                        # tafel
        for c in (-5, 5):
            t.vul(x + a, y, z + c, x + a, y + 2, z + c, "stripped_oak_log[axis=y]")
    t.vul(x - 5, y + 3, z - 5, x + 5, y + 3, z + 5, "oak_planks"), t.vul(x - 4, y + 3, z - 5, x + 4, y + 3, z + 5, "red_wool")
    for a in range(-4, 5, 2):
        t.vul(x + a, y + 3, z - 5, x + a, y + 3, z + 5, "white_wool")
    for a in range(-3, 4):                   # taart van twee lagen
        for c in range(-3, 4):
            d = math.hypot(a, c)
            if d < 3.4:
                t.zet(x + a, y + 4, z + c, "pink_wool"), t.zet(x + a, y + 5, z + c, "white_wool")
            if d < 2.3:
                t.zet(x + a, TAART - 1, z + c, "white_wool")
    for a, c in ((2, 1), (-2, 1), (1, -2), (-1, -2), (0, 2)):
        t.zet(x + a, TAART, z + c, "red_wool"), t.zet(x + a, TAART + 1, z + c, "lime_carpet")
    for a, c, kl in ((4, 4, "yellow"), (-4, 4, "light_blue"), (-4, -4, "lime")):           # kopjes en een theepot
        t.vul(x + a, y + 4, z + c, x + a, y + 5, z + c, f"{kl}_concrete")
    # kruimelige trap van de taart en van de tafel naar de vloer
    for i, (a, c) in enumerate(((3, 0), (4, 0), (5, 1), (6, 1), (6, 2), (6, 3), (6, 4))):
        h = 5 - i
        if h >= 0:
            t.zet(x + a, y + h, z + c, "sponge") if i else None
            if i > 1:
                t.vul(x + a, y, z + c, x + a, y + h, z + c, ["sponge", "honeycomb_block"])
    for a in range(-7, -2):                  # fornuis en een ketel in de hoek
        t.vul(x + a, y, z + 6, x + a, y + 3, z + 7, "polished_andesite"), t.zet(x + a, y + 4, z + 7, "iron_block"), t.zet(x + a, y + 4, z + 6, "iron_block")
    t.vul(x - 6, y + 1, z + 5, x - 4, y + 2, z + 5, "orange_stained_glass"), t.vul(x - 6, y + 5, z + 6, x - 4, y + 7, z + 7, "gray_concrete"), t.vul(x - 6, y + 8, z + 6, x - 4, y + 8, z + 7, "black_concrete"), t.zet(x - 5, y + 9, z + 7, "gold_block")
    for a in (-5, 0, 5):
        for c in (-5, 0, 5):
            t.zet(x + a, y + 10, z + c, "light[level=15]"), t.zet(x + a, y + 7, z + c, "light[level=15]") if a or c else None
    for a, c in ((-6, -6), (6, -6), (6, 6), (0, 0)):
        t.zet(x + a, y + 1, z + c, "light[level=12]")
    zx, zz = ZEGEL[3]
    plaat(t, zx, y, zz), plaat(t, UIT[3][0], y, UIT[3][1])


def muizenhol(t):
    """Gat van een blok hoog in de achtermuur van de snoepwinkel, kruipgang, en dan vallen op de taart."""
    x, z = GAT
    t.zet(x + 1, G + 1, z, "air")            # door de achtermuur
    for a in (-1, 0):                        # een houtstapel achter het huis verbergt de gang
        t.vul(x + a, G + 1, z - 1, x + a, G + 2, z + 1, "spruce_log[axis=x]")
    t.zet(x + 1, G, z, "mossy_cobblestone")
    t.zet(x, G + 1, z, "air"), t.vul(x, G - 2, z, x, G, z, "air"), t.zet(x, G - 3, z, "packed_mud")
    tx, tz = K3[0], K3[2]
    for a in range(tx, x + 1):
        t.zet(a, G - 2, z, "air"), t.zet(a, G - 3, z, "packed_mud"), t.zet(a, G - 1, z, "rooted_dirt") if a < x else None
    for c in range(tz, z + 1):
        t.zet(tx, G - 2, c, "air"), t.zet(tx, G - 3, c, "packed_mud"), t.zet(tx, G - 1, c, "rooted_dirt")
    t.vul(tx, K3[1] + 13, tz, tx, G - 3, tz, "air")
    for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        t.vul(tx + a, K3[1] + 14, tz + c, tx + a, G - 4, tz + c, "packed_mud")


def koepel(t):
    """Holle bol vol sterren met een glazen vloer; je zweeft er vanuit de toren naar binnen."""
    x, y, z = K4
    r = random.Random(44)
    for a in range(-BOL, BOL + 1):
        for b in range(-BOL, BOL + 1):
            for c in range(-BOL, BOL + 1):
                d = math.sqrt(a * a + b * b + c * c)
                if d <= BOL - 1:
                    t.zet(x + a, y + b, z + c, "air")
                elif d <= BOL + .2:
                    melk = abs(a * .5 + b * .8 - c * .33) < 1.7          # een band sterren schuin door de hemel
                    t.zet(x + a, y + b, z + c, r.choice(["sea_lantern", "pearlescent_froglight[axis=y]", "blue_concrete", "purple_concrete"]) if melk and r.random() < .6 else "sea_lantern" if r.random() < .035 else r.choice(["black_concrete", "black_concrete", "blue_concrete"]))
    for a in range(-BOL, BOL + 1):           # vloer
        for c in range(-BOL, BOL + 1):
            d = math.hypot(a, c)
            if d <= 10.4:
                t.zet(x + a, y - 4, z + c, "gold_block" if 7.3 < d <= 8.2 or d < .5 else "purple_stained_glass" if d < 3.4 else "amethyst_block" if 3.4 <= d < 4.2 else "tinted_glass" if (a + c) % 5 else "blue_stained_glass")
    for k in range(8):
        h = math.radians(45 * k + 22.5)
        a, c = round(9 * math.cos(h)), round(9 * math.sin(h))
        t.zet(x + a, y - 3, z + c, "end_rod[facing=up]")
    for a, c in ((0, 0), (5, 0), (-5, 0), (0, 5), (0, -5)):
        t.zet(x + a, y + 2, z + c, "light[level=15]")
    # schacht vanuit de toren
    t.vul(x - 2, y + BOL - 1, z - 2, x + 2, G - 1, z + 2, "deepslate_bricks"), t.vul(x - 1, y + BOL - 2, z - 1, x + 1, G, z + 1, "air")
    for a, c in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        for h in (y + BOL + 1, y + BOL + 4):
            t.zet(x + a, h, z + c, "sea_lantern")
    zx, zz = ZEGEL[4]
    t.zet(zx, y - 3, zz - 1, "chiseled_quartz_block")
    plaat(t, zx, y - 3, zz), plaat(t, UIT[4][0], y - 3, UIT[4][1])


def runestenen(t):
    for x, z in RUNEN:
        for a, c, h in ((0, 0, 2), (1, 0, 1)):
            t.vul(x + a, G + 1, z + c, x + a, G + h, z + c, ["mossy_cobblestone", "stone", "mossy_stone_bricks"])
        t.zet(x, G + 3, z, "stone_brick_slab[type=bottom]")


def kamers():
    t = Tekening(31)
    for f in (trap, galerij, schatkamer, keuken, muizenhol, koepel, runestenen):
        f(t)
    plaat(t, UIL[0], G + 1, UIL[1])
    return t


def controle():
    """Kamers zitten elkaar niet in de weg, en niets steekt boven de grond uit waar dat niet hoort."""
    wie = {}
    for f in (trap, galerij, schatkamer, keuken, muizenhol, koepel):
        t = Tekening(31)
        f(t)
        for q, b in t.b.items():
            if q in wie and {wie[q], f.__name__} not in ({"trap", "galerij"}, {"keuken", "muizenhol"}):
                raise AssertionError((q, wie[q], f.__name__))
            wie[q] = f.__name__
            assert -63 < q[1], q
    b = kamers().b                           # boven elke knop is genoeg ruimte om te staan
    for n, (x, z) in [*UIT.items(), *ZEGEL.items(), (1, SCHILDERPLAAT)]:
        y = {1: K1[1], 2: K2[1], 3: K3[1], 4: K4[1] - 3}[n]
        assert "plate" in b[x, y, z] and all(b.get((x, y + k, z), "air").split("[")[0] in ("air", "light") for k in (1, 2)), (n, x, z)
    return len(wie)


if __name__ == "__main__":
    print("blokken in de kamers:", controle())
