"""Algemene functies: installeren, laden, spelers, kopen, sterren, ranglijst en beheer."""
import math
import random

import ascensie
import balspel
import banen
import bewaren
import dieren
import doolhof
import draak
import duel
import eindmachine
import groei
import leegte
import plein
import poort
import prestaties
import torenstijl
import intro
import kaart
import kamerontwerp
import kluis
import reus
import reustrofee
import kamers
import spellen
import spoken
import spreuken
import steeg
import stralen
import versiering
import versierwinkel
import waren
import wijzer
from bouwen import lucht
from eco import ALG, MLD, S
from fx import Fx
from pak import KLAAR, T, TMP, TORENS, j, kleur_int, num, plek, vloer_y
from torens import O, tekstblok

OBJ = ["sys", "tmp", "lvl", "knop", "groen", "ph", "pl", "timer", "per", "zicht", "vh", "vl", "rh", "rl", "etages", "bezet", "gen",
       "toren", "mh", "ml", "th", "tl", "op", "gezien", "meld", "start", "p", "f", "leeft", "asc", "zeker",
       "mee", "top", "drest", "baan", "punt", "klok", "v", "vzicht", "vproef", "vb", "kid", "kt", "truc", "tsoort", "tschat", "spk", "kp", "kw", "kberg", "kdeur", "raakt"]
# extra's sinds versie 4: sterren, gegeven aan poort en machine, familiars, beste tijden, titel en versieringen
EXTRA = ["ster", "gaf", "bouw", "dier", "dbonus", "dieren", "dtel", "b1", "b2", "b3", "b4", "titel", *versiering.SCORE.values(), *versierwinkel.SCORES, *groei.SCORES, "spook", "dool", "dtijd", "kluis", "trof"]
FILM = ["intro", "cam"]       # sinds versie 5: hoe ver iemand in de intro is, en welke camera erbij hoort
# sinds versie 6: wat je in de Toversteeg kocht, zegels en raadsels, gevangen Glimmers, en tellers van spreuken
TOVER = waren.SCORES + ["zegels", "raad", "glim", "sdier", "duel", "ei"]
SPEL = ["did", "hart", "kik", "schild", "schw", "hmeld", "veilig", "snap", "dzie"]      # alleen tijdens een minigame
OBJ += EXTRA + FILM + TOVER + SPEL + [q for q in spreuken.SCORES if q not in TOVER] + ["kamer"] + bewaren.VAKKEN
SPELER = ["toren", "gen", "mh", "ml", "th", "tl", "gezien", "start", "asc", "etages", "mee"] + EXTRA + TOVER + bewaren.VAKKEN
VOL = 2_000_000_000          # miljarden: hierboven past het niet meer in een scorebord
STER = S["sterren"]
SPAWN = "0 64 19"


def maak(p):
    installeren(p)
    laden(p)
    spelers(p)
    kopen(p)
    sterren(p)
    beheer(p)
    ascensie.maak(p)
    poort.maak(p)
    torenstijl.maak(p)
    leegte.maak(p)
    eindmachine.maak(p)
    dieren.maak(p)
    banen.maak(p)
    prestaties.maak(p)
    versiering.maak(p)
    versierwinkel.maak(p)
    intro.maak(p)
    waren.maak(p)
    spreuken.maak(p)
    kamers.maak(p)
    steeg.maak(p, [kamerontwerp.kamers()], ["kamer/inrichting"])
    wijzer.maak(p)
    balspel.maak(p)
    fx = Fx(p)
    stralen.maak(p, fx)
    duel.maak(p)
    draak.maak(p, fx)
    fx.klaar()
    spellen.maak(p)
    kaart.maak(p)
    spoken.maak(p)
    doolhof.maak(p)
    kluis.maak(p)
    reus.maak(p)
    reustrofee.maak(p)
    bewaren.maak(p, SPELER)


# wat er in versie 4 bij kwam op en rond het plein; ook voor bestaande werelden
NIEUW = [*(f"bouw/banen{i}" for i in range(5)), "bouw/extra"]


def zeg(wie, tekst, kleur="white"):
    return f"tellraw {wie} " + j({"text": tekst, "color": kleur})


