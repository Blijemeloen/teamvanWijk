"""Machines van de Golemwerkplaats en de Drakenzaal. Assen: zie machine_basis."""
from machine_basis import deel, geluid, reeks, stof


# ── Etage 5: Golemwerkplaats ──
def kleipers(m):
    m.v(-2, -2, 1, -2, 2, 6, "packed_mud")
    m.v(-1, -2, 1, -1, 2, 2, "mud_bricks")
    m.v(-1, -1, 3, -1, 1, 4, "clay")
    for b in (-2, 2):
        m.v(-1, b, 3, -1, b, 6, "stripped_jungle_log[axis=y]")
        m.p(0, b, 1, "clay")
        m.p(-1, b, 7, "waxed_copper_bulb[lit=true]")
    m.v(-2, -1, 3, -2, 1, 5, ["terracotta", "clay"])
    m.v(-1, -1, 6, 0, 1, 6, "waxed_cut_copper")
    m.p(0, 0, 6, "waxed_copper_bulb[lit=true]")
    m.p(0, 0, 5, "piston[facing=down,extended=false]")
    m.p(0, -2, 2, "decorated_pot[facing=east]")
    m.blok("clay", -1, 0, 5.3, .8)
    m.sfeer = [deel('falling_dust{block_state:"minecraft:clay"}', 4, .4, .2, 0, 2.2), deel("dust_plume", 1, .5, .2, .01, .4)]


def steenbakker(m):
    m.v(-1, -2, 1, 1, -2, 6, "bricks")
    for a in (-1, 0, 1):
        m.p(a, -2, 3, "furnace[facing=east,lit=true]")
    m.p(0, -2, 2, "magma_block")
    for a in (-1, 1):
        m.p(a, 2, 1, "bricks")
        m.v(a, 2, 2, a, 2, 4, "brick_wall")
        m.p(a, 1, 5, "brick_stairs[facing=east,half=top]")
        m.p(a, -1, 5, "brick_stairs[facing=west,half=top]")
    m.v(-1, 2, 5, 1, 2, 5, "bricks")
    m.v(-1, -2, 6, 1, 2, 6, ["bricks", "bricks", "granite"])
    m.p(0, 0, 6, "shroomlight")
    m.p(0, 2, 5, "shroomlight")
    m.v(-1, -1, 7, 1, 1, 7, "brick_slab[type=bottom]")
    m.p(0, -1, 7, "campfire[lit=true,facing=east]")
    m.sfeer = [deel("small_flame", 5, .5, .2, .01, 2.2), deel("campfire_cosy_smoke", 1, .2, .1, .01, 5.3), deel("lava", 1, .5, .1, 0, .5)]
    m.langs = [deel("flame", 12, .25, .25, .03), deel("smoke", 6, .2, .2, .02), geluid("block.blastfurnace.fire_crackle", .7, 1.1)]


def armenzetter(m):
    m.wand("polished_andesite", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "waxed_copper_grate")
    m.p(0, -2, 3, "redstone_lamp[lit=true]")
    for a in (-1, 1):
        m.p(a, 2, 1, "smooth_stone")
        m.v(a, 2, 2, a, 2, 5, "waxed_copper_chain[axis=y]")
        m.v(a, -2, 6, a, 2, 6, "polished_andesite")
        m.v(a, -1, 5, a, 1, 5, "piston[facing=down,extended=false]")
        m.p(a, 2, 7, "waxed_copper_bulb[lit=true]")
    m.v(0, -2, 6, 0, 2, 6, "waxed_copper_block")
    m.p(0, 0, 6, "redstone_lamp[lit=true]")
    m.p(0, 2, 6, "grindstone[face=ceiling,facing=north]")
    m.p(0, 2, 7, "waxed_copper_block")
    m.stamper("iron_block", 4.8, .8, 1.25)                             # grijper die omlaag komt, met twee armen ernaast
    m.blok("waxed_copper_block", -.65, 0, 4.6, .45)
    m.blok("waxed_copper_block", .65, 0, 4.6, .45)
    m.draai("heavy_core", -1, 1.4, 3.4, .8, licht=True)
    m.draai("heavy_core", 1, 1.4, 3.4, .8, licht=True)
    m.sfeer = [deel("electric_spark", 3, .5, .4, .1, 2), deel("crit", 2, .5, .3, .1, 1.5)]
    m.langs = [deel("crit", 12, .3, .3, .3), deel("electric_spark", 6, .2, .2, .3), geluid("block.copper_bulb.place", .6, .9)]


