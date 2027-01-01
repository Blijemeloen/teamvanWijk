"""Glimvangst: wie wil, vliegt op zijn bezem achter de gouden Glimmer aan. Je doet alleen mee als je zelf klikt.

De Glimmer volgt een vaste, gladde baan boven het plein (elke twee tikken een punt). Na een vangst springt hij
naar een ander stuk van de baan. Spelers zitten op wt.baan 5, zodat de bezem precies zo werkt als bij de races.
"""
import math

import baanontwerp as B
import plein
from ascensie import O, vuurwerk
from banen import AFTELLEN, doos, sb
from eco import S
from pak import T, TMP, j, num

GL = S["glimvangst"]
BAAN, KNOP = 5, 16
PUNTEN = 240                                 # een rondje duurt 24 seconden
START = (0, 88, 20)
MEE = "@a[scores={wt.baan=5}]"
VANG = 3.1
STRAAL = 26


def baan():
    """Gesloten baan die nergens gebouwen raakt; overal ongeveer even snel."""
    ruw = []
    for i in range(6000):
        t = math.tau * i / 6000
        s = 15 + 7 * math.sin(3 * t + 2.5257) + 2.5 * math.sin(7 * t)
        h = 2 * t + .55 * math.sin(5 * t) + 2.6839
        ruw.append((s * math.cos(h) + .5, 97.8 + 8 * math.sin(3 * t + 3.6289) + 4 * math.sin(8 * t + 3.5025), s * math.sin(h) + .5))
    lang = [0]
    for a, b in zip(ruw, ruw[1:] + ruw[:1]):
        lang.append(lang[-1] + math.dist(a, b))
    uit, k = [], 0
    for i in range(PUNTEN):
        while lang[k + 1] < lang[-1] * i / PUNTEN:
            k += 1
        uit.append(ruw[k])
    return uit, lang[-1] / PUNTEN / 2        # snelheid in blokken per tik


def controle():
    vol = {q for q, (_, b) in B.controle().items() if b != "air"} | {q for q, b in plein.plein().b.items() if b != "air"}
    punten, snel = baan()
    for x, y, z in punten:
        assert math.hypot(x, z) < STRAAL and .5 < snel < 1 and not (abs(x) < 13 and abs(z) < 5 and y < 89), (x, y, z, snel)
        for a in range(-2, 3):
            for b in range(-2, 3):
                for c in range(-2, 3):
                    assert (math.floor(x + a), math.floor(y + b), math.floor(z + c)) not in vol, ("Glimmer raakt iets", x, y, z)
    return snel


def maak(p):
    punten, _ = baan()
    p.zet("glim/laad", ["data modify storage wt:glim pad set value [" + ",".join(f'{{x:"{num(x)}",y:"{num(y)}",z:"{num(z)}"}}' for x, y, z in punten) + "]", "scoreboard players add #glim wt.sys 0",
                        f"execute unless score #glim_wacht wt.sys matches 0.. run scoreboard players set #glim_wacht wt.sys {GL['elke_minuten'] * 1200}"])
    spel(p)
    speler(p)
    glimmer(p)
    einde(p)


