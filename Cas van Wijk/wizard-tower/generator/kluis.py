"""De Diepe Kluis: met een karretje door de grotten onder het plein naar de zaal met de acht kluizen.

In elke kluis ligt het geld van die toren als een berg goud; de berg groeit mee. Er kan niets uit: het is alleen om te kijken.
De rit is een vaste lijst punten (een per tik) in wt:kluis pad; de kar onthoudt in wt.kp hoe ver hij is. Wie onderweg
afstapt, staat meteen in de zaal. De deur van een kluis rolt open als de eigenaar ervoor staat.
"""
import math

import kluisontwerp as K
import plein
import wijzer
from ascensie import O
from eco import S
from pak import DONKER, TMP, TORENS, j, num
from straalvormen import FEL, GEEN, echt, quat, vorm

I = S["kluis"]
BAAN, NR = 10, 24
MEE = f"@a[scores={{wt.baan={BAAN}}}]"
V = K.ZY + 1
X1, Z1, X2, Z2 = K.GANG
ZAAL = f"x={X1 - 2},y={K.ZY - 1},z={Z1 - K.DIEP - 3},dx={X2 - X1 + 16},dy=18,dz={Z2 - Z1 + 2 * K.DIEP + 6}"
GRENZEN = [(0, 100), (0, 10**3), (0, 10**4), (0, 10**5), (0, 10**6), (0, 10**7), (0, 10**8), (1, 0), (10, 0), (100, 0), (10**3, 0), (10**4, 0), (10**5, 0), (10**6, 0), (10**7, 0)]
WACHT = 30                                   # zo veel tikken sta je nog stil


def deur(nr):
    """Midden van de deuropening (op de grond) en de kant waar de kluis ligt."""
    x, kant = K.KLUIZEN[nr - 1]
    return x + .5, (Z1 - 1 if kant < 0 else Z2 + 1) + .5, kant


def maak(p):
    punten = K.rit()
    f = lambda v: num(round(float(v), 3))
    # d = zo veel graden draait je blik mee in een bocht; verder kijk je zelf rond
    hoek, pad = 180.0, []
    for x, y, z, a, b in punten:
        d = round((a - hoek + 180) % 360 - 180, 1)
        d = d if abs(d) >= .8 else 0
        hoek += d
        pad.append(f'{{x:"{f(x)}",y:"{f(y + .55)}",z:"{f(z)}",a:"{f(a)}",b:"{f(b)}",d:"{num(d)}"}}')
    p.zet("kluis/laad", ["data modify storage wt:kluis pad set value [" + ",".join(pad) + "]", "kill @e[tag=wt.kar]"])
    bouw(p)
    kar(p, punten)
    zaal(p)
    deuren(p)


def bouw(p):
    """In stapjes uitgraven; de stukken liggen altijd geladen onder het plein."""
    cmd = K.alles().commandos(rel=False)
    cmd = [c + " strict" for c in cmd]       # rails, water en lava blijven precies zo liggen
    delen = [cmd[i:i + 2000] for i in range(0, len(cmd), 2000)]
    for i, d in enumerate(delen):
        p.zet(f"kluis/bouw{i}", d + [f"schedule function wt:kluis/bouw{i + 1} 3t"])
    from torens import tekstblok
    bord = lambda tekst, x, y, z, s, rot, **k: tekstblok(["wt.kluisbord"], tekst, f"{num(x)} {num(y)} {num(z)}", DONKER, rot=rot, schaal=s, **k)
    kop = lambda a, b: j([{"text": a, "color": "gold", "bold": True}, {"text": "\n" + b, "color": "white", "bold": False}])
    g, (kx, kz), (px, pz) = plein.GROND, K.KNOP_IN, K.POORT
    p.zet(f"kluis/bouw{len(delen)}", ["kill @e[tag=wt.kluisbord]", "kill @e[tag=wt.kluisding]", *K.poort().commandos(rel=False), bord(kop("✦ " + I["naam"] + " ✦", I["onder"]), px + .5, g + 5.9, pz - .2, 1.0, None, breed=240), bord(j({"text": I["houd_vast"], "color": "gold"}), .5, 43.4, 25.5, .9, None),
                                      *[bord(j({"text": I["naar_boven"], "color": "yellow"}), x + .5, V + 2, z + .5, .7, None) for x, z in K.KNOP_TERUG], f"execute positioned {px + .5} {g + 1.06} {pz - .4} rotated 180 0 run function wt:kluis/kar_maak", "tag @e[tag=wt.kar] add wt.kluisding", "tag @e[tag=wt.kluisding] remove wt.kar",
                                      *[f"function wt:kluis/deur{t}_zet" for t in TORENS], *[f"scoreboard players set #t{t} wt.kberg -1" for t in TORENS], "scoreboard players set #kluis_klaar wt.sys 1"])
    p.zet("kluis/maak", ["scoreboard players set #kluis_klaar wt.sys 0", "function wt:kluis/bouw0"])


