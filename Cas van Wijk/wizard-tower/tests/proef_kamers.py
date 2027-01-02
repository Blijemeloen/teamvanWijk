"""Proef van de geheime kamers, het vrijwillige balspel Glimvangst en het bijwerken van een bestaande wereld.

Gebruik: python3 tests/proef_kamers.py <werkmap> <server.jar> <java> <poort> kamers|glimvangst|bijwerken [oud datapack.zip]
"""
import math
import re
import sys
import time

from proef import Bot, Server, eis, munten, zet_geld      # eerst: deze wijst de weg naar generator/
import balspel
import kamerontwerp as K
import kamers
from proef_einde import geen_fabriek, heeft, proef_log, wacht
from proef_etages import kies
from proef_extra import tel
from proef_toveren import GRATIS, D, NR, S, aantal, bij, blok, draai, item, klaar, pos, stokkeuze, tover, winkel


def geheim(s):
    print("Geheime kamers")
    a = kies(s, "Anna", 1)
    b = Bot("Bram", s.poort)
    stokkeuze(s)
    kx, kz = K.KAST
    kast = lambda: "passed" in s.c(f"execute if block {kx} 64 {kz} air if block {kx} 65 {kz - 1} air").lower()
    # kamer 1: door de boekenkast, de trap af, naar het schilderij
    bij(s, "Anna", kx + .5, 64, kz - 2.5)
    eis("de boekenkast zit dicht", not kast())
    tover(s, a, "sleutel", 180.0, 0.0)
    eis("de verkeerde kant op toveren opent niets", not kast())
    tover(s, a, "sleutel", 0.0, 10.0)
    eis("de Sleutelspreuk opent de boekenkast", kast())
    a.loop((kx + .5, kz + 1.5))
    x = kx + .5
    for i in range(1, 14):                   # de trap af, net als een echte speler
        x -= 1
        a.loop((x, 64 - i + 1, kz + 1.5), (x, 64 - i, kz + 1.5))
    eis("de trap loopt helemaal door naar beneden", abs(pos(s, "Anna")[1] - (64 - 13)) < .1, pos(s, "Anna"))
    a.loop((x, 51.1, kz + 1.5), (x - 1, 51.1, kz + 1.5), (K.SCHILDERPLAAT[0] + .5, 51.1, kz + 1.5))
    eis("je staat in de Fluistergalerij", wacht(lambda: s.score("Anna", "kamer") == 1, 2), pos(s, "Anna"))
    sinds, menus = time.time(), a.menus
    a.loop((K.SCHILDERPLAAT[0] + .5, 51.1, K.SCHILDERPLAAT[1] + .5))
    eis("het schilderij vertelt een raadsel", wacht(lambda: a.menus > menus, 2))
    sinds = time.time()
    fout = S["raadsels"][0]["goed"] % 3 + 1
    a.typ(f"trigger wt.menu set {520 + fout}"), time.sleep(.4)
    eis("een fout antwoord telt niet", s.score("Anna", "raad") == 0 and a.zag(S["geheim"]["raadsel_fout"], sinds))
    for i, q in enumerate(S["raadsels"]):
        a.typ(f"trigger wt.menu set {520 + 10 * i + q['goed']}"), time.sleep(.4)
    eis("alle raadsels goed: eerste zegel", s.score("Anna", "zegels") == 1 and wacht(lambda: heeft(s, "Anna", "kamer1"), 4), s.score("Anna", "zegels"))
    b.typ("trigger wt.menu set 522"), time.sleep(.3)
    eis("raadsels beantwoorden kan alleen bij het schilderij", not s.score("Bram", "raad"))
    eis("de boekenkast gaat vanzelf weer dicht", wacht(lambda: not kast(), 12))
    ux, uz = K.UIT[1]
    a.loop((ux + 2.5, 51.1, uz + .5), (ux + .5, 51.1, uz + .5)), time.sleep(.3)
    eis("de gouden knop brengt je naar buiten", math.dist(pos(s, "Anna"), (.5, 64, -70.5)) < 1, pos(s, "Anna"))
    # runen: alleen te lezen met licht
    cijfers = [s.score(f"#code{i}", "sys") for i in range(1, 5)]
    eis("elke server heeft een eigen code", all(0 <= c <= 9 for c in cijfers) and s.score("#code", "sys") == int("1" + "".join(map(str, cijfers))), cijfers)
    gelezen, donker = 0, 0
    s.c("scoreboard players set Anna wt.lamp 0")
    for i, (rx, rz) in enumerate(K.RUNEN, 1):
        bij(s, "Anna", rx + 3.5, 64, rz + .5)
        sinds = time.time()
        time.sleep(.8)
        donker += a.zag(S["geheim"]["rune"].format(nr=i), sinds)
        tover(s, a, "lamp", 90.0, 0.0), time.sleep(.8)
        gelezen += a.zag(S["geheim"]["rune"].format(nr=i), sinds)
        tover(s, a, "lamp", 90.0, 0.0)
    eis("runen zie je alleen met een Lichtbol", gelezen == 4 and donker == 0, (gelezen, donker))
    # kamer 2: de code van de uil
    ux, uz = K.UIL
    bij(s, "Anna", ux - 2.5, 64, uz + .5)
    menus = a.menus
    a.loop((ux + .5, 64, uz + .5))
    eis("de uil vraagt om een code", wacht(lambda: a.menus > menus, 2))
    a.typ(f"trigger wt.code set {10000 + (s.score('#code', 'sys') - 10000 + 1) % 10000}"), time.sleep(.5)
    eis("een verkeerde code doet niets", blok(s, ux, 64, uz, "light_weighted_pressure_plate") and pos(s, "Anna")[1] == 64)
    a.typ(f"trigger wt.code set {s.score('#code', 'sys')}"), time.sleep(.5)
    eis("met de goede code verdwijnt de grond", blok(s, ux, 63, uz, "air"))
    a.loop((ux + .5, K.K2[1] + .1, uz + .5), stap=.6)
    eis("je valt zachtjes in de Schatkamer", wacht(lambda: s.score("Anna", "kamer") == 2, 2) and abs(pos(s, "Anna")[1] - K.K2[1]) < .3, pos(s, "Anna"))
    eis("het luik gaat weer dicht", wacht(lambda: blok(s, ux, 63, uz, "gold_block") and blok(s, ux, 64, uz, "light_weighted_pressure_plate"), 5))
    zet_geld(s, "Anna", 0)
    zx, zz = K.ZEGEL[2]
    a.loop((zx + .5, K.K2[1], zz + .5))
    eis("tweede zegel en een handvol goud", wacht(lambda: s.score("Anna", "zegels") == 3, 2) and munten(s, "Anna") > 0, munten(s, "Anna"))
    # de sterrentoren blijft dicht zonder drie zegels
    dz = D.TOREN[1] + 4
    bij(s, "Anna", .5, 64, dz + 3.5)
    sinds = time.time()
    tover(s, a, "sleutel", 180.0, 5.0)
    eis("met twee zegels blijft de sterrentoren dicht", not blok(s, 0, 65, dz, "air") and a.zag(S["geheim"]["deur_dicht"].strip(), sinds))
    # kamer 3: klein door het muizenhol
    gx, gz = K.GAT
    bij(s, "Anna", gx + 3.5, 64, gz + .5)
    tover(s, a, "klein", 90.0, 0.0)
    tx, tz = K.K3[0], K.K3[2]
    a.loop((gx + .5, 64, gz + .5), (gx + .5, 61, gz + .5), (tx + .5, 61, gz + .5), (tx + .5, 61, tz + .5), stap=.22)
    eis("klein als een muis pas je door het muizenhol", math.dist(pos(s, "Anna"), (tx + .5, 61, tz + .5)) < .5, pos(s, "Anna"))
    a.loop((tx + .5, K.TAART + .1, tz + .5), stap=.5)
    eis("je landt op de taart in de Reuzenkeuken", wacht(lambda: s.score("Anna", "kamer") == 3, 2), pos(s, "Anna"))
    s.c("scoreboard players set Anna wt.maat 2"), time.sleep(.3)
    zx, zz = K.ZEGEL[3]
    bij(s, "Anna", zx - 1.5, K.K3[1], zz + .5)
    a.loop((zx + .5, K.K3[1], zz + .5))
    eis("derde zegel", wacht(lambda: s.score("Anna", "zegels") == 7, 2))
    s.c("scoreboard players set Anna wt.spreuken 7"), s.c("scoreboard players set Anna wt.zegels 3")
    a.loop((zx - 1.5, K.K3[1], zz + .5), (zx + .5, K.K3[1], zz + .5)), time.sleep(.3)
    eis("daar leer je het Regenboogspoor", s.score("Anna", "spreuken") == GRATIS | 7 | 2 ** (NR["spreuk"]["spoor"] - 1))
    # kamer 4: de sterrenkoepel
    bij(s, "Bram", .5, 64, dz + 2.5)
    bij(s, "Anna", .5, 64, dz + 3.5)
    tover(s, a, "sleutel", 180.0, 5.0)
    eis("met drie zegels gaat de deur open", blok(s, 0, 65, dz, "air"))
    a.loop((.5, 64, dz - 2), (.5, 64, K.K4[2] + .5), (.5, K.K4[1] - 3, K.K4[2] + .5), stap=.5)
    eis("je zweeft de Sterrenkoepel in", wacht(lambda: s.score("Anna", "kamer") == 4, 2), pos(s, "Anna"))
    eis("de deur gaat weer dicht", wacht(lambda: blok(s, 0, 65, dz, D.DEUR), 12))
    y = K.K4[1] - 3
    zx, zz = K.ZEGEL[4]
    a.loop((zx + .5, y, zz + .5))
    eis("vierde zegel, Sterrendier en Sterrenkroon", wacht(lambda: s.score("Anna", "zegels") == 15, 2) and s.score("Anna", "spreuken") & 2 ** (NR["spreuk"]["dier"] - 1) and item(s, "Anna", "armor.head", f"wt_hoed:{NR['hoed']['sterren']}"))
    eis("titel Geheimvinder", wacht(lambda: heeft(s, "Anna", "geheim"), 4))
    bij(s, "Bram", zx + .5, y, zz + 2.5), b.loop((zx + .5, y, zz + .5)), time.sleep(.3)
    eis("wie stiekem meeglipt krijgt dit zegel niet", not s.score("Bram", "zegels"))
    fout = []
    for n in (2, 3, 4):
        x, z = K.UIT[n]
        bij(s, "Bram", x + .5, kamers.VLOER[n], z + (2.5 if n == 4 else -1.5)), b.loop((x + .5, z + .5)), time.sleep(.3)
        if math.dist(pos(s, "Bram"), (.5, 64, -70.5)) > 1:
            fout.append((n, pos(s, "Bram")))
    eis("uit elke kamer kom je weer buiten", not fout, fout)


