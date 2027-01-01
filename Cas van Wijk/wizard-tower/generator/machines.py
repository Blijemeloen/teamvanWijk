"""Uiterlijk en effecten van de machines.

Eigen assen per machine: a = mee met de band, b = dwars (plus is de kant van de speler), h = hoogte
(vloerblok = 0, band = 1). In blokrichtingen: a+ = north, b+ = east.
"""
from bouwen import Tekening

# Plek langs de band: (midden x, midden z, kwartslagen), stap waarop het product eronder staat
PLEKKEN = [(-7, 7, 0), (-7, 2, 0), (-7, -3, 0), (0, -7, 1), (7, -3, 2), (7, 2, 2)]
STAPPEN = [0, 10, 20, 42, 64, 74]
EINDE = 84
HOEKEN = (28, 56)
KNOP_B = 3
KIST = (7, 7, 2)


class Machine(Tekening):
    """Tekening met machine-assen; elke machine krijgt onzichtbaar licht rond het product."""

    def __init__(self, zaad):
        super().__init__(zaad)
        for b in (-1, 1):
            self.p(0, b, 3, "light[level=15]")

    def p(self, a, b, h, blok):
        self.zet(b, h, -a, blok)

    def v(self, a1, b1, h1, a2, b2, h2, blok):
        self.vul(b1, h1, -a1, b2, h2, -a2, blok)


def blok_entiteit(blok, a, b, h, maat, tags="", staat="", extra=""):
    """Summon-regel (voor de draaiing) als tuple: a, b, h, nbt."""
    s = f",properties:{{{staat}}}" if staat else ""
    i = -maat / 2
    return (a, b, h, f'{{Tags:["wt.nieuw"{tags}],block_state:{{id:"minecraft:{blok}"{s}}},transformation:'
            f'{{translation:[{i}f,{i}f,{i}f],scale:[{maat}f,{maat}f,{maat}f],left_rotation:[0f,0f,0f,1f],'
            f'right_rotation:[0f,0f,0f,1f]}},Rotation:[%Yf,0f],view_range:0.6f{extra}}}')


def kristalbron():
    m = Machine(1)
    for b in (-2, 2):
        m.v(-1, b, 1, -1, b, 6, ["obsidian", "obsidian", "crying_obsidian"])
    m.v(-1, -2, 1, -1, 2, 1, "obsidian")
    m.v(-1, -2, 6, -1, 2, 6, "obsidian")
    m.v(-1, -1, 2, -1, 1, 5, "purple_stained_glass")
    m.p(-1, 0, 7, "amethyst_block")
    m.p(-1, -1, 7, "amethyst_cluster[facing=up]")
    m.p(-1, 1, 7, "large_amethyst_bud[facing=up]")
    m.v(-2, -2, 1, -2, 2, 3, ["amethyst_block", "budding_amethyst"])
    m.v(-2, -1, 4, -2, 1, 5, "amethyst_block")
    m.p(0, -2, 1, "amethyst_block")
    m.p(0, -2, 2, "amethyst_cluster[facing=up]")
    m.p(-1, 3, 1, "medium_amethyst_bud[facing=up]")
    return m, [], ["particle portal ~ ~1.2 ~ .4 .6 .4 .3 6 normal",
                   "particle witch ~ ~.8 ~ .3 .3 .3 0 1 normal"]


def maanwasser():
    m = Machine(2)
    for a in (-1, 1):
        m.v(a, -2, 1, a, -2, 4, "prismarine_bricks")
        m.v(a, 2, 1, a, 2, 1, "dark_prismarine")
        m.v(a, 2, 2, a, 2, 4, "prismarine_wall")
        m.v(a, -2, 5, a, 2, 5, "dark_prismarine")
        m.p(a, -1, 4, "prismarine_stairs[facing=west,half=top]")
        m.p(a, 1, 4, "prismarine_stairs[facing=east,half=top]")
    m.v(0, -2, 1, 0, -2, 4, "light_blue_stained_glass")
    m.v(0, -2, 5, 0, 2, 5, "prismarine_bricks")
    m.p(0, 0, 5, "sea_lantern")
    m.v(-1, -1, 6, 1, 1, 6, "prismarine_slab[type=bottom]")
    m.p(0, 0, 6, "sea_lantern")
    m.p(0, 0, 7, "prismarine_slab[type=bottom]")
    return m, [], ["particle falling_water ~ ~2.3 ~ .9 0 .6 0 5 normal",
                   "particle dolphin ~ ~1 ~ .8 .6 .6 0 3 normal"]


