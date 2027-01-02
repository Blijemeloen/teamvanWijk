"""De Toverkaart: een lage tafel op het plein met de stad in het klein. Kleine poppetjes laten zien waar iedereen loopt.

Alles wat je ziet zijn blokjes die geen ruimte innemen; onzichtbare blokken eromheen houden je van de kaart af. De poppetjes
en lichtjes worden alleen bijgewerkt als er iemand bij de tafel staat.
"""
import math
import random

import plein
import steegontwerp as SO
from ascensie import O
from bouwen import Tekening
from eco import S
from pak import DONKER, NF, TMP, TORENS, j, num
from straalvormen import FEL, GEEN, quat, vorm

I = S["toverkaart"]
TAFEL = (-18, -4, -12, 4)                    # blokken van de tafel: x1, z1, x2, z2
MX, MZ = -14.5, .5                           # het midden van de tafel
Y = plein.GROND + 1.56                       # het blad van de kaart
SCHAAL = 18.6                                # zoveel keer kleiner dan echt
HART = (0, -20)                              # deze plek in de stad ligt in het midden van de tafel
RAND = (-59, -99, 59, 59)                    # wat er nog net op past
LEEGTE = (-41, -80)                          # daar zweeft de Leegte, boven het bos
HOOG = .135                                  # zo hoog is een etage
ZICHT = 14                                   # van zo dichtbij wordt de kaart bijgewerkt
HIER = f"positioned {num(MX)} {num(Y)} {num(MZ)}"
POP = .21


def maat(x, z):
    """Van de echte stad naar de tafel, gerekend vanaf het midden van de tafel."""
    return (x + .5 - HART[0]) / SCHAAL, (z + .5 - HART[1]) / SCHAAL


def blokje(blok, midden, maten, draai=GEEN, tags=(), extra=""):
    """Blokje met het midden van zijn onderkant op deze plek van de kaart. Gedraaide blokjes draaien om hun midden."""
    import numpy as np
    b, h, d = maten
    hoek = np.array((-b / 2, 0, -d / 2))
    if draai != GEEN:
        q = [float(v.rstrip("f")) for v in draai.strip("[]").split(",")]
        u, w = np.array(q[:3]), q[3]
        m = np.array((0, h / 2, 0))
        v = hoek - m
        hoek = v + 2 * np.cross(u, np.cross(u, v) + w * v) + m
    naam, _, rest = blok.partition("[")
    props = ",".join(f'{k}:"{v}"' for k, v in (q.split("=") for q in rest.rstrip("]").split(",") if q))
    t = ",".join(j(q) for q in ("wt.kaart", *tags))
    return (f'summon block_display ~ ~ ~ {{Tags:[{t}],{FEL},view_range:.45f,block_state:{{id:"minecraft:{naam}"{",properties:{" + props + "}" if props else ""}}},'
            f"{vorm([a + c for a, c in zip(midden, hoek)], maten, draai)}{extra}}}")


