"""Het Spokenuur: af en toe wordt het stikdonker en zweven er spoken door de stad.

Wie wil, vangt ze met een tik van zijn toverstok (wie nog geen stok heeft, loopt er gewoon tegenaan). Elk spook is wat geld waard. Zijn alle
spoken op tijd gevangen, dan krijgt iedereen die er minstens een ving nog een extraatje. Meedoen hoeft niet.
#spook: 0 = niets, 1 = het wordt donker, 2 = de jacht, 3 = het wordt weer licht.
"""
import versierlucht
from ascensie import O, vuurwerk
from eco import ALG, S
from pak import TMP, j, num
from straalvormen import FEL, GEEN, kaal, mooi

I = S["spokenuur"]
NACHT = 18000
DONKER_IN, LICHT_IN = 100, 80                # tikken
MEE = "@a[x=0,y=64,z=0,distance=..180,gamemode=!spectator,scores={wt.gezien=1..}]"                 # iedereen in de stad
SPOOK = "@e[type=item_display,tag=wt.spook]"
VER = 26                                     # zo ver reikt de toverstok
MAAT = .8


def gewoon(kat):
    """Het spook van losse blokjes, voor wie geen texture pack heeft."""
    d = [("white_stained_glass", (0, .55, 0), (.62, .6, .58)), ("white_stained_glass", (0, -.1, -.06), (.8, .8, .68)), ("white_stained_glass", (0, -.72, -.22), (.6, .5, .5)), ("white_stained_glass", (0, -1.1, -.42), (.34, .34, .3))]
    if kat:
        d = [("white_stained_glass", (0, .25, .4), (.5, .48, .46)), ("white_stained_glass", (0, -.05, -.15), (.5, .5, 1.0)), ("white_stained_glass", (-.15, .55, .4), (.12, .2, .1)), ("white_stained_glass", (.15, .55, .4), (.12, .2, .1)), ("white_stained_glass", (0, .4, -.7), (.12, .7, .12))]
    y, z = (.28, .64) if kat else (.6, .3)
    d += [("black_wool", (k * .13, y, z), (.11, .15, .04)) for k in (-1, 1)] + ([] if kat else [("black_wool", (0, y - .22, z), (.12, .14, .04))])
    return [f'{{id:"minecraft:item_display",Tags:["wt.spookdeel"],{FEL},view_range:2f,{kaal(b)},transformation:{{translation:[{",".join(num(v) + "f" for v in t)}],scale:[{",".join(num(v) + "f" for v in s)}],left_rotation:{GEEN},right_rotation:{GEEN}}}}}' for b, t, s in d]


def soorten():
    uit = []
    for d in versierlucht.spoken():
        s, kat = d.beeld.schaal * MAAT * (1.15 if d.naam.endswith("kat") else 1), d.naam.endswith("kat")
        uit.append(f'{mooi("v_" + d.naam)},transformation:{{translation:[0f,{num(-.75 * MAAT if kat else -1.1 * MAAT)}f,0f],scale:[{num(s)}f,{num(s)}f,{num(s)}f],left_rotation:[.07f,0f,0f,.998f],right_rotation:{GEEN}}},Passengers:[{",".join(gewoon(kat))}]')
    return uit


def maak(p):
    klok(p)
    spook(p)
    vangen(p)
    einde(p)


