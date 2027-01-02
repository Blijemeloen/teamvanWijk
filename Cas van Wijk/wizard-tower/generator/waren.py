"""Alles wat je in de Toversteeg kunt kopen of in een geheime kamer vindt: kopen, kiezen, dragen en de menu's ervoor.

Per soort staat in één score welke je hebt (als bits) en in een andere welke je gebruikt. Die blijven na een Ascensie.
"""
from ascensie import O
from eco import S
from pak import T, TMP, j
from straalsoorten import icoon

MLD = 10**9
# soort -> (lijst, eerste menunummer, score met wat je hebt, score met je keuze, winkel)
SOORTEN = {"spreuk": (S["spreuken"], 400, "spreuken", "spreuk", "boek"), "stok": (S["stokken"], 420, "stokken", "stok", "stok"), "hoed": (S["hoeden"], 440, "hoeden", "hoed", "hoed"),
           "gewaad": (S["gewaden"], 460, "gewaden", "gewaad", "gewaad"), "bezem": (S["bezems"], 480, "bezems", "bezemk", "bezem"), "straal": (S["stralen"], 600, "stralen", "straal", "stok")}
SCORES = [q for _, _, a, b, _ in SOORTEN.values() for q in (a, b)] + ["stralen2"]
PER_VAK = 30                                 # zo veel bits passen er in een score; straal 31 en verder staat in stralen2
NAAM = {"spreuk": "Spreuken", "stok": "Toverstokken", "hoed": "Hoeden", "gewaad": "Gewaden", "bezem": "Bezems", "straal": S["spellen"]["stralen"]}
SNOEP, SNOEP_NR = S["snoep"], 500
STRALEN_NR, BLAD_NR = 20, 680                # alle stralen; 680 en verder = een bladzijde per zeldzaamheid
STEEG = "x=-16,y=40,z=-98,dx=42,dy=60,dz=44"   # hier mag je kopen
WINKEL = {w["id"]: w for w in S["steeg"]["winkels"]}
# plaatje naast de naam in de menu's: gewone Minecraft-plaatjes die nergens anders in het spel te zien zijn.
# Het texture pack tekent er de echte spreuk, stok of hoed overheen. Snoep ligt zo ook in de winkel.
PLAAT = {"spreuk": ("glowstone_dust", "blaze_powder", "trial_key", "pink_petals", "rabbit_foot", "phantom_membrane", "bucket", "iron_nugget", "golden_apple", "magenta_dye", "name_tag", "prismarine_shard"),
         "stok": ("stick", "breeze_rod", "blaze_rod", "bone", "bamboo", "arrow"), "hoed": ("chainmail_helmet", "wheat_seeds", "netherite_helmet", "mushroom_stew", "dragon_breath", "brown_egg", "diamond_helmet", "golden_helmet", "turtle_helmet"),
         "gewaad": ("chainmail_chestplate", "turtle_scute", "diamond_chestplate", "copper_chestplate", "iron_chestplate", "netherite_chestplate", "emerald", "golden_chestplate"), "bezem": ("wheat", "fire_charge", "snowball", "gold_ingot"),
         "snoep": ("cocoa_beans", "slime_ball", "sugar", "glow_ink_sac", "beetroot", "honey_bottle")}
assert all(len(PLAAT[q]) == len(l) for q, l in [(q, v[0]) for q, v in SOORTEN.items() if q != "straal"] + [("snoep", SNOEP)])
ZELDZAAM = S["familiars"]["soorten"]         # stralen hebben dezelfde zeldzaamheden als familiars


BLADEN = [(q, sorted((i for i, d in enumerate(S["stralen"], 1) if d["soort"] == q), key=lambda i: S["stralen"][i - 1]["prijs"])) for q in ZELDZAAM]


def vak(soort, i):
    """In welke score staat of je nummer i hebt, en welk bit is het?"""
    n, bit = divmod(i - 1, PER_VAK)
    return SOORTEN[soort][2] + (str(n + 1) if n else ""), 2 ** bit


LICHT = 2 ** next(i for i, d in enumerate(S["spreuken"]) if d["id"] == "straal")


def gratis(lijst):
    return sum(2 ** i for i, d in enumerate(S[lijst]) if d["prijs"] == 0)


