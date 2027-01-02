"""Alle stralen: hoe ze eruitzien, welk spoor ze achterlaten, wat er gebeurt als ze raken en hoe ze klinken.

uiterlijk = (stijl, kleur, lichte kleur, tweede kleur, glas voor wie geen texture pack heeft). De stijlen staan in straalplaatjes.py.
"""
import feniksmodel
from straalvormen import GEEN, boog, buis, bundel, deel, echt, kaal, mooi, quat, spiraal, stof, stoot, stuk, vuur

VONK = lambda n=1, v=.12: deel("electric_spark", spreid=v, snel=.05, n=n)
ITEM = lambda naam, plek="~ ~ ~", s=.03, snel=.03, n=1: f'particle item{{item:"minecraft:{naam}"}} {plek} {s} {s} {s} {snel} {n} force'
BLAD = lambda kleur, plek="~ ~ ~", s=.18, n=2: f"particle tinted_leaves{{color:{[round(int(kleur[i:i + 2], 16) / 255, 2) for i in (0, 2, 4)] + [1.0]}}} {plek} {s} {s} {s} 0 {n} force"
LICHAAM = "~ ~1 ~"
VORM = {}


def soort(id_, uiterlijk, spoor=(), klap=(), raak=(), klank=(), klapklank=(), voorop=None, extra=(), slag=None, kop=1.25, dik=1.15, lang=9.6, kleuren=None, stipjes=True):
    """Zet een straal in de lijst. voorop = (voorwerp, maat) dat vooraan meevliegt; extra = onderdelen vanaf nummer 5."""
    stijl, kleur, licht, tweede, glas = uiterlijk
    punt = stuk(4, echt(voorop[0]), (0, 0, .1), (voorop[1],) * 3, vrij=True) if voorop else stuk(4, kaal("nether_star"), (0, 0, 0), (.55,) * 3, vrij=True)
    basis = [stof(licht, .55, spreid=.16), stof(kleur, .8, spreid=.1)] if stipjes else []
    VORM[id_] = {
        "stijl": stijl, "licht": licht, "tweede": tweede, "glas": glas, "basis": kleur, "kleur": kleuren or [kleur, tweede], "kop": f'billboard:"center",{mooi("kop_" + id_)}', "kopmaat": kop,
        "staart": [bundel(1, id_, lang, dik), buis(2, f"{glas}_stained_glass", .17), buis(3, "white_concrete", .06), punt, *extra], "slag": slag or {}, "spoor": [*basis, *spoor],
        "klap": [stof(kleur, 1.1, spreid=.3, n=12), deel("electric_spark", spreid=.1, snel=.5, n=10), *klap], "raak": [stof(kleur, 1.2, LICHAAM, .4, 16), deel("electric_spark", LICHAAM, .2, .6, 14), *raak],
        "klank": list(klank) or [("entity.illusioner.cast_spell", .7, 1.7), ("block.amethyst_block.chime", .8, 1.2)], "klapklank": list(klapklank) or [("block.amethyst_cluster.break", .9, 1.3), ("entity.firework_rocket.blast", .5, 1.6)]}


# ── Gewoon ───────────────────────────────────────────────────
KNAL = [("entity.breeze.shoot", .6, 1.5), ("item.trident.thunder", .18, 2)]
for id_, kleur, licht, tweede, glas in (("smaragd", "20ff50", "c8ffd0", "a0ff40", "lime"), ("robijn", "ff2030", "ffc0b0", "ff7040", "red"), ("saffier", "3070ff", "c0e0ff", "40d0ff", "blue"), ("goud", "ffc820", "fff4c0", "ff9010", "yellow"),
                                        ("amethist", "b040ff", "f0c8ff", "ff60e0", "purple")):
    soort(id_, ("glad", kleur, licht, tweede, glas), spoor=[VONK()], klank=KNAL)