def installeren(p):
    stappen = []
    rand = range(-112, 112, 16)
    stappen.append(["forceload add -112 -112 111 111"])
    wacht = [f"execute unless loaded {x} 64 {z} run return run schedule function wt:inst/s1 10t" for x in rand for z in rand]
    regels = ["gamerule advance_time false", "gamerule advance_weather false", "gamerule spawn_mobs false", "gamerule spawn_monsters false",
              "gamerule spawn_phantoms false", "gamerule spawn_patrols false", "gamerule spawn_wandering_traders false", "gamerule spawn_wardens false",
              "gamerule raids false", "gamerule mob_griefing false", "gamerule keep_inventory true", "gamerule fall_damage false",
              "gamerule fire_damage false", "gamerule drowning_damage false", "gamerule freeze_damage false", "gamerule pvp false",
              "gamerule random_tick_speed 0", "gamerule fire_spread_radius_around_player 0", "gamerule show_advancement_messages false",
              "gamerule locator_bar false", "gamerule respawn_radius 0", "gamerule immediate_respawn true", "gamerule spread_vines false",
              "gamerule command_block_output false", "gamerule send_command_feedback false", "gamerule block_drops false", "gamerule tnt_explodes false",
              "difficulty peaceful", "defaultgamemode adventure", "weather clear", f"time set {ALG['tijd']}",
              "worldborder center 0 0", f"worldborder set {ALG['wereldgrens']}", "worldborder warning distance 2", f"setworldspawn {SPAWN} 180 0",
              "kill @e[type=!player]"]
    stappen.append(wacht + regels)
    grond = ["fill -112 63 -112 -1 63 -1 grass_block", "fill 0 63 -112 111 63 -1 grass_block", "fill -112 63 0 -1 63 111 grass_block", "fill 0 63 0 111 63 111 grass_block"]
    stappen.append(grond + lucht(-60, 64, -60, 60, 90, 60, rel=False))
    pl = plein.plein().commandos(rel=False)
    stappen += [pl[i:i + 2500] for i in range(0, len(pl), 2500)]
    for s in range(4):
        p.zet(f"bouw/boom{s}", plein.boom(s).commandos())
    b = [f"execute positioned {x} 64 {z} run function wt:bouw/boom{s}" for x, z, s in plein.bos()]
    stappen += [b[i:i + 60] for i in range(0, len(b), 60)]
    r = random.Random(4)
    og = []
    for x, z, blok in plein.ondergroei():
        if r.random() < .25:
            og.append(f"fill {x} 63 {z} {x + r.randint(0, 2)} 63 {z + r.randint(0, 2)} podzol replace grass_block")
        og.append(f"execute if block {x} 63 {z} #minecraft:dirt run setblock {x} 64 {z} {blok} keep")
        og.append(f"execute if block {x} 63 {z} grass_block run setblock {x} 64 {z} {blok} keep")
    stappen.append(og)
    stappen.append(["function wt:laad_echt", "data modify storage wt:sys klaar set value 1b", "function wt:bouw/borden"])
    for t in TORENS:
        stappen.append([f"execute unless score #t{t} wt.etages matches 1.. run function wt:t{t}/leegmaken", f"function wt:t{t}/herbouw"])
    stappen += [[f"function wt:{f}"] for f in NIEUW]
    stappen.append(["forceload remove all", "forceload add -64 -64 63 63", f"forceload add {steeg.LADEN}",
                    "execute as @a run function wt:speler/nieuw", zeg("@a", "Klaar! Veel plezier met " + T["titel"] + ".", "green")])
    n = len(stappen)
    for i, regels in enumerate(stappen):
        einde = [f"schedule function wt:inst/s{i + 1} 3t"] if i + 1 < n else []
        if i % 4 == 2:
            einde.append("tellraw @a " + j({"text": f"Bouwen... {100 * i // n}%", "color": "gray"}))
        p.zet(f"inst/s{i}", regels + einde)
    p.zet("installeer", [zeg("@a", "De torens worden gebouwd. Dit duurt ongeveer een halve minuut...", "light_purple"), "function wt:inst/s0"])
    p.zet("bouw/extra", ["function wt:bouw/banen_bord", "function wt:bouw/boek", "function wt:eind/beeld", "function wt:leegte/maak", "function wt:steeg/maak", "function wt:bouw/speelpoort", "function wt:kaart/bouw", "function wt:kluis/maak", "function wt:spel/maak", "gamerule send_command_feedback false"])
    for i, f in enumerate(NIEUW):
        p.zet(f"bouw/nieuw{i}", [f"function wt:{f}"] + ([f"schedule function wt:bouw/nieuw{i + 1} 5t"] if i + 1 < len(NIEUW) else ["execute as @a run function wt:speler/titel"]))
    p.zet("bouw/borden", [
        "kill @e[tag=wt.bord]",
        "function wt:poort/bouw",
        # geopende poort: zwevende titel bij het startpunt
        tekstblok(["wt.bord"], j([{"text": "✦ " + T["titel"] + " ✦", "color": "gold", "bold": True}]), "0.5 86 0.5", 0, schaal=4, zicht=2, breed=400)])


