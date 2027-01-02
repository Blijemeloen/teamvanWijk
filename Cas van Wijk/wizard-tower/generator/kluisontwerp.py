"""De Diepe Kluis onder het plein: het spoor, de grotten waar het doorheen loopt en de grote zaal met acht kluizen.

Alles ligt in de dichte steen onder het plein, dus er is geen nieuwe wereld voor nodig. Het spoor is een lijst van stukjes:
F = rechtuit, D = omlaag, U = omhoog, L = linksaf. De kar rijdt precies over dat spoor, harder als het omlaag gaat.
"""
import math
import random

import numpy as np

from bouwen import Tekening

BEGIN = (0, 40, 30)                          # eerste stuk rails; je rijdt naar het noorden
ROUTE = "F10 D14 F26 L F6 D10 F6 L F8 U4 F2 D16 F30 L F6 D12 F34 L F6 D14 F16 D8 F12 L F13"
RICHT = {"north": (0, -1), "west": (-1, 0), "south": (0, 1), "east": (1, 0)}
LINKS = {"north": "west", "west": "south", "south": "east", "east": "north"}
TERUG = {"north": "south", "south": "north", "west": "east", "east": "west"}
# de zaal: gang van oost naar west met aan elke kant vier kluizen
ZY = -31                                     # vloer van de zaal; je loopt op ZY + 1
GANG = (-38, -23, 18, -11)                   # x1, z1, x2, z2 van de gang
KLUIZEN = [(11, -1), (-3, -1), (-17, -1), (-31, -1), (11, 1), (-3, 1), (-17, 1), (-31, 1)]                 # (midden x, kant): -1 = noord, 1 = zuid
DIEP, HALF_B, HOOG = 12, 5, 9                # binnenmaat van een kluis
AANKOMST = (15.5, ZY + 1, -16.5)
KNOP_TERUG = [(16, -13), (-36, -17)]
STANDEN = 16
POORT, KNOP_IN = (0, 26), (0, 23)            # de ingang op het plein


def spoor():
    """Lijst van (x, y, z, vorm, richting, soort) per stukje rails."""
    (x, y, z), d, uit = BEGIN, "north", []
    for stuk in ROUTE.split():
        wat, n = stuk[0], int(stuk[1:] or 1)
        for _ in range(n):
            dx, dz = RICHT[d]
            if wat == "L":
                nieuw = LINKS[d]
                hoek = {TERUG[d], nieuw}
                uit.append((x, y, z, f"{'north' if 'north' in hoek else 'south'}_{'west' if 'west' in hoek else 'east'}", d, "L"))
                d = nieuw
                x, z = x + RICHT[d][0], z + RICHT[d][1]
            elif wat == "D":
                y -= 1
                uit.append((x, y, z, f"ascending_{TERUG[d]}", d, "D"))
                x, z = x + dx, z + dz
            elif wat == "U":
                uit.append((x, y, z, f"ascending_{d}", d, "U"))
                x, y, z = x + dx, y + 1, z + dz
            else:
                uit.append((x, y, z, "north_south" if dz else "east_west", d, "F"))
                x, z = x + dx, z + dz
    return uit


SPOOR = spoor()


def rit():
    """Elke tik een punt: (x, y, z, kijkrichting, helling). De kar versnelt op de hellingen en remt aan het eind."""
    ruw = np.array([(x + .5, y + (.5 if s in "DU" else 0) + .07, z + .5) for x, y, z, _, _, s in SPOOR])
    lang = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(ruw, axis=0), axis=1))))
    fijn = np.arange(0, lang[-1], .1)
    p = np.stack([np.interp(fijn, lang, ruw[:, k]) for k in range(3)], 1)
    klok = lambda s: np.exp(-.5 * (np.arange(-40, 41) / s) ** 2) / np.exp(-.5 * (np.arange(-40, 41) / s) ** 2).sum()
    glad = np.stack([np.convolve(np.pad(p[:, k], 40, "edge"), klok(6 if k == 1 else 13), "valid") for k in range(3)], 1)
    uit, plek, v, eind = [], 0.0, .05, fijn[-1]
    while plek < eind - .3:
        i = int(plek * 10)
        a, b = glad[max(0, i - 8)], glad[min(len(glad) - 1, i + 8)]
        dx, dy, dz = b - a
        vlak = math.hypot(dx, dz)
        uit.append((*glad[i], -math.degrees(math.atan2(dx, dz)), -math.degrees(math.atan2(dy, vlak))))
        helling = dy / max(1e-6, math.sqrt(vlak * vlak + dy * dy))
        v = min(.9, max(.4 if plek > 7 else .05, v - .02 * helling - .009 * (v - .42) + (.011 if plek < 9 else 0)))
        over = eind - plek
        if over < 14:
            v = min(v, .12 + .05 * over)
        plek += v
    return uit


