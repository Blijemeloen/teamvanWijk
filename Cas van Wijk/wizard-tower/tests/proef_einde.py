"""Proef van deel 4: de Leegte met de eindmachine, bezoekers, bijwerken vanuit deel 3 en de snelheid, op een echte server.

Gebruik: python3 tests/proef_einde.py <werkmap> <server.jar> <java> <poort> machine|duur|bezoeker|snelheid
         python3 tests/proef_einde.py <werkmap> <server.jar> <java> <poort> bijwerken <datapack van deel 3.zip>
"""
import math
import re
import shutil
import sys
import time

import proef
import eindmachine as em
import leegte as lg
import machinedelen
import versiering
from proef import NAMEN, Bot, Server, eco, eis, munten, munten_f, pos, zet_geld
from proef_etages import kies, niveaus, zet_etages

LOOP = em.LOOP


def wacht(voorwaarde, tijd=10):
    einde = time.time() + tijd
    while time.time() < einde:
        if voorwaarde():
            return True
        time.sleep(.1)
    return bool(voorwaarde())


def in_leegte(s, wie):
    return "passed" in s.c(f"execute in wt:leegte if entity @a[name={wie},distance=0..]")


def heeft(s, wie, prestatie):
    return "passed" in s.c(f"execute if entity @a[name={wie},advancements={{wt:p/{prestatie}=true}}]")


def poort_in(s, b):
    """Echt door de ring van de Grote Poort lopen."""
    s.c(f"execute in minecraft:overworld run tp {b.naam} 0.5 66 3.5 180 0")
    b.wacht_op(.5, 3.5)
    b.loop((.5, .5))
    time.sleep(.6)


def geef(s, b, x):
    """In de Leegte op een knop lopen en er weer af."""
    s.c(f"execute in wt:leegte run tp {b.naam} {x + .5} {LOOP} 23.5")
    b.wacht_op(x + .5, 23.5)
    b.loop((x + .5, 20.5))
    time.sleep(.3)
    b.loop((x + .5, 23.5))


def staat(s, deel, stap=23):
    """Welk deel van de blokken van dit onderdeel staat er? Wat een later onderdeel overneemt telt niet mee."""
    alle = machinedelen.delen()
    later = {q for d in alle[deel:] for q in d.b}
    d = [q for q in alle[deel - 1].b.items() if q[0] not in later][::stap]
    return sum("passed" in s.c(f"execute in wt:leegte if block {x} {y + LOOP} {z} {b}") for (x, y, z), b in d) / len(d)


def geen_fabriek(s, *torens):
    for t in torens:
        for f in range(1, 9):
            s.c(f"scoreboard players set #t{t}.f{f} wt.timer 2000000000")


