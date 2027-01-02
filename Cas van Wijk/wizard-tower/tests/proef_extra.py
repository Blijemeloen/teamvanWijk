"""Proef van alles voor de lol uit deel 4: familiars, parkour, bezemracen, prestaties, titels en versieringen, op een echte server.

Gebruik: python3 tests/proef_extra.py <werkmap> <server.jar> <java> <poort> dieren|parkour|bezem|prestaties
"""
import math
import re
import sys
import threading
import time

import proef
import baanontwerp as bo
import banen
import dieren
import prestaties as pr
import versiering
import versierwinkel
from proef import Bot, Server, eco, eis, munten, pos, zet_geld
from proef_einde import geen_fabriek, heeft, in_leegte, poort_in, proef_log, wacht
from proef_etages import kies, zet_etages

S = eco.S


def tel(s, tag, extra=""):
    r = s.c(f"execute if entity @e[tag={tag}{extra}]")
    return int(r.split("Count: ")[1]) if "Count: " in r else 0


def dier(s):
    print("Familiars")
    a = kies(s, "Anna", 1)
    geen_fabriek(s, 1)
    s.c("kill @e[type=item_display,tag=wt.p1]")
    eis("zonder familiar geen bonus", not s.score("Anna", "dbonus"))
    # bonus tot op de munt, ook kleine restjes en heel grote bedragen
    fout = []
    s.c("tick freeze")                       # het spel gebruikt dezelfde hulpgetallen, dus even stilzetten
    for bonus in (1, 7, 10):
        s.c("scoreboard players set Anna wt.drest 0")
        s.c(f"scoreboard players set Anna wt.dbonus {bonus}")
        rest, verwacht = 0, 0
        zet_geld(s, "Anna", 0)
        for n in (1, 1, 2, 99, 100, 101, 12_345, 999_999_999, 10**9, 1_999_999_999, 123_456_789_012, 46_650_000_000_123, 7):
            s.c(f"scoreboard players set #ih wt.tmp {n // 10**9}"), s.c(f"scoreboard players set #il wt.tmp {n % 10**9}")
            s.c("execute as Anna run function wt:speler/verdien")
            t = n * bonus + rest
            rest, verwacht = t % 100, verwacht + n + t // 100
            if munten(s, "Anna") != verwacht:
                fout.append((bonus, n, munten(s, "Anna"), verwacht))
    s.c("tick unfreeze")
    eis("bonus klopt tot op de munt, kleine restjes tellen mee", not fout, fout[:3])
    s.c("scoreboard players set Anna wt.dbonus 0")
    # kansen
    soort = {d["naam"]: d["soort"] for d in dieren.DIEREN}
    tellen = dict.fromkeys(dieren.SOORTEN, 0)
    s.c("scoreboard players set Anna wt.dieren 0")
    for _ in range(1500):
        s.c("execute as Anna run function wt:dier/rol")
        tellen[dieren.DIEREN[s.score("#d", "tmp") - 1]["soort"]] += 1
    eis("kansen per soort kloppen ongeveer", all(abs(tellen[k] / 1500 - v["kans"] / 1000) < .05 for k, v in dieren.SOORTEN.items()) and len(soort) == 30, tellen)
    a.typ("trigger wt.menu set 105")
    time.sleep(.4)
    eis("een dier dat je niet hebt, kun je niet kiezen", not s.score("Anna", "dier"))
    sinds = time.time()
    s.c("execute as Anna run function wt:dier/vind")
    time.sleep(.3)
    eerste = s.score("Anna", "dier")
    eis("je eerste vondst zweeft meteen mee", eerste and s.score("Anna", "dtel") == 1 and s.score("Anna", "dieren") == 2 ** (eerste - 1) and s.score("Anna", "dbonus") == dieren.DIEREN[eerste - 1]["bonus"] and a.zag("familiar gevonden", sinds))
    for _ in range(60):
        s.c("execute as Anna run function wt:dier/vind")
    bits = bin(s.score("Anna", "dieren")).count("1")
    eis("elk dier telt een keer, dubbele geven munten", s.score("Anna", "dtel") == bits and 8 < bits < 30 and munten(s, "Anna") > 0, bits)
    eis("prestatie Temmer na tien dieren", wacht(lambda: heeft(s, "Anna", "dier10"), 4) and heeft(s, "Anna", "dier1"))
    s.c(f"scoreboard players set Anna wt.dieren {2**30 - 1}"), s.c("scoreboard players set Anna wt.dtel 30")
    fout = []
    for i, d in enumerate(dieren.DIEREN, 1):
        a.typ(f"trigger wt.menu set {100 + i}")
        if not wacht(lambda: s.score("Anna", "dier") == i and s.score("Anna", "dbonus") == d["bonus"] and tel(s, "wt.dw1") == 1 and tel(s, "wt.d1") == (len(dieren.feniksmodel.DELEN) if i == dieren.FENIKS else len(dieren.dierontwerp.NAMEN[d["naam"]]())) + 1, 4):
            fout.append((d["naam"], s.score("Anna", "dier"), tel(s, "wt.dw1"), tel(s, "wt.d1")))
    eis("alle 30 kunnen mee, steeds precies een", not fout, fout)
    dicht = lambda: "passed" in s.c("execute at Anna if entity @e[tag=wt.dw1,distance=..3]")
    s.c("tp Anna 20.5 64 -20.5")
    time.sleep(.6)
    eis("hij volgt je, ook na een sprong", dicht())
    s.c("scoreboard players set Anna wt.asc 4")
    wacht(lambda: s.score("#leegte", "sys") == 1, 3)
    poort_in(s, a)
    eis("ook in de Leegte", in_leegte(s, "Anna") and wacht(lambda: dicht() and tel(s, "wt.dw1") == 1, 4), tel(s, "wt.dw1"))
    a.weg()
    eis("weg als je uitlogt", wacht(lambda: tel(s, "wt.d1") == 0, 5), tel(s, "wt.d1"))
    a = kies(s, "Anna", 1)
    eis("en weer terug als je inlogt en een toren kiest", wacht(lambda: tel(s, "wt.dw1") == 1 and dicht(), 5))
    s.c("execute in minecraft:overworld run tp Anna 0.5 64 19.5")
    time.sleep(.5)
    s.c("scoreboard players set Anna wt.asc 1")
    s.c("function wt:admin/ascensie {toren:1}")
    time.sleep(.5)
    eis("na een Ascensie houd je ze", s.score("Anna", "dieren") == 2**30 - 1 and s.score("Anna", "dier") == 30)
    a.typ("trigger wt.menu set 100")
    eis("geen familiar mee kan ook", wacht(lambda: s.score("Anna", "dier") == 0 and s.score("Anna", "dbonus") == 0 and tel(s, "wt.d1") == 0, 4))
    # speler met een nieuwe naam: alles verhuist mee
    nieuw = Bot("Nieuwenaam", s.poort)
    time.sleep(.5)
    uuid = s.c("data get entity Nieuwenaam UUID").split("data: ")[1]
    nieuw.weg()
    s.c("scoreboard players reset Nieuwenaam")
    s.c(f'data modify storage wt:sys torens.t6 set value {{t:6,naam:"Oudenaam",uuid:{uuid}}}')
    for o, w in (("toren", 6), ("mh", 5), ("ml", 6), ("asc", 2), ("dier", 3), ("dieren", 4), ("dtel", 1), ("dbonus", 1), ("b1", 777), ("titel", 2), ("ster", 9), ("gezien", 1), ("gen", s.score("#t6", "gen") or 0)):
        s.c(f"scoreboard players set Oudenaam wt.{o} {w}")
    s.c("scoreboard players set #t6 wt.bezet 1")
    time.sleep(1)                            # de toren van Oudenaam, die er niet is, komt eerst vrij
    nieuw = Bot("Nieuwenaam", s.poort)
    time.sleep(1)
    eis("andere spelersnaam: geld, dieren, tijden en titel verhuizen mee", [s.score("Nieuwenaam", o) for o in ("toren", "mh", "asc", "dier", "b1", "titel", "ster", "e1")] == [0, 5, 2, 3, 777, 2, 9, 1], [s.score("Nieuwenaam", o) for o in ("toren", "mh", "asc", "dier", "b1", "titel", "ster", "e1")])
    a.weg(), nieuw.weg()


