"""Samen de reus verslaan: af en toe klimt hij uit de diepte van de Leegte. Wie wil, schiet mee met zijn eigen stralen.

Niemand gaat dood of verliest iets. Je hebt drie harten; zijn ze op, dan ben je even versuft en doe je daarna gewoon weer mee.
Zijn hart is zijn zwakke plek: dat gaat open nadat hij heeft geslagen, en telt dan drie keer zo zwaar.
#reus: 0 = weg, 1 = oproep, 2 = hij klimt omhoog, 3 = het gevecht, 4 = verslagen, 5 = de tijd is om.
#rs_a = zijn aanval (0 = adempauze, 1 t/m 3 = vuist links, midden, rechts, 4 = schokgolf, 5 = vallende rotsen), #rs_at = hoe ver die is.
"""
import math

import reusmodel as M
import reusontwerp as E
from ascensie import O, vuurwerk
from draak import blok
from draakmodel import EEN, Deel, Y, q_as
from duel import knop
from eco import S
from pak import TMP, j, num
from straalvormen import stoot

I = S["reus"]
BAAN, NR_MEE = 11, 23
MEE = f"@a[scores={{wt.baan={BAAN}}}]"
PX, PZ = E.PLEK
G = E.Y + 1
LADEN = f"{PX + E.LAADT[0]} {PZ + E.LAADT[1]} {PX + E.LAADT[2]} {PZ + E.LAADT[3]}"
IN = "execute in wt:leegte "
HIER = f"{IN}positioned {num(PX + .5)} {G} {num(PZ + E.REUS_Z + .5)} "
VELD = f"{IN}positioned {num(PX + .5)} {G} {num(PZ + .5)} "
GOLF = f"{IN}positioned {num(PX + .5)} {G} {num(PZ + E.KLAP_Z + .5)} "
ZONE = {k: f"{IN}positioned {num(PX + x + .5)} {G} {num(PZ + z + .5)} " for k, (x, z) in E.ZONES.items()}
HARTEN, PER = 3, I["leven_per_speler"]
VERSUFT, VEILIG = 70, 34                     # tikken
GOLF_STAP, GOLF_TIK = .6, 62
VAL = 24                                     # zo lang valt een rots
KRIT = 3


def als(wat, t):
    return f"execute if score #{wat} wt.sys matches {t} "


def maak(p):
    p.zet("reus/laad", ["bossbar add wt:reus " + j({"text": I["reusnaam"]}), "bossbar set wt:reus color purple", "bossbar set wt:reus style notched_12", "scoreboard players add #reus wt.sys 0", "scoreboard players add #rs_nr wt.sys 0",
                        f"execute unless score #rs_wacht wt.sys matches 0.. run scoreboard players set #rs_wacht wt.sys {I['elke_minuten'] * 1200}"])
    lijf(p)
    meedoen(p)
    verloop(p)
    aanvallen(p)
    speler(p)
    raken(p)
    einde(p)


def lijf(p):
    start, vlak = M.houding("onder"), M.trefvlak("onder")
    licht = lambda d: 15 if d.blok in M.LICHT else 13
    p.zet("reus/maak", ["kill @e[tag=wt.rding]"] + [f'summon block_display ~ ~ ~ {{Tags:["wt.rding","wt.rlijf","wt.rd{n}"],view_range:6f,brightness:{{sky:{licht(d)},block:{licht(d)}}},block_state:{blok(d.blok)},{start[n]}}}' for n, d in enumerate(M.DELEN)]
          + [f'summon interaction ~{num(x)} ~{num(y)} ~{num(z)} {{Tags:["wt.rding","wt.rvlak","wt.rv_{k}"],width:{num(b)}f,height:{num(h)}f,response:0b}}' for k, (x, y, z, b, h) in vlak.items()])
    for h in M.HOUDING:
        nu, vl = M.houding(h), M.trefvlak(h)
        p.zet(f"reus/h_{h}", [f"data merge entity @e[type=block_display,tag=wt.rd{n},distance=..2,limit=1] {{start_interpolation:0,interpolation_duration:{M.GLIJ[h]},{nu[n]}}}" for n in range(len(M.DELEN))]
              + [f"tp @e[type=interaction,tag=wt.rv_{k},distance=..60,limit=1] ~{num(x)} ~{num(y)} ~{num(z)}" for k, (x, y, z, _, _) in vl.items()])
    # de rode cirkel: een rand die er meteen ligt en een vulling die naar de rand toe groeit
    for naam, r, n in (("groot", E.VUIST, 14), ("klein", 2.5, 8)):
        rand = [Deel("", "red_concrete", (0, .06, r), (2 * r * math.tan(math.pi / n) + .05, .1, .22)).zet((0, 0, 0), q_as(Y, 360 / n * k)) for k in range(n)]
        vul = [Deel("", "red_stained_glass", (0, .05 + .012 * k, 0), (1.848 * r, .03, .765 * r), q_as(Y, 45 * k)) for k in range(4)]
        p.zet(f"reus/cirkel_{naam}", [f'summon block_display ~ ~ ~ {{Tags:["wt.rding","wt.rcirk"],view_range:3f,brightness:{{sky:15,block:15}},block_state:{{id:"minecraft:red_concrete"}},{t}}}' for t in rand]
              + [f'summon block_display ~ ~ ~ {{Tags:["wt.rding","wt.rcirk","wt.rvul{k}"],view_range:3f,brightness:{{sky:15,block:15}},block_state:{{id:"minecraft:red_stained_glass"}},{d.zet((0, 0, 0), EEN, .03)}}}' for k, d in enumerate(vul)])
        p.zet(f"reus/vul_{naam}", [f"data merge entity @e[type=block_display,tag=wt.rvul{k},distance=..1,limit=1] {{start_interpolation:0,interpolation_duration:{26 if naam == 'groot' else VAL + 2},{d.zet((0, 0, 0), EEN)}}}" for k, d in enumerate(vul)])


