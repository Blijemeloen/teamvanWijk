"""Drakenei: sluip naar het gouden ei terwijl de draak slaapt. Kijkt hij? Dan sta je stil, of je zit achter een rots.

Het werkt als Annemaria Koekoek. Wie beweegt terwijl hij je ziet, krijgt een vuurstraal en begint opnieuw bij de streep;
je raakt er niets door kwijt. Kan alleen of met meer spelers, drie eieren per potje.
#draak: 1 = aftellen, 2 = sluipen, 3 = iemand heeft het ei. #dr_fase: 0 = slaapt, 1 = beweegt, 2 = kijkt.
"""
import math

import draakmodel as M
import draakontwerp as E
from ascensie import O, vuurwerk
from banen import TOETS
from duel import knop
from eco import S
from pak import TMP, j, num
from spreuken import teller
from fx import groei
from straalvormen import stof, teken_nbt, vorm, vuur as _vuur

I = S["drakenei"]
BAAN, NR_MEE = 7, 19
MEE = f"@a[scores={{wt.baan={BAAN}}}]"
PX, PZ = E.PLEK
GROND = E.Y + 1
AX, AZ = PX + E.DRAAK[0] + .5, PZ + E.DRAAK[1] + .5                     # het midden van de draak
EX, EZ = PX + E.EI[0] + .5, PZ + E.EI[1] + .5
STREEP = PZ + E.START_Z
HIER = f"execute in wt:leegte positioned {num(AX)} {GROND} {num(AZ)} "
LADEN = f"{PX + E.LAADT[0]} {PZ + E.LAADT[1]} {PX + E.LAADT[2]} {PZ + E.LAADT[3]}"
GLIJ = {"slaap": 18, "half": 12, "midden": 9, "links": 9, "rechts": 9, "vuur_midden": 4, "vuur_links": 4, "vuur_rechts": 4, "brul": 9}
KANTEN = ("links", "midden", "rechts")
RESPIJT = 9                                  # zoveel tikken na het openen van zijn ogen mag je nog uitrollen
BRAND = 18                                   # zo lang duurt een vuurstraal
LOOPT = 'if predicate {type:"minecraft:any_of",terms:[' + ",".join(TOETS(k)[len("if predicate "):] for k in ("forward", "backward", "left", "right", "jump")) + "]}"


def wereld(v):
    return f"{num(AX + v[0])} {num(GROND + v[1])} {num(AZ + v[2])}"


OOG = wereld(M.bek("midden")[1])


def allen(regel):
    return f"execute as {MEE} at @s run {regel}"


def maak(p, fx):
    p.zet("draak/laad", ["bossbar add wt:draak " + j({"text": I["naam"]}), "bossbar set wt:draak style notched_10", "bossbar set wt:draak color green", f"bossbar set wt:draak max {I['ronde_seconden']}", "scoreboard players add #draak wt.sys 0"])
    lijf(p)
    drijf = lambda t, maat: groei(15, (.55 * math.sin(t / 6), .06 * t - .125 * maat, 0), (maat,) * 3, None, f"text_opacity:{-6 if t < 20 else 120 if t < 40 else 40}b,")
    fx.zet("zzz", [("text_display", "~ ~ ~", teken_nbt("Z", "c8e8ff", .6, False), {1: [drijf(16, 3)], 16: [drijf(32, 4)], 31: [drijf(46, 5)]}, 46)])
    meedoen(p)
    verloop(p)
    speler(p)
    vuur(p)
    einde(p)


