"""Machines van het Alchemielab, de Magische kas en de Runensmederij. Assen: zie machine_basis."""
from machine_basis import deel, geluid, reeks, stof


# ── Etage 2: Alchemielab ──
def flessenvuller(m):
    m.v(-2, -2, 1, -2, 2, 6, "waxed_cut_copper")
    m.v(-1, -2, 1, -1, 2, 1, "waxed_cut_copper")
    for b in (-2, 2):
        m.v(-1, b, 2, -1, b, 6, "waxed_copper_block")
        m.p(-1, b, 7, "waxed_copper_bulb[lit=true]")
    m.v(-1, -1, 4, -1, 1, 6, "blue_stained_glass")
    m.v(-2, -1, 3, -2, 1, 6, ["light_blue_stained_glass", "sea_lantern"])
    m.v(-1, -1, 7, -1, 1, 7, "waxed_cut_copper_slab[type=bottom]")
    m.v(0, -1, 6, 0, 1, 6, "waxed_copper_block")                       # tuit boven de band
    m.p(0, 0, 5, "hopper[facing=down]")
    m.v(0, -2, 1, 0, -2, 6, "waxed_copper_block")
    m.p(0, -2, 4, "waxed_copper_bulb[lit=true]")
    m.sfeer = [deel("dripping_water", 3, .1, .1, 0, 2.4), deel("bubble_pop", 2, .5, .3, .01, 2.5)]


def kruidenstrooier(m):
    m.palen("stripped_birch_log[axis=y]", 1, 5, "birch_fence")
    m.p(-1, 2, 1, "composter[level=8]")
    m.p(1, 2, 1, "composter[level=8]")
    m.wand("moss_block", 1, 5)
    m.v(0, -2, 2, 0, -2, 4, "hay_block[axis=y]")
    m.v(-1, -2, 6, 1, 2, 6, ["moss_block", "moss_block", "azalea_leaves[persistent=true]"])
    m.p(0, 0, 6, "verdant_froglight[axis=y]")
    for a, b, bloem in ((-1, 2, "fern"), (1, 2, "allium"), (0, 2, "oxeye_daisy"), (-1, 0, "flowering_azalea"), (1, -1, "fern"), (1, 1, "cornflower")):
        m.p(a, b, 7, bloem)
    m.draai("flowering_azalea_leaves", 0, 0, 4.9, .9)
    m.draai("azalea_leaves", 0, 0, 4.9, .45, (.75, .1, 0))
    m.draai("azalea_leaves", 0, 0, 4.9, .45, (-.75, -.1, 0))
    m.sfeer = [deel("falling_spore_blossom", 5, .5, .1, 0, 2.3), deel("composter", 2, .4, .4, 0, 1)]
    m.langs = [deel("composter", 14, .3, .3), deel("happy_villager", 4, .3, .3), geluid("block.composter.fill_success", .35, 1.3)]


def borrelketel(m):
    for a in (-1, 1):
        m.v(a, -2, 1, a, -2, 4, "polished_basalt[axis=y]")
        m.v(a, 2, 1, a, 2, 3, "polished_blackstone_wall")
    m.p(0, -2, 1, "netherrack")
    m.p(0, -2, 2, "campfire[lit=true,facing=east]")
    m.p(0, -2, 3, "magma_block")
    for h in (4, 5, 6):                                                # de ketel zelf
        for a in range(-1, 2):
            for b in range(-2, 3):
                rand = abs(a) == 1 or abs(b) == 2
                if h == 4:
                    m.p(a, b, h, "shroomlight" if (a, b) == (0, 0) else "gray_concrete" if rand else "black_concrete")
                elif rand:
                    m.p(a, b, h, "black_concrete" if h == 5 else "polished_blackstone_slab[type=bottom]")
                else:
                    m.p(a, b, h, "shroomlight" if h == 5 else "orange_stained_glass")
    m.p(0, 2, 5, "shroomlight")
    m.p(-1, 2, 5, "orange_stained_glass")
    m.p(1, 2, 5, "orange_stained_glass")
    m.blok("orange_stained_glass", 0, .4, 7.2, .55)
    m.blok("orange_stained_glass", .3, -.6, 7.5, .35)
    m.sfeer = [deel("lava", 1, .4, 0, 0, 4.6), deel(stof(1, .55, .1, 1.5), 5, .5, .3, 0, 4.9), deel("campfire_cosy_smoke", 1, .4, .1, .01, 4.8)]
    m.langs = [deel("dripping_honey", 10, .3, .1, 0, 1.4), deel(stof(1, .55, .1, 1.3), 12, .3, .3), geluid("block.brewing_stand.brew", .35, 1.2)]