def glimvangst(s):
    print("Glimvangst")
    a = kies(s, "Anna", 1)
    b = Bot("Bram", s.poort)
    c = Bot("Chris", s.poort)
    bij(s, "Chris", .5, 64, 15.5)
    time.sleep(.5)
    geen_fabriek(s, 1), s.c("kill @e[type=item_display,tag=wt.p1]"), s.c("scoreboard players set #ster_tijd wt.sys 99999")
    sinds = time.time()
    s.c("scoreboard players set #glim_wacht wt.sys 2"), time.sleep(.6)
    eis("elk half uur komt er een uitnodiging", a.zag(S["glimvangst"]["uitnodiging"].strip(), sinds) and s.score("#glim_wacht", "sys") > 35000)
    eis("niemand hoeft mee te doen: er gebeurt verder niets", s.score("#glim", "sys") == 0 and not any(s.score(n, "baan") for n in ("Anna", "Bram", "Chris")))
    sinds = time.time()
    a.typ("trigger wt.menu set 16"), time.sleep(.6)
    eis("wie klikt zit op een bezem", s.score("Anna", "baan") == 5 and tel(s, "wt.bezem") == 1 and tel(s, "wt.glimmer") == 1)
    eis("anderen horen het, maar blijven gewoon staan", c.zag(S["glimvangst"]["begonnen"].strip(), sinds) and not s.score("Chris", "baan") and math.dist(pos(s, "Chris"), (.5, 64, 15.5)) < 1)
    b.typ("trigger wt.menu set 16"), time.sleep(.6)
    eis("later instappen kan", s.score("Bram", "baan") == 5 and tel(s, "wt.bezem") == 2)
    # de Glimmer vliegt zijn baan
    rij = []
    glim = lambda: tuple(float(v) for v in re.findall(r"(-?[\d.]+)d", s.c("data get entity @e[tag=wt.glimmer,limit=1] Pos")))
    for _ in range(10):
        rij.append(glim()), time.sleep(.3)
    punten, _ = balspel.baan()
    eis("de Glimmer volgt zijn baan", all(min(math.dist(q, w) for w in punten) < .1 for q in rij) and len(set(rij)) == 10)
    weg = lambda naam, x: s.c(f"execute as {naam} on vehicle run tp @s {x} 125 0.5")
    wacht(lambda: s.score("Anna", "klok") > 0, 5)
    eis("onder in beeld wijst een pijltje naar de Glimmer", wacht(lambda: a.zag("wt.pijl.", sinds) and b.zag("wt.pijl.", sinds), 2))
    weg("Anna", -20), weg("Bram", 20)
    zet_geld(s, "Anna", 0), zet_geld(s, "Bram", 0)
    def vang(naam):
        voor = s.score(naam, "punt")
        for _ in range(60):
            weg("Bram" if naam == "Anna" else "Anna", 20), s.c(f"execute at @e[tag=wt.glimmer,limit=1] as {naam} on vehicle run tp @s ~ ~ ~")
            if wacht(lambda: s.score(naam, "punt") > voor, .2):
                return bool(weg(naam, -20)) or True
        return False
    sinds = time.time()
    eis("wie de Glimmer raakt vangt hem", vang("Anna") and wacht(lambda: a.zag(S["glimvangst"]["gevangen"].strip(), sinds), 2) and s.score("Anna", "glim") == 1, (s.score("Anna", "punt"), s.score("Anna", "glim")))
    eis("dat levert munten op", munten(s, "Anna") > 0, munten(s, "Anna"))
    eis("hij is dan even weg", tel(s, "wt.glimweg") == 1)
    eis("en komt ergens anders terug", wacht(lambda: tel(s, "wt.glimweg") == 0, 6))
    eis("prestatie Glimvanger", wacht(lambda: heeft(s, "Anna", "glim1"), 4))
    vang("Anna"), wacht(lambda: tel(s, "wt.glimweg") == 0, 6), vang("Bram")
    eis("een bezoeker zonder toren krijgt wel een punt, geen munten", s.score("Bram", "punt") == 1 and munten(s, "Bram") == 0, (s.score("Bram", "punt"), munten(s, "Bram")))
    # afstappen = stoppen
    s.c("ride Bram dismount"), time.sleep(.6)
    eis("afstappen is stoppen", s.score("Bram", "baan") == 0 and math.dist(pos(s, "Bram"), (.5, 64, 19.5)) < 1 and tel(s, "wt.bezem") == 1, (s.score("Bram", "baan"), pos(s, "Bram"), tel(s, "wt.bezem")))
    c.typ("trigger wt.menu set 16"), time.sleep(.5)
    s.c("scoreboard players set Anna wt.punt 3"), s.c("scoreboard players set Chris wt.punt 1")
    voor, sinds = munten(s, "Anna"), time.time()
    s.c("scoreboard players set #glim_tijd wt.sys 2"), time.sleep(.8)
    eis("aan het eind wint wie de meeste punten heeft", c.zag("wint Glimvangst met", sinds) and munten(s, "Anna") > voor, (c.zag("wint Glimvangst met", sinds), munten(s, "Anna"), voor))
    eis("iedereen staat weer op het plein en alles is opgeruimd", s.score("Anna", "baan") == 0 and math.dist(pos(s, "Anna"), (.5, 64, 19.5)) < 1 and tel(s, "wt.glimdeel") == 0 and wacht(lambda: tel(s, "wt.bz") == 0, 4))
    a.typ("trigger wt.menu set 16"), time.sleep(.5)
    a.weg(), time.sleep(.6)
    eis("is niemand meer bezig, dan stopt het spel vanzelf", s.score("#glim", "sys") == 0 and tel(s, "wt.glimdeel") == 0)
    a = Bot("Anna", s.poort)
    time.sleep(1)
    eis("wie midden in een potje wegging staat gewoon weer op de grond", s.score("Anna", "baan") == 0)
    # andere bezems: even snel, ander uiterlijk
    fout = []
    for k in range(1, len(S["bezems"]) + 1):
        s.c(f"scoreboard players set Anna wt.bezemk {k}")
        a.typ("trigger wt.menu set 16"), time.sleep(.5)
        merk = s.c("data get entity @e[tag=wt.bezem,limit=1] item.components")
        if (f'wt_bezem{k}"' if k > 1 else 'wt_bezem"') not in merk:
            fout.append((k, merk))
        a.typ("trigger wt.menu set 5"), time.sleep(.4)
    eis("elke bezem uit de winkel heeft zijn eigen uiterlijk", not fout, fout)


