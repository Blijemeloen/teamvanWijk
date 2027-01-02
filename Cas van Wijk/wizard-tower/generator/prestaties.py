"""Prestaties met titels, het Toverboek (menu op de G-toets) en de bezoekersmelding."""
import balspel
import dieren
import plein
import spellen
import versiering
import waren
from ascensie import O
from eco import S
from pak import DONKER, TMP, T, TORENS, j

P = S["prestaties"]
V = {v["id"]: v for v in S["versieringen"]}
OUDER = {"gezel": "leerling", "meester": "gezel", "miljard": "leerling", "biljoen": "miljard", "vuur": "meester", "ijs": "vuur", "natuur": "ijs", "leegte": "natuur", "bouwer": "leegte", "eind": "bouwer",
         "ster10": "leerling", "ster250": "ster10", "poort": "leerling", "poortheel": "poort", "dier1": "leerling", "dier10": "dier1", "dier30": "dier10", "legende": "dier1",
         "pad1": "leerling", "pad1snel": "pad1", "pad2": "pad1", "bezem1": "leerling", "bezem1snel": "bezem1", "bezem2": "bezem1",
         "stok": "leerling", "spreuken": "stok", "kamer1": "stok", "geheim": "kamer1", "glim1": "leerling", "glim50": "glim1",
         "duel1": "stok", "duel50": "duel1", "straal": "duel1", "ei1": "leerling", "ei25": "ei1"}
GROOT = {"meester", "biljoen", "leegte", "dier30", "legende", "eind", "spreuken", "geheim", "duel50", "ei25", "straal"}
BOEK = (-3, 19)                              # plaat van het Toverboek op het plein


def eisen():
    """Wanneer is een prestatie gehaald? Wordt elke twee seconden bekeken, dus ook wat je al eerder deed telt mee."""
    sc = lambda wat, bereik: f"if score @s wt.{wat} matches {bereik}"
    etage = lambda n: f"if score #e {TMP} matches {n}.."
    snel = {b["naam"]: b.get("snel") for b in S["banen"]}
    tijd = [b.get("snel", 0) * 20 for b in S["banen"]]
    assert snel
    legende = min(2 ** i for i, d in enumerate(S["familiars"]["dier"]) if d["soort"] == "legendarisch")
    return {"leerling": sc("toren", "1.."), "gezel": etage(4), "meester": etage(8), "miljard": sc("th", "1.."), "biljoen": sc("th", "1000.."),
            "vuur": sc("asc", "1.."), "ijs": sc("asc", "2.."), "natuur": sc("asc", "3.."), "leegte": sc("asc", "4.."), "ster10": sc("ster", "10.."), "ster250": sc("ster", "250.."),
            "poort": sc("gaf", "1"), "poortheel": sc("gaf", "1") + " if score #poort_vol wt.sys matches 8..", "dier1": sc("dtel", "1.."), "dier10": sc("dtel", "10.."), "dier30": sc("dtel", "30.."), "legende": sc("dieren", f"{legende}.."),
            "pad1": sc("b1", "1.."), "pad1snel": sc("b1", f"1..{tijd[0]}"), "pad2": sc("b2", "1.."), "bezem1": sc("b3", "1.."), "bezem1snel": sc("b3", f"1..{tijd[2]}"), "bezem2": sc("b4", "1.."),
            "bouwer": sc("bouw", "1.."), "eind": "if score #eind_af wt.sys matches 1",
            "stok": sc("stok", "1.."), "spreuken": sc("spreuken", str(2 ** len(S["spreuken"]) - 1)), "kamer1": sc("raad", f"{len(S['raadsels'])}.."), "geheim": sc("zegels", "15"), "glim1": sc("glim", "1.."), "glim50": sc("glim", "50.."),
            "duel1": sc("duel", "1.."), "duel50": sc("duel", "50.."), "straal": f"if score #ls {TMP} matches 1", "ei1": sc("ei", "1.."), "ei25": sc("ei", "25..")}


def legendarisch():
    """Zet #ls op 1 als je een legendarische straal hebt. De bits daarvan staan in elke score naast elkaar."""
    per = {}
    for i, d in enumerate(S["stralen"], 1):
        if d["soort"] == "legendarisch":
            score, bit = waren.vak("straal", i)
            per.setdefault(score, []).append(bit)
    r = [f"scoreboard players set #ls {TMP} 0"]
    for score, bits in per.items():
        assert bits == [bits[0] * 2 ** k for k in range(len(bits))]
        r += [f"{O} #k {TMP} = @s wt.{score}", f"scoreboard players set #m {TMP} {bits[0]}", f"{O} #k {TMP} /= #m {TMP}", f"scoreboard players set #m {TMP} {2 ** len(bits)}", f"{O} #k {TMP} %= #m {TMP}", f"execute if score #k {TMP} matches 1.. run scoreboard players set #ls {TMP} 1"]
    return r