def plaat(soort, i):
    if soort == "straal":
        return icoon(S["stralen"][i - 1]["id"])
    return {"type": "object", "atlas": "minecraft:items", "sprite": f"minecraft:item/{PLAAT[soort][i - 1]}"}


def prijs_tekst(n):
    if n < 10**6 or n % 10**5 and n < MLD:
        return f"{n:,}".replace(",", ".")
    for deel, naam in ((10**18, "trln"), (10**15, "bld"), (10**12, "bln"), (MLD, "mld"), (10**6, "mln")):
        if n >= deel:
            return f"{n / deel:g} {naam}".replace(".", ",")


def voorwerp(soort, i):
    """Het voorwerp met zijn merkje; het texture pack maakt er de echte stok of hoed van."""
    d = SOORTEN[soort][0][i - 1]
    naam = f'item_name={j({"text": d["naam"], "color": "light_purple" if soort == "stok" else "aqua"})}'
    if soort == "stok":
        uitleg = ",".join(j({"text": regel.strip(), "color": "gray", "italic": False}) for regel in T["stok_uitleg"].rstrip(".").split(". "))
        return (f'minecraft:warped_fungus_on_a_stick[custom_data={{wt:1b,wt_stok:{i}}},item_model="minecraft:{d["voorwerp"]}",custom_model_data={{strings:["wt_stok{i}"]}},{naam},lore=[{uitleg}],unbreakable={{}},'
                'tooltip_display={hidden_components:["minecraft:unbreakable"]}]')
    return f'minecraft:{d["voorwerp"]}[custom_data={{wt:1b,wt_hoed:{i}}},custom_model_data={{strings:["wt_hoed{i}"]}},{naam},enchantments={{"minecraft:binding_curse":1}},enchantment_glint_override=false]'


def gewaad(i):
    d = S["gewaden"][i - 1]
    vorm, stof = d["rand"]
    rest = f'custom_data={{wt:1b,wt_gewaad:{i}}},custom_model_data={{strings:["wt_gewaad{i}"]}},trim={{pattern:"minecraft:{vorm}",material:"minecraft:{stof}"}},item_name={j({"text": d["naam"], "color": "aqua"})},enchantments={{"minecraft:binding_curse":1}},enchantment_glint_override=false,unbreakable={{}},tooltip_display={{hidden_components:["minecraft:unbreakable","minecraft:dyed_color","minecraft:trim","minecraft:attribute_modifiers","minecraft:enchantments"]}}'
    return [(plek, f"minecraft:leather_{stuk}[dyed_color={k},{rest}]") for plek, stuk, k in zip(("chest", "legs", "feet"), ("chestplate", "leggings", "boots"), d["kleur"])]


def maak(p):
    assert all(len(l) < 20 for q, (l, *_) in SOORTEN.items() if q != "straal") and len(S["stralen"]) <= 2 * PER_VAK and [d["prijs"] for d in S["stralen"][:2]] == [0, 0]
    p.zet("waar/begin", [f"scoreboard players add @s wt.{q} 0" for q in SCORES] + ["execute if score @s wt.bezems matches 0 run scoreboard players set @s wt.bezems 1", "execute if score @s wt.bezemk matches 0 run scoreboard players set @s wt.bezemk 1",
                          f"execute if score @s wt.stralen matches 0 run scoreboard players set @s wt.stralen {gratis('stralen')}", "execute if score @s wt.straal matches 0 run scoreboard players set @s wt.straal 1",
                          # de Lichtstraal kwam er in versie 8 bij; wie al een stok had krijgt hem ook
                          f"execute if score @s wt.stok matches 1.. if score @s wt.spreuken matches ..{LICHT - 1} run scoreboard players add @s wt.spreuken {LICHT}", f"scoreboard players set #n {TMP} 2",
                          f"scoreboard players set #w {TMP} 0", f"execute if entity @s[{STEEG}] run scoreboard players set #w {TMP} 1"])
    # betalen: #ph en #pl zijn de prijs; #ok is 1 als het gelukt is
    p.zet("speler/betaal", f"""
        scoreboard players set #ok {TMP} 0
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
        scoreboard players set #ok {TMP} 1
    """)
    for soort in SOORTEN:
        per_soort(p, soort)
    dragen(p)
    eerste_stok(p)
    snoep(p)
    menus(p)