def meedoen(p):
    p.zet("reus/mee", ["execute if score @s wt.intro matches 1.. run return 0", "execute unless score #spel_klaar wt.sys matches 1 run return run title @s actionbar " + j({"text": S["spellen"]["nog_niet"], "color": "yellow"}), f"execute if score @s wt.baan matches {BAAN} run return 0", als("reus", 0) + "run return run function wt:reus/wanneer", als("reus", "4..") + "run return run tellraw @s " + j({"text": I["net_weg"], "color": "yellow"}),
                       "execute unless score @s wt.stok matches 1.. run return run tellraw @s " + j([{"text": I["geen_stok"] + " ", "color": "yellow"}, knop(S["toverduel"]["naar_winkel"], 13, "aqua")]),
                       "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", "function wt:dier/weg", f"scoreboard players set @s wt.baan {BAAN}", *[f"scoreboard players set @s wt.{q} 0" for q in ("raakt", "snap", "klok", "hmeld")], f"scoreboard players set @s wt.hart {HARTEN}", "scoreboard players set @s wt.veilig 60", "scoreboard players set @s wt.op 1",
                       # een eigen nummer, zodat we weten wiens straal raak is; 1 t/m 99 is van het duel
                       "scoreboard players add #rs_nr wt.sys 1", "execute if score #rs_nr wt.sys matches 800.. run scoreboard players set #rs_nr wt.sys 1", f"{O} @s wt.did = #rs_nr wt.sys", "scoreboard players add @s wt.did 100",
                       f"scoreboard players add #rs_hp wt.sys {PER}", f"scoreboard players add #rs_max wt.sys {PER}", "function wt:reus/start_plek", "tellraw @s " + j({"text": I["uitleg"], "color": "aqua"}), "execute at @s run playsound block.respawn_anchor.charge player @s ~ ~ ~ 1 .7", "function wt:reus/balk"])
    p.zet("reus/wanneer", [f"{O} #a {TMP} = #rs_wacht wt.sys", f"scoreboard players set #b {TMP} 1200", f"{O} #a {TMP} /= #b {TMP}", f"scoreboard players add #a {TMP} 1", "tellraw @s " + j([{"text": I["wanneer"] + " ", "color": "light_purple"}, {"score": {"name": "#a", "objective": TMP}, "color": "yellow"}, {"text": " " + I["minuten"], "color": "light_purple"}]), "execute at @s run playsound entity.warden.heartbeat player @s ~ ~ ~ 1 .6"])
    p.zet("reus/start_plek", [f"execute store result score #k {TMP} run random value 0..{len(E.START) - 1}"] + [f"execute if score #k {TMP} matches {k} in wt:leegte run tp @s {num(PX + x + .5)} {G} {num(PZ + z + .5)} 180 -8" for k, (x, z) in enumerate(E.START)])
    # wie weggaat neemt zijn deel van het leven van de reus mee, in verhouding tot wat er nog over is
    p.zet("reus/uit", [f"scoreboard players set #a {TMP} {PER}", f"{O} #a {TMP} *= #rs_hp wt.sys", f"execute if score #rs_max wt.sys matches 1.. run {O} #a {TMP} /= #rs_max wt.sys", f"execute if score #reus wt.sys matches 1..3 run {O} #rs_hp wt.sys -= #a {TMP}", f"execute if score #reus wt.sys matches 1..3 run scoreboard players remove #rs_max wt.sys {PER}",
                       "scoreboard players set @s wt.did 0", "scoreboard players set @s wt.snap 0", "scoreboard players set @s wt.veilig 0", *[f"effect clear @s {e}" for e in ("slowness", "levitation", "blindness")], "execute in minecraft:overworld run tp @s 0.5 64 19.5 180 0", "title @s clear"])


