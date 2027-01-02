"""Ontwerp van de Toversteeg: een winkelstraatje achter de paarse en de blauwe toren, met zes winkels en een sterrentoren.

De straat loopt van zuid (z = -54) naar noord (z = -86). Je komt er door het smalle gat tussen toren 1 en 2.
Een huis is getekend met de voorkant op z = 0, naar +z; x = -4..4, achterkant z = -8.
"""
import math
import random

import plein
from bouwen import Tekening, draai_xz

G = plein.GROND
GEVEL = 5                                    # de voorgevels staan op x = -5 en x = 5
HUIZEN = {"stok": (-1, -61), "boek": (-1, -71), "snoep": (-1, -81), "hoed": (1, -61), "gewaad": (1, -71), "bezem": (1, -81)}       # kant en midden (z)
TOREN = (0, -92)                             # de sterrentoren aan het eind
TUIN = (19, -66)                             # verborgen tuintje achter de oostkant
GEBIED = (-17, -98, 25, -54)                 # hier gaan de bomen weg (x1, z1, x2, z2)
NOK = {0: 18, 1: 15, 2: 13, 3: 11, 4: 10, 5: 9}                                                    # hoogte van het dak per afstand tot de nok: hol, als een heksenhoed

STIJL = {
    "stok": {"zaad": 1, "hout": "dark_oak", "steen": ["mossy_cobblestone", "cobblestone", "cobblestone", "stone"], "vlak": ["mud_bricks", "packed_mud"], "dak": ("warped_planks", "warped_stairs"), "glas": "yellow", "bloem": ["fern", "brown_mushroom", "red_mushroom"]},
    "boek": {"zaad": 2, "hout": "spruce", "steen": ["bricks"], "vlak": ["white_terracotta", "calcite"], "dak": ("dark_prismarine", "dark_prismarine_stairs"), "glas": "orange", "bloem": ["cornflower", "blue_orchid", "allium"]},
    "snoep": {"zaad": 3, "hout": "cherry", "steen": ["white_terracotta", "pink_terracotta"], "vlak": ["smooth_quartz", "pink_wool"], "dak": ("red_nether_bricks", "red_nether_brick_stairs"), "glas": "pink", "bloem": ["pink_tulip", "lily_of_the_valley"]},
    "hoed": {"zaad": 4, "hout": "dark_oak", "steen": ["polished_deepslate", "deepslate_bricks"], "vlak": ["purple_terracotta", "purple_terracotta", "magenta_terracotta"], "dak": ("purpur_block", "purpur_stairs"), "glas": "magenta", "bloem": ["allium", "azure_bluet"]},
    "gewaad": {"zaad": 5, "hout": "birch", "steen": ["stone_bricks", "stone_bricks", "cracked_stone_bricks"], "vlak": ["light_blue_terracotta", "cyan_terracotta"], "dak": ("deepslate_tiles", "deepslate_tile_stairs"), "glas": "light_blue", "bloem": ["white_tulip", "oxeye_daisy"]},
    "bezem": {"zaad": 6, "hout": "spruce", "steen": ["tuff_bricks", "tuff_bricks", "polished_tuff"], "vlak": ["yellow_terracotta", "smooth_sandstone"], "dak": ("waxed_oxidized_cut_copper", "waxed_oxidized_cut_copper_stairs"), "glas": "green", "bloem": ["dandelion", "orange_tulip"]},
}


