"""Parkour en bezemracen: starten, klok, tussenpunten, terugzetten na een val en de top 5 per baan."""
import math

import baanontwerp as B
import bezemmodel
import wijzer
from ascensie import O, vuurwerk
from eco import S
from pak import DONKER, T, TMP, j, kleur_int, num

BANEN = S["banen"]
NR = range(1, len(BANEN) + 1)
AFTELLEN = 50                                # tikken stilhangen voor de bezem vertrekt
NORMAAL, SNEL, TRAAG = 16, 23, 6             # snelheid van de bezem in twintigsten van een blok per tik
GRENS = 93
TOETS = lambda k: f'if predicate {{type:"minecraft:entity_properties",entity:"this",predicate:{{"minecraft:type_specific/player":{{input:{{{k}:true}}}}}}}}'
LUCHT = ["minecraft:air", "minecraft:cave_air", "minecraft:amethyst_block", "minecraft:crying_obsidian", "minecraft:waxed_copper_block", "minecraft:waxed_cut_copper",
         "minecraft:pearlescent_froglight", "minecraft:ochre_froglight", "minecraft:gold_block", "#minecraft:leaves", "minecraft:end_gateway"]


def sb(pad, kleur, **m):
    return {"storage": pad.split("|")[0], "nbt": pad.split("|")[1], "interpret": True, "color": kleur, **m}


def yaw(van, naar):
    return round(math.degrees(math.atan2(-(naar[0] - van[0]), naar[2] - van[2])), 1)


def doos(x, y, z, dx, dy, dz):
    return f"x={num(x)},y={num(y)},z={num(z)},dx={num(dx)},dy={num(dy)},dz={num(dz)}"


def maak(p):
    p.js("data/wt/tags/block/vlieg.json", {"values": LUCHT})
    bouw(p)
    gedeeld(p)
    for b in NR:
        (parkour if BANEN[b - 1]["soort"] == "parkour" else bezem)(p, b)
        klaar(p, b)


def bouw(p):
    from torens import tekstblok
    stappen = [B.kap().commandos(rel=False)] + [(B.teken_parkour(b) if b < 3 else B.teken_bezem(b)).commandos(rel=False) for b in NR]
    for i, r in enumerate(stappen):
        p.zet(f"bouw/banen{i}", r)
    r = ["kill @e[tag=wt.baanbord]"]
    for b, baan in enumerate(BANEN, 1):
        x, z = B.knop(b)
        r.append(tekstblok(["wt.baanbord"], j([{"text": baan["naam"], "color": "gold", "bold": True}, {"text": "\n" + baan["uitleg"], "color": "white", "bold": False}, {"text": "\n" + T["baan_knop"], "color": "aqua", "bold": False}]),
                           f"{x + .5} {B.G + 2.7} {z + .5}", DONKER, schaal=1.2, zicht=1))
        bx, by, bz = B.bord(b)
        r.append(tekstblok(["wt.baanbord", f"wt.baanbord{b}"], '""', f"{num(bx)} {num(by)} {num(bz)}", kleur_int(0xA0101018), schaal=1.3, zicht=1, breed=220))
        r.append(f"function wt:baan/bord{b}")
    p.zet("bouw/banen_bord", r)