def machine(s):
    print("De Leegte en de eindmachine")
    eis("de Leegte is gebouwd", wacht(lambda: s.score("#leegte_klaar", "sys") == 1, 30) and "passed" in s.c("execute in wt:leegte if block 0 80 20 gold_block"))
    daan = Bot("Daan", s.poort)
    time.sleep(.5)
    daan.weg()
    a, b, c = (kies(s, n, t) for n, t in (("Anna", 1), ("Bram", 2), ("Casper", 3)))
    for _ in range(3):
        s.c("function wt:admin/ascensie {toren:1}")
    time.sleep(1)
    eis("na drie keer is de doorgang nog dicht", s.score("#leegte", "sys") == 0 and "passed" not in s.c("execute if block 0 72 0 end_gateway"))
    sinds = time.time()
    s.c("function wt:admin/ascensie {toren:1}")
    time.sleep(.6)
    eis("na vier keer gaat de doorgang open, met een bericht voor iedereen", s.score("#leegte", "sys") == 1 and "passed" in s.c("execute if block 0 72 0 end_gateway") and c.zag("doorgang naar de Leegte is open", sinds))
    sinds = time.time()
    poort_in(s, c)
    eis("wie nog geen vier keer heeft gedaan, mag er niet in", not in_leegte(s, "Casper") and c.zag("Alleen wie 4 keer", sinds))
    c.loop((.5, 5.5))
    poort_in(s, a)
    eis("Anna loopt door de poort en staat op het eiland", in_leegte(s, "Anna") and math.dist(a.pos, (.5, 81, 27.5)) < 1.5, a.pos)
    prijs = [d["prijs"] for d in em.DELEN]
    doel, inhoud = lambda: munten_f(s, "#eind_doel", "v"), lambda: munten_f(s, "#eind", "v")
    eis("onderdeel 1, prijs voor een bouwer", s.score("#eind_deel", "sys") == 1 and doel() == prijs[0], eco.toon(doel()))
    geen_fabriek(s, 1, 2, 3)
    s.c("kill @e[type=item_display,tag=wt.p1]")
    for (x, _, deel), geld in zip(em.KNOPPEN, (10**15 + 7, 2 * 10**15 + 123_456_789, 999_999_999)):
        zet_geld(s, "Anna", geld)
        voor = inhoud()
        geef(s, a, x)
        eis(f"geef {100 // deel}% klopt precies", munten(s, "Anna") == geld - geld // deel and inhoud() == voor + geld // deel, (geld, munten(s, "Anna"), inhoud() - voor))
    sinds = time.time()
    geef(s, a, 4)
    eis("zonder geld: melding", a.zag("te weinig munten", sinds))
    for _ in range(4):
        s.c("function wt:admin/ascensie {toren:2}")
    poort_in(s, b)
    wacht(lambda: s.score("#t2", "mee") == 1, 5)
    geen_fabriek(s, 1, 2, 3)
    eis("een lopend onderdeel wordt niet duurder als er iemand bij komt", in_leegte(s, "Bram") and doel() == prijs[0])
    eis("onderdeel 1 staat er nog niet", staat(s, 1) < .2, staat(s, 1))
    rest, geld = doel() - inhoud(), 10**18 + 5
    zet_geld(s, "Anna", geld)
    sinds = time.time()
    geef(s, a, 4)
    time.sleep(.5)
    eis("je betaalt nooit meer dan nodig", munten(s, "Anna") == geld - rest, geld - rest - munten(s, "Anna"))
    eis("onderdeel 1 verschijnt", staat(s, 1) == 1 and c.zag("Fundament is klaar", sinds), staat(s, 1))
    eis("onderdeel 2 is voor twee bouwers", s.score("#eind_deel", "sys") == 2 and doel() == 2 * prijs[1] and inhoud() == 0, eco.toon(doel()))
    eis("het bord laat het zien", "Pilaren" in (r := s.c("execute in wt:leegte run data get entity @e[tag=wt.eindbord,limit=1,distance=0..] text")) or "eind.deel" in r, r[:90])
    # vallen en terug
    s.c("execute in wt:leegte run tp Bram 60.5 30 0.5")
    time.sleep(.8)
    eis("wie van het eiland valt, komt terug bij het begin", in_leegte(s, "Bram") and math.dist(b.pos, (.5, 81, 27.5)) < 1.5, b.pos)
    b.loop((.5, 33.5))
    time.sleep(.6)
    eis("door de poort terug sta je op het plein", not in_leegte(s, "Bram") and math.hypot(b.pos[0] - .5, b.pos[2] - 13.5) < 2, b.pos)
    # Bram stopt: prijs opnieuw laten uitrekenen
    b.weg()
    time.sleep(.5)
    s.c("function wt:admin/machine_herbereken")
    eis("admin rekent de prijs opnieuw uit voor wie er is", doel() == prijs[1], eco.toon(doel()))
    # herstart halverwege
    zet_geld(s, "Anna", 5 * 10**15)
    geef(s, a, 0)
    lees = lambda: (s.score("#eind_deel", "sys"), doel(), inhoud(), munten(s, "Anna"), s.score("#eind_n", "sys"))
    voor = lees()
    a.weg(), c.weg()
    time.sleep(.5)
    s.stop(), s.start()
    time.sleep(2)
    eis("na een herstart staat alles er nog", lees() == voor and staat(s, 1) == 1, (lees(), voor))
    a = Bot("Anna", s.poort)
    time.sleep(1)
    eis("wie in de Leegte uitlogde, staat weer op het plein", not in_leegte(s, "Anna"))
    a.weg()
    a, c = kies(s, "Anna", 4), kies(s, "Casper", 3)
    eis("ook op een andere kleur mag Anna meteen weer naar de Leegte", s.score("#t4", "asc") == 4)
    poort_in(s, a)
    for deel in range(2, 11):
        geen_fabriek(s, 3, 4)
        zet_geld(s, "Anna", 19 * 10**17)
        geef(s, a, 4)
        ok = wacht(lambda: s.score("#eind_deel", "sys") == deel + 1, 2)
        if not ok or staat(s, deel, 41) < 1:
            eis(f"onderdeel {deel}", False, (s.score("#eind_deel", "sys"), staat(s, deel, 41)))
    eis("alle tien onderdelen staan er", all(staat(s, d, 61) > .97 for d in range(1, 11)) and s.score("#eind_af", "sys") == 1, [round(staat(s, d, 61), 2) for d in range(1, 11)])
    eis("vuurwerk begint", (s.score("#eind_show", "sys") or 0) > 50 and wacht(lambda: "passed" in s.c("execute if entity @e[type=firework_rocket]"), 3))
    time.sleep(2.2)
    eis("iedereen die er is krijgt de titel", all(heeft(s, n, "eind") and s.score(n, "titel") == 25 for n in ("Anna", "Casper")) and heeft(s, "Anna", "bouwer") and not heeft(s, "Casper", "bouwer"))
    r = s.c("data get entity @e[tag=wt.beeld,limit=1] text")
    nm = s.c("data get storage wt:sys eind_lijst")
    eis("standbeeld met alle namen op het plein", all(n in nm for n in ("Anna", "Bram", "Casper")) and all(n in r for n in ("Anna", "Bram", "Casper")) and "Hoeders" in r and "passed" in s.c(f"execute if block {em.BEELD[0]} 65 {em.BEELD[1]} deepslate_tiles"), nm[-90:])
    daan, b = Bot("Daan", s.poort), Bot("Bram", s.poort)
    time.sleep(2.6)
    eis("wie er niet was krijgt de titel bij het inloggen", heeft(s, "Daan", "eind") and heeft(s, "Bram", "eind"))
    poort_in(s, c), poort_in(s, daan)
    eis("nu mag iedereen in de Leegte kijken", in_leegte(s, "Casper") and in_leegte(s, "Daan"))
    eis("er zijn geen knoppen meer", "passed" not in s.c(f"execute in wt:leegte if block 0 {LOOP} 20 light_weighted_pressure_plate"))
    s.c("scoreboard players set #t4.f1 wt.timer 1")
    zet_geld(s, "Anna", 100)                 # het product gaat echt over de band: dat duurt zo'n 17 seconden
    eis("daarna gaat de fabriek gewoon door", wacht(lambda: munten(s, "Anna") > 100, 30), munten(s, "Anna"))
    for q in (a, b, c, daan):
        q.weg()


def duur(s):
    """Meet het echte inkomen van een volle toren in de laatste stijl; daar zijn de prijzen op gebouwd."""
    print("Hoe lang duurt de eindmachine?")
    kies(s, "Anna", 1)
    for _ in range(4):
        s.c("function wt:admin/ascensie {toren:1}")
    zet_etages(s, 1, 8, 5)
    for m in range(6):
        s.c(f"scoreboard players set #t1.f8.m{m} wt.lvl 5")
    s.c("function wt:t1/f8/herstel")
    s.c("tp Anna 0.5 64 19.5")
    s.c("tick sprint 3000")
    wacht(lambda: "sprint" not in s.c("tick query").lower(), 60)
    time.sleep(5)
    s.c("tick freeze")
    zet_geld(s, "Anna", 0)
    n = s.score("#tik", "sys")
    s.c("tick unfreeze")
    s.c("tick sprint 36000")
    while s.score("#tik", "sys") < n + 36000:
        time.sleep(.2)
    s.c("tick freeze")
    per = munten(s, "Anna") / (s.score("#tik", "sys") - n) * 20
    s.c("tick unfreeze")
    reken = sum(eco.per_seconde(e, [5] * 6, 4) for e in eco.ETAGES)
    # regenboogproducten zijn toeval: in een half uur zijn het er op de bovenste etage 30, geef of neem 5, en dat scheelt al 2,4 procent
    eis("inkomen op de server is zoals berekend", abs(per / reken - 1) < .07, f"{eco.toon(int(per))} gemeten, {eco.toon(int(reken))} berekend")
    uren = sum(d["prijs"] for d in em.DELEN) / per / 3600
    eis("eindmachine duurt ongeveer 22 uur", abs(uren - 22) < 1, f"{uren:.1f} uur")


def bezoeker(s):
    print("Negen spelers, acht torens")
    bots = []
    for t, n in enumerate(NAMEN[:7], 1):
        bots.append(kies(s, n, t))
    gast = Bot("Gast", s.poort)
    time.sleep(.6)
    eis("zolang er een toren vrij is: gewoon welkom", gast.zag("Kies een vrije toren", 0) and not gast.zag("bezet", 0))
    sinds = time.time()
    bots.append(kies(s, NAMEN[7], 8))
    time.sleep(.4)
    eis("bij de laatste toren hoort wie geen toren heeft het meteen", gast.zag("Alle torens zijn nu bezet", sinds) and not bots[0].zag("Alle torens zijn nu bezet", sinds))
    sinds = time.time()
    laat = Bot("Laatkomer", s.poort)
    time.sleep(.8)
    eis("nieuwe speler: 'Alle torens zijn bezet, kijk gerust rond'", laat.zag("Alle torens zijn bezet, kijk gerust rond", sinds) and not laat.zag("Kies een vrije toren", sinds))
    gast.weg()
    sinds = time.time()
    gast = Bot("Gast", s.poort)
    time.sleep(.8)
    eis("bij opnieuw inloggen weer", gast.zag("Alle torens zijn bezet, kijk gerust rond", sinds))
    x, z = pos(5, 0, 13)
    gast.loop(pos(5, 0, 16), (x, z))
    time.sleep(.3)
    eis("een bezette toren kun je niet pakken", not s.score("Gast", "toren"))
    s.c("function wt:admin/sterren_nu")
    s.c("tp @e[type=item_display,tag=wt.ster] 20.5 65.2 20.5")
    s.c("scoreboard players set @e[type=item_display,tag=wt.ster] wt.leeft 44")
    s.c("tp Gast 20.5 64 20.5")
    time.sleep(1)
    eis("een bezoeker pakt geen sterren en heeft geen geld", munten(s, "Gast") == 0 and not s.score("Gast", "ster"), munten(s, "Gast"))
    gast.typ("trigger wt.menu set 1")
    time.sleep(.5)
    eis("een bezoeker kan het Toverboek openen", gast.menus == 1, gast.menus)
    s.c(f"tp {NAMEN[4]} 0.5 64 19.5")        # anders staat de vorige eigenaar nog op de knop
    time.sleep(.3)
    sinds = time.time()
    s.c("function wt:admin/geef_toren_vrij {toren:5}")
    time.sleep(.5)
    eis("komt er een toren vrij, dan horen de bezoekers dat", all(q.zag("Toren 5", sinds) for q in (gast, laat)) and not bots[0].zag("Toren 5 (", sinds))
    vx, vz = pos(5, 0, 16)
    s.c(f"tp Gast {vx} 64 {vz}")
    gast.wacht_op(vx, vz)
    gast.loop((x, z))
    time.sleep(.5)
    eis("en wie het eerst is, kan hem kiezen", s.score("Gast", "toren") == 5)
    eis("de vorige eigenaar is zijn toren kwijt", s.score(NAMEN[4], "toren") == 0)
    for q in bots + [gast, laat]:
        q.weg()


def bijwerken(s, oud):
    print("Een wereld van deel 3 bijwerken")
    b = kies(s, "Anna", 1)
    for _ in range(4):
        s.c("function wt:admin/ascensie {toren:1}")
    zet_etages(s, 1, 8, 5)
    for m in range(6):
        s.c(f"scoreboard players set #t1.f8.m{m} wt.lvl 5")
    zet_geld(s, "Anna", 3 * 10**15 + 7)
    s.c("function wt:poort/vol")
    b.weg()
    time.sleep(.5)
    lees = lambda: (munten(s, "Anna"), munten(s, "Anna", "t"), s.score("Anna", "asc"), s.score("#poort_vol", "sys"))
    voor, toren = lees(), niveaus(s, 1)
    s.pak()
    s.c("reload")                            # zonder herstart bestaat de Leegte nog niet
    time.sleep(9)
    eis("alleen herladen: alles blijft, de rest van deel 4 staat er al", lees() == voor and "passed" in s.c("execute if block 33 64 33 light_weighted_pressure_plate") and s.score("#leegte_klaar", "sys") in (None, 0))
    s.stop(), s.start()
    eis("na een herstart bouwt de Leegte zichzelf", wacht(lambda: s.score("#leegte_klaar", "sys") == 1, 40) and "passed" in s.c("execute in wt:leegte if block 0 80 20 gold_block"))
    eis("geld en Ascensies blijven", lees() == voor, voor)
    bomen = sum("passed" in s.c(f"execute if block {x} 64 {z} spruce_log") for x, z, _ in __import__("plein").bos(True))
    eis("geen bomen meer op de banen", bomen == 0, bomen)
    b = kies(s, "Anna", 7)
    eis("de hele toren is er weer, op een andere kleur", niveaus(s, 7) == toren and s.score("#t7", "asc") == 4)
    time.sleep(2.5)
    eis("wie al vier keer was begonnen, opent de doorgang", s.score("#leegte", "sys") == 1 and s.score("#eind_deel", "sys") == 1)
    mist = lambda: [q for q in ("leerling", "gezel", "meester", "vuur", "ijs", "natuur", "leegte", "miljard") if not heeft(s, "Anna", q)]
    eis("prestaties tellen met terugwerkende kracht", wacht(lambda: not mist(), 20) and not heeft(s, "Anna", "pad1"), (mist(), heeft(s, "Anna", "pad1")))
    poort_in(s, b)
    eis("en Anna kan erdoor", in_leegte(s, "Anna"))
    b.weg()


def snelheid(s):
    print("Acht spelers, alles aan")
    bots = [kies(s, n, t) for t, n in enumerate(NAMEN, 1)]
    for t, n in enumerate(NAMEN, 1):
        for _ in range(4 if t % 2 else t // 2):
            s.c(f"function wt:admin/ascensie {{toren:{t}}}")
        zet_etages(s, t, 8, 5)
        for o, w in (("dieren", 2**30 - 1), ("dtel", 30), ("dier", 31 - t), ("dbonus", 5), ("vlag", 1 + t % 4), ("licht", 5 + t % 4), ("deel", 9 + t % 4), ("tuin", 20 + t), ("gevel", 29 + t % 5), ("lucht", 33 + t)):
            s.c(f"scoreboard players set {n} wt.{o} {w}")
        s.c(f"execute as {n} run function wt:speler/versier")
    s.c("function wt:poort/vol")
    for i in range(1, 11):
        s.c(f"execute in wt:leegte run function wt:eind/deel{i}")
    time.sleep(3)
    for i, b in enumerate(bots[:3]):
        s.c(f"execute in wt:leegte run tp {b.naam} {i - 1}.5 81 25.5")
    for b, n in zip(bots[3:6], (3, 4, 3)):
        s.c(f"execute as {b.naam} at @s run function wt:baan/start{n}")
    time.sleep(3)
    eis("vliegers, bouwers en familiars zijn bezig", sum(in_leegte(s, n) for n in NAMEN[:3]) == 3 and sum((s.score(n, "baan") or 0) > 0 for n in NAMEN) == 3)
    s.c("function wt:admin/sterren_nu")
    metingen = []
    for _ in range(5):
        time.sleep(6)
        r = s.c("tick query")
        metingen.append([float(v.replace(",", ".")) for v in re.findall(r"(\d+[.,]\d+)", r)])
        print("   ", r.replace("\n", " ")[:200], flush=True)
    gem = [m[1] if len(m) > 1 and m[0] == 20 else m[0] for m in metingen]
    eis("gemiddeld ruim onder 50 ms per tik", max(gem) < 25, gem)
    n = s.c("execute if entity @e")
    print("    dingen in de wereld:", n)
    for b in bots:
        b.weg()
    time.sleep(3)
    eis("als iedereen weg is, zijn familiars en bezems opgeruimd", "passed" not in s.c("execute if entity @e[tag=wt.bz]") and not any("passed" in s.c(f"execute if entity @e[tag=wt.d{t}]") for t in range(1, 9)))


def main():
    map_, jar, java, poortnr, deel = *sys.argv[1:4], int(sys.argv[4]), sys.argv[5]
    s = Server(map_, jar, java, poortnr, nieuw=True)
    if deel == "bijwerken":
        shutil.copy(sys.argv[6], s.map / "world" / "datapacks" / "Wizard_Tower_datapack.zip")
    s.start()
    try:
        s.installeer()
        {"machine": lambda: machine(s), "duur": lambda: duur(s), "bezoeker": lambda: bezoeker(s), "snelheid": lambda: snelheid(s), "bijwerken": lambda: bijwerken(s, sys.argv[6])}[deel]()
        proef_log(s, deel != "bijwerken")
    finally:
        try:
            s.stop()
        except Exception:
            s.p.kill()
    print(f"\n{sum(proef.UIT)} van {len(proef.UIT)} goed")
    sys.exit(not all(proef.UIT))


def proef_log(s, alles=True):
    """Alleen herladen na een update kan nieuwe menu's niet inlezen; daar telt dus het log vanaf de herstart."""
    log = (s.map / "uit.log").read_text("utf-8", "replace") if alles else s.log()
    # een chatbericht voor een proefspeler die zelf net de verbinding verbrak: van Minecraft, niet van het pack
    log = re.sub(r"io\.netty\.channel\.StacklessClosedChannelException\n(\s+at .*\n)*Caused by: .*NativeIoException: .*Broken pipe|io\.netty\.channel\.unix\.Errors\$NativeIoException: .*Broken pipe\n", "", log)
    slecht = [r for r in log.splitlines() if re.search(r"Failed to load|Serialization|Couldn't|ERROR|Exception", r) and not re.search("uthlib|ertificat|ervices|ssl", r)]
    eis("geen fouten in het serverlog", not slecht, slecht[:3])


if __name__ == "__main__":
    main()