def lijf(p):
    start = M.houding("slaap")
    p.zet("draak/maak", ["kill @e[tag=wt.draakje]"] + [f'summon block_display ~ ~ ~ {{Tags:["wt.draakje","wt.dd{n}"],view_range:4f,brightness:{{sky:12,block:12}},block_state:{blok(d.blok)},{start[n]}}}' for n, d in enumerate(M.DELEN)]
          + [f'summon marker {OOG} {{Tags:["wt.draakje","wt.droog"]}}', f'summon item_display {num(EX)} {num(E.Y + 2.05)} {num(EZ)} {{Tags:["wt.draakje","wt.drei"],teleport_duration:2,Passengers:[{",".join(ei())}]}}'])
    zet = lambda n, duur, t: f"data merge entity @e[type=block_display,tag=wt.dd{n},distance=..2,limit=1] {{start_interpolation:0,interpolation_duration:{duur},{t}}}"
    for h in M.HOUDING:
        nu = M.houding(h)
        p.zet(f"draak/{h}", [zet(n, GLIJ[h], nu[n]) for n, d in enumerate(M.DELEN) if d.groep not in ("vast", "romp")])
    for naam, adem in (("adem_in", True), ("adem_uit", False)):
        nu = M.houding("slaap", adem)
        p.zet(f"draak/{naam}", [zet(n, 24, nu[n]) for n, d in enumerate(M.DELEN) if d.groep == "romp"])


def ei():
    """Gouden ei uit zes gestapelde plakken, met een donkere band van schubben."""
    uit, y = [], 0
    for breed, hoog, b in ((.62, .14, "yellow_concrete"), (.94, .22, "yellow_concrete"), (1.1, .34, "gold_block"), (1, .3, "yellow_concrete"), (.78, .24, "yellow_concrete"), (.48, .16, "yellow_concrete")):
        uit.append(f'{{id:"minecraft:block_display",Tags:["wt.draakje","wt.eideel"],teleport_duration:2,view_range:4f,Glowing:1b,glow_color_override:16763904,brightness:{{sky:15,block:15}},block_state:{{id:"minecraft:{b}"}},{vorm((-breed / 2, y, -breed / 2), (breed, hoog, breed))}}}')
        y += hoog
    return uit


def blok(b):
    naam, _, rest = b.partition("[")
    props = ",".join(f'{k}:"{v}"' for k, v in (q.split("=") for q in rest.rstrip("]").split(",") if q))
    return f'{{id:"minecraft:{naam}"' + (f",Properties:{{{props}}}" if props else "") + "}"


def meedoen(p):
    p.zet("draak/mee", ["execute if score @s wt.intro matches 1.. run return 0", "execute unless score #spel_klaar wt.sys matches 1 run return run title @s actionbar " + j({"text": S["spellen"]["nog_niet"], "color": "yellow"}), f"execute if score @s wt.baan matches {BAAN} run return 0", "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", "function wt:dier/weg", "execute unless score #draak wt.sys matches 1.. run function wt:draak/open",
                        f"scoreboard players set @s wt.baan {BAAN}", *[f"scoreboard players set @s wt.{q} 0" for q in ("punt", "snap", "hmeld", "klok")], "scoreboard players set @s wt.op 1", "scoreboard players add @s wt.ei 0", "function wt:draak/start_plek", "tellraw @s " + j({"text": I["uitleg"], "color": "aqua"}), "execute at @s run playsound entity.ender_dragon.ambient player @s ~ ~ ~ .5 .6"])
    p.zet("draak/open", ["scoreboard players set #draak wt.sys 1", "scoreboard players set #dr_ronde wt.sys 1", f"scoreboard players set #dr_t wt.sys {I['wacht_seconden'] * 20}", "scoreboard players set #dr_fase wt.sys 0", "scoreboard players set #dr_ft wt.sys 0", "scoreboard players set #dr_vuur wt.sys 0", f"execute in wt:leegte run forceload add {LADEN}",
                         "schedule function wt:draak/maak_straks 5t", "tag @s add wt.eerst", "execute as @a[tag=!wt.eerst,scores={wt.gezien=1..}] unless score @s wt.intro matches 1.. run tellraw @s " + j([{"selector": "@a[tag=wt.eerst]"}, {"text": I["begonnen"], "color": "gray"}, knop(I["doe_mee"], NR_MEE, "green", I["knop_uitleg"])]), "tag @s remove wt.eerst"])
    p.zet("draak/maak_straks", ["execute unless score #draak wt.sys matches 1.. run return 0", HIER + "unless loaded ~ ~ ~ run return run schedule function wt:draak/maak_straks 5t", HIER + "run function wt:draak/maak"])
    p.zet("draak/start_plek", [f"execute store result score #k {TMP} run random value 0..8"] + [f"execute if score #k {TMP} matches {k} in wt:leegte run tp @s {num(PX + .5 + 1.5 * (k - 4))} {GROND} {num(STREEP + 2.5 + .8 * (k % 2))} 180 0" for k in range(9)])
    p.zet("draak/uit", [f"scoreboard players set @s wt.snap 0", "effect clear @s slowness", "execute if score @s wt.gek matches 1.. run scoreboard players set @s wt.gek 1", "execute in minecraft:overworld run tp @s 0.5 64 19.5 180 0", "title @s clear"])


