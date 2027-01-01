"""Proef van het plein, de torens, de kelder en het samenspelen op een echte server met acht testspelers.

Gebruik: python3 tests/proef.py <werkmap> <server.jar> <java> [poort] [alles|kopen|samen|snelheid]
"""
import math
import pathlib
import re
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent.parent / "generator")]
import eco
import pak
import plein
import torens
from bot import Bot
from bouwen import draai_xz
from server import Server

UIT = []
E1 = eco.ETAGES[0]
NAMEN = ["Anna", "Bram", "Casper", "Daan", "Eva_1", "Fleur", "Gijs", "Hanna"]


def eis(naam, goed, info=""):
    UIT.append(bool(goed))
    print(("  OK   " if goed else "  FOUT ") + naam + (f"  [{info}]" if info != "" else ""), flush=True)


def pos(t, x, z):
    tx, tz, r = plein.TORENS[t - 1]
    x, z = draai_xz(x, z, r)
    return tx + x + .5, tz + z + .5


def munten(s, wie, o="m"):
    return (s.score(wie, o + "h") or 0) * 10**9 + (s.score(wie, o + "l") or 0)


def zet_geld(s, wie, n):
    s.c(f"scoreboard players set {wie} wt.mh {n // 10**9}")
    s.c(f"scoreboard players set {wie} wt.ml {n % 10**9}")


def naar(s, b, t, x, z, y=60):
    """Zet de bot naast een plek en laat hem er echt op lopen."""
    nx, nz = pos(t, x, z - 2) if abs(z) >= 6 else pos(t, x * .6, z * .6)
    s.c(f"tp {b.naam} {nx} {y} {nz}")
    b.wacht_op(nx, nz)
    b.loop(pos(t, x, z))


def eraf(b, t):
    b.loop(pos(t, 1.5, 0))


def kiest(s, b, t):
    """Laat een speler die al op de server is toren t kiezen."""
    x, z = pos(t, 0, 16)
    s.c(f"tp {b.naam} {x} 64 {z}")
    b.wacht_op(x, z)
    b.loop(pos(t, 0, 13))


def getallen(s):
    print("Getallen")
    fout = []
    for n in (0, 7, 999, 1000, 1005, 50_020, 999_999, 1_000_000, 1_020_003, 75_000_000, 999_999_999, 10**9, 1_230_000_000, 12 * 10**9 + 50_000_000,
              999 * 10**9, 10**12, 1_050 * 10**9, 123_456 * 10**9, 10**15, 7_080_000 * 10**9, 10**18, 2 * 10**18):
        for _ in range(5):                   # de ranglijst kan er net tussendoor schrijven
            s.c(f"scoreboard players set #h wt.tmp {n // 10**9}")
            s.c(f"scoreboard players set #l wt.tmp {n % 10**9}")
            s.c("function wt:getal/toon")
            r = s.c("data get storage wt:f uit").split(": ", 1)[1].strip('"')
            if r == eco.toon(n):
                break
        if r != eco.toon(n):
            fout.append((n, r, eco.toon(n)))
    eis("bedragen tonen tot 2 x 10^18", not fout, fout)
    fout = []
    for f, e in enumerate(eco.ETAGES, 1):
        for niv in ([1, 0, 0, 0, 0, 0], [1, 1, 0, 0, 0, 0], [3, 2, 2, 0, 0, 0], [2, 4, 3, 2, 0, 0], [5, 5, 4, 3, 2, 1], [5, 5, 5, 5, 5, 5]):
            for m in range(6):
                s.c(f"scoreboard players set #t8.f{f}.m{m} wt.lvl {niv[m]}")
            s.c(f"function wt:t8/f{f}/reken")
            w, rb = munten_f(s, f"#t8.f{f}", "v"), munten_f(s, f"#t8.f{f}", "r")
            if w != eco.waarde(e, niv) or rb != w * 10 or s.score(f"#t8.f{f}", "per") != e["bron_ticks"][niv[0] - 1]:
                fout.append((f, niv, w, eco.waarde(e, niv), rb))
    s.c("function wt:t8/leegmaken")
    eis("productwaarde op alle etages klopt met de rekentabel", not fout, fout)


def munten_f(s, wie, o):
    return (s.score(wie, o + "h") or 0) * 10**9 + (s.score(wie, o + "l") or 0)