def huis(naam):
    s = STIJL[naam]
    t, r = Tekening(s["zaad"]), random.Random(s["zaad"])
    balk = lambda as_: f"{s['hout']}_log[axis={as_}]"
    kaal = lambda as_: f"stripped_{s['hout']}_log[axis={as_}]"
    plank, trap, luik = f"{s['hout']}_planks", f"{s['hout']}_stairs", f"{s['hout']}_trapdoor"
    ruit = f"{s['glas']}_stained_glass_pane"
    # binnen alles leeg, dan vloer en muren
    t.vul(-4, 1, -8, 4, 15, 0, "air")
    t.vul(-4, 0, -8, 4, 0, 0, plank)
    for x in range(-4, 5):
        for z in (0, -8):
            t.vul(x, 1, z, x, 4, z, s["steen"])
    for z in range(-7, 0):
        for x in (-4, 4):
            t.vul(x, 1, z, x, 4, z, s["steen"])
    for x in (-4, 4):
        for z in (0, -8):
            t.vul(x, 1, z, x, 4, z, balk("y"))
    # ingang rechts, etalage links
    t.vul(1, 1, 0, 2, 3, 0, "air"), t.vul(0, 1, 0, 0, 4, 0, kaal("y")), t.vul(3, 1, 0, 3, 4, 0, kaal("y"))
    t.zet(1, 3, 0, f"{trap}[facing=west,half=top]"), t.zet(2, 3, 0, f"{trap}[facing=east,half=top]")
    t.vul(1, 4, 0, 2, 4, 0, plank)
    t.vul(-3, 1, 0, -1, 1, 0, plank), t.vul(-3, 2, 0, -1, 3, 0, f"{ruit}[east=true,west=true]"), t.vul(-3, 4, 0, -1, 4, 0, kaal("x"))
    for x in (-3, -2, -1):                   # bloembak onder de etalage
        t.zet(x, 1, 1, "moss_block"), t.zet(x, 2, 1, s["bloem"])
    t.zet(-4, 1, 1, f"{luik}[facing=west,half=bottom,open=true]"), t.zet(0, 1, 1, f"{luik}[facing=east,half=bottom,open=true]")
    # eerste verdieping steekt een blok uit over de straat
    t.vul(-3, 5, -7, 3, 5, 0, plank), t.vul(-4, 5, 1, 4, 5, 1, balk("x"))
    for z in range(-8, 1):
        t.zet(-4, 5, z, balk("z")), t.zet(4, 5, z, balk("z"))
    for x in (-4, 0, 4):
        t.zet(x, 5, 2, kaal("z"))
    for x in (-4, 4):                        # schoren onder de uitbouw
        t.zet(x, 4, 1, f"{trap}[facing=north,half=top]")
    for x in range(-4, 5):
        t.vul(x, 6, 1, x, 8, 1, s["vlak"]), t.vul(x, 5, -8, x, 8, -8, s["vlak"])
    for z in range(-7, 1):
        for x in (-4, 4):
            t.vul(x, 6, z, x, 8, z, s["vlak"])
    for x in (-4, 0, 4):
        t.vul(x, 6, 1, x, 8, 1, balk("y"))
    for x in (-4, 4):
        t.vul(x, 6, -8, x, 8, -8, balk("y")), t.vul(x, 6, -4, x, 8, -4, balk("y"))
    t.vul(-4, 9, 1, 4, 9, 1, balk("x")), t.vul(-4, 9, -8, 4, 9, -8, balk("x"))
    for z in range(-7, 1):
        t.zet(-4, 9, z, balk("z")), t.zet(4, 9, z, balk("z"))
    for x in (-2, 2):                        # ramen met luiken en een bloembak
        t.vul(x, 7, 1, x, 8, 1, f"{ruit}[east=true,west=true]")
        for d in (-1, 1):
            t.vul(x + d, 7, 2, x + d, 8, 2, f"{luik}[facing=south,half=bottom,open=true]")
        t.zet(x, 6, 2, "flowering_azalea_leaves[persistent=true]")
    # puntgevel
    for d in range(0, 5):
        for x in {-d, d}:
            for z in (1, -8):
                t.vul(x, 10, z, x, NOK[d] - 1, z, s["vlak"]) if NOK[d] - 1 >= 10 else None
    for z in (1, -8):
        t.vul(0, 10, z, 0, 16, z, balk("y"))
    t.zet(0, 12, 1, f"{ruit}[east=true,west=true]"), t.zet(0, 11, 1, kaal("x")), t.zet(-1, 11, 1, kaal("x")), t.zet(1, 11, 1, kaal("x"))
    # dak
    vol, schuin = s["dak"]
    for z in range(-9, 3):
        rand = z in (-9, 2)
        v, c = (plank, trap) if rand else (vol, schuin)
        for d, top in NOK.items():
            onder = NOK[d + 1] + 1 if d < 5 else top
            for x in {-d, d}:
                for y in range(onder if d else top - 2, top + 1):
                    t.zet(x, y, z, v)
                if d:
                    t.zet(x, top, z, f"{c}[facing={'east' if x < 0 else 'west'}]")
                    if rand and onder > NOK.get(d + 1, 9):
                        t.zet(x, onder - 1, z, f"{c}[facing={'west' if x < 0 else 'east'},half=top]") if d < 5 else None
        t.zet(0, NOK[0], z, f"{s['hout']}_slab[type=bottom]" if not rand else f"{s['hout']}_fence")
        t.zet(0, NOK[0] - 1, z, v)
    # scheve schoorsteen
    kant = 1 if s["zaad"] % 2 else -1
    x, z = 3 * kant, -5 - s["zaad"] % 2
    for y in range(9, 19):
        t.zet(x + (kant if y > 14 else 0), y, z, ["bricks", "bricks", "mud_bricks"])
    t.zet(x + kant, 19, z, "campfire[lit=true,signal_fire=false]")
    for dx, dz, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
        t.zet(x + kant + dx, 19, z + dz, "brick_slab[type=bottom]")
    binnen(t, naam, s, r)
    return t