def stad():
    """Alles wat vast op de kaart staat."""
    r, uit = random.Random(6), []
    def b(blok, x, z, y, maten, draai=GEEN, **k):
        a, c = maat(x, z)
        uit.append(blokje(blok, (a, y, c), maten, draai, **k))
    for a in range(4):                       # gras
        for c in range(5):
            uit.append(blokje(["moss_block", "moss_block", "grass_block"][(a + 2 * c) % 3] if (a + c) % 2 else "moss_block", (-3.25 + 1.625 * (a + .5), -.06, -4.25 + 1.7 * (c + .5)), (1.625, .06, 1.7)))
    for x in (-13, 13):
        b("andesite", x, 0, -.055, (7 / SCHAAL, .07, 60 / SCHAAL)), b("andesite", 0, x, -.055, (60 / SCHAAL, .068, 7 / SCHAAL))
    for h in (0, 30, 60):                    # het plein
        b("stone_bricks", 0, 0, -.05, (47 / SCHAAL, .08 + h / 30000, 27 / SCHAAL), quat("y", h)), b("stone_bricks", 0, 0, -.05, (47 / SCHAAL, .079 + h / 30000, 27 / SCHAAL), quat("y", h + 90))
    for k in range(8):                       # de Grote Poort
        h = math.radians(45 * k + 22.5)
        if k != 1:
            a, c = maat(0, 0)
            uit.append(blokje(["crying_obsidian", "stone_bricks"][k % 2], (a + .42 * math.cos(h), .36 + .42 * math.sin(h), c), (.13, .33, .12), quat("z", 45 * k + 22.5)))
    b("purple_stained_glass", 0, 0, .1, (.62, .62, .02))
    for naam, (kant, z) in SO.HUIZEN.items():                # de Toversteeg
        x, dak = kant * 9, SO.STIJL[naam]["dak"][0]
        b(SO.STIJL[naam]["vlak"][0], x, z, 0, (.4, .34, .42)), b(dak, x, z, .2, (.34, .34, .46), quat("z", 45))
    b("deepslate_bricks", *SO.TOREN, 0, (.42, .85, .42)), b("amethyst_block", *SO.TOREN, .85, (.5, .1, .5)), b("sea_lantern", *SO.TOREN, .95, (.14, .14, .14), quat("y", 45))
    b("polished_andesite", 0, -70, -.05, (.5, .07, 2.1))
    for sx, sz in ((1, 1), (-1, -1)):        # parkours: blokjes in een spiraal
        for k in range(9):
            h = 1.1 * k
            b("amethyst_block" if k % 4 else "gold_block", 44 * sx + 9 * math.cos(h), 44 * sz + 9 * math.sin(h), .05 + .11 * k, (.13, .05, .13))
    for sx, sz in ((1, -1), (-1, 1)):        # bezembanen: een gouden ring
        a, c = maat(44 * sx, 44 * sz)
        for k in range(6):
            h = math.radians(60 * k)
            uit.append(blokje("gold_block", (a + .24 * math.cos(h), .42 + .24 * math.sin(h), c), (.07, .27, .07), quat("z", 60 * k)))
    b("polished_blackstone_bricks", -25, 0, 0, (.08, .3, .55)), b("orange_stained_glass", -24, 2, 0, (.06, .2, .16)), b("red_stained_glass", -24, -2, 0, (.06, .2, .16))
    b("stripped_dark_oak_log", MX, 0, .03, (.3, .06, .4)), b("red_concrete", MX, 0, .09, (.07, .07, .07), quat("y", 45))       # hier sta je
    bomen = 0
    while bomen < 34:                        # bos langs de rand
        x, z = r.uniform(-57, 57), r.uniform(-97, 57)
        if max(abs(x), abs(z + 10)) < 50 or abs(x) < 24 and z < -48 or math.hypot(x - LEEGTE[0], z - LEEGTE[1]) < 17 or abs(x) > 30 and z > 30 and x < 0 or min(math.hypot(x - a * 44, z - c * 44) for a in (1, -1) for c in (1, -1)) < 15 or any(abs(x - a) < 16 and abs(z - c) < 16 for a, c, _ in plein.TORENS):
            continue
        h = r.uniform(.22, .42)
        b("spruce_leaves[persistent=true]", x, z, 0, (.24, h, .24), quat("y", 45)), b("spruce_leaves[persistent=true]", x, z, h * .8, (.13, h * .7, .13))
        bomen += 1
    x, z = LEEGTE                            # de Leegte zweeft boven het bos
    b("end_stone", x, z, .5, (.95, .1, .95), quat("y", 20)), b("end_stone", x, z, .499, (.95, .1, .95), quat("y", 65)), b("obsidian", x, z, .34, (.6, .17, .6), quat("y", 20)), b("crying_obsidian", x, z, .2, (.28, .15, .28), quat("y", 20))
    return uit