# ── Bijzonder en beter: de eerste versie van deze lijst staat vast, nieuwe komen er achteraan bij ──
soort("vuurslang", ("slang", "ff5a10", "ffe080", "ffb020", "orange"), spoor=[vuur(spreid=.1, maat=1.1), *spiraal([(lambda q: vuur(q, .02, 1, .9), 0), (lambda q: vuur(q, .02, 1, .9), 180)], .42)], klap=[vuur(spreid=.5, n=35, maat=1.9), deel("lava", n=5)], dik=1.5,
      raak=[vuur(LICHAAM, .5, 40, 1.8), *boog(lambda q: vuur(q, .05, 2), 1.3, 14, .5), deel("campfire_cosy_smoke", "~ ~1.6 ~", .2, .02, 6)], klank=[("item.firecharge.use", .9, 1.3), ("entity.blaze.shoot", .5, 1.5)], klapklank=[("block.fire.extinguish", .6, 1.5), ("entity.blaze.hurt", .5, 1.6)])
soort("vorst", ("vlok", "70e0ff", "ffffff", "b0f0ff", "light_blue"), spoor=[deel("snowflake", spreid=.1, snel=.01, n=2)], klap=[deel("snowflake", spreid=.3, snel=.12, n=45), 'particle block{block_state:"minecraft:ice"} ~ ~ ~ .2 .2 .2 0 25 force'],
      raak=[deel("snowflake", LICHAAM, .5, .06, 50), "function wt:fx/ijs", "effect give @s slowness 1 3 true"], klank=[("block.glass.break", .5, 1.8), ("entity.player.hurt_freeze", .6, 1.5)], klapklank=[("block.glass.break", 1, 1.3)])
soort("slijm", ("drup", "60e040", "e0ffb0", "30a020", "lime"), voorop=("slime_ball", .7), spoor=[deel("item_slime", spreid=.12), ITEM("slime_ball")], klap=[deel("item_slime", spreid=.4, n=40), stof("60e040", 2, spreid=.4, n=14)],
      raak=[deel("item_slime", LICHAAM, .5, 0, 60), "function wt:fx/slijm", "effect give @s jump_boost 2 3 true"], klank=[("entity.slime.attack", 1, 1.3), ("entity.slime.jump", .8, 1.5)], klapklank=[("entity.slime.squish", 1, .9), ("block.slime_block.break", 1, .8)])
soort("bliksem", ("knetter", "ffe840", "ffffff", "60b0ff", "yellow"), dik=1.5, kop=1.6, spoor=[VONK(3, .2)], klap=[deel("electric_spark", spreid=.3, snel=.8, n=60), deel("firework", n=10, snel=.1)], raak=[deel("electric_spark", LICHAAM, .4, .9, 70), "function wt:fx/bliksem"],
      klank=[("item.trident.thunder", .25, 1.9), ("entity.bee.sting", .7, 1.9)], klapklank=[("entity.lightning_bolt.impact", .5, 1.6), ("item.trident.thunder", .3, 1.5)])
soort("bloesem", ("blad", "ff8ad0", "ffe0f4", "ff60b0", "pink"), spoor=[deel("cherry_leaves", spreid=.2, n=2)], klap=[deel("cherry_leaves", spreid=.7, n=45), stof("ff8ad0", 1.6, spreid=.5, n=20)], raak=[deel("cherry_leaves", "~ ~2 ~", .8, 0, 60), "function wt:fx/bloemen"],
      klank=[("block.cherry_leaves.break", 1, 1), ("block.amethyst_block.chime", 1, 1.6)], klapklank=[("block.flowering_azalea.break", 1, 1.1), ("block.amethyst_block.chime", 1, .9)])
soort("bubbel", ("kralen", "40d8ff", "e0fbff", "a0f4ff", "light_blue"), spoor=[deel("bubble_pop", spreid=.2, n=2), deel("splash", spreid=.1, n=2)], klap=[deel("bubble_pop", spreid=.5, snel=.02, n=50), deel("splash", spreid=.4, n=60)],
      raak=[deel("bubble_pop", LICHAAM, .7, .02, 60), "function wt:fx/bubbel", "effect give @s levitation 1 2 true", "effect give @s slow_falling 2 0 true"], klank=[("entity.dolphin.splash", .5, 1.6), ("block.bubble_column.bubble_pop", 1, 1.3)],
      klapklank=[("block.bubble_column.upwards_inside", 1, 1.4), ("entity.fishing_bobber.splash", .6, 1.5)])