def per_soort(p, soort):
    lijst, nr, _, keuze, _ = SOORTEN[soort]
    for score in dict.fromkeys(vak(soort, i)[0] for i in range(1, len(lijst) + 1)):
        p.zet(f"waar/heeft_{score}", [f"{O} #k {TMP} = @s wt.{score}", f"{O} #k {TMP} /= #m {TMP}", f"{O} #k {TMP} %= #n {TMP}"])
    for i, d in enumerate(lijst, 1):
        bits, bit = vak(soort, i)
        r = ["function wt:waar/begin", f"scoreboard players set #m {TMP} {bit}", f"function wt:waar/heeft_{bits}", f"execute if score #k {TMP} matches 1 run return run function wt:waar/kies_{soort}{i}"]
        if d["prijs"] >= 0:
            r += [f"execute unless score @s wt.stok matches 1.. run return run tellraw @s " + j({"text": T["stok_nodig"], "color": "yellow"})] if soort in ("spreuk", "stok", "straal") else []
            r += [f"execute if score #w {TMP} matches 0 run return run tellraw @s " + j({"text": T["waar_ver"], "color": "yellow"}), f"scoreboard players set #ph {TMP} {d['prijs'] // MLD}", f"scoreboard players set #pl {TMP} {d['prijs'] % MLD}", "function wt:speler/betaal",
                  f"execute if score #ok {TMP} matches 0 run return 0", f"function wt:waar/krijg_{soort}{i}"]
        p.zet(f"waar/{soort}{i}", r)
        p.zet(f"waar/krijg_{soort}{i}", ["function wt:waar/begin", f"scoreboard players set #m {TMP} {bit}", f"function wt:waar/heeft_{bits}", f"execute if score #k {TMP} matches 1 run return 0", f"{O} @s wt.{bits} += #m {TMP}",
                                          "tellraw @s " + j([{"text": T["spreuk_geleerd"] if soort == "spreuk" else T["waar_gekocht"], "color": "light_purple"}, plaat(soort, i), {"text": " " + d["naam"], "color": "aqua"}] + ([{"text": "\n" + d["uitleg"], "color": "gray"}] if "uitleg" in d else [])),
                                          "execute at @s run particle end_rod ~ ~1 ~ .5 .8 .5 .06 30 normal", "execute at @s run playsound entity.player.levelup player @a[distance=..12] ~ ~ ~ .5 1.4", f"function wt:waar/kies_{soort}{i}"])
        naam = lambda voor: "title @s actionbar " + j([{"text": voor, "color": "light_purple"}, plaat(soort, i), {"text": " " + d["naam"], "color": "aqua"}])
        if soort in ("hoed", "gewaad"):      # nog een keer kiezen = uitdoen
            r = [f"execute if score @s wt.{keuze} matches {i} run return run function wt:waar/uit_{soort}", f"scoreboard players set @s wt.{keuze} {i}", "function wt:speler/kleed", "execute at @s run playsound item.armor.equip_leather player @s ~ ~ ~ 1 1"]
        elif soort == "stok":
            r = [f"scoreboard players set @s wt.stok {i}", "function wt:speler/stok_geef"]
        else:
            r = [f"scoreboard players set @s wt.{keuze} {i}", "execute at @s run playsound block.amethyst_block.chime player @s ~ ~ ~ 1 1.4"]
        p.zet(f"waar/kies_{soort}{i}", r + [naam("✦ "), "scoreboard players set @s wt.meld 8"])
    if soort in ("hoed", "gewaad"):
        p.zet(f"waar/uit_{soort}", [f"scoreboard players set @s wt.{keuze} 0", "function wt:speler/kleed"])
    p.zet(f"waar/doe_{soort}", [f"execute if score #m {TMP} matches {nr + i} run return run function wt:waar/{soort}{i}" for i in range(1, len(lijst) + 1)] + ([f"execute if score #m {TMP} matches {nr} run function wt:waar/uit_{soort}"] if soort in ("hoed", "gewaad") else []))