def laden(p):
    p.zet("laad", "execute if data storage wt:sys {klaar:1b} run function wt:laad_echt")
    r = [f"scoreboard objectives add wt.{o} dummy" for o in OBJ]
    r += ["scoreboard objectives add wt.menu trigger", "scoreboard objectives add wt.weg minecraft.custom:minecraft.leave_game", "scoreboard players enable @a wt.menu",
          "scoreboard objectives add wt.code trigger", "scoreboard players enable @a wt.code", "scoreboard objectives add wt.klik minecraft.used:minecraft.warped_fungus_on_a_stick",
          *[f"scoreboard objectives add wt.{q} minecraft.custom:minecraft.{q}_one_cm" for q in groei.LOOPT]]
    r += [f"scoreboard players set #{n} wt.sys {n}" for n in (-1, 2, 4, 6, 8, 10, 100, 1000, 10**4, 10**6, 10**7, 10**9)]
    r += ["scoreboard objectives modify wt.top displayname " + j({"text": T["ranglijst"], "color": "gold", "bold": True}),
          "scoreboard objectives setdisplay sidebar wt.top"]
    for t in TORENS:
        k = S["torens"][t - 1]
        r += [f"team add wt.t{t}", f"team modify wt.t{t} color {k['tekstkleur']}", f"team modify wt.t{t} collisionRule never",
              f"team modify wt.t{t} friendlyFire false", f"scoreboard players add #t{t} wt.gen 0", f"scoreboard players add #t{t} wt.asc 0",
              f'data modify storage wt:const t{t} set value {{t:{t},pos:"{plek(t, 0, plein.GROND + 5.15, 11.6)}",yaw:{90 * plein.TORENS[t - 1][2]},kleur:"{k["tekstkleur"]}"}}']
    r += ["function wt:wijs/laad", "function wt:poort/laad", "function wt:eind/laad", "function wt:glim/laad", "function wt:duel/laad", "function wt:draak/laad", "function wt:spook/laad", "function wt:dool/laad", "function wt:kluis/laad", "function wt:reus/laad", "difficulty peaceful", "gamemode adventure @a[gamemode=survival]", "scoreboard players add #sterren wt.sys 0", "scoreboard players add #show_klaar wt.sys 0", "schedule function wt:intro/opruimen 5s",
          *([] if S["intro"]["aan"] else ["scoreboard players set #intro_uit wt.sys 1"]),
          f"execute unless score #ster_tijd wt.sys matches 0.. run scoreboard players set #ster_tijd wt.sys {STER['elke_seconden'] * 20}",
          f"execute if data storage wt:sys {{klaar:1b}} unless score #versie wt.sys matches {ALG['versie']} run schedule function wt:bijwerken1 2s",
          # valt de server uit voordat alles gebouwd is, dan gaat hij bij de volgende start verder
          *[f"execute unless score #versie wt.sys matches {ALG['versie']} run scoreboard players set #{q}_klaar wt.sys 0" for q in ("steeg", "spel", "kluis")],
          # de Leegte is een nieuwe wereld en bestaat pas na een herstart; tot die tijd proberen we het bij elke start opnieuw
          f"execute if data storage wt:sys {{klaar:1b}} if score #versie wt.sys matches {ALG['versie']} unless score #show_klaar wt.sys matches 1 run schedule function wt:leegte/maak 5s",
          f"execute if data storage wt:sys {{klaar:1b}} if score #versie wt.sys matches {ALG['versie']} unless score #steeg_klaar wt.sys matches 1 run schedule function wt:steeg/maak 7s",
          f"execute if data storage wt:sys {{klaar:1b}} if score #versie wt.sys matches {ALG['versie']} unless score #spel_klaar wt.sys matches 1 run schedule function wt:spel/maak 9s",
          f"execute if data storage wt:sys {{klaar:1b}} if score #versie wt.sys matches {ALG['versie']} unless score #kluis_klaar wt.sys matches 1 run schedule function wt:kluis/maak 12s",
          f"scoreboard players set #versie wt.sys {ALG['versie']}", f"scoreboard players set #rust wt.sys {bewaren.RUST}"]
    p.zet("laad_echt", r)
    # na een nieuwe versie: torens stuk voor stuk opnieuw opbouwen vanuit de bewaarde niveaus
    for t in TORENS:
        # in versie 1 en 2 bleven er losse kisten zonder label achter
        oud = [f'execute as @e[type=block_display,{w}] if data entity @s block_state{{id:"minecraft:chest"}} run kill @s' for w in ("tag=", "tag=wt.nieuw")] if t == 1 else []
        p.zet(f"bijwerken{t}", oud + [f"function wt:t{t}/herbouw"] + ([f"schedule function wt:bijwerken{t + 1} 5t"] if t < 8 else ["function wt:bouw/borden", "schedule function wt:bouw/nieuw0 5t"]))

    p.zet("tik", "execute if data storage wt:sys {klaar:1b} run function wt:tik_echt")
    r = ["scoreboard players add #tik wt.sys 1"]
    for n in (4, 5, 8, 10, 20, 40, 1200):
        r += [f"{O} #fase{n} wt.sys = #tik wt.sys", f"scoreboard players set #k {TMP} {n}", f"{O} #fase{n} wt.sys %= #k {TMP}"]
    r.append("execute if score #fase5 wt.sys matches 0 run function wt:versier/klok")       # de klok van de versieringen
    r += bewaren.tik_regels()
    r += [f"execute as @a[scores={{wt.toren={t}}}] run function wt:t{t}/tik" for t in TORENS]
    r += ["execute as @a at @s run function wt:speler/tik",
          "execute if score #sterren wt.sys matches 1.. run function wt:ster/tik",
          "scoreboard players remove #ster_tijd wt.sys 1", "execute if score #ster_tijd wt.sys matches ..0 run function wt:ster/start",
          "execute if score #show wt.sys matches 1.. run function wt:intro/show",
          "function wt:eind/tik", "function wt:baan/tik", "function wt:spreuk/alles", "function wt:glim/tik", "execute if score #duel wt.sys matches 1.. run function wt:duel/tik", "execute if score #draak wt.sys matches 1.. run function wt:draak/tik", "execute if score #bol_tijd wt.sys matches 1.. run function wt:straal/tik", *kamers.tik_regels(), "execute if score #fase40 wt.sys matches 29 run function wt:speler/spullen_tik", "execute if score #fase40 wt.sys matches 11 run function wt:dier/opruimen", "execute if score #fase40 wt.sys matches 13 as @a[scores={wt.gezien=1..}] run function wt:prestatie/kijk",
          "function wt:poort/tik", "execute if score #fase4 wt.sys matches 0 run function wt:poort/sfeer",
          "execute if score #fase40 wt.sys matches 7 run function wt:toren/ranglijst", kaart.tik_regel(), spoken.tik_regel(), doolhof.tik_regel(), kluis.tik_regel(), reus.tik_regel()]
    p.zet("tik_echt", r)


