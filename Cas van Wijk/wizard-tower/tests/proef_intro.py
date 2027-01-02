"""Proef van de intro: de film zelf, overslaan, weggaan, samen kijken, opnieuw kijken en herstarten, op een echte server.

Gebruik: python3 tests/proef_intro.py <werkmap> <server.jar> <java> <poort> film|gedoe|herstart|bijwerken [oud datapack]
"""
import math
import shutil
import sys
import time

import proef
import introontwerp as W
from proef import Bot, Server, eis, munten, pos, zet_geld
from proef_einde import geen_fabriek, in_leegte, proef_log, wacht
from proef_etages import kies
from proef_extra import tel

STAND = {"survival": 0, "creative": 1, "adventure": 2, "spectator": 3}


def stand(s, wie, welke):
    return s.c(f"data get entity {wie} playerGameType").strip().endswith(str(STAND[welke]))


def plek(s, wie):
    r = s.c(f"data get entity {wie} Pos").split("[")[1].split("]")[0]
    return [float(v.strip(" d")) for v in r.split(",")]


def kijker(naam, s):
    b = Bot(naam, s.poort)
    b.stil = True
    return b


def op_plein(s, wie):
    return stand(s, wie, "adventure") and math.dist(plek(s, wie), W.SPAWN) < .1 and not s.score(wie, "intro")


def schoon(s):
    """Niets van de film blijft achter."""
    weg = wacht(lambda: not tel(s, "wt.show") and not tel(s, "wt.p9") and s.score("#show", "sys") == 0, 6)
    return weg and wacht(lambda: "36 force" in s.c("execute in wt:leegte run forceload query"), 3)


def film(s):
    print("De film")
    b = kijker("Anna", s)
    t0 = time.time()
    eis("nieuwe speler kijkt door een camera", wacht(lambda: stand(s, "Anna", "spectator") and tel(s, "wt.cam") == 1, 5))
    eis("tovenaars vliegen rond", wacht(lambda: tel(s, "wt.npc") >= len([v for v in W.vliegers() if v[0] == "overworld"]) + 3, 2), tel(s, "wt.npc"))
    spoor, was, traag, mis = [], None, [], 0
    knop = s.score("#t1", "bezet"), munten(s, "Anna")
    while time.time() - t0 < 105 and s.score("Anna", "intro"):
        k = (s.score("Anna", "intro") or 0) // W.STAP
        if k != was:
            q = plek(s, "Anna")
            r = s.c("data get entity @e[type=item_display,tag=wt.cam,limit=1] Pos")
            if "[" in r:
                c = [float(v.strip(" d")) for v in r.split("[")[1].split("]")[0].split(",")]
                mis += math.dist(q, c) > 12                                  # de speler reist met de camera mee
            if k == 110:
                blok = lambda y, naam: "passed" in s.c(f"execute in wt:leegte if block {W.TX - 10} {y} {W.TZ} {naam}")
                eis("voorbeeldtoren: acht etages, dak, machines en producten", not any(blok(59 + 9 * f + 2, "air") for f in range(8)) and tel(s, "wt.toon") > 100 and tel(s, "wt.p9") > 40,
                    (tel(s, "wt.toon"), tel(s, "wt.p9")))
            spoor.append((k, in_leegte(s, "Anna"), q))
            was = k
        if k // 30 >= len(traag):
            r = s.c("tick query")
            traag.append(float(r.split("Average time per tick: ")[1].split("ms")[0]))
        time.sleep(.1)
    duur = time.time() - t0
    n = W.controle()
    eis("de film duurt ongeveer anderhalve minuut en stopt vanzelf", abs(duur - n * W.STAP / 20) < 6, f"{duur:.0f} s")
    eis("de speler blijft bij de camera", mis <= 3 and len(spoor) > 150, (mis, len(spoor)))
    eis("eerst het plein, dan de voorbeeldtoren, dan weer het plein", [a for a, b_ in zip([x[1] for x in spoor], [None] + [x[1] for x in spoor]) if a != b_] == [False, True, False])
    import steegontwerp as D
    langs = lambda n: min(math.dist((q[0], q[2]), D.waar(n, 0, -1)[:2]) for _, leeg, q in spoor if not leeg)
    eis("de rondleiding gaat door de steeg en alle zes de winkels", all(langs(n) < 2.5 for n in D.HUIZEN), {n: round(langs(n), 1) for n in D.HUIZEN})
    eis("de server heeft het er rustig onder", max(traag[2:]) < 15, f"ms per tik: {traag}")
    eis("daarna sta je op het plein en kun je lopen", wacht(lambda: op_plein(s, "Anna"), 3), plek(s, "Anna"))
    eis("welkomsttekst na de film", wacht(lambda: b.zag("Kies een vrije toren", t0 + 70), 3))
    eis("de film raakt geen torens of munten aan", (s.score("#t1", "bezet"), munten(s, "Anna")) == knop and [s.score(f"#t{t}", "etages") for t in range(1, 9)] == [1] * 8)
    eis("alles van de film is opgeruimd", schoon(s))
    eis("voorbeeldtoren blijft staan voor de volgende", wacht(lambda: tel(s, "wt.toon") == 0, 20) and s.score("#show_klaar", "sys") == 1)
    b.stil = False
    b.pos = tuple(plek(s, "Anna"))
    x, z = pos(1, 0, 16)
    s.c(f"tp Anna {x} 64 {z}")
    b.wacht_op(x, z)
    b.loop(pos(1, 0, 13))
    eis("toren kiezen werkt", wacht(lambda: s.score("Anna", "toren") == 1, 3))
    b.weg()
    b = Bot("Anna", s.poort)
    time.sleep(1)
    eis("de tweede keer geen film", stand(s, "Anna", "adventure") and not s.score("Anna", "intro"))
    b.weg()


