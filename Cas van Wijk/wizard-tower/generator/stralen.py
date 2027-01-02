"""De stralen uit de toverstok: schieten, vliegen, botsen, raken en de korte animaties die daarbij horen.

Een straal is een bol licht (item_display, tag wt.bol) met een lichtbundel als passagier. Hij vliegt 48 blokken per seconde,
in stapjes van 0,6 blok. wt.did is het nummer van wie hem schoot; 0 = buiten de arena, en dan raakt hij niemand.
Elke straal raakt even hard. Wat duurder is, is alleen mooier en doet iets geks met wie geraakt wordt.
"""
from ascensie import O
from eco import S
from fx import knal
from pak import TMP, j
from straaleffecten import bijzonder
from straalsoorten import VORM
from straalvormen import FEL, stof, vorm

LIJST = S["stralen"]
NR = {d["id"]: i for i, d in enumerate(LIJST, 1)}
STAP, STAPPEN, VER = .6, 4, 16               # blokken per stapje, stapjes per tik, en zoveel tikken vliegt hij
DUUR = 60                                    # zo lang na het laatste schot blijft de motor draaien
DOOR = ["minecraft:air", "minecraft:cave_air", "minecraft:light", "minecraft:barrier", "minecraft:light_weighted_pressure_plate", "minecraft:warped_pressure_plate", "minecraft:iron_chain", "minecraft:end_rod",
        "minecraft:amethyst_cluster", "minecraft:large_amethyst_bud", "minecraft:pink_petals", "minecraft:short_grass", "minecraft:fern", "#minecraft:small_flowers", "#minecraft:wool_carpets", "minecraft:end_gateway"]


def maak(p, fx):
    assert set(NR) == set(VORM) and len(LIJST) <= 60 and all(d["soort"] in S["familiars"]["soorten"] for d in LIJST)
    p.js("data/wt/tags/block/straal.json", {"values": DOOR})
    for d in LIJST:
        per_straal(p, NR[d["id"]], VORM[d["id"]])
    vliegen(p)
    raken(p)
    tekens(fx)
    bijzonder(p, fx)
    p.zet("straal/tik", ["scoreboard players remove #bol_tijd wt.sys 1", "execute if score #bol_tijd wt.sys matches 0 run return run function wt:straal/schoon", "execute as @e[type=item_display,tag=wt.dooft] run function wt:straal/dooft", "execute as @e[type=item_display,tag=wt.bol] at @s run function wt:straal/bol", "execute as @e[tag=wt.fx] at @s run function wt:fx/tik"])
    p.zet("straal/schoon", ["kill @e[tag=wt.sx]", "kill @e[tag=wt.fx]"])
    p.zet("straal/dag", ["kill @e[tag=wt.sx]", "scoreboard players add #bol_tijd wt.sys 0"])


def kies(naam, n=None, op=f"#sn {TMP}"):
    return [f"execute if score {op} matches {i} run return run function wt:straal/{naam}{i}" for i in range(1, (n or len(LIJST)) + 1)]


def per_straal(p, i, v):
    klanken = lambda lijst, ver: [f"playsound {g} player @a[distance=..{ver}] ~ ~ ~ {vol} {toon}" for g, vol, toon in lijst]
    p.zet(f"straal/vuur{i}", [f"execute anchored eyes positioned ^-.32 ^-.24 ^.95 rotated ~-1 ~-.7 run function wt:straal/maak{i}"] + klanken(v["klank"], 40))
    p.zet(f"straal/maak{i}", [f'summon item_display ~ ~ ~ {{Tags:["wt.bol","wt.boln","wt.sx"],teleport_duration:1,view_range:4f,{FEL},{v["kop"]},{vorm((0, 0, 0), (v["kopmaat"],) * 3)},Passengers:[{",".join(b for b, _ in v["staart"])}]}}',
                              f"scoreboard players set #sn {TMP} {i}", "execute as @e[type=item_display,tag=wt.boln,distance=..1,limit=1] run function wt:straal/begin"]
          + [f"function wt:fx/mond{i}"])
    slag = dict(v.get("slag", {}))
    slag[1] = [q for _, q in v["staart"] if q] + slag.get(1, [])
    p.zet(f"straal/slag{i}", [f"execute if score @s wt.leeft matches {t} run {r}" for t, regels in sorted(slag.items()) for r in regels])
    p.zet(f"straal/spoor{i}", v["spoor"])
    p.zet(f"straal/klap{i}", v["klap"] + [f"function wt:fx/ring{i}"] + klanken(v["klapklank"], 32))
    p.zet(f"straal/raak{i}", v["raak"] + [f"execute positioned ~ ~1 ~ run function wt:fx/ring{i}"] + klanken(v["klapklank"], 32))


