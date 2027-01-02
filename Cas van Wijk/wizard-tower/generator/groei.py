"""Familiars die groeien: wie met een dier rondloopt, laat het groter worden, glanzen en trucjes leren.

Elk dier heeft per speler zijn eigen punten (wt.g1 t/m wt.g30): een punt is tien gelopen blokken. Daaruit volgt het niveau
(wt.dlvl, 1 t/m 5) van het dier dat nu meezweeft. Lopen en rennen tellen; stilstaan en vliegen niet.
"""
import dierontwerp
from ascensie import O
from eco import S
from pak import TMP, TORENS, j, num

F = S["familiars"]
G = F["groei"]
NIVEAUS = len(G["namen"])
DREMPEL = [n // 10 for n in G["blokken"]]
AANTAL = len(F["dier"])
SCORES = [f"g{i}" for i in range(1, AANTAL + 1)] + ["gl", "dlvl"]
NR_TRUC = 131
DUUR = {1: 24, 2: 40, 3: 40, 4: 60}          # tikken per trucje: pirouette, rondje, sterrenregen, schat
LOOPT = ["walk", "sprint"]


def maat(n):
    return G["maat"][n - 1]


def naast(n, h):
    """Plek naast de speler; een groter dier blijft wat verder weg."""
    return f"positioned ^{num(round(-1.15 - .3 * (maat(n) - 1), 2))} ^{num(h)} ^{num(round(.35 + .45 * (maat(n) - 1), 2))}"


def kroon(blokken):
    """Kroontje bovenop het breedste stuk in het midden."""
    top, z = max((y + h, z) for _, x, y, z, b, h, d in blokken if abs(x) < 1.5 and b >= 4.4)
    return [("gold_block", 0, top - .2, z, 4.6, 1.3, 3.4), *[("gold_block", x, top + 1.1, z + .6, 1, 1.5 if x else 2.1, 1) for x in (-1.8, 0, 1.8)], ("redstone_block", 0, top + .1, z + 1.7, 1, .8, .3)]


def blokken(i, n):
    b = dierontwerp.NAMEN[F["dier"][i]["naam"]]()
    return b + (kroon(b) if n == NIVEAUS else [])


def maak(p):
    assert len(G["blokken"]) == len(G["maat"]) == len(G["bonus"]) == NIVEAUS == 5 and G["blokken"] == sorted(G["blokken"]) and len(G["trucjes"]) == 4
    niveau(p)
    groeien(p)
    trucjes(p)


def niveau(p):
    # #g = punten -> #lv = niveau en #over = zoveel blokken nog lopen
    p.zet("dier/reken", [f"scoreboard players set #lv {TMP} 1", *[f"execute if score #g {TMP} matches {DREMPEL[n - 1]}.. run scoreboard players set #lv {TMP} {n}" for n in range(2, NIVEAUS + 1)], f"scoreboard players set #over {TMP} 0",
                         *[f"execute if score #lv {TMP} matches {n} run scoreboard players set #over {TMP} {DREMPEL[n]}" for n in range(1, NIVEAUS)], f"execute unless score #lv {TMP} matches {NIVEAUS} run {O} #over {TMP} -= #g {TMP}", f"{O} #over {TMP} *= #10 wt.sys",
                         f"scoreboard players set #xb {TMP} 0", *[f"execute if score #lv {TMP} matches {n} run scoreboard players set #xb {TMP} {b}" for n, b in enumerate(G["bonus"], 1) if b]])
    p.zet("dier/punten", ["scoreboard players add @s wt.g$(i) 0", f"{O} #g {TMP} = @s wt.g$(i)"])
    p.zet("dier/welk", ["execute store result storage wt:tmp dn.i int 1 run scoreboard players get @s wt.dier"])
    p.zet("dier/niveau", ["execute unless score @s wt.dier matches 1.. run return 0", "function wt:dier/welk", "function wt:dier/punten with storage wt:tmp dn", "function wt:dier/reken", f"{O} @s wt.dlvl = #lv {TMP}",
                          *[f"execute if score @s wt.dier matches {i} run scoreboard players set @s wt.dbonus {d['bonus']}" for i, d in enumerate(F["dier"], 1)], f"{O} @s wt.dbonus += #xb {TMP}"])


def groeien(p):
    op = [f"{O} #k {TMP} {'=' if n == 0 else '+='} @s wt.{q}" for n, q in enumerate(LOOPT)] + [f"scoreboard players set @s wt.{q} 0" for q in LOOPT]
    # elke twee seconden, als de speler
    p.zet("dier/groei", [*op, "execute unless score @s wt.dier matches 1.. run return 0", f"{O} @s wt.gl += #k {TMP}", f"{O} #k {TMP} = @s wt.gl", f"{O} #k {TMP} /= #1000 wt.sys", f"{O} @s wt.gl %= #1000 wt.sys",
                         f"execute if score #k {TMP} matches 1.. run function wt:dier/groei2"])
    p.zet("dier/groei2", ["function wt:dier/welk", "function wt:dier/punt_erbij with storage wt:tmp dn", f"{O} #oud {TMP} = @s wt.dlvl", "function wt:dier/niveau", f"execute if score @s wt.dlvl > #oud {TMP} run function wt:dier/gegroeid"])
    p.zet("dier/punt_erbij", f"{O} @s wt.g$(i) += #k {TMP}")
    naam = [f"execute if score @s wt.dier matches {i} run data merge storage wt:tmp " + j({"dn": {"naam": d["naam"], "kleur": F["soorten"][d["soort"]]["kleur"]}}) for i, d in enumerate(F["dier"], 1)]
    voor, na = G["gegroeid"].split("{naam}")
    p.zet("dier/gegroeid", [*naam, *[f"execute if score @s wt.dlvl matches {n} run data merge storage wt:tmp " + j({"dn": {"rang": q, "nr": n}}) for n, q in enumerate(G["namen"], 1)], "function wt:dier/meld with storage wt:tmp dn",
                            *[f"execute if score @s wt.dlvl matches {n + 1} run tellraw @s " + j([{"text": G["nieuw_trucje"], "color": "gray"}, {"text": q, "color": "aqua"}]) for n, q in enumerate(G["trucjes"], 1)],
                            "function wt:dier/weg", "particle totem_of_undying ~ ~1.5 ~ .5 .7 .5 .3 50 normal", "playsound ui.toast.challenge_complete player @s ~ ~ ~ .6 1.5", "playsound entity.allay.ambient_with_item player @s ~ ~ ~ 1 1.4",
                            f"scoreboard players set @s wt.truc -40"])
    p.zet("dier/meld", ['title @s times 5 45 15', 'title @s subtitle {"text":"$(naam) ★$(nr)","color":"$(kleur)"}', "title @s title " + j({"text": G["titel"], "color": "gold"}),
                        "tellraw @s " + j([{"text": voor, "color": "light_purple"}, {"text": "$(naam)", "color": "$(kleur)", "bold": True}, {"text": na, "color": "light_purple"}, {"text": "$(rang) (★$(nr))", "color": "gold"}]),
                        f"execute if score @s wt.dlvl matches {NIVEAUS} run tellraw @a[distance=.1..] " + j([{"selector": "@s"}, {"text": G["ander"], "color": "gray"}, {"text": "$(naam)", "color": "$(kleur)"}])])


def trucjes(p):
    """wt.truc telt af tijdens een trucje; onder nul wacht hij nog even. wt.tsoort = welk trucje."""
    p.zet("dier/doe_truc", ["execute unless score @s wt.dier matches 1.. run return 0", "execute unless score @s wt.dlvl matches 2.. run return run title @s actionbar " + j({"text": G["te_jong"], "color": "yellow"}), "execute if score @s wt.truc matches 1.. run return 0", "function wt:dier/truc_start"])
    p.zet("dier/truc_start", [f"execute if score @s wt.dlvl matches {n} store result score @s wt.tsoort run random value 1..{n - 1}" for n in range(2, NIVEAUS + 1)] + [f"execute if score @s wt.tsoort matches {n} run scoreboard players set @s wt.truc {d}" for n, d in DUUR.items()])
    for t in TORENS:
        baas = f"@e[type=item_display,tag=wt.dw{t},limit=1]"
        p.zet(f"t{t}/truc", ["scoreboard players remove @s wt.truc 1"] + [f"execute if score @s wt.tsoort matches {n} run function wt:t{t}/truc{n}" for n in DUUR] + [f"execute if score @s wt.truc matches 0 as {baas} run function wt:dier/truc_af"])
        op = lambda n, a: f"execute if score @s wt.truc matches {a} "
        d = DUUR[1]
        p.zet(f"t{t}/truc1", [op(1, d - 1) + f"as {baas} run function wt:dier/truc_los", *[f"execute if score @s wt.dlvl matches {n} if score @s wt.truc matches {a} rotated ~ 0 {naast(n, h)} run tp {baas} ~ ~ ~" for n in range(2, 6) for a, h in ((f"{d // 2}..", 1.9), (f"..{d // 2 - 1}", 1.35))],
                              f"execute as {baas} on passengers rotated as @s run rotate @s ~30 0", op(1, d - 2) + "run playsound entity.allay.item_given player @a[distance=..16] ~ ~ ~ .8 1.6", f"execute if score #fase4 wt.sys matches 0 at {baas} run particle cloud ~ ~.2 ~ .2 .05 .2 .02 1 normal"])
        d = DUUR[2]
        p.zet(f"t{t}/truc2", [op(2, d - 1) + f"rotated ~-60 0 as {baas} run rotate @s ~ 0", op(2, d - 1) + f"as {baas} run data modify entity @s teleport_duration set value 2", f"execute as {baas} rotated as @s rotated ~9 0 positioned ^ ^1.5 ^2.4 run tp @s ~ ~ ~ ~ 0",
                              f"execute as {baas} at @s on passengers if entity @s[type=item_display] run rotate @s ~90 0", f"execute at {baas} run particle end_rod ~ ~.2 ~ .06 .06 .06 .005 1 normal", f"execute if score #fase10 wt.sys matches 0 run playsound entity.parrot.fly player @a[distance=..16] ~ ~ ~ .7 1.4"])
        d = DUUR[3]
        p.zet(f"t{t}/truc3", [f"execute if score @s wt.truc matches {d // 2 - 4}.. rotated ~ 0 positioned ^ ^3.3 ^.6 run tp {baas} ~ ~ ~", op(3, d // 2) + f"at {baas} run function wt:dier/knal",
                              *[f"execute if score @s wt.dlvl matches {n} if score @s wt.truc matches ..{d // 2 - 5} rotated ~ 0 {naast(n, 1.35)} run tp {baas} ~ ~ ~" for n in range(4, 6)], f"execute if score @s wt.truc matches {d // 2}.. at {baas} run particle firework ~ ~ ~ .1 .1 .1 .02 1 normal"])
        d = DUUR[4]
        p.zet(f"t{t}/truc4", [f"execute if score @s wt.truc matches {d - 12}.. rotated ~ 0 positioned ^ ^1.6 ^2.6 run tp {baas} ~ ~ ~", f"execute if score @s wt.truc matches {d - 34}..{d - 13} rotated ~ 0 positioned ^ ^-.2 ^2.6 run tp {baas} ~ ~ ~",
                              f"execute if score @s wt.truc matches {d - 34}..{d - 16} rotated ~ 0 positioned ^ ^ ^2.6 run particle block{{block_state:\"minecraft:dirt\"}} ~ ~.1 ~ .2 .05 .2 0 3 normal", f"execute if score @s wt.truc matches {d - 34}..{d - 16} if score #fase4 wt.sys matches 0 run playsound block.rooted_dirt.break player @a[distance=..16] ~ ~ ~ .8 1.2",
                              f"execute if score @s wt.truc matches ..{d - 35} rotated ~ 0 {naast(5, 1.45)} run tp {baas} ~ ~ ~", op(4, d - 36) + "run function wt:dier/schat"])
    p.zet("dier/truc_los", ["execute on passengers if entity @s[type=block_display] run data merge entity @s {billboard:\"fixed\",teleport_duration:1}"])
    p.zet("dier/truc_af", ["execute on passengers if entity @s[type=block_display] run data merge entity @s {billboard:\"vertical\",teleport_duration:0}", "execute on passengers if entity @s[type=block_display] run rotate @s 0 0", "data modify entity @s teleport_duration set value 7"])
    p.zet("dier/knal", ["particle firework ~ ~.3 ~ .1 .1 .1 .17 45 normal", "particle end_rod ~ ~.3 ~ .1 .1 .1 .12 20 normal", "particle totem_of_undying ~ ~.3 ~ .1 .1 .1 .35 25 normal", "playsound entity.firework_rocket.large_blast player @a[distance=..24] ~ ~ ~ .6 1.5", "playsound block.amethyst_block.chime player @a[distance=..24] ~ ~ ~ 1 1.6"])
    # de schat: hoogstens eens in de zoveel minuten echt geld, anders gewoon een mooi steentje
    p.zet("dier/schat", ["playsound entity.item.pickup player @a[distance=..16] ~ ~ ~ 1 1.3", "particle wax_on ~ ~1.4 ~ .4 .4 .4 1 14 normal", f"execute if score @s wt.tschat > #tik wt.sys run return run title @s actionbar " + j({"text": G["steentje"], "color": "aqua"}),
                         "execute unless score @s wt.toren matches 1.. run return 0", f"{O} @s wt.tschat = #tik wt.sys", f"scoreboard players add @s wt.tschat {G['schat_minuten'] * 1200}", "function wt:ster/gepakt",
                         "title @s actionbar " + j([{"text": G["schat"], "color": "yellow"}, {"storage": "wt:f", "nbt": "uit", "interpret": True, "color": "white"}, {"text": " " + S["teksten"]["munten"], "color": "yellow"}]), "scoreboard players set @s wt.meld 8"])


def glans(t):
    """Regels voor t{t}/dier: vanaf niveau 3 sprankelt hij, en wie hoog genoeg is doet af en toe vanzelf een trucje."""
    baas = f"@e[type=item_display,tag=wt.dw{t},limit=1]"
    return [f"execute if score @s wt.dlvl matches 3.. if score #fase10 wt.sys matches {t % 10} at {baas} run particle wax_off ~ ~.35 ~ .22 .25 .22 1 1 normal", f"execute if score @s wt.dlvl matches 4.. if score #fase20 wt.sys matches {t + 9} at {baas} run particle end_rod ~ ~.35 ~ .25 .3 .25 .004 1 normal",
            f"execute if score @s wt.dlvl matches 5.. if score #fase20 wt.sys matches {t} at {baas} run particle totem_of_undying ~ ~.5 ~ .2 .2 .2 .06 2 normal", f"execute if score @s wt.truc matches ..-1 run scoreboard players add @s wt.truc 1",
            f"execute if score @s wt.dlvl matches 2.. if score #fase40 wt.sys matches {4 * t + 2} unless score @s wt.truc matches 1.. unless score @s wt.baan matches 1.. store result score @s wt.tsoort run random value 1..{round(G['trucje_seconden'] / 2)}",
            f"execute if score @s wt.dlvl matches 2.. if score #fase40 wt.sys matches {4 * t + 2} unless score @s wt.truc matches 1.. unless score @s wt.baan matches 1.. if score @s wt.tsoort matches 1 run function wt:dier/truc_start"]


def menu_regels(i, d, kleur, wat):
    """Knop voor een dier dat je hebt: met niveau, bonus en hoe ver hij nog moet lopen."""
    return "function wt:dier/knop " + j({"i": i, "nr": 100 + i, "naam": d["naam"], "kleur": kleur, "wat": wat, "b": d["bonus"]})


def menu(p):
    p.zet("dier/knop", ["function wt:dier/punten {i:$(i)}", "function wt:dier/reken", 'data modify storage wt:tmp fk set value {nr:$(nr),naam:"$(naam)",kleur:"$(kleur)",wat:"$(wat)",voor:"",nog:""}', f"scoreboard players add #xb {TMP} $(b)", f"execute store result storage wt:tmp fk.b int 1 run scoreboard players get #xb {TMP}",
                        f"execute store result storage wt:tmp fk.lv int 1 run scoreboard players get #lv {TMP}", f"execute store result storage wt:tmp fk.over int 1 run scoreboard players get #over {TMP}", 'execute if score @s wt.dier matches $(i) run data modify storage wt:tmp fk.voor set value "✔ "',
                        *[f"execute if score #lv {TMP} matches {n} run data modify storage wt:tmp fk.rang set value {j(q)}" for n, q in enumerate(G["namen"], 1)], f"execute if score #lv {TMP} matches ..{NIVEAUS - 1} run function wt:dier/knop_nog with storage wt:tmp fk", "function wt:dier/knop2 with storage wt:tmp fk"])
    p.zet("dier/knop_nog", 'data modify storage wt:tmp fk.nog set value "' + G["nog"].replace("{blokken}", "$(over)") + '"')
    p.zet("dier/knop2", 'data modify storage wt:menu a append value {label:{text:"$(voor)$(naam) ★$(lv) +$(b)%",color:"$(kleur)"},tooltip:{text:"$(wat), $(rang)$(nog)"},width:120,action:{type:"minecraft:run_command",command:"trigger wt.menu set $(nr)"}}')