def spelers(p):
    p.zet("speler/tik", """
        execute if score @s wt.weg matches 1.. run return run function wt:speler/terug
        execute unless score @s wt.gezien matches 1.. run return run function wt:speler/nieuw
        execute if score @s wt.intro matches 1.. run return run function wt:intro/tik
        execute if score @s wt.menu matches 1.. run function wt:menu/doe
        execute if score @s wt.klik matches 1.. run function wt:spreuk/klik
        execute if score @s wt.code matches 1.. run function wt:kamer/code
        execute if dimension wt:leegte run return run function wt:leegte/speler
        execute if score #leegte wt.sys matches 1 if block ~ ~ ~ end_gateway run return run function wt:leegte/in
        execute if block ~ ~ ~ #wt:knop run return run function wt:speler/op_knop
        execute if score @s wt.op matches 1 unless block ~ ~-1 ~ #wt:knop run scoreboard players set @s wt.op 0
    """)
    from pak import doos
    p.zet("speler/op_knop", ["execute if score @s wt.op matches 1 run return 0", "scoreboard players set @s wt.op 1"]
          + poort.knop_regels() + banen.knop_regels() + prestaties.knop_regels() + steeg.knop_regels() + spellen.knop_regels() + kluis.knop_regels() + kamers.knop_regels() + [f"execute if entity @s[{doos(t, 14, vloer_y(1), 200)}] run return run function wt:t{t}/stap" for t in TORENS])
    r = ["execute unless data storage wt:sys {klaar:1b} run return 0", "scoreboard players set @s wt.gezien 1", "scoreboard players add @s wt.mh 0",
         "scoreboard players enable @s wt.menu", "scoreboard players enable @s wt.code", "function wt:waar/begin", "scoreboard players set @s wt.weg 0", "scoreboard players add @s wt.ml 0", "scoreboard players add @s wt.th 0", "scoreboard players add @s wt.tl 0", "scoreboard players add @s wt.op 0"]
    for t in TORENS:      # zelfde speler met een nieuwe naam krijgt zijn toren terug
        r += [f"execute if score @s wt.toren matches 1.. run return 0" if t == 1 else "",
              f"data modify storage wt:tmp u set from storage wt:sys torens.t{t}.uuid",
              f"execute if data storage wt:sys torens.t{t}.uuid store success score #k {TMP} run data modify storage wt:tmp u set from entity @s UUID",
              f"execute if data storage wt:sys torens.t{t}.uuid if score #k {TMP} matches 0 store success score #k {TMP} run function wt:speler/is_zelf with storage wt:sys torens.t{t}",
              f"execute if data storage wt:sys torens.t{t}.uuid if score #k {TMP} matches 0 run return run function wt:speler/hernoemd with storage wt:sys torens.t{t}"]
    r += bewaren.nieuw_regels()
    r += ["gamemode adventure @s", f"tp @s {SPAWN.replace('0 64 19', '0.5 64 19.5')} 180 0"]
    p.zet("speler/nieuw", r + ["execute if score #intro_uit wt.sys matches 1 run return run function wt:speler/welkom", "function wt:intro/begin"])
    r = ["function wt:speler/vol", f"execute if score #k {TMP} matches {len(TORENS)} run return run function wt:bezoeker/welkom"]
    r += [f"tellraw @s " + j({"text": regel, "color": "light_purple" if i == 0 else "white", "bold": i == 0}) for i, regel in enumerate(T["welkom"])]
    r += ["title @s times 10 60 20", "title @s subtitle " + j({"text": "Kies een toren", "color": "white"}),
          "title @s title " + j({"text": T["titel"], "color": "gold"}), "playsound block.amethyst_block.resonate player @s ~ ~ ~ 1 1"]
    p.zet("speler/welkom", r)
    p.zet("speler/verdien", [
        "execute if score #dubbel wt.sys matches 1.. run function wt:speler/verdien2", "execute if score @s wt.dbonus matches 1.. run function wt:speler/verdien3",
        f"{O} @s wt.mh += #ih {TMP}", f"{O} @s wt.ml += #il {TMP}", f"{O} @s wt.th += #ih {TMP}", f"{O} @s wt.tl += #il {TMP}",
        f"execute if score @s wt.mh matches {VOL}.. run scoreboard players set @s wt.mh {VOL}", f"execute if score @s wt.th matches {VOL}.. run scoreboard players set @s wt.th {VOL}",
        "execute if score @s wt.ml matches 1000000000.. run function wt:speler/over_m", "execute if score @s wt.tl matches 1000000000.. run function wt:speler/over_t"])
    for a in "mt":
        p.zet(f"speler/over_{a}", [f"scoreboard players remove @s wt.{a}l 1000000000", f"scoreboard players add @s wt.{a}h 1"])
    p.zet("getal/over", [f"scoreboard players remove #il {TMP} 1000000000", f"scoreboard players add #ih {TMP} 1"])
    # ranglijst: een oplopend getal om op te sorteren, met de echte waarde als tekst. Elke toren heeft zijn eigen regel
    # (wt-toren-1 t/m 8), zodat de titel voor je naam de lijst niet breed maakt
    p.zet("toren/rang", f"""
        $execute unless score $(naam) wt.th matches 0.. run return 0
        ${O} #rh {TMP} = $(naam) wt.th
        ${O} #rl {TMP} = $(naam) wt.tl
        {O} #r {TMP} = #rl {TMP}
        {O} #k {TMP} = #rl {TMP}
        {O} #k {TMP} /= #1000000 wt.sys
        execute if score #rh {TMP} matches 1.. run {O} #r {TMP} = #rh {TMP}
        execute if score #rh {TMP} matches 1..999 run {O} #r {TMP} *= #1000 wt.sys
        execute if score #rh {TMP} matches 1..999 run {O} #r {TMP} += #k {TMP}
        execute if score #rh {TMP} matches 1000..999999 run scoreboard players add #r {TMP} 1000000
        execute if score #rh {TMP} matches 1000000.. run {O} #r {TMP} /= #1000 wt.sys
        execute if score #rh {TMP} matches 1000000.. run scoreboard players add #r {TMP} 2000000
        execute if score #rh {TMP} matches 1.. run scoreboard players add #r {TMP} 1000000000
        ${O} wt-toren-$(t) wt.top = #r {TMP}
        {O} #h {TMP} = #rh {TMP}
        {O} #l {TMP} = #rl {TMP}
        function wt:getal/toon
        $data modify storage wt:f t set value $(t)
        function wt:toren/rang_toon with storage wt:f
    """)
    p.zet("toren/rang_toon", '$scoreboard players display numberformat wt-toren-$(t) wt.top fixed {"text":"$(uit)","color":"yellow"}')
    p.zet("toren/rang_naam", [f"$scoreboard players display name wt-toren-$(t) wt.top {{\"text\":\"$(naam)\",\"color\":\"$(kleur)\"}}"])
    p.zet("toren/ranglijst", [f"execute if data storage wt:sys torens.t{t}.naam run function wt:toren/rang with storage wt:sys torens.t{t}" for t in TORENS])