def vliegen(p):
    # als de speler: #did = zijn nummer in de arena, of 0
    p.zet("straal/schiet", [f"scoreboard players set #bol_tijd wt.sys {DUUR}", "execute unless score @s wt.straal matches 1.. run scoreboard players set @s wt.straal 1", f"scoreboard players set #did {TMP} 0", f"execute if score @s wt.baan matches 6 run {O} #did {TMP} = @s wt.did", f"execute if score @s wt.baan matches 11 run {O} #did {TMP} = @s wt.did"] + kies("vuur", op="@s wt.straal"))
    p.zet("straal/begin", ["rotate @s ~ ~", "execute on passengers run rotate @s ~ ~", f"{O} @s wt.straal = #sn {TMP}", f"{O} @s wt.did = #did {TMP}", "scoreboard players set @s wt.leeft 0", "tag @s remove wt.boln"])
    p.zet("straal/bol", ["scoreboard players add @s wt.leeft 1", f"{O} #sn {TMP} = @s wt.straal", f"{O} #did {TMP} = @s wt.did", f"{O} #leef {TMP} = @s wt.leeft", "function wt:straal/slag",
                         f"execute if score @s wt.leeft matches {VER + 1}.. run return run function wt:straal/op", f"execute if score #did {TMP} matches 1..99 if entity @e[type=item_display,tag=wt.bol,distance=.01..1.7] run return run function wt:straal/bots",
                         f"scoreboard players set #raak {TMP} 0", f"scoreboard players set #st {TMP} {STAPPEN}", f"{O} #sf {TMP} = @s wt.leeft", f"{O} #sf {TMP} *= #4 wt.sys", "function wt:straal/stap"])
    p.zet("straal/slag", kies("slag"))
    p.zet("straal/spoor", kies("spoor"))
    p.zet("straal/stap", ["execute unless block ~ ~ ~ #wt:straal run return run function wt:straal/muur",
                          f"execute if score #did {TMP} matches 1.. positioned ~-.5 ~-.5 ~-.5 as @e[dx=0,dy=0,dz=0,tag=wt.doel] unless score @s wt.did = #did {TMP} run function wt:straal/merk",
                          # wie net gekrompen is mag daar geen voordeel van hebben: die raak je ook als je er vlak overheen schiet
                          f"execute if score #did {TMP} matches 1.. positioned ~-.5 ~-1.5 ~-.5 as @a[dx=0,dy=1,dz=0,tag=wt.doel,scores={{wt.maat=1..}}] unless score @s wt.did = #did {TMP} run function wt:straal/merk",
                          f"execute if score #raak {TMP} matches 1 run return run function wt:straal/tref",
                          f"{O} #sf {TMP} %= #8 wt.sys", "function wt:straal/spoor", f"scoreboard players add #sf {TMP} 1", f"scoreboard players remove #st {TMP} 1",
                          f"execute if score #st {TMP} matches 1.. positioned ^ ^ ^{STAP} run return run function wt:straal/stap", f"tp @s ^ ^ ^{STAP}"])
    p.zet("straal/merk", [f"execute if score #raak {TMP} matches 1 run return 0", f"scoreboard players set #raak {TMP} 1", "tag @s add wt.raak"])
    p.zet("straal/muur", ["execute positioned ^ ^ ^-.45 run function wt:straal/klap", "function wt:straal/weg"])
    p.zet("straal/klap", kies("klap"))
    p.zet("straal/raak", kies("raak"))
    p.zet("straal/op", ["particle end_rod ~ ~ ~ .1 .1 .1 .03 6 force", "function wt:straal/weg"])
    # het licht stroomt in drie tikken weg in het punt waar hij raakte
    weg = f"data merge entity @s {{start_interpolation:0,interpolation_duration:3,{vorm((0, 0, 0), (.02,) * 3)}}}"
    p.zet("straal/weg", ["tp @s ~ ~ ~", "tag @s remove wt.bol", "tag @s add wt.dooft", "scoreboard players set @s wt.leeft 0", weg, f"execute on passengers run {weg}"])
    p.zet("straal/dooft", ["scoreboard players add @s wt.leeft 1", "execute if score @s wt.leeft matches ..4 run return 0", "execute on passengers run kill @s", "kill @s"])


def raken(p):
    p.zet("straal/tref", ["execute if entity @e[type=interaction,tag=wt.raak,tag=wt.rvlak,distance=..60] run return run function wt:reus/geraakt", f"scoreboard players set #kaats {TMP} 0", "execute as @e[tag=wt.raak,limit=1] at @s run function wt:duel/geraakt", f"execute if score #kaats {TMP} matches 1 run return run function wt:straal/kaats", "tag @e[tag=wt.raak] remove wt.raak", "function wt:straal/weg"])
    # teruggekaatst door een schild: de straal is nu van wie het schild had en vliegt terug naar de schutter
    p.zet("straal/kaats", [f"execute as @a[scores={{wt.baan=6}}] if score @s wt.did = #did {TMP} run tag @s add wt.schutter", "execute if entity @a[tag=wt.schutter] facing entity @a[tag=wt.schutter,limit=1] eyes run rotate @s ~ ~",
                           "execute unless entity @a[tag=wt.schutter] run rotate @s ~180 ~", "execute at @s on passengers run rotate @s ~ ~", f"{O} @s wt.did = #tdid {TMP}", "scoreboard players set @s wt.leeft 2", "tag @a[tag=wt.schutter] remove wt.schutter", "tag @e[tag=wt.raak] remove wt.raak"])
    # twee stralen tegen elkaar: een grote knal halverwege
    p.zet("straal/bots", ["function wt:fx/botsing", "function wt:straal/klap", "execute as @e[type=item_display,tag=wt.bol,distance=.01..1.7] at @s run function wt:straal/bots2", "function wt:straal/weg", "execute as @a[scores={wt.baan=6}] run title @s actionbar " + j({"text": S["toverduel"]["botsing"], "color": "gold"}), "scoreboard players set @a[scores={wt.baan=6}] wt.hmeld 20"])
    p.zet("straal/bots2", [f"{O} #sn {TMP} = @s wt.straal", "function wt:straal/klap", "function wt:straal/weg"])


def tekens(fx):
    """De flits bij de punt van de stok, en die waar de straal raakt."""
    for i, d in enumerate(LIJST, 1):
        k = (VORM[d["id"]]["kleur"] * 2)[:2]
        groot = {"gewoon": 2.6, "bijzonder": 2.9, "zeldzaam": 3.3, "episch": 3.8, "legendarisch": 4.4}[d["soort"]]
        fx.zet(f"mond{i}", [knal(groot * .36, *k, "^ ^ ^.15")])
        fx.zet(f"ring{i}", [knal(groot, *k)])
