"""Ontwerp van een toren: muren, etages en het tovenaarsdak.

Oorsprong: het midden van de toren, op de hoogte van het vloerblok van de etage.
De ingang ligt aan de zuidkant (z = +10). Andere kanten ontstaan door draaien.
"""
import math

from bouwen import Tekening

HOOG = 9            # hoogte van een etage, inclusief vloer
DAK_HOOG = 27
STEEN = ["stone_bricks"] * 7 + ["andesite", "cracked_stone_bricks", "mossy_stone_bricks"]
VLOER = ["polished_andesite"] * 3 + ["stone_bricks"]


def raam(t, as_, midden, vlak, onder, boven, kleur, accent):
    """Spitsboograam van 3 breed met glas-in-lood in een diepe lijst."""
    for d in range(-2, 3):
        for y in range(onder - 1, boven + 2):
            x, z = (midden + d, vlak) if as_ == "x" else (vlak, midden + d)
            top = boven - abs(d)
            if abs(d) <= 1 and onder <= y <= top:
                mid = (onder + top) // 2
                ruit = accent if (d == 0 and abs(y - mid) <= 1) or (abs(d) == 1 and y == mid) else kleur
                t.zet(x, y, z, f"{ruit}_stained_glass_pane")
            elif abs(d) <= 2 and y <= boven + 1 - max(0, abs(d) - 1):
                t.zet(x, y, z, "polished_deepslate" if y >= onder else "chiseled_stone_bricks")


def etage(nr, kleur, accent, met_band=True):
    """Muren, vloer en licht van etage nr (1 = kelder). Zonder machines."""
    t = Tekening(nr * 7)
    t.vul(-9, 0, -9, 9, 0, 9, VLOER)
    for i in range(-3, 4):
        for p in ((i, -3), (i, 3), (-3, i), (3, i)):
            t.zet(p[0], 0, p[1], "polished_deepslate")
    for p in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        t.zet(p[0], 0, p[1], "chiseled_deepslate")
    # muren
    for y in range(0, HOOG):
        for i in range(-10, 11):
            for x, z in ((i, -10), (i, 10), (-10, i), (10, i)):
                hoek = abs(x) >= 9 and abs(z) >= 9
                if hoek:
                    blok = "polished_deepslate" if y in (0, HOOG - 1) else "deepslate_bricks"
                elif y == 0:
                    blok = "polished_deepslate"
                elif nr == 1 and y <= 4:
                    blok = ["cobblestone", "stone_bricks", "mossy_cobblestone", "andesite"]
                elif abs(i) == 3 or abs(i) == 7:
                    blok = "polished_andesite"
                else:
                    blok = STEEN
                t.zet(x, y, z, blok)
    onder, boven = (6, 7) if nr == 1 else (3, 7)
    for m in (-5, 0, 5):
        for vlak in (-10, 10):
            if not (nr == 1 and vlak == 10 and m == 0):
                raam(t, "x", m, vlak, onder, boven, kleur, accent)
            raam(t, "z", m, vlak, onder, boven, kleur, accent)
    # balken met lantaarns
    for z in (-5, 0, 5):
        t.vul(-9, HOOG - 1, z, 9, HOOG - 1, z, "stripped_dark_oak_log[axis=x]")
    for x in (-3, 3):
        for z in (-5, 5):
            t.zet(x, HOOG - 2, z, "iron_chain[axis=y]")
            t.zet(x, HOOG - 3, z, "lantern[hanging=true]")
    for x, z in ((-9, -9), (9, -9), (-9, 9), (9, 9)):
        t.vul(x, 1, z, x, 6, z, "polished_deepslate")
        t.zet(x, 7, z, "shroomlight")
        t.zet(x, 8, z, "polished_deepslate")
    # onzichtbaar licht, zodat de etage helder en gezellig is
    for x in range(-9, 10, 3):
        for z in range(-9, 10, 3):
            for y in (4, 7):
                if (x, y, z) not in t.b and not (nr == 1 and abs(x) <= 3 and z >= 6):
                    t.zet(x, y, z, "light[level=15]")
    if met_band:
        band(t)
    if nr == 1:
        trap(t, kleur)
    else:
        for z in range(-2, 9):
            t.zet(0, 1, z, f"{kleur}_carpet")
        rand(t)
    return t


def rand(t):
    """Uitstekende rand rondom, op vloerhoogte."""
    for i in range(-11, 12):
        for x, z in ((i, -11), (i, 11), (-11, i), (11, i)):
            kant = ("south" if z == -11 else "north") if abs(z) == 11 else ("east" if x == -11 else "west")
            t.zet(x, 0, z, f"deepslate_brick_stairs[facing={kant},half=top]")


def band(t):
    """Lopende band in U-vorm: links naar achteren, achterlangs, rechts terug."""
    for z in range(-7, 9):
        for x, kant in ((-7, "south"), (7, "north")):
            t.zet(x, 1, z, f"magenta_glazed_terracotta[facing={kant}]")
            for dx in (-1, 1):
                t.zet(x + dx, 1, z, "polished_blackstone_slab[type=top]")
    for x in range(-6, 7):
        t.zet(x, 1, -7, "magenta_glazed_terracotta[facing=west]")
        for dz in (-1, 1):
            t.zet(x, 1, -7 + dz, "polished_blackstone_slab[type=top]")
    for x in (-8, 8):
        for z in (-8, ):
            t.zet(x, 1, z, "polished_blackstone_slab[type=top]")
    t.zet(-7, 1, -8, "polished_blackstone_slab[type=top]")
    t.zet(7, 1, -8, "polished_blackstone_slab[type=top]")
    t.zet(-7, 1, -7, "magenta_glazed_terracotta[facing=west]")
    t.zet(7, 1, -7, "magenta_glazed_terracotta[facing=north]")
    for x in (-7, 7):
        t.zet(x, 1, 8, "polished_blackstone_slab[type=top]")