def gedeeld(p):
    p.zet("baan/tik", ["execute if entity @a[scores={wt.baan=3..5}] as @e[type=item_display,tag=wt.bezem] at @s run function wt:baan/bezem",
                       "execute as @a[scores={wt.baan=1..}] at @s run function wt:baan/speler",
                       "execute if score #fase40 wt.sys matches 21 unless entity @a[scores={wt.baan=3..5}] run kill @e[tag=wt.bz]"])
    p.zet("baan/speler", ["scoreboard players add @s wt.klok 1", "scoreboard players set @s wt.meld 3"] + [f"execute if score @s wt.baan matches {b} run return run function wt:baan/tik{b}" for b in [*NR, 5, 6, 7, 8, 9, 10, 11]])
    # stoppen: door te vallen voor het eerste punt, af te stappen, weg te gaan of via het Toverboek
    p.zet("baan/weg", ["execute if score @s wt.baan matches 6 run function wt:duel/uit", "execute if score @s wt.baan matches 7 run function wt:draak/uit", "execute if score @s wt.baan matches 8 run function wt:duel/uit", "execute if score @s wt.baan matches 9 run function wt:dool/uit", "execute if score @s wt.baan matches 11 run function wt:reus/uit", "scoreboard players set @s wt.baan 0", "scoreboard players set @s wt.klok 0", "ride @s dismount", "function wt:spreuk/stop", "execute at @s run kill @e[tag=wt.bz,distance=..4]"])
    p.zet("baan/gestopt", ["function wt:baan/weg", "title @s actionbar " + j({"text": T["baan_gestopt"], "color": "yellow"}), "scoreboard players set @s wt.meld 10", "playsound block.note_block.bass player @s ~ ~ ~ .5 .9"])
    p.zet("baan/punt", ["scoreboard players add @s wt.punt 1", "playsound entity.experience_orb.pickup player @s ~ ~ ~ .8 1.4", "particle totem_of_undying ~ ~1 ~ .6 .6 .6 .2 12 force @s"])
    # tijd in tikken (#t) naar tekst: 83,45 s
    p.zet("baan/tijd", [f"scoreboard players set #n {TMP} 20", f"{O} #a {TMP} = #t {TMP}", f"{O} #a {TMP} /= #n {TMP}", f"{O} #b {TMP} = #t {TMP}", f"{O} #b {TMP} %= #n {TMP}", f"scoreboard players set #n {TMP} 5", f"{O} #b {TMP} *= #n {TMP}",
                        f"execute store result storage wt:tmp q.a int 1 run scoreboard players get #a {TMP}", f"execute store result storage wt:tmp q.b int 1 run scoreboard players get #b {TMP}",
                        'data modify storage wt:tmp q.nul set value ""', f'execute if score #b {TMP} matches ..9 run data modify storage wt:tmp q.nul set value "0"', "function wt:baan/tijd2 with storage wt:tmp q"])
    p.zet("baan/tijd2", '$data modify storage wt:tmp rij.tijd set value "$(a),$(nul)$(b) s"')
    p.zet("baan/klok", [f"scoreboard players set #n {TMP} 20", f"{O} #a {TMP} = @s wt.klok", f"{O} #b {TMP} = @s wt.klok", f"{O} #a {TMP} /= #n {TMP}", f"{O} #b {TMP} %= #n {TMP}", f"scoreboard players set #n {TMP} 2", f"{O} #b {TMP} /= #n {TMP}",
                        f"{O} #k {TMP} = @s wt.punt", f"scoreboard players remove #k {TMP} 1"])
    # de naam van deze speler als gewone tekst in wt:tmp rij.naam
    p.zet("speler/naam", ["tag @s add wt.kiest", "execute in minecraft:overworld run summon text_display 0 64 0 {Tags:[\"wt.naam\"]}",
                          'data modify entity @e[type=text_display,tag=wt.naam,limit=1] text set value {"selector":"@a[tag=wt.kiest,limit=1]"}',
                          "data modify storage wt:tmp rij.naam set from entity @e[type=text_display,tag=wt.naam,limit=1] text.insertion", "kill @e[type=text_display,tag=wt.naam]", "tag @s remove wt.kiest"])

    # de bezem zelf
    nr = range(1, len(bezemmodel.SOORTEN) + 1)
    assert len(S["bezems"]) == len(nr)
    p.zet("baan/bezem_maak", [f"execute unless score @s wt.bezemk matches 2.. run function wt:baan/bezem_maak1"] + [f"execute if score @s wt.bezemk matches {k} run function wt:baan/bezem_maak{k}" for k in nr[1:]] + [
        "execute rotated as @s run tp @e[type=item_display,tag=wt.bzn,limit=1] ~ ~ ~ ~ ~", "ride @s mount @e[type=item_display,tag=wt.bzn,limit=1]", "scoreboard players set @e[type=item_display,tag=wt.bzn] wt.v 0", "tag @e[tag=wt.bzn] remove wt.bzn"])
    for k in nr:
        p.zet(f"baan/bezem_maak{k}", ['summon item_display ~ ~ ~ {Tags:["wt.bezem","wt.bz","wt.bzn"],teleport_duration:2,brightness:{sky:15,block:13},' + bezemmodel.drager(k) + ",Passengers:[" + ",".join(bezemmodel.gewoon(k)) + "]}"])
    bl = f"execute unless score #rem {TMP} matches 1 run tp @s "
    p.zet("baan/bezem", [
        "tag @a[tag=wt.rijdt] remove wt.rijdt", "execute on passengers if entity @s[type=player] run tag @s add wt.rijdt", "execute unless entity @a[tag=wt.rijdt] run return run function wt:baan/bezem_weg",
        "execute at @a[tag=wt.rijdt,limit=1] run rotate @s ~ ~", "execute at @s on passengers unless entity @s[type=player] run rotate @s ~ ~",
        "execute unless entity @a[tag=wt.rijdt,scores={wt.klok=0..}] run return 0",
        f"scoreboard players set #doel {TMP} {NORMAAL}", f"execute as @a[tag=wt.rijdt,limit=1] {TOETS('forward')} run scoreboard players set #doel {TMP} {SNEL}", f"execute as @a[tag=wt.rijdt,limit=1] {TOETS('backward')} run scoreboard players set #doel {TMP} {TRAAG}",
        f"execute if score @s wt.v < #doel {TMP} run scoreboard players add @s wt.v 1", f"execute if score @s wt.v > #doel {TMP} run scoreboard players remove @s wt.v 1",
        f"scoreboard players set #rem {TMP} 0", "execute at @s run function wt:baan/botst",
        *[f"execute if score @s wt.v matches {v} at @s run tp @s ^ ^ ^{num(v / 20)}" for v in range(1, SNEL + 1)],
        "execute at @s run particle wax_off ^ ^-.2 ^-1.5 .1 .1 .1 0 1 normal"])
    p.zet("baan/botst", [f"execute positioned ^ ^ ^1.3 unless block ~ ~ ~ #wt:vlieg run scoreboard players set #rem {TMP} 1", f"execute positioned ^ ^ ^1.3 unless block ~ ~.9 ~ #wt:vlieg run scoreboard players set #rem {TMP} 1",
                         f"execute if score #rem {TMP} matches 1 if score @s wt.v matches 4.. run playsound block.wood.hit player @a[distance=..12] ~ ~ ~ .8 .8", f"execute if score #rem {TMP} matches 1 run scoreboard players set @s wt.v 0"])
    p.zet("baan/bezem_weg", ["execute on passengers run kill @s[tag=wt.bz]", "kill @s"])