def kiezen(s, bots):
    print("Toren kiezen (8 spelers, 4 draairichtingen)")
    eis("uitleg van hoogstens 4 regels", len(eco.S["teksten"]["welkom"]) <= 4 and bots[0].zag("Kies een vrije toren", 0))
    for t, b in enumerate(bots, 1):
        kiest(s, b, t)
    time.sleep(.5)
    eis("iedereen heeft zijn eigen toren", [s.score(b.naam, "toren") for b in bots] == list(range(1, 9)))
    for t, b in enumerate(bots, 1):
        r = s.c(f"data get entity @e[tag=wt.naambord.{t},limit=1] text")
        x, z = pos(t, 0, 11.6)
        hier = s.c(f"execute positioned {x} 68.5 {z} if entity @e[tag=wt.naambord.{t},distance=..1]")
        eis(f"naam op toren {t} ({plein.TORENS[t - 1][2] * 90} graden)", b.naam in r and "passed" in hier)
        for d in (0, 2, 4):                  # niets ervoor: vrij zicht vanaf het plein
            x, z = pos(t, 0, 12 + d)
            if "passed" not in s.c(f"execute if block {math.floor(x)} 68 {math.floor(z)} air"):
                eis(f"vrij zicht op naambord {t}", False, d)
    b = bots[0]
    x, z = pos(1, 0, 13)
    eis("knop van gekozen toren is weg", "passed" in s.c(f"execute if block {math.floor(x)} 64 {math.floor(z)} air"))


def verdienen(s, bots):
    print("Geld verdienen en kopen")
    b = bots[0]
    eraf_van = [pos(1, 0, 0)]
    s.c(f"tp {b.naam} {eraf_van[0][0]} 60 {eraf_van[0][1]}")
    b.wacht_op(*eraf_van[0])
    time.sleep(1)
    time.sleep(1)
    balk = b.balk[-1][1]
    eis("balk onderin zonder aanhalingstekens", b"munten" in balk and b'"' not in balk)
    eis("kristallen liggen op de band", "passed" in s.c("execute if entity @e[tag=wt.p1]"))
    start = munten(s, b.naam)
    zet_geld(s, b.naam, 20)
    sinds = time.time()
    naar(s, b, 1, *torens.knop_xz(1))
    eis("te weinig geld koopt niets", s.score("#t1.f1.m1", "lvl") == 0 and 20 <= munten(s, b.naam) < 50, start)
    eis('melding "Nog X munten nodig"', b.zag("munten nodig", sinds))
    eraf(b, 1)
    s.c("scoreboard players set #t1.f1 wt.timer 100000")
    s.c("kill @e[tag=wt.p1]")
    zet_geld(s, b.naam, 10_000)
    naar(s, b, 1, *torens.knop_xz(1))
    time.sleep(1.5)
    eis("blijven staan koopt een keer", s.score("#t1.f1.m1", "lvl") == 1 and munten(s, b.naam) == 9_950, munten(s, b.naam))
    eraf(b, 1)
    c = bots[1]
    zet_geld(s, c.naam, 10**9)
    sinds = time.time()
    naar(s, c, 1, *torens.knop_xz(2))
    eis("knop van een ander koopt niets", s.score("#t1.f1.m2", "lvl") == 0 and munten(s, c.naam) >= 10**9 and c.zag("niet jouw toren", sinds))
    eis("volgende knop ontbreekt nog", s.score("#t1.f1.m3", "knop") == 0)

    zet_geld(s, b.naam, 10**9)
    fout, naam = [], b.naam
    for m in range(6):
        for n in range(s.score(f"#t1.f1.m{m}", "lvl"), 5):
            voor = munten(s, naam)
            naar(s, b, 1, *torens.knop_xz(m))
            p = eco.prijs(E1["machines"][m], n)
            if s.score(f"#t1.f1.m{m}", "lvl") != n + 1 or voor - munten(s, naam) != p:
                fout.append((m, n, voor - munten(s, naam), p))
            eraf(b, 1)
    eis("elke machine en elke upgrade te koop voor de juiste prijs", not fout, fout)
    voor = munten(s, naam)
    naar(s, b, 1, *torens.knop_xz(5))
    eis("maximaal niveau kost niets meer", munten(s, naam) == voor)
    eraf(b, 1)
    eis("waarde van een kristal", munten_f(s, "#t1.f1", "v") == eco.waarde(E1, [5] * 6), eco.toon(eco.waarde(E1, [5] * 6)))