def maak(p):
    from torens import tekstblok
    x1, z1, x2, z2 = TAFEL
    g = plein.GROND + 1
    t = Tekening(71)
    t.vul(x1, g, z1, x2, g, z2, "dark_oak_slab[type=bottom]"), t.vul(x1, g + 1, z1, x2, g + 1, z2, "barrier")
    bord = lambda tekst, x, y, z, s, **k: tekstblok(["wt.kaart"], tekst, f"{num(x)} {num(y)} {num(z)}", DONKER, schaal=s, **k)
    rand = []                                # gouden lijst om het blad
    for a, c, b_, d in ((0, -4.42, 7, .16), (0, 4.42, 7, .16), (-3.42, 0, .16, 8.7), (3.42, 0, .16, 8.7)):
        rand.append(blokje("gold_block", (a, -.05, c), (b_, .1, d)))
    rand += [blokje("amethyst_block", (a, -.04, c), (.3, .2, .3), quat("y", 45)) for a in (-3.4, 3.4) for c in (-4.4, 4.4)]
    p.zet("kaart/bouw", ["kill @e[tag=wt.kaart]", "scoreboard players set #kaart_aan wt.sys 0", *[f"scoreboard players set #t{q} wt.kt 0" for q in TORENS], *t.commandos(rel=False), f"execute {HIER} run function wt:kaart/stad", f"execute {HIER} run function wt:kaart/torens",
                         bord(j([{"text": "✦ " + I["naam"] + " ✦", "color": "gold", "bold": True}, {"text": "\n" + I["onder"], "color": "white", "bold": False}]), MX, Y + 2.7, MZ, .95, zicht=.8),
                         bord(j({"text": S["teksten"].get("leegte_naam", "De Leegte"), "color": "light_purple"}), MX + maat(*LEEGTE)[0], Y + 1.15, MZ + maat(*LEEGTE)[1], .3, zicht=.15),
                         bord(j({"text": S["steeg"]["naam"], "color": "gold"}), MX + maat(0, -75)[0], Y + 1.15, MZ + maat(0, -75)[1], .3, zicht=.15)])
    p.zet("kaart/stad", stad() + rand)
    torens(p)
    spelers(p)
    lichtjes(p)


def torens(p):
    """Glazen torentjes, zo hoog als ze in het echt zijn; je ziet de poppetjes erin."""
    zet, b = [], 24 / SCHAAL * .62
    dak = ((1.25, .08), (.95, .15), (.62, .2), (.3, .28))
    for t in TORENS:
        k = S["torens"][t - 1]
        x, z = maat(*plein.TORENS[t - 1][:2])
        zet += [blokje(f"{k['blok']}_stained_glass", (x, 0, z), (b, HOOG, b), tags=[f"wt.kt{t}", "wt.kromp"]), blokje("stone_bricks", (x, 0, z), (b * 1.06, .05, b * 1.06))]
        y = 0
        for n, (br, h) in enumerate(dak):
            zet.append(blokje(f"{k['accent']}_concrete" if n == 0 else f"{k['blok']}_concrete", (x, HOOG + y, z), (b * br, h, b * br), tags=[f"wt.kt{t}", f"wt.kdak{n}"]))
            y += h
        zet.append(f'summon text_display ~{num(round(x, 3))} ~ ~{num(round(z, 3))} {{Tags:["wt.kaart","wt.knaam","wt.kt{t}"],billboard:"center",{FEL},view_range:.16f,background:0,line_width:300,text:"",{vorm((0, HOOG + .8, 0), (.3,) * 3)}}}')
        for f in range(1, NF + 1):           # glijdt naar zijn nieuwe hoogte
            h, y, r = HOOG * f, 0, []
            glij = lambda tag, v, soort="block": f"data merge entity @e[type={soort}_display,tag=wt.kt{t},tag=wt.{tag},limit=1] {{start_interpolation:0,interpolation_duration:20,{v}}}"
            r.append(glij("kromp", vorm((x - b / 2, 0, z - b / 2), (b, h, b))))
            for n, (br, dh) in enumerate(dak):
                r.append(glij(f"kdak{n}", vorm((x - b * br / 2, h + y, z - b * br / 2), (b * br, dh, b * br))))
                y += dh
            p.zet(f"kaart/t{t}_{f}", r + [glij("knaam", vorm((0, h + y + .1, 0), (.3,) * 3), "text")])
    p.zet("kaart/torens", zet)
    r = []
    for t in TORENS:
        r.append(f"execute unless score #t{t} wt.kt = #t{t} wt.etages run function wt:kaart/groei{t}")
        p.zet(f"kaart/groei{t}", [f"{O} #t{t} wt.kt = #t{t} wt.etages"] + [f"execute if score #t{t} wt.etages matches {f} run function wt:kaart/t{t}_{f}" for f in range(1, NF + 1)])
        leeg = f'data modify entity @e[type=text_display,tag=wt.kt{t},limit=1] text set value ""'
        r += [f"execute if data storage wt:sys torens.t{t}.naam run function wt:kaart/naam{t} with storage wt:sys torens.t{t}", f"execute unless data storage wt:sys torens.t{t}.naam run {leeg}"]
        p.zet(f"kaart/naam{t}", f'data modify entity @e[type=text_display,tag=wt.kt{t},limit=1] text set value {{"text":"$(naam)","color":"{S["torens"][t - 1]["tekstkleur"]}"}}')
    p.zet("kaart/bij", r)