def verloop(p):
    rondes = I["rondes"]
    p.zet("draak/tik", ["scoreboard players remove #dr_t wt.sys 1", f"execute store result score #n {TMP} if entity {MEE}", f"execute if score #n {TMP} matches 0 run return run function wt:draak/sluit",
                        "execute if score #fase40 wt.sys matches 2 unless score #draak wt.sys matches 3 " + HIER[8:] + "run function wt:draak/adem_in", "execute if score #fase40 wt.sys matches 26 " + HIER[8:] + "run function wt:draak/adem_uit",
                        HIER + "as @e[type=item_display,tag=wt.drei,distance=..30] at @s run function wt:draak/ei_tik", "execute if score #fase10 wt.sys matches 6 run function wt:draak/balk"] + [f"execute if score #draak wt.sys matches {k} run return run function wt:draak/stand{k}" for k in (1, 2, 3)])
    p.zet("draak/ei_tik", ["rotate @s ~5 0", "execute on passengers run rotate @s ~5 0", "execute if score #fase8 wt.sys matches 3 run particle end_rod ~ ~ ~ .5 .5 .5 .01 2 force", "execute if score #fase4 wt.sys matches 1 run " + stof("ffd860", 1, spreid=.5, n=2)])
    sec = {"score": {"name": "#b", "objective": TMP}, "color": "yellow"}
    ronde = [{"text": f"{I['naam']}  ·  {I['ronde']} ", "color": "gold"}, {"score": {"name": "#dr_ronde", "objective": "wt.sys"}, "color": "gold"}, {"text": f"/{rondes}  ·  ", "color": "gold"}]
    p.zet("draak/balk", [f"scoreboard players set #a {TMP} 20", f"{O} #b {TMP} = #dr_t wt.sys", f"{O} #b {TMP} /= #a {TMP}", HIER + "run bossbar set wt:draak players @a[distance=..75]",
                         f"execute if score #draak wt.sys matches 1 run bossbar set wt:draak value {I['ronde_seconden']}", "execute if score #draak wt.sys matches 1 run bossbar set wt:draak name " + j([{"text": I["begint_over"] + " ", "color": "gold"}, sec, {"text": " s", "color": "yellow"}]),
                         f"execute if score #draak wt.sys matches 2 store result bossbar wt:draak value run scoreboard players get #b {TMP}"]
          + [f"execute if score #draak wt.sys matches 2 if score #dr_fase wt.sys matches {k} run bossbar set wt:draak {wat}" for k, kleur, tekst, t in ((0, "green", I["slaapt"], "green"), (1, "yellow", I["beweegt"], "yellow"), (2, "red", I["kijkt"], "red")) for wat in (f"color {kleur}", "name " + j([*ronde, {"text": tekst, "color": t}]))])
    tel = [r for t, c in ((60, "3"), (40, "2"), (20, "1")) for r in (f"execute if score #dr_t wt.sys matches {t} run title {MEE} times 0 18 4", f"execute if score #dr_t wt.sys matches {t} run title {MEE} title " + j({"text": c, "color": "yellow"}), f"execute if score #dr_t wt.sys matches {t} " + allen("playsound block.note_block.pling player @s ~ ~ ~ 1 .9")[8:])]
    p.zet("draak/stand1", ["function wt:draak/snurk", *tel, "execute if score #dr_t wt.sys matches ..0 run function wt:draak/begin"])
    p.zet("draak/begin", ["scoreboard players set #draak wt.sys 2", f"scoreboard players set #dr_t wt.sys {I['ronde_seconden'] * 20}", f"title {MEE} times 0 20 8", f"title {MEE} title " + j({"text": I["start"], "color": "gold"}), allen("playsound block.bell.use player @s ~ ~ ~ .7 1.4"), "function wt:draak/slaap_in"])
    # slapen: elke ronde iets korter
    lang, kort = [round(v * 20) for v in I["slaap_seconden"][::-1]]
    p.zet("draak/slaap_in", ["scoreboard players set #dr_fase wt.sys 0", f"execute store result score #dr_ft wt.sys run random value {kort}..{lang}", *[f"execute if score #dr_ronde wt.sys matches {k}.. run scoreboard players remove #dr_ft wt.sys 8" for k in range(2, rondes + 1)], HIER + "run function wt:draak/slaap"])
    zzz = tuple(a + b for a, b in zip(M.bek("slaap")[0], (0, 1.1, .2)))
    p.zet("draak/snurk", ["execute unless score #dr_fase wt.sys matches 0 run return 0", f"execute if score #fase40 wt.sys matches 26 run scoreboard players set #bol_tijd wt.sys 90", f"execute if score #fase40 wt.sys matches 26 in wt:leegte positioned {wereld(zzz)} run function wt:fx/zzz", f"execute if score #fase40 wt.sys matches 24..34 in wt:leegte run particle campfire_cosy_smoke {wereld(M.bek('slaap')[0])} .1 .1 .1 .01 1 force",
                          *[f"execute if score #fase40 wt.sys matches {t} in wt:leegte positioned {wereld((3, 1, 9))} run playsound {g} neutral @a[distance=..60] ~ ~ ~ {v} {h}" for t, g, v, h in ((2, "entity.sniffer.sniffing", 2.5, .55), (26, "entity.ravager.ambient", 1.4, .5))]])
    p.zet("draak/stand2", ["execute if score #dr_vuur wt.sys matches 1.. run function wt:draak/vuur_tik", "scoreboard players remove #dr_ft wt.sys 1", "function wt:draak/snurk", "execute if score #dr_fase wt.sys matches 0 if score #dr_ft wt.sys matches ..0 run return run function wt:draak/half_in", "execute if score #dr_fase wt.sys matches 1 if score #dr_ft wt.sys matches ..0 run return run function wt:draak/wakker_in",
                           "execute if score #dr_fase wt.sys matches 2 run function wt:draak/wakker_tik", "execute if score #dr_t wt.sys matches ..0 run function wt:draak/tijd_op"])
    p.zet("draak/half_in", ["scoreboard players set #dr_fase wt.sys 1", f"scoreboard players set #dr_ft wt.sys {round(I['waarschuwing_seconden'] * 20)}", HIER + "run function wt:draak/half", HIER + "run playsound entity.ender_dragon.growl neutral @a[distance=..75] ~ ~4 ~12 3 .6", allen("playsound block.note_block.bass player @s ~ ~ ~ 1 .7"), HIER + "run particle campfire_cosy_smoke ~ ~1 ~6 3 .3 4 .02 30 force", "function wt:draak/balk"])
    p.zet("draak/wakker_in", ["scoreboard players set #dr_fase wt.sys 2", f"execute store result score #dr_ft wt.sys run random value {round(I['kijk_seconden'][0] * 20)}..{round(I['kijk_seconden'][1] * 20)}", "scoreboard players set #dr_wk wt.sys 0", "function wt:draak/kijk_om", allen("playsound block.note_block.didgeridoo player @s ~ ~ ~ 1 .5"), "function wt:draak/balk"])
    p.zet("draak/kijk_om", ["scoreboard players add #dr_kijk wt.sys 1", "execute unless score #dr_kijk wt.sys matches 1..4 run scoreboard players set #dr_kijk wt.sys 1", *[f"execute if score #dr_kijk wt.sys matches {k} " + HIER[8:] + f"run function wt:draak/{h}" for k, h in enumerate(("midden", "links", "midden", "rechts"), 1)]])
    p.zet("draak/wakker_tik", ["scoreboard players add #dr_wk wt.sys 1", "execute if score #dr_vuur wt.sys matches 1.. run return 0", "scoreboard players set #k " + f"{TMP} 17", f"{O} #a {TMP} = #dr_wk wt.sys", f"{O} #a {TMP} %= #k {TMP}", f"execute if score #a {TMP} matches 0 run function wt:draak/kijk_om", "execute if score #dr_ft wt.sys matches ..0 run function wt:draak/slaap_in"])
    p.zet("draak/tijd_op", ["scoreboard players set #draak wt.sys 3", "scoreboard players set #dr_t wt.sys 60", "scoreboard players set #dr_vuur wt.sys 0", f"title {MEE} times 3 40 10", f'title {MEE} subtitle ""', f"title {MEE} title " + j({"text": I["tijd_op"], "color": "yellow"}), "function wt:draak/slaap_in"])