def dragen(p):
    """Kleding en stok horen bij je scores: wie ze kwijt is krijgt ze terug, en weggegooide spullen verdwijnen."""
    heeft = lambda plek, wat: f"items entity @s {plek} *[custom_data~{{{wat}}}]"
    r = []
    for i in range(1, len(S["hoeden"]) + 1):
        r.append(f"execute unless score @s wt.gek matches 1.. if score @s wt.hoed matches {i} unless {heeft('armor.head', f'wt_hoed:{i}')} run item replace entity @s armor.head with {voorwerp('hoed', i)}")
    r.append(f"execute unless score @s wt.gek matches 1.. unless score @s wt.hoed matches 1.. if {heeft('armor.head', 'wt:1b')} run item replace entity @s armor.head with air")
    for i in range(1, len(S["gewaden"]) + 1):
        r.append(f"execute if score @s wt.gewaad matches {i} unless {heeft('armor.chest', f'wt_gewaad:{i}')} run function wt:speler/gewaad{i}")
        p.zet(f"speler/gewaad{i}", [f"item replace entity @s armor.{plek} with {wat}" for plek, wat in gewaad(i)])
    r += [f"execute unless score @s wt.gewaad matches 1.. if {heeft('armor.' + plek, 'wt:1b')} run item replace entity @s armor.{plek} with air" for plek in ("chest", "legs", "feet")]
    p.zet("speler/kleed", r)
    p.zet("speler/stok_geef", ["clear @s *[custom_data~{wt:1b,wt_los:1b}]"] + [f"clear @s *[custom_data~{{wt_stok:{i}}}]" for i in range(1, len(S["stokken"]) + 1)]
          + [f"execute if score @s wt.stok matches {i} run return run function wt:speler/stok{i}" for i in range(1, len(S["stokken"]) + 1)])
    for i in range(1, len(S["stokken"]) + 1):
        p.zet(f"speler/stok{i}", [f"execute unless items entity @s hotbar.0 * run return run item replace entity @s hotbar.0 with {voorwerp('stok', i)}", f"give @s {voorwerp('stok', i)}"])
    r = ["execute if entity @s[gamemode=spectator] run return 0", "function wt:speler/kleed", "execute unless score @s wt.stok matches 1.. run return 0", f"scoreboard players set #k {TMP} 0"]
    r += [f"execute if score @s wt.stok matches {i} store result score #k {TMP} run clear @s *[custom_data~{{wt_stok:{i}}}] 0" for i in range(1, len(S["stokken"]) + 1)]
    r.append(f"execute store result score #q {TMP} run clear @s minecraft:warped_fungus_on_a_stick 0")
    p.zet("speler/spullen", r + [f"execute unless score #k {TMP} matches 1 run return run function wt:speler/stok_geef", f"execute unless score #q {TMP} matches 1 run function wt:speler/stok_geef"])
    p.zet("speler/spullen_tik", ["execute as @e[type=item] if items entity @s contents *[custom_data~{wt:1b}] run kill @s", "execute as @a[scores={wt.gezien=1..}] run function wt:speler/spullen"])


def eerste_stok(p):
    n = len(S["stokken"])
    p.zet("waar/eerste_stok", ["function wt:waar/begin", "execute if score @s wt.stok matches 1.. run return 0", f"execute store result score @s wt.stok run random value 1..{n}"]
          + [f"execute if score @s wt.stok matches {i} run scoreboard players set @s wt.stokken {2 ** (i - 1)}" for i in range(1, n + 1)]
          + [f"scoreboard players set @s wt.spreuken {gratis('spreuken')}", "scoreboard players set @s wt.spreuk 1", "function wt:speler/stok_geef", "tellraw @s " + j({"text": T["eerste_stok"], "color": "gold", "italic": True}), "title @s times 10 60 20"]
          + [f"execute if score @s wt.stok matches {i} run title @s subtitle {j({'text': d['naam'], 'color': 'aqua'})}" for i, d in enumerate(S["stokken"], 1)]
          + ["title @s title " + j({"text": T["eerste_stok_titel"], "color": "light_purple"}), "tellraw @s " + j({"text": T["stok_uitleg"], "color": "aqua"}),
             "execute at @s run particle end_rod ~ ~1.2 ~ .6 .8 .6 .12 70 normal", "execute at @s run particle totem_of_undying ~ ~1.2 ~ .4 .6 .4 .3 40 normal", "execute at @s run playsound block.beacon.activate player @a[distance=..12] ~ ~ ~ .8 1.5", "execute at @s run playsound block.amethyst_block.resonate player @a[distance=..12] ~ ~ ~ 1 .8"])