def trap(t, kleur):
    """Ingang met deurboog en de trap omlaag de kelder in. Maaiveld is y = 4."""
    t.vul(-1, 4, 10, 1, 4, 10, "polished_deepslate")
    t.vul(-1, 5, 10, 1, 7, 10, "air")
    t.zet(-1, 7, 10, "deepslate_brick_stairs[facing=west,half=top]")
    t.zet(1, 7, 10, "deepslate_brick_stairs[facing=east,half=top]")
    for y in range(4, 9):
        for x in (-2, 2):
            t.zet(x, y, 10, "polished_deepslate" if y != 8 else "chiseled_deepslate")
    t.vul(-1, 8, 10, 1, 8, 10, "polished_deepslate")
    for i in range(4):                       # treden op z = 9, 8, 7, 6
        y, z = 4 - i, 9 - i
        t.vul(-1, 0, z, 1, y - 1, z, "stone_bricks") if y > 0 else None
        for x in (-1, 0, 1):
            t.zet(x, y, z, "stone_brick_stairs[facing=south]" if x else "deepslate_brick_stairs[facing=south]")
        for x in (-2, 2):
            t.vul(x, 1, z, x, y, z, "stone_bricks")
            t.zet(x, y + 1, z, "stone_brick_wall")
    for x in (-2, 2):
        t.zet(x, 1, 5, "chiseled_stone_bricks")
        t.zet(x, 2, 5, "lantern")
    for z in range(-2, 6):
        t.zet(0, 1, z, f"{kleur}_carpet")


def dak(kleur, accent, dak_blok=None):
    """Kantelen, hoektorentjes en een hoge, licht gebogen tovenaarshoed. y = 0 ligt op de bovenste muur."""
    t = Tekening(99)
    t.vul(-10, 0, -10, 10, 0, 10, "polished_deepslate")
    t.vul(-9, 0, -9, 9, 0, 9, "deepslate_tiles")
    rand(t)
    for i in range(-11, 12):                 # kantelen
        for x, z in ((i, -11), (i, 11), (-11, i), (11, i)):
            t.zet(x, 1, z, "stone_bricks")
            if (i + 11) % 4 < 2 or abs(i) >= 10:
                t.zet(x, 2, z, "stone_brick_slab[type=bottom]" if abs(i) < 10 else "stone_bricks")
    for x in (-10, 10):                      # hoektorentjes
        for z in (-10, 10):
            t.vul(x - 1, 1, z - 1, x + 1, 4, z + 1, "deepslate_bricks")
            for d in (-1, 1):
                for y in (3, ):
                    t.zet(x + d, y, z, f"{accent}_stained_glass")
                    t.zet(x, y, z + d, f"{accent}_stained_glass")
            t.zet(x, 3, z, "sea_lantern")
            t.vul(x - 1, 5, z - 1, x + 1, 5, z + 1, f"{kleur}_concrete")
            t.vul(x - 1, 6, z, x + 1, 6, z, f"{kleur}_concrete")
            t.vul(x, 6, z - 1, x, 6, z + 1, f"{kleur}_concrete")
            t.vul(x, 7, z, x, 8, z, f"{kleur}_concrete")
            t.zet(x, 9, z, "end_rod[facing=up]")
    top = DAK_HOOG - 3
    for y in range(1, top + 1):              # de hoed
        f = (y - 1) / (top - 1)
        straal = 9.6 * (1 - f) ** 1.18 + 0.5
        bx, bz = (4.5 * max(0, f - 0.45) ** 1.5 / 0.4, 2.2 * max(0, f - 0.5) ** 1.5 / 0.35)
        for x in range(-11, 16):
            for z in range(-11, 16):
                d = math.hypot(x - bx, z - bz)
                if d > straal or (d < straal - 2.2 and y < top - 6):
                    continue
                if y in (3, 4):
                    blok = "gold_block" if y == 3 and (x + z) % 4 == 0 else "deepslate_tiles"
                else:
                    blok = [f"{kleur}_concrete"] * 5 + [f"{kleur}_wool"] * 3
                    if d > straal - 1 and t.r.random() < 0.02:
                        blok = "sea_lantern"
                t.zet(x, y, z, blok)
    for k in range(4):                       # dakraampjes
        v = Tekening()
        v.vul(-1, 1, 8, 1, 4, 9, "deepslate_bricks")
        v.vul(0, 2, 9, 0, 3, 9, f"{accent}_stained_glass")
        v.vul(0, 2, 8, 0, 3, 8, "shroomlight")
        v.vul(-1, 5, 7, 1, 5, 9, f"{kleur}_concrete")
        v.vul(0, 6, 7, 0, 6, 9, f"{kleur}_concrete")
        t.plak(v, k)
    f = 1.0
    bx, bz = round(4.5 * 0.55 ** 1.5 / 0.4), round(2.2 * 0.5 ** 1.5 / 0.35)
    t.zet(bx, top + 1, bz, "gold_block")
    t.zet(bx, top + 2, bz, "sea_lantern")
    t.zet(bx, top + 3, bz, "end_rod[facing=up]")
    return t