def verloop(p):
    wie = "@a[scores={wt.gezien=1..}]"
    p.zet("admin/reus_nu", [als("reus", 0) + "run function wt:reus/begin"])
    p.zet("reus/tik", [als("reus", 0) + "run return run function wt:reus/wacht", f"execute store result score #rs_n wt.sys if entity {MEE}", "scoreboard players remove #rs_t wt.sys 1", als("fase4", 2) + "run function wt:reus/balk"] + [als("reus", k) + f"run return run function wt:reus/stand{k}" for k in range(1, 6)])
    p.zet("reus/wacht", [f"execute unless entity {wie} run return 0" if I["elke_minuten"] else "return 0", "scoreboard players remove #rs_wacht wt.sys 1", als("rs_wacht", "1..") + "run return 0", "execute if score #spook wt.sys matches 1.. run return run scoreboard players set #rs_wacht wt.sys 1200", "function wt:reus/begin"])
    p.zet("reus/begin", ["scoreboard players set #reus wt.sys 1", f"scoreboard players set #rs_t wt.sys {I['wacht_seconden'] * 20}", *[f"scoreboard players set #{q} wt.sys 0" for q in ("rs_hp", "rs_max", "rs_a", "rs_at", "rs_open", "rs_golf")], f"execute in wt:leegte run forceload add {LADEN}", "schedule function wt:reus/maak_straks 5t",
                         f"execute as {wie} unless score @s wt.intro matches 1.. run tellraw @s " + j([{"text": "\n" + I["oproep"] + "\n", "color": "light_purple", "bold": True}, {"text": I["oproep_onder"] + " ", "color": "white", "bold": False}, knop(I["doe_mee"], NR_MEE, "green", I["knop_uitleg"]), {"text": "\n"}]),
                         f"execute as {wie} unless score @s wt.baan matches 1.. unless score @s wt.intro matches 1.. run function wt:reus/roep", f"execute as {wie} unless score @s wt.intro matches 1.. at @s run playsound event.raid.horn player @s ~ ~ ~ 24 .6", f"execute as {wie} unless score @s wt.intro matches 1.. at @s run playsound entity.warden.heartbeat player @s ~ ~ ~ 1 .5"])
    p.zet("reus/roep", ["title @s times 8 50 15", "title @s subtitle " + j({"text": I["titel_onder"], "color": "white"}), "title @s title " + j({"text": I["titel"], "color": "light_purple"})])
    p.zet("reus/maak_straks", ["execute unless score #reus wt.sys matches 1..2 run return 0", HIER + "unless loaded ~ ~ ~ run return run schedule function wt:reus/maak_straks 5t", HIER + "run function wt:reus/maak"])
    tel = [r for t, c in ((60, "3"), (40, "2"), (20, "1")) for r in (als("rs_t", t) + f"run title {MEE} times 0 18 4", als("rs_t", t) + f"run title {MEE} title " + j({"text": c, "color": "yellow"}), als("rs_t", t) + f"as {MEE} at @s run playsound entity.warden.heartbeat player @s ~ ~ ~ 1 .8")]
    p.zet("reus/stand1", [als("fase40", 9) + f"as {MEE} at @s run playsound entity.warden.heartbeat player @s ~ ~ ~ .8 .6", *tel, als("rs_t", "1..") + "run return 0", "execute if score #rs_n wt.sys matches 0 run return run function wt:reus/niemand", "scoreboard players set #reus wt.sys 2", "scoreboard players set #rs_t wt.sys 130"])
    p.zet("reus/niemand", [f"execute as {wie} unless score @s wt.intro matches 1.. run tellraw @s " + j({"text": I["niemand"], "color": "gray"}), "function wt:reus/sluit"])
    # hij klimt omhoog: eerst zijn handen op de rand, dan de rest
    schud = lambda t: [als("rs_t", t) + VELD[8:] + "run playsound entity.generic.explode hostile @a[distance=..80] ~ ~ ~ 1.5 .5", als("rs_t", t) + VELD[8:] + 'run particle block{block_state:"minecraft:end_stone_bricks"} ~ ~.2 ~-10 12 .2 2 0 160 force']
    p.zet("reus/stand2", ["execute if score #rs_n wt.sys matches 0 run return run function wt:reus/sluit", als("rs_t", 128) + HIER[8:] + "run function wt:reus/h_grijp", *schud(106), als("rs_t", 84) + HIER[8:] + "run function wt:reus/h_rust", als("rs_t", 84) + HIER[8:] + "run playsound entity.warden.emerge hostile @a[distance=..90] ~ ~ ~20 3 .6", *schud(66),
                          als("rs_t", 56) + HIER[8:] + "run function wt:reus/h_brul", als("rs_t", 52) + HIER[8:] + "run playsound entity.warden.roar hostile @a[distance=..90] ~ ~ ~20 4 .5", als("rs_t", 52) + f"run title {MEE} times 5 40 10", als("rs_t", 52) + f"run title {MEE} subtitle " + j({"text": I["reus_onder"], "color": "white"}), als("rs_t", 52) + f"run title {MEE} title " + j({"text": I["reusnaam"], "color": "light_purple"}),
                          als("rs_t", 12) + HIER[8:] + "run function wt:reus/h_rust", als("rs_t", "1..") + "run return 0", "scoreboard players set #reus wt.sys 3", f"scoreboard players set #rs_t wt.sys {I['duur_seconden'] * 20}", "scoreboard players set #rs_a wt.sys 0", "scoreboard players set #rs_at wt.sys 20", "scoreboard players set #rs_vorig wt.sys 0", "scoreboard players set #rs_open wt.sys 0",
                          "tag @e[type=interaction,tag=wt.rvlak] add wt.doel", "scoreboard players set @e[type=interaction,tag=wt.rvlak] wt.did 99"])
    p.zet("reus/stand3", ["execute if score #rs_n wt.sys matches 0 run return run function wt:reus/sluit", als("rs_hp", "..0") + "run return run function wt:reus/verslagen", als("rs_t", "..0") + "run return run function wt:reus/tijd_op",
                          f"execute as @e[type=interaction,tag=wt.rvlak] if data entity @s interaction run function wt:reus/klik_door", "execute as @e[type=item_display,tag=wt.rsteen] at @s run function wt:reus/steen", als("rs_golf", "1..") + "run function wt:reus/golf_tik",
                          als("rs_a", 0) + "run return run function wt:reus/kies", "scoreboard players add #rs_at wt.sys 1"] + [als("rs_a", k) + f"run return run function wt:reus/aanval{k}" for k in range(1, 6)])
    # wie vlak voor een vuist staat, klikt op het trefvlak in plaats van in de lucht
    p.zet("reus/klik_door", ["execute on target run scoreboard players add @s wt.klik 1", "data remove entity @s interaction"])
    sec = {"score": {"name": "#b", "objective": TMP}, "color": "yellow"}
    p.zet("reus/balk", [f"scoreboard players set #a {TMP} 20", f"{O} #b {TMP} = #rs_t wt.sys", f"{O} #b {TMP} /= #a {TMP}", f"bossbar set wt:reus players {MEE}", "execute store result bossbar wt:reus max run scoreboard players get #rs_max wt.sys", "execute store result bossbar wt:reus value run scoreboard players get #rs_hp wt.sys",
                        als("reus", 1) + "run return run bossbar set wt:reus name " + j([{"text": I["komt_over"] + " ", "color": "light_purple"}, sec, {"text": " s", "color": "yellow"}]), als("reus", 3) + "run return run bossbar set wt:reus name " + j([{"text": I["reusnaam"] + "  ·  ", "color": "light_purple"}, sec, {"text": " s", "color": "yellow"}]), "bossbar set wt:reus name " + j({"text": I["reusnaam"], "color": "light_purple"})])