def knop_op(s, b, baan):
    x, z = bo.knop(baan)
    dx, dz = (-2 if x > 0 else 2), (-2 if z > 0 else 2)
    s.c(f"execute in minecraft:overworld run tp {b.naam} {x + .5 + dx} 64 {z + .5 + dz}")
    b.wacht_op(x + .5 + dx, z + .5 + dz)
    b.loop((x + .5, z + .5))
    time.sleep(.25)


def spring(b, q, stap=.3):
    mx, y, mz = q[0] + q[3] / 2, q[1] + 1, q[2] + q[3] / 2
    hoog = max(b.pos[1], y) + 1.1
    b.loop((b.pos[0], hoog, b.pos[2]), (mx, hoog, mz), (mx, y, mz), stap=stap)


def parkour(s):
    print("Parkour")
    a, g = kies(s, "Anna", 1), Bot("Gast", s.poort)
    for baan in (1, 2):
        pl = bo.parkour(baan)
        punten = [i for i, q in enumerate(pl) if q[4]]
        for wie in ((a, g) if baan == 1 else (g,)):
            knop_op(s, wie, baan)
            x, y, z = pl[0][:3]
            eis(f"baan {baan}: {wie.naam} begint op het eerste plateau", s.score(wie.naam, "baan") == baan and math.dist(wie.pos, (x + 1.5, y + 1, z + 1.5)) < .6, wie.pos)
            if wie is a:
                time.sleep(.5)
                wie.loop((x - 1.5, y + 1, z + 1.5), (x - 1.5, 64, z + 1.5))      # opzij eraf stappen
                time.sleep(.3)
                eis("vallen voor het eerste punt: gestopt", s.score("Anna", "baan") == 0)
                knop_op(s, wie, baan)
            sinds = time.time()
            klok0 = s.score(wie.naam, "klok")
            for i, q in enumerate(pl[1:], 1):
                spring(wie, q)
                if wie is a and i == punten[1] + 2:
                    px, py, pz = wie.pos         # opzij eraf stappen en vallen
                    wie.loop((px, py + .5, pz + 2.5), (px, 64, pz + 2.5), stap=.6)
                    time.sleep(.5)
                    c = pl[punten[1]]
                    eis("vallen na een punt: terug naar dat punt, klok loopt door", s.score("Anna", "baan") == baan and math.dist(wie.pos, (c[0] + 1.5, c[1] + 1, c[2] + 1.5)) < .6 and s.score("Anna", "klok") > klok0, (wie.pos, c))
                    for q2 in pl[punten[1] + 1:i + 1]:
                        spring(wie, q2)
            time.sleep(.4)
            tijd = s.score(wie.naam, f"b{baan}")
            echt = (time.time() - sinds) * 20
            eis(f"baan {baan}: {wie.naam} haalt de finish, tijd klopt", s.score(wie.naam, "baan") == 0 and tijd and abs(tijd - echt) < 25, (tijd, round(echt)))
            eis("  en iedereen leest het", a.zag("haalt " + S["banen"][baan - 1]["naam"], sinds) and g.zag("haalt " + S["banen"][baan - 1]["naam"], sinds))
    s.c("scoreboard players set Anna wt.baan 0")
    knop_op(s, a, 1)
    a.typ("trigger wt.menu set 5")
    eis("stoppen via het Toverboek", wacht(lambda: s.score("Anna", "baan") == 0, 2))
    # ranglijst: beste vijf, op volgorde, iedereen een keer
    s.c("data remove storage wt:sys banen.b1")
    meer = [Bot(n, s.poort) for n in ("Bram", "Casper", "Daan", "Eva_1")]
    time.sleep(.5)
    for n, t in (("Anna", 900), ("Gast", 700), ("Bram", 1205), ("Casper", 650), ("Daan", 800), ("Eva_1", 1300), ("Anna", 655), ("Eva_1", 300)):
        s.c(f"scoreboard players set #t wt.tmp {t}"), s.c("function wt:baan/tijd"), s.c(f"scoreboard players set #t wt.tmp {t}"), s.c(f"execute as {n} run function wt:baan/lijst1")
    r = s.c("data get storage wt:sys banen.b1")
    namen, tijden = re.findall(r'naam: "(\w+)"', r), re.findall(r'tijd: "([^"]+)"', r)
    eis("top vijf klopt", namen == ["Eva_1", "Casper", "Anna", "Gast", "Daan"] and tijden == ["15,00 s", "32,50 s", "32,75 s", "35,00 s", "40,00 s"], (namen, tijden))
    r = s.c("data get entity @e[tag=wt.baanbord1,limit=1] text")
    eis("en staat op het bord", "Eva_1" in r and "15,00" in r, r[:60])
    eis("prestaties Springer en Sterrenspringer", wacht(lambda: heeft(s, "Anna", "pad1") and heeft(s, "Gast", "pad2"), 4))
    for q in (a, g, *meer):
        q.weg()


