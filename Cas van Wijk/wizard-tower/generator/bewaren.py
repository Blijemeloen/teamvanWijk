"""Wat je gespeeld hebt hoort bij jou en niet bij een toren.

Wie weggaat neemt alles mee: niveaus en etages gaan naar scores op zijn naam en de toren wordt weer leeg en vrij.
Wie terugkomt kiest een vrije toren, welke kleur ook, en die bouwt zich op uit die scores. Zolang iemand er is, is de
toren zelf de enige waarheid; de scores op naam worden pas bij het weggaan geschreven. Per etage is dat een getal:
zeven machines met niveau 0 tot 5, als cijfers in het zestallig stelsel.
"""
import plein
import versiering
from pak import NF, T, TMP, TORENS, j, plek

O = "scoreboard players operation"
VAKKEN = [f"e{f}" for f in range(1, NF + 1)]
RUST = 120                   # zoveel tikken na het laden blijft alles staan, zodat de hele wereld er eerst is


def tik_regels():
    """Elke toren wordt tweeenhalf keer per seconde bekeken: is de eigenaar er nog?"""
    return ["execute if score #rust wt.sys matches 1.. run scoreboard players remove #rust wt.sys 1"] + [
        f"execute if score #fase8 wt.sys matches {t - 1} if score #t{t} wt.bezet matches 1 unless score #rust wt.sys matches 1.. unless entity @a[scores={{wt.toren={t}}}] "
        f"if data storage wt:sys torens.t{t}.naam run function wt:toren/vertrek with storage wt:sys torens.t{t}" for t in TORENS]


def maak(p, speler):
    for t in TORENS:
        per_toren(p, t)
    vertrekken(p)
    terugkomen(p)
    namen(p, speler)


def per_toren(p, t):
    lvl = lambda f, m: f"#t{t}.f{f}.m{m} wt.lvl"
    r = []
    for f, vak in enumerate(VAKKEN, 1):
        r.append(f"scoreboard players set #{vak} {TMP} 0")
        for m in range(6, -1, -1):
            r += [f"{O} #{vak} {TMP} *= #6 wt.sys", f"{O} #{vak} {TMP} += {lvl(f, m)}"]
    p.zet(f"t{t}/pak_in", r)
    r = [f"{O} #t{t} wt.etages = @s wt.etages"]
    for f, vak in enumerate(VAKKEN, 1):
        r.append(f"{O} #k {TMP} = @s wt.{vak}")
        for m in range(7):
            r += [f"{O} {lvl(f, m)} = #k {TMP}", f"{O} {lvl(f, m)} %= #6 wt.sys", f"{O} #k {TMP} /= #6 wt.sys"]
    p.zet(f"t{t}/pak_uit", r)
    hoog = plek(t, 0, plein.GROND + 9, 0)
    p.zet(f"t{t}/pof", [f"particle end_rod {hoog} 6 7 6 .06 160 force", f"particle witch {hoog} 6 6 6 0 120 force", f"playsound block.amethyst_block.resonate block @a[distance=0..] {hoog} 1.6 .7"])


def vertrekken(p):
    # aanroepen met storage wt:sys torens.t<nummer>: daar staan t, naam en uuid van de eigenaar
    p.zet("toren/bewaar", ["$function wt:t$(t)/pak_in"] + [f"${O} $(naam) wt.{vak} = #{vak} {TMP}" for vak in VAKKEN] + [f"${O} $(naam) wt.etages = #t$(t) wt.etages"])
    p.zet("toren/vertrek", [
        # viel de server uit, dan weet het spel niet dat hij weg was; zo krijgt hij bij het terugkomen toch zijn welkom
        "$execute unless entity @a[scores={wt.toren=$(t)}] run scoreboard players set $(naam) wt.weg 1",
        "function wt:speler/vol", f"{O} #vol {TMP} = #k {TMP}",
        "$function wt:toren/bewaar with storage wt:sys torens.t$(t)", "$function wt:toren/inschrijven {t:$(t)}",
        "$execute unless score $(naam) wt.e1 matches 1.. run return 0",          # bewaren mislukt? dan blijft de toren staan
        "$execute as @a[scores={wt.toren=$(t)}] run function wt:speler/toren_kwijt", "$scoreboard players set $(naam) wt.toren 0", "$team leave $(naam)",
        "$function wt:toren/vrij {t:$(t)}", "$function wt:t$(t)/pof",
        f"$execute if score #vol {TMP} matches {len(TORENS)} run function wt:bezoeker/vrij$(t)"])
    p.zet("toren/vrij", [
        "$function wt:t$(t)/naar_buiten", "$scoreboard players add #t$(t) wt.gen 1", *[f"$scoreboard players set #t$(t) wt.{o} 0" for o in ("bezet", "asc", *versiering.SCORE.values(), "vproef", "trof")],
        '$team modify wt.t$(t) prefix ""', "$kill @e[tag=wt.d$(t)]", "$data remove storage wt:sys torens.t$(t)", "$scoreboard players reset wt-toren-$(t) wt.top",
        "$function wt:t$(t)/leegmaken", "$function wt:t$(t)/herbouw"])
    # de eigenaar is er nog, maar zijn toren is vrijgemaakt; wie net inlogt hoort het in speler/weer
    p.zet("speler/toren_kwijt", ["scoreboard players set @s wt.toren 0", "team leave @s", "execute unless score @s wt.weg matches 1.. run tellraw @s " + j({"text": T["toren_kwijt"], "color": "yellow"})])