def aanvallen(p):
    # adempauze; daarna kiest hij iets, het liefst waar iemand staat
    p.zet("reus/kies", [als("fase40", 0) + "if score #rs_at wt.sys matches 12.. " + HIER[8:] + "run function wt:reus/h_adem", "scoreboard players remove #rs_at wt.sys 1", als("rs_at", "1..") + "run return 0", f"execute store result score #k {TMP} run random value 1..10", "scoreboard players set #rs_a wt.sys 2", f"execute as @r[scores={{wt.baan={BAAN}}}] in wt:leegte if entity @s[x={PX - 60},dx=54,y=0,dy=300,z={PZ - 100},dz=200] run scoreboard players set #rs_a wt.sys 1",
                        f"execute if score #rs_a wt.sys matches 2 as @r[scores={{wt.baan={BAAN}}}] in wt:leegte if entity @s[x={PX + 6},dx=54,y=0,dy=300,z={PZ - 100},dz=200] run scoreboard players set #rs_a wt.sys 3", f"execute if score #k {TMP} matches 6..7 unless score #rs_vorig wt.sys matches 4 run scoreboard players set #rs_a wt.sys 4", f"execute if score #k {TMP} matches 8.. unless score #rs_vorig wt.sys matches 5 run scoreboard players set #rs_a wt.sys 5", f"{O} #rs_vorig wt.sys = #rs_a wt.sys", "scoreboard players set #rs_at wt.sys 0"])
    # onder de helft van zijn leven rust hij korter uit
    p.zet("reus/rust", ["scoreboard players set #rs_a wt.sys 0", "scoreboard players set #rs_open wt.sys 0", "scoreboard players set #rs_at wt.sys 34", "execute store result score #a " + f"{TMP} run scoreboard players get #rs_hp wt.sys", f"{O} #a {TMP} += #rs_hp wt.sys", f"execute if score #a {TMP} <= #rs_max wt.sys run scoreboard players set #rs_at wt.sys 20"])
    t = lambda n: als("rs_at", n)
    grom = lambda n: t(n) + HIER[8:] + "run playsound entity.warden.angry hostile @a[distance=..90] ~ ~ ~20 3 .6"
    open_ = lambda a, b: [t(a) + "run scoreboard players set #rs_open wt.sys 1", t(a) + HIER[8:] + "run playsound block.amethyst_block.resonate hostile @a[distance=..90] ~ ~ ~22 3 1.2", t(b) + HIER[8:] + "run function wt:reus/h_rust", t(b + 4) + "run scoreboard players set #rs_open wt.sys 0", t(b + 18) + "run function wt:reus/rust"]
    for k, (zone, hier) in enumerate(ZONE.items(), 1):
        p.zet(f"reus/aanval{k}", [t(1) + HIER[8:] + f"run function wt:reus/h_hef_{zone}", grom(2), t(1) + hier[8:] + "run function wt:reus/cirkel_groot", t(3) + hier[8:] + "run function wt:reus/vul_groot", t(27) + HIER[8:] + f"run function wt:reus/h_sla_{zone}", t(31) + hier[8:] + "run function wt:reus/inslag", *open_(36, 92)])
    p.zet("reus/inslag", ["kill @e[type=block_display,tag=wt.rcirk,distance=..1]", f"execute as @a[scores={{wt.baan={BAAN}}},distance=..{E.VUIST}] at @s if entity @s[y={G - 1},dy=3] run function wt:reus/au", "playsound entity.generic.explode hostile @a[distance=..70] ~ ~ ~ 2.5 .6", "playsound block.deepslate.break hostile @a[distance=..70] ~ ~ ~ 3 .5", "particle explosion ~ ~.6 ~ 2.5 .3 2.5 0 8 force",
                          'particle block{block_state:"minecraft:end_stone_bricks"} ~ ~.3 ~ 3 .3 3 .3 240 force', "particle campfire_cosy_smoke ~ ~.4 ~ 3 .2 3 .02 24 force", *stoot("cloud", 18, .7, .3), "execute if score #rs_hp wt.sys matches 1.. run function wt:reus/boos"])
    # is hij boos (onder de helft), dan vallen er bij een vuistslag ook rotsen
    p.zet("reus/boos", [f"{O} #a {TMP} = #rs_hp wt.sys", f"{O} #a {TMP} += #rs_hp wt.sys", f"execute if score #a {TMP} <= #rs_max wt.sys as {MEE} at @s run function wt:reus/steen_hier"])
    p.zet("reus/aanval4", [t(1) + HIER[8:] + "run function wt:reus/h_hef_b", grom(2), *[t(n) + GOLF[8:] + "run particle dust{color:[1.,.3,.9],scale:3} ~ ~.3 ~ 7 .1 1 0 30 force" for n in (6, 12, 18, 24)], t(28) + HIER[8:] + "run function wt:reus/h_sla_b", t(32) + GOLF[8:] + "run function wt:reus/golf", *open_(38, 92)])
    golf(p)
    p.zet("reus/aanval5", [t(1) + HIER[8:] + "run function wt:reus/h_brul", t(4) + HIER[8:] + "run playsound entity.warden.roar hostile @a[distance=..90] ~ ~ ~20 4 .7", *[t(n) + f"as {MEE} at @s run function wt:reus/steen_hier" for n in (16, 44, 72)], *[t(n) + "run function wt:reus/steen_los" for n in (22, 30, 38, 52, 60, 66, 78)], *open_(12, 100)])
    # rotsen uit de lucht
    brok = [f'{{id:"minecraft:block_display",Tags:["wt.rding"],view_range:3f,teleport_duration:1,brightness:{{sky:13,block:13}},block_state:{{id:"minecraft:{b}"}},{Deel("", b, m, s, q).zet((0, 0, 0), EEN)}}}' for b, m, s, q in (("deepslate", (0, .8, 0), (1.9, 1.7, 1.9), q_as((.5, .7, .5), 35)), ("tuff", (.5, 1.1, .3), (1.4, 1.5, 1.4), q_as((.2, .5, .8), 50)), ("magenta_concrete", (-.3, .7, .1), (1.5, 1.2, 1.5), q_as((.7, .1, .7), 60)))]
    p.zet("reus/steen_hier", [f"execute positioned ~ {G} ~ run function wt:reus/steen_maak"])
    p.zet("reus/steen_maak", ["execute if block ~ ~-.5 ~ #wt:straal run return 0", "function wt:reus/cirkel_klein", f'summon item_display ~ ~{VAL} ~ {{Tags:["wt.rding","wt.rsteen","wt.rsnw"],view_range:3f,teleport_duration:1,Passengers:[{",".join(brok)}]}}', "scoreboard players set @e[type=item_display,tag=wt.rsnw] wt.leeft 0", "tag @e[type=item_display,tag=wt.rsnw] remove wt.rsnw", "playsound entity.breeze.shoot hostile @a[distance=..14] ~ ~6 ~ .8 .5"])
    los = [(-14, -3), (-9, 6), (-5, -6), (-2, 2), (3, 8), (5, -2), (9, 3), (13, -5), (15, 4), (-12, 11), (0, -9), (8, 13), (-6, 14), (0, 6)]
    p.zet("reus/steen_los", [f"execute store result score #k {TMP} run random value 0..{len(los) - 1}"] + [f"execute if score #k {TMP} matches {k} in wt:leegte positioned {num(PX + x + .5)} {G} {num(PZ + z + .5)} run function wt:reus/steen_maak" for k, (x, z) in enumerate(los)])
    hoog = lambda n: VAL * (1 - (n / VAL) ** 2)
    p.zet("reus/steen", ["scoreboard players add @s wt.leeft 1", f"execute if score @s wt.leeft matches 2 positioned ~ {G} ~ run function wt:reus/vul_klein"] + [f"execute if score @s wt.leeft matches {n + 3} run tp @s ~ {num(round(G + hoog(n), 2))} ~" for n in range(1, VAL)] + [f"execute if score @s wt.leeft matches {VAL + 3}.. positioned ~ {G} ~ run function wt:reus/steen_neer"])
    p.zet("reus/steen_neer", ["kill @e[type=block_display,tag=wt.rcirk,distance=..1]", f"execute as @a[scores={{wt.baan={BAAN}}},distance=..2.7] at @s run function wt:reus/au", 'particle block{block_state:"minecraft:deepslate"} ~ ~.5 ~ 1 .5 1 .2 90 force', "particle explosion ~ ~.5 ~ .4 .2 .4 0 2 force", "playsound block.deepslate.break hostile @a[distance=..40] ~ ~ ~ 2 .6", "playsound entity.generic.explode hostile @a[distance=..40] ~ ~ ~ .7 1.2", "execute on passengers run kill @s", "kill @s"])