def vlieg(s, b, baan, vooruit, uit):
    """Stuurt de bezem met de echte toetsen en kijkrichting van ring naar ring."""
    ringen = [(x + .5, y + .5, z + .5) for x, y, z in bo.route(baan)]
    b.toetsen(vooruit=vooruit)
    einde = time.time() + 75
    gestart = False
    while time.time() < einde:
        r = s.c(f"execute as {b.naam} run data get entity @s Pos")
        m = re.findall(r"(-?\d+\.\d+(?:E-?\d+)?)d", r)
        k, bezig = s.score(b.naam, "punt"), s.score(b.naam, "baan")
        if gestart and not bezig:
            break
        gestart = gestart or bool(bezig)
        if len(m) < 3 or not k or k > len(ringen):
            continue
        p = [float(v) for v in m[:3]]
        d = [ringen[k - 1][i] - p[i] for i in range(3)]
        b.kijk(math.degrees(math.atan2(-d[0], d[2])), -math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))))
        time.sleep(.05)
    b.toetsen()
    uit[b.naam] = s.score(b.naam, f"b{baan}")


def pijl(s, a):
    """Het pijltje onder in beeld: kijk ergens heen en lees welke kant hij op wijst."""
    knop_op(s, a, 3)
    wacht(lambda: (s.score("Anna", "klok") or -1) > 0, 6)
    fout, ringen = [], [[v + .5 for v in r] for r in bo.route(3)]
    for dy, dp, doel in ((0, 0, "raak"), (60, 0, "8"), (-60, 0, "0"), (0, 40, "4"), (-45, 45, "2"), (45, 45, "6"), (170, 0, "8"), (-170, 0, "0")):
        hier = [float(v) for v in re.findall(r"(-?[\d.]+)d", s.c("data get entity Anna Pos"))]
        ver = max(range(len(ringen)), key=lambda i: math.dist(ringen[i], hier))      # vlak bij een ring draait de hoek te snel om te meten
        s.c(f"scoreboard players set Anna wt.punt {ver + 1}")
        x, y, z = ringen[ver]
        for k in range(12):                  # blijven kijken, net als een echte muis; de bezem zweeft intussen door, dus steeds opnieuw meten
            sx, sy, sz = (float(v) for v in re.findall(r"(-?[\d.]+)d", s.c("data get entity Anna Pos")))
            yaw, pitch = math.degrees(math.atan2(-(x - sx), z - sz)), -math.degrees(math.atan2(y - sy - 1.62, math.hypot(x - sx, z - sz)))
            a.kijk((yaw + dy + 180) % 360 - 180, max(-89, min(89, pitch + dp)))
            if k == 6:
                sinds = time.time()
            time.sleep(.05)
        if not a.zag(f"wt.pijl.{doel}", sinds):
            fout.append((dy, dp, doel, [i for i in (*range(16), "raak") if a.zag(f"wt.pijl.{i}", sinds)]))
    eis("het pijltje wijst steeds de goede kant op, en wordt een rondje als je goed mikt", not fout, fout)
    s.c("execute as Anna run function wt:baan/weg")
    time.sleep(.5)


