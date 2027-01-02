"""Proef van de Toversteeg op een echte server: winkels, toverstok, spreuken, kleding en snoep.

Gebruik: python3 tests/proef_toveren.py <werkmap> <server.jar> <java> <poort> winkels|spreuken
De geheime kamers, Glimvangst en het bijwerken staan in proef_kamers.py.
"""
import math
import re
import sys
import time

import proef
import steegontwerp as D
import waren
from proef import Bot, Server, eco, eis, munten, zet_geld
from proef_einde import geen_fabriek, heeft, proef_log, wacht
from proef_etages import kies
from proef_extra import tel

S = eco.S
G = D.G
NR = {soort: {d.get("id", i): i for i, d in enumerate(l, 1)} for soort, (l, *_) in waren.SOORTEN.items()}
MENU = {soort: nr for soort, (_, nr, *_) in waren.SOORTEN.items()}
GRATIS = sum(2 ** i for i, d in enumerate(S["spreuken"]) if d["prijs"] == 0)      # deze spreuken krijg je bij je eerste stok
bij = lambda s, naam, x, y, z, yaw=0, pitch=0: (s.c(f"tp {naam} {x} {y} {z} {yaw} {pitch}"), time.sleep(.5))
item = lambda s, naam, plek, wat: "passed" in s.c(f"execute if items entity {naam} {plek} *[custom_data~{{{wat}}}]").lower()
aantal = lambda s, naam, wat: int((re.search(r"(\d+)", s.c(f"clear {naam} *[custom_data~{{{wat}}}] 0")) or [0, 0])[1])
effect = lambda s, naam, wat: f"minecraft:{wat}" in s.c(f"data get entity {naam} active_effects")
pos = lambda s, naam: tuple(float(v) for v in re.findall(r"(-?[\d.]+)d", s.c(f"data get entity {naam} Pos")))
blok = lambda s, x, y, z, b: "passed" in s.c(f"execute if block {x} {y} {z} {b}").lower()
maat = lambda s, naam: float(re.search(r"([\d.]+)$", s.c(f"attribute {naam} minecraft:scale get").strip())[1])


def winkel(s, b, id_):
    """Loopt van de straat naar de knop in de winkel."""
    x, z, _ = D.waar(id_, 1, -3)
    vx, vz, _ = D.waar(id_, 1.5, 3)
    bij(s, b.naam, vx, G + 1, vz)
    sinds, menus = time.time(), b.menus
    mx, mz, _ = D.waar(id_, 1.5, 0)
    b.loop((mx, mz), (mx, 64.1, mz), (x, 64.1, z))         # een klein stapje omhoog voor het tapijt
    wacht(lambda: b.menus > menus, 3)
    return sinds, b.menus > menus


def koop(s, b, soort, id_):
    b.typ(f"trigger wt.menu set {MENU[soort] + NR[soort][id_]}")
    time.sleep(.35)


def stokkeuze(s):
    """Geeft Anna een stok en alle spreuken, om te testen."""
    s.c("execute as Anna run function wt:waar/eerste_stok")
    s.c(f"scoreboard players set Anna wt.spreuken {2 ** len(S['spreuken']) - 1}")
    time.sleep(.4)