def golf(p):
    """Een gloeiende ring die over het veld rolt. Springen dus."""
    n, stap = 18, 12.5
    lijst = [(b, y, h, d, (k - (n - 1) / 2) * stap) for k in range(n) for b, y, h, d in (("magenta_concrete", .2, .4, .5), ("magenta_stained_glass", .45, .9, .3))]
    deel = lambda q, r: Deel("", q[0], (0, q[1], r), (2 * r * math.tan(math.radians(stap / 2)) + .1, q[2], q[3])).zet((0, 0, 0), q_as(Y, q[4]))
    eind = 2 + GOLF_STAP * GOLF_TIK
    p.zet("reus/golf", [f'summon block_display ~ ~ ~ {{Tags:["wt.rding","wt.rgolf","wt.rg{k}"],view_range:3f,brightness:{{sky:15,block:15}},block_state:{{id:"minecraft:{q[0]}"}},{deel(q, 2)}}}' for k, q in enumerate(lijst)]
          + ["scoreboard players set #rs_golf wt.sys 1", "playsound entity.generic.explode hostile @a[distance=..70] ~ ~ ~ 3 .5", "playsound entity.warden.sonic_boom hostile @a[distance=..70] ~ ~ ~ 2 .6", "particle explosion ~ ~.5 ~ 5 .3 1 0 10 force", 'particle block{block_state:"minecraft:end_stone_bricks"} ~ ~.3 ~ 6 .3 1.5 .3 200 force'])
    p.zet("reus/golf_rol", [f"data merge entity @e[type=block_display,tag=wt.rg{k},distance=..1,limit=1] {{start_interpolation:0,interpolation_duration:{GOLF_TIK},{deel(q, eind)}}}" for k, q in enumerate(lijst)])
    raakt = lambda k: f"as @a[scores={{wt.baan={BAAN}}},distance={num(round(max(0, 2 + GOLF_STAP * k - .8), 2))}..{num(round(2 + GOLF_STAP * k + .8, 2))}] at @s unless block ~ ~-.35 ~ #wt:straal run function wt:reus/au"
    p.zet("reus/golf_tik", ["scoreboard players add #rs_golf wt.sys 1", als("rs_golf", 3) + GOLF[8:] + "run function wt:reus/golf_rol"] + [als("rs_golf", k + 4) + GOLF[8:] + raakt(k) for k in range(GOLF_TIK)] + [als("rs_golf", f"{GOLF_TIK + 4}..") + "run kill @e[type=block_display,tag=wt.rgolf]", als("rs_golf", f"{GOLF_TIK + 4}..") + "run scoreboard players set #rs_golf wt.sys 0"])