def bezem(s):
    print("Bezemracen")
    a, g = kies(s, "Anna", 1), Bot("Gast", s.poort)
    pijl(s, a)
    for baan in (3, 4):
        uit = {}
        for wie in (a, g):                   # twee tegelijk: samen racen kan
            knop_op(s, wie, baan)
            eis(f"baan {baan}: {wie.naam} zit op een bezem", s.score(wie.naam, "baan") == baan and "passed" in s.c(f"execute as {wie.naam} on vehicle if entity @s[tag=wt.bezem]"))
        for wie in (a, g):                   # een voor een via dezelfde verbinding sturen
            vlieg(s, wie, baan, wie is a, uit) if wie is a else None
        s.c("execute as Gast run function wt:baan/weg")
        if baan == 3:
            knop_op(s, g, baan)
            vlieg(s, g, baan, False, uit)
        eis(f"baan {baan}: uitgevlogen", all(uit.values()), {n: f"{(t or 0) / 20:.1f} s" for n, t in uit.items()})
        x, z = bo.knop(baan)
        eis("  daarna sta je weer bij de start, zonder bezem", s.score("Anna", "baan") == 0 and abs(float(s.c("data get entity Anna Pos[1]").split(": ")[1][:-1]) - 64) < 2 and "passed" not in s.c("execute as Anna on vehicle if entity @s"))
    knop_op(s, a, 3)
    time.sleep(3.2)
    a.toetsen(sluip=True)
    time.sleep(.5)
    a.toetsen()
    eis("sluipen = afstappen en terug naar de start", wacht(lambda: s.score("Anna", "baan") == 0, 2) and tel(s, "wt.bz") == 0, tel(s, "wt.bz"))
    knop_op(s, a, 4)
    time.sleep(3)
    a.weg()
    time.sleep(2.5)
    eis("uitloggen onderweg laat geen bezem achter", tel(s, "wt.bz") == 0, tel(s, "wt.bz"))
    a = kies(s, "Anna", 1)
    eis("en na inloggen sta je gewoon los", s.score("Anna", "baan") == 0 and "passed" not in s.c("execute as Anna on vehicle if entity @s") and tel(s, "wt.bz") == 0)
    # tegen een toren aan: stoppen, niet erdoorheen
    knop_op(s, a, 3)
    s.c("execute as Anna on vehicle run tp @s 41.5 66 -32.5"), a.kijk(0, 0)
    time.sleep(4)
    zz = float(s.c("data get entity Anna Pos[2]").split(": ")[1][:-1])
    eis("een bezem vliegt niet door een muur", s.score("Anna", "baan") == 3 and -32 < zz < -22, zz)
    a.weg(), g.weg()