def klok(p):
    wacht = I["elke_minuten"] * 1200
    p.zet("spook/laad", ["bossbar add wt:spook " + j({"text": I["naam"]}), "bossbar set wt:spook color white", "bossbar set wt:spook style progress", f"bossbar set wt:spook max {I['duur_seconden'] * 20}", "bossbar set wt:spook players",
                         f"execute if score #spook wt.sys matches 1.. run time set {ALG['tijd']}", "scoreboard players set #spook wt.sys 0", "kill @e[tag=wt.spookding]", f"execute unless score #spook_wacht wt.sys matches 0.. run scoreboard players set #spook_wacht wt.sys {wacht}"])
    p.zet("admin/spokenuur_nu", ["execute if score #spook wt.sys matches 0 run function wt:spook/begin"])
    # de klok loopt alleen als er iemand in de stad is; tijdens de reus wacht het Spokenuur even
    p.zet("spook/wacht", [f"execute unless entity {MEE} run return 0", "scoreboard players remove #spook_wacht wt.sys 1", "execute if score #spook_wacht wt.sys matches 1.. run return 0",
                          "execute if score #reus wt.sys matches 1.. run return run scoreboard players set #spook_wacht wt.sys 1200", "function wt:spook/begin"])
    p.zet("spook/tik", ([f"execute if score #spook wt.sys matches 0 run return run function wt:spook/wacht"] if wacht else ["execute if score #spook wt.sys matches 0 run return 0"])
          + ["execute if score #spook wt.sys matches 1 run return run function wt:spook/valt", "execute if score #spook wt.sys matches 3 run return run function wt:spook/daagt", "function wt:spook/jacht"])
    p.zet("spook/begin", ["scoreboard players set #spook wt.sys 1", "scoreboard players set #sp_t wt.sys 0", f"scoreboard players set #spook_wacht wt.sys {max(1, I['elke_minuten']) * 1200}", "scoreboard players set @a wt.spk 0", "kill @e[tag=wt.spookding]",
                          f"tellraw {MEE} " + j([{"text": "☽ " + I["begint"], "color": "aqua"}]), f"title {MEE} times 10 50 20", f"title {MEE} subtitle " + j({"text": I["onder"], "color": "gray"}), f"title {MEE} title " + j({"text": I["naam"], "color": "aqua"}),
                          f"execute as {MEE} at @s run playsound block.bell.resonate player @s ~ ~ ~ 1 .6", f"execute as {MEE} at @s run playsound entity.allay.ambient_without_item player @s ~ ~ ~ 1 .5", f"execute as {MEE} unless score @s wt.baan matches 1.. run effect give @s darkness 5 0 true"])
    # de zon zakt in een paar tellen weg
    stap = (NACHT - ALG["tijd"]) // DONKER_IN
    zet = lambda: [f"execute store result storage wt:tmp sp.t int 1 run scoreboard players get #k {TMP}", "function wt:spook/tijd with storage wt:tmp sp"]
    p.zet("spook/tijd", "time set $(t)")
    p.zet("spook/valt", ["scoreboard players add #sp_t wt.sys 1", f"scoreboard players set #k {TMP} {stap}", f"{O} #k {TMP} *= #sp_t wt.sys", f"scoreboard players add #k {TMP} {ALG['tijd']}", *zet(), f"execute if score #sp_t wt.sys matches {DONKER_IN // 2} as {MEE} at @s run playsound ambient.soul_sand_valley.mood player @s ~ ~ ~ .7 1.2",
                         f"execute if score #sp_t wt.sys matches {DONKER_IN}.. run function wt:spook/los"])
    stap = (NACHT - ALG["tijd"]) // LICHT_IN
    p.zet("spook/daagt", ["scoreboard players add #sp_t wt.sys 1", f"scoreboard players set #k {TMP} {-stap}", f"{O} #k {TMP} *= #sp_t wt.sys", f"scoreboard players add #k {TMP} {NACHT}", *zet(),
                          f"execute if score #sp_t wt.sys matches {LICHT_IN}.. run function wt:spook/klaar"])
    p.zet("spook/klaar", ["scoreboard players set #spook wt.sys 0", f"time set {ALG['tijd']}", "kill @e[tag=wt.spookding]", "bossbar set wt:spook players"])


