"""Proef van etage 2 tot en met 8 op een echte server.

Gebruik: python3 tests/proef_etages.py <werkmap> <server.jar> <java> <poort> kopen <toren> <van> <tot>
         python3 tests/proef_etages.py <werkmap> <server.jar> <java> <poort> bijwerken <oud datapack.zip>
         python3 tests/proef_etages.py <werkmap> <server.jar> <java> <poort> snelheid|doorlopen
"""
import re
import shutil
import sys
import time

import proef
from proef import NAMEN, Bot, Server, eco, eis, kiest, munten, munten_f, naar, pak, pos, torens, zet_geld

E = eco.ETAGES


def kies(s, naam, t):
    b = Bot(naam, s.poort)
    time.sleep(.5)
    kiest(s, b, t)
    for _ in range(30):                      # op een drukke computer duurt het soms wat langer
        time.sleep(.1)
        if s.score(naam, "toren") == t:
            break
    time.sleep(.3)
    assert s.score(naam, "toren") == t, (naam, t, s.score(naam, "toren"))
    return b


def zet_etages(s, t, f, niveau=5):
    """Alle etages onder f compleet, f zelf net gekocht."""
    for g in range(1, f):
        for m in range(6):
            s.c(f"scoreboard players set #t{t}.f{g}.m{m} wt.lvl {niveau}")
        s.c(f"scoreboard players set #t{t}.f{g}.m6 wt.lvl 1")
    s.c(f"scoreboard players set #t{t} wt.etages {f}")
    s.c(f"function wt:t{t}/herbouw")
    time.sleep(.5)


def niveaus(s, t):
    """Alles wat er in een toren gekocht is."""
    return s.score(f"#t{t}", "etages"), [[s.score(f"#t{t}.f{f}.m{m}", "lvl") or 0 for m in range(7)] for f in range(1, 9)]


def inkomen(s, naam, tikken=72_000):
    """Munten per seconde over een uur speeltijd, versneld."""
    def nu():
        s.c("tick freeze")
        r = munten(s, naam, "t"), s.score("#tik", "sys")
        s.c("tick unfreeze")
        return r
    a, ta = nu()
    s.c(f"tick sprint {tikken}")
    while s.score("#tik", "sys") < ta + tikken:
        time.sleep(.2)
    b, tb = nu()
    return (b - a) * 20 / (tb - ta)


def zonder_familiars(s, regenboog=True):
    """Een gevonden familiar geeft tot 10% extra; voor het meten van het inkomen moet dat uit. Aanroepen voor het starten."""
    d = s.map / "world" / "datapacks" / "zonder_familiars"
    (d / "data/wt/function/dier").mkdir(parents=True)
    (d / "pack.mcmeta").write_text('{"pack":{"description":"proef","min_format":121,"max_format":121}}')
    (d / "data/wt/function/dier/minuut.mcfunction").write_text("# uit tijdens deze proef\n")
    if not regenboog:                        # anders hangt het bedrag in een korte meting van geluk af
        (d / "data/wt/function/item").mkdir()
        (d / "data/wt/function/item/regenboog.mcfunction").write_text("# uit tijdens deze proef\n")