def kleurmenger(m):
    for a, kl in ((-1, "red"), (0, "yellow"), (1, "blue")):            # drie buizen met verf
        m.v(a, -2, 1, a, -2, 5, f"{kl}_stained_glass")
        m.p(a, -2, 1, f"{kl}_concrete")
        m.p(a, -2, 6, f"{kl}_concrete")
        m.v(a, -1, 6, a, 1, 6, f"{kl}_concrete")
        m.p(a, 2, 6, f"{kl}_stained_glass")
        m.p(a, 2, 7, f"{kl}_candle[lit=true,candles=3]")
    m.p(0, 0, 6, "sea_lantern")
    for a in (-1, 1):
        m.p(a, 2, 1, "smooth_quartz")
        m.v(a, 2, 2, a, 2, 5, "iron_chain[axis=y]")
    m.draai("red_concrete", 0, 0, 4.8, .5, (.7, 0, 0), snel=True, licht=True)
    m.draai("yellow_concrete", 0, 0, 4.8, .5, (-.35, 0, .6), snel=True, licht=True)
    m.draai("blue_concrete", 0, 0, 4.8, .5, (-.35, 0, -.6), snel=True, licht=True)
    m.sfeer = [deel(stof(1, .2, .2), 2, .5, .3, 0, 2.3), deel(stof(1, .9, .2), 2, .5, .3, 0, 2.3), deel(stof(.3, .4, 1), 2, .5, .3, 0, 2.3)]
    m.langs = [deel(stof(.95, .25, .8, 1.5), 14, .3, .3), deel(stof(.3, .6, 1, 1.2), 8, .3, .3), geluid("item.bottle.fill", .4, 1.3)]


def geestenfilter(m):
    m.wand("warped_wart_block", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "cyan_stained_glass")
    m.p(0, -2, 3, "sea_lantern")
    m.palen("stripped_warped_stem[axis=y]", 1, 5, "warped_fence")
    m.p(-1, 2, 1, "warped_planks")
    m.p(1, 2, 1, "warped_planks")
    m.plaat("warped_planks", 6)
    for a in (-1, 1):
        for b in (-1, 1):
            m.p(a, b, 5, "soul_lantern[hanging=true]")
        m.p(a, 2, 7, "soul_lantern")
    m.p(0, 0, 6, "sea_lantern")
    m.v(0, -1, 7, 0, 1, 7, "warped_slab[type=bottom]")
    m.blok("light_blue_stained_glass", 0, 0, 2.75, 1.25)               # het product schuift door dit filter heen
    m.draai("white_stained_glass", 0, 0, 4.6, .5, (.5, 0, 0))
    m.draai("white_stained_glass", 0, 0, 4.6, .4, (-.5, .2, 0))
    m.sfeer = [deel("soul", 1, .5, .3, .02, .8), deel("warped_spore", 8, .6, .8, 0, 1)]
    m.langs = [deel("soul", 5, .2, .3, .04), deel("soul_fire_flame", 8, .2, .2, .03), geluid("particle.soul_escape", .6, 1.3)]