def oogvonk(m):
    m.wand("gray_concrete", 1, 6)
    for a in (-1, 1):                                                  # twee grote ogen in de achterwand
        m.v(a, -2, 3, a, -2, 4, "redstone_lamp[lit=true]")
        m.p(a, 2, 1, "jack_o_lantern[facing=east]")
        m.v(a, 2, 2, a, 2, 5, "iron_bars[north=false,south=false]")
        m.v(a, -1, 6, a, 1, 6, "red_terracotta")
        m.p(a, 2, 6, "redstone_block")
        m.p(a, 2, 7, "jack_o_lantern[facing=east]")
    m.v(0, -1, 6, 0, 2, 6, "gray_concrete")
    m.p(0, 0, 6, "redstone_lamp[lit=true]")
    m.p(0, 2, 7, "redstone_lamp[lit=true]")
    m.p(0, -2, 5, "carved_pumpkin[facing=east]")
    m.ding("ender_eye", 0, 1.2, 4.9, 1.3)
    m.draai("redstone_block", 0, 0, 4.8, .3, (.6, 0, 0), snel=True, licht=True)
    m.draai("redstone_block", 0, 0, 4.8, .3, (-.6, 0, 0), snel=True, licht=True)
    m.sfeer = [deel(stof(1, .15, .1), 5, .5, .5, 0, 1.6), deel("electric_spark", 2, .4, .3, .1, 2.5)]
    m.langs = [deel(stof(1, .1, .1, 1.4), 14, .25, .25), deel("electric_spark", 10, .2, .2, .4), geluid("block.respawn_anchor.charge", .15, 2)]


def zielgever(m):
    m.wand("soul_sand", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "blue_stained_glass")
    m.p(0, -2, 3, "sea_lantern")
    for a in (-1, 1):
        m.p(a, -2, 7, "soul_fire")
        m.p(a, 2, 1, "chiseled_stone_bricks")
        m.v(a, 2, 2, a, 2, 5, "iron_chain[axis=y]")
        m.v(a, -2, 6, a, 2, 6, "soul_soil")
        m.p(a, 2, 7, "soul_lantern")
        m.p(a, 1, 5, "soul_lantern[hanging=true]")
        m.p(a, -1, 5, "soul_lantern[hanging=true]")
    m.v(0, -2, 6, 0, 2, 6, "sculk")
    m.p(0, 0, 6, "sea_lantern")
    m.p(0, 0, 7, "sculk_shrieker")
    m.draai("light_blue_stained_glass", 0, 0, 4.8, .75, licht=True)
    m.draai("soul_lantern", 0, 0, 4.7, .6, (.85, 0, 0))
    m.draai("soul_lantern", 0, 0, 4.7, .6, (-.85, 0, 0))
    m.sfeer = [deel("soul", 1, .5, .4, .03, 1.5), deel("soul_fire_flame", 3, .5, .5, .01, 1.5), deel("sculk_soul", 1, .3, .2, .02, 2.5)]
    m.langs = [deel("soul", 8, .2, .2, .05), deel("sculk_soul", 6, .2, .2, .06), geluid("particle.soul_escape", .7, 1.1)]