def parkour(p, b):
    pl = B.parkour(b)
    punten = [q for q in pl if q[4]]
    sta = lambda q: (q[0] + 1.5, q[1] + 1, q[2] + 1.5)
    volgende = lambda q: sta(pl[min(pl.index(q) + 1, len(pl) - 1)])
    zet = [f"tp @s {' '.join(num(v) for v in sta(q))} {yaw(sta(q), volgende(q))} 10" for q in punten[:-1]]
    n = len(punten) - 1
    p.zet(f"baan/start{b}", ["execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", f"scoreboard players set @s wt.baan {b}", "scoreboard players set @s wt.punt 1", "scoreboard players set @s wt.klok 0", "scoreboard players set @s wt.op 0", zet[0],
                             "title @s times 2 15 8", 'title @s subtitle ""', "title @s title " + j({"text": T["baan_start"], "color": "gold"}), "playsound block.note_block.pling player @s ~ ~ ~ 1 1.6"])
    sx, sz = B.HOEKEN[b - 1]
    r = [f"execute unless entity @s[{doos(sx * B.MIDDEN - 15, 0, sz * B.MIDDEN - 15, 30, 200, 30)}] run return run function wt:baan/gestopt"]
    for k in range(1, n + 1):
        x, y, z, m, _ = punten[k]
        r.append(f"execute if score @s wt.punt matches {k} if entity @s[{doos(x, y + 1, z, m - 1, 0, m - 1)}] run " + (f"return run function wt:baan/klaar{b}" if k == n else "return run function wt:baan/punt"))
    laag = lambda q: f"y=-64,dy={num(q[1] + 63 + (.5 if q is punten[0] else -2))}"
    r.append(f"execute if score @s wt.punt matches 1 if entity @s[{laag(punten[0])}] run return run function wt:baan/gestopt")
    for k in range(2, n + 1):
        r.append(f"execute if score @s wt.punt matches {k} if entity @s[{laag(punten[k - 1])}] run return run function wt:baan/val{b}_{k}")
        p.zet(f"baan/val{b}_{k}", [zet[k - 1], "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .4 1.5"])
    for k in range(1, n + 1):                                      # het volgende punt glinstert, alleen voor jou
        x, y, z = sta(punten[k])
        r.append(f"execute if score #fase10 wt.sys matches 2 if score @s wt.punt matches {k} run particle end_rod {num(x)} {num(y + .6)} {num(z)} .7 .8 .7 .01 8 force @s")
    p.zet(f"baan/tik{b}", r + [f"execute if score #fase4 wt.sys matches 1 run function wt:baan/toon{b}"])
    toon(p, b, n)