def drakenoven():
    m = Machine(3)
    m.v(-1, -2, 1, 1, -2, 5, ["nether_bricks", "nether_bricks", "red_nether_bricks", "cracked_nether_bricks"])
    for a in (-1, 1):
        m.p(a, 2, 1, "red_nether_bricks")
        m.v(a, 2, 2, a, 2, 4, "nether_brick_fence")
        m.v(a, -1, 4, a, 1, 4, "nether_brick_stairs[facing=%s,half=top]" % ("north" if a > 0 else "south"))
    m.v(-1, -2, 5, 1, 2, 5, ["nether_bricks", "red_nether_bricks"])
    m.p(0, 0, 5, "magma_block")
    m.p(0, 2, 5, "chiseled_nether_bricks")
    m.v(-1, -1, 6, 1, 1, 6, "nether_brick_slab[type=bottom]")
    m.v(0, -1, 6, 0, -1, 7, "nether_bricks")
    m.v(-1, -2, 2, 1, -2, 4, "magma_block")
    kop = blok_entiteit("dragon_wall_head", 0, -.75, 3.3, 1.5, "", 'facing:"east"')
    return m, [kop], ["particle smoke ~ ~2 ~ .5 .2 .5 .01 2 normal", "particle flame ~ ~3.9 ~ .6 .05 .6 .003 2 normal"]


def runenhamer():
    m = Machine(4)
    for a in (-1, 1):
        m.v(a, -2, 1, a, -2, 6, "polished_blackstone_bricks")
        m.p(a, -2, 3, "gilded_blackstone")
        m.v(a, 2, 1, a, 2, 1, "chiseled_polished_blackstone")
        m.v(a, 2, 2, a, 2, 5, "polished_blackstone_brick_wall")
        m.p(a, 2, 6, "polished_blackstone_bricks")
        m.v(a, -1, 6, a, 1, 6, "polished_blackstone_bricks")
        m.p(a, 2, 7, "soul_lantern")
    m.v(0, -2, 1, 0, -2, 6, "sculk")
    m.p(0, -2, 4, "crying_obsidian")
    m.p(0, 2, 6, "chiseled_polished_blackstone")
    m.v(0, -1, 6, 0, 1, 6, "polished_blackstone_bricks")
    hamer = blok_entiteit("anvil", 0, 0, 4.9, 1.3, ',"wt.hamer"', 'facing:"north"')
    return m, [hamer], ["particle enchant ~ ~2.5 ~ .6 .6 .6 .4 6 normal"]


def zielenketel():
    m = Machine(5)
    koper = "waxed_oxidized_cut_copper"
    for a in (-1, 1):
        m.v(a, -2, 1, a, -2, 3, "deepslate_bricks")
        m.v(a, 2, 1, a, 2, 3, "iron_bars")
    m.p(0, -2, 1, "soul_soil")
    m.p(0, -2, 2, "soul_fire")
    m.v(-1, -1, 4, 1, 1, 4, "waxed_oxidized_copper")
    m.p(0, 0, 4, "verdant_froglight[axis=y]")
    for h in (4, 5):
        for a in range(-1, 2):
            for b in (-2, 2):
                m.p(a, b, h, koper)
        for a in (-1, 1):
            m.v(a, -1, h, a, 1, h, koper)
    for b in (-1, 0, 1):
        m.p(0, b, 5, "slime_block")
        m.p(0, b, 6, "lime_stained_glass")
    for b in (-2, 2):
        m.p(0, b, 5, "verdant_froglight[axis=x]")
        m.v(-1, b, 6, 1, b, 6, "waxed_oxidized_cut_copper_slab[type=bottom]")
    for a in (-1, 1):
        m.v(a, -1, 6, a, 1, 6, "waxed_oxidized_cut_copper_slab[type=bottom]")
    return m, [], ["particle item_slime ~ ~2 ~ .6 .05 .6 0 4 normal", "particle soul_fire_flame ~ ~.3 ~ .9 .1 .9 .01 2 normal",
                   "particle happy_villager ~ ~4.8 ~ .7 .2 .7 0 2 normal"]