def ruis(x, y, z, f):
    return .5 * math.sin(.31 * x + f) * math.cos(.27 * z - f) + .3 * math.sin(.43 * y + .21 * x + 2 * f) + .2 * math.sin(.71 * z + .53 * y + f)


def grot(t, midden, straal, wand, vloer, f, zaad):
    """Holt een ruimte uit en schildert de rand. Geeft de lege vakken terug."""
    r, (cx, cy, cz), (rx, ry, rz) = random.Random(zaad), midden, straal
    leeg = {(x, y, z) for x in range(cx - rx - 3, cx + rx + 4) for y in range(cy - ry - 3, cy + ry + 4) for z in range(cz - rz - 3, cz + rz + 4)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 < 1 + .28 * ruis(x, y, z, f)}
    for x, y, z in sorted(leeg):
        t.zet(x, y, z, "air")
    for x, y, z in sorted(leeg):
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + a, y + b, z + c)
            if q not in leeg and q not in t.b:
                t.zet(*q, r.choices(*(vloer if b == -1 else wand))[0])
    return leeg


def kristal(t, leeg, r, x, y, z, richting, lang, dik):
    """Grote schuine punt van amethist met licht erin."""
    n = np.array(richting, float) / np.linalg.norm(richting)
    for s in range(int(lang * 2)):
        c, d = np.array((x, y, z)) + n * s / 2, dik * (1 - s / 2 / lang) + .25
        for a in range(-2, 3):
            for b in range(-2, 3):
                for e in range(-2, 3):
                    q = tuple(int(round(v)) for v in c + (a, b, e))
                    w = np.array(q) - c
                    af = np.linalg.norm(w - n * w.dot(n))
                    if af <= d and abs(w.dot(n)) < 1 and q in leeg:
                        t.zet(*q, "sea_lantern" if af < .5 and dik > 1.2 and s % 3 == 0 else "amethyst_block" if r.random() < .55 else "purple_stained_glass" if r.random() < .6 else "magenta_stained_glass")


def paddenstoel(t, leeg, x, y, z, hoog, straal, hoed, r):
    for h in range(hoog):
        if (x, y + h, z) in leeg:
            t.zet(x, y + h, z, "mushroom_stem")
    for a in range(-straal, straal + 1):
        for b in range(-straal, straal + 1):
            d = math.hypot(a, b)
            if d <= straal + .3:
                h = hoog + round(straal * .55 * (1 - (d / (straal + .3)) ** 2))
                for q in range(h if d > 1 else hoog, h + 1):
                    if (x + a, y + q, z + b) in leeg:
                        t.zet(x + a, y + q, z + b, hoed if r.random() < .86 else "shroomlight")
                if d < straal - .5 and (x + a, y + h - 1, z + b) in leeg and r.random() < .35:
                    t.zet(x + a, y + h - 1, z + b, "shroomlight")


def nummer(deel):
    """Het eerste stukje rails van onderdeel nummer zoveel van de route."""
    n = 0
    for stuk in ROUTE.split()[:deel]:
        n += int(stuk[1:] or 1)
    return n