def binnen(t, naam, s, r):
    """Toonbank dwars achterin, met de winkelier erachter; je stapt ervoor op de knop."""
    kaal, plank = f"stripped_{s['hout']}_log", f"{s['hout']}_planks"
    for x in range(-3, 4):
        if x != 3:
            t.zet(x, 1, -5, kaal + "[axis=x]" if x in (-3, 2) else plank)
    t.zet(1, 0, -3, "gold_block"), t.zet(1, 1, -3, "light_weighted_pressure_plate")
    for z in (-2, -6):
        t.zet(0, 4, z, "lantern[hanging=true]")
    t.zet(-3, 4, -4, "lantern[hanging=true]")
    t.zet(2, 3, -2, "light[level=15]"), t.zet(-1, 3, -2, "light[level=15]"), t.zet(0, 3, -6, "light[level=15]"), t.zet(-3, 3, -6, "light[level=15]")
    tapijt = {"stok": "green", "boek": "blue", "snoep": "pink", "hoed": "purple", "gewaad": "light_blue", "bezem": "orange"}[naam]
    for z in (-1, -2, -3):
        for x in (1, 2):
            if (x, z) != (1, -3):
                t.zet(x, 1, z, f"{tapijt}_carpet")
    lamp, tegel = {"stok": ("verdant_froglight", "chiseled_deepslate"), "boek": ("sea_lantern", "chiseled_stone_bricks"), "snoep": ("pearlescent_froglight", "chiseled_quartz_block"), "hoed": ("pearlescent_froglight", "chiseled_deepslate"),
                   "gewaad": ("sea_lantern", "chiseled_stone_bricks"), "bezem": ("shroomlight", "chiseled_polished_blackstone")}[naam]
    for x in (-4, 4):                        # magische lampen in de zijmuren; links in de boekwinkel zit de geheime kast
        if (naam, x) != ("boek", -4):
            for z in (-2, -5):
                t.vul(x, 1, z, x, 4, z, tegel), t.zet(x, 3, z, lamp)
    achter = lambda x, y, blok: t.zet(x, y, -7, blok)
    if naam == "boek":
        for x in (-3, -2, 1, 2, 3):
            for y in (1, 2, 3, 4):
                achter(x, y, ["bookshelf"] * 4 + ["chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]"])
        for z in (-1, -2, -3):
            for y in (1, 2, 3):
                t.zet(-3, y, z, ["bookshelf"] * 3 + ["chiseled_bookshelf[facing=east,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]"])
        t.zet(-2, 2, -5, "blue_candle[candles=3,lit=true]"), t.zet(2, 2, -5, "lectern[facing=south,has_book=true]")
    elif naam == "stok":                     # smalle doosjes tot het plafond, en links een knop voor de stralen
        t.zet(-1, 0, -3, "gold_block"), t.zet(-1, 1, -3, "light_weighted_pressure_plate")
        for x in range(-3, 4):
            for y in (1, 2, 3, 4):
                achter(x, y, ["chiseled_bookshelf[facing=south]", "stripped_spruce_wood[axis=x]", "stripped_dark_oak_wood[axis=x]", "stripped_mangrove_wood[axis=x]", "stripped_warped_hyphae[axis=x]"])
        for z in (-1, -2):
            t.vul(-3, 1, z, -3, 3, z, ["chiseled_bookshelf[facing=east]", "stripped_spruce_wood[axis=z]", "stripped_mangrove_wood[axis=z]", "stripped_warped_hyphae[axis=z]"])
        t.zet(-2, 2, -5, "green_candle[candles=2,lit=true]"), t.zet(2, 2, -5, "amethyst_cluster[facing=up]")
    elif naam == "snoep":                    # potten vol kleur
        kl = ["pink", "yellow", "lime", "light_blue", "orange", "magenta"]
        for x in range(-3, 4):
            achter(x, 1, plank), achter(x, 2, f"{r.choice(kl)}_stained_glass"), achter(x, 3, f"{s['hout']}_slab[type=top]"), achter(x, 4, f"{r.choice(kl)}_stained_glass")
        t.zet(-2, 2, -5, "cake"), t.zet(2, 2, -5, "pink_candle[candles=3,lit=true]"), t.zet(-3, 1, -1, "honey_block"), t.zet(-3, 1, -2, "melon"), t.zet(-3, 2, -1, "cake")
        t.zet(-3, 1, -7, "air"), t.zet(-3, 2, -7, "pink_stained_glass")
    elif naam == "hoed":
        for x in range(-3, 4):
            achter(x, 1, "purple_wool" if x % 2 else "magenta_wool"), achter(x, 3, f"{s['hout']}_slab[type=top]")
        for z in (-1, -2, -3):
            t.zet(-3, 1, z, f"{s['hout']}_fence")
        t.zet(2, 2, -5, "magenta_candle[candles=2,lit=true]")
    elif naam == "gewaad":
        for x, k in zip(range(-3, 4), ("red", "orange", "yellow", "lime", "light_blue", "blue", "purple")):
            achter(x, 1, f"{k}_wool"), achter(x, 2, f"{k}_wool"), achter(x, 3, f"{s['hout']}_slab[type=top]")
        t.zet(-3, 1, -2, "white_wool"), t.zet(-3, 2, -2, "light_blue_carpet"), t.zet(2, 2, -5, "light_blue_candle[candles=2,lit=true]")
    else:
        for x in range(-3, 4):
            achter(x, 1, "hay_block[axis=y]" if x % 3 else "stripped_spruce_log[axis=y]"), achter(x, 4, f"{kaal}[axis=x]")
        t.zet(-3, 1, -1, "hay_block[axis=x]"), t.zet(-3, 1, -2, "hay_block[axis=z]"), t.zet(-3, 2, -1, "hay_block[axis=y]"), t.zet(2, 2, -5, "yellow_candle[candles=2,lit=true]")