def gedoe(s):
    print("Overslaan, samen kijken en weggaan")
    a = kijker("Anna", s)
    wacht(lambda: (s.score("Anna", "intro") or 0) > 60, 15)
    b = kijker("Bram", s)
    eis("de tweede kijker begint op een goed moment", wacht(lambda: (s.score("Bram", "intro") or 0) > 45, 9) and s.score("Anna", "intro") > s.score("Bram", "intro") + 30)
    eis("ieder een eigen camera", tel(s, "wt.cam") == 2 and math.dist(plek(s, "Anna"), plek(s, "Bram")) > 3, (plek(s, "Anna"), plek(s, "Bram")))
    a.toetsen(sluip=True)
    eis("sluipen slaat de film over", wacht(lambda: op_plein(s, "Anna"), 2))
    a.toetsen()
    eis("Bram kijkt gewoon verder", s.score("Bram", "intro") > 0 and stand(s, "Bram", "spectator") and tel(s, "wt.cam") == 1 and tel(s, "wt.gids") == 3)
    b.weg()
    eis("weg midden in de film: alles opgeruimd", schoon(s))
    b = Bot("Bram", s.poort)
    eis("terug: gewoon op het plein, met uitleg", wacht(lambda: op_plein(s, "Bram"), 3) and wacht(lambda: b.zag("Kies een vrije toren", 0), 2))

    print("Opnieuw kijken met een toren")
    a.stil = False
    a = (a.weg(), kies(s, "Anna", 1))[1]
    geen_fabriek(s, 1)
    s.c("scoreboard players set Anna wt.dieren 1"), s.c("scoreboard players set Anna wt.dier 1")
    eis("familiar vliegt mee", wacht(lambda: tel(s, "wt.d1") > 0, 4))
    zet_geld(s, "Anna", 10**15)
    a.stil = True
    a.typ("trigger wt.menu set 6")
    eis("knop in het Toverboek start de film", wacht(lambda: stand(s, "Anna", "spectator"), 2))
    time.sleep(1)
    eis("en hij begint meteen", s.score("Anna", "intro") > 12, s.score("Anna", "intro"))
    time.sleep(2)
    eis("familiar wacht zolang", tel(s, "wt.d1") == 0)
    for _ in range(3):                           # langs knoppen vliegen mag nooit iets kopen of geven
        s.c("execute as Anna at Anna run function wt:speler/tik")
    lvl = [s.score(f"#t1.f1.m{m}", "lvl") for m in range(6)]
    s.c(f"scoreboard players set Anna wt.intro {(W.controle() - 21) * W.STAP}")      # bijna geland: vlak boven het plein
    eis("aan het eind staat Anna weer op het plein", wacht(lambda: op_plein(s, "Anna"), 12))
    eis("munten, toren en machines zijn hetzelfde", munten(s, "Anna") == 10**15 and s.score("Anna", "toren") == 1 and [s.score(f"#t1.f1.m{m}", "lvl") for m in range(6)] == lvl)
    eis("familiar is terug", wacht(lambda: tel(s, "wt.d1") > 0, 5))
    s.c("execute in wt:leegte run tp Anna 0.5 81 27.5")
    time.sleep(.5)
    a.typ("trigger wt.menu set 6")
    time.sleep(1)
    eis("ook te starten vanuit de Leegte", stand(s, "Anna", "spectator") and not in_leegte(s, "Anna"))
    a.toetsen(sluip=True)
    eis("en over te slaan", wacht(lambda: op_plein(s, "Anna"), 2))
    a.toetsen()
    a.stil = False

    print("Zonder voorbeeldtoren en uitgezet")
    wacht(lambda: s.score("#show", "sys") == 0, 5)
    s.c("scoreboard players set #show_klaar wt.sys 0")
    c = kijker("Casper", s)
    eis("zonder voorbeeldtoren slaat hij dat stuk over", wacht(lambda: (s.score("Casper", "intro") or 0) > 900, 22) and not in_leegte(s, "Casper") and stand(s, "Casper", "spectator"))
    c.toetsen(sluip=True)
    time.sleep(.5)
    s.c("scoreboard players set #show_klaar wt.sys 1")
    s.c("function wt:admin/intro_uit")
    d = Bot("Daan", s.poort)
    eis("uitgezet: meteen op het plein", wacht(lambda: d.zag("Kies een vrije toren", 0), 3) and op_plein(s, "Daan"))
    s.c("function wt:admin/intro_aan")
    print("Volle server")
    for t in range(2, 9):
        s.c(f"scoreboard players set #t{t} wt.bezet 1")
    e = kijker("Eva_1", s)
    wacht(lambda: (s.score("Eva_1", "intro") or 0) > 20, 9)
    e.toetsen(sluip=True)
    eis("bezoeker krijgt na de film de bezoekerstekst", wacht(lambda: e.zag("bezoeker", 0), 3) and op_plein(s, "Eva_1"))
    for x in (a, b, c, d, e):
        x.weg()
    eis("alles opgeruimd", schoon(s))