def spook(p):
    # bij iedereen in de stad een paar spoken, met een maximum voor de hele stad
    p.zet("spook/los", ["scoreboard players set #spook wt.sys 2", f"scoreboard players set #sp_t wt.sys {I['duur_seconden'] * 20}", "scoreboard players set #sp_n wt.sys 0", *[f"execute as {MEE} at @s run function wt:spook/bij"] * I["per_speler"],
                        "function wt:spook/balk", f"execute as {MEE} at @s run playsound entity.allay.death player @s ~ ~ ~ 1 .5"])
    p.zet("spook/bij", [f"execute if score #sp_n wt.sys matches {I['hoogstens']}.. run return 0", "scoreboard players add #sp_n wt.sys 1", f"execute store result score #k {TMP} run random value 0..3", "summon marker ~ ~ ~ {Tags:[\"wt.spookplek\"]}",
                        "execute as @e[type=marker,tag=wt.spookplek] run function wt:spook/plek"])
    p.zet("spook/plek", ["execute store result entity @s Rotation[0] float 1 run random value -180..180", "execute at @s run tp @s ^ ^2 ^9", f"execute store result score #q {TMP} run random value 0..3", *[f"execute if score #q {TMP} matches {n} at @s run tp @s ^{x} ^{y} ^{z}" for n, (x, y, z) in enumerate(((0, 0, 6), (5, 1, 0), (-5, 2, 3), (2, 3, 2)))],
                         "execute at @s rotated as @s run function wt:spook/zet", "kill @s"])
    p.zet("spook/zet", [f'execute if score #k {TMP} matches {k} run summon item_display ~ ~ ~ {{Tags:["wt.spook","wt.spookding","wt.spooknw"],teleport_duration:3,Glowing:1b,glow_color_override:{0x8FE3FF},view_range:2f,{FEL},{w}}}' for k, w in enumerate(soorten())]
          + ["tag @e[tag=wt.spooknw] add wt.spookding", "execute as @e[type=item_display,tag=wt.spooknw] run rotate @s ~ 0", "scoreboard players set @e[type=item_display,tag=wt.spooknw] wt.leeft 0", "particle soul ~ ~ ~ .4 .6 .4 .03 10 normal", "tag @e[tag=wt.spooknw] remove wt.spooknw"])
    p.zet("spook/jacht", ["scoreboard players remove #sp_t wt.sys 1", "execute if score #fase4 wt.sys matches 1 run function wt:spook/balk", "execute if score #sp_t wt.sys matches ..0 run return run function wt:spook/voorbij",
                          f"scoreboard players set #k {TMP} 0", f"execute store result score #k {TMP} if entity {SPOOK}", f"execute if score #k {TMP} matches 0 run return run function wt:spook/alles",
                          f"execute if score #fase20 wt.sys matches 3 as {SPOOK} at @s run function wt:spook/stuur", f"execute if score #fase4 wt.sys matches 0 as {SPOOK} at @s run function wt:spook/zweef", f"execute if score #fase4 wt.sys matches 2 as {SPOOK} at @s run function wt:spook/zweef",
                          "execute as @e[type=item_display,tag=wt.spookweg] run function wt:spook/verdwijn",
                          f"execute if score #fase4 wt.sys matches 3 as {MEE} unless score @s wt.baan matches 1.. unless score @s wt.stok matches 1.. at @s positioned ~ ~1 ~ if entity @e[type=item_display,tag=wt.spook,distance=..1.9] run function wt:spook/raakt_aan",
                          f"execute if score #fase40 wt.sys matches 5 as {MEE} at @s if entity @e[type=item_display,tag=wt.spook,distance=..20] run playsound entity.allay.ambient_without_item player @s ~ ~ ~ .5 .6"])
    p.zet("spook/zweef", ["tp @s ^ ^ ^.34", "execute if score @s wt.leeft matches ..-1 run rotate @s ~-4 ~", "execute if score @s wt.leeft matches 1.. run rotate @s ~4 ~", "execute if score #fase20 wt.sys matches 0..3 run particle dust{color:[.75,.95,1.],scale:.8} ~ ~-.6 ~ .2 .3 .2 0 1 normal"])
    wie = "@p[gamemode=!spectator,distance=..200]"
    p.zet("spook/stuur", ["execute store result score @s wt.leeft run random value -2..2", f"execute if entity @a[gamemode=!spectator,distance=..11] run return run function wt:spook/dwaal", f"execute facing entity {wie} eyes run rotate @s ~ ~", "function wt:spook/dwaal"])
    p.zet("spook/dwaal", [f"execute store result score #a {TMP} run random value -12..12", f"execute store result entity @s Rotation[1] float 1 run scoreboard players get #a {TMP}", "execute unless entity @p[gamemode=!spectator,distance=..200,dy=300] run return 0",
                          f"execute store result score #y {TMP} run data get entity @s Pos[1]", f"execute store result score #q {TMP} run data get entity {wie} Pos[1]", f"{O} #y {TMP} -= #q {TMP}",
                          f"execute if score #y {TMP} matches ..0 run data modify entity @s Rotation[1] set value -16f", f"execute if score #y {TMP} matches 6.. run data modify entity @s Rotation[1] set value 16f"])
    nog = {"score": {"name": "#k", "objective": TMP}, "color": "yellow"}
    p.zet("spook/balk", [f"execute store result score #k {TMP} if entity {SPOOK}", "execute store result bossbar wt:spook value run scoreboard players get #sp_t wt.sys", "bossbar set wt:spook name " + j([{"text": "☽ " + I["naam"] + "  ·  ", "color": "aqua"}, nog, {"text": " " + I["nog"], "color": "white"}]),
                         f"bossbar set wt:spook players {MEE}"])


