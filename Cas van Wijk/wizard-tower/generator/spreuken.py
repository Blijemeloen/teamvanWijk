"""De toverstok: rechtermuisknop = toveren, sluipen + rechtermuisknop = volgende spreuk. Alles is voor de lol: niets doet pijn of maakt iets kapot."""
import math
import random

import dierontwerp
import spoken
import waren
from ascensie import O, vuurwerk
from banen import TOETS
from eco import S
from pak import T, TMP, j, num

LIJST = S["spreuken"]
NR = {d["id"]: i for i, d in enumerate(LIJST, 1)}
DUUR = {d["id"]: d["duur"] * 20 for d in LIJST}
BEWEEG = {"haas", "zweef", "klein", "reus"}  # deze kunnen niet tijdens parkour of vliegen
TIJD = ["lamp", "spoor", "maat", "gek", "peper", "geluid", "snel"]     # tellers voor wat een poosje duurt
SCORES = ["tover", "wacht", "sdier", *TIJD]
MAL = ["melon", "tnt", "hay_block", "beehive", "slime_block", "target", "cactus", "bookshelf", "carved_pumpkin", "honeycomb_block"]
GELUIDEN = ["cow.ambient", "pig.ambient", "sheep.ambient", "chicken.ambient", "cat.ambient", "wolf.ambient", "goat.ambient", "frog.ambient", "horse.ambient", "llama.ambient", "fox.ambient", "parrot.ambient"]
STERDIER = ["Uil", "Vos", "Konijn", "Eenhoorn", "Kat", "Babydraak"]
KLEUREN = ["[1.,.2,.2]", "[1.,.55,.1]", "[1.,.95,.2]", "[.3,.95,.35]", "[.2,.7,1.]", "[.35,.35,1.]", "[.8,.35,1.]"]


def maak(p):
    p.zet("spreuk/klik", ["scoreboard players set @s wt.klik 0", "execute unless score @s wt.stok matches 1.. run return 0", "execute if entity @s[gamemode=spectator] run return 0",
                          "execute unless items entity @s weapon.mainhand *[custom_data~{wt:1b}] unless items entity @s weapon.offhand *[custom_data~{wt:1b}] run return 0", "function wt:waar/begin",
                          "execute if score @s wt.baan matches 6 run return run function wt:duel/klik", "execute if score @s wt.baan matches 9 run return run function wt:dool/klik", "execute if score @s wt.baan matches 11 run return run function wt:reus/klik", "execute if score @s wt.baan matches 7.. run return 0", spoken.klik_regel(),
                          f"execute {TOETS('sneak')} run return run function wt:spreuk/volgende", "execute if score @s wt.wacht > #tik wt.sys run return 0", "execute if score @s wt.spreuk matches 0 run scoreboard players set @s wt.spreuk 1",
                          "swing @s mainhand", f"scoreboard players operation @s wt.wacht = #tik wt.sys", "function wt:spreuk/doe"])
    p.zet("spreuk/doe", [f"execute if score @s wt.spreuk matches {i} run return run function wt:spreuk/{d['id']}" for i, d in enumerate(LIJST, 1)])
    # volgende spreuk die je kent; na de laatste weer de eerste
    p.zet("spreuk/volgende", [f"scoreboard players set #q {TMP} {len(LIJST)}", "function wt:spreuk/verder", "execute at @s run playsound ui.button.click player @s ~ ~ ~ .5 1.6", "scoreboard players set @s wt.meld 8"]
          + [f"execute if score @s wt.spreuk matches {i} run title @s actionbar " + j([{"text": "✦ ", "color": "light_purple"}, waren.plaat("spreuk", i), {"text": " " + d["naam"], "color": "aqua"}]) for i, d in enumerate(LIJST, 1)])
    p.zet("spreuk/verder", ["scoreboard players add @s wt.spreuk 1", f"execute if score @s wt.spreuk matches {len(LIJST) + 1}.. run scoreboard players set @s wt.spreuk 1", f"scoreboard players remove #q {TMP} 1"]
          + [f"execute if score @s wt.spreuk matches {i} run scoreboard players set #m {TMP} {2 ** (i - 1)}" for i in range(1, len(LIJST) + 1)]
          + ["function wt:waar/heeft_spreuken", f"execute if score #k {TMP} matches 0 if score #q {TMP} matches 1.. run function wt:spreuk/verder"])
    p.zet("spreuk/niet_hier", ["title @s actionbar " + j({"text": T["spreuk_baan"], "color": "yellow"}), "scoreboard players set @s wt.meld 8"])
    effecten(p)
    sterrendier(p)
    bloemen(p)
    tikken(p)
    snoep(p)