def winkel(s, a, gast):
    """Alle versieringen kopen, met precies genoeg geld, en kijken of ze er echt staan."""
    V, fout, stuk = S["versieringen"], [], lambda id_: sum(1 + len(d.gewoon()) for d in versiering.dingen(id_)) or len(versiering.licht(id_) if V[NR[id_] - 1]["plek"] == "licht" else [])
    NR = {v["id"]: i for i, v in enumerate(V, 1)}
    heb = lambda i: bool((s.score("Anna", versierwinkel.vak(i)[0]) or 0) & versierwinkel.vak(i)[1])
    geen_fabriek(s, 1)
    menus = gast.menus
    gast.typ("trigger wt.menu set 4"), gast.typ("trigger wt.menu set 801"), a.typ("trigger wt.menu set 4")
    time.sleep(.5)
    eis("zonder toren geen versiering", gast.menus == menus and not s.score("Gast", "sier"))
    gratis = {V[q - 1]["id"] for q in range(1, len(V) + 1) if heb(q)}
    eis("wat je met prestaties verdiende heb je al", gratis == {q["beloning"] for q in S["prestaties"] if q.get("beloning") and heeft(s, "Anna", q["id"])} and len(gratis) > 5, gratis)
    for i, v in enumerate(V, 1):
        slot = versiering.SCORE[v["plek"]]
        s.c("scoreboard players set #tik wt.sys 1")        # zo vindt Anna geen familiar met geld erin, want we tellen op de munt nauwkeurig
        if v["id"] not in gratis:
            zet_geld(s, "Anna", v["prijs"] - 1)
            for k in (300, 800):             # via de console, anders typt de proefspeler te snel en wordt hij gekickt
                s.c(f"execute as Anna run trigger wt.menu set {k + i}"), time.sleep(.15)
            if heb(i) or s.score("Anna", slot) == i or munten(s, "Anna") != v["prijs"] - 1:
                fout.append(("te goedkoop", v["naam"]))
        zet_geld(s, "Anna", v["prijs"])
        a.typ(f"trigger wt.menu set {(300 if v['id'] in gratis else 800) + i}")
        if not wacht(lambda: s.score("#t1", slot) == i, 2) or not heb(i) or s.score("Anna", slot) != i or munten(s, "Anna") != (v["prijs"] if v["id"] in gratis else 0):
            fout.append(("kopen", v["naam"], munten(s, "Anna")))
        n = sum(stuk(V[w - 1]["id"]) for w in (s.score("Anna", o) or 0 for o in versiering.SCORE.values()) if w)
        if tel(s, "wt.v1") != n:
            fout.append((v["naam"], tel(s, "wt.v1"), n))
    eis("alle versieringen kosten precies wat erop staat en staan er precies een keer", not fout, fout)
    a.typ(f"trigger wt.menu set {800 + NR['trein']}")
    time.sleep(.3)
    eis("twee keer kopen kan niet", s.score("Anna", "sier2") < 2 ** 30 and s.score("Anna", "sier") < 2 ** 30)
    draai = lambda: s.c("data get entity @e[tag=wt.v1,tag=wt.vb,limit=1,nbt={item:{components:{\"minecraft:custom_model_data\":{strings:[\"wt_v_trein0\"]}}}}] Rotation[0]")
    a.typ(f"trigger wt.menu set {300 + NR['trein']}")
    s.c("tp Anna 0.5 64 19.5")
    eis("de trein rijdt", wacht(lambda: s.score("Anna", "lucht") == NR["trein"], 2) and (een := draai()) and not time.sleep(1.5) and draai() != een, draai())
    voor = tel(s, "wt.v1")
    a.typ(f"trigger wt.menu set {860 + NR['torendraak']}")
    eis("uitproberen: de toren verandert, jouw keuze niet", wacht(lambda: s.score("#t1", "lucht") == NR["torendraak"], 2) and s.score("Anna", "lucht") == NR["trein"])
    s.c("scoreboard players set #t1 wt.vproef 3")
    eis("en daarna hangt je eigen versiering er weer", wacht(lambda: s.score("#t1", "lucht") == NR["trein"], 3) and tel(s, "wt.v1") == voor)
    a.typ(f"trigger wt.menu set {300 + NR['trein']}")
    eis("nog een keer kiezen haalt hem weg", wacht(lambda: s.score("#t1", "lucht") == 0, 2))
    a.typ(f"trigger wt.menu set {300 + NR['torendraak']}"), wacht(lambda: s.score("#t1", "lucht") == NR["torendraak"], 2)