def zweven(s, b):
    print("Zweefsteen")
    zet_geld(s, b.naam, 10**9)
    naar(s, b, 1, *pak.OP)
    time.sleep(.3)
    over, kristal = munten(s, b.naam) - 925_000_000, eco.waarde(E1, [5] * 6)      # de fabriek loopt door: hele kristallen mogen erbij
    eis("etage 2 gekocht voor 75 miljoen", s.score("#t1", "etages") == 2 and 0 <= over <= 3 * kristal and over % kristal in (0, eco.waarde(eco.ETAGES[1], [1, 0, 0, 0, 0, 0])), over)
    eis("nieuwe etage begint zonder achterstand", 0 <= s.score("#t1.f2", "timer") <= 40 and s.score("#t1.f8", "timer") == 20, s.score("#t1.f2", "timer"))
    eis("niet meteen omhoog", abs(b.pos[1] - 60) < .1)
    eraf(b, 1)
    b.loop(pos(1, *pak.OP))
    time.sleep(.6)
    eis("zweeft omhoog en blijft boven", abs(b.pos[1] - 69) < .1, b.pos)
    b.loop(pos(1, 2, 6), pos(1, *pak.NEER))
    time.sleep(.6)
    eis("zweeft weer omlaag", abs(b.pos[1] - 60) < .1, b.pos)
    eraf(b, 1)


def meet(s, naam, sec):
    a, ta = munten(s, naam), s.score("#tik", "sys")
    time.sleep(sec)
    return (munten(s, naam) - a) / ((s.score("#tik", "sys") - ta) / 20)


def verzamelen(s, bots):
    print("Inkomen met en zonder kijkers")
    b = bots[2]
    s.c("scoreboard players set #t3.f1 wt.timer 20")
    x, z = pos(3, 0, 0)
    s.c(f"tp {b.naam} {x} 60 {z}")
    b.wacht_op(x, z)
    time.sleep(19)
    dicht = meet(s, b.naam, 16)
    s.c(f"tp {b.naam} 0.5 64 19.5")
    time.sleep(19)
    weg_ = meet(s, b.naam, 16)
    eis("zelfde inkomen dichtbij en ver weg", abs(dicht - 1) < .2 and abs(weg_ - 1) < .2, f"{dicht:.2f} en {weg_:.2f} munten/s, verwacht 1")
    eis("ook zonder kijkers ligt de band gewoon vol", int(s.c("execute if entity @e[tag=wt.p3]").split("Count: ")[1]) >= 8)


def sterren(s, b):
    print("Vallende sterren")
    s.c("function wt:admin/sterren_nu")
    time.sleep(3)
    eis("10 sterren", s.score("#sterren", "sys") == 10)
    r = s.c("data get entity @e[tag=wt.ster,limit=1,sort=nearest] Pos")
    x, _, z = map(float, re.findall(r"(-?[\d.]+)d", r))
    voor = munten(s, b.naam)
    vrij = lambda dx, dz: all("passed" in s.c(f"execute if block {math.floor(x + dx * i)} 64 {math.floor(z + dz * i)} air") for i in (1, 2, 3, 4))
    dx, dz = next(r for r in ((1, 0), (-1, 0), (0, 1), (0, -1)) if vrij(*r))
    s.c(f"tp {b.naam} {x + 4 * dx} 64 {z + 4 * dz}")
    b.wacht_op(x + 4 * dx, z + 4 * dz)
    b.loop((x, z))
    time.sleep(.3)
    eis("oprapen geeft minimaal 25 munten", 25 <= munten(s, b.naam) - voor <= 31 and s.score("#sterren", "sys") == 9, munten(s, b.naam) - voor)
    s.c("execute as @e[tag=wt.ster] run scoreboard players set @s wt.leeft 1790")
    time.sleep(1)
    eis("weg na 90 seconden", s.score("#sterren", "sys") == 0)