def spelers(p):
    """Elke speler krijgt een poppetje met zijn eigen uiterlijk. wt.kid is het nummer waaraan ze elkaar herkennen."""
    wie = f"@a[x={num(MX)},y={num(Y)},z={num(MZ)},distance=..{ZICHT}]"
    p.zet("kaart/tik", [f"execute unless entity {wie} run return run execute if score #kaart_aan wt.sys matches 1 run function wt:kaart/uit", "scoreboard players set #kaart_aan wt.sys 1",
                        "execute if score #fase40 wt.sys matches 2 run function wt:kaart/wees", "execute if score #fase40 wt.sys matches 22 run function wt:kaart/bij",
                        "execute as @a[gamemode=!spectator] unless score @s wt.intro matches 1.. at @s run function wt:kaart/speler", "execute if score #fase8 wt.sys matches 2 run function wt:kaart/licht"])
    p.zet("kaart/uit", ["scoreboard players set #kaart_aan wt.sys 0", "kill @e[tag=wt.kpop]"])
    p.zet("kaart/wees", ["execute as @e[type=mannequin,tag=wt.kpop] run function wt:kaart/wees1"])
    p.zet("kaart/wees1", [f"{O} #kid {TMP} = @s wt.kid", f"scoreboard players set #k {TMP} 0", f"execute as @a[gamemode=!spectator] if score @s wt.kid = #kid {TMP} run scoreboard players set #k {TMP} 1",
                          f"execute if score #k {TMP} matches 0 on passengers run kill @s", f"execute if score #k {TMP} matches 0 run kill @s"])
    klem = lambda s, laag, hoog: [f"execute if score {s} {TMP} matches ..{laag} run scoreboard players set {s} {TMP} {laag}", f"execute if score {s} {TMP} matches {hoog}.. run scoreboard players set {s} {TMP} {hoog}"]
    x1, z1, x2, z2 = RAND
    naar = lambda veld, s, keer: f"execute store result storage wt:kaart p.{veld} double {keer:.8f} run scoreboard players get {s} {TMP}"
    plek = ([f"execute store result score #x {TMP} run data get entity @s Pos[0] 100", f"execute store result score #y {TMP} run data get entity @s Pos[1] 100", f"execute store result score #z {TMP} run data get entity @s Pos[2] 100",
             *klem("#x", x1 * 100, x2 * 100), *klem("#z", z1 * 100, z2 * 100), f"scoreboard players remove #y {TMP} {plein.GROND * 100 + 100}", *klem("#y", 0, 9000), f"scoreboard players add #z {TMP} {-HART[1] * 100}"])
    p.zet("kaart/plek", plek + [naar("x", "#x", .01 / SCHAAL), naar("z", "#z", .01 / SCHAAL), naar("y", "#y", .01 * HOOG / 9)])
    # in de Leegte: allemaal op het zwevende eilandje
    lx, lz = maat(*LEEGTE)
    p.zet("kaart/plek_leeg", [f"{O} #k {TMP} = @s wt.kid", f"{O} #k {TMP} %= #8 wt.sys"] + [f'execute if score #k {TMP} matches {k} run data merge storage wt:kaart {{p:{{x:"{num(round(lx + .3 * math.cos(k * 2.4), 3))}",y:"0.6",z:"{num(round(lz + .3 * math.sin(k * 2.4), 3))}"}}}}' for k in range(8)])
    p.zet("kaart/speler", ["execute unless score @s wt.kid matches 1.. run function wt:kaart/nummer", f"{O} #kid {TMP} = @s wt.kid", "tag @e[tag=wt.kdoel] remove wt.kdoel", f"execute as @e[type=mannequin,tag=wt.kpop] if score @s wt.kid = #kid {TMP} run tag @s add wt.kdoel",
                           "execute unless entity @e[type=mannequin,tag=wt.kdoel] run function wt:kaart/nieuw", "execute if dimension minecraft:overworld run function wt:kaart/plek", "execute unless dimension minecraft:overworld run function wt:kaart/plek_leeg",
                           "function wt:kaart/zet with storage wt:kaart p", "execute if score #fase40 wt.sys matches 18 run function wt:kaart/kleed"])
    p.zet("kaart/zet", [f"execute rotated as @s rotated ~ 0 {HIER} run tp @e[type=mannequin,tag=wt.kdoel,limit=1] ~$(x) ~$(y) ~$(z) ~ ~"])
    p.zet("kaart/nummer", ["scoreboard players add #kid_op wt.sys 1", f"{O} @s wt.kid = #kid_op wt.sys"])
    p.zet("kaart/kleed", [f"item replace entity @e[type=mannequin,tag=wt.kdoel,limit=1] armor.{q} from entity @s armor.{q}" for q in ("head", "chest", "legs", "feet")])
    p.zet("kaart/nieuw", ["function wt:speler/naam", "data modify storage wt:tmp kp set value {kleur:\"white\",blok:\"white\"}", "data modify storage wt:tmp kp.naam set from storage wt:tmp rij.naam", *[f'execute if score @s wt.toren matches {t} run data merge storage wt:tmp {{kp:{{kleur:"{S["torens"][t - 1]["tekstkleur"]}",blok:"{S["torens"][t - 1]["blok"]}"}}}}' for t in TORENS],
                          "function wt:kaart/pop with storage wt:tmp kp", "data modify entity @e[type=mannequin,tag=wt.kn,limit=1] profile.id set from entity @s UUID", f"{O} @e[type=mannequin,tag=wt.kn] wt.kid = @s wt.kid", "tag @e[tag=wt.kdoel] remove wt.kdoel", "tag @e[type=mannequin,tag=wt.kn] add wt.kdoel", "tag @e[tag=wt.kn] remove wt.kn", "function wt:kaart/kleed"])
    p.zet("kaart/pop", f'execute {HIER} run summon mannequin ~ ~ ~ {{Tags:["wt.kpop","wt.kn"],profile:{{}},immovable:1b,hide_description:1b,Invulnerable:1b,Silent:1b,NoGravity:1b,DeathTime:19s,attributes:[{{id:"minecraft:scale",base:{POP}d}}],'
                       f'Passengers:[{{id:"minecraft:block_display",Tags:["wt.kpop","wt.kn"],{FEL},view_range:.45f,block_state:{{id:"minecraft:$(blok)_concrete"}},{vorm((-.1, -1.83 * POP, -.1), (.2, .025, .2))}}},'
                       f'{{id:"minecraft:text_display",Tags:["wt.kpop","wt.kn"],billboard:"center",{FEL},view_range:.16f,background:{DONKER},text:{{"text":"$(naam)","color":"$(kleur)"}},{vorm((0, .05, 0), (.27,) * 3)}}}]}}')