def gouden_kurk(m):
    m.wand("gold_block", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "raw_gold_block")
    m.p(0, -2, 3, "ochre_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "chiseled_quartz_block")
        m.v(a, 2, 2, a, 2, 5, "end_rod[facing=up]")
        m.p(a, 2, 6, "gold_block")
        m.v(a, -1, 6, a, 1, 6, "quartz_block")
        m.p(a, 2, 7, "ochre_froglight[axis=y]")
    m.v(0, -1, 6, 0, 2, 6, "gold_block")
    m.p(0, 0, 7, "gold_block")
    m.p(0, 2, 7, "bell[attachment=floor,facing=east]")
    m.stamper("gold_block", 4.9, .9, 1.2)
    m.blok("stripped_birch_log", 0, 0, 5.5, .6, staat='axis:"y"')
    m.sfeer = [deel("wax_on", 3, .6, .8, 2, 1.5), deel(stof(1, .84, .2), 4, .5, .8, 0, 1.5)]
    m.langs = [deel("wax_on", 12, .3, .3, 4), deel("totem_of_undying", 6, .1, .1, .15), geluid("block.note_block.bell", .35, 1.4)]


# ── Etage 3: Magische kas ──
def zaadbed(m):
    m.v(-2, -2, 1, -2, 2, 3, "moss_block")
    m.v(-2, -2, 4, -2, 2, 5, ["flowering_azalea_leaves[persistent=true]", "azalea_leaves[persistent=true]"])
    m.v(-1, -2, 1, -1, 2, 1, "stripped_oak_log[axis=x]")
    m.v(-1, -2, 2, -1, 2, 2, "rooted_dirt")
    for b, plant in ((-2, "torchflower"), (-1, "fern"), (0, "flowering_azalea"), (1, "pink_tulip"), (2, "torchflower")):
        m.p(-1, b, 3, plant)
    for b in (-2, 2):
        m.v(0, b, 1, 0, b, 1, "moss_block")
        m.p(0, b, 2, "azalea" if b < 0 else "moss_carpet")
    m.v(-1, -1, 6, 0, 1, 6, "stripped_oak_log[axis=z]")
    m.p(0, 0, 6, "verdant_froglight[axis=y]")
    m.p(0, 0, 5, "spore_blossom")
    m.v(-2, -2, 6, -2, 2, 6, "flowering_azalea_leaves[persistent=true]")
    m.sfeer = [deel("falling_spore_blossom", 3, .4, .2, 0, 2), deel("composter", 2, .8, .3, 0, 1)]


def feeenregen(m):
    m.palen("cherry_log[axis=y]", 1, 5, "cherry_fence")
    m.wand("light_blue_stained_glass", 2, 4)
    m.p(0, -2, 3, "pearlescent_froglight[axis=x]")
    m.v(-1, -2, 1, 1, -2, 1, "moss_block")
    m.p(-1, 2, 1, "cherry_planks")
    m.p(1, 2, 1, "cherry_planks")
    m.plaat("white_wool", 6)                                           # een regenwolk
    for a, b in ((0, 0), (-1, 1), (1, -1)):
        m.p(a, b, 6, "pearlescent_froglight[axis=y]")
    m.v(-1, -1, 7, 1, 1, 7, ["white_wool", "pink_wool"])
    m.v(0, -1, 5, 0, 1, 5, "white_stained_glass")
    m.p(0, 2, 7, "white_wool")
    m.draai("pink_petals", 0, 0, 4.3, .9, (.5, 0, 0), 'flower_amount:"4"')
    m.sfeer = [deel("falling_water", 8, .6, .1, 0, 2.4), deel("cherry_leaves", 2, .8, .2, 0, 2.2), deel("firefly", 2, .8, .6, 0, 1)]
    m.langs = [deel("splash", 12, .3, .2), deel(stof(1, .7, .9), 10, .3, .3), geluid("block.amethyst_block.chime", .4, 1.8)]


def zonnelamp(m):
    m.wand("waxed_cut_copper", 1, 6)
    m.v(-1, -2, 3, 1, -2, 5, "yellow_stained_glass")
    m.p(0, -2, 4, "shroomlight")
    for a in (-1, 1):
        m.p(a, 2, 1, "waxed_cut_copper")
        m.v(a, 2, 2, a, 2, 5, "lightning_rod[facing=up]")
        m.p(a, 2, 6, "waxed_copper_block")
        m.v(a, -1, 6, a, 1, 6, "waxed_copper_block")
    m.v(0, -1, 6, 0, 2, 6, "yellow_concrete")
    m.v(-1, 0, 6, 1, 0, 6, "yellow_concrete")
    m.p(0, 0, 6, "ochre_froglight[axis=y]")
    m.p(0, 0, 7, "waxed_copper_bulb[lit=true]")
    m.p(0, 2, 7, "sunflower[half=lower]")
    m.draai("glowstone", 0, 0, 4.8, .85, licht=True)
    for i, (x, z) in enumerate(((.95, 0), (-.95, 0), (0, .95), (0, -.95))):
        m.draai("yellow_concrete", 0, 0, 4.8, .25, (x, 0, z), licht=True)
    m.sfeer = [deel(stof(1, .9, .3, 1.3), 6, .4, .7, 0, 1.4), deel("end_rod", 1, .4, .5, .01, 1.6)]
    m.langs = [deel(stof(1, .85, .2, 1.5), 16, .25, .4), deel("small_flame", 5, .2, .2, .02), geluid("block.copper_bulb.turn_on", .5, 1.3)]


def groeispreuk(m):
    m.v(-1, -2, 1, 1, -2, 5, ["bookshelf", "bookshelf", "moss_block"])
    m.p(0, -2, 3, "verdant_froglight[axis=x]")
    for a in (-1, 1):
        m.p(a, 2, 1, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]")
        m.v(a, 2, 2, a, 2, 5, "mossy_stone_brick_wall")
        m.v(a, -2, 6, a, 2, 6, "moss_block")
        m.p(a, 2, 7, "flowering_azalea")
        m.p(a, 1, 5, "vine[south=true]" if a < 0 else "vine[north=true]")
    m.v(0, -2, 6, 0, 2, 6, "lime_stained_glass")
    m.p(0, 0, 6, "verdant_froglight[axis=y]")
    m.p(0, 0, 7, "enchanting_table")
    m.draai("emerald_block", 0, 0, 4.9, .6, licht=True)
    m.draai("enchanted_book", 0, 0, 4.9, .7, item=True)
    m.sfeer = [deel("enchant", 8, .6, .6, .5, 2.6), deel("happy_villager", 2, .6, .6, 0, 1)]
    m.langs = [deel("happy_villager", 14, .3, .3), deel("enchant", 15, .3, .4, .8, .6), geluid("block.enchantment_table.use", .35, 1.4)]


def maanbloesem(m):
    m.palen("pale_oak_log[axis=y]", 1, 6, "pale_oak_fence")
    m.p(-1, 2, 1, "pale_moss_block")
    m.p(1, 2, 1, "pale_moss_block")
    m.wand("blue_concrete", 2, 5)
    m.v(-1, -2, 1, 1, -2, 1, "pale_moss_block")
    m.v(-1, -2, 4, 0, -2, 5, "pearlescent_froglight[axis=x]")          # maansikkel
    m.p(0, -2, 5, "blue_concrete")
    m.p(0, -2, 3, "pearlescent_froglight[axis=x]")
    m.plaat("pale_oak_leaves[persistent=true]", 6)
    m.p(0, 0, 6, "pearlescent_froglight[axis=y]")
    for a, b in ((-1, 1), (1, 0), (0, 2), (1, -1)):
        m.p(a, b, 5, "pale_hanging_moss[tip=true]")
    for a, b in ((-1, 2), (0, 1), (1, 2), (0, 2)):
        m.p(a, b, 7, "open_eyeblossom" if a else "pale_moss_carpet")
    m.draai("pearlescent_froglight", 0, 0, 4.8, .7, licht=True)
    m.draai("open_eyeblossom", 0, 0, 4.5, .8, (.8, 0, 0))
    m.draai("open_eyeblossom", 0, 0, 4.5, .8, (-.8, 0, 0))
    m.sfeer = [deel("pale_oak_leaves", 1, .8, .2, 0, 2.5), deel("firefly", 3, .8, .8, 0, 1.4), deel("glow", 1, .5, .6, .02, 1.5)]
    m.langs = [deel("glow", 10, .25, .3, .05), deel(stof(.7, .75, 1, 1.2), 10, .3, .3), geluid("block.amethyst_block.resonate", .4, 1.6)]


def levensboom(m):
    m.v(-1, -2, 1, 1, -2, 5, "cherry_wood[axis=y]")
    m.v(0, -2, 2, 0, -2, 4, "shroomlight")
    m.p(0, -2, 3, "creaking_heart[axis=y]")
    for a in (-1, 1):
        m.p(a, 2, 1, "moss_block")
        m.v(a, 2, 2, a, 2, 5, "cherry_fence")
        m.v(a, -1, 5, a, -1, 5, "cherry_wood[axis=x]")
        m.p(a, 1, 5, "cherry_leaves[persistent=true]")
    m.v(-1, -2, 6, 1, 2, 7, ["cherry_leaves[persistent=true]"] * 5 + ["flowering_azalea_leaves[persistent=true]"])
    m.v(0, -1, 6, 0, 0, 6, "cherry_wood[axis=x]")
    for a, b in ((0, 1), (-1, 2), (1, 2), (0, 0)):
        m.p(a, b, 6, "shroomlight")
    m.draai("golden_apple", 0, 0, 4.9, .9, item=True)
    m.blok("pink_petals", -1, 2, 2.5, .9, staat='flower_amount:"4"')
    m.blok("pink_petals", 1, 2, 2.5, .9, staat='flower_amount:"4"')
    m.sfeer = [deel("cherry_leaves", 4, 1, .3, 0, 3), deel("heart", 1, .8, .5, 0, 2), deel("end_rod", 1, .6, .8, .01, 1.5)]
    m.langs = [deel("heart", 2, .3, .3, 0, .4), deel("cherry_leaves", 12, .5, .3, 0, 1), deel("totem_of_undying", 6, .1, .2, .15),
               geluid("block.respawn_anchor.charge", .2, 1.7)]


# ── Etage 4: Runensmederij ──
def houtsnijder(m):
    m.v(-2, -2, 1, -2, 2, 6, "dark_oak_log[axis=x]")
    m.v(-1, -2, 1, -1, 2, 2, "spruce_log[axis=x]")
    m.v(-1, -2, 3, -1, 0, 3, "birch_log[axis=x]")
    for b in (-2, 2):
        m.v(-1, b, 3, -1, b, 6, "stripped_spruce_log[axis=y]")
        m.p(0, b, 1, "spruce_planks")
        m.p(-1, b, 7, "lantern")
    m.v(-1, -1, 6, 0, 1, 6, "stripped_spruce_log[axis=x]")
    m.p(0, 0, 6, "iron_block")
    m.v(-1, 0, 4, -1, 1, 5, "iron_bars")
    m.draai("stonecutter", 0, 0, 4.9, .95, snel=True, staat='facing:"north"')
    m.p(0, -2, 2, "smithing_table")
    m.ding("iron_axe", -1, 2.55, 4.6, 1.3)
    m.sfeer = [deel('block{block_state:"minecraft:oak_planks"}', 6, .4, .2, 0, .8), deel("white_ash", 4, .6, .5, 0, 1)]


def staafbuiger(m):
    m.wand("deepslate_bricks", 1, 6)
    m.v(0, -2, 2, 0, -2, 4, "blast_furnace[facing=east,lit=true]")
    for a in (-1, 1):
        m.p(a, 2, 1, "iron_block")
        m.v(a, 2, 2, a, 2, 5, "iron_chain[axis=y]")
        m.v(a, -2, 6, a, 2, 6, "iron_block")
        m.v(a, -1, 5, a, 1, 5, "anvil[facing=east]")
    m.v(0, -2, 6, 0, 2, 6, "deepslate_tiles")
    m.p(0, 2, 6, "redstone_lamp[lit=true]")
    m.p(0, 0, 7, "iron_block")
    m.blok("iron_block", 0, 0, 5.4, .5)
    m.stamper("smooth_stone", 4.7, 1.1, 1.25)
    m.sfeer = [deel("crit", 3, .5, .4, .1, 1.2), deel("smoke", 2, .5, .2, .01, 4.8)]
    m.langs = [deel("crit", 14, .2, .2, .3), deel("small_flame", 4, .2, .1, .02), geluid("block.grindstone.use", .15, 1.5)]


def runengraveur(m):
    m.wand("chiseled_deepslate", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "lapis_block")
    m.p(0, -2, 3, "sea_lantern")
    for a in (-1, 1):
        m.v(a, 2, 1, a, 2, 1, "chiseled_deepslate")
        m.v(a, 2, 2, a, 2, 5, "deepslate_tile_wall")
        m.p(a, 2, 6, "chiseled_deepslate")
        m.p(a, 2, 7, "soul_torch")
        m.v(a, -1, 6, a, 1, 6, "deepslate_tiles")
    m.v(0, -1, 6, 0, 2, 6, "lapis_block")
    m.p(0, 0, 6, "sea_lantern")
    for i, (x, z) in enumerate(((.8, 0), (-.8, 0), (0, .8), (0, -.8))):    # zwevende runenstenen
        m.draai("chiseled_deepslate" if i % 2 else "lapis_block", 0, 0, 4.6, .4, (x, .15 * (-1) ** i, z), licht=True)
    m.sfeer = [deel("enchant", 10, .5, .5, .5, 2.6), deel("glow_squid_ink", 1, .5, .6, .01, 1.5)]
    m.langs = [deel("enchant", 20, .2, .3, 1, .7), deel(stof(.25, .45, 1, 1.3), 12, .3, .3), geluid("block.enchantment_table.use", .35, 1.7)]


def edelsteenzetter(m):
    m.wand("polished_deepslate", 1, 6)
    for a, blok in ((-1, "emerald_block"), (0, "diamond_block"), (1, "redstone_block")):
        m.v(a, -2, 2, a, -2, 3, blok)
        m.p(a, 2, 6, blok)
        m.p(a, -2, 5, "sea_lantern" if a == 0 else blok)
    for a in (-1, 1):
        m.p(a, 2, 1, "polished_deepslate")
        m.v(a, 2, 2, a, 2, 5, "polished_deepslate_wall")
        m.v(a, -1, 6, a, 1, 6, "polished_deepslate")
        m.p(a, 2, 7, "amethyst_cluster[facing=up]")
    m.v(0, -1, 6, 0, 1, 6, "gold_block")
    m.p(0, 2, 7, "gold_block")
    m.blok("iron_chain", 0, 0, 5.3, .9, staat='axis:"y"')
    m.stamper("diamond_block", 4.5, .6, 1.1)
    m.sfeer = [deel("end_rod", 1, .5, .6, .01, 1.5), deel(stof(.3, 1, .9), 4, .6, .6, 0, 1.2)]
    m.langs = [deel(stof(.2, 1, .4, 1.2), 6, .3, .3), deel(stof(1, .2, .2, 1.2), 6, .3, .3), deel(stof(.3, .9, 1, 1.2), 6, .3, .3),
               geluid("block.amethyst_cluster.place", .6, 1.5)]


def bliksemlader(m):
    m.wand("waxed_oxidized_cut_copper", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "light_blue_stained_glass")
    m.p(0, -2, 3, "sea_lantern")
    for a in (-1, 1):                                                  # twee spoelen
        m.p(a, 2, 1, "waxed_copper_block")
        m.v(a, 2, 2, a, 2, 4, "lightning_rod[facing=up]")
        m.p(a, 2, 5, "waxed_copper_bulb[lit=true]")
        m.v(a, -2, 6, a, 2, 6, "waxed_cut_copper")
        m.v(a, -1, 5, a, 1, 5, "lightning_rod[facing=down]")
        m.p(a, 2, 7, "lightning_rod[facing=up,powered=true]")
    m.v(0, -2, 6, 0, 2, 6, "waxed_oxidized_copper_grate")
    m.p(0, 0, 6, "sea_lantern")
    m.p(0, 0, 7, "redstone_lamp[lit=true]")
    m.draai("light_blue_stained_glass", 0, 0, 4.7, .8, snel=True, licht=True)
    m.draai("sea_lantern", 0, 0, 4.7, .45, snel=True, licht=True)
    m.sfeer = [deel("electric_spark", 10, .8, .9, .3, 1.8), deel("electric_spark", 4, .3, .2, .1, 2.6)]
    m.langs = [deel("electric_spark", 24, .2, .6, .8, .5), deel(stof(.6, .9, 1, 1.4), 8, .1, .8, 0, .9), geluid("block.copper_bulb.turn_on", .6, 1.7),
               geluid("block.beacon.power_select", .08, 2)]


def meesterzegel(m):
    m.wand("polished_blackstone_bricks", 1, 6)
    m.v(0, -2, 2, 0, -2, 5, "red_concrete")
    m.p(0, -2, 3, "gold_block")
    m.p(0, -2, 4, "ochre_froglight[axis=x]")
    for a in (-1, 1):
        m.v(a, -2, 1, a, -2, 6, "gilded_blackstone")
        m.p(a, 2, 1, "gold_block")
        m.v(a, 2, 2, a, 2, 5, "polished_blackstone_brick_wall")
        m.p(a, 2, 6, "gold_block")
        m.v(a, -1, 6, a, 1, 6, "polished_blackstone_bricks")
        m.p(a, 2, 7, "red_candle[lit=true,candles=3]")
    m.v(0, -1, 6, 0, 1, 6, "red_nether_bricks")
    m.p(0, 2, 6, "chiseled_polished_blackstone")
    m.p(0, 0, 7, "gold_block")
    m.blok("red_concrete", 0, 0, 5.5, .6)
    m.stamper("chiseled_polished_blackstone", 4.75, 1.15, 1.35)
    m.blok("gold_block", 0, 1.9, 7.3, .7)
    m.sfeer = [deel("dripping_lava", 1, .5, .1, 0, 2.5), deel(stof(1, .3, .2), 4, .5, .6, 0, 1.4), deel("enchant", 4, .5, .5, .4, 2.5)]
    m.langs = [deel(stof(1, .2, .15, 1.6), 16, .3, .15), deel("wax_on", 6, .3, .2, 3), geluid("block.smithing_table.use", .3, 1.1)]


MACHINES = {2: reeks(200, flessenvuller, kruidenstrooier, borrelketel, kleurmenger, geestenfilter, gouden_kurk),
            3: reeks(300, zaadbed, feeenregen, zonnelamp, groeispreuk, maanbloesem, levensboom),
            4: reeks(400, houtsnijder, staafbuiger, runengraveur, edelsteenzetter, bliksemlader, meesterzegel)}