RB = ["ff3030", "ff9020", "ffee30", "40f050", "30b0ff", "5050ff", "d050ff"]
soort("regenboog", ("regenboog", "ffffff", "ffffff", "ffe060", "white"), kleuren=RB, dik=1.5, kop=1.6, stipjes=False, spoor=[stof(c, .8, f"^ ^{.3 - .1 * i:.1f} ^", .05) for i, c in enumerate(RB)], klap=[stof(c, 1.8, spreid=.6, n=9) for c in RB] + [deel("firework", n=30, snel=.18)],
      raak=[regel for i, c in enumerate(RB) for regel in boog(lambda q, c=c: stof(c, 1.3, q), .9 + .14 * i, 8, .25 * i + .2)] + [deel("firework", LICHAAM, .2, .25, 40), "effect give @s glowing 2 0 true"],
      klank=[("block.amethyst_block.resonate", 1, 1.6), ("entity.allay.item_given", .9, 1.3)], klapklank=[("entity.firework_rocket.twinkle", 1, 1.2), ("entity.firework_rocket.blast", .8, 1.4)])
soort("kip", ("veer", "ffe8a0", "ffffff", "ff5040", "yellow"), voorop=("egg", .8), kleuren=["fff6d8", "ff5040"], spoor=[ITEM("feather"), deel("cloud", spreid=.05, snel=.01)], klap=[ITEM("feather", s=.2, snel=.16, n=30), deel("egg_crack", spreid=.3, n=20)],
      raak=[ITEM("feather", "~ ~1.4 ~", .3, .2, 45), deel("poof", LICHAAM, .4, .05, 16), "function wt:straal/kip"], klank=[("entity.chicken.hurt", 1, 1.4), ("entity.chicken.egg", 1, 1.2)], klapklank=[("entity.chicken.ambient", 1, 1.3), ("entity.turtle.egg_crack", 1, 1)])
soort("krimp", ("ringen", "c050ff", "f0d0ff", "60ffd8", "magenta"), spoor=[deel("witch", spreid=.1, n=2)], klap=[deel("witch", spreid=.4, n=40), stof("60ffd8", 1.6, spreid=.4, n=20)],
      raak=[deel("witch", LICHAAM, .4, 0, 50), *boog(lambda q: stof("60ffd8", 1.5, q), 1.1, 14, 1.6), *boog(lambda q: stof("c050ff", 1.5, q), .8, 12, .9), *boog(lambda q: stof("60ffd8", 1.5, q), .5, 8, .3), "function wt:straal/krimp"],
      klank=[("entity.puffer_fish.blow_out", 1, 1.6), ("block.brewing_stand.brew", 1, 1.6)], klapklank=[("entity.puffer_fish.blow_up", 1, 1.7), ("entity.witch.drink", .8, 1.5)])
# de feniks vliegt zelf voorop; zijn vleugels slaan om de drie tikken
VLEUGEL = 1.15
soort("feniks", ("vlam", "ff4a10", "ffe890", "ffb020", "orange"), kop=.01, dik=1.7, extra=[(q.replace('Tags:["wt.sx"', 'Tags:["wt.sx","wt.s5"'), None) for q in feniksmodel.delen(VLEUGEL, '"wt.sx"', 1, (0, 0, .2), "4f")], slag={2 + 3 * k: feniksmodel.slag(k + 1, VLEUGEL, 3, (0, 0, .2)) for k in range(5)},
      spoor=[vuur(spreid=.22, n=2), vuur(spreid=.5, n=2, maat=.9)], klap=[vuur(spreid=.7, n=70, maat=2.2), deel("lava", n=9), deel("firework", n=24, snel=.15)],
      raak=[*boog(lambda q: vuur(q, .1, 2, 1.8), 1.2, 14, .3), *boog(lambda q: vuur(q, .1, 2, 1.8), 1.9, 20, .6), vuur(LICHAAM, .5, 40, 2), deel("lava", "~ ~.5 ~", .2, 0, 8), "function wt:fx/feniks"],
      klank=[("entity.phantom.flap", 1.3, 1.2), ("item.firecharge.use", .9, 1.1), ("entity.parrot.imitate.phantom", 1, 1.4)], klapklank=[("entity.blaze.death", .6, 1.6), ("entity.generic.explode", .5, 1.5)])
