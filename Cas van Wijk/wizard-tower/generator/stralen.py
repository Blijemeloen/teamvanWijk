"""De stralen uit de toverstok: schieten, vliegen, botsen, raken en de korte animaties die daarbij horen.

Een straal is een bol (item_display, tag wt.bol) met lichtstaven als passagiers. Hij vliegt 48 blokken per seconde, in
stapjes van 0,6 blok. wt.did is het nummer van wie hem schoot; 0 = buiten de arena, en dan raakt hij niemand.
Elke straal raakt even hard. Wat duurder is, is alleen mooier en doet iets geks met wie geraakt wordt.
"""
import math

from ascensie import O
from eco import S
from pak import T, TMP, j, num
from straalvormen import FEL, VORM, quat, rgb, stof, teken_nbt, vorm, vuur

LIJST = S["stralen"]
NR = {d["id"]: i for i, d in enumerate(LIJST, 1)}
STAP, STAPPEN, VER = .6, 4, 16               # blokken per stapje, stapjes per tik, en zoveel tikken vliegt hij
DUUR = 60                                    # zo lang na het laatste schot blijft de motor draaien
DOOR = ["minecraft:air", "minecraft:cave_air", "minecraft:light", "minecraft:barrier", "minecraft:light_weighted_pressure_plate", "minecraft:warped_pressure_plate", "minecraft:iron_chain", "minecraft:end_rod",
        "minecraft:amethyst_cluster", "minecraft:large_amethyst_bud", "minecraft:pink_petals", "minecraft:short_grass", "minecraft:fern", "#minecraft:small_flowers", "#minecraft:wool_carpets", "minecraft:end_gateway"]


def maak(p, fx):
    assert set(NR) == set(VORM) and len(LIJST) < 20 and all(d["soort"] in S["familiars"]["soorten"] for d in LIJST)
    p.js("data/wt/tags/block/straal.json", {"values": DOOR})
    for d in LIJST:
        per_straal(p, NR[d["id"]], VORM[d["id"]])
    vliegen(p)
    raken(p)
    tekens(fx)
    bijzonder(p, fx)
    p.zet("straal/tik", ["scoreboard players remove #bol_tijd wt.sys 1", "execute if score #bol_tijd wt.sys matches 0 run return run function wt:straal/schoon", "execute as @e[type=item_display,tag=wt.bol] at @s run function wt:straal/bol", "execute as @e[tag=wt.fx] at @s run function wt:fx/tik"])
    p.zet("straal/schoon", ["kill @e[tag=wt.sx]", "kill @e[tag=wt.fx]"])
    p.zet("straal/dag", ["kill @e[tag=wt.sx]", "scoreboard players add #bol_tijd wt.sys 0"])


def kies(naam, n=None, op=f"#sn {TMP}"):
    return [f"execute if score {op} matches {i} run return run function wt:straal/{naam}{i}" for i in range(1, (n or len(LIJST)) + 1)]


def per_straal(p, i, v):
    klanken = lambda lijst, ver: [f"playsound {g} player @a[distance=..{ver}] ~ ~ ~ {vol} {toon}" for g, vol, toon in lijst]
    p.zet(f"straal/vuur{i}", [f"execute anchored eyes positioned ^-.32 ^-.24 ^.95 rotated ~-1 ~-.7 run function wt:straal/maak{i}"] + klanken(v["klank"], 40))
    p.zet(f"straal/maak{i}", [f'summon item_display ~ ~ ~ {{Tags:["wt.bol","wt.boln","wt.sx"],teleport_duration:1,{v["kop"]},Passengers:[{",".join(b for b, _ in v["staart"])}]}}',
                              f"scoreboard players set #sn {TMP} {i}", "execute as @e[type=item_display,tag=wt.boln,distance=..1,limit=1] run function wt:straal/begin", stof(v["kleur"][0], 1.2, spreid=.08, n=6)]
          + [f"function wt:fx/mond{i}"])
    slag = dict(v.get("slag", {}))
    slag[1] = [q for _, q in v["staart"] if q] + slag.get(1, [])
    p.zet(f"straal/slag{i}", [f"execute if score @s wt.leeft matches {t} run {r}" for t, regels in sorted(slag.items()) for r in regels])
    p.zet(f"straal/spoor{i}", v["spoor"])
    p.zet(f"straal/klap{i}", v["klap"] + [f"function wt:fx/ring{i}"] + klanken(v["klapklank"], 32))
    p.zet(f"straal/raak{i}", v["raak"] + [f"execute positioned ~ ~1 ~ run function wt:fx/ring{i}"] + klanken(v["klapklank"], 32))


