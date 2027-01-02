"""Toverduel: met stralen uit je toverstok tegen elkaar, op een zwevende ring in de Leegte. Alleen wie zelf klikt doet mee.

Niemand gaat echt dood en niemand verliest iets. Je hebt vijf harten; zijn ze op, dan ben je drie tellen een kikker en
krijgt de ander een punt. Alleen op de server? Dan oefen je op een pop tot er iemand bij komt.
#duel: 1 = wachten en oefenen, 2 = aftellen, 3 = het duel, 4 = de winnaar op het podium.
"""
import math

import intro
import spelontwerp as D
import straalvormen as V
from ascensie import O, vuurwerk
from banen import TOETS
from eco import S
from pak import DONKER, T, TMP, j, num
from stralen import LIJST

I = S["toverduel"]
BAAN, KIJK = 6, 8                            # wt.baan tijdens het duel en op het balkon
HARTEN, MAX = I["harten"], 8
KIKKER, VEILIG = 60, 40                      # tikken
AX, AZ = D.ARENA
HART = f"{AX + .5} {D.Y + 1} {AZ + .5}"
MEE, KIJKERS = f"@a[scores={{wt.baan={BAAN}}}]", f"@a[scores={{wt.baan={KIJK}}}]"
LADEN = f"{AX - 32} {AZ - 32} {AX + 31} {AZ + 47}"
VOLG = [1, 5, 3, 7, 2, 6, 4, 0]              # nummer 1 en 2 staan recht tegenover elkaar
POP = (-4.5, -11.5)
NR_MEE, NR_KIJK = 18, 21                     # nummers in het Toverboek
CROSS = {"storage": "wt:tmp", "nbt": "leeg"}


def plek(k):
    x, z = D.PLEK[VOLG[k - 1]]
    yaw = math.degrees(math.atan2(x, -z))
    return f"{num(AX + round(x) + .5)} {D.Y + 1} {num(AZ + round(z) + .5)} {num(yaw)} 0"


def knop(tekst, nr, kleur="green", uitleg=""):
    return {"text": tekst, "color": kleur, "bold": True, "click_event": {"action": "run_command", "command": f"trigger wt.menu set {nr}"}, **({"hover_event": {"action": "show_text", "value": {"text": uitleg}}} if uitleg else {})}


def iedereen(regel):
    return f"execute as {MEE} at @s run {regel}", f"execute as {KIJKERS} at @s run {regel}"


def maak(p):
    p.zet("duel/laad", ["bossbar add wt:duel " + j({"text": I["naam"]}), "bossbar set wt:duel color red", "bossbar set wt:duel style notched_10", f"bossbar set wt:duel max {I['duur_seconden']}", "scoreboard players add #duel wt.sys 0", "function wt:straal/dag"])
    meedoen(p)
    verloop(p)
    speler(p)
    treffers(p)
    einde(p)