def gouden_hart(m):
    m.wand("red_terracotta", 1, 7)
    m.v(-1, -2, 2, 1, -2, 4, "raw_gold_block")
    m.p(0, -2, 3, "ochre_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "gold_block")
        m.v(a, 2, 2, a, 2, 4, "end_rod[facing=up]")
        m.v(a, -2, 6, a, 1, 6, "gold_block")
        m.p(a, 2, 5, "waxed_copper_block")
        m.v(a, 2, 6, a, 2, 7, "gold_block")                            # hart aan de voorkant
    m.v(0, 2, 5, 0, 2, 6, "gold_block")
    m.p(0, 2, 7, "waxed_copper_block")
    m.p(-1, 2, 7, "ochre_froglight[axis=x]")
    m.p(1, 2, 7, "ochre_froglight[axis=x]")
    m.v(0, -2, 6, 0, 1, 6, "ochre_froglight[axis=y]")
    m.stamper("gold_block", 4.9, .85, 1.15)
    m.draai("redstone_block", 0, 0, 4.9, .3, (.9, 0, 0), licht=True)
    m.draai("redstone_block", 0, 0, 4.9, .3, (-.9, 0, 0), licht=True)
    m.sfeer = [deel("heart", 1, .6, .4, 0, 1.6), deel("wax_on", 3, .6, .8, 2, 1.5)]
    m.langs = [deel("heart", 3, .3, .2, 0, .5), deel("totem_of_undying", 8, .1, .1, .2), geluid("entity.warden.heartbeat", .8, 1.5)]


# ── Etage 6: Drakenzaal ──
def nest(m):
    m.v(-2, -2, 1, -2, 2, 2, "muddy_mangrove_roots[axis=y]")
    m.v(-2, -2, 3, -2, 2, 3, "mangrove_roots")
    m.v(-1, -2, 1, -1, 2, 1, "muddy_mangrove_roots[axis=y]")
    m.v(-1, -2, 2, -1, 2, 2, "hay_block[axis=x]")
    for b, ei in ((-2, "turtle_egg[eggs=3]"), (-1, "sniffer_egg"), (1, "turtle_egg[eggs=4]"), (2, "sniffer_egg")):
        m.p(-1, b, 3, ei)
    m.p(-1, 0, 3, "dragon_egg")
    for b in (-2, 2):
        m.p(0, b, 1, "hay_block[axis=z]")
        m.v(-2, b, 4, -2, b, 6, "bone_block[axis=y]")                  # ribben als boog
        m.p(-1, b, 6, "bone_block[axis=z]")
    m.p(0, -2, 2, "turtle_egg[eggs=2]")
    m.v(-2, -1, 6, -2, 1, 6, "bone_block[axis=x]")
    m.v(-1, -1, 6, -1, 1, 6, "bone_block[axis=x]")
    m.p(-1, 0, 6, "shroomlight")
    m.p(-2, 0, 7, "bone_block[axis=z]")
    m.v(-2, -1, 4, -2, 1, 5, "red_nether_bricks")
    m.p(-2, 0, 5, "shroomlight")
    m.blok("dragon_wall_head", -1.3, 0, 5.1, 1.2, staat='facing:"south"')
    m.sfeer = [deel('falling_dust{block_state:"minecraft:hay_block"}', 3, .6, .2, 0, 1.3), deel("small_flame", 1, .5, .2, .01, 1)]


def warmtesteen(m):
    m.v(-1, -2, 1, 1, -2, 6, ["magma_block", "blackstone", "magma_block"])
    m.palen("polished_basalt[axis=y]", 1, 5, "blackstone_wall")
    m.p(-1, 2, 1, "magma_block")
    m.p(1, 2, 1, "magma_block")
    m.v(-1, -2, 6, 1, 2, 6, ["blackstone", "basalt[axis=x]"])
    m.v(0, -1, 6, 0, 1, 6, "magma_block")
    m.p(0, 0, 6, "shroomlight")
    m.p(0, 2, 6, "magma_block")
    m.p(0, 0, 7, "campfire[lit=true,facing=east]")
    m.p(-1, 2, 7, "lantern")
    m.p(1, 2, 7, "lantern")
    m.draai("magma_block", 0, 0, 4.8, .8, licht=True)
    m.draai("blackstone", 0, 0, 4.6, .35, (.8, 0, .2))
    m.draai("magma_block", 0, 0, 5, .3, (-.8, 0, -.2), licht=True)
    m.sfeer = [deel("lava", 1, .5, .1, 0, 2.2), deel(stof(1, .45, .1, 1.3), 5, .4, .7, 0, 1.3), deel("smoke", 2, .6, .2, .01, 1)]
    m.langs = [deel("small_flame", 12, .25, .25, .02), deel(stof(1, .5, .1, 1.4), 10, .3, .3), geluid("block.furnace.fire_crackle", .8, 1)]


def schubbenpoets(m):
    m.wand("dark_prismarine", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "prismarine_bricks")
    m.p(0, -2, 3, "sea_lantern")
    for a in (-1, 1):
        m.p(a, 2, 1, "dark_prismarine")
        m.v(a, 2, 2, a, 2, 5, "prismarine_wall")
        for b in range(-2, 3):                                         # schubbendak
            m.p(a, b, 6, "dark_prismarine_stairs[facing=%s]" % ("south" if a > 0 else "north"))
        m.p(a, 0, 5, "waxed_copper_chain[axis=y]")
    m.v(0, -2, 6, 0, 2, 6, "sea_lantern")
    m.v(0, -2, 7, 0, 2, 7, "dark_prismarine_slab[type=bottom]")
    m.slinger("sponge", .0, 4.1, .9, .45)
    m.ding("brush", 1, 1.6, 3.9, 1.1)
    m.ding("brush", -1, 1.6, 3.9, 1.1)
    m.sfeer = [deel("bubble_pop", 4, .5, .5, .02, 1.3), deel("falling_water", 2, .5, .1, 0, 2.4)]
    m.langs = [deel("splash", 12, .3, .2), deel("bubble_pop", 8, .3, .3, .03), geluid("item.brush.brushing.sand.complete", .5, 1.3)]


def vuuradem(m):
    m.wand("red_nether_bricks", 1, 7)
    m.v(0, -2, 1, 0, -2, 1, "netherrack")
    m.p(0, -2, 2, "fire[age=0]")
    m.v(0, -2, 3, 0, -2, 6, "magma_block")
    for a in (-1, 1):
        m.p(a, 2, 1, "netherrack")
        m.p(a, 2, 2, "fire[age=0]")                                    # twee vuurkorven
        m.p(a, -2, 7, "netherrack")
        m.v(a, -1, 6, a, 1, 6, "red_nether_bricks")
        m.p(a, 2, 6, "gold_block")
        m.v(a, 2, 4, a, 2, 5, "iron_chain[axis=y]")
    m.v(0, -1, 6, 0, 2, 6, "nether_bricks")
    m.p(0, 0, 6, "shroomlight")
    m.p(0, 2, 7, "gold_block")
    m.blok("dragon_wall_head", 0, -.55, 4.3, 2.1, staat='facing:"east"')
    m.sfeer = [deel("flame", 5, .5, .4, .02, 1.5), deel("large_smoke", 1, .4, .2, .01, 3), deel("dragon_breath", 2, .4, .2, .01, .6)]
    m.langs = [deel("flame", 26, .15, .4, .08, .5), deel("lava", 3, .1, .1), geluid("entity.blaze.shoot", .12, 1.1)]


def drakenzang(m):
    m.v(-1, -2, 1, 1, -2, 6, ["note_block", "amethyst_block"])
    m.p(0, -2, 3, "jukebox")
    m.p(0, -2, 4, "pearlescent_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "note_block")
        m.v(a, 2, 2, a, 2, 5, "amethyst_cluster[facing=up]" if a == 0 else "end_rod[facing=up]")
        m.v(a, -1, 6, a, 1, 6, "purple_concrete")
        m.p(a, 2, 6, "amethyst_block")
        m.p(a, 0, 5, "bell[attachment=ceiling,facing=east]")
        m.p(a, 2, 7, "amethyst_cluster[facing=up]")
    m.v(0, -1, 6, 0, 2, 6, "amethyst_block")
    m.p(0, 0, 6, "pearlescent_froglight[axis=y]")
    m.p(0, 2, 7, "jukebox")
    m.draai("music_disc_otherside", 0, 0, 4.8, .9, item=True, snel=True)
    m.ding("goat_horn", 0, 2.1, 5.4, 1.1)
    m.sfeer = [deel("note", 2, .7, .5, 1, 1.9), deel(stof(.75, .4, 1), 4, .6, .6, 0, 1.6)]
    m.langs = [deel("note", 6, .4, .3, 1, .5), deel(stof(.8, .4, 1, 1.3), 8, .3, .3), geluid("block.note_block.harp", .5, 1.2), geluid("block.note_block.flute", .25, 1.8)]


def oerdraak(m):
    m.wand("obsidian", 1, 7)
    m.v(0, -2, 2, 0, -2, 5, "crying_obsidian")
    m.p(0, -2, 3, "pearlescent_froglight[axis=x]")
    for a in (-1, 1):                                                  # ribben buigen over de band
        m.v(a, -1, 6, a, 1, 6, "bone_block[axis=x]")
        m.p(a, -2, 6, "bone_block[axis=y]")
        m.v(a, 2, 4, a, 2, 5, "bone_block[axis=y]")
        m.p(a, 2, 1, "obsidian")
        m.v(a, 2, 2, a, 2, 3, "end_rod[facing=up]")
        m.p(a, -1, 7, "purple_stained_glass")                          # vleugels
        m.p(a, 0, 7, "purple_stained_glass")
    m.v(0, -2, 7, 0, 1, 7, "bone_block[axis=x]")
    m.v(0, -1, 6, 0, 1, 6, "purple_stained_glass")
    m.p(0, 0, 6, "pearlescent_froglight[axis=y]")
    m.p(0, 2, 6, "bone_block[axis=x]")
    m.blok("dragon_wall_head", 0, 2.4, 6.7, 1.9, staat='facing:"east"', extra=",brightness:{sky:15,block:15}")
    m.draai("dragon_egg", 0, 0, 4.8, .75, licht=True)
    m.sfeer = [deel("dragon_breath", 5, .5, .5, .01, 1.4), deel("portal", 8, .6, .6, .4, 1.4), deel("reverse_portal", 3, .4, .4, .03, 2.3)]
    m.langs = ["data merge entity @s {Glowing:1b,glow_color_override:12597547}", deel("dragon_breath", 22, .2, .4, .04, .3),
               deel("end_rod", 6, .1, .1, .07), geluid("entity.ender_dragon.growl", .06, 1.7)]


MACHINES = {5: reeks(500, kleipers, steenbakker, armenzetter, oogvonk, zielgever, gouden_hart),
            6: reeks(600, nest, warmtesteen, schubbenpoets, vuuradem, drakenzang, oerdraak)}