def lichtjes(p):
    """Vallende sterren, spoken en de Glimmer: even een vonkje op hun plek."""
    soort = {"wt.ster": ("ster", "wax_on ~$(x) ~.12 ~$(z) .03 .06 .03 0 2"), "wt.spook": ("spook", "soul ~$(x) ~.2 ~$(z) .02 .04 .02 .002 1"), "wt.glimmer": ("glim", "end_rod ~$(x) ~$(y) ~$(z) 0 0 0 0 1")}
    p.zet("kaart/licht", [f"execute as @e[type=item_display,tag={tag}] at @s run function wt:kaart/l_{naam}" for tag, (naam, _) in soort.items()])
    for naam, deeltje in soort.values():
        p.zet(f"kaart/l_{naam}", ["function wt:kaart/plek", f"function wt:kaart/v_{naam} with storage wt:kaart p"])
        p.zet(f"kaart/v_{naam}", f"execute {HIER} run particle {deeltje} normal")


def tik_regel():
    return "execute if score #fase4 wt.sys matches 2 run function wt:kaart/tik"


def controle():
    """De tafel staat op een vrije plek van het plein."""
    import baanontwerp as B
    import spelontwerp as D
    bezet = {q for t in (plein.plein(), D.speelpoort()) for q in t.b if q[1] > plein.GROND} | {q for q, (_, b) in B.controle().items() if b != "air"}
    x1, z1, x2, z2 = TAFEL
    tafel = {(x, y, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) for y in range(plein.GROND + 1, plein.GROND + 5)}
    assert not tafel & bezet, sorted(tafel & bezet)[:5]
    return len(stad())


if __name__ == "__main__":
    print("blokjes op de kaart:", controle())
