"""De geheime kamers: deuren, runen, raadsels, de code van de uil en de vier zegels."""
import intro
import kamerontwerp as K
import steegontwerp as D
import waren
from ascensie import O
from eco import S
from pak import DONKER, T, TMP, j, num
from waren import knop, toon

G = D.G
GH, RAADSELS = S["geheim"], S["raadsels"]
ZN = [k["zegel"] for k in GH["kamers"]]
BEELD = ["heart_of_the_sea", "sunflower", "cookie", "nether_star"]
RAADSEL_NR = 520                             # menunummers 520 + 10 x raadsel + antwoord
NUT = {1: 8, 2: 10}
KX, KZ = K.KAST
DX, DZ = D.TOREN[0], D.TOREN[1] + 4          # de deur van de sterrentoren
DEUREN = {1: f"{KX} {G + 1} {KZ - 1} {KX} {G + 2} {KZ}", 4: f"{DX - 1} {G + 1} {DZ} {DX + 1} {G + 3} {DZ}"}
IN_DEUR = {1: f"x={KX},y={G + 1},z={KZ - 1},dx=0,dy=1,dz=1", 4: f"x={DX - 1},y={G + 1},z={DZ},dx=2,dy=2,dz=0", 2: f"x={K.UIL[0]},y={K.K2[1] + 7},z={K.UIL[1]},dx=0,dy={G - K.K2[1] - 6},dz=0"}
# waar je bent: kamer -> doos
DOOS = {1: f"x={K.K1[0] - 7},y={K.K1[1]},z={K.K1[2] - 5},dx=14,dy=6,dz=10", 2: f"x={K.K2[0] - 6},y={K.K2[1]},z={K.K2[2] - 6},dx=12,dy=7,dz=12",
        3: f"x={K.K3[0] - 7},y={K.K3[1]},z={K.K3[2] - 7},dx=14,dy=12,dz=14", 4: f"x={-K.BOL},y={K.K4[1] - 4},z={K.K4[2] - K.BOL},dx={2 * K.BOL},dy=15,dz={2 * K.BOL}"}
VLOER = {1: K.K1[1], 2: K.K2[1], 3: K.K3[1], 4: K.K4[1] - 3}
ONDER = "x=-37,y=40,z=-106,dx=65,dy=23,dz=48"
SEGMENT = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}


def heeft(nr):
    return [f"{O} #k {TMP} = @s wt.zegels", f"scoreboard players set #m {TMP} {2 ** (nr - 1)}", f"{O} #k {TMP} /= #m {TMP}", f"{O} #k {TMP} %= #2 wt.sys"]


def maak(p):
    deuren(p)
    zegels(p)
    schilderij(p)
    uil(p)
    runen(p)
    onderweg(p)
    menu(p)
    inrichting(p)