def uitleg(q):
    snel = {"pad1snel": 0, "bezem1snel": 2}
    return q["uitleg"].format(snel=S["banen"][snel[q["id"]]]["snel"]) if q["id"] in snel else q["uitleg"]


def maak(p):
    eis = eisen()
    assert {q["id"] for q in P} == set(eis) and set(OUDER) == set(eis) - {"leerling"}
    assert all(q.get("beloning") in (None, *V) for q in P) and {q.get("beloning") for q in P} >= set(V)
    heeft = lambda q: f"entity @s[advancements={{wt:p/{q['id']}=true}}]"
    r = ["scoreboard players add @s wt.etages 0", f"{O} #e {TMP} = @s wt.etages"] + [f"execute if score @s wt.toren matches {t} run {O} #e {TMP} = #t{t} wt.etages" for t in TORENS] + [f"execute if score @s wt.asc matches 1.. run scoreboard players set #e {TMP} 8"] + legendarisch()
    for i, q in enumerate(P, 1):
        groot = q["id"] in GROOT
        d = {"icon": {"id": f"minecraft:{q['icoon']}"}, "title": {"text": q["naam"]}, "description": {"text": uitleg(q)}, "announce_to_chat": False, "show_toast": True, "frame": "challenge" if groot else "task"}
        if q["id"] in OUDER:
            extra = {"parent": f"wt:p/{OUDER[q['id']]}"}
        else:
            extra, d["background"] = {}, "minecraft:gui/advancements/backgrounds/end"
        p.js(f"data/wt/advancement/p/{q['id']}.json", {**extra, "display": d, "criteria": {"klaar": {"trigger": "minecraft:impossible"}}})
        r.append(f"execute {eis[q['id']]} unless {heeft(q)} run function wt:prestatie/p{i}")
        p.zet(f"prestatie/p{i}", [f"advancement grant @s only wt:p/{q['id']}", "tellraw @a " + j([{"selector": "@s"}, {"text": T["prestatie_melding"], "color": "gray"}, {"text": f"[{q['naam']}]", "color": "gold" if groot else "green", "hover_event": {"action": "show_text", "value": {"text": uitleg(q)}}}]),
                                  "playsound entity.player.levelup player @s ~ ~ ~ .5 1.2"]
              + (["tellraw @s " + j([{"text": T["versiering_nieuw"], "color": "light_purple"}, {"text": V[q["beloning"]]["naam"], "color": "aqua"}, {"text": " " + T["boek_tip"], "color": "gray"}])] if q.get("beloning") else [])
              + ([f"scoreboard players set @s wt.titel {i}", "function wt:speler/titel"] if q["id"] == "eind" else []))
    p.zet("prestatie/kijk", r)

    # titel voor je naam: elke toren heeft zijn eigen team, dus de titel staat in de teamkleur
    r = ['data modify storage wt:tmp ti.titel set value ""'] + [f"execute if score @s wt.titel matches {i} run data modify storage wt:tmp ti.titel set value {j(q['naam'] + ' ')}" for i, q in enumerate(P, 1)]
    p.zet("speler/titel", ["execute unless score @s wt.toren matches 1.. run return 0"] + r
          + [f"execute if score @s wt.toren matches {t} run function wt:speler/titel{t}" for t in TORENS])
    for t in TORENS:
        p.zet(f"speler/titel{t}", [f"data modify storage wt:tmp ti.t set value {t}", "function wt:speler/titel_zet with storage wt:tmp ti"])
    p.zet("speler/titel_zet", ['$team modify wt.t$(t) prefix {"text":"$(titel)","color":"gray"}'])
    for i, q in enumerate(P, 1):
        p.zet(f"speler/kies_titel{i}", [f"execute unless {heeft(q)} run return 0", f"scoreboard players set @s wt.titel {i}", "function wt:speler/titel"])
    p.zet("speler/kies_titel0", ["scoreboard players set @s wt.titel 0", "function wt:speler/titel"])
    boek(p, heeft)
    bezoekers(p)