def sterrenpoort():
    m = Machine(6)
    for a in (-1, 1):
        m.v(a, -2, 1, a, -2, 5, "purpur_pillar[axis=y]")
        m.p(a, 2, 1, "purpur_pillar[axis=y]")
        m.v(a, 2, 2, a, 2, 5, "end_rod[facing=up]")
        m.p(a, -2, 6, "purpur_block")
        m.p(a, 2, 6, "purpur_block")
        m.v(a, -1, 6, a, 1, 6, "purpur_block")
        m.p(a, -1, 5, "purpur_stairs[facing=west,half=top]")
        m.p(a, 1, 5, "purpur_stairs[facing=east,half=top]")
        m.p(a, 2, 7, "end_rod[facing=up]")
        m.p(a, -2, 7, "end_rod[facing=up]")
    m.v(0, -2, 1, 0, -2, 6, "magenta_stained_glass")
    m.p(0, -2, 3, "sea_lantern")
    m.v(0, -1, 6, 0, 1, 6, "magenta_stained_glass")
    m.p(0, 2, 6, "sea_lantern")
    m.v(-1, 0, 7, 1, 0, 7, "purpur_slab[type=bottom]")
    return m, [blok_entiteit("beacon", 0, 0, 4.7, 1.1)], [
        "particle end_rod ~ ~2 ~ .7 1 .7 .01 2 normal", "particle electric_spark ~ ~3.5 ~ .5 .5 .5 .1 3 normal"]


def verkoopkist():
    m = Machine(7)
    m.v(1, -2, 1, 2, 2, 1, ["polished_blackstone", "gilded_blackstone"])
    for b in (-2, 2):
        m.v(1, b, 2, 1, b, 2, "gold_block")
        m.p(1, b, 3, "lantern")
        m.p(0, b, 1, "gold_block")
    m.v(0, 0, 1, 0, 0, 1, "gold_block")
    return m, [blok_entiteit("chest", 1, 0, 2.95, 1.9, "", 'facing:"south",type:"single",waterlogged:"false"')]


MACHINES = {1: [kristalbron, maanwasser, drakenoven, runenhamer, zielenketel, sterrenpoort]}

# Wat er gebeurt als het product onder de machine doorgaat (uitgevoerd op de plek van het product)
HOOR = "@a[distance=..12]"
DOORGANG = {1: [
    [],
    ["particle splash ~ ~.3 ~ .3 .1 .3 0 12 normal", "particle falling_water ~ ~2 ~ .3 .2 .3 0 8 normal",
     f"playsound block.amethyst_block.chime block {HOOR} ~ ~ ~ .35 1.5"],
    ["particle flame ^-.5 ^.5 ^ .25 .25 .25 .04 16 normal", "particle lava ~ ~.1 ~ .1 .1 .1 0 2 normal",
     f"playsound item.firecharge.use block {HOOR} ~ ~ ~ .12 1.3"],
    ["particle enchanted_hit ~ ~.1 ~ .3 .1 .3 .3 14 normal", "particle sculk_soul ~ ~.2 ~ .2 .1 .2 .03 2 normal",
     f"playsound block.anvil.land block {HOOR} ~ ~ ~ .09 1.6"],
    ["particle item_slime ~ ~.6 ~ .25 .4 .25 0 10 normal", "particle soul ~ ~.1 ~ .2 .1 .2 .03 3 normal",
     f"playsound block.bubble_column.upwards_inside block {HOOR} ~ ~ ~ .3 1.2"],
    ["particle electric_spark ~ ~.4 ~ .3 .7 .3 .6 18 normal", "particle end_rod ~ ~.2 ~ .1 .1 .1 .06 6 normal",
     f"playsound block.beacon.power_select block {HOOR} ~ ~ ~ .15 1.8"],
]}