P, R = "b030ff", "ff40d0"
soort("draak", ("vlam", P, "ffd0ff", R, "purple"), kop=.01, dik=1.8, extra=[stuk(5, echt("dragon_head"), (0, 0, 0), (1.5,) * 3, quat("y", 180))], spoor=[deel("dragon_breath{power:1.}", spreid=.12, snel=.01, n=2), *spiraal([(lambda q: stof(P, 1.2, q), 0), (lambda q: stof(R, 1.2, q), 180)], .5)],
      klap=[deel("dragon_breath{power:1.}", spreid=.3, snel=.12, n=60), stof(P, 2.5, spreid=.8, n=40)], raak=[*stoot("dragon_breath{power:1.}", 24, .2, .3), deel("dragon_breath{power:1.}", LICHAAM, .5, .05, 50), deel("soul_fire_flame", LICHAAM, .3, .1, 30), "function wt:fx/klauw"],
      klank=[("entity.ender_dragon.growl", .55, 1.7), ("entity.ender_dragon.shoot", .8, 1.3)], klapklank=[("entity.dragon_fireball.explode", .8, 1.2), ("entity.ender_dragon.flap", 1, .8)])
soort("gat", ("wervel", "8a4dff", "e0d0ff", "40c8ff", "purple"), kop=2.1, dik=1.6, extra=[stuk(5, kaal("black_concrete"), (0, 0, 0), (.8,) * 3)], spoor=[deel("reverse_portal", spreid=.14, snel=.04, n=4), *spiraal([(lambda q: stof("8a4dff", 1, q), 0), (lambda q: stof("40c8ff", .9, q), 180)], .6)],
      klap=["function wt:fx/gat"], raak=["function wt:fx/gat_raak", "effect give @s slowness 1 2 true"], klank=[("block.end_portal.spawn", .35, 1.9), ("block.respawn_anchor.deplete", .9, 1.5), ("block.beacon.activate", .8, 1.7)], klapklank=[("block.respawn_anchor.charge", 1, .6), ("block.portal.trigger", .35, 1.9)])

# ── Nieuw in versie 9 ────────────────────────────────────────
for id_, kleur, licht, tweede, glas in (("turkoois", "20e8d0", "d0fff4", "40ffa0", "cyan"), ("opaal", "ff8a20", "ffe4b0", "ff4a10", "orange"), ("maansteen", "d8e4ff", "ffffff", "90b0ff", "white"), ("rozenkwarts", "ff70b0", "ffe0ee", "ff40d0", "pink")):
    soort(id_, ("glad", kleur, licht, tweede, glas), spoor=[VONK()], klank=KNAL)
soort("onyx", ("rook", "9a50ff", "ecd8ff", "281040", "black"), spoor=[deel("smoke", spreid=.08, n=1)], klank=[("entity.illusioner.cast_spell", .8, .8), ("item.trident.thunder", .18, 1.4)])
soort("knetter", ("knetter", "4090ff", "e0f0ff", "b0d8ff", "light_blue"), dik=1.35, spoor=[VONK(3, .18)], klap=[deel("electric_spark", spreid=.3, snel=.9, n=50)], raak=[deel("electric_spark", LICHAAM, .5, .9, 60), "function wt:fx/schok"], klank=[("entity.bee.sting", .8, 1.7), ("block.copper_bulb.turn_on", 1, 1.8)],
      klapklank=[("entity.firework_rocket.twinkle", .9, 1.8), ("block.copper_bulb.break", 1, 1.5)])
soort("noten", ("noot", "40c0ff", "e0f4ff", "ffd040", "light_blue"), spoor=["particle note ~ ~ ~ .3 .3 .3 1 1 force"], klap=["particle note ~ ~ ~ .7 .7 .7 1 14 force"], raak=["particle note ~ ~1.4 ~ .8 .6 .8 1 18 force", "function wt:fx/noten"],
      klank=[("block.note_block.harp", 1, 1.0), ("block.note_block.harp", 1, 1.26), ("block.note_block.harp", 1, 1.5)], klapklank=[("block.note_block.bell", 1, 1.5), ("block.note_block.chime", 1, 1.2)])