def speler(p):
    zien = [f"scoreboard players set #zie {TMP} 0", f"scoreboard players set #st {TMP} 44", f"execute anchored eyes positioned ^ ^ ^ facing {OOG} run function wt:draak/zie"]
    p.zet("draak/zie", [f"execute unless block ~ ~ ~ #wt:straal run return 0", f"scoreboard players remove #st {TMP} 1", f"execute if score #st {TMP} matches ..0 run return 0", f"execute if entity @e[type=marker,tag=wt.droog,distance=..1.6] run return run scoreboard players set #zie {TMP} 1", "execute positioned ^ ^ ^.8 run function wt:draak/zie"])
    p.zet("draak/kijk", zien)
    sx, sz = PX + E.STOP[0] + .5, PZ + E.STOP[1] + .5
    voor = f"if entity @s[x={PX - 60},y=0,z={STREEP - 120},dx=120,dy=300,dz=119.7]"       # voorbij de streep
    p.zet(f"baan/tik{BAAN}", ["execute unless dimension wt:leegte run return run function wt:baan/gestopt", f"execute if entity @s[y=-64,dy={E.Y - 8 + 64}] run return run function wt:draak/start_plek", "execute if score @s wt.snap matches 1.. run return run function wt:draak/brandt", "execute if score @s wt.hmeld matches 1.. run scoreboard players remove @s wt.hmeld 1",
                              f"execute if score @s wt.op matches 0 if entity @s[x={sx},y={GROND},z={sz},distance=..1] run return run function wt:baan/gestopt", f"execute unless entity @s[x={sx},y={GROND},z={sz},distance=..1.5] run scoreboard players set @s wt.op 0", "execute if score #fase40 wt.sys matches 5 run effect give @s slowness 4 1 true",
                              f"execute if score #draak wt.sys matches 1 {voor} run return run function wt:draak/te_vroeg", "execute unless score #draak wt.sys matches 2 run return 0",
                              f"execute positioned {num(EX)} {E.Y + 2} {num(EZ)} if entity @s[distance=..2.3] run return run function wt:draak/gepakt",
                              f"execute if score #dr_fase wt.sys matches 2 if score #dr_wk wt.sys matches {RESPIJT}.. {voor} {LOOPT} run function wt:draak/beweegt", f"execute if score #dr_fase wt.sys matches 0 if score #dr_ft wt.sys matches 8.. if block ~ ~-.3 ~ bone_block {LOOPT} run function wt:draak/krak",
                              "execute if score #fase4 wt.sys matches 1 if score @s wt.hmeld matches 0 run function wt:draak/toon"])
    p.zet("draak/te_vroeg", ["function wt:draak/start_plek", "title @s actionbar " + j({"text": I["te_vroeg"], "color": "yellow"}), "scoreboard players set @s wt.hmeld 20"])
    p.zet("draak/beweegt", ["function wt:draak/kijk", f"execute if score #zie {TMP} matches 1 run function wt:draak/gesnapt"])
    p.zet("draak/krak", ["scoreboard players set #dr_ft wt.sys 1", "playsound entity.skeleton.hurt player @a[distance=..40] ~ ~ ~ 1.5 .7", "playsound block.bone_block.break player @a[distance=..40] ~ ~ ~ 2 .8", 'particle block{block_state:"minecraft:bone_block"} ~ ~.1 ~ .3 .05 .3 0 25 force', f"title {MEE} actionbar " + j({"text": I["krak"], "color": "yellow", "bold": True}), f"scoreboard players set {MEE} wt.hmeld 16"])
    ei = [{"text": "     ⬮ ", "color": "gold"}, {"score": {"name": "@s", "objective": "wt.punt"}, "color": "yellow"}]
    toon = lambda tekst, kleur, **k: "title @s actionbar " + j([{"text": tekst, "color": kleur, **k}, *ei])
    p.zet("draak/toon", ["execute if score #dr_fase wt.sys matches 0 run return run " + toon(I["sluip"], "green"), "execute if score #dr_fase wt.sys matches 1 run return run " + toon(I["sta_stil"], "yellow", bold=True), "function wt:draak/kijk",
                         f"execute if score #zie {TMP} matches 1 run return run " + toon(I["hij_kijkt"], "red", bold=True), toon(I["verstopt"], "aqua")])
    hoera = [vuurwerk(f"~{dx} ~4 ~{dz}", k, 12) for k, (dx, dz) in enumerate(((3, 2), (-3, 1), (0, 4)))]
    p.zet("draak/gepakt", ["scoreboard players add @s wt.punt 1", "scoreboard players add @s wt.ei 1", "scoreboard players set #draak wt.sys 3", "scoreboard players set #dr_t wt.sys 110", "scoreboard players set #dr_vuur wt.sys 0", "tag @s add wt.eerst", f"tellraw {MEE} " + j([{"selector": "@a[tag=wt.eerst]"}, {"text": I["heeft_ei"], "color": "gold"}]), f"title {MEE} times 3 45 12", f"title {MEE} subtitle " + j({"selector": "@a[tag=wt.eerst]"}), f"title {MEE} title " + j({"text": I["ei_gepakt"], "color": "gold"}), "tag @s remove wt.eerst",
                           "execute if score @s wt.toren matches 1.. run function wt:ster/gepakt", "playsound ui.toast.challenge_complete player @a[distance=..75] ~ ~ ~ 1 1.1", "particle totem_of_undying ~ ~1.5 ~ .5 .8 .5 .5 80 force", *hoera, f"execute as {MEE} at @s run playsound entity.player.levelup player @s ~ ~ ~ .7 1.4",
                           HIER + "as @e[type=item_display,tag=wt.drei,distance=..30] on passengers run data merge entity @s {view_range:0f,Glowing:0b}", HIER + "run function wt:draak/brul", "schedule function wt:draak/brult 8t"])