def speler(p):
    sx, sz = PX + E.STOP[0] + .5, PZ + E.STOP[1] + .5
    zero = lambda q: f"execute if score @s wt.{q} matches 1.. run scoreboard players remove @s wt.{q} 1"
    p.zet(f"baan/tik{BAAN}", ["execute unless dimension wt:leegte run return run function wt:baan/gestopt", f"execute if entity @s[y=-64,dy={E.Y - 9 + 64}] run function wt:reus/gevallen", zero("veilig"), zero("hmeld"), f"execute if score @s wt.veilig matches {VEILIG - 6} run effect clear @s levitation", "execute if score @s wt.snap matches 1.. run function wt:reus/versuft_tik",
                              f"execute if score @s wt.op matches 0 if entity @s[x={sx},y={G},z={sz},distance=..1] run return run function wt:baan/gestopt", f"execute unless entity @s[x={sx},y={G},z={sz},distance=..1.5] run scoreboard players set @s wt.op 0", als("fase4", 1) + "if score @s wt.hmeld matches 0 run function wt:reus/toon"])
    p.zet("reus/gevallen", ["function wt:reus/start_plek", "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .6 1.3", "execute if score #reus wt.sys matches 3 at @s run function wt:reus/au"])
    p.zet("reus/au", ["execute unless score #reus wt.sys matches 3 run return 0", "execute if score @s wt.veilig matches 1.. run return 0", "execute if score @s wt.snap matches 1.. run return 0", "scoreboard players remove @s wt.hart 1", f"scoreboard players set @s wt.veilig {VEILIG}", "effect give @s levitation 1 9 true", "title @s times 0 6 8", "title @s subtitle " + j({"text": "-1 ❤", "color": "red"}), 'title @s title ""',
                      "playsound entity.player.attack.crit player @s ~ ~ ~ 1 .7", "playsound entity.iron_golem.damage player @a[distance=..20] ~ ~ ~ .8 .7", "particle crit ~ ~1 ~ .4 .6 .4 .3 25 normal", "execute if score @s wt.hart matches ..0 run function wt:reus/versuft"])
    p.zet("reus/versuft", [f"scoreboard players set @s wt.snap {VERSUFT}", "effect give @s slowness 4 6 true", "effect give @s blindness 2 0 true", "title @s times 2 40 10", "title @s subtitle " + j({"text": I["versuft_onder"], "color": "gray"}), "title @s title " + j({"text": I["versuft"], "color": "yellow"}), "playsound entity.zombie_villager.cure player @s ~ ~ ~ .4 1.6"])
    kring = [f"execute if score #fase20 wt.sys matches {k} run particle wax_on ~{num(.6 * math.cos(math.tau * k / 20))} ~2.15 ~{num(.6 * math.sin(math.tau * k / 20))} 0 0 0 0 1 normal" for k in range(20)]
    p.zet("reus/versuft_tik", ["scoreboard players remove @s wt.snap 1", *kring, "execute if score @s wt.snap matches 1.. run return 0", f"scoreboard players set @s wt.hart {HARTEN}", "scoreboard players set @s wt.veilig 50", "effect clear @s slowness", "playsound block.respawn_anchor.set_spawn player @s ~ ~ ~ .7 1.5"])
    harten = lambda h: [{"text": "❤" * h, "color": "red"}, {"text": "❤" * (HARTEN - h) + "    ", "color": "dark_gray"}]
    tip = [(als("rs_open", 1), I["tip_hart"], "light_purple"), (als("rs_a", "1..3") + "if score #rs_at wt.sys matches ..30 ", I["tip_vuist"], "red"), (als("rs_golf", "1..40"), I["tip_golf"], "red"), (als("rs_a", 4) + "if score #rs_at wt.sys matches ..32 ", I["tip_golf"], "red"), (als("rs_a", 5), I["tip_steen"], "red")]
    lijn = lambda h, rest: "title @s actionbar " + j(["", *harten(h), *rest])
    over = [{"text": I["geraakt"] + " ", "color": "gray"}, {"score": {"name": "@s", "objective": "wt.raakt"}, "color": "yellow"}]
    p.zet("reus/toon", [als("reus", "4..") + "run return 0"] + [f"execute if score @s wt.hart matches {h} run return run function wt:reus/toon{h}" for h in range(HARTEN + 1)])
    for h in range(HARTEN + 1):
        p.zet(f"reus/toon{h}", ["execute unless score #reus wt.sys matches 3 run return run " + lijn(h, [{"text": I["maak_klaar"], "color": "aqua"}])] + [v + "run return run " + lijn(h, [{"text": tekst, "color": k, "bold": True}]) for v, tekst, k in tip] + [lijn(h, over)])
    p.zet("reus/klik", ["execute if score @s wt.snap matches 1.. run return 0", "execute if score @s wt.wacht > #tik wt.sys run return 0", "swing @s mainhand", f"{O} @s wt.wacht = #tik wt.sys", f"scoreboard players add @s wt.wacht {round(S['toverduel']['herlaad_seconden'] * 20)}", "function wt:straal/schiet"])