def kopen(s, t, van, tot):
    b = kies(s, "Anna", t)
    if van > 1:
        zet_etages(s, t, van)
    for f in range(van, tot + 1):
        e, y = E[f - 1], pak.vloer_y(f) + 1
        tik = f"{t}/f{f}"
        x, z = pos(t, 0, 0)
        s.c(f"tp Anna {x} {y} {z}")
        b.wacht_op(x, z)
        if s.score(f"#t{t}.f{f}.m1", "lvl") == 0:                      # te weinig geld, met een groot bedrag
            p = eco.prijs(e["machines"][1], 0)
            zet_geld(s, "Anna", p // 2)
            sinds = time.time()
            naar(s, b, t, *torens.knop_xz(1), y=y)
            eis(f"etage {f}: te weinig geld koopt niets", s.score(f"#t{t}.f{f}.m1", "lvl") == 0 and b.zag("munten nodig", sinds))
            b.loop(pos(t, 1.5, 0))
        zet_geld(s, "Anna", 10**17)
        fout = []
        for m in range(6):
            for n in range(s.score(f"#t{t}.f{f}.m{m}", "lvl"), 5):
                s.c("tick freeze")
                voor, verdiend = munten(s, "Anna"), munten(s, "Anna", "t")
                s.c("tick unfreeze")
                naar(s, b, t, *torens.knop_xz(m), y=y)
                s.c("tick freeze")
                kost = voor - munten(s, "Anna") + munten(s, "Anna", "t") - verdiend
                if s.score(f"#t{t}.f{f}.m{m}", "lvl") != n + 1 or kost != eco.prijs(e["machines"][m], n):
                    fout.append((m, n, kost, eco.prijs(e["machines"][m], n)))
                niv = [s.score(f"#t{t}.f{f}.m{i}", "lvl") or 0 for i in range(6)]
                if munten_f(s, f"#t{t}.f{f}", "v") != eco.waarde(e, niv):
                    fout.append(("waarde", niv, munten_f(s, f"#t{t}.f{f}", "v"), eco.waarde(e, niv)))
                s.c("tick unfreeze")
                b.loop(pos(t, 1.5, 0))
        eis(f"etage {f} {e['naam']}: alle machines en upgrades, prijs en waarde kloppen", not fout, fout or eco.toon(eco.waarde(e, [5] * 6)))
        if f == len(E):
            r = s.c(f"data get entity @e[tag=wt.k.{t}.{f}.6,limit=1] text")
            eis("bovenin staat de Ascensie klaar", eco.S["teksten"]["ascensie"] in r and eco.ASC[1]["naam"] in r)
            continue
        voor, verdiend = munten(s, "Anna"), munten(s, "Anna", "t")
        naar(s, b, t, *pak.OP, y=y)
        time.sleep(.3)
        kost = voor - munten(s, "Anna") + munten(s, "Anna", "t") - verdiend
        eis(f"Zweefsteen naar etage {f + 1} kost {eco.toon(E[f]['prijs'])}", s.score(f"#t{t}", "etages") == f + 1 and abs(kost - E[f]["prijs"]) < E[f]["prijs"] / 1000, eco.toon(kost))
        b.loop(pos(t, 1.5, 0), pos(t, *pak.OP))
        time.sleep(.6)
        eis(f"zweeft naar etage {f + 1}", abs(b.pos[1] - y - 9) < .1, b.pos)
        b.loop(pos(t, 2, 6), pos(t, *pak.NEER))
        time.sleep(.6)
        eis(f"en weer terug naar etage {f}", abs(b.pos[1] - y) < .1, b.pos)
        b.loop(pos(t, 1.5, 0))
    # inkomen: iemand kijkt op de bovenste etage, daarna kijkt niemand
    niv = lambda f: [s.score(f"#t{t}.f{f}.m{m}", "lvl") or 0 for m in range(6)]
    top = s.score(f"#t{t}", "etages")
    w = sum(eco.waarde(E[f - 1], niv(f)) * 20 / E[f - 1]["bron_ticks"][niv(f)[0] - 1] * (1.18 if niv(f)[5] else 1) for f in range(1, top + 1))
    s.c("tp Anna 0.5 64 19.5")
    time.sleep(20)                           # de band leeg laten lopen
    gemeten = inkomen(s, "Anna")
    eis(f"inkomen van {top} etages samen", abs(gemeten / w - 1) < .07, f"{eco.toon(int(gemeten))} per seconde, verwacht {eco.toon(int(w))}")
    b.weg()


def bijwerken(s, oud):
    """Een wereld van het vorige deel krijgt het nieuwe pack: geld, niveaus en torens blijven."""
    b = [kies(s, n, t) for t, n in enumerate(NAMEN[:3], 1)]
    for m in range(6):
        s.c(f"scoreboard players set #t1.f1.m{m} wt.lvl {5 - m % 3}")
    s.c("scoreboard players set #t1.f1.m6 wt.lvl 1")
    s.c("scoreboard players set #t1 wt.etages 2")
    s.c("scoreboard players set #t2.f1.m1 wt.lvl 3")
    for t in (1, 2):
        s.c(f"function wt:t{t}/herbouw")
    zet_geld(s, "Anna", 3 * 10**9 + 7)
    for x in b:
        x.weg()
    time.sleep(.5)
    lees = lambda: [(munten(s, n), munten(s, n, "t")) for n in NAMEN[:3]]
    eerste = lambda t: [s.score(f"#t{t}", "etages")] + [s.score(f"#t{t}.f1.m{m}", "lvl") or 0 for m in range(7)]
    voor, torens_ = lees(), [eerste(t) for t in (1, 2, 3)]
    s.stop()
    s.pak()                                  # het nieuwe pack
    s.start()
    time.sleep(9)
    eis("na de update klopt het geld, en zijn de torens vrij", lees() == voor and [s.score(f"#t{t}", "bezet") for t in (1, 2, 3)] == [0] * 3, voor[0])
    eis("versie is bijgewerkt", s.score("#versie", "sys") == eco.ALG["versie"])
    for n, t in (("Casper", 1), ("Bram", 3)):
        b = kies(s, n, t)
        eis(f"{n} heeft alles weer, op een andere kleur", eerste(t) == torens_[NAMEN.index(n)], eerste(t))
        b.weg()
    time.sleep(1)
    b = kies(s, "Anna", 1)
    eis("en Anna ook", eerste(1) == torens_[0], eerste(1))
    y = pak.vloer_y(2) + 1
    x, z = pos(1, 0, 0)
    s.c(f"tp Anna {x} {y} {z}")
    b.wacht_op(x, z)
    eis("etage 2 heeft nu een bron en een knop", s.score("#t1.f2.m0", "lvl") == 1 and s.score("#t1.f2.m1", "knop") == 1
        and "passed" in s.c("execute if entity @e[type=text_display,tag=wt.k.1.2.1]") and "failed" in s.c("execute if entity @e[type=text_display,tag=wt.k.1.2.9]"))
    naar(s, b, 1, *torens.knop_xz(1), y=y)
    eis("de eerste machine op etage 2 is te koop", s.score("#t1.f2.m1", "lvl") == 1)
    time.sleep(3)
    eis("er liggen producten op de band", "passed" in s.c("execute if entity @e[tag=wt.p1]"))
    b.weg()


def producten(s, t):
    """Alle producten van een toren: (etage, stap op de band, x, z)."""
    s.c("tick freeze")
    uit = []
    for f in range(1, 9):
        for p in range(85):
            r = s.c(f"execute as @e[type=item_display,tag=wt.p{t},scores={{wt.f={f},wt.p={p}}}] run data get entity @s Pos")
            uit += [(f, p, float(x), float(z)) for x, _, z in re.findall(r"\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]", r)]
        if f >= s.score(f"#t{t}", "etages"):
            break
    s.c("tick unfreeze")
    return uit


def op_de_band(t, p):
    """Waar een product op stap p hoort te liggen; het schuift om de stap een heel blok."""
    w = (p + 1) // 2
    return pos(t, *((-7, 7 - w) if w <= 14 else (w - 21, -7) if w <= 28 else (7, w - 35)))


def doorlopen(s):
    print("De banden draaien altijd door, waar je ook bent")
    b = [kies(s, n, t) for n, t in zip(NAMEN, (1, 3, 5, 7))]       # alle vier de draairichtingen
    for t in (1, 3, 5, 7):
        zet_etages(s, t, 3)
        for m in range(6):
            s.c(f"scoreboard players set #t{t}.f3.m{m} wt.lvl 5")
        s.c(f"function wt:t{t}/f3/reken")
    time.sleep(22)
    fout = [(t, q, op_de_band(t, q[1])) for t in (1, 3, 5, 7) for q in producten(s, t) if max(abs(a - b_) for a, b_ in zip(q[2:], op_de_band(t, q[1]))) > .05]
    vol = [sum(q[0] == f for q in producten(s, 1)) for f in (1, 2, 3)]
    eis("elk product ligt precies op zijn plek op de band, in alle vier de draairichtingen", not fout, fout[:3])
    eis("alle drie de banden liggen vol", min(vol) >= 13, vol)
    x, z = pos(1, 0, 0)
    plekken = [("in de kelder", f"{x} 60 {z}"), ("op etage 2", f"{x} {pak.vloer_y(2) + 1} {z}"), ("op het plein", "0.5 64 19.5"), ("ver weg in de hoek", "60.5 64 60.5"), ("in de Toversteeg", "0.5 64 -70.5"),
               ("in de Leegte", "leegte"), ("terug in de kelder", f"{x} 60 {z}"), ("op etage 3", f"{x} {pak.vloer_y(3) + 1} {z}"), ("weer op het plein", "0.5 64 19.5"), ("en weer thuis", f"{x} 60 {z}")]
    s.c("execute as @e[type=item_display,tag=wt.p1,scores={wt.p=..6}] run tag @s add wt.merk")
    merk = lambda: [int(q) for q in re.findall(r"has (\d+) \[", "".join(s.c(f"execute as @e[tag=wt.merk,scores={{wt.f={f}}},limit=1] run scoreboard players get @s wt.p") for f in (1, 2, 3)))]
    eerst, stil, begin, tik = merk(), [], munten(s, "Anna", "t"), s.score("#tik", "sys")
    for naam, waar in plekken:
        s.c("execute in wt:leegte run tp Anna 0.5 81 27.5" if waar == "leegte" else f"execute in minecraft:overworld run tp Anna {waar}")
        for _ in range(3):                   # op elke plek drie keer: komt er geld binnen?
            voor = munten(s, "Anna", "t")
            time.sleep(2)
            if munten(s, "Anna", "t") <= voor:
                stil.append(naam)
        if naam == "op etage 2":
            eis("dezelfde producten liggen er nog en zijn gewoon verder geschoven", len(merk()) == len(eerst) > 0 and all(0 < q - p < 84 for p, q in zip(eerst, merk())), (eerst, merk()))
        nu = [sum(q[0] == f for q in producten(s, 1)) for f in (1, 2, 3)]
        if min(nu) < min(vol) - 1:
            stil.append((naam, nu))
    eis("op tien plekken: de banden blijven vol en er komt steeds geld binnen", not stil, stil)
    a, duur_ = munten(s, "Anna", "t") - begin, (s.score("#tik", "sys") - tik) / 20
    w = sum(eco.waarde(e, [5] * 6) * 20 / e["bron_ticks"][4] for e in E[:3])
    eis("en in totaal precies het goede bedrag", abs(a / duur_ / w - 1) < .04, f"{eco.toon(int(a / duur_))} per seconde, verwacht {eco.toon(int(w))}")
    b[0].weg()
    time.sleep(1.5)
    eis("ga je van de server, dan is ook de band leeg", "failed" in s.c("execute if entity @e[type=item_display,tag=wt.p1]"))
    for q in b[1:]:
        q.weg()


def snelheid(s):
    print("Belasting: 8 spelers in 8 volle torens, alle 64 etages op niveau 5, alle torenstijlen en dubbel geld")
    s.c("function wt:poort/vol")
    b = [kies(s, n, t) for t, n in enumerate(NAMEN, 1)]
    for t in range(1, 9):
        s.c(f"scoreboard players set #t{t} wt.asc {1 + t % 4}")
        s.c(f"scoreboard players set {NAMEN[t - 1]} wt.asc {1 + t % 4}")
        zet_etages(s, t, 8)
        for m in range(6):
            s.c(f"scoreboard players set #t{t}.f8.m{m} wt.lvl 5")
        s.c(f"function wt:t{t}/f8/herstel")
        x, z = pos(t, 0, 0)
        s.c(f"tp {NAMEN[t - 1]} {x} {pak.vloer_y(t) + 1} {z}")         # iedereen op een andere etage
    time.sleep(25)
    for ronde in range(3):
        time.sleep(6)
        r = s.c("tick query")
        gem = float(re.search(r"Average time per tick: ([\d.]+)", r).group(1))
        eis("gemiddeld ruim onder 50 ms per tik", gem < 25, r.replace("\n", " ")[:260])
    print("       voorwerpen:", s.c("execute if entity @e[type=item_display,tag=!wt.draai]"), " alles samen:", s.c("execute if entity @e"))
    t = time.time()
    s.c("function wt:admin/herstel")
    time.sleep(4)
    eis("alle torens herstellen zonder vastlopen", "ms" in s.c("tick query"), s.c("tick query").replace("\n", " ")[70:260])
    time.sleep(6)
    s.c("function wt:admin/ascensie {toren:1}")
    time.sleep(4)
    r = s.c("tick query")
    eis("een Ascensie midden in de drukte geeft hoogstens een korte hapering", float(re.search(r"P99: ([\d.]+)", r).group(1)) < 1000 and s.score("#t1", "etages") == 1, r.replace("\n", " ")[70:260])
    for x in b:
        x.weg()


def main():
    map_, jar, java, poort, deel = *sys.argv[1:4], int(sys.argv[4]), sys.argv[5]
    s = Server(map_, jar, java, poort, nieuw=True)
    if deel == "bijwerken":
        shutil.copy(sys.argv[6], s.map / "world" / "datapacks" / "Wizard_Tower_datapack.zip")
    if deel in ("kopen", "doorlopen"):
        zonder_familiars(s, deel == "kopen")
    s.start()
    try:
        s.installeer()
        if deel == "kopen":
            kopen(s, *map(int, sys.argv[6:9]))
        elif deel == "bijwerken":
            bijwerken(s, sys.argv[6])
        elif deel == "doorlopen":
            doorlopen(s)
        else:
            snelheid(s)
        log = (s.map / "uit.log").read_text("utf-8", "replace")
        slecht = [r for r in log.splitlines() if re.search(r"Failed to load|Serialization|Couldn't|ERROR|Exception", r) and not re.search("uthlib|ertificat|ervices|ssl", r)]
        eis("geen fouten in het serverlog", not slecht, slecht[:3])
    finally:
        try:
            s.stop()
        except Exception:
            s.p.kill()
    print(f"\n{sum(proef.UIT)} van {len(proef.UIT)} goed")
    sys.exit(not all(proef.UIT))


if __name__ == "__main__":
    main()