def meedoen(p):
    p.zet("duel/mee", [
        "execute if score @s wt.intro matches 1.. run return 0", "execute unless score #spel_klaar wt.sys matches 1 run return run title @s actionbar " + j({"text": S["spellen"]["nog_niet"], "color": "yellow"}), f"execute if score @s wt.baan matches {BAAN} run return 0",
        "execute unless score @s wt.stok matches 1.. run return run tellraw @s " + j([{"text": I["geen_stok"] + " ", "color": "yellow"}, knop(I["naar_winkel"], 13, "aqua")]),
        "scoreboard players set @s wt.did 0", *[f"execute unless score @s wt.did matches 1.. unless entity @a[scores={{wt.baan={BAAN},wt.did={k}}}] run scoreboard players set @s wt.did {k}" for k in range(1, MAX + 1)],
        "execute unless score @s wt.did matches 1.. run tellraw @s " + j({"text": I["vol"], "color": "yellow"}), "execute unless score @s wt.did matches 1.. run return run function wt:duel/kijk",
        f"execute if score @s wt.baan matches {KIJK} run scoreboard players set @s wt.baan 0", "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", "function wt:dier/weg",
        "execute unless score #duel wt.sys matches 1.. run function wt:duel/open",
        f"scoreboard players set @s wt.baan {BAAN}", *[f"scoreboard players set @s wt.{q} 0" for q in ("punt", "kik", "schild", "schw", "hmeld", "klok")], f"scoreboard players set @s wt.hart {HARTEN}", f"scoreboard players set @s wt.veilig {VEILIG}", "scoreboard players add @s wt.duel 0", "tag @s add wt.doel",
        "function wt:duel/plek", "tellraw @s " + j({"text": I["uitleg"], "color": "aqua"}), "execute at @s run playsound block.beacon.activate player @s ~ ~ ~ .8 1.5",
        "tag @s add wt.eerst", "execute if score #duel wt.sys matches 2..3 as " + MEE + " run tellraw @s " + j([{"selector": "@a[tag=wt.eerst]"}, {"text": I["erbij"], "color": "gray"}]), "tag @s remove wt.eerst"])
    p.zet("duel/open", ["scoreboard players set #duel wt.sys 1", "scoreboard players set #duel_tijd wt.sys 0", f"execute in wt:leegte run forceload add {LADEN}", "tag @s add wt.eerst",
                        "execute as @a[tag=!wt.eerst,scores={wt.gezien=1..}] unless score @s wt.intro matches 1.. run tellraw @s " + j([{"selector": "@a[tag=wt.eerst]"}, {"text": I["gezocht"], "color": "light_purple"}, knop(I["doe_mee"], NR_MEE, "green", I["knop_uitleg"]), {"text": " "}, knop(I["kijk"], NR_KIJK, "aqua")]), "tag @s remove wt.eerst"])
    p.zet("duel/plek", [f"execute if score @s wt.did matches {k} in wt:leegte run tp @s {plek(k)}" for k in range(1, MAX + 1)])
    p.zet("duel/plek_los", [f"execute store result score #k {TMP} run random value 1..{MAX}"] + [f"execute if score #k {TMP} matches {k} in wt:leegte run tp @s {plek(k)}" for k in range(1, MAX + 1)])
    bx, bz = D.BALKON
    p.zet("duel/kijk", ["execute if score @s wt.intro matches 1.. run return 0", "execute unless score #duel wt.sys matches 1.. run return run tellraw @s " + j([{"text": I["geen_duel"] + " ", "color": "yellow"}, knop(I["doe_mee"], NR_MEE)]), f"execute if score @s wt.baan matches {KIJK} run return 0",
                        "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", "function wt:dier/weg", f"scoreboard players set @s wt.baan {KIJK}", "scoreboard players set @s wt.op 0", f"execute in wt:leegte run tp @s {AX + bx + .5} {D.BALKON_Y + 1} {AZ + bz + .5} 180 25", "tellraw @s " + j({"text": I["kijk_uitleg"], "color": "aqua"})])
    # alles wat bij een speler hoort weer gewoon; aangeroepen door baan/weg
    p.zet("duel/uit", ["tag @s remove wt.doel", f"{O} #d {TMP} = @s wt.did", f"execute as @e[tag=wt.volg] if score @s wt.did = #d {TMP} run kill @s", "scoreboard players set @s wt.did 0", *[f"scoreboard players set @s wt.{q} 0" for q in ("kik", "schild", "veilig", "maat")], "attribute @s minecraft:scale base reset",
                       *[f"effect clear @s {e}" for e in ("slowness", "levitation", "slow_falling", "jump_boost", "glowing")], "execute in minecraft:overworld run tp @s 0.5 64 19.5 180 0", "title @s clear"])