soort("brouwsel", ("drup", "a040e0", "f0c8ff", "50d030", "purple"), voorop=("dragon_breath", .7), spoor=[deel("witch", spreid=.12), ITEM("slime_ball")], klap=[deel("witch", spreid=.5, n=40), deel("item_slime", spreid=.3, n=20)], raak=[deel("witch", LICHAAM, .5, 0, 50), "function wt:fx/brouwsel"],
      klank=[("entity.witch.throw", 1, 1.1), ("block.brewing_stand.brew", 1, 1.3)], klapklank=[("entity.splash_potion.break", 1, 1), ("entity.witch.celebrate", .8, 1.2)])
soort("honing", ("drup", "ffb020", "fff0a8", "d88010", "orange"), spoor=[deel("falling_honey", spreid=.12, n=2)], klap=[deel("falling_honey", spreid=.5, n=40)], raak=[deel("falling_honey", "~ ~1.6 ~", .4, 0, 60), "function wt:fx/honing", "effect give @s slowness 1 2 true"],
      klank=[("entity.bee.loop_aggressive", .7, 1.5), ("block.honey_block.slide", 1, 1.3)], klapklank=[("block.honey_block.break", 1, .8), ("entity.bee.pollinate", .8, 1.2)])
soort("runen", ("runen", "ffb020", "fff0c0", "ff7010", "yellow"), spoor=[deel("enchant", spreid=.2, snel=.3, n=3)], klap=[deel("enchant", spreid=.6, snel=1, n=50)], raak=[deel("enchant", LICHAAM, .7, 1.2, 70), "function wt:fx/runen"], klank=[("block.enchantment_table.use", 1, 1.4), ("entity.evoker.cast_spell", .6, 1.5)],
      klapklank=[("entity.evoker.prepare_attack", .7, 1.6), ("block.beacon.power_select", .8, 1.6)])
soort("sterren", ("sterren", "ffe060", "fffbe0", "70b0ff", "yellow"), spoor=[deel("end_rod", spreid=.15, snel=.02), deel("firework", spreid=.1, snel=.02)], klap=[deel("firework", n=40, snel=.2)], raak=["function wt:fx/sterren", deel("end_rod", LICHAAM, .3, .15, 20)], klank=[("block.amethyst_block.chime", 1, 1.8), ("entity.firework_rocket.twinkle", .6, 1.7)],
      klapklank=[("entity.firework_rocket.twinkle", 1, 1.4), ("block.amethyst_block.resonate", 1, 1.5)])
soort("inkt", ("rook", "3858d8", "c0d0ff", "080c20", "blue"), spoor=[stof("101830", 1.3, spreid=.14, n=2), deel("smoke", spreid=.08)], klap=[deel("squid_ink", spreid=.1, snel=.1, n=14), stof("101830", 2, spreid=.4, n=25)], raak=[stof("101830", 2.4, LICHAAM, .5, 40), stof("3858d8", 1.4, LICHAAM, .6, 25), "function wt:fx/inkt"],
      klank=[("entity.squid.squirt", 1, 1.4), ("entity.glow_squid.squirt", .8, 1.3)], klapklank=[("entity.squid.squirt", 1, .9), ("entity.slime.squish", .8, .7)])
soort("hart", ("hart", "ff4090", "ffd0e4", "ff2060", "pink"), spoor=["execute if score #sf wt.tmp matches 0 run particle heart ~ ~ ~ .1 .1 .1 0 1 force"], klap=["particle heart ~ ~ ~ .6 .6 .6 0 14 force"], raak=["particle heart ~ ~1.6 ~ .7 .5 .7 0 20 force", "function wt:fx/hart"],
      klank=[("entity.allay.item_given", 1, 1.5), ("block.note_block.chime", .8, 1.6)], klapklank=[("entity.player.levelup", .5, 1.8), ("block.amethyst_block.chime", 1, 1.3)])
