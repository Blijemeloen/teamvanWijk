"""Ontwerp van de twee parkours en de twee bezemracen in de vier hoeken naast het plein."""
import math
import random

import plein
from bouwen import Tekening

G = plein.GROND
HOEKEN = [(1, 1), (-1, -1), (1, -1), (-1, 1)]                      # baan 1 t/m 4: welke hoek (x, z)
MIDDEN = 44
KNOP = 33                                                          # startknop, op de schuine lijn vanaf het plein
RINGSTRAAL = 4
TORENHELFT = 12


def knop(b):
    sx, sz = HOEKEN[b - 1]
    return sx * KNOP, sz * KNOP


def bord(b):
    """Plek van de ranglijst: naast de startknop."""
    sx, sz = HOEKEN[b - 1]
    return sx * (KNOP + 4.5) + .5, G + 4.2, sz * (KNOP - 4.5) + .5


# ── parkour ──────────────────────────────────────────────────
def gat(a, b):
    """Ruimte tussen de randen van twee plateaus; een plateau is (x, y, z, maat) met de kleinste hoek."""
    dx = max(b[0] - (a[0] + a[3]), a[0] - (b[0] + b[3]), 0)
    dz = max(b[2] - (a[2] + a[3]), a[2] - (b[2] + b[3]), 0)
    return math.hypot(dx, dz)


def parkour(b):
    """Plateaus in een spiraal omhoog: (x, y, z, maat, vlag). Elke sprong blijft ruim onder wat een speler kan halen."""
    sx, sz = HOEKEN[b - 1]
    n, om, maat, straal, vlak, op = ((24, 6, 2, 9, 2.3, 1.5), (35, 7, 1, 9, 3.05, 2.3))[b - 1]
    begin = math.atan2(-sz, -sx)
    r = random.Random(b * 7)
    p = [(round(sx * MIDDEN + straal * math.cos(begin)) - 1, G + 1, round(sz * MIDDEN + straal * math.sin(begin)) - 1, 3, True)]
    hoek, y = begin, G + 1
    for i in range(1, n + 1):
        vlag = i % om == 0 or i == n
        m = 3 if vlag else maat
        omhoog = i % 2
        y += omhoog
        beste = None
        for stap in range(20, 75):                                 # zo ver mogelijk, maar binnen de grens
            h = hoek + stap / 100
            for s in (straal, straal - .8, straal + .8):
                x, z = round(sx * MIDDEN + s * math.cos(h) - m / 2), round(sz * MIDDEN + s * math.sin(h) - m / 2)
                q = (x, y, z, m, vlag)
                g = gat(p[-1], q)
                doel = (op if omhoog else vlak) - (.4 * r.random() if b == 2 else 0)
                if 1 <= g <= doel and (beste is None or g > beste[0] + .05):
                    beste = (g, q, h)
        assert beste, (b, i)
        hoek = math.atan2(beste[1][2] + m / 2 - sz * MIDDEN, beste[1][0] + m / 2 - sx * MIDDEN)
        p.append(beste[1])
    for i, a in enumerate(p):                                      # niets hangt vlak boven een ander plateau
        for c in p[i + 1:]:
            if gat(a, c) < 1.5:
                assert abs(a[1] - c[1]) >= 5 or abs(p.index(c) - i) == 1, (a, c)
    return p


def teken_parkour(b):
    sx, sz = HOEKEN[b - 1]
    t = Tekening(60 + b)
    plaats(t, b, 13)
    cx, cz = sx * MIDDEN, sz * MIDDEN
    top = parkour(b)[-1][1]
    if b == 1:                                                     # reusachtig kristal in het midden
        for x, z, h, s in ((0, 0, top - G + 3, 2.6), (3, 1, 9, 1.5), (-2, 3, 7, 1.5), (-1, -3, 11, 1.6), (2, -3, 5, 1.2)):
            for y in range(h):
                f = y / h
                st = s * (1 if f < .7 else (1 - f) / .3) + .2
                for dx in range(-3, 4):
                    for dz in range(-3, 4):
                        if abs(dx) + abs(dz) * .8 <= st:
                            t.zet(cx + x + dx, G + 1 + y, cz + z + dz, ["amethyst_block"] * 6 + ["purple_stained_glass", "magenta_stained_glass", "pearlescent_froglight[axis=y]"])
            t.zet(cx + x, G + 1 + h, cz + z, "amethyst_cluster[facing=up]")
    else:                                                          # zwevende ster en maan boven een sterrenkaart
        for y in range(top - G + 1):
            t.zet(cx, G + 1 + y, cz, "crying_obsidian" if y % 4 else "sea_lantern")
            if y % 4 == 0:
                for dx, dz, f in ((1, 0, "east"), (-1, 0, "west"), (0, 1, "south"), (0, -1, "north")):
                    t.zet(cx + dx, G + 1 + y, cz + dz, f"end_rod[facing={f}]")
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                for dz in (-1, 0, 1):
                    a, c = sorted((abs(dx), abs(dy)))
                    if a + abs(dz) == 0 or a + abs(dz) <= 1 and c <= 2 or a == c and c <= 1 and dz == 0:
                        t.zet(cx + dx, top + 5 + dy, cz + dz, "gold_block" if c == 3 else "ochre_froglight[axis=y]")
    blokken = (["amethyst_block", "calcite", "purpur_block", "smooth_quartz"], ["crying_obsidian", "purple_concrete", "blue_concrete", "gold_block"])[b - 1]
    for i, (x, y, z, m, vlag) in enumerate(parkour(b)):
        blok = "polished_blackstone" if vlag else blokken[i % len(blokken)]
        t.vul(x, y, z, x + m - 1, y, z + m - 1, blok)
        if vlag:
            t.zet(x + 1, y, z + 1, "gold_block" if i else "sea_lantern")
            for a in (0, 2):
                for c in (0, 2):
                    t.zet(x + a, y, z + c, "sea_lantern" if i == len(parkour(b)) - 1 else "amethyst_block")
        elif m == 1:
            t.zet(x, y - 1, z, "end_rod[facing=down]")
    return t


