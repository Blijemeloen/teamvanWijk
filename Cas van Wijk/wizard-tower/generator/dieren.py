"""Familiars: vinden, kiezen, meezweven en een klein beetje extra geld."""
import dierontwerp
import feniksmodel
from ascensie import O
from eco import S
from pak import T, TMP, TORENS, j, num
from straalvormen import vuur

F = S["familiars"]
DIEREN, SOORTEN = F["dier"], F["soorten"]
AANTAL = len(DIEREN)
FENIKS = [d["naam"] for d in DIEREN].index("Feniks") + 1        # de enige met een echt model: veren, en vleugels die slaan
GROOT = .6


def soort(d):
    return SOORTEN[d["soort"]]


def blokjes(i):
    """Passagiers van een onzichtbaar voorwerp: zo zweven alle blokjes samen mee, met hun gezicht naar de kijker."""
    d = DIEREN[i]
    licht = ",brightness:{sky:15,block:15}"                        # anders wordt groen bruin in de schemering
    uit = []
    for blok, x, y, z, b, h, diep in dierontwerp.NAMEN[d["naam"]]():
        t, s = [(x - b / 2) / 20, y / 20, (z - diep / 2) / 20], [b / 20, h / 20, diep / 20]
        f = lambda v: ",".join(f"{num(q)}f" for q in v)
        uit.append(f'{{id:"minecraft:block_display",Tags:["wt.dnieuw"],billboard:"vertical",view_range:.5f{licht},block_state:{{id:"minecraft:{blok}"}},'
                   f"transformation:{{translation:[{f(t)}],scale:[{f(s)}],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}")
    return ",".join(uit)


def naam(d, **m):
    return {"text": d["naam"], "color": soort(d)["kleur"], **m}