def vuur(p):
    """Gesnapt: zijn kop schiet naar voren en een vuurstraal rolt naar je toe."""
    p.zet("draak/gesnapt", [f"scoreboard players set @s wt.snap {BRAND}", "scoreboard players set #dr_mond wt.sys 2", f"execute if entity @s[x={PX + 6},y=0,z={PZ - 60},dx=60,dy=300,dz=120] run scoreboard players set #dr_mond wt.sys 1", f"execute if entity @s[x={PX - 65},y=0,z={PZ - 60},dx=60,dy=300,dz=120] run scoreboard players set #dr_mond wt.sys 3",
                            *[f"execute if score #dr_mond wt.sys matches {k} " + HIER[8:] + f"run function wt:draak/vuur_{h}" for k, h in enumerate(KANTEN, 1)], f"scoreboard players set #dr_vuur wt.sys {BRAND + 6}", "effect give @s slowness 1 9 true", "title @s times 0 25 10", "title @s subtitle " + j({"text": I["betrapt_onder"], "color": "yellow"}), "title @s title " + j({"text": I["betrapt"], "color": "red"}),
                            HIER + "run playsound entity.ender_dragon.growl neutral @a[distance=..75] ~ ~5 ~12 3 1.1", HIER + "run playsound entity.ender_dragon.shoot neutral @a[distance=..75] ~ ~5 ~12 3 .6", "playsound entity.ghast.scream player @s ~ ~ ~ .3 .7"])
    p.zet("draak/vuur_tik", ["scoreboard players remove #dr_vuur wt.sys 1", "execute if score #dr_vuur wt.sys matches 0 " + HIER[8:] + "run function wt:draak/midden"])
    p.zet("draak/brandt", ["scoreboard players remove @s wt.snap 1", f"scoreboard players set #st {TMP} {BRAND + 2}", f"{O} #st {TMP} -= @s wt.snap", f"{O} #st {TMP} *= #4 wt.sys", *[f"execute if score #dr_mond wt.sys matches {k} positioned {wereld(M.bek('vuur_' + h)[0])} facing entity @s eyes run function wt:draak/vlam" for k, h in enumerate(KANTEN, 1)],
                           "execute if score #fase4 wt.sys matches 0 run playsound block.fire.ambient player @a[distance=..40] ~ ~ ~ 2 .7", "execute if score @s wt.snap matches 0 run function wt:draak/geblakerd"])
    p.zet("draak/vlam", ["execute if entity @s[distance=..1.9] run return run function wt:draak/vlam_raak", _vuur("~ ~ ~", .18, 4, 3), _vuur("~ ~ ~", .4, 3, 1.6), "particle flame ~ ~ ~ .3 .3 .3 .02 1 force", f"scoreboard players remove #st {TMP} 1", f"execute if score #st {TMP} matches 1.. positioned ^ ^ ^.9 run function wt:draak/vlam"])
    p.zet("draak/vlam_raak", ["execute at @s run " + _vuur("~ ~1 ~", .6, 22, 2.6), "execute at @s run particle lava ~ ~1 ~ .4 .6 .4 0 2 force", "execute at @s run particle large_smoke ~ ~1.3 ~ .5 .7 .5 .03 8 force"])
    p.zet("draak/geblakerd", ["execute at @s run particle large_smoke ~ ~1 ~ .5 .9 .5 .05 50 force", "execute at @s run playsound block.fire.extinguish player @a[distance=..30] ~ ~ ~ 1 .8", "effect clear @s slowness", "effect give @s slowness 4 1 true", "function wt:draak/start_plek", *teller("gek", 90),
                              'item replace entity @s armor.head with minecraft:coal_block[custom_data={wt:1b,wt_gek:1b},enchantments={"minecraft:binding_curse":1},enchantment_glint_override=false]', "execute at @s run particle campfire_cosy_smoke ~ ~1.8 ~ .2 .2 .2 .02 14 force", "title @s actionbar " + j({"text": I["roet"], "color": "gray"}), "scoreboard players set @s wt.hmeld 30"])