def bijwerken(werk, jar, java, poort, oud):
    """Een wereld van de vorige versie krijgt de Toversteeg erbij en verliest niets."""
    import shutil
    print("Bijwerken van een bestaande wereld")
    s = Server(werk, jar, java, poort, nieuw=True)
    doel = s.map / "world" / "datapacks" / "Wizard_Tower_datapack.zip"
    shutil.copy(oud, doel)
    s.start()
    s.installeer()
    a = kies(s, "Anna", 2)
    zet_geld(s, "Anna", 123_456_789_012)
    for i in range(3):
        s.c(f"scoreboard players set #t2.f1.m{i} wt.lvl {i + 1}")
    s.c("scoreboard players set Anna wt.ster 7"), s.c("scoreboard players set Anna wt.titel 1")
    s.c("execute as Anna run function wt:dier/vind")
    time.sleep(1)
    dier, titel = s.score("Anna", "dieren"), s.score("Anna", "titel")
    s.c("scoreboard players set #t2.f1 wt.timer 2000000000")
    geld = munten(s, "Anna")
    a.weg()
    s.stop()
    s.pak()                                  # het nieuwe datapack erin
    s.start()
    try:
        eis("de Toversteeg wordt vanzelf gebouwd", wacht(lambda: s.score("#steeg_klaar", "sys") == 1, 60) and blok(s, 0, 63, -84, "#minecraft:air") is False)
        eis("de winkeliers staan er, precies een keer", wacht(lambda: tel(s, "wt.wink", ",type=mannequin") == 7, 5), tel(s, "wt.wink"))
        sinds = time.time()
        a = Bot("Anna", poort)
        time.sleep(1.5)
        eis("wie al speelde hoort een keer dat de Toversteeg er is", a.zag(S["teksten"]["steeg_nieuw"][:30], sinds))
        eis("geld, sterren, dieren en titel zijn er nog", munten(s, "Anna") >= geld and s.score("Anna", "ster") == 7 and s.score("Anna", "dieren") == dier and s.score("Anna", "titel") == titel, (munten(s, "Anna"), geld))
        a.weg(), time.sleep(1)
        a = kies(s, "Anna", 5)
        eis("de toren en zijn niveaus ook, op een andere kleur", s.score("Anna", "toren") == 5 and [s.score(f"#t5.f1.m{i}", "lvl") for i in range(3)] == [1, 2, 3])
        _, menu = winkel(s, a, "stok")
        eis("een bestaande speler kan zijn toverstok halen", s.score("Anna", "stok") in range(1, 7) and aantal(s, "Anna", "wt:1b") == 1)
        eis("bezem kiezen kan meteen", s.score("Anna", "bezems") == 1 and s.score("Anna", "bezemk") == 1)
        a.weg()
        s.stop(), s.start()
        time.sleep(9)
        eis("na nog een herstart wordt niet opnieuw gebouwd", s.score("#steeg_klaar", "sys") == 1 and "forceloaded" not in s.c("forceload query 0 -96"), s.c("forceload query 0 -96")[:80])
        sinds = time.time()
        bij_start = Bot("Anna", poort)
        bij(s, "Anna", .5, 64, -70.5), time.sleep(1)
        eis("alles staat er nog een keer, niets dubbel", tel(s, "wt.wink", ",type=mannequin") == 7 and tel(s, "wt.wink") == 49, tel(s, "wt.wink"))
        eis("dat berichtje komt maar een keer", not bij_start.zag(S["teksten"]["steeg_nieuw"][:30], sinds))
        proef_log(s, alles=False)
    finally:
        s.stop()
    klaar()


if __name__ == "__main__":
    if sys.argv[5] == "bijwerken":
        bijwerken(*sys.argv[1:4], int(sys.argv[4]), sys.argv[6])
    else:
        draai({"kamers": geheim, "glimvangst": glimvangst})