def vangen(p):
    """Een tik van de stok vangt het eerste spook in de kijkrichting; spreuk/klik vraagt hier eerst of het raak was."""
    p.zet("spook/klik", ["execute if score @s wt.baan matches 1.. run return 0", "execute unless dimension minecraft:overworld run return 0", "tag @s add wt.vanger", f"scoreboard players set #raak {TMP} 0", "execute at @s anchored eyes positioned ^ ^ ^ run function wt:spook/straal", "tag @s remove wt.vanger", f"return run scoreboard players get #raak {TMP}"])
    p.zet("spook/straal", [f"execute positioned ^ ^ ^{num(d)} as @e[type=item_display,tag=wt.spook,distance=..{num(1.5 + d * .03)},limit=1,sort=nearest] run return run function wt:spook/gevangen" for d in [1 + 1.2 * k for k in range(int(VER / 1.2))]])
    p.zet("spook/raakt_aan", ["tag @s add wt.vanger", "execute as @e[type=item_display,tag=wt.spook,distance=..1.9,limit=1,sort=nearest] run function wt:spook/gevangen", "tag @s remove wt.vanger"])
    klein = f"data merge entity @s {{start_interpolation:0,interpolation_duration:9,transformation:{{scale:[.05f,.05f,.05f],translation:[0f,0f,0f]}}}}"
    p.zet("spook/gevangen", [f"scoreboard players set #raak {TMP} 1", "tag @s remove wt.spook", "tag @s add wt.spookweg", "scoreboard players set @s wt.leeft 12", "data modify entity @s teleport_duration set value 9", "execute at @s run particle soul ~ ~ ~ .3 .6 .3 .05 12 normal", "execute at @s run particle end_rod ~ ~ ~ .3 .6 .3 .06 14 normal",
                             "execute at @s run playsound entity.illusioner.mirror_move player @a[distance=..24] ~ ~ ~ 1 1.5", klein, f"execute on passengers run {klein}", "execute at @p[tag=wt.vanger] anchored eyes run tp @s ^-.35 ^-.3 ^.9 ~ ~", "execute as @p[tag=wt.vanger] at @s run function wt:spook/beloning"])
    p.zet("spook/verdwijn", ["scoreboard players remove @s wt.leeft 1", "execute if score @s wt.leeft matches 1.. run return 0", "execute at @s run particle wax_off ~ ~ ~ .1 .1 .1 2 6 normal", "execute on passengers run kill @s", "kill @s"])
    p.zet("spook/beloning", ["scoreboard players add @s wt.spk 1", "scoreboard players add @s wt.spook 1", "swing @s mainhand", "playsound block.amethyst_block.chime player @s ~ ~ ~ 1 1.5", "execute if score @s wt.toren matches 1.. run function wt:ster/gepakt",
                             "execute if score @s wt.toren matches 1.. run title @s actionbar " + j([{"text": I["gevangen"] + " +", "color": "aqua"}, {"storage": "wt:f", "nbt": "uit", "interpret": True, "color": "white"}, {"text": " " + S["teksten"]["munten"], "color": "aqua"}]),
                             "execute unless score @s wt.toren matches 1.. run title @s actionbar " + j({"text": I["gevangen"], "color": "aqua"}), "scoreboard players set @s wt.meld 8"])


def einde(p):
    p.zet("spook/alles", [f"tellraw {MEE} " + j({"text": "☽ " + I["alles"], "color": "gold"}), *[f"execute as {MEE} if score @s wt.spk matches 1.. if score @s wt.toren matches 1.. at @s run function wt:ster/gepakt"] * I["alle_prijs"],
                          f"execute as {MEE} if score @s wt.spk matches 1.. at @s run " + vuurwerk("~ ~3 ~", 1, 16), "function wt:spook/voorbij"])
    voor, na = I["beste"].split("{naam}")
    p.zet("spook/voorbij", ["scoreboard players set #spook wt.sys 3", "scoreboard players set #sp_t wt.sys 0", "bossbar set wt:spook players", f"execute as @e[type=item_display,tag=wt.spookding] at @s run particle soul ~ ~ ~ .4 .7 .4 .05 14 normal", "execute as @e[type=item_display,tag=wt.spookding] on passengers run kill @s", "kill @e[tag=wt.spookding]",
                            f"scoreboard players set #a {TMP} 0", f"execute as {MEE} run {O} #a {TMP} > @s wt.spk", f"execute if score #a {TMP} matches 0 run tellraw {MEE} " + j({"text": I["niemand"], "color": "gray"}),
                            f"execute if score #a {TMP} matches 1.. as {MEE} if score @s wt.spk = #a {TMP} run tellraw {MEE} " + j([{"text": voor, "color": "aqua"}, {"selector": "@s"}, {"text": na, "color": "aqua"}, {"score": {"name": f"#a", "objective": TMP}, "color": "yellow"}, {"text": "!", "color": "aqua"}]),
                            f"execute as {MEE} at @s run playsound block.beacon.deactivate player @s ~ ~ ~ .7 1.3"])


def tik_regel():
    return "function wt:spook/tik"


def klik_regel():
    """Hoort in spreuk/klik: een raak schot op een spook gaat voor de gekozen spreuk."""
    return "execute if score #spook wt.sys matches 2 unless score @s wt.baan matches 1.. if function wt:spook/klik run return 0"