def verloop(p):
    n = f"execute store result score #n {TMP} if entity {MEE}"
    # harten, kikkers en kippen van wie plotseling weg is
    p.zet("duel/wees", [f"{O} #w {TMP} = @s wt.did", f"scoreboard players set #k {TMP} 0", f"execute as {MEE} if score @s wt.did = #w {TMP} run scoreboard players set #k {TMP} 1", f"execute if score #k {TMP} matches 0 run kill @s"])
    p.zet("duel/tik", ["scoreboard players remove #duel_tijd wt.sys 1", "execute if score #fase40 wt.sys matches 5 as @e[tag=wt.volg] run function wt:duel/wees", n, f"execute if score #n {TMP} matches 0 run return run function wt:duel/sluit", *[f"execute if score #duel wt.sys matches {k} run return run function wt:duel/stand{k}" for k in (1, 2, 3, 4)]])
    p.zet("duel/stand1", ["execute if score #duel_tijd wt.sys matches -15 run function wt:duel/pop", "execute if score #duel_tijd wt.sys matches ..-16 run function wt:duel/pop_loop", f"execute if score #n {TMP} matches 2.. run return run function wt:duel/aftellen",
                          "execute if score #fase40 wt.sys matches 12 run function wt:duel/balk_wacht", f"execute if score #duel_tijd wt.sys matches ..-{I['oefen_minuten'] * 1200} as {MEE} run function wt:baan/gestopt"])
    wacht = I["wacht_seconden"] * 20
    p.zet("duel/aftellen", ["scoreboard players set #duel wt.sys 2", f"scoreboard players set #duel_tijd wt.sys {wacht}", *iedereen("tellraw @s " + j({"text": I["zo_begint"], "color": "gold"}))])
    tel = []
    for t, c in ((60, "3"), (40, "2"), (20, "1")):
        for wie in (MEE, KIJKERS):
            tel += [f"execute if score #duel_tijd wt.sys matches {t} as {wie} run title @s times 0 18 4", f"execute if score #duel_tijd wt.sys matches {t} as {wie} run title @s title " + j({"text": c, "color": "yellow"}), f"execute if score #duel_tijd wt.sys matches {t} as {wie} at @s run playsound block.note_block.pling player @s ~ ~ ~ 1 .9"]
    p.zet("duel/stand2", [f"execute if score #n {TMP} matches ..1 run return run function wt:duel/terug", "execute if score #duel_tijd wt.sys matches 60 run function wt:duel/klaarzetten", *tel, "execute if score #fase10 wt.sys matches 2 run function wt:duel/balk_start", "execute if score #duel_tijd wt.sys matches ..0 run function wt:duel/begin"])
    p.zet("duel/terug", ["scoreboard players set #duel wt.sys 1", "scoreboard players set #duel_tijd wt.sys 0", "kill @e[tag=wt.pop]"])
    p.zet("duel/klaarzetten", ["kill @e[tag=wt.pop]", "function wt:straal/schoon", f"execute as {MEE} at @s run function wt:duel/vers", f"execute as {MEE} run function wt:duel/plek"])
    p.zet("duel/vers", [f"execute if score @s wt.kik matches 1.. run function wt:duel/mens", f"scoreboard players set @s wt.hart {HARTEN}", "scoreboard players set @s wt.punt 0", "scoreboard players set @s wt.schild 0", "scoreboard players set @s wt.schw 0", f"scoreboard players set @s wt.veilig {VEILIG}", "function wt:duel/hart"])
    p.zet("duel/begin", ["scoreboard players set #duel wt.sys 3", f"scoreboard players set #duel_tijd wt.sys {I['duur_seconden'] * 20}", *[r for wie in (MEE, KIJKERS) for r in (f"title {wie} times 0 20 10", f"title {wie} title " + j({"text": I["start"], "color": "gold"}))], *iedereen("playsound entity.ender_dragon.growl player @s ~ ~ ~ .5 1.8"), *iedereen("playsound block.bell.use player @s ~ ~ ~ 1 1.2")])
    p.zet("duel/stand3", [f"execute if score #n {TMP} matches ..1 run return run function wt:duel/einde", "execute if score #duel_tijd wt.sys matches ..0 run return run function wt:duel/einde", "execute if score #fase10 wt.sys matches 2 run function wt:duel/balk",
                          *[f"execute if score #duel_tijd wt.sys matches {20 * k} as {MEE} at @s run playsound block.note_block.hat player @s ~ ~ ~ 1 1.4" for k in range(1, 11)]])
    balk = lambda naam: [f"scoreboard players set #a {TMP} 20", f"{O} #b {TMP} = #duel_tijd wt.sys", f"scoreboard players add #b {TMP} 19", f"{O} #b {TMP} /= #a {TMP}", *naam, f"execute in wt:leegte positioned {HART} run bossbar set wt:duel players @a[distance=..70]"]
    sec = {"score": {"name": "#b", "objective": TMP}, "color": "yellow"}
    p.zet("duel/balk", balk([f"scoreboard players set #a {TMP} 0", f"execute as {MEE} run {O} #a {TMP} > @s wt.punt", "tag @a remove wt.kop", f"execute if score #a {TMP} matches 1.. as {MEE} if score @s wt.punt = #a {TMP} run tag @s add wt.kop", f"execute store result bossbar wt:duel value run scoreboard players get #b {TMP}",
                             f"execute if score #a {TMP} matches 0 run bossbar set wt:duel name " + j([{"text": I["naam"] + "  ·  ", "color": "light_purple"}, sec, {"text": " s", "color": "yellow"}]),
                             f"execute if score #a {TMP} matches 1.. run bossbar set wt:duel name " + j([{"text": I["naam"] + "  ·  ", "color": "light_purple"}, sec, {"text": " s", "color": "yellow"}, {"text": "  ·  " + I["koploper"] + " ", "color": "light_purple"}, {"selector": "@a[tag=wt.kop]"}, {"text": " ★ ", "color": "gold"}, {"score": {"name": "#a", "objective": TMP}, "color": "gold"}])]))
    p.zet("duel/balk_start", balk([f"bossbar set wt:duel value {I['duur_seconden']}", "bossbar set wt:duel name " + j([{"text": I["begint_over"] + " ", "color": "gold"}, sec, {"text": " s", "color": "yellow"}])]))
    p.zet("duel/balk_wacht", balk([f"bossbar set wt:duel value {I['duur_seconden']}", "bossbar set wt:duel name " + j({"text": I["wachten"], "color": "light_purple"})]))
    # oefenpop: schuift heen en weer achter de zuilen langs
    x, z = POP
    from torens import tekstblok
    p.zet("duel/pop", ["kill @e[tag=wt.pop]", f"execute in wt:leegte run summon mannequin {num(AX + x)} {D.Y + 1} {num(AZ + z)} " + intro.zonder_id(intro.tovenaar(4, ["wt.pop"])), "tag @e[type=mannequin,tag=wt.pop] add wt.doel", "scoreboard players set @e[type=mannequin,tag=wt.pop] wt.did 99", "scoreboard players set #pop wt.sys 0",
                       "execute in wt:leegte run " + tekstblok(["wt.pop", "wt.popnaam"], j({"text": I["pop"], "color": "yellow"}), f"{num(AX + x)} {D.Y + 3.7} {num(AZ + z)}", DONKER, schaal=.9, zicht=1)])
    p.zet("duel/pop_loop", ["scoreboard players add #pop wt.sys 1", "execute if score #pop wt.sys matches 160.. run scoreboard players set #pop wt.sys 0", "execute if score #pop wt.sys matches ..79 as @e[type=mannequin,tag=wt.pop] at @s run tp @s ~.12 ~ ~", "execute if score #pop wt.sys matches 80.. as @e[type=mannequin,tag=wt.pop] at @s run tp @s ~-.12 ~ ~",
                            "execute as @e[type=text_display,tag=wt.popnaam] at @s at @e[type=mannequin,tag=wt.pop,limit=1,distance=..15] run tp @s ~ ~2.8 ~", "execute if score #fase10 wt.sys matches 4 as @e[type=mannequin,tag=wt.pop] at @s facing entity @p[distance=..40] feet run rotate @s ~ 0"])