def maak(p):
    assert AANTAL == 30 and sum(s["kans"] for s in SOORTEN.values()) == 1000
    assert all(1 <= d["bonus"] <= 10 and d["naam"] in dierontwerp.NAMEN for d in DIEREN)
    for i, d in enumerate(DIEREN, 1):
        stukken = ",".join(feniksmodel.delen(GROOT, '"wt.dnieuw"', 3, zicht=".6f")) if i == FENIKS else blokjes(i - 1)
        p.zet(f"dier/maak{i}", f'summon item_display ~ ~1 ~ {{Tags:["wt.dnieuw","wt.dbaas"],teleport_duration:{4 if i == FENIKS else 7},Passengers:[{stukken}]}}')
    # de feniks vliegt echt: hij kijkt waar jij kijkt en slaat zijn vleugels een keer per seconde
    for f in range(4):
        p.zet(f"dier/slag{f}", feniksmodel.slag(f, GROOT, 5))
    p.zet("dier/maak", [f"execute if score @s wt.dier matches {i} run return run function wt:dier/maak{i}" for i in range(1, AANTAL + 1)])

    # meezweven: naast de speler, en rustig op en neer
    for t in TORENS:
        plek = lambda h: f"rotated ~ 0 positioned ^-1.15 ^{h} ^.35 run tp @e[type=item_display,tag=wt.dw{t},limit=1] ~ ~ ~"
        baas = f"@e[type=item_display,tag=wt.dw{t},limit=1]"
        p.zet(f"t{t}/feniks", [f"execute if score #fase40 wt.sys matches {4 * t} run function wt:t{t}/dier_kijk", f"execute rotated ~ 0 positioned ^-1.75 ^1.5 ^1.3 run tp {baas} ~ ~ ~ ~ 0", f"execute as {baas} at @s on passengers run rotate @s ~ 0",
                               *[f"execute if score #fase20 wt.sys matches {5 * f} as {baas} run function wt:dier/slag{f}" for f in range(4)], f"execute if score #fase10 wt.sys matches 3 at {baas} run {vuur('^ ^ ^-.5', .18, 1, .6)}"])
        p.zet(f"t{t}/dier", [f"execute if score @s wt.dier matches {FENIKS} run return run function wt:t{t}/feniks", "execute if score #fase40 wt.sys matches ..19 " + plek(1.25), "execute if score #fase40 wt.sys matches 20.. " + plek(1.45),
                             f"execute if score #fase40 wt.sys matches {4 * t} run function wt:t{t}/dier_kijk"])
        p.zet(f"t{t}/dier_kijk", [f"execute store result score #k {TMP} if entity @e[type=item_display,tag=wt.dw{t}]", f"execute if score #k {TMP} matches 1 if entity @e[type=item_display,tag=wt.dw{t},distance=..12] run return 0",
                                  f"kill @e[tag=wt.d{t}]", "function wt:dier/maak", f"tag @e[tag=wt.dbaas] add wt.dw{t}", f"tag @e[tag=wt.dnieuw] add wt.d{t}", "tag @e[tag=wt.dbaas] remove wt.dbaas", "tag @e[tag=wt.dnieuw] remove wt.dnieuw",
                                  "particle end_rod ~ ~1.5 ~ .4 .4 .4 .03 12 normal"])
    p.zet("dier/weg", [f"execute if score @s wt.toren matches {t} run kill @e[tag=wt.d{t}]" for t in TORENS])
    p.zet("dier/opruimen", [f"execute unless entity @a[scores={{wt.toren={t},wt.dier=1..}}] run kill @e[tag=wt.d{t}]" for t in TORENS])

    # vinden
    r, nr, op = [f"execute store result score #r {TMP} run random value 1..1000"], 1, 0
    for s, info in SOORTEN.items():
        n = sum(d["soort"] == s for d in DIEREN)
        assert all(d["soort"] == s for d in DIEREN[nr - 1:nr - 1 + n]), "zet de familiars op volgorde van soort"
        r.append(f"execute if score #r {TMP} matches {op + 1}..{op + info['kans']} store result score #d {TMP} run random value {nr}..{nr + n - 1}")
        nr, op = nr + n, op + info["kans"]
    p.zet("dier/rol", r + [f"execute if score #d {TMP} matches {i} run scoreboard players set #m {TMP} {2 ** (i - 1)}" for i in range(1, AANTAL + 1)] + ["function wt:dier/heeft"])
    p.zet("dier/heeft", [f"scoreboard players set #n {TMP} 2", f"{O} #k {TMP} = @s wt.dieren", f"{O} #k {TMP} /= #m {TMP}", f"{O} #k {TMP} %= #n {TMP}"])
    p.zet("dier/vind", ["execute unless score @s wt.toren matches 1.. run return 0", "scoreboard players add @s wt.dieren 0", "function wt:dier/rol",
                        f"execute if score #k {TMP} matches 1 run function wt:dier/rol",            # dubbel: een keer opnieuw
                        "execute at @s run function wt:dier/krijg"])
    p.zet("dier/krijg", [f"execute if score #d {TMP} matches {i} run return run function wt:dier/krijg{i}" for i in range(1, AANTAL + 1)])
    for i, d in enumerate(DIEREN, 1):
        dubbel = T["familiar_dubbel"].split("{naam}")
        p.zet(f"dier/krijg{i}", [
            f"execute if score #k {TMP} matches 1 run tellraw @s " + j([{"text": dubbel[0], "color": "gray"}, naam(d), {"text": dubbel[1], "color": "gray"}]),
            f"execute if score #k {TMP} matches 1 run return run function wt:ster/gepakt",
            f"{O} @s wt.dieren += #m {TMP}", "scoreboard players add @s wt.dtel 1", "tellraw @s " + j([{"text": T["familiar_gevonden"], "color": "light_purple"}, naam(d, bold=True), {"text": f" ({d['soort']}, +{d['bonus']}% {T['munten']})", "color": soort(d)["kleur"]}]),
            "tellraw @a[distance=.1..] " + j([{"selector": "@s"}, {"text": T["familiar_ander"], "color": "gray"}, naam(d)]),
            f"execute unless score @s wt.dier matches 1.. run function wt:dier/kies{i}",
            "particle totem_of_undying ~ ~1.5 ~ .5 .7 .5 .3 60 normal", "playsound ui.toast.challenge_complete player @s ~ ~ ~ .6 1.3", "playsound entity.allay.ambient_with_item player @s ~ ~ ~ 1 1.2"])
        p.zet(f"dier/kies{i}", [f"scoreboard players set #m {TMP} {2 ** (i - 1)}", "function wt:dier/heeft", f"execute unless score #k {TMP} matches 1 run return 0", "function wt:dier/weg",
                                f"scoreboard players set @s wt.dier {i}", f"scoreboard players set @s wt.dbonus {d['bonus']}"])
    p.zet("dier/geen", ["function wt:dier/weg", "scoreboard players set @s wt.dier 0", "scoreboard players set @s wt.dbonus 0"])
    p.zet("dier/minuut", [f"execute store result score #r {TMP} run random value 1..1000", f"execute if score #r {TMP} matches ..{F['minuut_kans']} run function wt:dier/vind"])
    p.zet("dier/ster", [f"execute store result score #r {TMP} run random value 1..1000", f"execute if score #r {TMP} matches ..{F['ster_kans']} run function wt:dier/vind"])
    p.zet("admin/familiar", ["execute as @a[scores={wt.toren=1..}] run function wt:dier/vind"])

    # bonus op alles wat binnenkomt; wat kleiner is dan een munt wordt onthouden in wt.drest
    p.zet("speler/verdien3", [
        f"{O} #xh {TMP} = #ih {TMP}", f"{O} #xh {TMP} *= @s wt.dbonus", f"{O} #xr {TMP} = #xh {TMP}", f"{O} #xh {TMP} /= #100 wt.sys", f"{O} #xr {TMP} %= #100 wt.sys", f"{O} #xr {TMP} *= #10000000 wt.sys",
        f"{O} #xl {TMP} = #il {TMP}", f"{O} #xl {TMP} /= #100 wt.sys", f"{O} #xl {TMP} *= @s wt.dbonus",
        f"{O} #xk {TMP} = #il {TMP}", f"{O} #xk {TMP} %= #100 wt.sys", f"{O} #xk {TMP} *= @s wt.dbonus", f"{O} @s wt.drest += #xk {TMP}",
        f"{O} #xk {TMP} = @s wt.drest", f"{O} @s wt.drest %= #100 wt.sys", f"{O} #xk {TMP} /= #100 wt.sys",
        f"{O} #ih {TMP} += #xh {TMP}", f"{O} #il {TMP} += #xl {TMP}", f"execute if score #il {TMP} matches 1000000000.. run function wt:getal/over",
        f"{O} #il {TMP} += #xr {TMP}", f"{O} #il {TMP} += #xk {TMP}", f"execute if score #il {TMP} matches 1000000000.. run function wt:getal/over"])


