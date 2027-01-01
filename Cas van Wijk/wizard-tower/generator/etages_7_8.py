"""Machines van de Tijdkamer en de Sterrenkamer. Assen: zie machine_basis."""
from math import cos, pi, sin

from machine_basis import deel, geluid, reeks, stof


# ── Etage 7: Tijdkamer ──
def glasblazer(m):
    m.v(-2, -2, 1, -2, 2, 6, "cut_sandstone")
    m.v(-1, -2, 1, -1, 2, 1, "smooth_sandstone")
    m.v(-2, -1, 2, -2, 1, 3, "blast_furnace[facing=north,lit=true]")
    for b in (-2, 2):
        m.v(-1, b, 2, -1, b, 5, "chiseled_sandstone")
        m.p(-1, b, 6, "gold_block")
        m.p(-1, b, 7, "ochre_froglight[axis=y]")
        m.p(0, b, 1, "smooth_sandstone")
    m.v(-1, -1, 4, -1, 1, 5, "orange_stained_glass")                   # gloeiende glasbel
    m.p(-1, 0, 4, "shroomlight")
    m.v(-2, -1, 4, -2, 1, 5, "shroomlight")
    m.v(-1, -1, 6, 0, 1, 6, "cut_sandstone")
    m.p(0, 0, 6, "gold_block")
    m.p(0, 0, 5, "lightning_rod[facing=down]")
    m.p(0, -2, 2, "glass")
    m.blok("glass", 0, 0, 4.2, .5)
    m.sfeer = [deel("small_flame", 4, .5, .3, .01, 1.8), deel(stof(1, .6, .2, 1.3), 4, .5, .4, 0, 2)]