def speler(p):
    zero = lambda q: f"execute if score @s wt.{q} matches 1.. run scoreboard players remove @s wt.{q} 1"
    p.zet(f"baan/tik{BAAN}", ["execute unless dimension wt:leegte run return run function wt:baan/gestopt", f"execute if entity @s[y=-64,dy={D.Y - 10 + 64}] run return run function wt:duel/gevallen", zero("veilig"), zero("schw"), zero("hmeld"), "execute if score @s wt.kik matches 1.. run function wt:duel/kikker_tik", "execute if score @s wt.schild matches 1.. run function wt:duel/schild_tik",
                              f"{O} #d {TMP} = @s wt.did", f"execute as @e[tag=wt.volg] if score @s wt.did = #d {TMP} run function wt:duel/volg", "execute if score #fase10 wt.sys matches 7 run function wt:duel/volg_kijk", "execute if score #fase4 wt.sys matches 1 if score @s wt.hmeld matches 0 run function wt:duel/toon",
                              "execute if score @s wt.veilig matches 5.. if score #fase4 wt.sys matches 0 run particle end_rod ~ ~1 ~ .35 .6 .35 .01 2 force @a[distance=.1..60]"])
    # wat met je meebeweegt: harten, kikker, kip en schild (uitgevoerd als dat ding, op de plek van de speler)
    p.zet("duel/volg", ["execute if entity @s[tag=wt.hartje] run return run tp @s ~ ~2.5 ~", "execute if entity @s[tag=wt.kwaak] rotated ~ 0 run return run tp @s ^ ^ ^-.45 ~ ~", "execute if entity @s[tag=wt.schildje] rotated as @s run return run tp @s ~ ~ ~ ~26 0", "scoreboard players remove @s wt.leeft 1", "execute if score @s wt.leeft matches ..0 run return run function wt:duel/hoofd_weg",
                        "execute if entity @s[tag=wt.pompoen] run return run tp @s ~ ~1.6 ~ ~ ~", "execute if entity @s[tag=wt.wolk] run return run function wt:duel/wolk", "tp @s ~ ~1.85 ~ ~ 0"])
    p.zet("duel/wolk", ["tp @s ~ ~2.85 ~ ~ 0", "particle falling_water ~ ~2.6 ~ .34 .02 .34 0 3 force", "execute if score #fase10 wt.sys matches 2 run particle splash ~ ~.1 ~ .3 0 .3 0 5 force", "execute if score #fase40 wt.sys matches 7 run particle electric_spark ~ ~2.2 ~ .1 .4 .1 .2 12 force", "execute if score #fase40 wt.sys matches 7 run playsound weather.rain player @a[distance=..16] ~ ~ ~ .25 1.5"])
    # iets op je hoofd (kip, pompoen of regenwolk): er past er maar een tegelijk
    p.zet("duel/hoofd_leeg", [f"{O} #d {TMP} = @s wt.did", f"execute as @e[tag=wt.hoofd] if score @s wt.did = #d {TMP} run kill @s"])
    p.zet("duel/hoofd_weg", ["execute if entity @s[tag=wt.pompoen] run particle block{block_state:\"minecraft:pumpkin\"} ~ ~1.7 ~ .3 .3 .3 0 40 force", "execute if entity @s[tag=wt.pompoen] run playsound block.pumpkin.carve player @a[distance=..20] ~ ~ ~ 1 .8", "execute if entity @s[tag=wt.wolk] run particle cloud ~ ~2.8 ~ .4 .1 .4 .03 20 force", "execute if entity @s[tag=wt.kipje] run function wt:duel/kip_veer", "kill @s"])
    p.zet("duel/volg_kijk", [f"scoreboard players set #k {TMP} 0", f"execute as @e[type=text_display,tag=wt.hartje,distance=..12] if score @s wt.did = #d {TMP} run scoreboard players add #k {TMP} 1", f"execute unless score #k {TMP} matches 1 run function wt:duel/hart_maak"])
    nieuw = [f"{O} @e[tag=wt.vnieuw] wt.did = @s wt.did", "tag @e[tag=wt.vnieuw] remove wt.vnieuw"]
    p.zet("duel/hart_maak", [f"execute as @e[type=text_display,tag=wt.hartje] if score @s wt.did = #d {TMP} run kill @s", 'summon text_display ~ ~2.5 ~ {Tags:["wt.volg","wt.hartje","wt.vnieuw"],billboard:"center",teleport_duration:1,background:0,view_range:3f,brightness:{sky:15,block:15},text:"",transformation:{translation:[0f,0f,0f],scale:[1.1f,1.1f,1.1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}', *nieuw, "function wt:duel/hart"])
    harten = lambda h: [{"text": "❤" * h, "color": "red"}, {"text": "❤" * (HARTEN - h), "color": "dark_gray"}]
    p.zet("duel/hart", [f"{O} #d {TMP} = @s wt.did", f"{O} #h {TMP} = @s wt.hart"] + [f"execute if score #h {TMP} matches {h} as @e[type=text_display,tag=wt.hartje] if score @s wt.did = #d {TMP} run data modify entity @s text set value {j([''] + harten(h))}" for h in range(HARTEN + 1)])
    ster = [{"text": "    ★ ", "color": "gold"}, {"score": {"name": "@s", "objective": "wt.punt"}, "color": "yellow"}, {"text": "    "}]
    p.zet("duel/toon", [f"scoreboard players set #a {TMP} 20", f"{O} #b {TMP} = @s wt.schw", f"scoreboard players add #b {TMP} 19", f"{O} #b {TMP} /= #a {TMP}"]
          + [f"execute if score @s wt.hart matches {h} if score #b {TMP} matches {c} run title @s actionbar {j([''] + harten(h) + ster + sch)}" for h in range(HARTEN + 1)
             for c, sch in (("0", [{"text": "◈ " + I["schild_klaar"], "color": "aqua"}]), ("1..", [{"text": "◇ ", "color": "gray"}, {"score": {"name": "#b", "objective": TMP}, "color": "gray"}, {"text": " s", "color": "gray"}]))])
    p.zet("duel/gevallen", [f"execute if score #duel wt.sys matches 3 if score @s wt.kik matches 0 run scoreboard players remove @s wt.hart 1", "function wt:duel/plek_los", f"scoreboard players set @s wt.veilig {VEILIG}", "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .6 1.3", "execute if score @s wt.kik matches 1.. run return 0", "function wt:duel/hart", "execute if score @s wt.hart matches ..0 at @s run function wt:duel/kikker"])
    # klikken: straal, of sluipend een schild
    p.zet("duel/klik", ["execute if score #duel wt.sys matches 4 run return 0", "execute if score #duel wt.sys matches 2 if score #duel_tijd wt.sys matches ..60 run return 0", "execute if score @s wt.kik matches 1.. run return 0", f"execute {TOETS('sneak')} run return run function wt:duel/schild", "execute if score @s wt.wacht > #tik wt.sys run return 0",
                        "swing @s mainhand", f"{O} @s wt.wacht = #tik wt.sys", f"scoreboard players add @s wt.wacht {round(I['herlaad_seconden'] * 20)}", "function wt:straal/schiet"])
    glas = lambda t, s, draai: f'{{id:"minecraft:block_display",Tags:["wt.volg","wt.schildje","wt.vnieuw"],teleport_duration:1,Glowing:1b,glow_color_override:{0x40e0ff},brightness:{{sky:15,block:15}},view_range:3f,block_state:{{id:"minecraft:light_blue_stained_glass"}},{V.vorm(t, s, draai)}}}'
    schild = [f"summon block_display ~ ~ ~ " + glas((-.8, 0, -.8), (1.6, 2.15, 1.6), V.GEEN).replace('id:"minecraft:block_display",', "", 1), f"summon block_display ~ ~ ~ " + glas((-.8, 1.75, -.8), (.9, .9, .9), V.quat("y", 0)).replace('id:"minecraft:block_display",', "", 1).replace("light_blue_stained_glass", "white_stained_glass").replace(V.vorm((-.8, 1.75, -.8), (.9, .9, .9), V.quat("y", 0)), V.vorm((-.45, 2.05, -.45), (.9, .5, .9)))]
    p.zet("duel/schild", ["execute if score @s wt.schw matches 1.. run return 0", "execute if score @s wt.schild matches 1.. run return 0", "swing @s offhand", f"scoreboard players set @s wt.schild {round(I['schild_seconden'] * 20)}", f"scoreboard players set @s wt.schw {round(I['schild_wacht_seconden'] * 20)}", *schild, *nieuw,
                          "playsound block.beacon.activate player @a[distance=..30] ~ ~ ~ .9 1.9", "playsound block.amethyst_block.resonate player @a[distance=..30] ~ ~ ~ 1 1.3", *V.stoot("end_rod", 16, .12, 1)])
    p.zet("duel/schild_tik", ["scoreboard players remove @s wt.schild 1", "execute if score #fase4 wt.sys matches 2 run particle electric_spark ~ ~1 ~ .7 .8 .7 .02 5 force", "execute if score @s wt.schild matches 0 run function wt:duel/schild_af"])
    p.zet("duel/schild_af", [f"{O} #d {TMP} = @s wt.did", f"execute as @e[tag=wt.schildje] if score @s wt.did = #d {TMP} run kill @s", "particle firework ~ ~1 ~ .6 .8 .6 .03 14 force", "playsound block.amethyst_cluster.break player @a[distance=..24] ~ ~ ~ .7 1.6"])