def boek(p, heeft):
    from torens import tekstblok
    knop = lambda label, nr, tip="", kleur="white", breed=150: {"label": {"text": label, "color": kleur}, **({"tooltip": {"text": tip}} if tip else {}), "width": breed, "action": {"type": "minecraft:run_command", "command": f"trigger wt.menu set {nr}"}}
    p.js("data/wt/dialog/boek.json", {"type": "minecraft:multi_action", "title": {"text": T["boek"], "color": "light_purple"}, "external_title": {"text": T["boek"]}, "pause": False, "columns": 2, "body": [{"type": "minecraft:plain_message", "contents": {"text": T["boek_tekst"]}, "width": 380}],
                                      "actions": [knop("Familiars", 2, "Kies welk dier met je meezweeft", "light_purple", 200), *waren.boek_knoppen(), knop("Titels", 3, "Kies de titel voor je naam", "gold", 200), knop("Torenversiering", 4, "Vlaggen, lichtjes en deeltjes", "aqua", 200), knop(S["geheim"]["knop"], 15, "Welke zegels heb je al?", "light_purple", 200), knop(S["spellen"]["knop"], spellen.MENU, S["spellen"]["knop_uitleg"], "green", 200), knop(S["intro"]["knop"], 6, S["intro"]["knop_uitleg"], "yellow", 200), knop("Stop met parkour of race", 5, "", "gray", 200)]})
    for tag in ("quick_actions", "pause_screen_additions"):
        p.js(f"data/minecraft/tags/dialog/{tag}.json", {"values": [{"id": "wt:boek", "required": False}]})
    p.zet("menu/boek", "dialog show @s wt:boek")
    p.zet("menu/toon", '$dialog show @s {type:"minecraft:multi_action",title:{text:"$(titel)",color:"light_purple"},columns:$(kolommen),pause:false,body:[{type:"minecraft:plain_message",contents:{text:"$(uitleg)"},width:360}],actions:$(a)}')
    dieren.menu(p)
    toon = lambda titel, tekst, kol: ["data modify storage wt:menu titel set value " + j(titel), "data modify storage wt:menu uitleg set value " + j(tekst), f"data modify storage wt:menu kolommen set value {kol}", "function wt:menu/toon with storage wt:menu"]
    leeg = "data modify storage wt:menu a set value []"
    erbij = "data modify storage wt:menu a append value "
    r = [leeg]
    for i, q in enumerate(P, 1):
        r += [f"execute if {heeft(q)} unless score @s wt.titel matches {i} run {erbij}{j(knop(q['naam'], 200 + i, uitleg(q), 'gold'))}", f"execute if {heeft(q)} if score @s wt.titel matches {i} run {erbij}{j(knop('✔ ' + q['naam'], 200 + i, uitleg(q), 'yellow'))}",
              f"execute unless {heeft(q)} run {erbij}" + j({"label": {"text": q["naam"], "color": "gray"}, "tooltip": {"text": "Nog te halen: " + uitleg(q)}, "width": 150})]
    p.zet("menu/titels", r + [erbij + j(knop(T["titel_geen"], 200, "", "gray"))] + toon("Titels", T["titels_uitleg"], 2))
    r = [leeg]
    for slot, score, geen in (("vlag", "vlag", "Geen vlag"), ("licht", "licht", "Geen lichtjes"), ("deeltjes", "deel", "Geen deeltjes")):
        for i, v in enumerate(S["versieringen"], 1):
            if v["plek"] == slot:
                q = next(q for q in P if q.get("beloning") == v["id"])
                r += [f"execute if {heeft(q)} unless score @s wt.{score} matches {i} run {erbij}{j(knop(v['naam'], 300 + i, '', 'aqua', 110))}", f"execute if {heeft(q)} if score @s wt.{score} matches {i} run {erbij}{j(knop('✔ ' + v['naam'], 300 + i, '', 'yellow', 110))}",
                      f"execute unless {heeft(q)} run {erbij}" + j({"label": {"text": v["naam"], "color": "gray"}, "tooltip": {"text": f"Nog te halen: {uitleg(q)}"}, "width": 110})]
                p.zet(f"menu/versier{i}", [f"execute unless {heeft(q)} run return 0", f"scoreboard players set @s wt.{score} {i}", "function wt:speler/versier"])
        nr = 320 + ["vlag", "licht", "deeltjes"].index(slot)
        r.append(erbij + j(knop(geen, nr, "", "gray", 110)))
        p.zet(f"menu/versier{nr - 300}", [f"scoreboard players set @s wt.{score} 0", "function wt:speler/versier"])
    p.zet("menu/versieringen", ["execute unless score @s wt.toren matches 1.. run return run tellraw @s " + j({"text": T["eerst_toren"], "color": "yellow"})] + r + toon("Torenversiering", T["versiering_uitleg"], 5))
    p.zet("speler/versier", [f"execute if score @s wt.toren matches {t} run function wt:t{t}/versier_van" for t in TORENS])
    m = f"execute if score #m {TMP} matches "
    p.zet("menu/doe", [f"{O} #m {TMP} = @s wt.menu", "scoreboard players set @s wt.menu 0", "scoreboard players enable @s wt.menu", m + "1 run return run function wt:menu/boek", m + "2 run return run function wt:menu/familiars", m + "3 run return run function wt:menu/titels",
                       m + "4 run return run function wt:menu/versieringen", m + "5 if score @s wt.baan matches 1.. run return run function wt:baan/gestopt", m + "6 run return run function wt:intro/begin", m + "100 run return run function wt:dier/geen", m + "101..130 run return run function wt:menu/doe_dier",
                       m + f"200..{200 + len(P)} run return run function wt:menu/doe_titel", m + "301..322 run return run function wt:menu/doe_versier", m + "15 run return run function wt:menu/geheim", m + f"{balspel.KNOP} run return run function wt:glim/mee", m + "520..599 run return run function wt:kamer/antwoord"] + spellen.menu_regels(m) + waren.menu_regels(m))
    p.zet("menu/doe_dier", [m + f"{100 + i} run return run function wt:dier/kies{i}" for i in range(1, dieren.AANTAL + 1)])
    p.zet("menu/doe_titel", [m + f"{200 + i} run return run function wt:speler/kies_titel{i}" for i in range(len(P) + 1)])
    p.zet("menu/doe_versier", [m + f"{300 + i} run return run function wt:menu/versier{i}" for i in [*range(1, len(V) + 1), 20, 21, 22]])
    x, z = BOEK
    g = plein.GROND
    p.zet("bouw/boek", ["kill @e[tag=wt.boek]", f"setblock {x} {g} {z} gold_block", f"setblock {x} {g + 1} {z} light_weighted_pressure_plate", f"setblock {x - 1} {g + 1} {z} lectern[facing=east,has_book=true]",
                        tekstblok(["wt.boek"], j([{"text": T["boek"], "color": "light_purple", "bold": True}, {"text": "\n" + T["boek_uitleg"], "color": "white", "bold": False}]), f"{x + .1} {g + 3.1} {z + .5}", DONKER, schaal=.9, zicht=.6)])