def snoep(p):
    for i, d in enumerate(SNOEP, 1):
        p.zet(f"waar/snoep{i}", ["function wt:waar/begin", f"execute if score #w {TMP} matches 0 run return run tellraw @s " + j({"text": T["waar_ver"], "color": "yellow"}), "execute if score @s wt.baan matches 1.. run return 0", f"scoreboard players set #ph {TMP} 0", f"scoreboard players set #pl {TMP} {d['prijs']}",
                                 "function wt:speler/betaal", f"execute if score #ok {TMP} matches 0 run return 0", "execute at @s run playsound entity.generic.eat player @a[distance=..10] ~ ~ ~ 1 1", "title @s actionbar " + j([{"text": "✦ "}, plaat("snoep", i), {"text": " " + d["naam"], "color": "light_purple"}]), "scoreboard players set @s wt.meld 8", f"function wt:snoep/{d['id']}"])
    p.zet("waar/doe_snoep", [f"execute if score #m {TMP} matches {SNOEP_NR + i} run return run function wt:waar/snoep{i}" for i in range(1, len(SNOEP) + 1)])


def knop(label, nr=None, tip="", kleur="white", breed=150, beeld=None):
    actie = {"action": {"type": "minecraft:run_command", "command": f"trigger wt.menu set {nr}"}} if nr is not None else {}
    tekst = {"text": label, "color": kleur} if beeld is None else {"text": "", "extra": [beeld, {"text": "  " + label, "color": kleur}]}
    return {"label": tekst, **({"tooltip": {"text": tip}} if tip else {}), "width": breed, **actie}


def toon(titel, tekst, kol):
    return ["data modify storage wt:menu titel set value " + j(titel), "data modify storage wt:menu uitleg set value " + j(tekst), f"data modify storage wt:menu kolommen set value {kol}", "function wt:menu/toon with storage wt:menu"]


def keuzes(soort, nummers):
    """De knoppen van een menu: wat je al hebt kun je kiezen, de rest kun je in de winkel kopen."""
    lijst, nr, _, keuze, _ = SOORTEN[soort]
    erbij, r = "data modify storage wt:menu a append value ", []
    regel = lambda *q: "\n".join(x for x in q if x)
    for i in nummers:
        d, (bits, bit) = lijst[i - 1], vak(soort, i)
        tip, prijs = d.get("uitleg", ""), prijs_tekst(max(0, d["prijs"]))
        kleur = ZELDZAAM[d["soort"]]["kleur"] if soort == "straal" else None
        doe = lambda als, *k: f"execute if score #k {TMP} matches {als} run {erbij}{j(knop(*k))}"
        r += [f"scoreboard players set #m {TMP} {bit}", f"function wt:waar/heeft_{bits}",
              doe(f"1 unless score @s wt.{keuze} matches {i}", d["naam"], nr + i, tip, kleur or "aqua", 198, plaat(soort, i)), doe(f"1 if score @s wt.{keuze} matches {i}", "✔ " + d["naam"], nr + i, tip, "yellow", 198, plaat(soort, i))]
        if d["prijs"] < 0:
            r.append(doe("0", T["onbekend"], None, T["waar_geheim"], "dark_gray", 198))
        else:
            r += [doe(f"0 if score #w {TMP} matches 1", d["naam"] + " · " + prijs, nr + i, regel(tip, T["prijs"].format(prijs=prijs)), kleur or "white", 198, plaat(soort, i)),
                  doe(f"0 if score #w {TMP} matches 0", d["naam"], None, regel(tip, T["waar_tekoop"].format(prijs=prijs)), "gray", 198, plaat(soort, i))]
    return r