def zet(p, naam, regels):
    d = LIJST[NR[naam] - 1]
    p.zet(f"spreuk/{naam}", (["execute if score @s wt.baan matches 1.. run return run function wt:spreuk/niet_hier"] if naam in BEWEEG else []) + [f"scoreboard players add @s wt.wacht {d['wacht'] * 20}"] + regels)


def teller(naam, tikken):
    return [f"scoreboard players set @s wt.{naam} {tikken}", f"execute unless score @s wt.tover >= @s wt.{naam} run {O} @s wt.tover = @s wt.{naam}"]


def effecten(p):
    klank = lambda g, v=1, t=1: f"playsound {g} player @a[distance=..16] ~ ~ ~ {v} {t}"
    zet(p, "lamp", ["execute if score @s wt.lamp matches 1.. run return run function wt:spreuk/lamp_uit", *teller("lamp", DUUR["lamp"]), f"effect give @s night_vision {DUUR['lamp'] // 20 + 12} 0 true", klank("item.firecharge.use", .5, 1.8), "particle end_rod ~ ~1.8 ~ .2 .2 .2 .05 20 normal"])
    p.zet("spreuk/lamp_uit", ["scoreboard players set @s wt.lamp 0", "effect clear @s night_vision", "playsound block.candle.extinguish player @s ~ ~ ~ 1 1"])
    # straal uit je stok: loopt door tot hij iets raakt
    straal = lambda naam, deel, eind: p.zet(f"spreuk/straal_{naam}", [*deel, f"scoreboard players remove #s {TMP} 1", f"execute if score #s {TMP} matches 1.. positioned ^ ^ ^1 if block ~ ~ ~ #wt:vlieg run return run function wt:spreuk/straal_{naam}", *eind])
    schiet = lambda naam, ver: [f"scoreboard players set #s {TMP} {ver}", f"execute anchored eyes positioned ^-.3 ^-.2 ^.8 run function wt:spreuk/straal_{naam}"]
    zet(p, "vonken", [klank("entity.firework_rocket.launch", 1, 1.2), f"execute store result score #v {TMP} run random value 0..3", *schiet("vonken", 11)])
    straal("vonken", ["particle firework ~ ~ ~ .05 .05 .05 .02 2 force"], [f"execute if score #v {TMP} matches {k} run " + vuurwerk("~ ~ ~", k, 0) for k in range(4)])
    zet(p, "sleutel", [klank("block.trial_spawner.open_shutter", 1, 1.3), f"scoreboard players set #open {TMP} 0", *schiet("sleutel", 7), f"execute if score #open {TMP} matches 0 run title @s actionbar " + j({"text": T["sleutel_niets"], "color": "gray"}), "scoreboard players set @s wt.meld 8"])
    straal("sleutel", ["particle enchant ~ ~ ~ .1 .1 .1 .2 5 force", "particle wax_on ~ ~ ~ .05 .05 .05 0 1 force", f"execute if score #open {TMP} matches 0 run function wt:kamer/sleutel"], [])
    zet(p, "haas", [f"effect give @s speed {DUUR['haas'] // 20} 2 true", f"effect give @s jump_boost {DUUR['haas'] // 20} 2 true", *teller("snel", DUUR["haas"]), klank("entity.rabbit.jump", 1, 1), "particle cloud ~ ~.1 ~ .3 .05 .3 .05 15 normal"])
    zet(p, "zweef", ["effect give @s levitation 2 4 true", f"effect give @s slow_falling {DUUR['zweef'] // 20 + 2} 0 true", klank("entity.allay.ambient_with_item", 1, .8), klank("entity.breeze.slide", .5, 1.6), "particle cloud ~ ~.1 ~ .4 .05 .4 .04 25 normal"])
    # malle hoed voor wie je aankijkt, of anders voor jezelf
    zet(p, "hoed", ["tag @s add wt.hoedt", f"scoreboard players set #raak {TMP} 0", klank("entity.illusioner.cast_spell", .8, 1.6), *schiet("hoed", 18), f"execute if score #raak {TMP} matches 0 run function wt:spreuk/gek", "tag @s remove wt.hoedt"])
    straal("hoed", ["particle witch ~ ~ ~ .05 .05 .05 0 2 force", f"execute positioned ~ ~-1 ~ as @p[tag=!wt.hoedt,distance=..1.5,gamemode=!spectator] run function wt:spreuk/gek", f"execute if score #raak {TMP} matches 1 run return 0"], [])
    p.zet("spreuk/gek", [f"scoreboard players set #raak {TMP} 1", *teller("gek", DUUR["hoed"]), f"execute store result score #g {TMP} run random value 1..{len(MAL)}"]
          + [f"execute if score #g {TMP} matches {i} run item replace entity @s armor.head with minecraft:{b}[custom_data={{wt:1b,wt_gek:1b}},enchantments={{\"minecraft:binding_curse\":1}},enchantment_glint_override=false]" for i, b in enumerate(MAL, 1)]
          + ["execute at @s run particle poof ~ ~2 ~ .3 .2 .3 .03 15 normal", "execute at @s run playsound entity.chicken.egg player @a[distance=..16] ~ ~ ~ 1 1.2"])
    for naam, maat, toon_ in (("klein", .45, 1.7), ("reus", 1.9, .6)):
        zet(p, naam, [f"execute if score @s wt.maat matches 1.. run return run function wt:spreuk/gewoon", *teller("maat", DUUR[naam]), f"attribute @s minecraft:scale base set {maat}", *(["attribute @s minecraft:step_height base set 1.1", f"effect give @s resistance {DUUR[naam] // 20} 4 true"] if naam == "reus" else []),
                      klank("entity.puffer_fish.blow_up", 1, toon_), "particle poof ~ ~.8 ~ .4 .6 .4 .05 30 normal"])
    p.zet("spreuk/gewoon", ["scoreboard players set @s wt.maat 0", "attribute @s minecraft:scale base reset", "attribute @s minecraft:step_height base reset", "effect clear @s resistance", "execute at @s run playsound entity.puffer_fish.blow_out player @a[distance=..16] ~ ~ ~ 1 1", "execute at @s run particle poof ~ ~.8 ~ .3 .5 .3 .03 15 normal"])
    zet(p, "spoor", ["execute if score @s wt.spoor matches 1.. run return run scoreboard players set @s wt.spoor 0", *teller("spoor", DUUR["spoor"]), klank("block.amethyst_block.resonate", 1, 1.6)])
    zet(p, "straal", ["function wt:straal/schiet"])
    zet(p, "bloei", [klank("item.bone_meal.use", 1, 1), klank("block.flowering_azalea.place", 1, 1), "execute rotated ~ 0 run function wt:spreuk/bloemen", "particle happy_villager ~ ~.3 ~ 1.6 .2 1.6 0 30 normal"])
    zet(p, "dier", ["execute unless score @s wt.sdier matches 1.. run function wt:spreuk/dier_kies", "execute rotated ~ 0 positioned ^3 ^.1 ^ run function wt:spreuk/dier_maak", klank("block.beacon.activate", .6, 1.8), klank("entity.allay.item_given", 1, 1.2), klank("block.amethyst_block.resonate", 1, 1.2)])