def uitloggen(s, bots):
    print("Uitloggen, herstarten en bijwerken")
    b = bots[3]
    b.weg()
    time.sleep(.5)
    a = munten(s, b.naam)
    time.sleep(4)
    eis("uitloggen stopt de fabriek", munten(s, b.naam) == a)
    bots[3] = b = Bot(b.naam, s.poort)
    time.sleep(1)
    eis("opnieuw inloggen: geld is er nog, en je mag een toren kiezen", s.score(b.naam, "toren") == 0 and munten(s, b.naam) == a and s.score("#t4", "bezet") == 0)
    kiest(s, b, 4)
    time.sleep(.4)
    eis("toren terug", s.score(b.naam, "toren") == 4)
    for _ in range(40):                      # de band begint leeg, dus het eerste kristal is even onderweg
        if munten(s, b.naam) > a:
            break
        time.sleep(1)
    eis("fabriek loopt weer", munten(s, b.naam) > a, f"{_} s")
    lees = lambda: ([s.score(n, "toren") for n in NAMEN], [s.score(f"#t{t}.f1.m{m}", "lvl") for t in range(1, 9) for m in range(7)], s.score("#t1", "etages"))
    geld = lambda: [(munten(s, n), munten(s, n, "t")) for n in NAMEN]
    voor = lees()
    for b in bots:
        b.weg()
    time.sleep(1.5)
    saldo = geld()
    s.stop()
    s.start()
    time.sleep(2)
    eis("na een herstart heeft iedereen zijn munten nog, en zijn de torens vrij", geld() == saldo and lees()[0] == [0] * 8)
    bots[:] = [Bot(n, s.poort) for n in NAMEN]
    time.sleep(1)
    for t, b in enumerate(bots, 1):
        kiest(s, b, t)
    time.sleep(.5)
    eis("en na het kiezen klopt alles", lees() == voor)
    s.c("scoreboard players set #versie wt.sys 0")
    s.c("reload")
    time.sleep(6)
    eis("na een update van het pack klopt alles", lees() == voor and all(munten(s, n) >= q[0] for n, q in zip(NAMEN, saldo)) and s.score("#versie", "sys") == eco.ALG["versie"])
    eis("borden en knoppen terug", all(NAMEN[t - 1] in s.c(f"data get entity @e[tag=wt.naambord.{t},limit=1] text") for t in range(1, 9))
        and all("passed" in s.c(f"execute if entity @e[type=text_display,tag=wt.k.1.1.{m}]") for m in range(2)))


def vrijgeven(s, bots):
    print("Toren vrijgeven")
    b = bots[7]
    s.c("tp Hanna 0.5 64 19.5")
    b.wacht_op(.5, 19.5)
    geld = munten(s, "Hanna")
    s.c("function wt:admin/geef_toren_vrij {toren:8}")
    time.sleep(1)
    eis("de eigenaar heeft geen toren meer, wel haar munten", s.score("Hanna", "toren") == 0 and munten(s, "Hanna") >= geld, (geld, munten(s, "Hanna"), s.score("Hanna", "toren")))
    s.c("function wt:admin/geef_toren_vrij {toren:8}")
    eis("een lege toren nog eens vrijgeven doet geen kwaad", s.score("#t8", "bezet") == 0 and s.score("#t8", "etages") == 1)
    kiest(s, b, 8)
    time.sleep(.5)
    eis("en mag opnieuw kiezen", s.score("Hanna", "toren") == 8)


def snelheid(s, bots):
    print("Belasting: 8 spelers, alle machines op niveau 5, iedereen binnen")
    for t in range(1, 9):
        for m in range(6):
            s.c(f"scoreboard players set #t{t}.f1.m{m} wt.lvl 5")
        s.c(f"function wt:t{t}/herbouw")
        x, z = pos(t, 0, 0)
        s.c(f"tp {bots[t - 1].naam} {x} 60 {z}")
    time.sleep(28)
    r = s.c("tick query")
    gem = float(re.search(r"Average time per tick: ([\d.]+)", r).group(1))
    eis("gemiddeld ruim onder 50 ms per tik", gem < 50, r.replace("\n", " ")[:260])
    print("       items op de banden:", s.c("execute if entity @e[type=item_display]"))


def main():
    map_, jar, java = sys.argv[1:4]
    deel = sys.argv[5] if len(sys.argv) > 5 else "alles"
    s = Server(map_, jar, java, int(sys.argv[4]) if len(sys.argv) > 4 else 25565, nieuw=True).start()
    try:
        eis("pack doet niets voor de installatie", "no objectives" in s.c("scoreboard objectives list"))
        t = time.time()
        s.installeer()
        eis("installatie klaar", True, f"{time.time() - t:.0f} s")
        bots = [Bot(n, s.poort) for n in NAMEN]
        kiezen(s, bots)
        if deel in ("alles", "kopen"):
            getallen(s)
            verdienen(s, bots)
            zweven(s, bots[0])
        if deel in ("alles", "samen"):
            verzamelen(s, bots)
            sterren(s, bots[4])
            uitloggen(s, bots)
            vrijgeven(s, bots)
        if deel in ("alles", "snelheid"):
            snelheid(s, bots)
        log = (s.map / "uit.log").read_text("utf-8", "replace")
        slecht = [r for r in log.splitlines() if re.search(r"Failed to load|Serialization|Couldn't|ERROR|Exception", r) and not re.search("uthlib|ertificat|ervices|ssl", r)]
        eis("geen fouten in het serverlog", not slecht, slecht[:3])
    finally:
        try:
            s.stop()
        except Exception:
            s.p.kill()
    print(f"\n{sum(UIT)} van {len(UIT)} goed")
    sys.exit(not all(UIT))


if __name__ == "__main__":
    main()