def sterrentoren():
    """Ronde toren met koperen koepel en een grote maan als klok. Binnen zit de trap naar het verborgen observatorium."""
    t, r = Tekening(9), random.Random(9)
    hoog = 19
    for y in range(0, hoog + 1):
        s = 5.3 if y < 3 else 4.6
        for x in range(-6, 7):
            for z in range(-6, 7):
                d = math.hypot(x, z)
                if d <= s:
                    muur = d > s - 1.05
                    t.zet(x, y, z, (["deepslate_bricks"] * 4 + ["cracked_deepslate_bricks", "deepslate_tiles"]) if muur else "polished_blackstone" if y == 0 else "air")
        if y in (3, 10, 17):
            for x in range(-6, 7):
                for z in range(-6, 7):
                    if 4.4 < math.hypot(x, z) <= 5.5:
                        t.zet(x, y, z, "polished_blackstone_bricks")
    for k in range(8):                       # smalle ramen
        h = math.radians(22.5 + 45 * k)
        x, z = round(4.1 * math.cos(h)), round(4.1 * math.sin(h))
        t.vul(x, 12, z, x, 14, z, "purple_stained_glass")
    for y in range(0, 7):                    # koepel
        s = math.sqrt(max(0, 5.8 ** 2 - (y * .95) ** 2))
        for x in range(-6, 7):
            for z in range(-6, 7):
                d = math.hypot(x, z)
                if s - 1.3 < d <= s:
                    t.zet(x, hoog + 1 + y, z, "gold_block" if (round(math.degrees(math.atan2(z, x))) % 45) < 9 else ["waxed_oxidized_cut_copper", "waxed_oxidized_copper"])
    for y in range(3):
        t.zet(0, hoog + 7 + y, 0, ["gold_block", "lightning_rod[facing=up]", "air"][y])
    for y in (4, 5, 6, 7, 8, 9, 10):         # de maanklok boven de deur
        for x in range(-3, 4):
            d = math.hypot(x, y - 7)
            if d <= 3.3:
                t.zet(x, y, 5, "gold_block" if d > 2.5 else "ochre_froglight[axis=z]" if math.hypot(x - 1.3, y - 7.8) > 2.2 else "blue_concrete")
    for x in (-2, 2):                        # portaal
        t.vul(x, 1, 5, x, 4, 5, "polished_blackstone_bricks"), t.zet(x, 4, 6, "soul_lantern[hanging=false]"), t.zet(x, 3, 6, "polished_blackstone_brick_slab[type=top]")
    t.vul(-1, 4, 5, 1, 4, 5, "chiseled_polished_blackstone")
    t.vul(-1, 1, 5, 1, 3, 5, "air"), t.vul(-1, 1, 4, 1, 3, 4, DEUR), t.vul(-1, 0, 5, 1, 0, 6, "polished_blackstone")
    return t


