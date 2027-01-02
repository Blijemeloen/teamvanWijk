"""Ontwerp van de duelarena (zwevend in de Leegte), het balkon voor het publiek en de Speelpoort op het plein."""
import math
import random

import plein
from bouwen import Tekening
from leegte import rots

ARENA = (0, 256)                             # midden van de duelring in de Leegte
Y = 90                                       # bovenste blok van de vloer; je loopt op 91
STRAAL = 19
PLEK = [(14 * math.cos(math.radians(22.5 + 45 * k)), 14 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]      # hier begin je
GATEN = (0, 90, 180, 270)                    # in deze richtingen zit een gat in de rand
BALKON = (0, 31)                             # midden van het balkon, gezien vanaf het midden van de arena
BALKON_Y = Y + 7
KNOP_MEE, KNOP_WEG = (-2, 32), (2, 32)       # knoppen op het balkon
POORT = (-24, 0)                             # de Speelpoort op het plein
KNOP_DOOLHOF, KNOP_DUEL, KNOP_DRAAK, KNOP_REUS = (-21, -6), (-21, -2), (-21, 2), (-21, 6)


def vloer(x, z, a, r):
    """Grote ster met acht punten in een donkere ring."""
    h = math.degrees(math.atan2(z, x))
    punt = abs((h + 22.5) % 45 - 22.5) / 22.5                       # 0 = midden van een punt, 1 = ertussen
    lang = abs((h + 45) % 90 - 45) < 22.5
    ver = (15.5 if lang else 11.5) * (1 - punt) + 4.6 * punt
    if a < 2.2:
        return "amethyst_block"
    if a < 3.2:
        return "gold_block"
    if a < ver - 1.1:
        return "purpur_block" if (x * z > 0) == (abs(x) > abs(z)) else "polished_blackstone_bricks"
    if a < ver:
        return "waxed_cut_copper"
    if 15.8 < a <= 17:
        return ["polished_deepslate"] * 4 + ["crying_obsidian"]
    return ["deepslate_tiles"] * 6 + ["cracked_deepslate_tiles"]


def arena():
    """Om (0, 0) getekend; hoogtes zijn echt."""
    t = Tekening(41)
    r = random.Random(41)
    rots(t, 0, Y, 0, STRAAL + 1, 17, r, lambda x, z, d, r: "end_stone", ["end_stone", "end_stone", "obsidian", "crying_obsidian"])
    for x in range(-STRAAL - 2, STRAAL + 3):
        for z in range(-STRAAL - 2, STRAAL + 3):
            a = math.hypot(x, z)
            if a <= STRAAL + .4:
                t.zet(x, Y, z, vloer(x, z, a, r))
                if (x, Y - 1, z) not in t.b:
                    t.zet(x, Y - 1, z, "obsidian")
                h = math.degrees(math.atan2(z, x))
                gat = min(abs((h - g + 180) % 360 - 180) for g in GATEN)
                if a > STRAAL - .6 and gat > 7:                    # rand: lage muur met kantelen
                    t.zet(x, Y + 1, z, "polished_blackstone_bricks"), t.zet(x, Y + 2, z, "polished_blackstone_brick_wall" if (x + z) % 3 else "polished_blackstone_bricks")
                    if (x + z) % 9 == 0:
                        t.zet(x, Y + 3, z, "soul_lantern[hanging=false]")
    for (x, y, z), blok in list(t.b.items()):
        if y > Y and math.hypot(x, z) > STRAAL + .4 and blok == "end_stone":
            del t.b[x, y, z]
    for px, pz in PLEK:                      # beginplekken
        t.zet(round(px), Y, round(pz), "pearlescent_froglight[axis=y]")
    for k in range(8):                       # zuilen om achter te schuilen, om en om hoog en gebroken
        h = math.radians(45 * k)
        x, z = round(9.5 * math.cos(h)), round(9.5 * math.sin(h))
        hoog = (5, 3)[k % 2]
        for dx in (0, 1):
            for dz in (0, 1):
                a, b = x + dx - (x > 0), z + dz - (z > 0)
                for y in range(hoog - (r.random() < .5 and k % 2)):
                    t.zet(a, Y + 1 + y, b, "chiseled_polished_blackstone" if y == 0 else ["polished_blackstone_bricks"] * 4 + ["cracked_polished_blackstone_bricks"])
                if k % 2 == 0:
                    t.zet(a, Y + hoog + 1, b, "amethyst_block" if (dx + dz) % 2 else "pearlescent_froglight[axis=y]")
        if k % 2 == 0:
            t.zet(x - (x > 0), Y + hoog + 2, z - (z > 0), "amethyst_cluster[facing=up]")
    for k in range(4):                       # lage muurtjes in het midden
        h = math.radians(45 + 90 * k)
        for d in (-1, 0, 1):
            x, z = round(5.5 * math.cos(h) - d * math.sin(h) * 1.1), round(5.5 * math.sin(h) + d * math.cos(h) * 1.1)
            t.zet(x, Y + 1, z, "purpur_block" if d else "chiseled_polished_blackstone"), t.zet(x, Y + 2, z, "purpur_slab[type=bottom]" if d else "end_rod[facing=up]")
    for k in range(8):                       # grote kristallen die om de arena zweven
        h = math.radians(45 * k + 22.5)
        x, z, y = round(27 * math.cos(h)), round(27 * math.sin(h)), Y + 3 + 4 * (k % 2) + (2 if k in (2, 5) else 0)
        if k in (1, 2):                      # daar is het balkon
            x, z = round(x * 1.12), round(z * .95)
        kleur = ["purple", "light_blue", "magenta", "blue"][k % 4]
        for dy in range(-4, 5):
            b = 1.6 - abs(dy) * .36
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if abs(dx) + abs(dz) <= b:
                        t.zet(x + dx, y + dy, z + dz, "sea_lantern" if dx == dz == 0 and abs(dy) < 3 else f"{kleur}_stained_glass")
    for x in range(-18, 19, 6):              # onzichtbaar licht, zodat je elkaar goed ziet
        for z in range(-18, 19, 6):
            if math.hypot(x, z) < 19 and (x, Y + 4, z) not in t.b:
                t.zet(x, Y + 4, z, "light[level=13]")
    balkon(t, r)
    return t


def balkon(t, r):
    bx, bz = BALKON
    rots(t, bx, BALKON_Y, bz, 7, 8, r, lambda x, z, d, r: "end_stone", ["end_stone", "obsidian"])
    for x in range(-8, 9):
        for z in range(-4, 7):
            if math.hypot(x / 1.15, z - 1) < 6.6:
                t.zet(bx + x, BALKON_Y, bz + z, "purpur_block" if (x + z) % 2 else "polished_blackstone_bricks")
                if math.hypot(x / 1.15, z - 1) > 5.6:              # reling van glas: je kijkt en schiet er niet doorheen
                    for y in (1, 2):
                        t.zet(bx + x, BALKON_Y + y, bz + z, "purple_stained_glass" if y == 1 else "light_blue_stained_glass")
    for (x, z), blok in ((KNOP_MEE, "gold_block"), (KNOP_WEG, "gold_block")):
        t.zet(x, BALKON_Y, z, blok), t.zet(x, BALKON_Y + 1, z, "light_weighted_pressure_plate")
    for x in (-5, 5):
        t.zet(bx + x, BALKON_Y + 1, bz + 3, "polished_blackstone_brick_wall"), t.zet(bx + x, BALKON_Y + 2, bz + 3, "pearlescent_froglight[axis=y]")
    for x in range(-3, 4):                   # banken
        t.zet(bx + x, BALKON_Y + 1, bz - 2, "purpur_stairs[facing=south]") if x else None


def speelpoort():
    """Stenen muur met vier bogen, elk met een eigen knop: doolhof, duel, draak en reus. Echte plek in de gewone wereld."""
    t = Tekening(42)
    px, pz = POORT
    g = plein.GROND
    for z in (-5, 5):                        # hier stonden twee lantaarnpalen van het plein
        t.vul(px, g + 1, pz + z - 1, px + 2, g + 9, pz + z + 1, "air")
    for z in range(-8, 9):
        t.zet(px - 1, g, pz + z, "polished_blackstone_bricks"), t.zet(px, g, pz + z, "polished_blackstone_bricks")
    for z in range(-8, 9, 4):                # vijf pilaren
        t.vul(px - 1, g + 1, pz + z, px - 1, g + 4, pz + z, ["polished_blackstone_bricks", "polished_blackstone_bricks", "cracked_polished_blackstone_bricks"])
        t.zet(px - 1, g + 1, pz + z, "chiseled_polished_blackstone"), t.zet(px - 1, g + 5, pz + z, "amethyst_block"), t.zet(px - 1, g + 6, pz + z, "amethyst_cluster[facing=up]")
        t.zet(px, g + 3, pz + z, "soul_wall_torch[facing=east]")
    for z0, glas in ((-8, "green"), (-4, "red"), (0, "orange"), (4, "purple")):
        for z in (1, 2, 3):
            t.vul(px - 1, g + 1, pz + z0 + z, px - 1, g + 3, pz + z0 + z, f"{glas}_stained_glass")
            t.zet(px - 1, g + 4, pz + z0 + z, "polished_blackstone_brick_slab[type=top]" if z == 2 else f"polished_blackstone_brick_stairs[facing={'north' if z == 1 else 'south'},half=top]")
            t.zet(px - 1, g + 5, pz + z0 + z, "polished_blackstone_brick_slab[type=bottom]")
    for x, z in (KNOP_DUEL, KNOP_DRAAK, KNOP_DOOLHOF, KNOP_REUS):
        t.zet(x, g, z, "gold_block"), t.zet(x, g + 1, z, "light_weighted_pressure_plate")
    return t


def controle():
    """De Speelpoort mag geen bezembaan, lantaarn of plantenbak raken."""
    import balspel
    import baanontwerp as B
    leeg = {q for q, b in speelpoort().b.items() if b == "air"}
    poort = {q for q, b in speelpoort().b.items() if q[1] > plein.GROND} - leeg
    bezet = {q for q, b in plein.plein().b.items() if q[1] > plein.GROND and q not in leeg} | {q for q, (_, b) in B.controle().items() if b != "air"}
    assert not poort & bezet, sorted(poort & bezet)[:5]
    for x, y, z in balspel.baan()[0]:
        assert min(math.dist((x, y, z), q) for q in poort) > 4
    a = arena().b
    for px, pz in PLEK:
        assert all((math.floor(px + dx), Y + dy, math.floor(pz + dz)) not in a for dx in (-.3, .8) for dz in (-.3, .8) for dy in (1, 2)), ("beginplek niet vrij", px, pz)
    return len(a), len(poort)


if __name__ == "__main__":
    print(controle())