def kar(p, punten):
    def deel(blok, x, y, z, b, h, d, q=GEEN):
        naam, _, rest = blok.partition("[")
        props = ",".join(f'{k}:"{v}"' for k, v in (w.split("=") for w in rest.rstrip("]").split(",") if w))
        return f'{{id:"minecraft:block_display",Tags:["wt.kar"],teleport_duration:2,brightness:{{sky:13,block:13}},view_range:2f,block_state:{{id:"minecraft:{naam}"{",properties:{" + props + "}" if props else ""}}},{vorm((x - b / 2, y, z - d / 2), (b, h, d), q)}}}'
    # een bak van donker hout met gouden randen; de oorsprong ligt op de zitplaats
    hout, goud = "dark_oak_planks", "gold_block"
    d = [deel("polished_blackstone", 0, -.42, 0, .9, .1, 1.3), deel(hout, 0, -.32, .68, 1.0, .62, .1), deel(hout, 0, -.32, -.68, 1.0, .74, .1), *[deel(hout, s * .5, -.32, 0, .1, .56, 1.46) for s in (-1, 1)],
         deel(goud, 0, .28, .68, 1.12, .08, .16), deel(goud, 0, .4, -.68, 1.12, .08, .16), *[deel(goud, s * .5, .22, 0, .15, .07, 1.3) for s in (-1, 1)], *[deel(goud, s * .5, -.42, z, .14, .74, .14) for s in (-1, 1) for z in (-.68, .68)],
         *[deel("netherite_block", s * .42, -.56, z, .1, .3, .36) for s in (-1, 1) for z in (-.42, .42)], deel("red_wool", 0, -.3, -.2, .84, .12, .5), deel("red_wool", 0, -.2, -.6, .84, .5, .08), deel("amethyst_block", 0, -.1, .76, .3, .22, .08), deel("lantern", 0, .34, .5, 1, 1, 1)]
    d[0] = d[0].replace('Tags:["wt.kar"]', 'Tags:["wt.kar","wt.karo"]')       # aan dit deel zien we welke kant de kar op wijst
    d[-1] = d[-1].replace(vorm((-.5, .34, 0), (1, 1, 1), GEEN), vorm((-.22, .34, .46), (.44, .44, .44), GEEN))
    p.zet("kluis/kar_maak", [f'summon item_display ~ ~.55 ~ {{Tags:["wt.kar","wt.karn","wt.karw"],teleport_duration:2,Passengers:[{",".join(d)}]}}', "execute as @e[type=item_display,tag=wt.karn] rotated as @s run rotate @s ~ ~", "rotate @e[type=item_display,tag=wt.karn,limit=1] ~ ~",
                             "execute as @e[type=item_display,tag=wt.karn] on passengers run rotate @s ~ ~"])
    x, y, z, a, b = punten[0]
    p.zet("kluis/mee", ["execute if score @s wt.intro matches 1.. run return 0", f"execute if score @s wt.baan matches {BAAN} run return 0", "execute unless score #kluis_klaar wt.sys matches 1 run return run title @s actionbar " + j({"text": I["nog_niet"], "color": "yellow"}), "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", "function wt:dier/weg",
                        "particle poof ~ ~1 ~ .3 .6 .3 .03 15 normal", f"scoreboard players set @s wt.baan {BAAN}", f"scoreboard players set @s wt.klok -{WACHT}", "scoreboard players set @s wt.op 1", f"execute in minecraft:overworld run tp @s {num(x)} {num(round(y, 2))} {num(round(z, 2))} 180 5",
                        f"execute in minecraft:overworld positioned {num(x)} {num(round(y, 2))} {num(round(z, 2))} rotated 180 0 run function wt:kluis/kar_maak", "ride @s mount @e[type=item_display,tag=wt.karn,limit=1]", f"scoreboard players set @e[type=item_display,tag=wt.karn] wt.kp -{WACHT}", "tag @e[tag=wt.karn] remove wt.karn",
                        "title @s times 5 30 10", "title @s subtitle " + j({"text": I["tip"], "color": "gray"}), "title @s title " + j({"text": I["houd_vast"], "color": "gold"}), "execute at @s run playsound block.chain.place player @s ~ ~ ~ 1 .7", "execute at @s run playsound block.bell.use player @s ~ ~ ~ .5 1.5"])
    n = len(punten)
    p.zet("kluis/rijdt", ["scoreboard players add @s wt.kp 1", "execute store result storage wt:kluis i.i int 1 run scoreboard players get @s wt.kp", f"scoreboard players set #k {TMP} 0", f"execute on passengers if entity @s[type=player] run scoreboard players set #k {TMP} 1", f"execute if score #k {TMP} matches 0 run return run function wt:kluis/kar_weg",
                          "execute if score @s wt.kp matches ..-1 run return 0", f"execute if score @s wt.kp matches {n}.. on passengers if entity @s[type=player] run return run function wt:kluis/aankomst", "function wt:kluis/haal with storage wt:kluis i", "function wt:kluis/zet with storage wt:kluis q", "execute on passengers if entity @s[tag=wt.karo] rotated as @s on vehicle positioned as @s run function wt:kluis/effect"])
    p.zet("kluis/haal", "data modify storage wt:kluis q set from storage wt:kluis pad[$(i)]")
    # de zitplaats zelf draait niet, anders trekt het spel de blik van de speler mee
    p.zet("kluis/zet", ["tp @s $(x) $(y) $(z)", "execute on passengers unless entity @s[type=player] run rotate @s $(a) $(b)", 'execute unless data storage wt:kluis q{d:"0"} on passengers if entity @s[type=player] rotated as @s run rotate @s ~$(d) ~'])
    p.zet("kluis/kar_weg", ["execute on passengers unless entity @s[type=player] run kill @s", "kill @s"])
    bij = lambda wat: "playsound " + wat
    index = lambda stuk: min(range(n), key=lambda i: math.dist(punten[i][:3], [v + .5 for v in K.SPOOR[stuk][:3]]))
    ritje = [index(K.nummer(k)) for k in range(len(K.ROUTE.split()))]
    val = [ritje[k] for k, s in enumerate(K.ROUTE.split()) if s[0] == "D" and int(s[1:]) >= 10]
    water = min(range(n), key=lambda i: abs(punten[i][2] - (K.SPOOR[(K.nummer(20) + K.nummer(21)) // 2][2] + .5)) + 99 * (i < ritje[19]))
    lava, padden, kristal = ritje[12], ritje[16], ritje[2]
    p.zet("kluis/effect", [*[f"execute if score @s wt.kp matches {v} run {bij('entity.minecart.riding player @a[distance=..14] ~ ~ ~ .8 1')}" for v in range(2, n - 20, 95)], "execute if score #fase4 wt.sys matches 0 run playsound block.chain.step player @a[distance=..16] ~ ~ ~ .5 1.3", "execute if score #fase8 wt.sys matches 1 run particle crit ~ ~-.5 ~ .35 .05 .35 .05 3 normal",
                           *[f"execute if score @s wt.kp matches {v} run {bij('item.elytra.flying player @a[distance=..6] ~ ~ ~ .35 1.5')}" for v in val], *[f"execute if score @s wt.kp matches {v + 34} run stopsound @a[distance=..8] player minecraft:item.elytra.flying" for v in val],
                           f"execute if score @s wt.kp matches {kristal + 6} run playsound block.amethyst_block.resonate player @a[distance=..10] ~ ~ ~ 1.5 1", f"execute if score @s wt.kp matches {kristal + 2}..{ritje[3]} if score #fase5 wt.sys matches 0 run particle end_rod ^ ^3 ^9 6 4 6 .01 3 normal", f"execute if score @s wt.kp matches {lava} run playsound block.lava.ambient player @a[distance=..10] ~ ~ ~ 2 .7",
                           f"execute if score @s wt.kp matches {lava}..{ritje[13]} if score #fase4 wt.sys matches 1 run particle lava ^ ^-5 ^10 7 1 7 0 3 normal", f"execute if score @s wt.kp matches {lava + 12} run playsound entity.ghast.scream player @a[distance=..10] ~ ~ ~ .25 .5", f"execute if score @s wt.kp matches {padden}..{ritje[17]} if score #fase4 wt.sys matches 2 run particle glow ^ ^2 ^9 8 4 8 .01 4 normal",
                           f"execute if score @s wt.kp matches {water - 9} run playsound block.water.ambient player @a[distance=..10] ~ ~ ~ 2 1.2", f"execute if score @s wt.kp matches {water} run playsound entity.player.splash.high_speed player @a[distance=..10] ~ ~ ~ .9 1", f"execute if score @s wt.kp matches {water - 1}..{water + 7} run particle splash ~ ~1 ~ .6 .5 .6 .2 40 normal",
                           f"execute if score @s wt.kp matches {n - 22} run playsound block.chain.break player @a[distance=..14] ~ ~ ~ 1 .6", f"execute if score @s wt.kp matches {n - 20}..{n - 6} if score #fase4 wt.sys matches 0 run particle electric_spark ~ ~-.6 ~ .4 .05 .4 .3 6 normal"])
    # als de speler: nog in de kar? Anders is hij afgestapt en lopen we de rest over
    p.zet(f"baan/tik{BAAN}", ["execute unless dimension minecraft:overworld run return run function wt:baan/gestopt", f"scoreboard players set #k {TMP} 0", f"execute on vehicle if entity @s[tag=wt.kar] run scoreboard players set #k {TMP} 1", f"execute if score #k {TMP} matches 0 if score @s wt.klok matches -{WACHT - 6}.. run function wt:kluis/aankomst"])
    ax, ay, az = K.AANKOMST
    p.zet("kluis/aankomst", ["function wt:baan/weg", f"execute in minecraft:overworld run tp @s {num(ax)} {ay} {num(az)} 90 0", "scoreboard players add @s wt.kluis 1", "scoreboard players set @s wt.meld 0", "title @s times 8 50 15", "title @s subtitle " + j({"text": I["zaal_onder"], "color": "white"}), "title @s title " + j({"text": I["naam"], "color": "gold"}),
                             "execute at @s run playsound block.vault.open_shutter player @s ~ ~ ~ 1 .8", "execute at @s run playsound block.amethyst_block.chime player @s ~ ~ ~ 1 .7", "execute if score @s wt.toren matches 1.. run scoreboard players set @s wt.kw 400", "execute unless score @s wt.toren matches 1.. run tellraw @s " + j({"text": I["geen_toren"], "color": "yellow"}),
                             *[f"execute if score @s wt.toren matches {t} run tellraw @s " + j([{"text": I["jouw_deur"], "color": "gold"}, {"text": S["torens"][t - 1]["naam"].lower(), "color": S["torens"][t - 1]["tekstkleur"], "bold": True}, {"text": I["jouw_deur_na"], "color": "gold"}]) for t in TORENS]])
    p.zet("kluis/omhoog", ["scoreboard players set @s wt.kw 0", "function wt:dier/weg", "execute in minecraft:overworld run tp @s 0.5 64 19.5 180 0", "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .5 1.3"])


def zaal(p):
    p.zet("kluis/tik", ["execute as @e[type=item_display,tag=wt.karw] run function wt:kluis/rijdt", f"execute unless entity @a[{ZAAL}] run return 0", "execute if score #fase4 wt.sys matches 1 as @a[scores={wt.kw=1..}] at @s run function wt:kluis/wijs", "execute if score #fase10 wt.sys matches 5 run function wt:kluis/bij"])
    p.zet("kluis/wijs", ["scoreboard players remove @s wt.kw 4", f"execute unless entity @s[{ZAAL}] run return run scoreboard players set @s wt.kw 0", *[r for t in TORENS for x, z, k in [deur(t)] for r in (f"execute if score @s wt.toren matches {t} positioned {num(x)} {V} {num(z)} if entity @s[distance=..6] run return run scoreboard players set @s wt.kw 0", f"execute if score @s wt.toren matches {t} run function wt:kluis/wijs{t}")],
                         "scoreboard players set @s wt.meld 2", "title @s actionbar " + j([{"text": I["jouw_kluis"] + "  ", "color": "gold"}, wijzer.PIJL])])
    for t in TORENS:
        x, z, _ = deur(t)
        p.zet(f"kluis/wijs{t}", wijzer.naar(f"{num(x)} {V + 2} {num(z)}"))
    sx, sz = X1 - 1, Z1 - K.DIEP - 2
    regels = []
    for t in TORENS:
        x, z, kant = deur(t)
        regels += [f"scoreboard players set #k {TMP} 0", f"execute as @a[scores={{wt.toren={t}}},limit=1] run function wt:kluis/meet", f"execute unless score #k {TMP} = #t{t} wt.kberg run function wt:kluis/berg_zet {{t:{t},x:{K.KLUIZEN[t - 1][0]},z:{Z1 - 1 if kant < 0 else Z2 + 1},k:{'0' if kant < 0 else '1'}}}",
                   f"execute if entity @a[scores={{wt.toren={t}}}] as @a[scores={{wt.toren={t}}},limit=1] run function wt:kluis/naam {{t:{t},kleur:{j(S['torens'][t - 1]['tekstkleur'])}}}", f"execute unless entity @a[scores={{wt.toren={t}}}] run data modify entity @e[type=text_display,tag=wt.kln{t},limit=1] text set value " + j({"text": I["vrij"], "color": "gray"}),
                   f"function wt:kluis/deur{t}", f"execute if score #t{t} wt.kberg matches 1.. if score #t{t} wt.kdeur matches 1 run particle wax_on {num(x)} {V + 2} {num(z + kant * 8)} 3 1.5 2.5 0 3 normal"]
    p.zet("kluis/bij", regels)
    # #k = hoe hoog de berg is: elke keer dat je geld tien keer zo groot is, een stand erbij
    p.zet("kluis/meet", [r for n, (h, l) in enumerate(GRENZEN, 1) for r in ([f"execute if score @s wt.mh matches {h}.. run scoreboard players set #k {TMP} {n}"] if h else [f"execute if score @s wt.ml matches {l}.. run scoreboard players set #k {TMP} {n}", f"execute if score @s wt.mh matches 1.. run scoreboard players set #k {TMP} {n}"])])
    p.zet("kluis/berg_zet", [f"execute store result storage wt:tmp kb.s int 1 run scoreboard players get #k {TMP}", "data modify storage wt:tmp kb.k set value $(k)", f"execute if score #k {TMP} > #t$(t) wt.kberg if score #t$(t) wt.kberg matches 0.. positioned $(x) {V} $(z) run playsound block.chain.fall player @a[distance=..16] ~ ~ ~ 1.5 1.4", f"{O} #t$(t) wt.kberg = #k {TMP}",
                             f"execute positioned $(x) {V} $(z) run function wt:kluis/berg with storage wt:tmp kb"])
    p.zet("kluis/berg", ["function wt:kluis/berg$(k)_$(s)"])
    for k, kant in enumerate((-1, 1)):
        d1, d2 = sorted((kant * 2, kant * K.DIEP))
        leeg = [f"fill ~{-K.HALF_B} ~ ~{d1} ~{K.HALF_B} ~{K.HOOG - 2} ~{d2} air strict"]
        p.zet(f"kluis/berg{k}_0", leeg)
        for s in range(1, K.STANDEN):
            p.zet(f"kluis/berg{k}_{s}", leeg + [c + " strict" for c in K.berg(s, kant).commandos(rel=True)])
    p.zet("kluis/naam", ["function wt:speler/naam", f"{O} #h {TMP} = @s wt.mh", f"{O} #l {TMP} = @s wt.ml", "function wt:getal/toon", "data modify storage wt:tmp kn set value {t:$(t),kleur:\"$(kleur)\"}", "data modify storage wt:tmp kn.naam set from storage wt:tmp rij.naam", "function wt:kluis/naam2 with storage wt:tmp kn"])
    p.zet("kluis/naam2", 'data modify entity @e[type=text_display,tag=wt.kln$(t),limit=1] text set value [{"text":"' + I["kluis_van"] + '$(naam)\\n","color":"$(kleur)","bold":true},{"storage":"wt:f","nbt":"uit","interpret":true,"color":"yellow","bold":false},{"text":" ' + S["teksten"]["munten"] + '","color":"gold","bold":false}]')


def deuren(p):
    """Ronde deuren die als een molensteen opzij rollen. Losse voorwerpen draaien om hun eigen midden, dus dat kan in een keer."""
    from torens import tekstblok
    for t in TORENS:
        x, z, kant = deur(t)
        kleur = S["torens"][t - 1]["blok"]
        voor = -kant                         # de kant van de gang
        cz = z + voor * .78
        def stuk(blok, graden, maten, diep):
            return blok, graden, maten, diep
        delen = [stuk("iron_block", 30 * k, (5.6, 1.5, .44), 0) for k in range(6)] + [stuk("polished_blackstone", 30 * k + 15, (4.3, 1.1, .5), .02) for k in range(6)] + [stuk(f"{kleur}_concrete", 30 * k, (2.7, .72, .56), .03) for k in range(3)] + [stuk("gold_block", 60 * k, (3.3, .2, .2), .36) for k in range(3)] + [stuk("gold_block", 45, (.7, .7, .5), .3)]
        def stand(open_, d):
            _, graden, maten, diep = d
            draai = (118 if open_ else 0) * voor
            return vorm((5.7 if open_ else 0, 0, voor * diep), maten, quat("z", graden - draai))
        p.zet(f"kluis/deur{t}_zet", [f"scoreboard players set #t{t} wt.kdeur 0", f"kill @e[tag=wt.kd{t}]", *[f'summon item_display {num(x)} {V + 2.5} {num(round(cz, 2))} {{Tags:["wt.kluisding","wt.kd{t}","wt.kdd{n}"],{FEL},view_range:.9f,{echt(d[0])},{stand(False, d)}}}' for n, d in enumerate(delen)],
                                     tekstblok(["wt.kluisding", f"wt.kln{t}"], j({"text": I["vrij"], "color": "gray"}), f"{num(x)} {V + 6.75} {num(round(z + voor * .62, 2))}", DONKER, rot=0 if voor > 0 else 180, schaal=1.1, zicht=.9, breed=240)])
        glij = lambda open_: [f"data merge entity @e[type=item_display,tag=wt.kd{t},tag=wt.kdd{n},limit=1] {{start_interpolation:0,interpolation_duration:26,{stand(open_, d)}}}" for n, d in enumerate(delen)]
        gat = lambda blok: f"fill {K.KLUIZEN[t - 1][0] - 2} {V} {math.floor(z)} {K.KLUIZEN[t - 1][0] + 2} {V + 4} {math.floor(z)} {blok}"
        bij = f"positioned {num(x)} {V} {num(z)}"
        d1 = z if kant > 0 else z - K.DIEP - 1
        binnen = f"x={num(x - 5.5)},y={V - 1},z={num(d1 - .5)},dx=11,dy=10,dz={K.DIEP + 1}"
        p.zet(f"kluis/deur{t}", [f"execute if score #t{t} wt.kdeur matches 0 {bij} if entity @a[scores={{wt.toren={t}}},distance=..6.5] run return run function wt:kluis/deur{t}_open", f"execute if score #t{t} wt.kdeur matches 1 {bij} unless entity @a[scores={{wt.toren={t}}},distance=..9] unless entity @a[{binnen}] run function wt:kluis/deur{t}_dicht"])
        p.zet(f"kluis/deur{t}_open", [f"scoreboard players set #t{t} wt.kdeur 1", *glij(True), f"execute {bij} run playsound block.vault.open_shutter player @a[distance=..20] ~ ~ ~ 2 .6", f"execute {bij} run playsound block.grindstone.use player @a[distance=..20] ~ ~ ~ 1 .5", f"schedule function wt:kluis/deur{t}_vrij 16t"])
        p.zet(f"kluis/deur{t}_vrij", [f"execute if score #t{t} wt.kdeur matches 1 run {gat('air')}", f"execute {bij} run playsound block.vault.open_shutter player @a[distance=..20] ~ ~ ~ 1 1.4"])
        p.zet(f"kluis/deur{t}_dicht", [f"scoreboard players set #t{t} wt.kdeur 0", *glij(False), gat("barrier"), f"execute {bij} run playsound block.grindstone.use player @a[distance=..20] ~ ~ ~ 1 .5", f"execute {bij} run playsound block.vault.close_shutter player @a[distance=..20] ~ ~ ~ 2 .6"])


def knop_regels():
    plek = lambda x, y, z: f"execute if entity @s[x={x + .5},y={y},z={z + .5},distance=..1] run return run function wt:kluis/"
    return [plek(K.KNOP_IN[0], plein.GROND + 1, K.KNOP_IN[1]) + "mee", *[plek(x, V, z) + "omhoog" for x, z in K.KNOP_TERUG]]


def tik_regel():
    return f"execute if entity @a[x=0,y=-20,z=0,distance=..90] run function wt:kluis/tik"