def deuren(p):
    b = D.steeg().b
    kast = {(KX, G + y, KZ - 1): b[KX, G + y, KZ - 1] for y in (1, 2)}
    assert all("bookshelf" in q for q in kast.values()), kast
    # wordt uitgevoerd op elk punt van de straal van de Sleutelspreuk
    p.zet("kamer/sleutel", [f"execute if block ~ ~ ~ #minecraft:air if predicate {plek(KX + .5, G + 2, KZ, 2.2)} run return run function wt:kamer/vrij1",
                            f"execute if predicate {plek(DX + .5, G + 2, DZ + .5, 2.4)} run function wt:kamer/vrij4"])
    p.zet("kamer/vrij1", [f"scoreboard players set #open {TMP} 1", "function wt:kamer/open1"])
    tel = [f"scoreboard players set #a {TMP} 0"]
    for n in (1, 2, 3):
        tel += heeft(n) + [f"{O} #a {TMP} += #k {TMP}"]
    p.zet("kamer/tel", tel)
    p.zet("kamer/vrij4", [f"scoreboard players set #open {TMP} 1", "function wt:kamer/tel", f"execute if score #a {TMP} matches 3 run return run function wt:kamer/open4",
                          "tellraw @s " + j([{"text": GH["deur_dicht"], "color": "light_purple"}, {"score": {"name": "#a", "objective": TMP}, "color": "yellow"}, {"text": ".", "color": "light_purple"}]), "playsound block.trial_spawner.close_shutter player @s ~ ~ ~ 1 .7"])
    muur = {1: [f"setblock {x} {y} {z} {blok}" for (x, y, z), blok in kast.items()] + [f"fill {KX} {G + 1} {KZ} {KX} {G + 2} {KZ} stone_bricks"], 4: [f"fill {DEUREN[4]} {D.DEUR}"]}
    for n, midden in ((1, f"{KX + .5} {G + 2} {KZ}"), (4, f"{DX + .5} {G + 2.5} {DZ + .5}")):
        p.zet(f"kamer/open{n}", [f"fill {DEUREN[n]} air", f"particle enchant {midden} .6 .8 .6 .6 60 normal", f"particle end_rod {midden} .5 .8 .5 .04 25 normal", f"playsound block.ender_chest.open block @a[distance=..16] {midden} 1 .8",
                                 f"playsound block.beacon.activate block @a[distance=..16] {midden} .7 1.6", f"schedule function wt:kamer/dicht{n} 8s"])
        p.zet(f"kamer/dicht{n}", [f"execute if entity @a[{IN_DEUR[n]}] run return run schedule function wt:kamer/dicht{n} 1s", *muur[n], f"playsound block.ender_chest.close block @a[x={midden.split()[0]},y={G + 2},z={midden.split()[2]},distance=..16] {midden} 1 .8"])


def plek(x, y, z, r):
    """Voorwaarde: de plek waar dit wordt uitgevoerd ligt binnen r van (x, y, z)."""
    as_ = lambda v: f"{{min:{num(v - r)},max:{num(v + r)}}}"
    return f'{{type:"minecraft:location_check",predicate:{{position:{{x:{as_(x)},y:{as_(y)},z:{as_(z)}}}}}}}'


def zegels(p):
    groot = {1: "playsound ui.toast.challenge_complete player @s ~ ~ ~ .7 1.3"}
    for n, naam in enumerate(ZN, 1):
        extra = {1: [], 2: ["execute if score @s wt.toren matches 1.. run function wt:ster/gepakt"] * 5, 3: [f"function wt:waar/krijg_spreuk{nr('spreuk', 'spoor')}"],
                 4: [f"function wt:waar/krijg_spreuk{nr('spreuk', 'dier')}", f"function wt:waar/krijg_hoed{nr('hoed', 'sterren')}"]}[n]
        eerst = ["function wt:kamer/tel", f"execute unless score #a {TMP} matches 3 run return run tellraw @s " + j({"text": GH["kamers"][3]["hint"], "color": "light_purple"})] if n == 4 else []
        p.zet(f"kamer/zegel{n}", eerst + heeft(n) + [f"execute if score #k {TMP} matches 1 run return run title @s actionbar " + j({"text": GH["al"], "color": "gray"}), f"{O} @s wt.zegels += #m {TMP}",
                                                     "title @s times 10 60 20", "title @s subtitle " + j({"text": naam, "color": "aqua"}), "title @s title " + j({"text": "✦", "color": "gold"}), "tellraw @a " + j([{"selector": "@s"}, {"text": " heeft een geheim gevonden...", "color": "gray"}]),
                                                     "tellraw @s " + j([{"text": GH["gevonden"], "color": "gold"}, {"text": naam, "color": "aqua"}]), groot[1], "particle totem_of_undying ~ ~1 ~ .6 .8 .6 .4 60 normal", "particle end_rod ~ ~1 ~ .6 .9 .6 .08 40 normal"] + extra)
    p.zet("kamer/uit", ["tp @s 0.5 64 -70.5 180 0", "effect clear @s slow_falling", "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .5 1.4", "execute at @s run particle portal ~ ~1 ~ .4 .8 .4 .4 40 normal"])


def nr(soort, id_):
    return next(i for i, d in enumerate(waren.SOORTEN[soort][0], 1) if d["id"] == id_)


