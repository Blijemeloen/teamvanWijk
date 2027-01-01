"""De Grote Poort: samen sparen voor een uur extra geld voor iedereen, en elke keer wordt de poort een stukje heler."""
import math

import eco
import plein
from ascensie import O, vuurwerk
from bouwen import Tekening
from eco import MLD, S
from pak import DONKER, GROEN, T, TMP, j, kleur_int

P = S["poort"]
DOELEN = eco.poortdoelen()
DELEN = 8                                    # zo vaak moet hij vol voor hij helemaal heel is
MIDDEN = plein.GROND + 9                     # hart van de ring
KNOPPEN = [(-3, 9, 10), (3, 9, 2), (3, -9, 10), (-3, -9, 2)]      # x, z en deel: 10 = een tiende, 2 = de helft
SCHIJF = "light_weighted_pressure_plate"


def heel_blok(d, dz, hoek):
    """Steen van de herstelde poort."""
    if d < 7.5:
        return "amethyst_block" if round(hoek) % 30 < 8 else "crying_obsidian"
    if dz == 0 and d > 8.2:
        return "gold_block" if round(hoek) % 45 < 6 else "chiseled_stone_bricks"
    return "polished_blackstone_bricks" if round(hoek) % 15 < 5 else "stone_bricks"


def delen():
    """Acht tekeningen: eerst groeien de gaten dicht, daarna gaan de ring en de kroon glanzen."""
    oud, voet = Tekening(5), Tekening()
    plein.poort(oud)
    plein.poort_voet(voet)
    gat, rest = [], []
    for dz in (-1, 0, 1):
        for x in range(-10, 11):
            for dy in range(-10, 12):
                d, hoek = math.hypot(x, dy), math.degrees(math.atan2(dy, x))
                if not 6.6 <= d <= (8.9 if dz == 0 else 8.3) or MIDDEN + dy < plein.GROND + 2:
                    continue
                plek = (x, MIDDEN + dy, dz)
                (rest if plek in oud.b else gat).append((hoek % 360, d, plek, heel_blok(d, dz, hoek % 360)))
    uit = [Tekening() for _ in range(DELEN)]
    gat.sort(key=lambda g: (g[0] - 300) % 360)                     # eerst rechtsonder, dan rechtsboven en linksboven
    for i, (_, _, plek, blok) in enumerate(gat):
        uit[i * 5 // len(gat)].b[plek] = blok
    for hoek, _, plek, blok in rest:                               # deel 6 en 7: oude stenen worden schoon
        uit[5 if (hoek - 90) % 360 < 180 else 6].b[plek] = blok
    for (x, y, z), blok in oud.b.items():
        if abs(z) > 1 and blok != voet.b.get((x, y, z)):
            uit[7].b[x, y, z] = voet.b.get((x, y, z), "air")       # puin opruimen
        elif y > plein.GROND + 2 and math.hypot(x, y - MIDDEN) > 9:
            uit[4].b[x, y, z] = "air"                              # zwevende brokken zitten weer in de ring
    k = uit[7]                                                     # kroon en kristallen
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            k.zet(x, MIDDEN + 9, z, "gold_block" if x or z else "sea_lantern")
    k.zet(0, MIDDEN + 10, 0, "amethyst_block")
    k.zet(0, MIDDEN + 11, 0, "amethyst_cluster[facing=up]")
    for x in (-7, 7):
        k.zet(x, plein.GROND + 1, 4, "gold_block"), k.zet(x, plein.GROND + 2, 4, "sea_lantern"), k.zet(x, plein.GROND + 3, 4, "amethyst_cluster[facing=up]")
        k.zet(x, plein.GROND + 1, -4, "gold_block"), k.zet(x, plein.GROND + 2, -4, "sea_lantern"), k.zet(x, plein.GROND + 3, -4, "amethyst_cluster[facing=up]")
    return uit


def balk(p, map_, pot, bar):
    """Zet de bedragen klaar als tekst en vult de balk: pot = wat erin zit, pot_doel = wat erin moet."""
    rs = [f"{O} #h {TMP} = {pot}_doel wt.vh", f"{O} #l {TMP} = {pot}_doel wt.vl", "function wt:getal/toon", f"data modify storage wt:sys {map_}.doel set from storage wt:f uit",
          f"{O} #h {TMP} = {pot} wt.vh", f"{O} #l {TMP} = {pot} wt.vl", "function wt:getal/toon", f"data modify storage wt:sys {map_}.in set from storage wt:f uit"]
    # kleine doelen tellen in miljoenen, grote in miljarden; zo past het altijd op de balk
    klein = lambda w: [f"{O} #k {TMP} = {w} wt.vl", f"{O} #k {TMP} /= #1000000 wt.sys", f"{O} #n {TMP} = {w} wt.vh", f"{O} #n {TMP} *= #1000 wt.sys", f"{O} #k {TMP} += #n {TMP}"]
    for stuk, lijf, regels in (("klein", "..999", klein), ("groot", "1000..", lambda w: [f"{O} #k {TMP} = {w} wt.vh"])):
        for naam, wie in (("max", pot + "_doel"), ("value", pot)):
            p.zet(f"{map_}/balk_{stuk}_{naam}", regels(wie) + [f"execute store result bossbar {bar} {naam} run scoreboard players get #k {TMP}"])
            rs.append(f"execute if score {pot}_doel wt.vh matches {lijf} run function wt:{map_}/balk_{stuk}_{naam}")
    p.zet(f"{map_}/balk", rs)


def spaarpot(p, map_, pot, tekst, delen, effect):
    """Geld in een gezamenlijke pot: geef10 = een tiende, geef2 = de helft, geef1 = alles; nooit meer dan er nog in past."""
    for deel in delen:
        p.zet(f"{map_}/geef{deel}", [
            f"scoreboard players set #n {TMP} {deel}", f"scoreboard players set #d {TMP} {MLD // deel if deel > 1 else 0}",
            f"{O} #gh {TMP} = @s wt.mh", f"{O} #k {TMP} = #gh {TMP}", f"{O} #k {TMP} %= #n {TMP}", f"{O} #gh {TMP} /= #n {TMP}", f"{O} #k {TMP} *= #d {TMP}",
            f"{O} #gl {TMP} = @s wt.ml", f"{O} #gl {TMP} /= #n {TMP}", f"{O} #gl {TMP} += #k {TMP}", f"function wt:{map_}/geef"])
    min_ = lambda a, b: [f"{O} {a[0]} -= {b[0]}", f"{O} {a[1]} -= {b[1]}", f"execute if score {a[1]} matches ..-1 run scoreboard players remove {a[0]} 1",
                         f"execute if score {a[1]} matches ..-1 run scoreboard players add {a[1]} {MLD}"]
    p.zet(f"{map_}/geef", [
        f"execute if score #gh {TMP} matches ..0 if score #gl {TMP} matches ..0 run return run function wt:melding/poort_leeg",
        f"{O} #h {TMP} = {pot}_doel wt.vh", f"{O} #l {TMP} = {pot}_doel wt.vl", *min_((f"#h {TMP}", f"#l {TMP}"), (f"{pot} wt.vh", f"{pot} wt.vl")),      # zoveel past er nog in
        f"execute if score #gh {TMP} > #h {TMP} run function wt:{map_}/rest", f"execute if score #gh {TMP} = #h {TMP} if score #gl {TMP} > #l {TMP} run function wt:{map_}/rest",
        *min_(("@s wt.mh", "@s wt.ml"), (f"#gh {TMP}", f"#gl {TMP}")),
        f"{O} {pot} wt.vh += #gh {TMP}", f"{O} {pot} wt.vl += #gl {TMP}", f"execute if score {pot} wt.vl matches {MLD}.. run scoreboard players add {pot} wt.vh 1",
        f"execute if score {pot} wt.vl matches {MLD}.. run scoreboard players remove {pot} wt.vl {MLD}",
        f"{O} #h {TMP} = #gh {TMP}", f"{O} #l {TMP} = #gl {TMP}", "function wt:getal/toon",
        "title @s actionbar " + j([{"text": tekst, "color": "light_purple"}, {"storage": "wt:f", "nbt": "uit", "interpret": True, "color": "yellow"}, {"text": f" {T['munten']}", "color": "gold"}]),
        "scoreboard players set @s wt.meld 8", *effect,
        f"execute if score {pot} wt.vh = {pot}_doel wt.vh if score {pot} wt.vl = {pot}_doel wt.vl run return run function wt:{map_}/vol", f"function wt:{map_}/stand"])
    p.zet(f"{map_}/rest", [f"{O} #gh {TMP} = #h {TMP}", f"{O} #gl {TMP} = #l {TMP}"])


def maak(p):
    from torens import tekstblok
    g = plein.GROND
    for i, tek in enumerate(delen(), 1):
        p.zet(f"poort/deel{i}", tek.commandos(rel=False))
    # knoppen, teksten en alle delen die al hersteld zijn (ook na installeren of bijwerken)
    rs = ["kill @e[tag=wt.poort]"]
    for x, z, deel in KNOPPEN:
        rs += [f"setblock {x} {g} {z} gold_block", f"setblock {x} {g + 1} {z} {SCHIJF}",
               tekstblok(["wt.poort"], j([{"text": T["poort_knop"].format(procent=100 // deel), "color": "gold", "bold": True},
                                          {"text": "\n" + T["poort_knop_onder"], "color": "white", "bold": False}]), f"{x + .5} {g + 2.5} {z + .5}", DONKER, schaal=1.1, zicht=.8)]
    bord = lambda z: tekstblok(["wt.poort", "wt.poort.stand"], '""', f"0.5 {g + 5} {z}", kleur_int(0x90101018), schaal=2.1, zicht=1.5, breed=185)
    pijl = lambda z: tekstblok(["wt.poort"], j({"text": T["leegte_poort"], "color": "aqua", "bold": True}), f"0.5 {g + 3.6} {z}", DONKER, schaal=1.3, zicht=1)
    open_ = "execute if score #leegte wt.sys matches 1 run "
    rs += ["execute unless score #leegte wt.sys matches 1 run " + bord(.5), open_ + "function wt:leegte/doorgang", *[open_ + f(z) for z in (2.6, -1.6) for f in (bord, pijl)]]
    rs += [f"execute if score #poort_vol wt.sys matches {i}.. run function wt:poort/deel{i}" for i in range(1, DELEN + 1)]
    p.zet("poort/bouw", rs + ["function wt:poort/stand"])

    rs = ["scoreboard players add #poort_vol wt.sys 0", "scoreboard players add #poort wt.vh 0", "scoreboard players add #poort wt.vl 0", "scoreboard players add #dubbel wt.sys 0"]
    rs += [f"execute if score #poort_vol wt.sys matches {i}{'..' if i == len(DOELEN) - 1 else ''} run scoreboard players set #poort_doel wt.{o} {v}"
           for i, d in enumerate(DOELEN) for o, v in (("vh", d // MLD), ("vl", d % MLD))]
    rs += ["bossbar add wt:poort " + j({"text": T["poort"]}), "bossbar set wt:poort color purple", "bossbar set wt:poort style notched_10",
           "bossbar add wt:dubbel " + j({"text": T["dubbel"]}), "bossbar set wt:dubbel color yellow", "bossbar set wt:dubbel style notched_6",
           f"bossbar set wt:dubbel max {P['minuten'] * 1200}"]
    p.zet("poort/laad", rs)

    balk(p, "poort", "#poort", "wt:poort")
    rs = ["function wt:poort/balk"]
    sb = lambda pad, kleur: {"storage": "wt:sys", "nbt": pad, "interpret": True, "color": kleur}
    rs += ["bossbar set wt:poort name " + j([{"text": T["poort"] + ": ", "color": "light_purple"}, sb("poort.in", "yellow"), {"text": " / ", "color": "gray"}, sb("poort.doel", "yellow"), {"text": " " + T["munten"], "color": "gold"}]),
           "execute as @e[type=text_display,tag=wt.poort.stand] run data modify entity @s text set value " + j([
               {"text": T["poort"] + "\n", "color": "light_purple", "bold": True}, {**sb("poort.in", "yellow"), "bold": False}, {"text": " / ", "color": "gray", "bold": False},
               {**sb("poort.doel", "yellow"), "bold": False}, {"text": "\n" + T["poort_onder"].format(minuten=P["minuten"]), "color": "white", "bold": False}])]
    p.zet("poort/stand", rs)

    spaarpot(p, "poort", "#poort", T["poort_gegeven"], (10, 2), [
        "scoreboard players set @s wt.gaf 1", "playsound block.amethyst_block.chime player @s ~ ~ ~ 1 1.2", "playsound block.respawn_anchor.charge block @a[distance=..25] ~ ~ ~ .5 1.3",
        f"particle reverse_portal 0.5 {MIDDEN} 0.5 3 3 .3 .05 60 force"])
    p.zet("melding/poort_leeg", ["title @s actionbar " + j({"text": T["poort_te_weinig"], "color": "yellow"}), "scoreboard players set @s wt.meld 8", "playsound block.note_block.bass player @s ~ ~ ~ .4 1"])
    p.zet("poort/vol", [
        "scoreboard players add #poort_vol wt.sys 1", "scoreboard players set #poort wt.vh 0", "scoreboard players set #poort wt.vl 0",
        f"scoreboard players add #dubbel wt.sys {P['minuten'] * 1200}", "function wt:poort/laad",
        *[f"execute if score #poort_vol wt.sys matches {i} run function wt:poort/deel{i}" for i in range(1, DELEN + 1)], "function wt:poort/stand", "function wt:poort/minuten",
        "data modify storage wt:sys dubbel set value " + j(T["dubbel_balk"]),
        "title @a times 10 80 20", "title @a subtitle " + j({"text": T["poort_vol_onder"].format(minuten=P["minuten"]), "color": "yellow"}), "title @a title " + j({"text": T["poort_vol"], "color": "light_purple"}),
        "tellraw @a " + j({"text": T["poort_vol_melding"].format(minuten=P["minuten"]), "color": "light_purple"}),
        f"execute if score #poort_vol wt.sys matches {DELEN} run tellraw @a " + j({"text": T["poort_heel"], "color": "gold", "bold": True}),
        "execute as @a at @s run playsound block.end_portal.spawn player @s ~ ~ ~ .5 1.2", f"particle explosion_emitter 0.5 {MIDDEN} 0.5 3 3 1 0 4 force",
        *[vuurwerk(f"{x + .5} {g + 10} {z + .5}", i, 18 + 4 * i) for i, (x, z) in enumerate(((-9, 0), (9, 0), (0, 9), (0, -9)))]])

    # elke tik: knoppen op het plein, aftellen en balken
    p.zet("speler/verdien2", [f"{O} #ih {TMP} += #ih {TMP}", f"{O} #il {TMP} += #il {TMP}", f"execute if score #il {TMP} matches {MLD}.. run function wt:getal/over"])
    p.zet("poort/tik", ["execute if score #dubbel wt.sys matches 1.. if entity @a run function wt:poort/aftellen",
                        f"execute if score #fase10 wt.sys matches 9 run bossbar set wt:poort players @a[x=0,y={g},z=0,distance=..29,gamemode=!spectator]"])
    p.zet("poort/aftellen", ["scoreboard players remove #dubbel wt.sys 1", "execute if score #dubbel wt.sys matches 0 run return run function wt:poort/op",
                             "execute if score #fase40 wt.sys matches 3 run function wt:poort/minuten"])
    p.zet("poort/minuten", [
        f"{O} #k {TMP} = #dubbel wt.sys", f"scoreboard players add #k {TMP} 1199", f"scoreboard players set #n {TMP} 1200", f"{O} #k {TMP} /= #n {TMP}",
        f"execute store result storage wt:sys poort.nog int 1 run scoreboard players get #k {TMP}", "execute store result bossbar wt:dubbel value run scoreboard players get #dubbel wt.sys",
        "bossbar set wt:dubbel name " + j([{"text": T["dubbel"] + " ", "color": "gold"}, {"storage": "wt:sys", "nbt": "poort.nog", "color": "yellow"}, {"text": " min ✦", "color": "gold"}]),
        "bossbar set wt:dubbel players @a"])
    p.zet("poort/op", ["data remove storage wt:sys dubbel", "bossbar set wt:dubbel players", "tellraw @a " + j({"text": T["dubbel_op"], "color": "gray"})])
    p.zet("poort/sfeer", [f"particle portal 0.5 {MIDDEN - 1} 0.5 3.5 3.5 .2 .6 14 force", f"particle witch 0.5 {MIDDEN} 0.5 4.5 4.5 .6 0 2 normal",
                          f"particle reverse_portal 0.5 {MIDDEN} 0.5 3 3 .1 .02 3 normal",
                          f"execute if score #poort_vol wt.sys matches {DELEN}.. run particle dust_color_transition{{from_color:[.7,.3,1.],to_color:[1.,.85,.4],scale:1.6}} 0.5 {MIDDEN} 0.5 2.6 2.6 .1 0 14 force",
                          f"execute if score #dubbel wt.sys matches 1.. run particle wax_on 0.5 {MIDDEN} 0.5 5 5 .8 2 6 force"])


def knop_regels():
    """Voor speler/op_knop: welke poortknop is dit?"""
    return [f"execute if entity @s[x={x + .5},y={plein.GROND + 1},z={z + .5},distance=..1] run return run function wt:poort/geef{deel}" for x, z, deel in KNOPPEN]