def kopen(p):
    p.zet("toren/kies", f"""
        $execute if score #t$(t) wt.bezet matches 1.. run return 0
        $execute unless block ~ ~ ~ light_weighted_pressure_plate run return 0
        execute if score @s wt.toren matches 1.. run return run function wt:melding/al_een
        $scoreboard players set #t$(t) wt.bezet 1
        $scoreboard players set @s wt.toren $(t)
        {"$" + O} @s wt.gen = #t$(t) wt.gen
        {"$" + O} #t$(t) wt.asc = @s wt.asc
        $team join wt.t$(t) @s
        $function wt:t$(t)/leegmaken
        $execute if score @s wt.e1 matches 1.. run function wt:t$(t)/pak_uit
        $function wt:toren/onthoud {{t:$(t)}}
        $function wt:t$(t)/herbouw
        function wt:speler/versier
        function wt:speler/titel
        execute unless score @s wt.start matches 1.. run scoreboard players add @s wt.ml {ALG['startmunten']}
        scoreboard players set @s wt.start 1
        execute unless score @s wt.e1 matches 1.. run {zeg("@s", T["gekozen"], "green")}
        execute if score @s wt.e1 matches 1.. run {zeg("@s", T["weer_thuis"], "green")}
        execute if score @s wt.e1 matches 1.. if entity @s[tag=!wt.siertip] run tellraw @s {j({"text": S["versierwinkel"]["nieuw"], "color": "light_purple"})}
        tag @s add wt.siertip
        playsound ui.toast.challenge_complete player @s ~ ~ ~ .8 1
        particle end_rod ~ ~2 ~ 1.5 2 1.5 .08 120 force
        function wt:bezoeker/laatste
    """)
    # naam als gewone tekst bewaren, zodat het bord ook klopt als de eigenaar weg is
    p.zet("toren/onthoud", [
        "$data modify storage wt:sys torens.t$(t).t set value $(t)", "$data modify storage wt:sys torens.t$(t).uuid set from entity @s UUID",
        "tag @s add wt.kiest", "summon text_display 0 64 0 {Tags:[\"wt.naam\"]}",
        'data modify entity @e[type=text_display,tag=wt.naam,limit=1] text set value {"selector":"@a[tag=wt.kiest,limit=1]"}',
        "$data modify storage wt:sys torens.t$(t).naam set from entity @e[type=text_display,tag=wt.naam,limit=1] text.insertion",
        "kill @e[type=text_display,tag=wt.naam]", "tag @s remove wt.kiest", "$function wt:toren/inschrijven {t:$(t)}"])
    p.zet("toren/naambord", ["$data modify storage wt:const t$(t).naam set value \"$(naam)\"", "$function wt:toren/naambord2 with storage wt:const t$(t)", "$function wt:toren/rang_naam with storage wt:const t$(t)"])
    p.zet("toren/naambord2", "$" + tekstblok(["wt.t$(t)", "wt.naambord.$(t)"], '[{"text":"' + T["toren_van"] + '","color":"white","bold":true},{"text":"$(naam)","color":"$(kleur)"}]',
                                             "$(pos)", kleur_int(0xC0101018), rot="$(yaw)", schaal=2.2, zicht=2, breed=170))
    p.zet("toren/koop", f"""
        $execute unless score @s wt.toren matches $(t) run return run function wt:melding/niet_van_jou
        $execute if score #t$(t).f$(f).m$(m) wt.knop matches 2 run return run function wt:melding/maximaal
        $execute unless score #t$(t).f$(f).m$(m) wt.knop matches 1 run return 0
        {"$" + O} #ph {TMP} = #t$(t).f$(f).m$(m) wt.ph
        {"$" + O} #pl {TMP} = #t$(t).f$(f).m$(m) wt.pl
        {O} #h {TMP} = #ph {TMP}
        {O} #l {TMP} = #pl {TMP}
        {O} #h {TMP} -= @s wt.mh
        {O} #l {TMP} -= @s wt.ml
        execute if score #l {TMP} matches ..-1 run scoreboard players remove #h {TMP} 1
        execute if score #l {TMP} matches ..-1 run scoreboard players add #l {TMP} 1000000000
        execute if score #h {TMP} matches 1.. run return run function wt:melding/tekort
        execute if score #h {TMP} matches 0 if score #l {TMP} matches 1.. run return run function wt:melding/tekort
        {O} @s wt.mh -= #ph {TMP}
        {O} @s wt.ml -= #pl {TMP}
        execute if score @s wt.ml matches ..-1 run scoreboard players remove @s wt.mh 1
        execute if score @s wt.ml matches ..-1 run scoreboard players add @s wt.ml 1000000000
        $scoreboard players add #t$(t).f$(f).m$(m) wt.lvl 1
        $function wt:t$(t)/f$(f)/gekocht$(m)
    """)
    p.zet("toren/feest", ["particle happy_villager ~ ~ ~ 1.2 1.5 1.2 0 30 normal", "particle end_rod ~ ~ ~ 1 1.4 1 .05 25 normal",
                          "playsound entity.player.levelup block @a[distance=..20] ~ ~ ~ .5 1.5", "playsound block.enchantment_table.use block @a[distance=..20] ~ ~ ~ .7 1.1"])
    p.zet("melding/tekort", ["function wt:getal/toon", "title @s actionbar " + j(
        [{"text": T["tekort_voor"], "color": "red"}, {"storage": "wt:f", "nbt": "uit", "interpret": True, "color": "yellow"}, {"text": T["tekort_na"], "color": "red"}]),
        "scoreboard players set @s wt.meld 8", "playsound block.note_block.bass player @s ~ ~ ~ .6 .7"])
    for naam, tekst in (("niet_van_jou", T["niet_van_jou"]), ("maximaal", T["maximaal_melding"]), ("al_een", T["al_een_toren"])):
        p.zet(f"melding/{naam}", ["title @s actionbar " + j({"text": tekst, "color": "yellow"}), "scoreboard players set @s wt.meld 8",
                                  "playsound block.note_block.bass player @s ~ ~ ~ .4 1"])


