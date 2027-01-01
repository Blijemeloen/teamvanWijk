"""Aankleding van elke etage: vloer, licht, hoekpilaren en spullen langs de muren.

{f} in een blok wordt de kant waar de kamer ligt. Een stapel begint op de vloer.
"""
LADDER = [(-9, 4, "east"), (-9, -1, "east"), (-9, -6, "east"), (9, 5, "west"), (9, 0, "west"), (9, -6, "west"),
          (-4, -9, "south"), (-3, -9, "south"), (3, -9, "south"), (5, -9, "south"), (-4, 9, "north"), (-3, 9, "north"), (3, 9, "north"), (4, 9, "north")]
HANG = [(-4, 0), (4, 0), (0, -5), (0, 5)]


def stijl(vloer, lijn, hoek, hart, pilaar, licht, balk, lamp, stapels, hang=()):
    return dict(vloer=vloer, lijn=lijn, hoek=hoek, hart=hart, pilaar=pilaar, licht=licht, balk=balk, lamp=lamp, stapels=stapels, hang=hang)


STIJL = {
    1: stijl(["polished_andesite"] * 3 + ["stone_bricks"], "polished_deepslate", "chiseled_deepslate", None,
             "polished_deepslate", "shroomlight", "stripped_dark_oak_log", ("iron_chain[axis=y]", "lantern[hanging=true]"), []),
    2: stijl(["polished_tuff"] * 3 + ["tuff_bricks"], "waxed_cut_copper", "waxed_chiseled_copper", ("waxed_copper_block", "waxed_copper_bulb[lit=true]"),
             "waxed_cut_copper", "waxed_copper_bulb[lit=true]", "stripped_spruce_log", ("waxed_copper_chain[axis=y]", "waxed_copper_lantern[hanging=true]"),
             [["barrel[facing={f}]", "brewing_stand"], ["bookshelf", "bookshelf", "potted_warped_fungus"], ["cauldron"],
              ["crafting_table", "purple_candle[lit=true,candles=3]"], ["barrel[facing=up]", "potted_allium"]],
             [("waxed_copper_chain[axis=y]", "waxed_copper_lantern[hanging=true]")]),
    3: stijl(["moss_block"] * 3 + ["grass_block"], "stripped_oak_log[axis=y]", "verdant_froglight[axis=y]", ("moss_block", "verdant_froglight[axis=y]"),
             "stripped_oak_log[axis=y]", "ochre_froglight[axis=y]", "stripped_oak_log", ("iron_chain[axis=y]", "lantern[hanging=true]"),
             [["flowering_azalea_leaves[persistent=true]", "azalea_leaves[persistent=true]"], ["podzol", "fern"], ["moss_block", "flowering_azalea"],
              ["composter[level=7]", "red_tulip"], ["moss_block", "blue_orchid"], ["podzol", "sweet_berry_bush[age=3]"]],
             [("spore_blossom",), ("azalea_leaves[persistent=true]", "spore_blossom")]),
    4: stijl(["deepslate_tiles"] * 3 + ["cracked_deepslate_tiles"], "polished_blackstone", "chiseled_deepslate", ("polished_blackstone_bricks", "sea_lantern"),
             "polished_blackstone_bricks", "pearlescent_froglight[axis=y]", "stripped_dark_oak_log", ("iron_chain[axis=y]", "soul_lantern[hanging=true]"),
             [["smithing_table", "lightning_rod[facing=up]"], ["blast_furnace[facing={f},lit=true]", "blast_furnace[facing={f},lit=true]"], ["dark_oak_log[axis=y]", "lantern"],
              ["anvil[facing=north]"], ["chiseled_bookshelf[facing={f},slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]", "soul_lantern"]],
             [("iron_chain[axis=y]", "iron_chain[axis=y]", "soul_lantern[hanging=true]")]),
    5: stijl(["terracotta", "light_gray_terracotta", "terracotta"], "bricks", "waxed_copper_bulb[lit=true]", ("bricks", "redstone_lamp[lit=true]"),
             "bricks", "redstone_lamp[lit=true]", "stripped_jungle_log", ("waxed_copper_chain[axis=y]", "waxed_copper_lantern[hanging=true]"),
             [["iron_block", "carved_pumpkin[facing={f}]"], ["clay", "decorated_pot[facing={f}]"], ["waxed_copper_block", "waxed_copper_golem_statue[facing={f}]"],
              ["barrel[facing={f}]", "barrel[facing=up]"], ["packed_mud", "clay", "jack_o_lantern[facing={f}]"]],
             [("waxed_copper_chain[axis=y]", "waxed_copper_chain[axis=y]", "waxed_copper_lantern[hanging=true]")]),
    6: stijl(["polished_blackstone_bricks"] * 3 + ["cracked_polished_blackstone_bricks"], "red_nether_bricks", "gold_block", ("red_nether_bricks", "shroomlight"),
             "red_nether_bricks", "shroomlight", "stripped_crimson_stem", ("iron_chain[axis=y]", "lantern[hanging=true]"),
             [["gold_block", "lantern"], ["bone_block[axis=y]", "bone_block[axis=y]", "red_candle[lit=true,candles=3]"], ["raw_gold_block", "sniffer_egg"],
              ["magma_block", "gold_block"], ["hay_block[axis=y]", "turtle_egg[eggs=4]"]],
             [("iron_chain[axis=y]", "iron_chain[axis=y]", "lantern[hanging=true]")]),
    7: stijl(["smooth_sandstone"] * 3 + ["cut_sandstone"], "dark_oak_planks", "gold_block", ("cut_sandstone", "ochre_froglight[axis=y]"),
             "chiseled_sandstone", "ochre_froglight[axis=y]", "stripped_dark_oak_log", ("iron_chain[axis=y]", "lantern[hanging=true]"),
             [["bookshelf", "bookshelf", "yellow_candle[lit=true,candles=3]"], ["sand", "decorated_pot[facing={f}]"], ["dark_oak_log[axis=y]", "gold_block"],
              ["chiseled_bookshelf[facing={f},slot_1_occupied=true,slot_2_occupied=true,slot_5_occupied=true]", "lantern"], ["cartography_table", "yellow_candle[lit=true,candles=2]"]],
             [("iron_chain[axis=y]", "bell[attachment=ceiling,facing=north]")]),
    8: stijl(["blue_concrete", "black_concrete", "blue_concrete", "blue_terracotta"], "quartz_block", "sea_lantern", ("black_concrete", "sea_lantern"),
             "quartz_pillar[axis=y]", "sea_lantern", "stripped_pale_oak_log", ("end_rod[facing=down]", "end_rod[facing=down]"),
             [["quartz_block", "end_rod[facing=up]"], ["crying_obsidian", "amethyst_cluster[facing=up]"], ["black_concrete", "pearlescent_froglight[axis=y]"],
              ["lectern[facing={f}]"], ["quartz_block", "quartz_block", "end_rod[facing=up]"]],
             [("end_rod[facing=down]", "sea_lantern"), ("end_rod[facing=down]", "pearlescent_froglight[axis=y]")]),
}


def aankleden(t, nr):
    """Zet de spullen langs de muren en aan het plafond; het midden en de looproutes blijven vrij."""
    s = STIJL[nr]
    if s["hart"]:                            # medaillon in het midden van de vloer
        rand, midden = s["hart"]
        for x in range(-2, 3):
            for z in range(-2, 3):
                if 3 <= x * x + z * z <= 5:
                    t.zet(x, 0, z, rand)
        t.zet(0, 0, 0, midden)
    for i, (x, z, kant) in enumerate(LADDER if s["stapels"] else []):
        for y, blok in enumerate(s["stapels"][i % len(s["stapels"])], 1):
            t.zet(x, y, z, blok.replace("{f}", kant))
    for i, (x, z) in enumerate(HANG if s["hang"] else []):
        rij = s["hang"][i % len(s["hang"])]
        boven = 7 if z in (0, 5, -5) else 8
        for d, blok in enumerate(rij):
            t.zet(x, boven - d, z, blok)