def zandvuller(m):
    m.wand("sandstone", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "red_sandstone")
    m.p(0, -2, 3, "ochre_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "chiseled_sandstone")
        m.v(a, 2, 2, a, 2, 5, "sandstone_wall")
        m.v(a, -2, 6, a, 2, 6, "smooth_sandstone")
        m.v(a, -1, 5, a, 1, 5, "sandstone_stairs[facing=%s,half=top]" % ("north" if a > 0 else "south"))   # trechter
    m.p(0, -1, 5, "sandstone_stairs[facing=west,half=top]")
    m.p(0, 1, 5, "sandstone_stairs[facing=east,half=top]")
    m.v(0, -2, 6, 0, 2, 6, "smooth_sandstone")
    m.p(0, 0, 6, "ochre_froglight[axis=y]")
    m.v(-1, -1, 7, 1, 1, 7, "yellow_stained_glass")
    m.p(0, 0, 7, "sandstone")
    m.blok("sand", 0, 0, 4.9, .5)
    m.sfeer = [deel('falling_dust{block_state:"minecraft:sand"}', 10, .1, .1, 0, 2.3), deel(stof(.95, .85, .5), 5, .1, .7, 0, 1.3)]
    m.langs = [deel('block{block_state:"minecraft:sand"}', 14, .2, .2), deel(stof(1, .88, .5, 1.3), 8, .2, .4), geluid("block.sand.place", .4, 1.3)]


def tandwielklok(m):
    m.wand("dark_oak_planks", 1, 7)
    m.v(-1, -2, 2, 1, -2, 5, "gold_block")
    m.v(0, -2, 3, 0, -2, 4, "ochre_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "dark_oak_planks")
        m.v(a, 2, 2, a, 2, 5, "dark_oak_fence")
        m.v(a, -1, 6, a, 2, 6, "stripped_dark_oak_log[axis=x]")
        m.p(a, 2, 7, "gold_block")
    m.v(0, -1, 6, 0, 2, 6, "waxed_cut_copper")
    m.p(0, 0, 6, "waxed_copper_bulb[lit=true]")
    m.p(0, 2, 7, "waxed_copper_bulb[lit=true]")
    m.ding("clock", 0, 2.65, 6.1, 1.8)
    m.draai("gold_block", 0, 0, 4.8, .55, licht=True)                  # twee tandwielen
    for x, z in ((.55, 0), (-.55, 0), (0, .55), (0, -.55)):
        m.draai("gold_block", 0, 0, 4.8, .25, (x, 0, z), licht=True)
    for x, z in ((.35, 0), (-.35, 0), (0, .35), (0, -.35)):
        m.draai("waxed_copper_block", .7, .6, 5.1, .35, (x, 0, z), snel=True, licht=True)
    m.sfeer = [deel("wax_on", 3, .6, .6, 2, 1.8), deel("crit", 2, .4, .3, .05, 2.5)]
    m.langs = [deel("wax_on", 8, .3, .3, 3), deel("crit", 8, .2, .2, .2), geluid("block.note_block.hat", .6, 1.5), geluid("block.lever.click", .4, 1.6)]


def tijdspoel(m):
    m.wand("cyan_concrete", 1, 6)
    for a in (-1, 1):                                                  # ringen om de band
        m.v(a, -2, 1, a, -2, 6, "waxed_oxidized_copper")
        m.p(a, 2, 1, "waxed_oxidized_copper")
        m.v(a, 2, 2, a, 2, 5, "waxed_oxidized_copper_bars[north=false,south=false]")
        m.v(a, -1, 6, a, 2, 6, "waxed_oxidized_copper")
        m.p(a, 2, 7, "waxed_oxidized_copper_bulb[lit=true]")
    m.v(0, -2, 2, 0, -2, 5, "light_blue_stained_glass")
    m.p(0, -2, 3, "sea_lantern")
    m.v(0, -1, 6, 0, 2, 6, "light_blue_stained_glass")
    m.p(0, 0, 6, "sea_lantern")
    for i, (x, z) in enumerate(((1.1, 0), (-1.1, 0), (0, 1.1), (0, -1.1))):    # blokjes draaien om het product heen
        m.draai("prismarine_bricks" if i % 2 else "sea_lantern", 0, 0, 2.9, .28, (x, 0, z), snel=True, licht=True)
    m.draai("cyan_stained_glass", 0, 0, 4.7, .8, licht=True)
    m.sfeer = [deel("reverse_portal", 6, .4, .6, .04, 1.2), deel(stof(.3, 1, .95), 4, .6, .6, 0, 1.2)]
    m.langs = [deel("reverse_portal", 20, .2, .3, .1), deel(stof(.3, 1, .95, 1.4), 10, .3, .3), geluid("block.respawn_anchor.ambient", .3, 1.9)]


def eeuwenslinger(m):
    m.wand("dark_oak_planks", 1, 7)
    m.v(-1, -2, 2, 1, -2, 5, "brown_terracotta")
    m.p(0, -2, 6, "ochre_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]")
        m.v(a, 2, 2, a, 2, 5, "dark_oak_fence")
        m.v(a, -1, 6, a, 2, 6, "dark_oak_log[axis=x]")
        m.p(a, 2, 7, "dark_oak_slab[type=bottom]")
    m.v(0, -1, 6, 0, 2, 6, "stripped_dark_oak_log[axis=x]")
    m.p(0, 1, 6, "ochre_froglight[axis=y]")
    m.p(0, 2, 7, "gold_block")
    m.p(0, -1, 5, "iron_chain[axis=y]")
    m.slinger("gold_block", -.9, 4.1, .85, .6)                         # slingert achter het product langs
    m.blok("iron_chain", 0, -.9, 4.9, .9, staat='axis:"y"')
    m.ding("clock", 0, 2.65, 6.2, 1.1)
    m.sfeer = [deel("wax_on", 2, .6, .6, 2, 1.8), deel("enchant", 5, .5, .5, .4, 2.3)]
    m.langs = [deel("end_rod", 6, .2, .3, .03), deel(stof(1, .8, .3, 1.3), 10, .5, .2), geluid("block.note_block.chime", .4, .9), geluid("block.lever.click", .3, .8)]


def oneindigheid(m):
    m.wand("black_concrete", 1, 7)
    m.v(-1, -2, 2, 1, -2, 5, ["sculk", "crying_obsidian"])
    m.v(0, -2, 3, 0, -2, 4, "pearlescent_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "gold_block")
        m.v(a, 2, 2, a, 2, 5, "end_rod[facing=up]")
        m.v(a, -1, 6, a, 2, 6, "black_concrete")
        m.p(a, 2, 7, "gold_block")
    m.v(0, -1, 6, 0, 2, 6, "purple_stained_glass")
    m.p(0, 0, 6, "sea_lantern")
    m.p(0, 2, 6, "gold_block")
    for i in range(8):                                                 # liggende acht: twee ringen naast elkaar
        for kant in (-1, 1):
            m.draai("gold_block" if i % 2 else "purple_concrete", kant * .55, 0, 4.75, .2, (round(.5 * cos(i * pi / 4), 2), 0, round(.5 * sin(i * pi / 4), 2)),
                    licht=True)
    m.sfeer = [deel("portal", 10, .6, .5, .5, 1.6), deel("end_rod", 2, .6, .7, .01, 1.5), deel("reverse_portal", 4, .5, .3, .03, 2.5)]
    m.langs = [deel("reverse_portal", 24, .2, .4, .12), deel("end_rod", 8, .1, .1, .07), geluid("block.beacon.activate", .15, 1.9)]


# ── Etage 8: Sterrenkamer ──
def sterrennet(m):
    m.v(-2, -2, 1, -2, 2, 6, ["blue_concrete", "blue_concrete", "black_concrete", "sea_lantern"])
    m.v(-1, -2, 1, -1, 2, 1, "polished_diorite")
    for b in (-2, 2):
        m.v(-1, b, 2, -1, b, 6, "quartz_pillar[axis=y]")
        m.p(-1, b, 7, "end_rod[facing=up]")
        m.p(0, b, 1, "polished_diorite")
    m.v(-1, -1, 3, -1, 1, 5, "cobweb")                                 # het net
    m.v(-1, -1, 6, 0, 1, 6, "quartz_block")
    m.p(0, 0, 6, "sea_lantern")
    for a, b, h, g in ((-.4, -.6, 4.6, .7), (-.4, .6, 3.9, .6), (-.4, .1, 5.2, .5), (-.4, -.2, 3.3, .5)):
        m.ding("nether_star", a, b, h, g)
    m.draai("nether_star", 0, 0, 4.9, .8, item=True)
    m.sfeer = [deel("end_rod", 2, .6, .7, .01, 1.5), deel("firework", 1, .5, .3, .03, 2)]


def maanspiegel(m):
    m.wand("black_concrete", 1, 7)
    for a, h in ((-1, 4), (0, 3), (0, 4), (0, 5), (1, 4)):             # volle maan
        m.p(a, -2, h, "pearlescent_froglight[axis=x]")
    for a, h in ((-1, 3), (-1, 5), (1, 3), (1, 5)):
        m.p(a, -2, h, "light_gray_concrete")
    for a in (-1, 1):
        m.p(a, 2, 1, "quartz_block")
        m.v(a, 2, 2, a, 2, 5, "iron_chain[axis=y]")
        m.v(a, -1, 6, a, 2, 6, "smooth_quartz")
        m.p(a, 2, 7, "end_rod[facing=up]")
    m.v(0, -1, 6, 0, 2, 6, "light_blue_stained_glass")
    m.p(0, 0, 6, "sea_lantern")
    m.p(0, 2, 7, "sea_lantern")
    m.blok("light_blue_stained_glass", 0, 0, 2.8, 1.15)
    m.draai("quartz_block", 0, 0, 4.75, .6, licht=True)
    m.draai("light_gray_concrete", 0, 0, 4.75, .25, (.8, 0, 0), licht=True)
    m.sfeer = [deel("white_ash", 8, .7, .7, 0, 1.5), deel("glow", 1, .5, .6, .02, 1.5)]
    m.langs = [deel(stof(.9, .95, 1, 1.4), 16, .3, .3), deel("end_rod", 4, .1, .2, .03), geluid("block.amethyst_block.resonate", .45, 1.3)]


def kometenvuur(m):
    m.wand("black_concrete", 1, 7)
    for a, h in ((-1, 2), (0, 3), (0, 4), (1, 5)):                     # komeet met staart
        m.p(a, -2, h, "orange_concrete" if a < 1 else "shroomlight")
    m.p(0, -2, 3, "shroomlight")
    m.p(1, -2, 4, "yellow_concrete")
    for a in (-1, 1):
        m.p(a, 2, 1, "magma_block")
        m.v(a, 2, 2, a, 2, 5, "red_nether_brick_wall")
        m.v(a, -1, 6, a, 2, 6, "polished_blackstone")
        m.p(a, 2, 7, "shroomlight")
    m.v(0, -1, 6, 0, 2, 6, "orange_stained_glass")
    m.p(0, 0, 6, "shroomlight")
    m.draai("magma_block", 0, 0, 4.7, .5, (.75, 0, 0), snel=True, licht=True)
    m.draai("shroomlight", 0, 0, 4.7, .35, (.5, 0, .5), snel=True, licht=True)
    m.draai("orange_concrete", 0, 0, 4.7, .22, (.1, 0, .72), snel=True, licht=True)
    m.draai("yellow_concrete", 0, 0, 4.7, .14, (-.3, 0, .65), snel=True, licht=True)
    m.sfeer = [deel("flame", 4, .7, .2, .02, 2.5), deel("lava", 1, .5, .1, 0, 2), deel(stof(1, .5, .1), 4, .6, .6, 0, 1.4)]
    m.langs = [deel("flame", 20, .2, .2, .08), deel("firework", 6, .1, .1, .1), geluid("item.firecharge.use", .12, 1.5)]


def nevelwever(m):
    m.v(-1, -2, 1, 1, -2, 7, ["purple_concrete", "magenta_concrete", "blue_concrete", "black_concrete"])
    m.p(0, -2, 3, "pearlescent_froglight[axis=x]")
    m.p(1, -2, 5, "sea_lantern")
    for a in (-1, 1):
        m.p(a, 2, 1, "purple_concrete")
        m.v(a, 2, 2, a, 2, 5, "end_rod[facing=up]")
        m.v(a, -1, 6, a, 2, 6, ["magenta_stained_glass", "purple_stained_glass"])
        m.p(a, 1, 7, "purple_stained_glass")
    m.v(0, -1, 6, 0, 2, 6, ["magenta_stained_glass", "blue_stained_glass"])
    m.p(0, 0, 6, "pearlescent_froglight[axis=y]")
    m.v(0, -1, 7, 0, 1, 7, "magenta_stained_glass")
    for i, (kl, x, z) in enumerate((("magenta", .6, .2), ("purple", -.5, .4), ("blue", .1, -.7), ("pink", -.3, -.3), ("light_blue", .3, .7))):
        m.draai(f"{kl}_stained_glass", 0, 0, 4.7, .6 - .05 * i, (x, .12 * (-1) ** i, z), licht=True)
    m.sfeer = [deel(stof(.8, .3, 1, 1.8), 6, .8, .5, 0, 1.8), deel(stof(.3, .4, 1, 1.8), 5, .8, .5, 0, 1.8), deel("end_rod", 1, .6, .5, .01, 1.8)]
    m.langs = [deel(stof(.9, .3, 1, 1.8), 14, .4, .4), deel("witch", 8, .3, .3), geluid("block.amethyst_block.chime", .5, .8)]


def zonnekroon(m):
    m.wand("blue_concrete", 1, 7)
    m.v(-1, -2, 2, 1, -2, 5, "gold_block")
    m.v(0, -2, 3, 0, -2, 4, "shroomlight")
    for a in (-1, 1):
        m.p(a, 2, 1, "gold_block")
        m.v(a, 2, 2, a, 2, 5, "waxed_copper_chain[axis=y]")
        m.v(a, -1, 6, a, 2, 6, "gold_block")
        m.p(a, 2, 7, "gold_block")                                     # punten van de kroon
        m.p(a, -1, 7, "gold_block")
    m.v(0, -1, 6, 0, 2, 6, "raw_gold_block")
    m.p(0, 0, 6, "ochre_froglight[axis=y]")
    m.p(0, 0, 7, "shroomlight")
    m.p(0, 2, 7, "redstone_block")
    m.draai("shroomlight", 0, 0, 4.75, .8, licht=True)
    for x, z in ((.8, 0), (-.8, 0), (0, .8), (0, -.8), (.57, .57), (-.57, .57), (.57, -.57), (-.57, -.57)):
        m.draai("gold_block", 0, 0, 4.75, .2, (x, 0, z), licht=True)
    m.sfeer = [deel(stof(1, .8, .2, 1.5), 7, .6, .6, 0, 1.6), deel("small_flame", 2, .5, .3, .01, 2.5), deel("wax_on", 2, .6, .6, 2, 1.8)]
    m.langs = [deel(stof(1, .8, .2, 1.6), 16, .3, .4), deel("totem_of_undying", 6, .1, .1, .15), geluid("block.beacon.power_select", .15, 1.5)]


def heelal(m):
    m.wand("black_concrete", 1, 7)
    for a, h, blok in ((0, 3, "sea_lantern"), (-1, 5, "sea_lantern"), (1, 4, "pearlescent_froglight[axis=x]"), (0, 6, "blue_concrete"), (1, 2, "blue_concrete")):
        m.p(a, -2, h, blok)
    for a in (-1, 1):
        m.p(a, 2, 1, "crying_obsidian")
        m.v(a, 2, 2, a, 2, 5, "end_rod[facing=up]")
        m.v(a, -1, 6, a, 2, 6, "black_stained_glass")
        m.p(a, 2, 7, "end_rod[facing=up]")
        m.p(a, -1, 7, "end_rod[facing=up]")
    m.v(0, -1, 6, 0, 2, 6, "black_stained_glass")
    m.p(0, 0, 6, "sea_lantern")
    m.p(0, 2, 6, "crying_obsidian")
    m.ding("nether_star", 0, 2.65, 6.1, 1.1)
    m.draai("shroomlight", 0, 0, 4.7, .6, licht=True)                  # zon met planeten
    m.draai("light_blue_concrete", 0, 0, 4.7, .22, (.6, 0, 0), snel=True, licht=True)
    m.draai("red_concrete", 0, 0, 4.75, .18, (-.3, 0, .72), snel=True, licht=True)
    m.draai("orange_terracotta", 0, 0, 4.65, .34, (-1.05, 0, -.1), licht=True)
    m.draai("lime_concrete", 0, 0, 4.8, .24, (.5, 0, -1.15), licht=True)
    m.draai("purple_concrete", 0, 0, 4.6, .28, (.75, 0, 1.1), licht=True)
    m.sfeer = [deel("end_rod", 4, .8, .9, .01, 1.5), deel("portal", 6, .7, .6, .4, 1.6), deel("firework", 1, .6, .6, .02, 1.6)]
    m.langs = ["data merge entity @s {Glowing:1b,glow_color_override:10053375}", deel("end_rod", 20, .2, .4, .08, .3), deel("firework", 12, .1, .2, .12),
               deel("reverse_portal", 12, .2, .3, .08), geluid("block.beacon.activate", .2, 1.6)]


MACHINES = {7: reeks(700, glasblazer, zandvuller, tandwielklok, tijdspoel, eeuwenslinger, oneindigheid),
            8: reeks(800, sterrennet, maanspiegel, kometenvuur, nevelwever, zonnekroon, heelal)}