def menus(p):
    erbij = "data modify storage wt:menu a append value "
    begin = ["function wt:waar/begin", "data modify storage wt:menu a set value []"]
    for soort, (lijst, nr, _, _, winkel) in SOORTEN.items():
        if soort == "straal":
            continue
        r = begin + keuzes(soort, range(1, len(lijst) + 1))
        if soort in ("hoed", "gewaad"):
            r.append(erbij + j(knop(T["waar_geen"], nr, "", "gray", 198)))
        w = WINKEL[winkel]
        p.zet(f"menu/{soort}", r + toon(NAAM[soort], T["stok_uitleg"] if soort == "spreuk" else T["kleedkamer_uitleg"], 2))
        p.zet(f"winkel/{soort}", ["scoreboard players set @s wt.op 1"] + (["execute unless score @s wt.stok matches 1.. run return run function wt:waar/eerste_stok"] if winkel == "stok" else []) + r + toon(w["naam"], f"{w['winkelier']}: “{w['groet']}”", 2))
    # de stralen: eerst kiezen hoe zeldzaam, dan pas welke
    soorten = [knop(f"{q.capitalize()} · {len(l)} {NAAM['straal'].lower()}", BLAD_NR + k, "", ZELDZAAM[q]["kleur"], 240, plaat("straal", l[len(l) // 2])) for k, (q, l) in enumerate(BLADEN)]
    r, w = ["data modify storage wt:menu a set value []"] + [erbij + j(b) for b in soorten], WINKEL["stok"]
    p.zet("menu/straal", r + toon(NAAM["straal"], S["spellen"]["stralen_uitleg"], 1))
    p.zet("winkel/straal", ["scoreboard players set @s wt.op 1", "execute unless score @s wt.stok matches 1.. run return run function wt:waar/eerste_stok"] + r + toon(w["naam"], f"{w['winkelier']}: “{S['spellen']['stralen_groet']}”", 1))
    for k, (q, l) in enumerate(BLADEN):
        p.zet(f"menu/straal{k}", begin + keuzes("straal", l) + [erbij + j(knop(S["spellen"]["stralen_terug"], STRALEN_NR, "", "gray", 198))] + toon(f"{NAAM['straal']} · {q}", S["spellen"]["stralen_uitleg"], 2))
    w = WINKEL["snoep"]
    p.js("data/wt/dialog/snoep.json", {"type": "minecraft:multi_action", "title": {"text": w["naam"], "color": "light_purple"}, "pause": False, "columns": 2, "body": [{"type": "minecraft:plain_message", "contents": {"text": f"{w['winkelier']}: “{w['groet']}”"}, "width": 360}],
                                       "actions": [knop(f"{d['naam']} · {prijs_tekst(d['prijs'])}", SNOEP_NR + i, d["uitleg"], "light_purple", 198, plaat("snoep", i)) for i, d in enumerate(SNOEP, 1)]})
    p.zet("winkel/snoep", "dialog show @s wt:snoep")
    p.js("data/wt/dialog/kleed.json", {"type": "minecraft:multi_action", "title": {"text": T["kleedkamer"], "color": "light_purple"}, "pause": False, "columns": 1, "body": [{"type": "minecraft:plain_message", "contents": {"text": T["kleedkamer_uitleg"]}, "width": 260}],
                                       "actions": [knop(NAAM[q], 9 + i, "", "aqua", 200) for i, q in enumerate(("hoed", "gewaad", "bezem", "stok"))] + [knop(NAAM["straal"], STRALEN_NR, S["spellen"]["stralen_uitleg"], "green", 200)]})


def boek_knoppen():
    return [knop("Spreuken", 7, "Kies welke spreuk je stok doet", "light_purple", 200), knop(T["kleedkamer"], 8, "Hoed, gewaad, bezem en toverstok", "aqua", 200), knop(T["naar_steeg"], 13, S["steeg"]["onder"], "gold", 200), knop(T["naar_plein"], 14, "", "gold", 200)]


def menu_regels(m):
    """Regels voor menu/doe: m is de voorwaarde op het gekozen nummer."""
    uit = [m + "7 run return run function wt:menu/spreuk", m + "8 run return run dialog show @s wt:kleed"] + [m + f"{9 + i} run return run function wt:menu/{q}" for i, q in enumerate(("hoed", "gewaad", "bezem", "stok"))] + [m + f"{STRALEN_NR} run return run function wt:menu/straal"]
    uit += [m + "13 run return run function wt:menu/naar_steeg", m + "14 run return run function wt:menu/naar_plein"]
    uit += [m + f"{nr}..{nr + (2 * PER_VAK if soort == 'straal' else 19)} run return run function wt:waar/doe_{soort}" for soort, (_, nr, *_) in SOORTEN.items()]
    uit += [m + f"{BLAD_NR + k} run return run function wt:menu/straal{k}" for k in range(len(BLADEN))]
    return uit + [m + f"{SNOEP_NR}..{SNOEP_NR + 19} run return run function wt:waar/doe_snoep"]