def grotten(t):
    r = random.Random(12)
    mid = lambda deel: SPOOR[(nummer(deel) + nummer(deel + 1)) // 2][:3]
    # 1. de kristalgrot
    x, y, z = mid(2)
    leeg = grot(t, (x, y + 1, z), (15, 11, 14), (["deepslate", "smooth_basalt", "calcite", "amethyst_block", "tuff"], [5, 4, 2, 2, 2]), (["smooth_basalt", "deepslate", "amethyst_block"], [4, 4, 2]), 1.3, 1)
    for q in leeg:
        if q[1] <= y - 7:
            t.zet(*q, "water")
    for _ in range(34):
        h, op = r.uniform(0, math.tau), r.choice((-1, -1, 1))
        px, pz = x + 11.5 * math.cos(h) * r.uniform(.55, 1), z + 11 * math.sin(h) * r.uniform(.55, 1)
        if abs(px - x) < 4:
            px = x + math.copysign(r.uniform(6, 10), px - x)
        kristal(t, leeg, r, px, y + 1 - op * -8 if op < 0 else y + 10, pz, ((x - px) * .05 + r.uniform(-.4, .4), -op, (z - pz) * .05 + r.uniform(-.4, .4)), r.uniform(4, 9) if op < 0 else r.uniform(3, 6), r.uniform(.7, 1.7))
    # 2. de lavagrot
    x, y, z = mid(12)
    leeg = grot(t, (x, y + 1, z), (17, 12, 16), (["blackstone", "basalt", "smooth_basalt", "magma_block", "gilded_blackstone"], [6, 3, 3, 1, .5]), (["magma_block", "blackstone"], [1, 2]), 2.1, 2)
    for q in leeg:
        if q[1] <= y - 7:
            t.zet(*q, "lava")
    for _ in range(26):                      # basaltzuilen in het meer en hangend aan het dak
        h = r.uniform(0, math.tau)
        px, pz, top = round(x + 12 * math.cos(h) * r.uniform(.5, 1)), round(z + 12 * math.sin(h) * r.uniform(.4, 1)), r.randint(2, 6)
        if abs(px - x) < 4:
            continue
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            for q in range(y - 12, y - 8 + top + r.randint(-1, 1)):
                if (px + a, q, pz + b) in leeg:
                    t.zet(px + a, q, pz + b, "polished_basalt" if r.random() < .7 else "basalt")
    for px, pz in ((x + 10, z - 7), (x - 11, z + 4), (x + 9, z + 8), (x - 8, z - 9)):                         # lavavallen
        for q in range(y - 8, y + 13):
            for a in (0, 1):
                if (px + a, q, pz) in leeg:
                    t.zet(px + a, q, pz, "lava")
    # 3. de paddenstoelengrot
    x, y, z = mid(16)
    leeg = grot(t, (x, y + 1, z), (20, 11, 13), (["stone", "moss_block", "mossy_cobblestone", "tuff", "deepslate"], [4, 4, 3, 2, 3]), (["moss_block", "mycelium", "rooted_dirt"], [4, 4, 1]), .6, 3)
    bodem = lambda px, pz: next((q + 1 for q in range(y + 2, y - 15, -1) if (px, q, pz) not in leeg), None)
    for _ in range(30):
        px, pz = round(x + r.uniform(-17, 17)), round(z + r.choice((-1, 1)) * r.uniform(4.5, 11))
        b = bodem(px, pz)
        if b and b < y - 1:
            paddenstoel(t, leeg, px, b, pz, r.randint(4, 10), r.randint(2, 3), r.choice(("red_mushroom_block", "warped_wart_block", "warped_wart_block", "brown_mushroom_block")), r)
    for _ in range(90):
        px, pz = round(x + r.uniform(-18, 18)), round(z + r.uniform(-11, 11))
        b = bodem(px, pz)
        if b and t.b.get((px, b, pz)) == "air":
            t.zet(px, b, pz, r.choice(("moss_carpet", "warped_fungus" if False else "fern", "short_grass", "red_mushroom", "brown_mushroom")))
    for px, q, pz in sorted(leeg):           # lichtgevende slierten aan het dak
        if (px, q + 1, pz) not in leeg and q > y + 4 and r.random() < .09:
            for h in range(r.randint(1, 4)):
                if (px, q - h, pz) in leeg and t.b[px, q - h, pz] == "air":
                    t.zet(px, q - h, pz, "cave_vines_plant[berries=true]")
    # 4. de waterval
    x, y, z = mid(20)
    leeg = grot(t, (x, y + 3, z), (10, 9, 9), (["deepslate", "prismarine", "dark_prismarine", "tuff", "stone"], [5, 3, 2, 2, 3]), (["dark_prismarine", "deepslate"], [1, 2]), 4.2, 4)
    for q in leeg:
        if q[1] <= y - 4:
            t.zet(*q, "water")
        elif q[2] == z and abs(q[0] - x) <= 5:
            t.zet(*q, "water")
        elif abs(q[0] - x) in (4, 7) and q[1] == y + 1 and abs(q[2] - z) in (3, 6):
            t.zet(*q, "light[level=14]")
    t.zet(x, y + 11, z + 2, "sea_lantern"), t.zet(x, y + 11, z - 2, "sea_lantern")


WAND, GEWICHT = (["stone", "andesite", "cobblestone", "coal_ore"], ["deepslate", "tuff", "cobbled_deepslate", "raw_gold_block"], ["blackstone", "deepslate", "smooth_basalt", "gilded_blackstone"]), [6, 4, 3, .35]


def tunnel(t):
    """De gang om het spoor, met balken, lantaarns en de rails zelf."""
    r, vast, kaal_ = random.Random(5), dict(t.b), {}
    n_hal = len(SPOOR) - 13
    bed = lambda i: "polished_blackstone_bricks" if nummer(11) <= i < nummer(13) else "warped_planks" if nummer(15) <= i < nummer(18) else "crimson_planks"
    for i, (x, y, z, vorm, d, s) in enumerate(SPOOR):
        for a in range(-2, 3):
            for b in range(-2, 3):
                for h in range(0, 5 if s == "F" else 6):
                    if vast.get((x + a, y + h, z + b), "steen") not in ("air", "water", "lava"):
                        t.zet(x + a, y + h, z + b, "air")
    for i, (x, y, z, vorm, d, s) in enumerate(SPOOR):
        in_grot = all((x + a, y + 2, z + b) in vast for a in (-3, 3) for b in (-3, 3))
        dx, dz = RICHT[d]
        dwars = [(x + k * dz, z + k * dx) for k in (-1, 0, 1)]
        for px, pz in dwars:                 # het bed van planken, onder de rails
            if t.b.get((px, y - 1, pz), "air") in ("air", "water", "lava") or (px, pz) == (x, z) or not in_grot:
                t.zet(px, y - 1, pz, bed(i))
        if in_grot and i % 5 == 0 and i < n_hal:                # schragen tot op de bodem
            for px, pz in (dwars[0], dwars[2]):
                for q in range(y - 2, y - 22, -1):
                    if t.b.get((px, q, pz), "steen") not in ("air", "water", "lava"):
                        break
                    t.zet(px, q, pz, "polished_basalt" if bed(i) == "polished_blackstone_bricks" else "warped_stem" if bed(i) == "warped_planks" else "crimson_stem")
            for px, pz in (dwars[0], dwars[2]):
                t.zet(px, y, pz, "soul_lantern" if bed(i) == "warped_planks" else "lantern")
        if not in_grot and s == "F" and i % 6 == 3 and i < n_hal:          # houten stut
            for k in (-2, 2):
                for h in range(4):
                    t.zet(x + k * dz, y + h, z + k * dx, f"stripped_crimson_stem")
            for k in range(-2, 3):
                t.zet(x + k * dz, y + 4, z + k * dx, "crimson_planks")
            for k in (-1, 1):
                t.zet(x + k * dz, y + 3, z + k * dx, "lantern[hanging=true]")
        elif not in_grot and i % 6 == 0 and i < n_hal:
            t.zet(x, y + 3, z, "light[level=13]")
        if not in_grot and i < n_hal:        # ruwe wanden van allerlei steen, donkerder naarmate je dieper komt
            for a in range(-3, 4):
                for b in range(-3, 4):
                    for h in range(-1, 7):
                        q = (x + a, y + h, z + b)
                        if max(abs(a), abs(b)) == 3 or h in (-1, 5, 6) or h == 4 and s == "F":
                            if q not in t.b and q not in kaal_:
                                kaal_[q] = r.choices(WAND[(y < 20) + (y < 0)], GEWICHT)[0]
        if s in "DU" and i % 4 == 0:
            t.zet(x, y + 4, z, "light[level=14]")
        for a in (-3, 3):                    # af en toe glimt er erts in de wand
            q = (x + a * dz, y + r.randint(0, 3), z + a * dx)
            if q not in t.b and r.random() < .3:
                t.zet(*q, r.choice(["gold_ore", "raw_gold_block", "emerald_ore", "diamond_ore", "amethyst_block"]))
    for q, b in kaal_.items():
        t.b.setdefault(q, b)
    for x, y, z, vorm, d, s in SPOOR:
        t.zet(x, y, z, f"rail[shape={vorm}" + (",waterlogged=true]" if vast.get((x, y, z)) == "water" else "]"))
    # het station
    x, y, z = BEGIN
    for a in range(-4, 5):
        for c in range(-7, 4):
            for h in range(-1, 7):
                rand = abs(a) == 4 or c == 3 or h in (-1, 6)
                if rand and not (h >= 0 and h < 5 and abs(a) < 3 and c == -7):
                    t.zet(x + a, y + h, z + c, "polished_blackstone_bricks" if (a + c + h) % 5 else "gilded_blackstone")
                elif abs(a) > 1 or h > 0 and h < 6:
                    t.zet(x + a, y + h, z + c, "air")
            if abs(a) in (2, 3) and c < 3:
                t.zet(x + a, y, z + c, "polished_blackstone_slab[type=bottom]" if abs(a) == 2 else "polished_blackstone")
    for c in (-5, -1):
        t.zet(x - 3, y + 1, z + c, "lantern"), t.zet(x + 3, y + 1, z + c, "lantern"), t.zet(x, y + 5, z + c, "lantern[hanging=true]")
    for a, c, blok in ((3, 1, "chest[facing=west]"), (3, 2, "barrel"), (-3, 1, "barrel"), (-3, 2, "chest[facing=east]"), (3, -3, "barrel")):
        t.zet(x + a, y + 1, z + c, blok)
    for c in range(-1, 3):                   # achter de kar ligt ook nog rails
        t.zet(x, y - 1, z + c, "crimson_planks"), t.zet(x, y, z + c, "rail[shape=north_south]")


def zaal(t):
    from eco import S
    x1, z1, x2, z2 = GANG
    g, top = ZY + 1, ZY + 15
    for x in range(x1 - 1, x2 + 13):         # de gang met een tongewelf; oostelijk loopt hij door tot het perron
        for z in range(z1 - 1, z2 + 2):
            dicht = z in (z1 - 1, z2 + 1) or x in (x1 - 1, x2 + 12)
            dak = top - round(.16 * (z - (z1 + z2) / 2) ** 2 * .75)
            for y in range(ZY, top + 2):
                if y == ZY:
                    b = "gold_block" if z in (z1 + 3, z2 - 3) else "polished_blackstone" if (x + z) % 2 else "polished_diorite"
                elif dicht and y <= dak + 1:
                    b = "polished_blackstone_bricks" if (x * 7 + y * 3 + z) % 13 else "gilded_blackstone"
                elif y > dak:
                    if y > dak + 1:
                        continue
                    b = "gilded_blackstone" if x % 7 == 4 else "polished_blackstone_bricks"
                else:
                    b = "air"
                t.zet(x, y, z, b)
    for x in range(x1 + 0, x2 + 1, 14):      # zuilen tussen de kluizen
        for z in (z1, z2):
            for y in range(g, ZY + 11):
                t.zet(x, y, z, "gold_block" if y in (g, ZY + 10) else "quartz_pillar")
            t.zet(x, ZY + 7, z + (1 if z == z1 else -1), "gold_block"), t.zet(x, ZY + 6, z + (1 if z == z1 else -1), "lantern[hanging=true]")
    for x in range(x1 + 7, x2 + 8, 14):      # kroonluchters
        z = (z1 + z2) // 2
        for y in range(ZY + 11, top + 1):
            t.zet(x, y, z, "iron_chain")
        for a in range(-2, 3):
            for c in range(-2, 3):
                if abs(a) + abs(c) in (2, 3) and max(abs(a), abs(c)) == 2 or (a, c) == (0, 0):
                    t.zet(x + a, ZY + 10, z + c, "gold_block")
                    if (a, c) != (0, 0):
                        t.zet(x + a, ZY + 11, z + c, "candle[candles=3,lit=true]")
                elif abs(a) + abs(c) == 1:
                    t.zet(x + a, ZY + 10, z + c, "gold_block")
        t.zet(x, ZY + 8, z, "light[level=15]")
    for x in range(x1 + 3, x2 + 12, 7):
        for z in (z1 + 2, z2 - 2):
            t.zet(x, ZY + 4, z, "light[level=13]")
    for nr, (cx, kant) in enumerate(KLUIZEN):
        kleur = S["torens"][nr]["blok"]
        for x in range(cx - HALF_B - 1, cx + HALF_B + 2):
            for d in range(0, DIEP + 2):
                z = (z1 - 1 - d) if kant < 0 else (z2 + 1 + d)
                for y in range(ZY, ZY + HOOG + 2):
                    in_deur = d == 0 and abs(x - cx) <= 2 and 1 <= y - ZY <= 5
                    if in_deur:
                        t.zet(x, y, z, "barrier")
                    elif d == 0:
                        if max(abs(x - cx), abs(y - ZY - 3)) == 3 and y > ZY:
                            t.zet(x, y, z, f"{kleur}_concrete" if (x - cx) % 3 or (y - ZY) % 3 else "gold_block")
                    elif abs(x - cx) == HALF_B + 1 or d == DIEP + 1 or y in (ZY, ZY + HOOG + 1):
                        t.zet(x, y, z, "gold_block" if y == ZY and (abs(x - cx) == HALF_B or d in (1, DIEP)) else "polished_deepslate" if y == ZY else "deepslate_tiles" if (x + y * 3 + d) % 7 else "chiseled_deepslate")
                    else:
                        t.zet(x, y, z, "light[level=15]" if y == ZY + HOOG and abs(x - cx) in (0, 4) and d in (3, 8) else "air")
    # het perron waar de kar stopt, een hek van goud en de knoppen naar boven
    for x, z in KNOP_TERUG:
        t.zet(x, ZY, z, "gold_block"), t.zet(x, g, z, "light_weighted_pressure_plate")
    beeld(t, x1 + 4, (z1 + z2) // 2)


def beeld(t, cx, cz):
    """Een stenen wachter aan het eind van de gang: hij houdt een grote diamant vast."""
    x0, g = cx - 3, ZY + 1
    for z in range(cz - 3, cz + 4):
        if z != cz or True:
            t.zet(x0, g, z, "polished_blackstone"), t.zet(x0 - 1, g, z, "polished_blackstone")
    for z in (cz - 2, cz - 1, cz + 1, cz + 2):
        t.vul(x0 - 1, g + 1, z, x0, g + 3, z, "deepslate_bricks")
    t.vul(x0 - 1, g + 4, cz - 3, x0, g + 7, cz + 3, "deepslate_bricks"), t.vul(x0 - 1, g + 8, cz - 1, x0, g + 10, cz + 1, "polished_deepslate")
    for z in (cz - 1, cz + 1):
        t.zet(x0, g + 9, z, "redstone_lamp[lit=true]")
    t.zet(x0, g + 11, cz, "gold_block"), t.zet(x0 - 1, g + 11, cz - 1, "gold_block"), t.zet(x0 - 1, g + 11, cz + 1, "gold_block"), t.vul(x0 - 1, g + 4, cz, x0, g + 4, cz, "gold_block")
    for z in (cz - 3, cz + 3):
        t.zet(x0 + 1, g + 5, z, "deepslate_bricks")
    t.vul(x0 + 1, g + 5, cz - 2, x0 + 1, g + 5, cz + 2, "deepslate_brick_slab[type=top]"), t.zet(x0 + 1, g + 6, cz, "diamond_block")


def berg(stand, kant):
    """De stapel goud bij stand 1 t/m 15, rond het midden van de deur (x = 0, diepte langs z). kant = -1 of 1."""
    t, r = Tekening(40 + stand), random.Random(900)
    f = stand / (STANDEN - 1)
    hoog, straal = .5 + 7.3 * f ** 1.25, 1.1 + 8.6 * f ** .8
    for x in range(-HALF_B, HALF_B + 1):
        for d in range(3, DIEP + 1):
            bult = r.uniform(-.5, .5) * (1 + f)
            ver = math.hypot(x * 1.05, d - DIEP + 1.5 - .9 * f) / straal
            h = hoog * (1 - ver ** 1.35) + bult if ver < 1 else 0
            h = min(h, HOOG - 1.4, 1.5 * (d - 2))
            dobbel = [r.random() for _ in range(HOOG + 1)]
            n = int(h + .45) if h > 0 else 0
            for y in range(n):
                juweel = dobbel[y] < .012 + .075 * max(0, f - .25)
                t.zet(x, y, kant * d, r.choice(["diamond_block", "emerald_block", "redstone_block", "amethyst_block", "lapis_block"]) if juweel and y >= n - 2 else "raw_gold_block" if dobbel[y] > .8 else "gold_block")
            if (h > 0 or ver < 1.25) and n < HOOG - 1 and dobbel[-1] < .5:
                t.zet(x, n, kant * d, "light_weighted_pressure_plate")
    for x, d, vanaf in ((-4, 4, 3), (4, 5, 6), (-3, 3, 9), (4, 3, 12)):
        if stand >= vanaf:                   # kisten langs de kant
            t.zet(x, 0, kant * d, f"chest[facing={'east' if x < 0 else 'west'}]"), t.zet(x, 1, kant * d, "air")
    return t


def poort():
    """De ingang op het plein: een stenen boog met een stukje rails dat het donker in loopt."""
    import plein
    t, (px, pz), g = Tekening(8), POORT, plein.GROND
    for x in range(-3, 4):
        for z in (pz, pz + 1):
            t.zet(px + x, g, z, "polished_blackstone_bricks")
            for h in range(1, 7):
                binnen = abs(x) <= 1 and h <= 3 or x == 0 and h == 4
                b = "air" if binnen and z == pz else "black_concrete" if binnen else "polished_blackstone_bricks"
                if h == 6 and abs(x) > 1 or h == 5 and abs(x) > 2:
                    continue
                if z == pz and not binnen and (abs(x) == 2 and h <= 3 or abs(x) <= 1 and h == 4 or x == 0 and h == 5):
                    b = "gilded_blackstone"
                t.zet(px + x, g + h, z, b)
    t.zet(px, g + 7, pz, "gold_block"), t.zet(px - 3, g + 5, pz, "lantern"), t.zet(px + 3, g + 5, pz, "lantern")
    for z in (pz - 1, pz):
        t.zet(px, g + 1, z, "rail[shape=north_south]"), t.zet(px, g, z, "crimson_planks")
    t.zet(*[KNOP_IN[0], g, KNOP_IN[1]], "gold_block"), t.zet(KNOP_IN[0], g + 1, KNOP_IN[1], "light_weighted_pressure_plate")
    return t


def alles():
    t = Tekening(3)
    grotten(t), tunnel(t), zaal(t)
    x, y, z = SPOOR[-1][:3]                  # de rails loopt door de zaal heen tot het stootblok
    for a, b, c, vorm, d, _ in SPOOR[-24:-13]:                     # de poort in de wand van de zaal
        for k in (-1, 0, 1):
            t.vul(a + k * abs(RICHT[d][1]), b, c + k * abs(RICHT[d][0]), a + k * abs(RICHT[d][1]), b + 3, c + k * abs(RICHT[d][0]), "air")
    for a, b, c, vorm, _, _ in SPOOR[-24:]:
        t.zet(a, b, c, f"rail[shape={vorm}]"), t.zet(a, b - 1, c, "crimson_planks")
    t.zet(x - 1, y, z, "chiseled_polished_blackstone")
    return t


def controle():
    import plein
    import baanontwerp as B
    import spelontwerp as D
    import kaart
    t = alles()
    xs, ys, zs = zip(*t.b)
    assert min(xs) >= -63 and max(xs) <= 62 and min(zs) >= -44 and max(zs) <= 62 and min(ys) > -60 and max(ys) < 52, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
    plekken = [q[:3] for q in SPOOR]
    for i, a in enumerate(plekken):          # het spoor komt nergens te dicht bij zichzelf
        for b in plekken[i + 14:]:
            assert max(abs(a[0] - b[0]), abs(a[2] - b[2])) > 5 or abs(a[1] - b[1]) > 8, (a, b)
    punten = rit()
    for x, y, z, _, _ in punten:             # de kar en zijn passagier raken niets
        for h in (.5, 1, 1.8):
            b = t.b.get((math.floor(x), math.floor(y + h), math.floor(z)), "steen")
            assert b.split("[")[0] in ("air", "rail", "water", "light"), (x, y, z, h, b)
    bezet = {q for q in plein.plein().b if q[1] > plein.GROND} | {q for q, (_, b) in B.controle().items() if b != "air"} | {q for q in D.speelpoort().b if q[1] > plein.GROND}
    assert not {q for q in poort().b if q[1] > plein.GROND} & bezet
    return len(t.b), len(punten) / 20, len(SPOOR)


if __name__ == "__main__":
    print("blokken, seconden rijden, stukjes rails:", controle())
    p = rit()
    print("aankomst", p[-1], "snelst", max(math.dist(a[:3], b[:3]) for a, b in zip(p, p[1:])))