def spel(p):
    knop = {"text": GL["doe_mee"], "color": "green", "bold": True, "click_event": {"action": "run_command", "command": f"trigger wt.menu set {KNOP}"}, "hover_event": {"action": "show_text", "value": {"text": GL["knop_uitleg"]}}}
    p.zet("glim/tik", ["execute if score #glim wt.sys matches 1 run return run function wt:glim/loopt"] + (["scoreboard players remove #glim_wacht wt.sys 1", "execute if score #glim_wacht wt.sys matches ..0 run function wt:glim/nodig"] if GL["elke_minuten"] else []))
    p.zet("glim/nodig", [f"scoreboard players set #glim_wacht wt.sys {GL['elke_minuten'] * 1200}", "execute as @a[scores={wt.gezien=1..}] unless score @s wt.intro matches 1.. run tellraw @s " + j([{"text": GL["uitnodiging"], "color": "gold"}, knop])])
    # meedoen: het spel begint bij de eerste die klikt; anderen kunnen er de hele tijd bij komen
    sx, sy, sz = START
    p.zet("glim/mee", ["execute unless dimension minecraft:overworld run return 0", f"execute if score @s wt.baan matches {BAAN} run return 0", "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", "execute unless score #glim wt.sys matches 1 run function wt:glim/begin",
                       f"scoreboard players set @s wt.baan {BAAN}", "scoreboard players set @s wt.punt 0", f"scoreboard players set @s wt.klok -{AFTELLEN}", "scoreboard players set @s wt.op 0", "scoreboard players add @s wt.glim 0",
                       f"execute store result score #k {TMP} run random value 0..7"]
          + [f"execute if score #k {TMP} matches {k} run tp @s {num(.5 + 14 * math.cos(math.tau * k / 8))} {sy + k % 3} {num(.5 + 14 * math.sin(math.tau * k / 8))} {num(math.degrees(math.atan2(math.cos(math.tau * k / 8), -math.sin(math.tau * k / 8))))} 0" for k in range(8)]
          + ["execute at @s run function wt:baan/bezem_maak", "tellraw @s " + j({"text": GL["uitleg"], "color": "aqua"}), "playsound entity.allay.item_given player @s ~ ~ ~ 1 1"])
    p.zet("glim/begin", ["scoreboard players set #glim wt.sys 1", f"scoreboard players set #glim_tijd wt.sys {GL['duur_seconden'] * 20 + AFTELLEN}", f"scoreboard players set #glim_wacht wt.sys {max(1, GL['elke_minuten']) * 1200}", "function wt:glim/maak",
                         "tag @s add wt.eerst", "execute as @a[tag=!wt.eerst,scores={wt.gezien=1..}] unless score @s wt.intro matches 1.. run tellraw @s " + j([{"selector": "@a[tag=wt.eerst]"}, {"text": GL["begonnen"], "color": "gray"}, knop]), "tag @s remove wt.eerst"])
    p.zet("glim/loopt", ["scoreboard players remove #glim_tijd wt.sys 1", f"execute if score #glim_tijd wt.sys matches ..0 run return run function wt:glim/einde", f"execute unless entity {MEE} run return run function wt:glim/weg",
                         f"scoreboard players set #n {TMP} 2", f"{O} #k {TMP} = #tik wt.sys", f"{O} #k {TMP} %= #n {TMP}", f"execute if score #k {TMP} matches 0 as @e[type=item_display,tag=wt.glimmer] run function wt:glim/stap"])


def speler(p):
    g = 93
    sc = lambda naam, kleur, doel=TMP: {"score": {"name": naam, "objective": doel}, "color": kleur}
    p.zet(f"baan/tik{BAAN}", [f"scoreboard players set #k {TMP} 0", f"execute on vehicle if entity @s[tag=wt.bezem] run scoreboard players set #k {TMP} 1", f"execute if score #k {TMP} matches 0 if score @s wt.klok matches -{AFTELLEN - 8}.. run return run function wt:glim/uit",
                               "execute if score @s wt.klok matches ..-1 run return run function wt:baan/aftellen", f"execute unless entity @s[{doos(-g, B.G, -g, 2 * g, 82, 2 * g)}] run return run function wt:glim/uit",
                               "execute if score #fase4 wt.sys matches 2 if entity @e[type=item_display,tag=wt.glimmer,tag=!wt.glimweg] run function wt:glim/wijs", "execute if score #fase4 wt.sys matches 1 run function wt:glim/toon"])
    p.zet("glim/wijs", ["execute anchored eyes positioned ^ ^ ^ facing entity @e[type=item_display,tag=wt.glimmer,limit=1] feet run particle dust{color:[1.,.85,.3],scale:.7} ^ ^-.5 ^3.5 .03 .03 .03 0 3 force @s",
                        "execute anchored eyes positioned ^ ^ ^ facing entity @e[type=item_display,tag=wt.glimmer,limit=1] feet run particle dust{color:[1.,.95,.6],scale:.5} ^ ^-.5 ^4.3 .02 .02 .02 0 2 force @s"])
    p.zet("glim/toon", [f"scoreboard players set #n {TMP} 20", f"{O} #a {TMP} = #glim_tijd wt.sys", f"{O} #a {TMP} /= #n {TMP}", "title @s actionbar " + j([{"text": GL["naam"] + "  ", "color": "light_purple"}, {"text": "★ ", "color": "gold"}, sc("@s", "yellow", "wt.punt"), {"text": "    ", "color": "white"}, sc("#a", "aqua"), {"text": " s", "color": "aqua"}])])
    p.zet("glim/uit", ["function wt:baan/gestopt", "function wt:glim/thuis"])
    p.zet("glim/thuis", [f"tp @s 0.5 {plein.GROND + 1} 19.5 180 0"])