def plaats(t, b, straal):
    """Ronde vloer in de hoek en een pad vanaf het plein."""
    sx, sz = HOEKEN[b - 1]
    vloer = (["calcite", "polished_diorite", "smooth_quartz", "calcite", "amethyst_block"], ["deepslate_tiles"] * 5 + ["crying_obsidian", "polished_deepslate"],
             ["spruce_planks"] * 4 + ["stripped_spruce_log[axis=x]"], ["dark_oak_planks"] * 4 + ["stripped_dark_oak_log[axis=x]"])[b - 1]
    for x in range(MIDDEN - straal, MIDDEN + straal + 1):
        for z in range(MIDDEN - straal, MIDDEN + straal + 1):
            d = math.hypot(x - MIDDEN, z - MIDDEN)
            if d <= straal + .3:
                t.zet(sx * x, G, sz * z, "polished_deepslate" if d > straal - 1 else vloer), t.zet(sx * x, G + 1, sz * z, "air")
    for x in range(17, 40):
        for z in range(17, 40):
            if abs(x - z) <= 2 and math.hypot(x, z) > plein.STRAAL + .4 and math.hypot(x - MIDDEN, z - MIDDEN) > straal + .3:
                t.zet(sx * x, G, sz * z, "polished_deepslate" if abs(x - z) == 2 else ["stone_bricks", "cracked_stone_bricks", "andesite", "polished_andesite"]), t.zet(sx * x, G + 1, sz * z, "air")
    for a, c in ((24, 20), (20, 24), (31, 27), (27, 31)):          # lage lantaarns langs het pad
        if math.hypot(a, c) > plein.STRAAL + 1:
            t.zet(sx * a, G, sz * c, "polished_deepslate"), t.zet(sx * a, G + 1, sz * c, "deepslate_brick_wall"), t.zet(sx * a, G + 2, sz * c, "soul_lantern" if b % 2 else "lantern")
    x, z = knop(b)
    t.zet(x, G, z, "gold_block"), t.zet(x, G + 1, z, "light_weighted_pressure_plate")


# ── bezemracen ───────────────────────────────────────────────
def route(b):
    """Middelpunten van de ringen; de laatste is de finish boven de startplek."""
    if b == 3:                                                     # rondje om alle torens heen
        uit = []
        for k in range(12):
            h = math.radians(-17 + 27 * k)
            s = 74 + (2 if k % 2 else -2)
            uit.append((round(s * math.cos(h)), 90 + [0, 4, 8, 5, 1, 4, 9, 6, 2, 5, 3, 0][k], round(s * math.sin(h))))
        return uit + [(44, 78, -44)]
    # tussen twee torens door is het smal; daar hangt geen ring, wel ervoor en erna
    return [(-20, 78, 20), (0, 92, 15), (20, 79, 20), (44, 87, 44), (59, 91, 27), (61, 92, 0), (59, 93, -27), (43, 92, -43), (20, 80, -20), (0, 92, -15), (-20, 79, -20), (-44, 100, -44), (-60, 96, -26), (-61, 92, 1), (-59, 88, 28), (-44, 78, 44)]


def start_bezem(b):
    """Je begint midden in de ring die ook de finish is."""
    x, y, z = route(b)[-1]
    return x + .5, y + .5, z + .5