def sterrendier(p):
    """Een dier van licht dat een paar rondjes om je heen rent. Welk dier het is, ligt voor altijd vast."""
    n = len(STERDIER)
    p.zet("spreuk/dier_kies", [f"execute store result score @s wt.sdier run random value 1..{n}"])
    p.zet("spreuk/dier_maak", [f"execute if score @s wt.sdier matches {i} run function wt:spreuk/dier{i}" for i in range(1, n + 1)] + ["tag @e[tag=wt.sdn] remove wt.sdn"])
    k = 1 / 11
    f = lambda v: ",".join(f"{num(q)}f" for q in v)
    for i, naam in enumerate(STERDIER, 1):
        delen = []
        for nr, (blok, x, y, z, b, h, diep) in enumerate(dierontwerp.NAMEN[naam]()):
            oog = blok in (dierontwerp.ZW,) or b * h < 6 and "black" in blok
            soort = "blue_concrete" if oog else ["sea_lantern", "light_blue_stained_glass", "white_stained_glass", "light_blue_stained_glass"][nr % 4]
            delen.append(f'{{id:"minecraft:block_display",Tags:["wt.sd"],teleport_duration:2,brightness:{{sky:15,block:15}},view_range:2f,block_state:{{id:"minecraft:{soort}"}},'
                         f"transformation:{{translation:[{f(((x - b / 2) * k, y * k, (z - diep / 2) * k))}],scale:[{f((b * k, h * k, diep * k))}],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}")
        p.zet(f"spreuk/dier{i}", [f'summon item_display ~ ~ ~ {{Tags:["wt.sd","wt.sdier","wt.sdn"],teleport_duration:2,Passengers:[{",".join(delen)}]}}', "execute as @e[type=item_display,tag=wt.sdn,limit=1] run rotate @s ~ ~"])
    w = math.degrees(.34 / 3)                # zo draait hij precies een cirkel met straal 3
    p.zet("spreuk/dier_tik", ["scoreboard players add @s wt.leeft 1", f"execute if score @s wt.leeft matches {DUUR['dier']}.. run return run function wt:spreuk/dier_weg",
                              f"execute if score #fase10 wt.sys matches ..4 rotated ~{num(w)} ~ run tp @s ^ ^.09 ^.34 ~ ~", f"execute if score #fase10 wt.sys matches 5.. rotated ~{num(w)} ~ run tp @s ^ ^-.09 ^.34 ~ ~",
                              "execute at @s on passengers run rotate @s ~ ~", "execute at @s run particle end_rod ~ ~.6 ~ .2 .3 .2 .005 2 normal", "execute if score #fase4 wt.sys matches 0 at @s run particle glow ~ ~.5 ~ .3 .4 .3 0 3 normal",
                              "execute if score #fase40 wt.sys matches 0 at @s run playsound block.amethyst_block.chime player @a[distance=..14] ~ ~ ~ .7 1.5"])
    p.zet("spreuk/dier_weg", ["particle firework ~ ~.6 ~ .3 .4 .3 .1 40 normal", "execute on passengers run kill @s", "kill @s"])