def toon(p, b, n):
    sc = lambda naam, kleur: {"score": {"name": naam, "objective": TMP}, "color": kleur}
    p.zet(f"baan/toon{b}", ["function wt:baan/klok", "title @s actionbar " + j([{"text": BANEN[b - 1]["naam"] + "  ", "color": "light_purple"}, sc("#a", "yellow"), {"text": ",", "color": "yellow"}, sc("#b", "yellow"), {"text": " s   ", "color": "yellow"}, sc("#k", "aqua"), {"text": f"/{n}", "color": "aqua"}])])


def bezem(p, b):
    ringen = B.route(b)
    st, n = B.start_bezem(b), len(ringen)
    hart = [(x + .5, y + .5, z + .5) for x, y, z in ringen]
    p.zet(f"baan/start{b}", ["execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", f"scoreboard players set @s wt.baan {b}", "scoreboard players set @s wt.punt 1", f"scoreboard players set @s wt.klok -{AFTELLEN}", "scoreboard players set @s wt.op 0",
                             f"tp @s {' '.join(num(v) for v in st)} {yaw(st, hart[0])} 0", "execute at @s run function wt:baan/bezem_maak", "tellraw @s " + j({"text": T["bezem_uitleg"], "color": "aqua"}),
                             "playsound entity.allay.item_given player @s ~ ~ ~ 1 1"])
    r = [f"scoreboard players set #k {TMP} 0", f"execute on vehicle if entity @s[tag=wt.bezem] run scoreboard players set #k {TMP} 1", f"execute if score #k {TMP} matches 0 if score @s wt.klok matches -{AFTELLEN - 8}.. run return run function wt:baan/afgestapt{b}",
         f"execute if score @s wt.klok matches ..-1 run return run function wt:baan/aftellen",
         f'execute if score @s wt.klok matches 0 run title @s title {j({"text": T["baan_start"], "color": "gold"})}', "execute if score @s wt.klok matches 0 run playsound block.note_block.pling player @s ~ ~ ~ 1 1.8",
         f"execute unless entity @s[{doos(-GRENS, B.G, -GRENS, 2 * GRENS, 82, 2 * GRENS)}] run return run function wt:baan/afgestapt{b}"]
    for k, (x, y, z) in enumerate(hart, 1):
        w = f"execute if score @s wt.punt matches {k} "
        r.append(w + f"positioned {num(x)} {num(y)} {num(z)} if entity @s[distance=..{B.RINGSTRAAL + .3}] run " + (f"return run function wt:baan/klaar{b}" if k == n else "return run function wt:baan/ring"))
        # elke twee tikken draait het pijltje mee; het licht in de ring om de vier tikken
        r += [w + f"if score #fase2 {TMP} matches 1 run function wt:baan/wijs{b}_{k}", w + f"if score #fase4 wt.sys matches 2 run function wt:baan/licht{b}_{k}"]
        p.zet(f"baan/wijs{b}_{k}", wijzer.naar(f"{num(x)} {num(y)} {num(z)}"))
        p.zet(f"baan/licht{b}_{k}", wijzer.ringlicht((x, y, z), B.richting(b, k - 1), B.RINGSTRAAL - .9))
    p.zet(f"baan/tik{b}", r[:7] + ["function wt:wijs/fase"] + r[7:] + [f"execute if score #fase2 {TMP} matches 1 run function wt:baan/toon{b}"])
    sc = lambda naam, kleur: {"score": {"name": naam, "objective": TMP}, "color": kleur}
    p.zet(f"baan/toon{b}", ["function wt:baan/klok", "title @s actionbar " + j([{"text": ""}, sc("#a", "yellow"), {"text": ",", "color": "yellow"}, sc("#b", "yellow"), {"text": " s     ", "color": "yellow"}, wijzer.PIJL, {"text": "     ", "color": "aqua"}, sc("#k", "aqua"), {"text": f"/{n}", "color": "aqua"}])])
    x, z = B.knop(b)
    p.zet(f"baan/naar_start{b}", [f"tp @s {x - (1 if x > 0 else -1) * 2 + .5} {B.G + 1} {z - (1 if z > 0 else -1) * 2 + .5} {yaw((0, 0, 0), (x, 0, z))} 0"])
    p.zet(f"baan/afgestapt{b}", ["function wt:baan/gestopt", f"function wt:baan/naar_start{b}"])
    if b == next(q for q in NR if BANEN[q - 1]["soort"] != "parkour"):
        p.zet("baan/ring", ["scoreboard players add @s wt.punt 1", "playsound block.amethyst_block.resonate player @s ~ ~ ~ 1 1.3", "playsound entity.experience_orb.pickup player @s ~ ~ ~ .7 1.2", "particle firework ~ ~ ~ .8 .8 .8 .1 25 force @s"])
        tel = {AFTELLEN - 5: "3", AFTELLEN - 20: "2", AFTELLEN - 35: "1"}
        p.zet("baan/aftellen", [regel for t, c in tel.items() for regel in (f"execute if score @s wt.klok matches -{t} run title @s times 0 14 2", f'execute if score @s wt.klok matches -{t} run title @s subtitle ""',
                                f"execute if score @s wt.klok matches -{t} run title @s title " + j({"text": c, "color": "yellow"}), f"execute if score @s wt.klok matches -{t} run playsound block.note_block.pling player @s ~ ~ ~ 1 .9")])