def schilderij(p):
    n = len(RAADSELS)
    for i, q in enumerate(RAADSELS, 1):
        assert 1 <= q["goed"] <= len(q["antwoorden"]) < 10
        p.js(f"data/wt/dialog/raadsel{i}.json", {"type": "minecraft:multi_action", "title": {"text": GH["schilder"], "color": "gold"}, "pause": False, "columns": 1, "body": [{"type": "minecraft:plain_message", "contents": {"text": f"“{q['vraag']}”"}, "width": 300}],
                                                 "actions": [knop(a, RAADSEL_NR + 10 * (i - 1) + k, "", "aqua", 200) for k, a in enumerate(q["antwoorden"], 1)]})
    p.js("data/wt/dialog/schilder.json", {"type": "minecraft:notice", "title": {"text": GH["schilder"], "color": "gold"}, "pause": False, "body": [{"type": "minecraft:plain_message", "contents": {"text": f"“{GH['schilder_klaar']}”"}, "width": 300}]})
    klank = lambda g, t=1: f"playsound {g} neutral @a[distance=..14] ~ ~ ~ 1 {t}"
    p.zet("kamer/praat", ["scoreboard players add @s wt.raad 0", klank("entity.villager.ambient", .8)] + [f"execute if score @s wt.raad matches {i - 1} run dialog show @s wt:raadsel{i}" for i in range(1, n + 1)] + [f"execute if score @s wt.raad matches {n}.. run dialog show @s wt:schilder", f"execute if score @s wt.raad matches {n}.. run function wt:kamer/zegel1"])
    x, z = K.SCHILDERPLAAT
    p.zet("kamer/antwoord", [f"execute unless entity @s[x={x + .5},y={K.K1[1]},z={z + .5},distance=..8] run return 0"]
          + [f"execute if score @s wt.raad matches {i - 1} if score #m {TMP} matches {RAADSEL_NR + 10 * (i - 1) + q['goed']} run return run function wt:kamer/goed" for i, q in enumerate(RAADSELS, 1)]
          + ["tellraw @s " + j([{"text": GH["schilder"] + ": ", "color": "gold"}, {"text": GH["raadsel_fout"], "color": "white"}]), klank("entity.villager.no", .8)])
    p.zet("kamer/goed", ["scoreboard players add @s wt.raad 1", "tellraw @s " + j([{"text": GH["schilder"] + ": ", "color": "gold"}, {"text": GH["raadsel_goed"], "color": "green"}]), klank("entity.villager.yes", .8), "function wt:kamer/praat"])
    p.zet("kamer/klets", [f"execute store result score #g {TMP} run random value 1..{len(GH['praat'])}"] + [f"execute if score #g {TMP} matches {i} run tellraw @a[distance=..14] " + j([{"text": GH["schilder"] + ": ", "color": "gold"}, {"text": q, "color": "white"}]) for i, q in enumerate(GH["praat"], 1)] + [klank("entity.villager.ambient", .8)])