def bloemen(p):
    r = random.Random(5)
    soorten = ["allium", "blue_orchid", "pink_tulip", "orange_tulip", "cornflower", "lily_of_the_valley", "azure_bluet", "poppy", "dandelion", "oxeye_daisy"]
    uit = []
    for i in range(16):
        h, a = math.tau * i / 16 + r.uniform(-.1, .1), (1.5, 2.3, 3)[i % 3]
        uit.append(f'summon block_display ^{num(a * math.cos(h))} ^ ^{num(a * math.sin(h))} {{Tags:["wt.bloem"],brightness:{{sky:15,block:12}},interpolation_duration:10,block_state:{{id:"minecraft:{soorten[i % 10]}"}},'
                   'transformation:{translation:[0f,0f,0f],scale:[.01f,.01f,.01f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}')
    p.zet("spreuk/bloemen", uit)
    maat = lambda s: f"data merge entity @s {{start_interpolation:0,interpolation_duration:10,transformation:{{translation:[{num(-s / 2)}f,0f,{num(-s / 2)}f],scale:[{s}f,{s}f,{s}f]}}}}"
    p.zet("spreuk/bloem_tik", ["scoreboard players add @s wt.leeft 1", f"execute if score @s wt.leeft matches 3 run {maat(1.2)}", f"execute if score @s wt.leeft matches {DUUR['bloei']} run {maat(.01)}", f"execute if score @s wt.leeft matches {DUUR['bloei'] + 12}.. run kill @s"])