def winkels(s):
    print("Winkels")
    a = kies(s, "Anna", 1)
    geen_fabriek(s, 1)
    s.c("kill @e[type=item_display,tag=wt.p1]")
    # lopen: tussen de torens door de straat in
    bij(s, "Anna", .5, 64, -24)
    a.loop((.5, -60), (.5, -84))
    eis("je loopt tussen de torens door de hele straat in", math.dist(pos(s, "Anna"), (.5, 64, -84)) < .6, pos(s, "Anna"))
    a.typ("trigger wt.menu set 14"), time.sleep(.5)
    eis("knop naar het plein werkt", math.dist(pos(s, "Anna"), (.5, 64, 19.5)) < 1)
    a.typ("trigger wt.menu set 13"), time.sleep(.5)
    eis("knop naar de Toversteeg werkt", math.dist(pos(s, "Anna"), (.5, 64, -52.5)) < 1)
    fout = [w["id"] for w in S["steeg"]["winkels"] if w["id"] != "stok" and not (lambda r: r[1] and (w["id"] == "snoep" or a.zag(w["naam"], r[0])))(winkel(s, a, w["id"]))]
    eis("in elke winkel opent het goede menu", not fout, fout)
    koop(s, a, "spreuk", "sleutel")
    eis("zonder toverstok kun je geen spreuk leren", not s.score("Anna", "spreuken"))
    sinds, menu = winkel(s, a, "stok")
    eis("de eerste toverstok is gratis en kiest jou", 1 <= (s.score("Anna", "stok") or 0) <= 6 and s.score("Anna", "stokken") == 2 ** (s.score("Anna", "stok") - 1) and a.zag(S["teksten"]["eerste_stok_titel"], sinds) and s.score("Anna", "spreuken") == GRATIS and s.score("Anna", "stralen") == 3)
    eis("hij ligt in je hand", item(s, "Anna", "hotbar.0", f"wt_stok:{s.score('Anna', 'stok')}"))
    eis("prestatie Stokdrager", wacht(lambda: heeft(s, "Anna", "stok"), 4))
    # kopen: precies de goede prijs, en niet zonder geld
    duur = next(d["prijs"] for d in S["spreuken"] if d["id"] == "sleutel")
    zet_geld(s, "Anna", duur - 1)
    koop(s, a, "spreuk", "sleutel")
    eis("met te weinig geld koop je niets", s.score("Anna", "spreuken") == GRATIS and munten(s, "Anna") == duur - 1)
    zet_geld(s, "Anna", duur)
    koop(s, a, "spreuk", "sleutel")
    eis("precies genoeg geld is genoeg", s.score("Anna", "spreuken") == GRATIS | 4 and munten(s, "Anna") == 0)
    koop(s, a, "spreuk", "sleutel")
    eis("iets wat je al hebt kost niets meer", s.score("Anna", "spreuken") == GRATIS | 4 and munten(s, "Anna") == 0)
    fout, teveel = [], 10 ** 16
    for soort in ("spreuk", "stok", "hoed", "gewaad", "bezem"):             # stralen: zie proef_spellen.py
        lijst, _, bits, keuze, _ = waren.SOORTEN[soort]
        for i, d in enumerate(lijst, 1):
            had = s.score("Anna", bits) or 0
            if had >> (i - 1) & 1:
                continue
            zet_geld(s, "Anna", teveel)
            a.typ(f"trigger wt.menu set {MENU[soort] + i}")
            wacht(lambda: s.score("Anna", bits) != had, .8)
            goed = ((s.score("Anna", bits) or 0) == had and munten(s, "Anna") == teveel) if d["prijs"] < 0 else s.score("Anna", bits) == had | 1 << (i - 1) and munten(s, "Anna") == teveel - d["prijs"] and s.score("Anna", keuze) == i
            if not goed:
                fout.append((soort, d["naam"], munten(s, "Anna"), s.score("Anna", bits)))
    eis("alles kost precies wat erop staat; geheime dingen zijn niet te koop", not fout, fout[:4])
    # dragen
    time.sleep(.3)
    n = len(S["hoeden"]) - 1
    eis("gekochte hoed en gewaad heb je meteen aan", item(s, "Anna", "armor.head", f"wt_hoed:{n}") and all(item(s, "Anna", f"armor.{q}", f"wt_gewaad:{len(S['gewaden'])}") for q in ("chest", "legs", "feet")))
    fout = []
    for i in range(1, n + 1):
        a.typ(f"trigger wt.menu set {MENU['hoed'] + i}")
        if not wacht(lambda: item(s, "Anna", "armor.head", f"wt_hoed:{i}"), 1.5) and i != n:
            fout.append(i)
    for i in range(1, len(S["gewaden"]) + 1):
        a.typ(f"trigger wt.menu set {MENU['gewaad'] + i}")
        if not wacht(lambda: item(s, "Anna", "armor.legs", f"wt_gewaad:{i}"), 1.5) and i != len(S["gewaden"]):
            fout.append(-i)
    eis("je kunt alle hoeden en gewaden wisselen", not fout, fout)
    a.typ(f"trigger wt.menu set {MENU['hoed']}"), time.sleep(.3), a.typ(f"trigger wt.menu set {MENU['gewaad']}"), time.sleep(.4)
    eis("en alles weer uitdoen", not item(s, "Anna", "armor.head", "wt:1b") and not item(s, "Anna", "armor.chest", "wt:1b"))
    koop(s, a, "hoed", "leerling")
    s.c("item replace entity Anna armor.head with air")
    eis("een hoed die kwijt is komt terug", wacht(lambda: item(s, "Anna", "armor.head", "wt_hoed:1"), 4))
    # stok: nooit kwijt, nooit dubbel
    nr = s.score("Anna", "stok")
    s.c("clear Anna warped_fungus_on_a_stick")
    eis("een stok die kwijt is komt terug", wacht(lambda: aantal(s, "Anna", f"wt_stok:{nr}") == 1, 4))
    s.c("execute as Anna run function wt:speler/stok1"), s.c("execute as Anna run function wt:speler/stok2")
    eis("dubbele stokken verdwijnen", wacht(lambda: aantal(s, "Anna", "wt:1b") - 1 == 1, 4), aantal(s, "Anna", "wt:1b"))
    s.c('execute at Anna run summon item ~2 ~1 ~ {Item:{id:"minecraft:warped_fungus_on_a_stick",count:1,components:{"minecraft:custom_data":{wt:1b,wt_stok:1}}}}')
    eis("weggegooide spullen blijven niet liggen", wacht(lambda: "passed" not in s.c("execute if entity @e[type=item]").lower(), 4), s.c("data get entity @e[type=item,limit=1]")[:300])
    # op afstand: kiezen wel, kopen niet
    s.c("scoreboard players set Anna wt.hoeden 1"), zet_geld(s, "Anna", teveel)
    bij(s, "Anna", .5, 64, 19.5)
    koop(s, a, "hoed", "heks"), koop(s, a, "hoed", "leerling")
    eis("buiten de Toversteeg kun je niets kopen, wel aankleden", s.score("Anna", "hoeden") == 1 and munten(s, "Anna") == teveel)
    a.typ("trigger wt.menu set 502"), time.sleep(.3)
    eis("ook geen snoep", munten(s, "Anna") == teveel)
    # menu's in het Toverboek
    fout = []
    for nr, woord in ((7, "Spreuken"), (8, S["teksten"]["kleedkamer"]), (9, "Hoeden"), (10, "Gewaden"), (11, "Bezems"), (12, "Toverstokken"), (15, S["geheim"]["uitleg"]), (1, S["spellen"]["knop"]), (17, S["toverduel"]["knop"]), (20, S["spellen"]["stralen"])):
        sinds, menus = time.time(), a.menus
        a.typ(f"trigger wt.menu set {nr}")
        if not wacht(lambda: a.menus > menus, 2) or nr not in (8, 1, 17) and not a.zag(woord, sinds):
            fout.append((nr, woord))
    eis("alle nieuwe menu's in het Toverboek openen", not fout, fout)
    # opnieuw inloggen: alles blijft
    voor = [s.score("Anna", q) for q in waren.SCORES]
    a.weg()
    a = Bot("Anna", s.poort)
    time.sleep(1)
    eis("na opnieuw inloggen heb je alles nog", [s.score("Anna", q) for q in waren.SCORES] == voor and aantal(s, "Anna", f"wt_stok:{s.score('Anna', 'stok')}") == 1)
    b = Bot("Bram", s.poort)
    time.sleep(1)
    eis("wie nog geen toverstok heeft krijgt niets zomaar", aantal(s, "Bram", "wt:1b") == 0 and not s.score("Bram", "stok"))
    b.typ("trigger wt.menu set 441"), b.typ("trigger wt.menu set 410"), time.sleep(.5)
    eis("menunummers zelf intypen levert niets op", not s.score("Bram", "hoeden") and not s.score("Bram", "spreuken") and munten(s, "Bram") == 0)