soort("herfst", ("blad", "ff8a20", "ffe0a0", "d83a10", "orange"), spoor=[BLAD("e85a10"), BLAD("ffb020", n=1)], klap=[BLAD("e85a10", s=.7, n=30), BLAD("ffb020", s=.7, n=20)], raak=[BLAD("e85a10", "~ ~2 ~", .8, 45), BLAD("ffb020", "~ ~2 ~", .8, 30), "function wt:fx/herfst"],
      klank=[("block.cherry_leaves.break", 1, .8), ("entity.breeze.inhale", .6, 1.3)], klapklank=[("block.azalea_leaves.break", 1, .8), ("entity.breeze.wind_burst", .6, 1.3)])
soort("kristal", ("kristal", "40d8ff", "e0fbff", "a080ff", "light_blue"), spoor=['particle block{block_state:"minecraft:amethyst_block"} ~ ~ ~ .1 .1 .1 0 1 force'], klap=['particle block{block_state:"minecraft:amethyst_block"} ~ ~ ~ .3 .3 .3 0 40 force'],
      raak=['particle block{block_state:"minecraft:amethyst_block"} ~ ~1 ~ .4 .6 .4 0 50 force', "function wt:fx/kristal"], klank=[("block.amethyst_block.resonate", 1, 1.8), ("block.amethyst_cluster.hit", 1, 1.4)], klapklank=[("block.amethyst_cluster.break", 1, 1), ("block.glass.break", .6, 1.6)])
soort("wervel", ("wervel", "b0fff0", "ffffff", "60d0c0", "white"), dik=1.5, spoor=["execute if score #sf wt.tmp matches 0 run particle cloud ~ ~ ~ .1 .1 .1 .02 1 force", stof("d0fff6", .9, spreid=.25)], klap=[deel("gust_emitter_small"), deel("cloud", spreid=.2, snel=.2, n=30)],
      raak=[deel("gust_emitter_small", LICHAAM), "function wt:fx/wervel", "effect give @s levitation 1 1 true", "effect give @s slow_falling 2 0 true"], klank=[("entity.breeze.shoot", 1, 1.2), ("entity.breeze.inhale", .6, 1.6)], klapklank=[("entity.breeze.wind_burst", 1, 1.1), ("item.elytra.flying", .15, 1.8)])
soort("lava", ("vlam", "ff3a08", "ffd060", "a01808", "red"), voorop=("magma_block", .45), dik=1.6, spoor=[deel("falling_lava", spreid=.15, n=1), vuur(spreid=.15, maat=1)], klap=[deel("lava", spreid=.2, n=22), vuur(spreid=.5, n=30, maat=2)],
      raak=[deel("lava", "~ ~.6 ~", .4, 0, 30), vuur(LICHAAM, .5, 40, 2), "function wt:fx/lava"], klank=[("block.lava.pop", 1, .8), ("item.firecharge.use", .9, .8)], klapklank=[("block.lava.extinguish", .6, .9), ("entity.generic.explode", .5, 1.3)])
soort("spook", ("schedel", "60ffc0", "e0fff0", "40d0a0", "cyan"), spoor=[deel("soul", spreid=.15, snel=.02)], klap=[deel("sculk_soul", spreid=.3, snel=.06, n=16)], raak=[deel("sculk_soul", LICHAAM, .5, .06, 30), "function wt:fx/spook"], klank=[("entity.allay.ambient_without_item", 1, .6), ("particle.soul_escape", 2, 1)],
      klapklank=[("entity.vex.ambient", 1, .7), ("particle.soul_escape", 2, .7)])
soort("feest", ("confetti", "ffffff", "ffffff", "ff60c0", "white"), kleuren=["ff4060", "ffd030", "40d8ff", "60ff70", "d060ff"], stipjes=False, spoor=[stof(c, .9, spreid=.25) for c in ("ff4060", "ffd030", "40d8ff", "60ff70")], klap=[stof(c, 1.4, spreid=.7, n=12) for c in RB],
      raak=["function wt:fx/feest"], klank=[("entity.firework_rocket.launch", 1, 1.4), ("block.note_block.didgeridoo", 1, 1.6)], klapklank=[("entity.firework_rocket.large_blast", .9, 1.2), ("entity.villager.celebrate", 1, 1.2)])