def tikken(p):
    p.zet("spreuk/alles", ["execute as @a[scores={wt.tover=1..}] at @s run function wt:spreuk/tik", "execute as @e[type=item_display,tag=wt.sdier] at @s run function wt:spreuk/dier_tik", "execute as @e[type=block_display,tag=wt.bloem] run function wt:spreuk/bloem_tik"])
    p.zet("spreuk/tik", ["scoreboard players remove @s wt.tover 1"] + [f"execute if score @s wt.{q} matches 1.. run function wt:spreuk/tik_{q}" for q in TIJD])
    af = lambda q: f"scoreboard players remove @s wt.{q} 1"
    p.zet("spreuk/tik_lamp", [af("lamp"), "execute if score @s wt.lamp matches 0 run return run function wt:spreuk/lamp_uit", "execute if score #fase4 wt.sys matches 0 rotated ~ 0 run particle dust{color:[1.,.93,.6],scale:1.6} ^-.8 ^1.9 ^.5 .04 .04 .04 0 3 normal",
                              "execute if score #fase4 wt.sys matches 2 rotated ~ 0 run particle end_rod ^-.8 ^1.9 ^.5 .05 .05 .05 .004 1 normal", "execute if score #fase10 wt.sys matches 5 run function wt:kamer/rune"])
    p.zet("spreuk/tik_spoor", [af("spoor")] + [f"execute rotated ~ 0 run particle dust{{color:{k},scale:1.1}} ^ ^{num(.15 + .17 * i)} ^-.5 .03 .02 .03 0 1 normal" for i, k in enumerate(KLEUREN)])
    p.zet("spreuk/tik_maat", [af("maat"), "execute if score @s wt.maat matches 0 run function wt:spreuk/gewoon"])
    p.zet("spreuk/tik_gek", [af("gek"), "execute if score @s wt.gek matches 0 run function wt:spreuk/gek_af"])
    p.zet("spreuk/gek_af", ["item replace entity @s armor.head with air", "function wt:speler/kleed", "playsound entity.item.pickup player @s ~ ~ ~ .6 .8"])
    p.zet("spreuk/tik_snel", [af("snel"), "execute if score #fase4 wt.sys matches 0 run particle cloud ~ ~.1 ~ .15 .02 .15 .01 1 normal"])
    p.zet("spreuk/tik_peper", [af("peper")] + [f"execute anchored eyes positioned ^ ^-.15 ^{a} run particle flame ~ ~ ~ {b} {b} {b} .01 {n} normal" for a, b, n in ((.7, .03, 2), (1.3, .09, 3), (2, .17, 4), (2.8, .26, 4))]
          + ["execute if score #fase10 wt.sys matches 0 run playsound entity.blaze.shoot player @a[distance=..14] ~ ~ ~ .4 1.3"])
    p.zet("spreuk/tik_geluid", [af("geluid"), f"execute unless score #fase40 wt.sys matches 0 run return 0", f"execute store result score #g {TMP} run random value 1..{len(GELUIDEN)}"]
          + [f"execute if score #g {TMP} matches {i} run playsound entity.{g} player @a[distance=..20] ~ ~ ~ 1 1" for i, g in enumerate(GELUIDEN, 1)] + ["particle note ~ ~2.2 ~ .2 .1 .2 1 2 normal"])
    # alles uit: voor een baan, een potje Glimvangst of een andere wereld
    p.zet("spreuk/stop", ["execute if score @s wt.maat matches 1.. run function wt:spreuk/gewoon"] + [f"effect clear @s {e}" for e in ("speed", "jump_boost", "levitation", "slow_falling")] + ["scoreboard players set @s wt.snel 0"])


def snoep(p):
    klank = lambda g, t=1: f"execute at @s run playsound {g} player @a[distance=..12] ~ ~ ~ 1 {t}"
    namen = [d["id"] for d in waren.SNOEP if d["id"] != "boon"]
    p.zet("snoep/boon", [f"execute store result score #g {TMP} run random value 1..{len(namen)}"] + [f"execute if score #g {TMP} matches {i} run return run function wt:snoep/{n}" for i, n in enumerate(namen, 1)])
    p.zet("snoep/kikker", ["effect give @s jump_boost 20 4 true", "effect give @s slow_falling 22 0 true", klank("entity.frog.long_jump")])
    p.zet("snoep/veer", ["effect give @s slow_falling 30 0 true", "effect give @s levitation 1 3 true", klank("entity.parrot.fly")])
    p.zet("snoep/gloei", ["effect give @s glowing 45 0 true", klank("entity.glow_squid.squirt", 1.4)])
    p.zet("snoep/peper", [*teller("peper", 200), klank("entity.player.burp", .8)])
    p.zet("snoep/dieren", [*teller("geluid", 500), klank("entity.goat.screaming.ambient")])