def sterren(p):
    leven = STER["verdwijnen_na_seconden"] * 20
    r = [f"scoreboard players set #ster_tijd wt.sys {STER['elke_seconden'] * 20}", "execute unless entity @a run return 0", "function wt:admin/sterren_nu"]
    p.zet("ster/start", r)
    n = STER["aantal"]
    assert 1 <= n <= 10
    rnd = random.Random(8)
    r = ["kill @e[type=item_display,tag=wt.ster]", f"scoreboard players set #sterren wt.sys {n}"]
    for i in range(n):                       # ieder zijn eigen taartpunt, zodat ze verspreid vallen
        r.append(f"execute store result score #k {TMP} run random value 1..6")
        for k in range(1, 7):
            while True:
                h = (i + rnd.random()) / n * 2 * math.pi
                s = rnd.uniform(11, 25)
                x, z = s * math.cos(h), s * math.sin(h)
                if all(math.hypot(x - q * math.cos(a), z - q * math.sin(a)) > ruim for q, ruim, hoeken in
                       ((17, 4, plein.BAKKEN), (23.5, 2, plein.PALEN)) for a in hoeken):
                    break
            r.append(f"execute if score #k {TMP} matches {k} run summon item_display {num(round(x, 1) + .5)} 94 {num(round(z, 1) + .5)} "
                     '{Tags:["wt.ster"],item:{id:"minecraft:nether_star",components:{"minecraft:custom_model_data":{strings:["wt_ster"]},"minecraft:enchantment_glint_override":false}},billboard:"center",Glowing:1b,glow_color_override:16777045,teleport_duration:40,view_range:3f,'
                     "brightness:{sky:15,block:15},transformation:{translation:[0f,0f,0f],scale:[1.1f,1.1f,1.1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}")
    r += [zeg("@a", T["sterren_vallen"], "yellow"), "execute as @a at @s run playsound block.amethyst_block.resonate player @s ~ ~ ~ 1 1.5"]
    p.zet("admin/sterren_nu", ["execute unless data storage wt:sys {klaar:1b} run return 0"] + r)
    p.zet("ster/tik", ["execute as @e[type=item_display,tag=wt.ster] at @s run function wt:ster/een",
                       f"execute store result score #sterren wt.sys if entity @e[type=item_display,tag=wt.ster]"])
    p.zet("ster/een", [
        "scoreboard players add @s wt.leeft 1", "execute if score @s wt.leeft matches 3 run tp @s ~ 65.2 ~",
        "execute if score @s wt.leeft matches ..42 run return 0",
        "execute if score @s wt.leeft matches 43 run particle firework ~ ~ ~ .2 .2 .2 .12 25 normal",
        "execute if score @s wt.leeft matches 43 run playsound block.amethyst_cluster.break block @a[distance=..30] ~ ~ ~ .8 1.4",
        "execute if score #fase10 wt.sys matches 3 run particle end_rod ~ ~.3 ~ .2 .6 .2 .01 2 normal",
        f"execute if score @s wt.leeft matches {leven}.. run return run kill @s",
        "execute positioned ~ ~-1 ~ unless entity @p[distance=..1.9,scores={wt.toren=1..}] run return 0",
        "execute positioned ~ ~-1 ~ as @p[distance=..1.9,scores={wt.toren=1..}] run function wt:ster/raap",
        "particle firework ~ ~ ~ .1 .1 .1 .15 20 normal", "kill @s"])
    p.zet("ster/raap", ["scoreboard players add @s wt.ster 1", "function wt:ster/gepakt", "function wt:dier/ster"])
    r = [f"scoreboard players set #vh {TMP} 0", f"scoreboard players set #vl {TMP} 0"]
    for t in TORENS:
        r.append(f"execute if score @s wt.toren matches {t} run function wt:t{t}/beste")
        b = []
        for f in KLAAR:                      # het meest waardevolle product van de toren telt
            c = "execute " + (f"if score #t{t} wt.etages matches {f}.. " if f > 1 else "") + f"if score #t{t}.f{f} wt.v"
            gelijk = f"{c}h = #vh {TMP} if score #t{t}.f{f} wt.vl > #vl {TMP}"
            b += [f"{gelijk} run {O} #vl {TMP} = #t{t}.f{f} wt.vl",
                  f"{c}h > #vh {TMP} run {O} #vl {TMP} = #t{t}.f{f} wt.vl", f"{c}h > #vh {TMP} run {O} #vh {TMP} = #t{t}.f{f} wt.vh"]
        p.zet(f"t{t}/beste", b)
    r += [f"scoreboard players set #ih {TMP} 0", f"scoreboard players set #il {TMP} 0"]
    r += [f"{O} #ih {TMP} += #vh {TMP}", f"{O} #il {TMP} += #vl {TMP}", f"execute if score #il {TMP} matches 1000000000.. run function wt:getal/over"] * STER["keer_laatste_kristal"]
    r += [f"execute if score #ih {TMP} matches 0 if score #il {TMP} matches ..{STER['minimaal']} run scoreboard players set #il {TMP} {STER['minimaal']}",
          "function wt:speler/verdien", f"{O} #h {TMP} = #ih {TMP}", f"{O} #l {TMP} = #il {TMP}", "function wt:getal/toon",
          "title @s actionbar " + j([{"text": T["ster_gepakt"], "color": "yellow"}, {"storage": "wt:f", "nbt": "uit", "interpret": True, "color": "white"}, {"text": f" {T['munten']}", "color": "yellow"}]),
          "scoreboard players set @s wt.meld 6", "playsound entity.player.levelup player @s ~ ~ ~ .6 1.8"]
    p.zet("ster/gepakt", r)