def knop_regels():
    return [f"execute if entity @s[x={BOEK[0] + .5},y={plein.GROND + 1},z={BOEK[1] + .5},distance=..1] run return run function wt:menu/boek"]


def bezoekers(p):
    """Meer spelers dan torens: wie er geen heeft mag rondkijken, en hoort het als er een vrijkomt."""
    p.zet("speler/vol", [f"scoreboard players set #k {TMP} 0"] + [f"execute if score #t{t} wt.bezet matches 1.. run scoreboard players add #k {TMP} 1" for t in TORENS])
    # wordt uitgevoerd als iedereen zonder toren
    p.zet("bezoeker/melding", ["tellraw @s " + j({"text": T["alles_bezet"], "color": "yellow"}), "tellraw @s " + j({"text": T["alles_bezet_later"], "color": "gray"})])
    p.zet("bezoeker/welkom", ["title @s times 10 80 20", "title @s subtitle " + j({"text": T["bezoeker_onder"], "color": "white"}), "title @s title " + j({"text": T["bezoeker"], "color": "gold"}), "function wt:bezoeker/melding"])
    p.zet("bezoeker/laatste", ["function wt:speler/vol", f"execute if score #k {TMP} matches {len(TORENS)} as @a unless score @s wt.toren matches 1.. run function wt:bezoeker/melding"])
    for t in TORENS:
        p.zet(f"bezoeker/vrij{t}", ["execute as @a unless score @s wt.toren matches 1.. run tellraw @s " + j({"text": T["toren_vrij"].format(toren=t, kleur=S["torens"][t - 1]["naam"].lower()), "color": "green"}),
                                    "execute as @a unless score @s wt.toren matches 1.. at @s run playsound entity.player.levelup player @s ~ ~ ~ .7 1.2"])
    # terug op de server
    p.zet("speler/terug", ["scoreboard players set @s wt.weg 0", "execute unless score @s wt.gezien matches 1.. run return 0", "scoreboard players enable @s wt.menu", "scoreboard players enable @s wt.code", "function wt:waar/begin", "execute if score @s wt.intro matches 1.. run return run function wt:intro/terug", "execute if score @s wt.baan matches 1.. run function wt:baan/weg",
                           "execute unless score @s wt.toren matches 1.. run function wt:speler/weer", "function wt:speler/titel",
                           "execute if entity @s[tag=!wt.steegtip] unless score @s wt.stok matches 1.. run tellraw @s " + j({"text": T["steeg_nieuw"], "color": "gold"}), "tag @s add wt.steegtip"])