def raken(p):
    """Uitgevoerd als de straal, op de plek waar hij de reus raakt; #did = het nummer van wie schoot."""
    p.zet("reus/geraakt", [f"scoreboard players set #sch {TMP} 1", f"execute if score #rs_open wt.sys matches 1 if entity @e[type=interaction,tag=wt.raak,tag=wt.rv_hart,distance=..40] run scoreboard players set #sch {TMP} {KRIT}", "tag @e[tag=wt.raak] remove wt.raak", "execute positioned ^ ^ ^-.45 run function wt:straal/klap", "function wt:straal/weg", "execute unless score #reus wt.sys matches 3 run return 0",
                           f"{O} #rs_hp wt.sys -= #sch {TMP}", f"execute as {MEE} if score @s wt.did = #did {TMP} at @s run function wt:reus/raak", 'particle block{block_state:"minecraft:deepslate"} ~ ~ ~ .5 .5 .5 .1 16 force', f"execute if score #sch {TMP} matches 1 run return run playsound entity.iron_golem.damage hostile @a[distance=..70] ~ ~ ~ 1.2 .6",
                           "particle electric_spark ~ ~ ~ .8 .8 .8 1 30 force", 'particle item{item:"minecraft:amethyst_shard"} ~ ~ ~ .5 .5 .5 .25 24 force', "playsound block.amethyst_cluster.break hostile @a[distance=..70] ~ ~ ~ 2 .8", "playsound entity.warden.hurt hostile @a[distance=..70] ~ ~ ~ 1.5 .7"])
    ding = lambda tekst, k: ["title @s actionbar " + j({"text": tekst, "color": k, "bold": True}), "scoreboard players set @s wt.hmeld 8"]
    p.zet("reus/raak", [f"{O} @s wt.raakt += #sch {TMP}", "playsound entity.arrow.hit_player player @s ~ ~ ~ .6 1", f"execute if score #sch {TMP} matches {KRIT} run function wt:reus/raak_hart"])
    p.zet("reus/raak_hart", ["playsound entity.arrow.hit_player player @s ~ ~ ~ .8 1.7", *ding("✦ " + I["raak_hart"] + " ✦", "light_purple")])