DEUR = "crying_obsidian"


def straat():
    """Keien, lantaarns, kratten, een pleintje met fontein en het smalle steegje ernaartoe."""
    t, r = Tekening(12), random.Random(12)
    kei = ["cobblestone"] * 4 + ["stone_bricks"] * 3 + ["andesite"] * 2 + ["mossy_cobblestone", "cracked_stone_bricks", "mossy_stone_bricks"]
    for z in range(-86, -28):                # steegje en straat
        b = 1 if z > -54 else 2 if z == -54 else 4
        for x in range(-b, b + 1):
            goot = b == 4 and abs(x) == 4
            t.zet(x, G, z, "polished_andesite" if goot else kei)
    for i, z in enumerate(range(-52, -29, 5)):
        t.zet(0, G, z, "pearlescent_froglight[axis=y]" if i % 2 else "ochre_froglight[axis=y]")
    for x in (-2, 2):                        # boog aan de kant van het plein
        t.vul(x, G + 1, -28, x, G + 4, -28, ["mossy_stone_bricks", "stone_bricks", "cracked_stone_bricks"]), t.zet(x, G, -28, "stone_bricks")
        t.zet(x, G + 6, -28, "lantern")
    t.vul(-1, G, -28, 1, G, -28, kei)
    t.vul(-2, G + 5, -28, 2, G + 5, -28, ["chiseled_stone_bricks", "stone_bricks", "mossy_stone_bricks"])
    t.zet(-1, G + 4, -28, "stone_brick_stairs[facing=west,half=top]"), t.zet(1, G + 4, -28, "stone_brick_stairs[facing=east,half=top]")
    for x in (-3, 3):                        # en een aan het begin van de straat
        t.vul(x, G + 1, -55, x, G + 6, -55, "dark_oak_log[axis=y]"), t.zet(x, G, -55, "stone_bricks")
        t.zet(x, G + 5, -56, "lantern[hanging=true]"), t.zet(x, G + 6, -56, "dark_oak_slab[type=bottom]")
    t.vul(-4, G + 7, -55, 4, G + 7, -55, "stripped_dark_oak_log[axis=x]")
    t.vul(-3, G + 8, -55, 3, G + 8, -55, "warped_slab[type=bottom]")
    for x in (-4, 4):                        # muurtjes links en rechts van het begin
        t.vul(x, G + 1, -56, x, G + 3, -54, ["cobblestone", "mossy_cobblestone"]), t.vul(x, G + 4, -56, x, G + 4, -54, "mossy_cobblestone_slab[type=bottom]")
    for x in range(-8, 9):                   # pleintje
        for z in range(-98, -84):
            if math.hypot(x, z + 88) < 8.4 and z > -97 and (x, z) not in {(a, b) for a in (-4, 4) for b in (-85, -86)}:
                t.zet(x, G, z, "polished_andesite" if 7.2 < math.hypot(x, z + 88) else kei)
    for z, blok in ((-56, "spruce_log[axis=y]"), (-76, "hay_block[axis=x]")):      # spullen langs de gevels
        for kant in (-1, 1):
            x = kant * 4
            t.zet(x, G + 1, z, blok)
            t.zet(x, G + 2, z, "lantern")
    for z in (-64, -74, -84):                # kettingen met lantaarns over de straat
        for x in range(-3, 4):
            t.zet(x, G + 7 - (1 if abs(x) < 2 else 0), z + (1 if z == -84 else 0), "iron_chain[axis=x]")
        t.zet(0, G + 5, z + (1 if z == -84 else 0), "lantern[hanging=true]")
    for z in range(-85, -55, 5):
        for x in (-2, 2):
            t.zet(x, G + 4, z, "light[level=14]")
    for x, z in ((-5, -88), (5, -88), (0, -84)):
        t.zet(x, G + 4, z, "light[level=14]")
    return t