def prestatie(s):
    print("Prestaties, titels en versieringen")
    a, b, c = kies(s, "Anna", 1), kies(s, "Bram", 4), Bot("Gast", s.poort)
    eis("Leerling bij je eerste toren", wacht(lambda: heeft(s, "Anna", "leerling"), 4) and not heeft(s, "Gast", "leerling"))
    a.typ("trigger wt.menu set 202")
    time.sleep(.4)
    eis("een titel die je niet hebt, kun je niet kiezen", not s.score("Anna", "titel"))
    a.typ("trigger wt.menu set 201")
    time.sleep(.4)
    sinds = time.time()
    s.c("tellraw @a {selector:\"Anna\"}")
    time.sleep(.3)
    eis("titel staat voor je naam", s.score("Anna", "titel") == 1 and b.zag("Leerling ", sinds))
    a.typ("trigger wt.menu set 301")
    time.sleep(.4)
    eis("een versiering die je niet hebt ook niet", not s.score("Anna", "vlag") and tel(s, "wt.v1") == 0)
    eisen = (("ster 10", "ster10"), ("ster 250", "ster250"), ("gaf 1", "poort"), ("b1 1200", "pad1"), ("b2 2000", "pad2"), ("b3 900", "bezem1"), ("b4 900", "bezem2"), ("th 1", "miljard"), ("th 1000", "biljoen"), ("bouw 1", "bouwer"), ("dtel 30", "dier30"), (f"dieren {2**28}", "legende"))
    for stand, id_ in eisen:
        s.c("scoreboard players set Anna wt." + stand)
        if not wacht(lambda: heeft(s, "Anna", id_), 4):
            eis("prestatie " + id_, False)
    eis("alle losse prestaties gehaald, de snelle nog niet", not heeft(s, "Anna", "pad1snel") and not heeft(s, "Anna", "bezem1snel") and not heeft(s, "Bram", "ster10"))
    s.c(f"scoreboard players set Anna wt.b1 {S['banen'][0]['snel'] * 20}"), s.c(f"scoreboard players set Anna wt.b3 {S['banen'][2]['snel'] * 20}")
    eis("precies op tijd telt", wacht(lambda: heeft(s, "Anna", "pad1snel") and heeft(s, "Anna", "bezem1snel"), 4))
    zet_etages(s, 1, 4)
    eis("Gezel op etage 4", wacht(lambda: heeft(s, "Anna", "gezel"), 4) and not heeft(s, "Anna", "meester"))
    s.c("scoreboard players set #poort_vol wt.sys 8")
    for _ in range(4):
        s.c("function wt:admin/ascensie {toren:1}")
    eis("Ascensies en de hele poort", wacht(lambda: all(heeft(s, "Anna", q) for q in ("meester", "vuur", "ijs", "natuur", "leegte", "poortheel")), 5))
    winkel(s, a, c)
    n = tel(s, "wt.v1")
    s.c("function wt:admin/ascensie {toren:1}"), s.c("function wt:t1/herbouw")
    time.sleep(.4)
    eis("ook na opnieuw opbouwen", tel(s, "wt.v1") == n and s.score("Anna", "titel") == 1, (n, tel(s, "wt.v1")))
    voor = a.menus
    for k in (1, 2, 3, 4, 701, 702, 703, 704, 705, 706):
        a.typ(f"trigger wt.menu set {k}")
        time.sleep(.5)
    eis("alle menu's gaan open", a.menus - voor == 10, a.menus - voor)
    a.weg()
    time.sleep(1)
    eis("versiering verdwijnt mee als je weggaat", tel(s, "wt.v1") == 0)
    s.stop(), s.start()
    time.sleep(2)
    a = kies(s, "Anna", 1)
    time.sleep(.5)
    eis("na een herstart is alles er nog", tel(s, "wt.v1") == n and heeft(s, "Anna", "leegte") and s.score("Anna", "titel") == 1)
    for k in (710, 711, 712, 713, 714, 715, 200):
        a.typ(f"trigger wt.menu set {k}")
        time.sleep(.3)
    eis("alles kan weer uit", tel(s, "wt.v1") == 0 and [s.score("Anna", o) for o in ("vlag", "licht", "deel", "tuin", "gevel", "lucht", "titel")] == [0] * 7)
    a.typ("trigger wt.menu set 301")
    time.sleep(.3)
    s.c("tp Anna 0.5 64 19.5")
    time.sleep(.2)
    eis("vlag hangt er weer", tel(s, "wt.v1") > 0)
    s.c("function wt:admin/geef_toren_vrij {toren:1}")
    time.sleep(.5)
    eis("een vrijgegeven toren heeft geen versiering meer", tel(s, "wt.v1") == 0)
    for q in (a, b, c):
        q.weg()


def main():
    map_, jar, java, poortnr, deel = *sys.argv[1:4], int(sys.argv[4]), sys.argv[5]
    s = Server(map_, jar, java, poortnr, nieuw=True).start()
    try:
        s.installeer()
        wacht(lambda: s.score("#leegte_klaar", "sys") == 1, 30)
        {"dieren": dier, "parkour": parkour, "bezem": bezem, "prestaties": prestatie}[deel](s)
        proef_log(s)
    finally:
        try:
            s.stop()
        except Exception:
            s.p.kill()
    print(f"\n{sum(proef.UIT)} van {len(proef.UIT)} goed")
    sys.exit(not all(proef.UIT))


if __name__ == "__main__":
    main()