def uil(p):
    """Vier schuifjes van 0 tot 9; samen worden ze één getal (1 met de vier cijfers erachter)."""
    p.js("data/wt/dialog/uil.json", {"type": "minecraft:multi_action", "title": {"text": ZN[1], "color": "gold"}, "pause": False, "columns": 1, "body": [{"type": "minecraft:plain_message", "contents": {"text": GH["uil"]}, "width": 300}],
                                     "inputs": [{"type": "minecraft:number_range", "key": k, "label": {"text": f"Cijfer {i}"}, "start": 0, "end": 9, "step": 1, "initial": 0, "width": 200} for i, k in enumerate("abcd", 1)],
                                     "actions": [{"label": {"text": GH["uil_knop"], "color": "gold"}, "width": 200, "action": {"type": "minecraft:dynamic/run_command", "template": "trigger wt.code set 1$(a)$(b)$(c)$(d)"}}]})
    p.zet("kamer/uil", ["scoreboard players enable @s wt.code", "dialog show @s wt:uil", "playsound entity.parrot.ambient neutral @s ~ ~ ~ 1 .5"])
    x, z = K.UIL
    p.zet("kamer/code", [f"{O} #c {TMP} = @s wt.code", "scoreboard players set @s wt.code 0", "scoreboard players enable @s wt.code", f"execute unless entity @s[x={x + .5},y={G + 1},z={z + .5},distance=..6] run return 0",
                         f"execute if score #c {TMP} = #code wt.sys run return run function wt:kamer/open2", "tellraw @s " + j({"text": GH["uil_fout"], "color": "yellow"}), f"playsound entity.parrot.imitate.vex neutral @a[distance=..12] ~ ~ ~ 1 .6"])
    ux, kx, kz = D.TUIN[0] + 2, *K.UIL
    p.zet("kamer/open2", ["tellraw @s " + j({"text": GH["uil_goed"], "color": "gold"}), f"tp @s {kx + .5} {G + 1} {kz + .5}", f"setblock {kx} {G + 1} {kz} air", f"setblock {kx} {G} {kz} air", "effect give @s slow_falling 6 0 true",
                          f"particle end_rod {ux - .7} {G + 6.5} {kz + .5} .1 .3 .8 .05 30 normal", f"particle poof {kx + .5} {G + 1} {kz + .5} .4 .2 .4 .05 20 normal", f"playsound block.trial_spawner.open_shutter block @a[distance=..16] ~ ~ ~ 1 .7", "playsound block.beacon.activate block @a[distance=..16] ~ ~ ~ .7 1.6", "schedule function wt:kamer/dicht2 2s"])
    p.zet("kamer/dicht2", [f"execute if entity @a[{IN_DEUR[2]}] run return run schedule function wt:kamer/dicht2 10t", f"setblock {kx} {G} {kz} gold_block", f"setblock {kx} {G + 1} {kz} light_weighted_pressure_plate"])
    # elke server krijgt zijn eigen code; die blijft daarna altijd hetzelfde
    p.zet("kamer/code_maak", ["execute if score #code wt.sys matches 1.. run return 0", "scoreboard players set #code wt.sys 1"] + [regel for i in range(1, 5) for regel in (f"execute store result score #code{i} wt.sys run random value 0..9", f"{O} #code wt.sys *= #10 wt.sys", f"{O} #code wt.sys += #code{i} wt.sys")])


def runen(p):
    """Cijfers van licht boven de runestenen; alleen wie een Lichtbol bij zich heeft ziet ze."""
    b, h = .45, .8
    lijn = {"a": (-b, 2 * h, b, 2 * h), "g": (-b, h, b, h), "d": (-b, 0, b, 0), "f": (-b, h, -b, 2 * h), "b": (b, h, b, 2 * h), "e": (-b, 0, -b, h), "c": (b, 0, b, h)}
    r = []
    for i, (x, z) in enumerate(K.RUNEN, 1):
        r.append(f"execute if entity @s[x={x + .5},y={G + 4},z={z + .5},distance=..9] positioned {x + .5} {G + 4.1} {z + .5} run function wt:kamer/rune{i}")
        p.zet(f"kamer/rune{i}", [f"execute if score #code{i} wt.sys matches {d} facing entity @s eyes rotated ~ 0 run function wt:kamer/cijfer{d}" for d in range(10)]
              + ["title @s actionbar " + j([{"text": GH["rune"].format(nr=i), "color": "light_purple"}, {"score": {"name": f"#code{i}", "objective": "wt.sys"}, "color": "aqua", "bold": True}]), "scoreboard players set @s wt.meld 3"])
    p.zet("kamer/rune", r)
    for d, seg in SEGMENT.items():
        punten = {(round(x1 + (x2 - x1) * k / 5, 2), round(y1 + (y2 - y1) * k / 5, 2)) for s in seg for x1, y1, x2, y2 in [lijn[s]] for k in range(6)}
        p.zet(f"kamer/cijfer{d}", [f"particle dust{{color:[.35,1.,.95],scale:1}} ^{num(x)} ^{num(y)} ^ 0 0 0 0 1 force @s" for x, y in sorted(punten)])