def straal_naar(s, b, x, y, z):
    """Kijkrichting vanaf de ogen van de speler naar een punt."""
    px, py, pz = pos(s, b.naam)
    dx, dy, dz = x - px, y - (py + 1.62), z - pz
    return math.degrees(math.atan2(-dx, dz)), math.degrees(-math.atan2(dy, math.hypot(dx, dz)))


def tover(s, b, id_, *richting):
    s.c(f"scoreboard players set {b.naam} wt.spreuk {NR['spreuk'][id_]}")
    s.c(f"scoreboard players set {b.naam} wt.wacht 0")
    b.tover(*richting)
    time.sleep(.3)


def spreuken(s):
    print("Spreuken")
    a = kies(s, "Anna", 1)
    geen_fabriek(s, 1)
    b = Bot("Bram", s.poort)
    time.sleep(.5)
    bij(s, "Anna", .5, 64, 12.5), bij(s, "Bram", .5, 64, 8.5)
    a.tover(0.0, 0.0), time.sleep(.3)
    eis("zonder stok gebeurt er niets", not s.score("Anna", "wacht"))
    stokkeuze(s)
    s.c("scoreboard players set Anna wt.spreuken 7")
    # kiezen met sluipen + rechtermuisknop: 1 -> 2 -> 3 -> de lichtstraal -> 1
    s.c("scoreboard players set Anna wt.spreuk 1")
    a.toetsen(sluip=True), time.sleep(.2)
    rij = []
    for _ in range(4):
        a.tover(180.0, 0.0), time.sleep(.3)
        rij.append(s.score("Anna", "spreuk"))
    a.toetsen(), time.sleep(.2)
    eis("sluipen + klik loopt door de spreuken die je kent", rij == [2, 3, NR["spreuk"]["straal"], 1], rij)
    s.c(f"scoreboard players set Anna wt.spreuken {2 ** len(S['spreuken']) - 1}")
    tover(s, a, "lamp", 180.0, 0.0)
    eis("Lichtbol geeft licht", s.score("Anna", "lamp") > 0 and effect(s, "Anna", "night_vision"))
    w = s.score("Anna", "wacht")
    a.tover(), time.sleep(.2)
    eis("te snel klikken doet niets", s.score("Anna", "wacht") == w)
    tover(s, a, "lamp", 180.0, 0.0)
    eis("nog een keer: licht uit", s.score("Anna", "lamp") == 0 and not effect(s, "Anna", "night_vision"))
    s.c("kill @e[type=firework_rocket]")
    tover(s, a, "vonken", 180.0, -60.0)
    eis("Vonkenregen schiet vuurwerk", not s.score("#s", "tmp") or s.score("#s", "tmp") <= 11)
    sinds = time.time()
    tover(s, a, "sleutel", 180.0, -60.0)
    eis("Sleutelspreuk zegt het als er niets te openen is", a.zag(S["teksten"]["sleutel_niets"], sinds))
    tover(s, a, "bloei", 180.0, 0.0)
    eis("Bloeispreuk: zestien bloemen", tel(s, "wt.bloem") == 16, tel(s, "wt.bloem"))
    tover(s, a, "haas", 180.0, 0.0)
    eis("Hazensprong: snel en hoog", effect(s, "Anna", "speed") and effect(s, "Anna", "jump_boost"))
    tover(s, a, "zweef", 180.0, 0.0)
    eis("Zweefspreuk: omhoog en zacht landen", effect(s, "Anna", "levitation") and effect(s, "Anna", "slow_falling"))
    s.c("effect clear Anna")
    bij(s, "Anna", .5, 64, 12.5), bij(s, "Bram", .5, 64, 8.5)
    tover(s, a, "hoed", *straal_naar(s, a, .5, 65.2, 8.5))
    eis("Gekke hoed: wie je aankijkt krijgt er een", item(s, "Bram", "armor.head", "wt_gek:1b") and not item(s, "Anna", "armor.head", "wt_gek:1b"))
    tover(s, a, "hoed", 0.0, -70.0)
    eis("niemand geraakt: dan krijg je hem zelf", item(s, "Anna", "armor.head", "wt_gek:1b"))
    s.c("scoreboard players set Bram wt.gek 2"), time.sleep(.4)
    eis("na een poosje is de gekke hoed weer weg", not item(s, "Bram", "armor.head", "wt:1b"))
    s.c("scoreboard players set Anna wt.hoeden 1"), s.c("scoreboard players set Anna wt.hoed 1"), s.c("scoreboard players set Anna wt.gek 2")
    eis("en komt je eigen hoed terug", wacht(lambda: item(s, "Anna", "armor.head", "wt_hoed:1"), 3))
    tover(s, a, "klein", 180.0, 0.0)
    eis("Krimpspreuk: klein als een muis", abs(maat(s, "Anna") - .45) < .01, maat(s, "Anna"))
    tover(s, a, "reus", 180.0, 0.0)
    eis("een tweede keer maakt je weer gewoon", maat(s, "Anna") == 1)
    tover(s, a, "reus", 180.0, 0.0)
    eis("Reuzenspreuk: bijna twee keer zo groot", abs(maat(s, "Anna") - 1.9) < .01)
    s.c("scoreboard players set Anna wt.maat 2"), time.sleep(.4)
    eis("na een poosje word je vanzelf weer gewoon", maat(s, "Anna") == 1 and not effect(s, "Anna", "resistance"))
    tover(s, a, "spoor", 180.0, 0.0)
    eis("Regenboogspoor staat aan", s.score("Anna", "spoor") > 0)
    tover(s, a, "dier", 180.0, 0.0)
    d = s.score("Anna", "sdier")
    eis("Sterrendier verschijnt", tel(s, "wt.sdier") == 1 and 1 <= d <= 6 and tel(s, "wt.sd") > 5)
    plekken = []
    for _ in range(12):
        plekken.append(tuple(float(v) for v in re.findall(r"(-?[\d.]+)d", s.c("data get entity @e[tag=wt.sdier,limit=1] Pos"))))
        time.sleep(.3)
    px, _, pz = pos(s, "Anna")
    straal = [math.hypot(x - px, z - pz) for x, _, z in plekken]
    eis("het rent rondjes om je heen", max(straal) < 4 and min(straal) > 1.8 and len({round(x) for x, _, _ in plekken}) > 3, (round(min(straal), 1), round(max(straal), 1)))
    eis("bloemen verdwijnen weer", wacht(lambda: tel(s, "wt.bloem") == 0, 8))
    eis("het dier ook", wacht(lambda: tel(s, "wt.sd") == 0, 12))
    tover(s, a, "dier", 180.0, 0.0)
    eis("het is altijd hetzelfde dier", s.score("Anna", "sdier") == d)
    # niets verandert aan de wereld, en op een baan werken beweegspreuken niet
    tover(s, a, "klein", 180.0, 0.0)
    bij(s, "Anna", 30.5, 64, 33.5)
    a.loop((33.5, 33.5))
    eis("aan de start van parkour ben je weer gewoon", wacht(lambda: s.score("Anna", "baan") == 1, 3) and maat(s, "Anna") == 1)
    fout = []
    for id_ in ("haas", "zweef", "klein", "reus"):
        tover(s, a, id_, 180.0, 0.0)
        if maat(s, "Anna") != 1 or any(effect(s, "Anna", e) for e in ("speed", "levitation", "jump_boost")):
            fout.append(id_)
    eis("valsspelen met spreuken kan niet tijdens parkour", not fout, fout)
    a.typ("trigger wt.menu set 5"), time.sleep(.4)
    # snoep
    zet_geld(s, "Anna", 100_000)
    vx, vz, _ = D.waar("snoep", 1, -1)
    bij(s, "Anna", vx, 64, vz)
    fout = []
    wat = {"kikker": lambda: effect(s, "Anna", "jump_boost"), "veer": lambda: effect(s, "Anna", "levitation"), "gloei": lambda: effect(s, "Anna", "glowing"), "peper": lambda: s.score("Anna", "peper") > 0, "dieren": lambda: s.score("Anna", "geluid") > 0}
    for i, q in enumerate(S["snoep"], 1):
        s.c("effect clear Anna"), s.c("scoreboard players set Anna wt.peper 0"), s.c("scoreboard players set Anna wt.geluid 0")
        voor = munten(s, "Anna")
        a.typ(f"trigger wt.menu set {500 + i}"), wacht(lambda: munten(s, "Anna") != voor, 2), time.sleep(.1)
        if munten(s, "Anna") != voor - q["prijs"] or not (wat[q["id"]]() if q["id"] in wat else any(f() for f in wat.values())):
            fout.append(q["id"])
    eis("elk snoepje kost wat het kost en doet iets", not fout, fout)
    tover(s, a, "klein", 180.0, 0.0)
    klein = maat(s, "Anna")
    a.weg()
    a = Bot("Anna", s.poort)
    time.sleep(.5)
    s.c("scoreboard players set Anna wt.maat 2"), time.sleep(.5)
    eis("wie opnieuw inlogt wordt gewoon weer groot", klein == .45 and maat(s, "Anna") == 1)


def klaar():
    print(f"\n{sum(proef.UIT)} van {len(proef.UIT)} goed")
    sys.exit(not all(proef.UIT))


def draai(delen):
    werk, jar, java, poort, deel = sys.argv[1:6]
    s = Server(werk, jar, java, int(poort), nieuw=True).start()
    try:
        s.installeer()
        delen[deel](s)
        proef_log(s)
    finally:
        s.stop()
    klaar()


if __name__ == "__main__":
    draai({"winkels": winkels, "spreuken": spreuken})