def einde(p):
    bx, by, bz = M.bek("brul")[0]
    q = M.draai(M.kijk(0, -30), (0, 0, 1))
    # een fontein van vuur: gloed in een kegel, met vlammetjes die wegschieten
    langs = lambda a: f"{num(AX + bx + a * q[0])} {num(GROND + by + a * q[1])} {num(AZ + bz + a * q[2])}"
    spuit = [_vuur(langs(1.1 * k), round(.1 + .13 * k, 2), 5 + k, 2.4) for k in range(12)] + [f"particle flame {langs(0)} {num(q[0] + dx)} {num(q[1] + dy)} {num(q[2])} {v} 0 force" for dx, dy, v in ((0, 0, .8), (.15, .05, .7), (-.15, .05, .7), (0, .2, .75))] + [f"particle lava {langs(9)} 1 1 1 0 2 force"]
    p.zet("draak/brult", ["execute unless score #draak wt.sys matches 3 run return 0", HIER + "run playsound entity.ender_dragon.growl neutral @a[distance=..75] ~ ~8 ~8 4 .8", HIER + "run playsound entity.ender_dragon.flap neutral @a[distance=..75] ~ ~8 ~ 3 .7", "scoreboard players set #dr_spuit wt.sys 46"])
    p.zet("draak/stand3", ["scoreboard players remove #dr_spuit wt.sys 1", *[f"execute if score #dr_spuit wt.sys matches 1.. in wt:leegte run {r}" for r in spuit], "execute if score #dr_spuit wt.sys matches 1 run function wt:draak/slaap_in", "execute if score #dr_spuit wt.sys matches ..0 run function wt:draak/snurk",
                           f"execute if score #dr_t wt.sys matches ..0 if score #dr_ronde wt.sys matches {I['rondes']}.. run return run function wt:draak/einde", "execute if score #dr_t wt.sys matches ..0 run function wt:draak/volgende"])
    p.zet("draak/volgende", ["scoreboard players add #dr_ronde wt.sys 1", "scoreboard players set #draak wt.sys 1", "scoreboard players set #dr_t wt.sys 90", f"execute as {MEE} run function wt:draak/start_plek", HIER + "as @e[type=item_display,tag=wt.drei,distance=..30] on passengers run data merge entity @s {view_range:4f,Glowing:1b}", "function wt:draak/slaap_in"])
    voor, na = I["winnaar"].split("{naam}")
    p.zet("draak/einde", [f"scoreboard players set #a {TMP} 0", f"execute as {MEE} run {O} #a {TMP} > @s wt.punt", f"execute if score #a {TMP} matches 1.. as {MEE} if score @s wt.punt = #a {TMP} run tag @s add wt.kop", f"execute if score #a {TMP} matches 0 run tellraw {MEE} " + j({"text": I["niemand"], "color": "yellow"}),
                          f"execute store result score #wn {TMP} if entity {MEE}", "execute as @a[tag=wt.kop] run function wt:draak/wint", "tag @a remove wt.kop", "function wt:draak/sluit"])
    p.zet("draak/wint", ["tellraw @a " + j([{"text": voor, "color": "gold"}, {"selector": "@s"}, {"text": na, "color": "gold"}, {"score": {"name": "@s", "objective": "wt.punt"}, "color": "yellow"}, {"text": " ⬮", "color": "gold"}])]
          + [f"execute if score #wn {TMP} matches 2.. if score @s wt.toren matches 1.. run function wt:ster/gepakt"] * I["prijs_winnaar"])
    p.zet("draak/sluit", ["scoreboard players set #draak wt.sys 0", "bossbar set wt:draak players", f"tag {MEE} add wt.klaar", "execute as @a[tag=wt.klaar] run function wt:baan/weg", "tellraw @a[tag=wt.klaar] " + j([{"text": I["nog_een"] + " ", "color": "gray"}, knop(I["doe_mee"], NR_MEE)]), "tag @a remove wt.klaar", "kill @e[tag=wt.draakje]", f"execute in wt:leegte run forceload remove {LADEN}"])