soort("noorderlicht", ("gordijn", "30ffa0", "d0ffe8", "a050ff", "green"), dik=1.9, kleuren=["30ffa0", "40d0ff", "a050ff"], spoor=[stof("30ffa0", 1.1, "~ ~.3 ~", .2), stof("a050ff", 1.1, "~ ~-.2 ~", .2)], klap=[stof("30ffa0", 2, spreid=.7, n=25), stof("a050ff", 2, spreid=.7, n=25)],
      raak=["function wt:fx/noorderlicht"], klank=[("block.amethyst_block.resonate", 1, .8), ("block.beacon.ambient", 1, 1.8)], klapklank=[("block.beacon.power_select", .8, 1.2), ("block.amethyst_block.resonate", 1, 1.2)])
soort("vleermuis", ("vleermuis", "a040ff", "e8d0ff", "5a28a8", "purple"), spoor=[deel("smoke", spreid=.15, n=2)], klap=[deel("large_smoke", spreid=.3, snel=.03, n=14)], raak=[deel("large_smoke", LICHAAM, .4, .02, 20), "function wt:fx/vleermuizen"], klank=[("entity.bat.takeoff", 1, 1), ("entity.bat.ambient", .7, .9)],
      klapklank=[("entity.bat.takeoff", 1, .8), ("entity.bat.hurt", .6, 1)])
soort("pompoen", ("pompoen", "ff8a10", "fff0a0", "ff7a08", "orange"), voorop=("jack_o_lantern", .55), spoor=[deel("smoke", spreid=.1), vuur(spreid=.1, maat=.9)], klap=['particle block{block_state:"minecraft:pumpkin"} ~ ~ ~ .3 .3 .3 0 45 force'], raak=['particle block{block_state:"minecraft:pumpkin"} ~ ~1.5 ~ .4 .4 .4 0 50 force', "function wt:straal/pompoen"],
      klank=[("entity.witch.ambient", .9, 1.2), ("block.pumpkin.carve", 1, 1.2)], klapklank=[("block.pumpkin.carve", 1, .8), ("entity.witch.celebrate", 1, 1)])
soort("onweer", ("knetter", "7080c8", "e8f0ff", "ffe860", "gray"), dik=1.6, spoor=["execute if score #sf wt.tmp matches 0 run particle cloud ~ ~ ~ .15 .15 .15 .01 1 force", VONK(2, .2)], klap=[deel("cloud", spreid=.5, snel=.05, n=30), VONK(30, .4)], raak=[deel("cloud", "~ ~2.6 ~", .5, .03, 30), "function wt:straal/wolk"], klank=[("item.trident.thunder", .35, 1.5), ("weather.rain", .4, 1.4)],
      klapklank=[("entity.lightning_bolt.thunder", .25, 1.6), ("weather.rain.above", .6, 1.2)])
soort("goudregen", ("kralen", "ffcc20", "fff8d0", "ffa010", "yellow"), voorop=("gold_block", .4), spoor=[ITEM("gold_nugget", s=.08), deel("wax_on", spreid=.1)], klap=[ITEM("gold_nugget", s=.3, snel=.2, n=40)], raak=["function wt:fx/goudregen"], klank=[("block.chain.hit", 1, 1.8), ("entity.experience_orb.pickup", .8, 1.6)],
      klapklank=[("block.chain.break", 1, 1.7), ("entity.experience_orb.pickup", 1, 1.2)])
soort("schaduw", ("schim", "40e080", "e0ffe8", "0c2818", "green"), dik=1.7, spoor=[deel("large_smoke", spreid=.1, snel=.01), stof("101810", 1.6, spreid=.15)], klap=[deel("large_smoke", spreid=.4, snel=.04, n=25), deel("soul_fire_flame", spreid=.3, snel=.08, n=16)], raak=[deel("large_smoke", LICHAAM, .4, .03, 30), "function wt:fx/schaduw"],
      klank=[("entity.warden.sonic_charge", .5, 1.8), ("entity.phantom.ambient", 1, .8)], klapklank=[("entity.warden.sonic_boom", .35, 1.7), ("entity.phantom.death", .8, .8)])