def herstart(s):
    print("Herstart midden in de film")
    a = kijker("Anna", s)
    wacht(lambda: (s.score("Anna", "intro") or 0) > 420, 35)
    eis("Anna is bij de voorbeeldtoren", in_leegte(s, "Anna"))
    s.stop()
    a.weg()
    s.start()
    time.sleep(8)
    eis("na de herstart hangt er geen tovenaar meer", schoon(s))
    a = Bot("Anna", s.poort)
    eis("Anna komt gewoon op het plein", wacht(lambda: op_plein(s, "Anna"), 4))
    b = kijker("Bram", s)
    eis("en de film werkt nog, ook bij de toren", wacht(lambda: (s.score("Bram", "intro") or 0) > 480, 40) and in_leegte(s, "Bram") and tel(s, "wt.p9") > 20 and tel(s, "wt.toon") > 100, tel(s, "wt.p9"))
    eis("geen dubbele tovenaars", tel(s, "wt.npc") == len(W.vliegers()), tel(s, "wt.npc"))
    a.weg(), b.weg()


def bijwerken(s, oud):
    print("Een wereld van deel 4 bijwerken")
    a = kies(s, "Anna", 1)
    geen_fabriek(s, 1)
    zet_geld(s, "Anna", 123 * 10**9 + 45)
    a.weg()
    s.pak()
    s.stop(), s.start()
    eis("voorbeeldtoren bouwt zichzelf", wacht(lambda: s.score("#show_klaar", "sys") == 1, 60))
    a = kies(s, "Anna", 1)
    time.sleep(1)
    eis("bestaande speler: geen film, alles behouden", stand(s, "Anna", "adventure") and munten(s, "Anna") - 123 * 10**9 in range(45, 60) and s.score("Anna", "toren") == 1)
    s.c("scoreboard players set #intro_uit wt.sys 0")
    b = kijker("Bram", s)
    eis("nieuwe speler: wel de film", wacht(lambda: (s.score("Bram", "intro") or 0) > 20, 9) and stand(s, "Bram", "spectator"))
    a.weg(), b.weg()


def main():
    map_, jar, java, poort, deel = *sys.argv[1:4], int(sys.argv[4]), sys.argv[5]
    s = Server(map_, jar, java, poort, nieuw=True)
    if deel == "bijwerken":
        shutil.copy(sys.argv[6], s.map / "world" / "datapacks" / "Wizard_Tower_datapack.zip")
    s.start()
    try:
        s.installeer(intro=True)
        {"film": film, "gedoe": gedoe, "herstart": herstart}[deel](s) if deel != "bijwerken" else bijwerken(s, sys.argv[6])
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