def glimmer(p):
    """Gouden bol met twee vleugeltjes die op en neer gaan."""
    merk = '"minecraft:custom_model_data":{strings:["wt_glim"]}'
    vleugel = lambda k: (f'{{id:"minecraft:item_display",Tags:["wt.glimdeel","wt.vleugel{k}"],teleport_duration:2,interpolation_duration:2,brightness:{{sky:15,block:15}},view_range:3f,item:{{id:"minecraft:feather",count:1}},'
                         f"transformation:{{translation:[{num(.55 * (1 if k else -1))}f,.1f,0f],scale:[.9f,.9f,.9f],left_rotation:[0f,0f,{'-' if k else ''}.383f,.924f],right_rotation:[0f,0f,0f,1f]}}}}")
    p.zet("glim/maak", ["kill @e[tag=wt.glimdeel]", f'summon item_display 0.5 93 0.5 {{Tags:["wt.glimmer","wt.glimdeel"],teleport_duration:2,Glowing:1b,glow_color_override:16766720,view_range:4f,brightness:{{sky:15,block:15}},item:{{id:"minecraft:gold_block",count:1,components:{{{merk}}}}},'
                        f"transformation:{{translation:[0f,0f,0f],scale:[1f,1f,1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}},Passengers:[{vleugel(0)},{vleugel(1)}]}}",
                        f"execute store result score #glim_p wt.sys run random value 0..{PUNTEN - 1}"])
    p.zet("glim/stap", ["scoreboard players add #glim_p wt.sys 1", f"execute if score #glim_p wt.sys matches {PUNTEN}.. run scoreboard players set #glim_p wt.sys 0", "execute store result storage wt:glim i.i int 1 run scoreboard players get #glim_p wt.sys", "function wt:glim/haal with storage wt:glim i",
                        "execute if entity @s[tag=wt.glimweg] run return run function wt:glim/terug", "function wt:glim/zet with storage wt:glim q",
                        "execute at @s run particle dust{color:[1.,.85,.3],scale:1.3} ~ ~ ~ .08 .08 .08 0 2 force", "execute if score #fase8 wt.sys matches 0 at @s run particle end_rod ~ ~ ~ .1 .1 .1 .02 1 force",
                        *[f"execute if score #fase8 wt.sys matches {t} on passengers run data merge entity @s {{start_interpolation:0,interpolation_duration:3,transformation:{{scale:[.9f,{h}f,.9f]}}}}" for t, h in ((0, .9), (4, .35))],
                        "execute if score #fase40 wt.sys matches 0..1 at @s run playsound entity.bee.loop neutral @a[distance=..20] ~ ~ ~ .5 1.9",
                        f"execute at @s as @p[scores={{wt.baan={BAAN},wt.klok=0..}},distance=..{VANG}] at @s run function wt:glim/vang"])
    p.zet("glim/haal", "$data modify storage wt:glim q set from storage wt:glim pad[$(i)]")
    p.zet("glim/zet", "$tp @s $(x) $(y) $(z)")
    # na een vangst is hij drie seconden weg en komt hij ergens anders terug
    p.zet("glim/terug", ["scoreboard players remove @s wt.leeft 1", "execute if score @s wt.leeft matches 1.. run return 0", "tag @s remove wt.glimweg", "function wt:glim/zet with storage wt:glim q", "data merge entity @s {view_range:4f,Glowing:1b}", "execute on passengers run data merge entity @s {view_range:3f}",
                         "execute at @s run particle firework ~ ~ ~ .2 .2 .2 .15 25 force", f"execute as {MEE} at @s run playsound block.amethyst_block.resonate player @s ~ ~ ~ 1 1.6"])
    p.zet("glim/vang", ["scoreboard players add @s wt.punt 1", "scoreboard players add @s wt.glim 1", f"execute as {MEE} run tellraw @s " + j([{"selector": "@p"}, {"text": GL["gevangen"], "color": "gold"}]), "playsound entity.player.levelup player @s ~ ~ ~ .8 1.7", "particle firework ~ ~1 ~ .3 .3 .3 .2 40 force",
                         "execute if score @s wt.toren matches 1.. run function wt:ster/gepakt", "execute as @e[type=item_display,tag=wt.glimmer] run function wt:glim/verstop"])
    p.zet("glim/verstop", ["tag @s add wt.glimweg", "scoreboard players set @s wt.leeft 30", "data merge entity @s {view_range:0f,Glowing:0b}", "execute on passengers run data merge entity @s {view_range:0f}", f"scoreboard players set #n {TMP} {PUNTEN}", f"execute store result score #k {TMP} run random value 60..180", f"{O} #glim_p wt.sys += #k {TMP}", f"{O} #glim_p wt.sys %= #n {TMP}"])