soort("kraken", ("vlecht", "10b8b0", "c8fff8", "8040d0", "cyan"), dik=1.9, kop=1.7, spoor=[deel("splash", spreid=.3, n=3), deel("bubble_pop", spreid=.3, n=2)], klap=[deel("splash", spreid=.6, n=70), deel("bubble_pop", spreid=.5, snel=.03, n=30), stof("10b8b0", 1.8, spreid=.5, n=20)], raak=[deel("splash", LICHAAM, .6, 0, 80), "function wt:fx/kraken", "effect give @s slowness 1 2 true"],
      klank=[("entity.elder_guardian.ambient", .7, 1.6), ("entity.dolphin.splash", .8, .8)], klapklank=[("entity.elder_guardian.curse", .35, 1.6), ("entity.player.splash.high_speed", .8, .8)])
soort("melkweg", ("melkweg", "90b0ff", "ffffff", "ff80e0", "blue"), dik=1.9, kop=1.9, kleuren=["90b0ff", "ffffff", "ff80e0"], spoor=[deel("end_rod", spreid=.3, snel=.01), stof("ff80e0", .8, spreid=.35), stof("60a0ff", .8, spreid=.35)], klap=[deel("end_rod", snel=.2, n=40), deel("reverse_portal", spreid=.3, snel=.3, n=50)],
      raak=["function wt:fx/melkweg"], klank=[("block.beacon.activate", .8, 1.8), ("block.end_portal_frame.fill", 1, .8)], klapklank=[("block.end_portal.spawn", .3, 1.8), ("block.amethyst_block.resonate", 1, .7)])
WOLF = ((0, -.1, .1), (1.25,) * 3)
soort("maanwolf", ("wervel", "c8dcff", "ffffff", "80a8ff", "white"), dik=1.6, kop=.01, extra=[stuk(5, mooi("wolf"), *WOLF), stuk(6, kaal("white_stained_glass"), (0, -.05, -.1), (.35, .4, .9)), stuk(7, kaal("white_concrete"), (0, .25, .5), (.3, .3, .35))],
      slag={t: [f"execute on passengers if entity @s[tag=wt.s5] run data merge entity @s {{start_interpolation:0,interpolation_duration:2,transformation:{{translation:[0f,{y}f,.1f],left_rotation:{quat('x', h)}}}}}"] for t, y, h in ((1, .15, -12), (3, -.1, 10), (5, .15, -12), (7, -.1, 10), (9, .15, -12), (11, -.1, 10), (13, .15, -12))},
      spoor=[deel("end_rod", "~ ~-.3 ~", .15, .01), stof("e0ecff", 1, "~ ~-.4 ~", .2)], klap=[deel("end_rod", snel=.15, n=40)], raak=["function wt:fx/wolf", deel("end_rod", LICHAAM, .3, .1, 30)], klank=[("entity.wolf_big.ambient", 1, .8), ("block.amethyst_block.resonate", 1, 1.4)],
      klapklank=[("entity.wolf.growl", .8, 1.4), ("block.beacon.power_select", .8, 1.7)])
soort("supernova", ("nova", "ffb020", "ffffff", "ff5010", "yellow"), dik=2.2, kop=2.6, spoor=[vuur(spreid=.25, n=2, maat=1.6), deel("firework", spreid=.2, snel=.03)], klap=["function wt:fx/nova"], raak=["function wt:fx/nova_raak"], klank=[("block.beacon.activate", 1, 1.5), ("item.firecharge.use", 1, .7), ("entity.wither.shoot", .3, 1.4)],
      klapklank=[("block.respawn_anchor.charge", 1, 1.2), ("entity.blaze.shoot", .8, .6)])


def icoon(id_):
    """Een straaltje in de goede kleuren, voor in de menu's en meldingen."""
    k = VORM[id_]["kleur"]
    rij = [k[i * len(k) // 7] for i in range(7)] if len(k) > 2 else [k[0]] * 5 + [k[-1]] * 2
    return {"text": "", "extra": [{"text": "━", "color": "#" + c} for c in rij] + [{"text": "✦", "color": "#" + (k[-1] if len(k) > 2 else k[0])}]}