def terugkomen(p):
    had = "execute if score @s wt.e1 matches 1.. run tellraw @s "
    p.zet("speler/weer", [
        "execute in minecraft:overworld run tp @s 0.5 64 19.5 180 0", "function wt:speler/vol",
        f"execute if score #k {TMP} matches {len(TORENS)} run function wt:bezoeker/welkom",
        f"execute if score #k {TMP} matches {len(TORENS)} run return run {had}" + j({"text": T["bezet_bewaard"], "color": "green"}),
        "title @s times 10 60 20", "title @s subtitle " + j({"text": T["weer_onder"], "color": "white"}), "title @s title " + j({"text": T["weer"], "color": "gold"}),
        had + j({"text": T["weer_uitleg"], "color": "light_purple"}),
        "execute unless score @s wt.e1 matches 1.. run tellraw @s " + j({"text": T["welkom"][1], "color": "white"})])


def namen(p, speler):
    """Lijst van wie hier ooit een toren had, op uuid, zodat ook een nieuwe spelersnaam alles terugkrijgt."""
    p.zet("toren/inschrijven", ["$data modify storage wt:sys torens.t$(t).kleur set from storage wt:const t$(t).kleur", "$function wt:speler/inschrijven with storage wt:sys torens.t$(t)"])
    p.zet("speler/inschrijven", [
        "$execute unless data storage wt:sys spelers[{uuid:$(uuid)}] run data modify storage wt:sys spelers append value {uuid:$(uuid)}",
        '$data modify storage wt:sys spelers[{uuid:$(uuid)}].naam set value "$(naam)"',
        '$data modify storage wt:sys spelers[{uuid:$(uuid)}].regel set value {text:"$(naam)",color:"$(kleur)"}'])
    p.zet("speler/is_zelf", ['$execute if entity @s[name="$(naam)"] run return 1', "return fail"])
    p.zet("speler/zoek", ["$data modify storage wt:tmp ik.naam set from storage wt:sys spelers[{uuid:$(uuid)}].naam"])
    over = [f"${O} @s wt.{o} = $(naam) wt.{o}" for o in speler] + ["$scoreboard players reset $(naam)", "$team leave $(naam)"]
    # de toren staat er nog op de oude naam
    p.zet("speler/hernoemd", over + ["$team join wt.t$(t) @s", "$function wt:toren/onthoud {t:$(t)}", "$function wt:t$(t)/herbouw", "function wt:speler/titel"])
    # de toren was al vrij: alles staat op de oude naam
    p.zet("speler/hernoemd2", over + [
        "scoreboard players set @s wt.toren 0", 'tag @s add wt.kiest', 'execute in minecraft:overworld run summon text_display 0 64 0 {Tags:["wt.naam"]}', 'data modify entity @e[type=text_display,tag=wt.naam,limit=1] text set value {"selector":"@a[tag=wt.kiest,limit=1]"}',
        "$data modify storage wt:sys spelers[{uuid:$(uuid)}].naam set from entity @e[type=text_display,tag=wt.naam,limit=1] text.insertion",
        "$data modify storage wt:sys spelers[{uuid:$(uuid)}].regel.text set from storage wt:sys spelers[{uuid:$(uuid)}].naam",
        "kill @e[type=text_display,tag=wt.naam]", "tag @s remove wt.kiest", "function wt:speler/weer", "function wt:speler/titel"])


def nieuw_regels():
    """Voor speler/nieuw: is dit iemand die we onder een andere naam kennen?"""
    return ["data modify storage wt:tmp ik set value {}", "data modify storage wt:tmp ik.uuid set from entity @s UUID", "function wt:speler/zoek with storage wt:tmp ik",
            "execute if data storage wt:tmp ik.naam store success score #k " + TMP + " run function wt:speler/is_zelf with storage wt:tmp ik",
            "execute if data storage wt:tmp ik.naam if score #k " + TMP + " matches 0 run return run function wt:speler/hernoemd2 with storage wt:tmp ik"]