def tuin():
    """Verborgen tuintje: door de spleet tussen de hoedenwinkel en de gewadenwinkel. Hier staat de stenen wachter."""
    t, r = Tekening(14), random.Random(14)
    cx, cz = TUIN
    for x in range(5, 15):                   # de spleet
        t.zet(x, G, -66, ["mossy_cobblestone", "moss_block"])
        t.vul(x, G + 1, -66, x, G + 4, -66, "air")
    for x in range(14, 25):
        for z in range(-72, -59):
            d = math.hypot((x - cx) / 5.2, (z - cz) / 6)
            if d <= 1.02:
                t.zet(x, G, z, "moss_block" if d > .55 else ["mossy_stone_bricks", "stone_bricks", "mossy_cobblestone"])
                t.zet(x, G + 1, z, "air"), t.zet(x, G + 2, z, "air"), t.zet(x, G + 3, z, "air")
                if d > .84 and not (x < 16 and abs(z + 66) < 2):
                    t.vul(x, G + 1, z, x, G + 3, z, ["oak_leaves[persistent=true]", "oak_leaves[persistent=true]", "flowering_azalea_leaves[persistent=true]"])
                elif d > .62 and r.random() < .5 and x < 20:
                    t.zet(x, G + 1, z, r.choice(["allium", "azure_bluet", "fern", "pink_petals[flower_amount=4]", "blue_orchid"]))
    return t