def einde(p):
    p.zet("glim/weg", ["scoreboard players set #glim wt.sys 0", "kill @e[tag=wt.glimdeel]"])
    voor, na = GL["winnaar"].split("{naam}")
    p.zet("glim/einde", ["function wt:glim/weg", f"scoreboard players set #a {TMP} 0", f"execute as {MEE} if score @s wt.punt > #a {TMP} run {O} #a {TMP} = @s wt.punt",
                         f"execute as {MEE} if score #a {TMP} matches 1.. if score @s wt.punt = #a {TMP} run function wt:glim/wint", f"execute if score #a {TMP} matches 0 run tellraw {MEE} " + j({"text": GL["niemand"], "color": "yellow"}),
                         f"execute as {MEE} run function wt:glim/klaar"])
    p.zet("glim/wint", ["tellraw @a " + j([{"text": voor, "color": "gold"}, {"selector": "@s"}, {"text": na, "color": "gold"}, {"score": {"name": "@s", "objective": "wt.punt"}, "color": "yellow"}, {"text": "!", "color": "gold"}])]
          + ["execute if score @s wt.toren matches 1.. run function wt:ster/gepakt"] * GL["prijs_winnaar"])
    p.zet("glim/klaar", ["function wt:baan/weg", "function wt:glim/thuis", "title @s times 5 50 15", "title @s subtitle " + j([{"text": "★ ", "color": "gold"}, {"score": {"name": "@s", "objective": "wt.punt"}, "color": "yellow"}]), "title @s title " + j({"text": GL["einde"].rstrip("."), "color": "light_purple"}),
                         "execute at @s run playsound ui.toast.challenge_complete player @s ~ ~ ~ .6 1.2", "execute at @s run " + vuurwerk("~2 ~3 ~-2", 0, 14)])


if __name__ == "__main__":
    print("snelheid van de Glimmer:", round(controle(), 2), "blokken per tik")