def richting(b, k):
    r = [start_bezem(b)] + [(x + .5, y + .5, z + .5) for x, y, z in route(b)]
    a, c = r[k], r[min(k + 2, len(r) - 1)]
    d = [c[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    return [v / n for v in d]


def teken_bezem(b):
    sx, sz = HOEKEN[b - 1]
    t = Tekening(70 + b)
    plaats(t, b, 9)
    ring = (["amethyst_block", "crying_obsidian"], "pearlescent_froglight[axis=y]") if b == 3 else (["waxed_copper_block", "waxed_cut_copper"], "ochre_froglight[axis=y]")
    for k, (cx, cy, cz) in enumerate(route(b)):
        laatste = k == len(route(b)) - 1
        n = richting(b, k)
        for dx in range(-6, 7):
            for dy in range(-6, 7):
                for dz in range(-6, 7):
                    ax = dx * n[0] + dy * n[1] + dz * n[2]
                    rad = math.sqrt(max(0, dx * dx + dy * dy + dz * dz - ax * ax))
                    if math.hypot(rad - RINGSTRAAL, ax) <= .72:
                        h = math.degrees(math.atan2(dy, math.hypot(dx, dz) * (1 if dx * n[2] - dz * n[0] > 0 else -1))) % 45
                        t.zet(cx + dx, cy + dy, cz + dz, ring[1] if h < 13 else "gold_block" if laatste else ring[0])
    o = lambda x, y, z, blok: t.zet(sx * (MIDDEN + x), G + y, sz * (MIDDEN + z), blok)
    hout = "spruce" if b == 3 else "dark_oak"
    for x in range(-2, 3):                                         # opstapje
        for z in range(-2, 3):
            if abs(x) + abs(z) < 4:
                o(x - 2, 1, z - 2, f"{hout}_planks" if abs(x) + abs(z) < 3 else f"{hout}_slab[type=bottom]")
    for x, z in ((6, -2), (-2, 6), (6, 2), (2, 6)):                # rek met bezems en hooi
        for y in (1, 2, 3):
            o(x, y, z, f"{hout}_fence")
        o(x, 4, z, "lantern")
    for x, z, h in ((5, 5, 2), (6, 4, 1), (4, 6, 1), (7, 0, 1), (0, 7, 1)):
        for y in range(h):
            o(x, 1 + y, z, "hay_block[axis=y]")
    for a in (-1, 0, 1):
        o(6, 3, a, f"{hout}_slab[type=top]"), o(a, 3, 6, f"{hout}_slab[type=top]")
    return t


def kap():
    """Haalt de bomen weg die tot en met versie 3 op de plek van de banen stonden."""
    t = Tekening()
    for q in plein.boomblokken(hoeken=True) - plein.boomblokken():
        t.b[q] = "air"
    return t


def controle():
    """Ringen en routes mogen nergens tegen een toren, boom of elkaar komen."""
    bomen = plein.boomblokken()
    toren = lambda x, y, z, ruim=0: any(abs(x - a) <= TORENHELFT + ruim and abs(z - c) <= TORENHELFT + ruim for a, c, _ in plein.TORENS)
    poort = lambda x, y, z: math.hypot(x, z) < 11 and y < 88 and abs(z) < 3
    alle = {}
    for b in (1, 2, 3, 4):
        t = teken_parkour(b) if b < 3 else teken_bezem(b)
        for q, blok in t.b.items():
            if q[1] <= G:
                continue
            assert q not in alle or blok == "air", (b, q, blok, alle[q])
            assert blok == "air" or not (q in bomen or toren(*q) or poort(*q)), (b, q, blok)
            assert max(abs(q[0]), abs(q[2])) < 94
            alle[q] = (b, blok)
    for b in (3, 4):
        r = [start_bezem(b)] + [(x + .5, y + .5, z + .5) for x, y, z in route(b)]
        for a, c in zip(r, r[1:]):
            n = int(math.dist(a, c) * 2)
            for i in range(n + 1):
                q = [a[k] + (c[k] - a[k]) * i / n for k in range(3)]
                assert not toren(q[0] - .5, 0, q[2] - .5, 1.5), ("route door toren", b, a, c, q)
                for dx in (-1, 0, 1):
                    for dy in (0, 1, 2):
                        for dz in (-1, 0, 1):
                            v = (math.floor(q[0]) + dx, math.floor(q[1]) + dy, math.floor(q[2]) + dz)
                            assert v not in bomen and not poort(*v), ("route door boom of poort", b, v)
    for b in (1, 2):                                               # niets in de weg tussen twee plateaus
        p = parkour(b)
        for a, c in zip(p, p[1:]):
            van, naar = (a[0] + a[3] / 2, a[2] + a[3] / 2), (c[0] + c[3] / 2, c[2] + c[3] / 2)
            for i in range(21):
                x, z = (van[k] + (naar[k] - van[k]) * i / 20 for k in (0, 1))
                for dx in (-.3, .3):
                    for dz in (-.3, .3):
                        for y in range(max(a[1], c[1]) + 1, max(a[1], c[1]) + 4):
                            q = (math.floor(x + dx), y, math.floor(z + dz))
                            assert alle.get(q, (0, "air"))[1] == "air", ("sprong geblokkeerd", b, a, c, q, alle[q])
    return alle


if __name__ == "__main__":
    controle()
    for b in (1, 2):
        p = parkour(b)
        vlak = [gat(a, c) for a, c in zip(p, p[1:]) if a[1] == c[1]]
        op = [gat(a, c) for a, c in zip(p, p[1:]) if a[1] < c[1]]
        print(f"parkour {b}: {len(p) - 1} sprongen, tot {p[-1][1] - p[0][1]} hoog, grootste gat vlak {max(vlak):.2f} en omhoog {max(op):.2f}")
    for b in (3, 4):
        r = [start_bezem(b)] + route(b)
        print(f"race {b}: {len(r) - 1} ringen, {sum(math.dist(a, c) for a, c in zip(r, r[1:])):.0f} blokken")
