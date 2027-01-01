"""Samen de eindmachine betalen en bouwen, en het grote slot."""
import eco
import machinedelen
import plein
from ascensie import O, vuurwerk
from eco import MLD, S
from leegte import VLOER
from pak import DONKER, T, TMP, TORENS, j, kleur_int, num

DELEN = S["leegte"]["delen"]
LOOP = VLOER + 1
KNOPPEN = [(-4, 20, 10), (0, 20, 2), (4, 20, 1)]                   # x, z en deel: een tiende, de helft, alles
BEELD = (20, 0)                                                    # standbeeld op het plein
SHOW = S["leegte"]["vuurwerk_seconden"] * 20 // 8


def maak(p):
    from poort import balk, spaarpot
    from torens import tekstblok
    assert len(DELEN) == 10 and all(d["prijs"] % MLD == 0 and d["prijs"] * 8 < 2 * 10**18 for d in DELEN)
    sb = lambda pad, kleur: {"storage": "wt:sys", "nbt": pad, "interpret": True, "color": kleur, "bold": False}
    getal = sb
    for i, t in enumerate(machinedelen.delen(), 1):
        ver = machinedelen.Tekening()
        ver.plak(t, 0, 0, LOOP, 0)
        p.zet(f"eind/deel{i}", ver.commandos(rel=False) + levend(i))

    p.zet("eind/laad", ["scoreboard players add #eind_deel wt.sys 0", "scoreboard players add #eind_af wt.sys 0", "scoreboard players add #leegte wt.sys 0", "scoreboard players add #eind wt.vh 0", "scoreboard players add #eind wt.vl 0",
                        "scoreboard players add #eind_n wt.sys 0", "execute unless score #eind_ronde wt.sys matches 0.. run function wt:eind/overzetten", "bossbar add wt:eind " + j({"text": T["machine"]}), "bossbar set wt:eind color pink", "bossbar set wt:eind style notched_10"]
)
    # tot en met versie 6 hoorde het meetellen bij een toren; nu bij een speler, want torens komen en gaan
    p.zet("eind/overzetten", [f"{O} #eind_ronde wt.sys = #eind_deel wt.sys", "scoreboard players set #eind_bij wt.sys 0"]
          + [f"execute if score #t{t} wt.bezet matches 1 if score #t{t} wt.asc matches 4.. if data storage wt:sys torens.t{t}.naam run function wt:eind/overzetten2 with storage wt:sys torens.t{t}" for t in TORENS]
          + ["execute if data storage wt:sys eind_namen unless data storage wt:sys eind_lijst run function wt:eind/namen_oud"])
    p.zet("eind/overzetten2", ["${0} $(naam) wt.mee = #t$(t) wt.mee".replace("{0}", O), f"$execute if score #t$(t) wt.mee >= #eind_ronde wt.sys run scoreboard players add #eind_bij wt.sys 1"])
    p.zet("eind/begin", ["execute if score #eind_deel wt.sys matches 1.. run return 0", "scoreboard players set #eind_deel wt.sys 1"]
          + ["function wt:eind/tel", "function wt:eind/doel", "function wt:eind/stand"])
    # de prijs groeit mee: iedereen die erbij kan en sinds het vorige onderdeel nog online was, telt als bouwer
    r = ["execute if score #eind_n wt.sys matches ..0 run scoreboard players set #eind_n wt.sys 1", "execute if score #eind_n wt.sys matches 9.. run scoreboard players set #eind_n wt.sys 8", "scoreboard players set #eind_doel wt.vl 0"]
    r += [f"execute if score #eind_deel wt.sys matches {i} run scoreboard players set #eind_doel wt.vh {d['prijs'] // MLD}" for i, d in enumerate(DELEN, 1)]
    p.zet("eind/doel", r + [f"{O} #eind_doel wt.vh *= #eind_n wt.sys"])
    # meetellen: wie erbij kan en online komt, telt een keer per ronde; een ronde duurt tot het onderdeel klaar is
    p.zet("eind/meedoen", ["execute as @a[scores={wt.asc=4..}] unless score @s wt.mee = #eind_ronde wt.sys run function wt:eind/bij"])
    p.zet("eind/bij", [f"{O} @s wt.mee = #eind_ronde wt.sys", "scoreboard players add #eind_bij wt.sys 1"])
    p.zet("eind/ronde", ["scoreboard players add #eind_ronde wt.sys 1", "scoreboard players set #eind_bij wt.sys 0"])
    p.zet("eind/tel", ["function wt:eind/ronde", "function wt:eind/meedoen", f"{O} #eind_n wt.sys = #eind_bij wt.sys"])      # alleen wie er nu is

    # geven
    spaarpot(p, "eind", "#eind", T["machine_gegeven"], (10, 2, 1), [
        "scoreboard players set @s wt.bouw 1", "playsound block.amethyst_block.chime player @s ~ ~ ~ 1 1.2", "playsound block.respawn_anchor.charge block @a[distance=..30] ~ ~ ~ .5 1.3",
        f"particle end_rod 0.5 {LOOP + machinedelen.KERN} 0.5 5 5 5 .05 60 force"])
    p.zet("eind/op_knop", ["execute if score @s wt.op matches 1 run return 0", "scoreboard players set @s wt.op 1", "execute if score #eind_af wt.sys matches 1 run return 0",
                           "execute unless score @s wt.asc matches 4.. run return run function wt:melding/leegte_dicht"]
          + [f"execute if entity @s[x={x + .5},y={LOOP},z={z + .5},distance=..1] run return run function wt:eind/geef{deel}" for x, z, deel in KNOPPEN])
    r = []
    for i, d in enumerate(DELEN, 1):
        r += [f"execute if score #eind_deel wt.sys matches {i} in wt:leegte run function wt:eind/deel{i}",
              f"execute if score #eind_deel wt.sys matches {i} run title @a subtitle " + j({"text": T["machine_deel_klaar"].format(naam=d["naam"]), "color": "light_purple"}),
              f"execute if score #eind_deel wt.sys matches {i} run tellraw @a " + j({"text": T["machine_deel_klaar"].format(naam=d["naam"]) + f" ({i} van {len(DELEN)})", "color": "light_purple"})]
    p.zet("eind/vol", r + ["title @a times 10 50 20", "title @a title " + j({"text": T["machine"], "color": "gold"}), "scoreboard players set #eind wt.vh 0", "scoreboard players set #eind wt.vl 0",
          "scoreboard players add #eind_deel wt.sys 1", "function wt:eind/meedoen", f"{O} #eind_n wt.sys = #eind_bij wt.sys", "function wt:eind/ronde", "execute in wt:leegte run function wt:eind/knal",
          "execute as @a at @s run playsound block.beacon.activate player @s ~ ~ ~ 1 .8", "execute as @a at @s run playsound ui.toast.challenge_complete player @s ~ ~ ~ .6 1",
          f"execute if score #eind_deel wt.sys matches {len(DELEN) + 1}.. run return run function wt:eind/af", "function wt:eind/doel", "function wt:eind/stand"])
    p.zet("eind/knal", [f"particle explosion_emitter 0.5 {LOOP + 10} 0.5 7 6 7 0 12 force", f"particle end_rod 0.5 {LOOP + 12} 0.5 9 9 9 .2 400 force",
          *[vuurwerk(f"{x + .5} {LOOP + 14} {z + .5}", i, 16 + 3 * i) for i, (x, z) in enumerate(((-17, 0), (17, 0), (0, 17), (0, -17)))]])
    # als een vriend stopt: reken de prijs opnieuw uit voor wie er nu is
    p.zet("admin/machine_herbereken", ["execute unless score #eind_deel wt.sys matches 1..10 run return run tellraw @s " + j({"text": "Er wordt nu niet aan de machine gebouwd.", "color": "red"})]
          + ["function wt:eind/tel", "function wt:eind/doel", f"execute if score #eind wt.vh >= #eind_doel wt.vh run function wt:eind/vol", "function wt:eind/stand", "tellraw @s " + j({"text": "De prijs is opnieuw uitgerekend voor wie er nu online is.", "color": "green"})])

    # bord en balk
    balk(p, "eind", "#eind", "wt:eind")
    naam = []
    for i, d in enumerate(DELEN, 1):
        naam += [f"execute if score #eind_deel wt.sys matches {i} run data modify storage wt:sys eind.deel set value {j(T['machine_deel'].format(nr=i, naam=d['naam']))}",
                 f"execute if score #eind_deel wt.sys matches {i} run data modify storage wt:sys eind.uitleg set value {j(d['uitleg'])}"]
    bouwers = T["machine_bouwers"].split("{aantal}")
    bord = [{"text": T["machine"] + "\n", "color": "light_purple", "bold": True}, getal("eind.deel", "gold"), {"text": "\n"}, getal("eind.uitleg", "gray"), {"text": "\n"}, sb("eind.in", "yellow"), {"text": " / ", "color": "gray", "bold": False},
            sb("eind.doel", "yellow"), {"text": "\n" + bouwers[0], "color": "white", "bold": False}, {"score": {"name": "#eind_n", "objective": "wt.sys"}, "color": "white", "bold": False}, {"text": bouwers[1], "color": "white", "bold": False}]
    p.zet("eind/stand", ["execute if score #eind_af wt.sys matches 1 run return run function wt:eind/stand_af", *naam, "function wt:eind/balk",
                         "bossbar set wt:eind name " + j([getal("eind.deel", "light_purple"), {"text": ": ", "color": "gray"}, sb("eind.in", "yellow"), {"text": " / ", "color": "gray"}, sb("eind.doel", "yellow")]),
                         "function wt:eind/bord"])
    p.zet("eind/bord", ["execute if score #eind_af wt.sys matches 1 run return 0", "execute in wt:leegte as @e[type=text_display,tag=wt.eindbord,distance=0..] run data modify entity @s text set value " + j(bord)])
    p.zet("eind/stand_af", ["execute in wt:leegte as @e[type=text_display,tag=wt.eindbord,distance=0..] run data modify entity @s text set value " + j(
        [{"text": T["machine_af"], "color": "gold", "bold": True}, {"text": "\n" + T["machine_af_onder"], "color": "white", "bold": False}]),
        "execute in wt:leegte run kill @e[type=text_display,tag=wt.eindknop,distance=0..]", "bossbar set wt:eind players"] + [f"execute in wt:leegte run setblock {x} {LOOP} {z} air" for x, z, _ in KNOPPEN])

    # alles in de Leegte neerzetten vanuit de bewaarde stand; draait in die dimensie
    r = ["execute as @e[tag=wt.eind,distance=0..] run kill @s", "function wt:leegte/bord",
         tekstblok(["wt.eind", "wt.eindbord"], '""', f"0.5 {LOOP + 2.8} 17.5", kleur_int(0xA0101018), schaal=2.6, zicht=1.5, breed=230)]
    for x, z, deel in KNOPPEN:
        r += [f"setblock {x} {LOOP - 1} {z} gold_block", f"setblock {x} {LOOP} {z} light_weighted_pressure_plate",
              tekstblok(["wt.eind", "wt.eindknop"], j([{"text": T["machine_alles"] if deel == 1 else T["machine_geef"].format(procent=100 // deel), "color": "gold", "bold": True}]), f"{x + .5} {LOOP + 1.4} {z + .5}", DONKER, schaal=1.1, zicht=.8)]
    p.zet("eind/bouw", r + [f"execute if score #eind_deel wt.sys matches {i + 1}.. run function wt:eind/deel{i}" for i in range(1, len(DELEN) + 1)] + ["function wt:eind/stand"])
    slot(p)

    # elke tik
    p.zet("eind/tik", ["execute if score #eind_deel wt.sys matches 1..10 if score #fase40 wt.sys matches 5 run function wt:eind/meedoen", "execute if score #eind_deel wt.sys matches 1.. if score #fase40 wt.sys matches 25 run function wt:eind/bord",
                       "execute if score #leegte wt.sys matches 1 unless score #eind_af wt.sys matches 1 if score #fase10 wt.sys matches 6 in wt:leegte run bossbar set wt:eind players @a[distance=0..,gamemode=!spectator]","execute if score #leegte wt.sys matches 0 if entity @a[scores={wt.asc=4..}] run function wt:leegte/open",
                       "execute if score #leegte wt.sys matches 1 if score #fase10 wt.sys matches 6 in wt:leegte if entity @a[distance=0..] run function wt:eind/sfeer",
                       "execute if score #eind_show wt.sys matches 1.. if score #fase8 wt.sys matches 0 run function wt:eind/show"])
    k = LOOP + machinedelen.KERN
    hart = LOOP + 45
    p.zet("eind/sfeer", ["execute as @e[tag=wt.einddraai,distance=0..] at @s run rotate @s ~18 0",
                         "execute as @e[tag=wt.eindtraag,distance=0..] at @s run rotate @s ~6 0",
                         f"particle reverse_portal 0.5 {LOOP + 3} 33.5 1.6 1.6 .2 .03 8 force",
                         f"execute if score #eind_deel wt.sys matches 4.. run particle witch 0.5 {k} 0.5 3 3 3 0 6 force",
                         f"execute if score #eind_deel wt.sys matches 7.. run particle end_rod 0.5 {k} 0.5 4 1 4 .03 4 force",
                         f"execute if score #eind_deel wt.sys matches 8.. run particle wax_on 0.5 {k} 0.5 11 .6 11 2 10 force",
                         f"execute if score #eind_af wt.sys matches 1 run particle end_rod 0.5 {hart} 0.5 1.5 1.5 1.5 .35 16 force",
                         f"execute if score #eind_af wt.sys matches 1 run particle dust{{color:[1.,.85,.4],scale:2.5}} 0.5 {LOOP + 40} 0.5 .2 2.5 .2 0 20 force"])


def levend(i):
    """Draaiende delen die bij een onderdeel horen."""
    k = LOOP + machinedelen.KERN
    ding = lambda item, pos, maat, tag, wijk=(0, 0, 0): (f'summon item_display {pos} {{Tags:["wt.eind","{tag}"],item:{{id:"minecraft:{item}"}},teleport_duration:10,brightness:{{sky:15,block:15}},view_range:3f,'
                                                         f"transformation:{{translation:[{wijk[0]}f,{wijk[1]}f,{wijk[2]}f],scale:[{maat}f,{maat}f,{maat}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}")
    if i == 3:
        return [ding("nether_star", f"0.5 {k + 7.2} 0.5", 2.5, "wt.einddraai")]
    if i == 7:
        return [ding("amethyst_block", f"0.5 {k + 3.5 * (q % 2) - 1.5} 0.5", 1.6, "wt.eindtraag", (round(19 * c, 2), 0, round(19 * s, 2)))
                for q, (c, s) in enumerate(((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87)))]
    if i == 10:
        return [ding("nether_star", f"0.5 {LOOP + 45.5} 0.5", 15, "wt.einddraai"), ding("end_crystal", f"0.5 {LOOP + 55} 0.5", 4, "wt.einddraai")]
    return []


def slot(p):
    """Vuurwerk, titel voor iedereen en het standbeeld."""
    from torens import tekstblok
    t = machinedelen.Tekening()
    t.plak(machinedelen.standbeeld(), 1, BEELD[0], plein.GROND + 1, BEELD[1])
    namen = [{"storage": "wt:sys", "nbt": "eind_lijst[].regel", "interpret": True, "separator": "\n", "color": "white", "bold": False}]
    p.zet("eind/beeld", ["execute unless score #eind_af wt.sys matches 1 run return 0", *t.commandos(rel=False), "kill @e[tag=wt.beeld]",
                         tekstblok(["wt.beeld"], j([{"text": T["standbeeld"] + "\n", "color": "gold", "bold": True}] + namen), f"{BEELD[0] - 2.6} {plein.GROND + 1.3} {BEELD[1] + .5}", kleur_int(0xA0101018), schaal=1.2, zicht=1.5, breed=220)])
    # iedereen die ooit een toren had, ook wie er nu niet is
    p.zet("eind/namen", [f"execute if data storage wt:sys torens.t{n}.naam run function wt:toren/inschrijven {{t:{n}}}" for n in TORENS] + ["data modify storage wt:sys eind_lijst set from storage wt:sys spelers"])
    r = []
    for n in TORENS:                         # een beeld van voor versie 7 houdt zijn namen
        als = f"execute if data storage wt:sys eind_namen.t{n}.regel run data modify storage wt:sys eind_lijst"
        r += [als + f' append value {{regel:{{text:"",color:"{S["torens"][n - 1]["tekstkleur"]}"}}}}', als + f"[-1].regel.text set string storage wt:sys eind_namen.t{n}.regel 0 -1"]
    p.zet("eind/namen_oud", r)
    p.zet("eind/af", ["scoreboard players set #eind_af wt.sys 1", "function wt:eind/namen", "execute in minecraft:overworld run function wt:eind/beeld", "function wt:eind/stand",
                      f"scoreboard players set #eind_show wt.sys {SHOW}", "title @a times 20 120 40", "title @a subtitle " + j({"text": T["machine_af_onder"], "color": "white"}), "title @a title " + j({"text": T["machine_af"], "color": "gold"}),
                      "tellraw @a " + j({"text": T["machine_af_melding"], "color": "gold", "bold": True})])
    # acht keer wisselende plekken, in beide werelden tegelijk
    r = ["scoreboard players remove #eind_show wt.sys 1"]
    for q in range(3):
        r += [f"execute store result score #k {TMP} run random value 0..11", f"function wt:eind/pijl"]
    p.zet("eind/show", r)
    plekken = [(-22, 8), (-10, 20), (9, 22), (22, -9), (14, -20), (-16, -18), (0, 12), (-12, 0), (12, 2), (0, -14), (24, 16), (-24, -4)]
    p.zet("eind/pijl", [f"execute if score #k {TMP} matches {i} in {dim} run " + vuurwerk(f"{x + .5} {y + (i * 5) % 14} {z + .5}", i, 20 + (i * 7) % 18)
                        for dim, y in (("minecraft:overworld", plein.GROND + 16), ("wt:leegte", LOOP + 20)) for i, (x, z) in enumerate(plekken)])