def beheer(p):
    kiezer = "$execute unless data storage wt:const t$(toren) run return run " + zeg("@s", "Kies een toren van 1 tot en met 8.", "red")
    p.zet("admin/geef_toren_vrij", [
        kiezer, "$execute if data storage wt:sys torens.t$(toren).naam run function wt:toren/vertrek with storage wt:sys torens.t$(toren)", "$execute if score #t$(toren) wt.bezet matches 1 run function wt:toren/vrij {t:$(toren)}",
        "$tellraw @s " + j({"text": "Toren $(toren) is weer vrij.", "color": "green"})])
    p.zet("admin/geef_geld", [
        "$execute unless score $(speler) wt.gezien matches 1.. run return run " + zeg("@s", "Die speler is hier nog nooit geweest.", "red"),
        "$scoreboard players add $(speler) wt.mh $(miljard)", "$scoreboard players add $(speler) wt.ml $(munten)",
        "$execute if score $(speler) wt.ml matches 1000000000.. run scoreboard players add $(speler) wt.mh 1",
        "$execute if score $(speler) wt.ml matches 1000000000.. run scoreboard players remove $(speler) wt.ml 1000000000",
        "$tellraw @s " + j({"text": "$(speler) krijgt $(miljard) miljard en $(munten) munten.", "color": "green"})])
    p.zet("admin/bouwmodus_aan", ["gamemode creative @s", zeg("@s", "Bouwmodus aan. Zet hem weer uit met /function wt:admin/bouwmodus_uit", "green")])
    p.zet("admin/bouwmodus_uit", ["gamemode adventure @s", zeg("@s", "Bouwmodus uit.", "green")])
    p.zet("admin/herstel", [zeg("@a", "De torens worden hersteld...", "gray"), "function wt:bijwerken1"])