def waar(naam, x, z):
    """Plek in een winkel (midden van het blok) naar een plek op de kaart, met de kijkrichting naar de straat."""
    kant, mz = HUIZEN[naam]
    a, c = draai_xz(x, z, 3 if kant < 0 else 1)
    return kant * GEVEL + a + .5, mz + c + .5, -90 if kant < 0 else 90


def wachter(t, x, y, z):
    """Stenen uil op een sokkel, kijkt naar het westen."""
    steen = ["stone", "andesite", "mossy_cobblestone"]
    t.vul(x - 1, y, z - 1, x + 1, y, z + 1, "chiseled_stone_bricks")
    t.vul(x, y + 1, z - 1, x + 1, y + 3, z + 1, steen), t.vul(x - 1, y + 1, z, x - 1, y + 2, z, "polished_andesite")
    t.vul(x, y + 4, z - 1, x + 1, y + 5, z + 1, steen)
    for k in (-1, 1):
        t.zet(x, y + 6, z + k, "andesite_stairs[facing=east]"), t.zet(x - 1, y + 4, z + k, "stone_button[face=wall,facing=west]")
        t.vul(x + 1, y + 1, z + 2 * k, x + 1, y + 3, z + 2 * k, "cobblestone_wall"), t.zet(x - 1, y + 5, z + k, "sea_lantern")
    t.zet(x - 1, y + 4, z, "gold_block"), t.zet(x - 1, y + 5, z, "andesite")


def steeg():
    t = Tekening()
    x1, z1, x2, z2 = GEBIED
    for x in range(-15, 16):                 # planten en resten weg waar de straat komt
        for z in range(-97, -53):
            if t.b.get((x, G + 1, z)) is None:
                t.b[x, G + 1, z] = "air"
    for naam, (kant, z) in HUIZEN.items():
        t.plak(huis(naam), 3 if kant < 0 else 1, kant * GEVEL, G, z)
    t.plak(straat())
    t.plak(tuin())
    t.plak(sterrentoren(), 0, TOREN[0], G, TOREN[1])
    wachter(t, TUIN[0] + 2, G + 1, TUIN[1])
    return t


def kap():
    """Bomen die met een stuk in het gebied staan gaan helemaal weg; de rest van het bos blijft."""
    x1, z1, x2, z2 = GEBIED
    weg, rest = set(), set()
    for x, z, s in plein.bos():
        q = {(x + a, G + 1 + y, z + c) for a, y, c in plein.boom(s).b}
        raak = any(x1 <= a <= x2 and z1 <= c <= z2 for a, _, c in q)
        (weg if raak else rest).update(q)
    t = Tekening()
    for q in weg - rest:
        t.b[q] = "air"
    return t, rest


def controle():
    """Niets van de steeg staat in een toren, een baan of een boom die blijft staan."""
    import baanontwerp
    vol = {q for q, (_, b) in baanontwerp.controle().items() if b != "air"}
    _, bomen = kap()
    for (x, y, z), b in steeg().b.items():
        if b == "air" or y <= G:
            continue
        assert (x, y, z) not in vol, ("door een baan", x, y, z, b)
        assert (x, y, z) not in bomen, ("door een boom", x, y, z, b)
        assert not any(abs(x - a) <= 12 and abs(z - c) <= 12 for a, c, _ in plein.TORENS[:8]), ("in een toren", x, y, z, b)
        assert abs(x) < 97 and abs(z) <= 97, (x, y, z)
    assert not any(w in b for b in steeg().b.values() for w in ("powder", "sand[", "gravel")), "valt naar beneden"
    return max(y for (_, y, _), b in steeg().b.items() if b != "air")


if __name__ == "__main__":
    print("hoogste blok", controle(), "- blokken", len(steeg().b))