def vliegen(p):
    # als de speler: #did = zijn nummer in de arena, of 0
    p.zet("straal/schiet", [f"scoreboard players set #bol_tijd wt.sys {DUUR}", "execute unless score @s wt.straal matches 1.. run scoreboard players set @s wt.straal 1", f"scoreboard players set #did {TMP} 0", f"execute if score @s wt.baan matches 6 run {O} #did {TMP} = @s wt.did"] + kies("vuur", op="@s wt.straal"))
    p.zet("straal/begin", ["rotate @s ~ ~", "execute on passengers run rotate @s ~ ~", f"{O} @s wt.straal = #sn {TMP}", f"{O} @s wt.did = #did {TMP}", "scoreboard players set @s wt.leeft 0", "tag @s remove wt.boln"])
    p.zet("straal/bol", ["scoreboard players add @s wt.leeft 1", f"{O} #sn {TMP} = @s wt.straal", f"{O} #did {TMP} = @s wt.did", f"{O} #leef {TMP} = @s wt.leeft", "function wt:straal/slag",
                         f"execute if score @s wt.leeft matches {VER + 1}.. run return run function wt:straal/op", f"execute if score #did {TMP} matches 1.. if entity @e[type=item_display,tag=wt.bol,distance=.01..1.7] run return run function wt:straal/bots",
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
    p.zet("straal/weg", ["execute on passengers run kill @s", "kill @s"])


def raken(p):
    p.zet("straal/tref", [f"scoreboard players set #kaats {TMP} 0", "execute as @e[tag=wt.raak,limit=1] at @s run function wt:duel/geraakt", f"execute if score #kaats {TMP} matches 1 run return run function wt:straal/kaats", "tag @e[tag=wt.raak] remove wt.raak", "function wt:straal/weg"])
    # teruggekaatst door een schild: de straal is nu van wie het schild had en vliegt terug naar de schutter
    p.zet("straal/kaats", [f"execute as @a[scores={{wt.baan=6}}] if score @s wt.did = #did {TMP} run tag @s add wt.schutter", "execute if entity @a[tag=wt.schutter] facing entity @a[tag=wt.schutter,limit=1] eyes run rotate @s ~ ~",
                           "execute unless entity @a[tag=wt.schutter] run rotate @s ~180 ~", "execute at @s on passengers run rotate @s ~ ~", f"{O} @s wt.did = #tdid {TMP}", "scoreboard players set @s wt.leeft 2", "tag @a[tag=wt.schutter] remove wt.schutter", "tag @e[tag=wt.raak] remove wt.raak"])
    # twee stralen tegen elkaar: een grote knal halverwege
    p.zet("straal/bots", ["function wt:fx/botsing", "function wt:straal/klap", "execute as @e[type=item_display,tag=wt.bol,distance=.01..1.7] at @s run function wt:straal/bots2", "function wt:straal/weg", "execute as @a[scores={wt.baan=6}] run title @s actionbar " + j({"text": S["toverduel"]["botsing"], "color": "gold"}), "scoreboard players set @a[scores={wt.baan=6}] wt.hmeld 20"])
    p.zet("straal/bots2", [f"{O} #sn {TMP} = @s wt.straal", "function wt:straal/klap", "function wt:straal/weg"])


class Fx:
    """Korte animaties: wezens met een eigen tijdlijn die daarna vanzelf verdwijnen."""

    def __init__(self, p):
        self.p, self.n = p, 0

    def zet(self, naam, delen, extra=()):
        """delen = [(soort, plek, nbt zonder tags, tijdlijn {tik: [regels]}, levensduur, achterstevoren?)]."""
        r = list(extra)
        for soort, plek, nbt, tijd, duur, *om in delen:
            self.n += 1
            i = self.n
            x, _, z = plek.split()           # ^ = met de blik mee; op een plek ernaast = nooit meedraaien; anders rechtop
            draai = "execute rotated ~180 0 run rotate @s ~ ~" if om else "rotate @s ~ ~" if "^" in plek else "rotate @s 0 0" if x + z != "~~" else "rotate @s ~ 0"
            r += [f'summon {soort} {plek} {{Tags:["wt.fx","wt.fxn"],{nbt}}}', f"execute positioned {plek} as @e[type={soort},tag=wt.fxn,distance=..1,limit=1] run function wt:fx/begin{i}"]
            self.p.zet(f"fx/begin{i}", [f"scoreboard players set @s wt.p {i}", "scoreboard players set @s wt.leeft 0", draai, "tag @s remove wt.fxn"])
            self.p.zet(f"fx/t{i}", [f"execute if score @s wt.leeft matches {t} run {q}" for t, regels in sorted(tijd.items()) for q in regels] + [f"execute if score @s wt.leeft matches {duur}.. run kill @s"])
        self.p.zet(f"fx/{naam}", r)

    def klaar(self):
        r = ["scoreboard players add @s wt.leeft 1"]
        for a in range(1, self.n + 1, 10):   # in groepjes van tien, dan is zoeken snel
            b = min(self.n, a + 9)
            r.append(f"execute if score @s wt.p matches {a}..{b} run return run function wt:fx/groep{a}")
            self.p.zet(f"fx/groep{a}", [f"execute if score @s wt.p matches {i} run return run function wt:fx/t{i}" for i in range(a, b + 1)])
        self.p.zet("fx/tik", r + ["kill @s"])


def groei(duur, t, s, draai=None, extra=""):
    """Glij in zoveel tikken naar deze maat, plek en draaiing."""
    v = vorm(t, s, draai or "[0f,0f,0f,1f]")
    return f"data merge entity @s {{start_interpolation:0,interpolation_duration:{duur},{extra}{v}}}"


def teken(t, kleur, van, tot, duur, vast=False, plek="~ ~ ~", draai=90):
    """Een teken dat groeit, draait en vervaagt."""
    def op(s, q):                            # het hart van het teken blijft op zijn plek, ook als het draait
        h = math.radians(draai) if vast else 0
        return groei(duur, (.125 * s * math.sin(h), -.125 * s * math.cos(h), 0), (s,) * 3, q)
    return ("text_display", plek, teken_nbt(t, kleur, van, vast), {1: [op(tot, quat("z", draai) if vast else None)], max(2, duur - 3): ["data merge entity @s {text_opacity:90b}"], duur: ["data merge entity @s {text_opacity:45b}"]}, duur + 3)


def tekens(fx):
    for i, d in enumerate(LIJST, 1):
        v = VORM[d["id"]]
        t, kleur, maat = v["teken"][0]
        # voor de schutter een klein teken, voor wie ertegenover staat het hele grote
        r = [(*teken(t, kleur, maat * .2, maat * .45, 5, True, "^ ^ ^.25", 120), True)] + [teken(a, b, m * .3, m, 7, True, f"^ ^ ^{num(.35 + .12 * k)}", 150 * (-1) ** k) for k, (a, b, m) in enumerate(v["teken"])]
        fx.zet(f"mond{i}", r)
        fx.zet(f"ring{i}", [teken(a, b, m * .25, m * 1.7, 8 + 2 * k) for k, (a, b, m) in enumerate(v["teken"])])


def bijzonder(p, fx):
    """De gekke effecten van de duurdere stralen, op de plek van wie geraakt is."""
    wit = lambda blok, s, gloed: f'{FEL},view_range:3f,Glowing:1b,glow_color_override:{int(gloed, 16)},block_state:{{id:"minecraft:{blok}"}},{vorm((-s / 2,) * 3, (s,) * 3)}'
    glas = lambda blok, t, s, q="[0f,0f,0f,1f]": f'{FEL},view_range:3f,block_state:{{id:"minecraft:{blok}"}},{vorm(t, s, q)}'
    # ijs: drie schotsen groeien om je heen en breken weer
    ijs = []
    for k, (x, z, h, b) in enumerate(((-.5, -.2, 2.1, .5), (.15, -.45, 1.5, .55), (-.15, .2, 1.1, .6), (.3, .25, 1.8, .4))):
        q = quat("z", (-9, 7, -5, 8)[k])
        ijs.append(("block_display", "~ ~ ~", glas(["ice", "packed_ice", "blue_ice", "ice"][k], (x, 0, z), (b, .05, b), q), {1: [groei(4, (x, 0, z), (b, h, b), q)], 22: [groei(5, (x, -.3, z), (b, .02, b), q)] + (['particle block{block_state:"minecraft:ice"} ~ ~1 ~ .4 .6 .4 0 50 force', "playsound block.glass.break player @a[distance=..24] ~ ~ ~ .7 1.5"] if k == 0 else [])}, 28))
    fx.zet("ijs", ijs)
    plas = lambda s, h: ((-s / 2, .02, -s / 2), (s, h, s))
    fx.zet("slijm", [("block_display", "~ ~ ~", glas("slime_block", *plas(.3, .5)), {1: [groei(4, *plas(2.2, .14))], 9: [groei(4, *plas(1.5, .5))], 14: [groei(4, *plas(2, .12))], 24: [groei(6, *plas(.1, .02))]}, 31)])
    # bliksem uit de lucht, in zes geknikte stukken
    punt, flits = (0, 0), []
    for k in range(7):
        nieuw = (.75 * math.sin(k * 2.4 + 1), .75 * math.cos(k * 3.3)) if k < 6 else (1, .4)
        dx, dz = nieuw[0] - punt[0], nieuw[1] - punt[1]
        ver = math.hypot(dx, dz)
        b = math.atan2(ver, 1.9) / 2
        q = "[" + ",".join(f"{num(v)}f" for v in (math.sin(b) * dz / ver, 0, -math.sin(b) * dx / ver, math.cos(b))) + "]"
        lang = math.hypot(1.9, math.hypot(dx, dz))
        flits.append(("block_display", f"~{num(punt[0])} ~{num(1.9 * k)} ~{num(punt[1])}", f'{FEL},view_range:3f,Glowing:1b,glow_color_override:{int("ffe840" if k % 2 else "60b0ff", 16)},block_state:{{id:"minecraft:white_concrete"}},{vorm((-.07, 0, -.07), (.14, lang + .07, .14), q)}',
                      {5: [groei(4, (0, 0, 0), (.01, lang, .01), q)]}, 9))
        punt = nieuw
    fx.zet("bliksem", flits)
    bloem = []
    for k, naam in enumerate(["pink_tulip", "allium", "cornflower", "white_tulip", "azure_bluet", "pink_tulip", "lily_of_the_valley", "allium"]):
        h = math.tau * k / 8
        bloem.append(("block_display", f"~{num(1.15 * math.cos(h))} ~ ~{num(1.15 * math.sin(h))}", glas(naam, (0, 0, 0), (.01,) * 3), {1 + k: [groei(6, (-.7, 0, -.7), (1.4,) * 3)], 50 + k: [groei(7, (0, 0, 0), (.01,) * 3)]}, 60 + k))
    fx.zet("bloemen", bloem)
    bel = lambda s, y: groei(5, (0, y - .125 * s, 0), (s,) * 3)
    fx.zet("bubbel", [("text_display", "~ ~1 ~", teken_nbt("◯", "90ecff", 2, False), {1: [bel(13, .3)], 6: [bel(12, 1.1)], 11: [bel(13, 1.9)], 16: [bel(12, 2.6)], 22: ["particle bubble_pop ~ ~2.6 ~ .7 .7 .7 .02 50 force", "playsound block.bubble_column.bubble_pop player @a[distance=..24] ~ ~ ~ 1 1"]}, 22),
                      ("text_display", "~ ~1 ~", teken_nbt("◯", "ffffff", 1, False), {1: [bel(10, .3)], 6: [bel(11, 1.1)], 11: [bel(10, 1.9)], 16: [bel(11, 2.6)]}, 22)])
    klauw(fx, glas)
    feniks_op(fx)
    gat(fx, wit)
    fx.zet("botsing", [teken("✺", "ffffff", 3, 34, 9), teken("❂", "ffd040", 2, 24, 12), ("block_display", "~ ~ ~", wit("sea_lantern", .3, "ffffff"), {1: [groei(4, (-.9,) * 3, (1.8,) * 3)], 6: [groei(4, (0,) * 3, (.01,) * 3)]}, 11)],
           [f"particle electric_spark ~ ~ ~ .3 .3 .3 1.4 130 force", "particle firework ~ ~ ~ .1 .1 .1 .35 90 force", "particle end_rod ~ ~ ~ .1 .1 .1 .25 60 force", "playsound entity.generic.explode player @a[distance=..60] ~ ~ ~ .9 1.5", "playsound block.bell.resonate player @a[distance=..60] ~ ~ ~ 1 1.6", "playsound entity.lightning_bolt.impact player @a[distance=..60] ~ ~ ~ .8 1.6"])
    # kip op je hoofd, en klein worden; allebei gaan vanzelf weer over
    p.zet("straal/kip", ["execute unless entity @s[type=player] run return 0", "function wt:duel/kip"])
    p.zet("straal/krimp", ["execute unless entity @s[type=player] run return 0", "scoreboard players set @s wt.maat 80", "execute unless score @s wt.tover matches 80.. run scoreboard players set @s wt.tover 80", "attribute @s minecraft:scale base set .4", "playsound entity.puffer_fish.blow_out player @a[distance=..24] ~ ~ ~ 1 1.7"])


def klauw(fx, glas):
    """Drie paarse klauwen halen uit en er slaat een ring van drakenvuur omheen."""
    r = []
    for k in range(3):
        q = quat("z", 38)
        x = -.75 + .6 * k
        r.append(("block_display", "~ ~1.1 ~", f'{FEL},view_range:3f,Glowing:1b,glow_color_override:{0xff40d0},block_state:{{id:"minecraft:magenta_concrete"}},{vorm((x + .9, .9, .5), (.1, .05, .06), q)}', {2 + k: [groei(3, (x - .1, -1.1, .5), (.13, 2.5, .07), q)], 9 + k: [groei(4, (x - .5, -1.6, .5), (.01, .1, .01), q)]}, 15 + k))
    fx.zet("klauw", r + [teken("❂", "b030ff", 4, 26, 12, plek="~ ~1 ~")], ["playsound entity.ender_dragon.hurt player @a[distance=..30] ~ ~ ~ .7 1.3"])


def feniks_op(fx):
    """Uit de vlammen stijgt een vuurvogel op."""
    goud, rood = "ffb020", "ff5010"
    vl = lambda blok, s, kl, t, q: f'{FEL},view_range:3f,Glowing:1b,glow_color_override:{int(kl, 16)},block_state:{{id:"minecraft:{blok}"}},{vorm(t, s, q)}'
    r = []
    def stuk(blok, s, kl, t, hoeken):
        tijd = {}
        for k in range(6):                   # elke vier tikken een vleugelslag en een blok hoger
            q = quat("z", hoeken[k % 2])
            tijd[1 + 4 * k] = [groei(4, (t[0] * (1 + .1 * k), t[1] + .75 * (k + 1), t[2]), tuple(v * (1 + .1 * k) for v in s), q)]
        tijd[25] = [groei(5, (0, 7, 0), (.01,) * 3)]
        r.append(("block_display", "~ ~.6 ~", vl(blok, tuple(v * .2 for v in s), kl, (0, 0, 0), quat("z", hoeken[1])), tijd, 31))
    stuk("orange_concrete", (.5, 1, .4), rood, (-.25, 0, -.2), (0, 0)), stuk("shroomlight", (.38, .38, .38), goud, (-.19, 1, -.1), (0, 0)), stuk("gold_block", (.12, .12, .3), goud, (-.06, 1.1, .25), (0, 0))
    for kant in (1, -1):
        stuk("shroomlight", (1.9, .1, .8), rood, (.15 if kant > 0 else -2.05, .6, -.4), (35 * kant, -25 * kant)), stuk("orange_stained_glass", (1.4, .08, .7), goud, (1.6 if kant > 0 else -3, .6, -.5), (35 * kant, -25 * kant))
    r.append(("item_display", "~ ~.6 ~", f'{FEL},view_range:3f,item:{{id:"minecraft:fire_charge",count:1}},{vorm((0, 0, 0), (.01,) * 3)}',
              {t: [f"{vuur(f'~ ~{num(.18 * t)} ~', .3, 12, 1.7)}", f"particle firework ~ ~{num(.18 * t)} ~ .1 .1 .1 .05 3 force"] + (["playsound entity.phantom.flap player @a[distance=..30] ~ ~ ~ 1 1.3"] if t % 8 == 2 else []) for t in range(2, 26, 2)} | {27: ["particle firework ~ ~5.4 ~ .2 .2 .2 .25 60 force", "particle lava ~ ~5.4 ~ .4 .4 .4 0 12 force", "playsound entity.firework_rocket.large_blast player @a[distance=..30] ~ ~ ~ 1 1.3"]}, 28))
    fx.zet("feniks", r)


def gat(fx, wit):
    """Een zwart gat groeit, zuigt sterren naar binnen, klapt dicht en wordt een ster die ontploft."""
    for naam, y in (("gat", "0"), ("gat_raak", "1")):
        z = "~ ~ ~" if y == "0" else "~ ~1 ~"
        k = 1 if y == "0" else 1.5
        zwart = lambda s, d, duur: groei(duur, (-s / 2,) * 3, (s,) * 3, None)
        zuig = {t: ["particle portal ~ ~-.5 ~ .2 .2 .2 2.2 45 force", f"particle dust{{color:{rgb('8a4dff')},scale:1.4}} ~ ~ ~ {1.2 * k} {1.2 * k} {1.2 * k} 0 8 force"] for t in range(1, 15, 2)}
        knal = ["particle end_rod ~ ~ ~ .1 .1 .1 .45 110 force", "particle firework ~ ~ ~ .1 .1 .1 .4 70 force", "particle reverse_portal ~ ~ ~ .2 .2 .2 .5 120 force", "particle explosion ~ ~ ~ .6 .6 .6 0 5 force",
                "playsound entity.generic.explode player @a[distance=..60] ~ ~ ~ .9 1.2", "playsound block.end_portal.spawn player @a[distance=..60] ~ ~ ~ .5 1.7"]
        fx.zet(naam, [("block_display", z, wit("black_concrete", .1, "8a4dff"), {1: [zwart(1.5 * k, 0, 9)], 11: [zwart(.05, 0, 4)], **{t: q + ([zwart(1.5 * k, 0, 9)] if t == 1 else []) + ([zwart(.05, 0, 4)] if t == 11 else []) for t, q in zuig.items()}, 15: knal}, 17),
                      (*teken("❂", "8a4dff", 14 * k, 6, 12, plek=z)[:3], {1: [groei(13, (0, -.5, 0), (4,) * 3)]}, 15),
                      (*teken("✺", "40c8ff", .1, 1, 5, plek=z)[:3], {15: [groei(7, (0, -3.6 * k, 0), (29 * k,) * 3)], 20: ["data merge entity @s {text_opacity:90b}"], 23: ["data merge entity @s {text_opacity:40b}"]}, 25),
                      (*teken("✦", "ffffff", .1, 1, 5, plek=z)[:3], {15: [groei(5, (0, -2 * k, 0), (16 * k,) * 3)], 20: [groei(5, (0, 0, 0), (.1,) * 3)]}, 26)])