def einde(p):
    uit = lambda q, k: round(((k * 7919 + q * 104729) % 1000) / 500 - 1, 3)                                  # vaste "toevalsgetallen"
    weg = []
    for n, d in enumerate(M.DELEN):          # elk brok vliegt een andere kant op en valt de diepte in
        plek = M.geraamte("dood")["romp"][0]
        wie = Deel("", d.blok, (18 * uit(1, n), -38 + 9 * uit(2, n), 6 + 12 * uit(3, n)), tuple(v * .8 for v in (d.maat if d.maat[2] >= 1 else (*d.maat[:2], 1))), q_as((.6, .64, .48), 300 * uit(4, n)))
        weg.append(f"data merge entity @e[type=block_display,tag=wt.rd{n},distance=..2,limit=1] {{start_interpolation:0,interpolation_duration:{44 + (n * 13) % 22},{wie.zet(plek, EEN)}}}")
    p.zet("reus/uiteen", weg + ["particle explosion_emitter ~ ~8 ~4 4 5 3 0 6 force", "particle flash{color:[1.,.5,1.,1.]} ~ ~7 ~8 0 0 0 0 1 force", "particle end_rod ~ ~8 ~6 5 7 4 .5 260 force", "playsound entity.generic.explode hostile @a[distance=..90] ~ ~ ~20 4 .5", "playsound entity.warden.death hostile @a[distance=..90] ~ ~ ~20 4 .7", "playsound block.end_portal.spawn hostile @a[distance=..90] ~ ~ ~20 1 1.3"])
    p.zet("reus/verslagen", ["scoreboard players set #reus wt.sys 4", "scoreboard players set #rs_t wt.sys 300", "scoreboard players set #rs_hp wt.sys 0", "scoreboard players set #rs_golf wt.sys 0", "function wt:reus/veld_leeg", HIER + "run function wt:reus/h_brul", HIER + "run playsound entity.warden.hurt hostile @a[distance=..90] ~ ~ ~20 4 .5"])
    p.zet("reus/veld_leeg", ["kill @e[type=interaction,tag=wt.rvlak]", "execute as @e[type=item_display,tag=wt.rsteen] on passengers run kill @s", "kill @e[type=item_display,tag=wt.rsteen]", "kill @e[type=block_display,tag=wt.rcirk]", "kill @e[type=block_display,tag=wt.rgolf]"])
    knal = [als("rs_t", 292 - 7 * k) + HIER[8:] + f"positioned ~{x} ~{y} ~{z} run function wt:reus/knal" for k, (x, y, z) in enumerate(((3, 8, 5), (-5, 12, 4), (1, 4, 6), (7, 11, 4), (-3, 6, 6), (0, 14, 5), (-7, 9, 4), (4, 5, 7), (-1, 10, 7)))]
    p.zet("reus/knal", ["particle explosion ~ ~ ~ 1 1 1 0 5 force", "particle end_rod ~ ~ ~ .5 .5 .5 .3 20 force", "playsound entity.generic.explode hostile @a[distance=..90] ~ ~ ~ 2 1"])
    feest = [als("rs_t", 196 - 12 * k) + VELD[8:] + "run " + vuurwerk(f"~{x} ~1 ~{z}", k, 18) for k, (x, z) in enumerate(((-8, -4), (8, -4), (0, 6), (-12, 4), (12, 4), (0, -8), (-5, 9), (5, 9)))]
    p.zet("reus/stand4", ["execute if score #rs_n wt.sys matches 0 run return run function wt:reus/sluit", *knal, als("rs_t", 268) + HIER[8:] + "run function wt:reus/h_dood", als("rs_t", 228) + HIER[8:] + "run function wt:reus/uiteen", als("rs_t", 205) + "run function wt:reus/gewonnen", *feest,
                          als("rs_t", "90..225") + "if score #fase4 wt.sys matches 0 " + VELD[8:] + 'run particle item{item:"minecraft:gold_nugget"} ~ ~14 ~ 11 1 9 0 9 force', als("rs_t", 158) + "run kill @e[type=block_display,tag=wt.rlijf]", als("rs_t", "..0") + "run function wt:reus/sluit"])
    lijst = [{"selector": f"@a[scores={{wt.baan={BAAN},wt.raakt={I['minstens_raak']}..}}]", "color": "yellow"}]
    p.zet("reus/gewonnen", [f"title {MEE} times 5 60 15", f"title {MEE} subtitle " + j({"text": I["gewonnen_onder"], "color": "white"}), f"title {MEE} title " + j({"text": I["gewonnen"], "color": "gold"}), "tellraw @a " + j(["", {"text": I["bericht"], "color": "gold"}, *lijst]), f"execute as {MEE} at @s run playsound ui.toast.challenge_complete player @s ~ ~ ~ 1 1",
                            f"execute as {MEE} if score @s wt.raakt matches {I['minstens_raak']}.. at @s run function wt:reus/beloning"])
    p.zet("reus/beloning", ["scoreboard players add @s wt.trof 1", "execute unless score @s wt.toren matches 1.. run return run tellraw @s " + j({"text": I["geen_toren"], "color": "yellow"}), *["function wt:ster/gepakt"] * I["prijs"], "tellraw @s " + j([{"text": I["beloning"].format(n=I["prijs"]), "color": "green"}]), "function wt:speler/versier"])
    p.zet("reus/tijd_op", ["scoreboard players set #reus wt.sys 5", "scoreboard players set #rs_t wt.sys 90", "function wt:reus/veld_leeg", "scoreboard players set #rs_golf wt.sys 0", f"title {MEE} times 5 50 15", f"title {MEE} subtitle " + j({"text": I["tijd_op_onder"], "color": "white"}), f"title {MEE} title " + j({"text": I["tijd_op"], "color": "yellow"}), HIER + "run function wt:reus/h_brul", HIER + "run playsound entity.warden.roar hostile @a[distance=..90] ~ ~ ~20 4 .6",
                          f"execute as {MEE} if score @s wt.raakt matches {I['minstens_raak']}.. if score @s wt.toren matches 1.. at @s run function wt:reus/troost"])
    p.zet("reus/troost", ["function wt:ster/gepakt", "function wt:ster/gepakt"])
    p.zet("reus/stand5", [als("rs_t", 56) + HIER[8:] + "run function wt:reus/h_grijp", als("rs_t", 30) + HIER[8:] + "run function wt:reus/h_onder", als("rs_t", 28) + "run kill @e[type=block_display,tag=wt.rlijf]", als("rs_t", "..0") + "run function wt:reus/sluit"])
    p.zet("reus/sluit", ["scoreboard players set #reus wt.sys 0", f"scoreboard players set #rs_wacht wt.sys {max(1, I['elke_minuten']) * 1200}", "scoreboard players set #rs_golf wt.sys 0", "bossbar set wt:reus players", f"execute as {MEE} run function wt:baan/weg", "kill @e[tag=wt.rding]", f"execute in wt:leegte run forceload remove {LADEN}"])


def tik_regel():
    return "function wt:reus/tik"


def menu_regel(m):
    return m + f"{NR_MEE} run return run function wt:reus/mee"