def treffers(p):
    """Uitgevoerd als wie geraakt is. #did = de schutter, #sn = welke straal."""
    p.zet("duel/geraakt", [
        "execute if entity @s[tag=wt.pop] run return run function wt:duel/pop_raak", "execute if score #duel wt.sys matches 4 run return 0", "execute if score @s wt.kik matches 1.. run return 0", "execute if score @s wt.schild matches 1.. run return run function wt:duel/kaats",
        "execute if score @s wt.veilig matches 1.. run return run particle end_rod ~ ~1 ~ .4 .7 .4 .05 12 force",
        "execute if score #duel wt.sys matches 3 run scoreboard players remove @s wt.hart 1", "scoreboard players set @s wt.veilig 8", "function wt:straal/raak", "function wt:duel/hart", "function wt:duel/au", "execute as " + MEE + f" if score @s wt.did = #did {TMP} at @s run function wt:duel/ding",
        "execute if score @s wt.hart matches ..0 run function wt:duel/kikker"])
    p.zet("duel/au", ["title @s times 0 4 6", "title @s subtitle " + j({"text": "-1 ❤", "color": "red"}), 'title @s title ""', "playsound entity.player.attack.crit player @s ~ ~ ~ 1 .8", "playsound block.note_block.didgeridoo player @s ~ ~ ~ .8 1.2"])
    p.zet("duel/ding", ["playsound entity.arrow.hit_player player @s ~ ~ ~ .7 1.2", "title @s actionbar " + j({"text": "✦ " + I["raak"] + " ✦", "color": "green", "bold": True}), "scoreboard players set @s wt.hmeld 10"])
    p.zet("duel/kaats", [f"scoreboard players set #kaats {TMP} 1", f"{O} #tdid {TMP} = @s wt.did", "playsound item.shield.block player @a[distance=..40] ~ ~ ~ 1 1.5", "playsound block.amethyst_block.resonate player @a[distance=..40] ~ ~ ~ 1 2", "particle electric_spark ~ ~1 ~ .8 .8 .8 .6 50 force", "title @s actionbar " + j({"text": "◈ " + I["gekaatst"] + " ◈", "color": "aqua", "bold": True}), "scoreboard players set @s wt.hmeld 16"])
    p.zet("duel/pop_raak", ["function wt:straal/raak", "rotate @s ~140 0", "playsound block.wood.hit player @a[distance=..30] ~ ~ ~ 1 .8", "execute as " + MEE + f" if score @s wt.did = #did {TMP} at @s run function wt:duel/ding"])
    # kip op je hoofd
    p.zet("duel/kip", ["function wt:duel/hoofd_leeg", 'summon chicken ~ ~1.85 ~ {Tags:["wt.volg","wt.hoofd","wt.kipje","wt.vnieuw"],NoAI:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,DeathTime:19s}', "scoreboard players set @e[type=chicken,tag=wt.vnieuw] wt.leeft 100", "team join wt.zacht @e[type=chicken,tag=wt.vnieuw]", f"{O} @e[tag=wt.vnieuw] wt.did = @s wt.did", "tag @e[tag=wt.vnieuw] remove wt.vnieuw", "playsound entity.chicken.ambient player @a[distance=..30] ~ ~ ~ 1 1"])
    p.zet("duel/kip_veer", ['particle item{item:"minecraft:feather"} ~ ~1.9 ~ .2 .2 .2 .1 14 force', "playsound entity.chicken.egg player @a[distance=..20] ~ ~ ~ 1 1"])
    # kikker
    p.zet("duel/kikker", [
        f"scoreboard players set @s wt.kik {KIKKER}", "scoreboard players set @s wt.maat 0", "execute if score @s wt.schild matches 1.. run function wt:duel/schild_af", "scoreboard players set @s wt.schild 0", "attribute @s minecraft:scale base set .0625", "effect give @s jump_boost 3 1 true",
        'summon frog ~ ~ ~ {Tags:["wt.volg","wt.kwaak","wt.vnieuw"],NoAI:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,DeathTime:19s,variant:"minecraft:temperate"}', "team join wt.zacht @e[type=frog,tag=wt.vnieuw]", f"{O} @e[tag=wt.vnieuw] wt.did = @s wt.did", "tag @e[tag=wt.vnieuw] remove wt.vnieuw",
        "particle poof ~ ~.9 ~ .4 .6 .4 .08 45 force", "particle happy_villager ~ ~.8 ~ .5 .6 .5 0 25 force", "playsound entity.frog.ambient player @a[distance=..40] ~ ~ ~ 1.5 .9", "playsound entity.illusioner.mirror_move player @a[distance=..40] ~ ~ ~ 1 1.2",
        "title @s times 2 35 8", "title @s subtitle " + j({"text": I["kikker_onder"], "color": "green"}), "title @s title " + j({"text": I["kikker"], "color": "green"}),
        "tag @s add wt.slachtoffer", f"scoreboard players set #wie {TMP} 0", f"execute if score #did {TMP} matches 1..{MAX} as {MEE} if score @s wt.did = #did {TMP} unless entity @s[tag=wt.slachtoffer] run function wt:duel/punt", "tag @s remove wt.slachtoffer"])
    regel = j([{"selector": "@a[tag=wt.schutter]"}, {"text": I["tovert"], "color": "gray"}, {"selector": "@a[tag=wt.slachtoffer]"}, {"text": I["in_kikker"], "color": "green"}])
    p.zet("duel/punt", ["scoreboard players add @s wt.punt 1", "scoreboard players add @s wt.duel 1", "tag @s add wt.schutter", f"tellraw {MEE} {regel}", f"tellraw {KIJKERS} {regel}", "tag @s remove wt.schutter", "title @s actionbar " + j({"text": I["punt"], "color": "gold", "bold": True}), "scoreboard players set @s wt.hmeld 25", "execute at @s run playsound entity.player.levelup player @s ~ ~ ~ .8 1.5"])
    p.zet("duel/kikker_tik", ["scoreboard players remove @s wt.kik 1", "execute if score #fase10 wt.sys matches 3 run particle splash ~ ~.4 ~ .2 .1 .2 0 6 force", "execute if score @s wt.kik matches 30 run playsound entity.frog.ambient player @a[distance=..24] ~ ~ ~ 1 1.2", "execute if score @s wt.kik matches 0 run function wt:duel/mens", "execute if score @s wt.kik matches 0 if score #duel wt.sys matches ..3 run function wt:duel/plek_los", f"execute if score @s wt.kik matches 0 run scoreboard players set @s wt.hart {HARTEN}", "execute if score @s wt.kik matches 0 run function wt:duel/hart"])
    p.zet("duel/mens", ["scoreboard players set @s wt.kik 0", "attribute @s minecraft:scale base reset", "effect clear @s jump_boost", f"{O} #d {TMP} = @s wt.did", f"execute as @e[type=frog,tag=wt.kwaak] if score @s wt.did = #d {TMP} run kill @s", f"scoreboard players set @s wt.veilig {VEILIG}", "particle poof ~ ~.8 ~ .3 .5 .3 .05 25 force", "playsound entity.illusioner.mirror_move player @a[distance=..30] ~ ~ ~ 1 1.6"])