def onderweg(p):
    r = [f"execute as @a[scores={{wt.kamer=1..}}] unless entity @s[{ONDER}] run scoreboard players set @s wt.kamer 0", f"execute as @a[{ONDER}] at @s run function wt:kamer/onder"]
    p.zet("kamer/tik", r)
    schacht = [f"x={K.UIL[0]},y={K.K2[1] + 2},z={K.UIL[1]},dx=0,dy=20,dz=0", f"x={K.K3[0]},y={K.TAART},z={K.K3[2]},dx=0,dy=12,dz=0", f"x=-1,y={K.K4[1]},z={K.K4[2] - 1},dx=2,dy=22,dz=2"]
    p.zet("kamer/onder", [f"execute if entity @s[{q}] run effect give @s slow_falling 2 0 true" for q in schacht] + [f"execute unless score @s wt.kamer matches {n} if entity @s[{DOOS[n]}] run function wt:kamer/in{n}" for n in DOOS])
    for n, k in enumerate(GH["kamers"], 1):
        p.zet(f"kamer/in{n}", [f"scoreboard players set @s wt.kamer {n}", "title @s times 10 40 20", 'title @s subtitle ""', "title @s title " + j({"text": k["naam"], "color": "light_purple"}), "playsound block.amethyst_block.resonate player @s ~ ~ ~ 1 .7"])
    dichtbij = lambda x, y, z, ver, wat: f"execute positioned {num(x)} {num(y)} {num(z)} if entity @p[distance=..{ver}] run {wat}"
    x, z = K.SCHILDERPLAAT
    p.zet("kamer/sfeer", [dichtbij(KX + .5, G + 2, KZ - 1.4, 10, "particle enchant ~ ~ ~ .3 .5 .1 .3 5 normal"), dichtbij(KX + .5, G + 2, KZ - 1.6, 10, "particle wax_on ~ ~ ~ .3 .5 .05 0 1 normal"),
                          dichtbij(DX + .5, G + 2.5, DZ + 1.3, 20, "particle enchant ~ ~ ~ .9 .9 .1 .3 9 normal"), dichtbij(K.GAT[0] + 2.4, G + 1.3, K.GAT[1] + .5, 9, "particle dust{color:[1.,.6,.8],scale:.6} ~ ~ ~ .1 .1 .1 0 2 normal"),
                          dichtbij(D.TUIN[0] + 1.3, G + 6.5, D.TUIN[1] + .5, 14, "particle end_rod ~ ~ ~ .1 .2 .9 .005 2 normal")])
    p.zet("kamer/schilder_praat", dichtbij(x + .5, K.K1[1] + 1, z + .5, 12, "function wt:kamer/klets"))
    # planeten in de koepel draaien een rondje, alleen als er iemand kijkt
    p.zet("kamer/planeten", [dichtbij(.5, K.K4[1], K.K4[2] + .5, 24, "execute as @e[type=block_display,tag=wt.planeet,distance=..16] run function wt:kamer/planeet")])
    p.zet("kamer/planeet", [f"execute if entity @s[tag=wt.pl{i}] positioned 0.5 {num(K.K4[1] + y)} {K.K4[2] + .5} rotated as @s rotated ~{num(g)} 0 run tp @s ^ ^ ^{s} ~ 0" for i, (_, _, s, y, g) in enumerate(PLANETEN)])


PLANETEN = [("ochre_froglight", 1.6, 2.6, 3.5, 5), ("waxed_oxidized_copper", .8, 4.6, 4.6, -9), ("blue_ice", 1.1, 6.2, 2.6, 4), ("magenta_concrete", .6, 5.2, 5.8, 13), ("red_sandstone", .9, 7.4, 4.2, -6)]


def menu(p):
    erbij = "data modify storage wt:menu a append value "
    r = ["data modify storage wt:menu a set value []"]
    for n, k in enumerate(GH["kamers"], 1):
        r += heeft(n) + [f"execute if score #k {TMP} matches 1 run {erbij}{j(knop('✔ ' + k['zegel'], None, k['naam'], 'yellow', 200))}", f"execute if score #k {TMP} matches 0 run {erbij}{j(knop('??? ' + str(n), None, k['hint'], 'gray', 200))}"]
    p.zet("menu/geheim", r + toon(GH["knop"], GH["uitleg"], 1))