def klaar(p, b):
    baan = BANEN[b - 1]
    voor, na = T["baan_klaar"].format(naam=baan["naam"] + "|").split("|")
    race = baan["soort"] != "parkour"
    p.zet(f"baan/klaar{b}", [
        f"{O} #t {TMP} = @s wt.klok", "function wt:baan/tijd", "function wt:baan/weg", *([f"function wt:baan/naar_start{b}"] if race else []),
        "tellraw @a " + j([{"selector": "@s"}, {"text": voor + na, "color": "gray"}, sb("wt:tmp|rij.tijd", "yellow")]),
        "title @s times 5 50 15", "title @s subtitle " + j(sb("wt:tmp|rij.tijd", "yellow")), "title @s title " + j({"text": baan["naam"], "color": "gold"}),
        "execute at @s run playsound ui.toast.challenge_complete player @s ~ ~ ~ .7 1.2", "execute at @s run " + vuurwerk("~2 ~3 ~2", b, 12),
        f"execute if score @s wt.b{b} matches 1.. if score @s wt.b{b} <= #t {TMP} run return 0", f"{O} @s wt.b{b} = #t {TMP}", "tellraw @s " + j({"text": T["baan_record"], "color": "gold"}), f"function wt:baan/lijst{b}"])
    lijst = f"storage wt:sys banen.b{b}"
    p.zet(f"baan/lijst{b}", ["function wt:speler/naam", "data modify storage wt:tmp rij.u set from entity @s UUID", f"execute store result storage wt:tmp rij.t int 1 run scoreboard players get #t {TMP}",
                             f"execute unless data {lijst} run data modify {lijst} set value []", f"function wt:baan/uit{b} with storage wt:tmp rij", f"function wt:baan/tussen{b}", f"data remove {lijst}[5]", f"function wt:baan/bord{b}"])
    p.zet(f"baan/uit{b}", f"$data remove {lijst}[{{u:$(u)}}]")
    p.zet(f"baan/tussen{b}", [regel for i in range(5) for regel in (f"execute unless data {lijst}[{i}] run return run data modify {lijst} append from storage wt:tmp rij", f"execute store result score #q {TMP} run data get {lijst}[{i}].t",
                              f"execute if score #t {TMP} < #q {TMP} run return run data modify {lijst} insert {i} from storage wt:tmp rij")])
    kop = [{"text": T["baan_besten"], "color": "gold", "bold": True}]
    regels = lambda n: kop + ([{"text": "\n" + T["baan_leeg"], "color": "gray", "bold": False}] if n == 0 else []) + [
        q for i in range(n) for q in ({"text": f"\n{i + 1}. ", "color": ["yellow", "white", "gold", "gray", "gray"][i], "bold": False}, sb(f"wt:sys|banen.b{b}[{i}].naam", "white", bold=False), {"text": "  "}, sb(f"wt:sys|banen.b{b}[{i}].tijd", "aqua", bold=False))]
    p.zet(f"baan/bord{b}", [f"scoreboard players set #n {TMP} 0", f"execute if data {lijst} store result score #n {TMP} run data get {lijst}"]
          + [f"execute if score #n {TMP} matches {n} run data modify entity @e[type=text_display,tag=wt.baanbord{b},limit=1] text set value {j(regels(n))}" for n in range(6)])


def knop_regels():
    uit = []
    for b in NR:
        x, z = B.knop(b)
        uit.append(f"execute if entity @s[x={x + .5},y={B.G + 1},z={z + .5},distance=..1] run return run function wt:baan/start{b}")
    return uit