def einde(p):
    voor, na = I["winnaar"].split("{naam}")
    p.zet("duel/einde", ["scoreboard players set #duel wt.sys 4", "scoreboard players set #duel_tijd wt.sys 130", "function wt:straal/schoon", f"scoreboard players set #a {TMP} 0", f"execute as {MEE} run {O} #a {TMP} > @s wt.punt", "tag @a remove wt.kop", f"execute if score #a {TMP} matches 1.. as {MEE} if score @s wt.punt = #a {TMP} run tag @s add wt.kop",
                         f"execute as {MEE} at @s if score @s wt.kik matches 1.. run function wt:duel/mens", *[f"title {w} times 5 70 15" for w in (MEE, KIJKERS)], f"execute if score #a {TMP} matches 0 run tellraw {MEE} " + j({"text": I["niemand"], "color": "yellow"}), *[f"execute if score #a {TMP} matches 0 run title {w} title " + j({"text": I["voorbij"], "color": "light_purple"}) for w in (MEE, KIJKERS)],
                         *[f"execute if score #a {TMP} matches 1.. run title {w} {r}" for w in (MEE, KIJKERS) for r in ("subtitle " + j([{"selector": "@a[tag=wt.kop]"}]), "title " + j({"text": I["wint"], "color": "gold"}))],
                         f"execute if score #a {TMP} matches 1.. as {MEE} unless entity @s[tag=wt.kop] at @s run function wt:duel/kip", "execute as @a[tag=wt.kop] run function wt:duel/wint"])
    p.zet("duel/wint", ["tellraw @a " + j([{"text": voor, "color": "gold"}, {"selector": "@s"}, {"text": na, "color": "gold"}, {"score": {"name": "@s", "objective": "wt.punt"}, "color": "yellow"}, {"text": " ★", "color": "gold"}]), f"execute in wt:leegte run tp @s {AX + .5} {D.Y + 1.2} {AZ + .5} 0 0", "execute at @s run playsound ui.toast.challenge_complete player @a[distance=..60] ~ ~ ~ 1 1.1"]
          + ["execute if score @s wt.toren matches 1.. run function wt:ster/gepakt"] * I["prijs_winnaar"])
    feest = [f"execute if score #duel_tijd wt.sys matches {t} in wt:leegte run " + vuurwerk(f"{num(AX + .5 + 8 * math.cos(h))} {D.Y + 3} {num(AZ + .5 + 8 * math.sin(h))}", k, 16) for k, t in enumerate((120, 105, 92, 80, 68, 55)) for h in (k * 1.1, k * 1.1 + 3.14)]
    p.zet("duel/stand4", ["execute as @a[tag=wt.kop] at @s run particle totem_of_undying ~ ~1 ~ .3 .8 .3 .35 6 force", "execute if score #fase4 wt.sys matches 0 as @a[tag=wt.kop] at @s run " + V.deel("end_rod", "~ ~.2 ~", .6, .1, 5), *feest, "execute if score #duel_tijd wt.sys matches ..0 run function wt:duel/sluit"])
    p.zet("duel/sluit", ["scoreboard players set #duel wt.sys 0", "tag @a remove wt.kop", "bossbar set wt:duel players", "tag @a[scores={wt.baan=6}] add wt.klaar", "tag @a[scores={wt.baan=8}] add wt.klaar", "execute as @a[tag=wt.klaar] run function wt:baan/weg", "tellraw @a[tag=wt.klaar] " + j([{"text": I["nog_een"] + " ", "color": "gray"}, knop(I["doe_mee"], NR_MEE)]), "tag @a remove wt.klaar",
                         "kill @e[tag=wt.volg]", "kill @e[tag=wt.pop]", "function wt:straal/schoon", "schedule function wt:duel/los 2s"])
    # pas als alles echt verdwenen is mag het veld uit het geheugen
    p.zet("duel/los", f"execute unless score #duel wt.sys matches 1.. in wt:leegte run forceload remove {LADEN}")
    bx, bz = D.BALKON
    op = lambda q: f"execute if entity @s[x={AX + q[0] + .5},y={D.BALKON_Y + 1},z={AZ + q[1] + .5},distance=..1] run return run function wt:"
    p.zet(f"baan/tik{KIJK}", ["execute unless dimension wt:leegte run return run function wt:baan/gestopt", "execute unless score #duel wt.sys matches 1.. run return run function wt:baan/gestopt", f"execute if entity @s[y=-64,dy={D.BALKON_Y - 6 + 64}] run return run tp @s {AX + bx + .5} {D.BALKON_Y + 1} {AZ + bz + .5} 180 25",
                              op(D.KNOP_MEE) + "duel/mee", op(D.KNOP_WEG) + "baan/gestopt", "execute if score #fase40 wt.sys matches 3 run title @s actionbar " + j({"text": I["publiek"], "color": "aqua"})])