def menu(p):
    """Het lijstje in het Toverboek: bekende dieren zijn knoppen, de rest staat er als ??? bij."""
    r = ["data modify storage wt:menu a set value []", "scoreboard players add @s wt.dieren 0", f"scoreboard players set #n {TMP} 2"]
    for i, d in enumerate(DIEREN, 1):
        wat = f"{d['soort'].capitalize()}, +{d['bonus']}% {T['munten']}"
        knop = lambda voor: j({"label": {"text": f"{voor}{d['naam']} +{d['bonus']}%", "color": soort(d)["kleur"]}, "tooltip": {"text": wat}, "width": 120, "action": {"type": "minecraft:run_command", "command": f"trigger wt.menu set {100 + i}"}})
        r += [f"{O} #k {TMP} = @s wt.dieren", f"scoreboard players set #m {TMP} {2 ** (i - 1)}", f"{O} #k {TMP} /= #m {TMP}", f"{O} #k {TMP} %= #n {TMP}",
              f"execute if score #k {TMP} matches 1 unless score @s wt.dier matches {i} run data modify storage wt:menu a append value {knop('')}",
              f"execute if score #k {TMP} matches 1 if score @s wt.dier matches {i} run data modify storage wt:menu a append value {knop('✔ ')}",
              f"execute if score #k {TMP} matches 0 run data modify storage wt:menu a append value " + j({"label": {"text": T["onbekend"], "color": "dark_gray"}, "tooltip": {"text": wat, "color": "gray"}, "width": 120})]
    r += ["data modify storage wt:menu a append value " + j({"label": {"text": T["familiar_geen"], "color": "gray"}, "width": 120, "action": {"type": "minecraft:run_command", "command": "trigger wt.menu set 100"}}),
          "data modify storage wt:menu titel set value " + j("Familiars"), "data modify storage wt:menu uitleg set value " + j(T["familiar_uitleg"]), "data modify storage wt:menu kolommen set value 3", "function wt:menu/toon with storage wt:menu"]
    p.zet("menu/familiars", r)