def inrichting(p):
    """Alles wat in de kamers zweeft of leeft."""
    from steeg import ding, item
    from torens import tekstblok
    bord = lambda tekst, kleur, x, y, z, schaal=.8, zicht=.2: tekstblok(["wt.kamer"], j({"text": tekst, "color": kleur}), f"{num(x)} {num(y)} {num(z)}", DONKER, schaal=schaal, zicht=zicht)
    r = ["kill @e[tag=wt.kamer]", "function wt:kamer/code_maak"]
    for n, (x, z) in K.UIT.items():
        r.append(bord(GH["uit"], "aqua", x + .5, VLOER[n] + 1.5, z + .5))
    for n, (x, z) in K.ZEGEL.items():
        y = VLOER[n]
        r += [bord(ZN[n - 1], "gold", x + .5, y + 3.3, z + .5, 1), ding(["wt.kamer"], f"{x + .5} {y + 2.4} {z + .5}", item(BEELD[n - 1]), 1.1, 0 if n != 4 else 180), ding(["wt.kamer"], f"{x + .5} {y + 2.4} {z + .5}", item(BEELD[n - 1]), 1.1, 180 if n != 4 else 0)]
    x, y, z = K.SCHILDERIJ
    r += [f"summon mannequin {num(x)} {y} {num(z)} " + intro.zonder_id(intro.tovenaar(8, ["wt.kamer", "wt.wink", "wt.sch"])), "execute as @e[tag=wt.sch] run rotate @s 180 0", bord(GH["schilder"], "gold", x, y + 3.9, z - 2.3, .9, .3)]
    r.append(bord("Praat met het schilderij", "aqua", K.SCHILDERPLAAT[0] + .5, K.K1[1] + 1.1, K.SCHILDERPLAAT[1] + .5, .5, .1))
    for i, (blok, maat, s, yy, _) in enumerate(PLANETEN):
        h = num(-maat / 2)
        r.append(f'summon block_display 0.5 {num(K.K4[1] + yy)} {num(K.K4[2] + .5 + s)} {{Tags:["wt.kamer","wt.planeet","wt.pl{i}"],teleport_duration:20,brightness:{{sky:15,block:15}},block_state:{{id:"minecraft:{blok}"}},Rotation:[{i * 70}f,0f],'
                 f"transformation:{{translation:[{h}f,{h}f,{h}f],scale:[{maat}f,{maat}f,{maat}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}")
    p.zet("kamer/inrichting", r)


def knop_regels():
    op = lambda x, y, z, f: f"execute if entity @s[x={x + .5},y={y},z={z + .5},distance=..1] run return run function wt:{f}"
    uit = [op(x, VLOER[n], z, "kamer/uit") for n, (x, z) in K.UIT.items()] + [op(x, VLOER[n], z, f"kamer/zegel{n}") for n, (x, z) in K.ZEGEL.items()]
    return uit + [op(K.SCHILDERPLAAT[0], K.K1[1], K.SCHILDERPLAAT[1], "kamer/praat"), op(K.UIL[0], G + 1, K.UIL[1], "kamer/uil")]


def tik_regels():
    """Komen in de hoofdlus; bijna alles alleen als er iemand in de buurt is."""
    f = lambda n, k, wat: f"execute if score #fase{n} wt.sys matches {k} run {wat}"
    return [f(5, 2, "function wt:kamer/tik"), f(40, 17, "function wt:kamer/sfeer"), f(40, 3, "function wt:kamer/planeten"), f(40, 23, "function wt:kamer/planeten"), f(1200, 600, "function wt:kamer/schilder_praat"),
            f(5, 1, "execute as @e[type=mannequin,tag=wt.wink] at @s run function wt:steeg/kijk"), f(10, 8, "function wt:steeg/rek")]
