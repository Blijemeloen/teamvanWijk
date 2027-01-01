"""Proef van deel 3: Ascensie met de vier torenstijlen en de Grote Poort, op een echte server.

Gebruik: python3 tests/proef_ascensie.py <werkmap> <server.jar> <java> <poort> ascensie <toren>
         python3 tests/proef_ascensie.py <werkmap> <server.jar> <java> <poort> poort
         python3 tests/proef_ascensie.py <werkmap> <server.jar> <java> <poort> bijwerken <oud datapack.zip>
"""
import json
import math
import re
import shutil
import sys
import time

import proef                                 # zet ook het pad naar de generator goed
import plein
import poort as gp
from proef import Bot, Server, eco, eis, munten, munten_f, naar, pak, pos, torens, zet_geld
from proef_etages import E, kies, niveaus, zet_etages

LAATST = len(eco.ASC) - 1


def telt(s, t, blok):
    """Hoeveel blokken van deze soort staan er in en om de toren? Telt met een kopie hoog in de lucht."""
    tx, tz, _ = plein.TORENS[t - 1]
    n = 0
    s.c("tick freeze")
    for y in range(64, 176, 32):
        s.c("scoreboard players set #telt wt.tmp 0")
        s.c(f"execute store result score #telt wt.tmp run clone {tx - 12} {y} {tz - 12} {tx + 12} {y + 31} {tz + 12} {tx - 12} 240 {tz - 12} strict filtered {blok}")
        n += s.score("#telt", "tmp") or 0
        s.c(f"fill {tx - 12} 240 {tz - 12} {tx + 12} 271 {tz + 12} air strict")
    s.c("tick unfreeze")
    return n


def zwevend(s, t, vanaf=1):
    """Hoeveel zwevende blokken (machinedelen en kisten) horen er bij deze toren, vanaf deze etage?"""
    tx, tz, _ = plein.TORENS[t - 1]
    y = pak.vloer_y(vanaf) + (2 if vanaf > 1 else 0)
    r = s.c(f"execute if entity @e[type=block_display,x={tx - 12},y={y},z={tz - 12},dx=24,dy={200 - y},dz=24]")
    return int(r.split("Count: ")[1]) if "Count: " in r else 0


def rekenhulp(s, t):
    """Los testpakket dat alle prijzen en waarden in alle rondes in een keer naloopt."""
    map_ = s.map / "world" / "datapacks" / "proefhulp"
    (map_ / "data/proef/function").mkdir(parents=True, exist_ok=True)
    (map_ / "pack.mcmeta").write_text('{"pack":{"description":"proef","min_format":121,"max_format":121}}')
    O = "scoreboard players"
    klopt = lambda wie, o, n, wat: f"execute unless score {wie} wt.{o} matches {n} run data modify storage proef:p fout append value {json.dumps(wat)}"
    for a in range(LAATST + 1):
        r = [f"{O} set #t{t} wt.asc {a}"]
        for f, e in enumerate(E, 1):
            for m, n in [(m, n) for m in range(6) for n in range(0 if m else 1, 5)] + ([(6, 0)] if f < 8 else []):
                p = eco.prijs(e["machines"][m], n, a) if m < 6 else eco.prijs_etage(f + 1, a)
                wat = f"prijs a{a} f{f} m{m} n{n}"
                r += [f"{O} set #asc wt.tmp {a}", f"{O} set #lvl wt.tmp {n}", f"function wt:prijs/f{f}_m{m}", klopt("#ph", "tmp", p // 10**9, wat), klopt("#pl", "tmp", p % 10**9, wat)]
            for niv in ([1, 1, 0, 0, 0, 0], [2, 4, 3, 2, 0, 0], [5, 5, 5, 5, 5, 5]):
                w = eco.waarde(e, niv, a)
                r += [f"{O} set #t{t}.f{f}.m{m} wt.lvl {niv[m]}" for m in range(6)] + [f"function wt:t{t}/f{f}/reken"]
                r += [klopt(f"#t{t}.f{f}", o, g, f"waarde a{a} f{f} {niv}") for o, g in (("vh", w // 10**9), ("vl", w % 10**9), ("rh", 10 * w // 10**9), ("rl", 10 * w % 10**9))]
        r += [f"data modify storage proef:p klaar append value {a}"]
        (map_ / f"data/proef/function/reken{a}.mcfunction").write_text("\n".join(r) + "\n")


def naar_knop(s, b, t):
    naar(s, b, t, *pak.OP, y=pak.vloer_y(8) + 1)


def ervan(b, t):
    b.loop(pos(t, 1.5, 0))
    time.sleep(.2)


def vol(s, t, asc_ok=True):
    zet_etages(s, t, 8)
    for m in range(6):
        s.c(f"scoreboard players set #t{t}.f8.m{m} wt.lvl 5")
    s.c(f"function wt:t{t}/f8/herstel")


def ascensie(s, t):
    print(f"Ascensie in toren {t}")
    b = kies(s, "Anna", t)
    gast = Bot("Bram", s.poort)
    y = pak.vloer_y(8) + 1
    zet_etages(s, t, 8)
    for m in range(6):
        s.c(f"scoreboard players set #t{t}.f8.m{m} wt.lvl 5")
    s.c(f"scoreboard players set #t{t}.f8.m3 wt.lvl 4")
    s.c(f"function wt:t{t}/f8/herstel")
    tekst = lambda: s.c(f"data get entity @e[tag=wt.k.{t}.8.6,limit=1] text")
    eis("knop is nog niet klaar als er een upgrade mist", "niveau 5" in tekst())
    zet_geld(s, "Anna", 10**17)
    sinds = time.time()
    naar_knop(s, b, t)
    eis("en doet dan ook niets", b.zag("Koop eerst alles", sinds) and not s.score("Anna", "zeker"))
    ervan(b, t)
    naar(s, b, t, *torens.knop_xz(3), y=y)   # de laatste upgrade echt kopen
    time.sleep(.3)
    eis("na de laatste upgrade staat de Ascensie klaar", "Vuur" in tekst() and "x2,5" in tekst())
    ervan(b, t)
    naar_knop(s, b, t)
    time.sleep(1)
    eis("een keer opstappen (en blijven staan) doet nog niets", s.score("Anna", "asc") in (None, 0) and s.score(f"#t{t}", "etages") == 8)
    ervan(b, t)
    time.sleep(10.5)
    naar_knop(s, b, t)
    eis("te laat de tweede keer: weer alleen een vraag", s.score("Anna", "asc") in (None, 0))
    for a in range(1, LAATST + 1):
        if a > 1:
            vol(s, t)
            naar_knop(s, b, t)
        zet_geld(s, "Anna", 123 * 10**9)
        verdiend = munten(s, "Anna", "t")
        x, z = pos(t, 3, 0)
        s.c(f"tp Bram {x} {pak.vloer_y(5) + 1} {z}")
        ervan(b, t)
        naar(s, b, t, *pak.OP, y=y)
        time.sleep(.4)
        naam, bonus = eco.ASC[a]["naam"], eco.bonus(a)
        m = munten(s, "Anna")
        eis(f"Ascensie {a} ({naam}): geld, machines en etages beginnen opnieuw",
            s.score("Anna", "asc") == a and eco.ALG["startmunten"] <= m < 100 and s.score(f"#t{t}", "etages") == 1
            and [s.score(f"#t{t}.f{f}.m{q}", "lvl") or 0 for f in range(1, 9) for q in range(7)] == [1 if q == 0 else 0 for f in range(1, 9) for q in range(7)], m)
        eis("  geen zwevende kisten of machinedelen achtergebleven", zwevend(s, t, 2) == 0, zwevend(s, t, 2))
        eis("  ranglijst blijft staan", munten(s, "Anna", "t") >= verdiend)
        bx, bz = pos(t, 0, 20)
        eis("  speler en bezoeker staan voor de toren", all(math.hypot(q.pos[0] - bx, q.pos[2] - bz) < 3 and q.pos[1] >= 63.5 for q in (b, gast)), (b.pos, gast.pos))
        kern = {1: "red_nether_bricks", 2: "packed_ice", 3: "moss_block", 4: "obsidian"}
        hier = {q: telt(s, t, blok) for q, blok in kern.items()}
        hier[4] -= 7 if a < 4 else 0         # de kristalbron zelf heeft 7 blokken obsidiaan
        oud = sum(telt(s, t, q) for q in ("stone_bricks", "deepslate_bricks") + (() if a == 1 else ("lava", "fire", "netherrack")))
        eis(f"  toren staat in de stijl {naam}, niets over van gewone steen of de vorige stijl", hier[a] > 400 and sum(hier.values()) == hier[a] and oud == 0, (hier, oud))
        kl = eco.S["torens"][t - 1]
        eis("  dak, ramen en vlaggen houden hun eigen kleur", telt(s, t, f"{kl['blok']}_concrete") > 600 and telt(s, t, f"{kl['accent']}_stained_glass") >= 20)
        eis(f"  een kristal is x{eco.toon_factor(bonus)} waard", munten_f(s, f"#t{t}.f1", "v") == eco.waarde(E[0], [1, 0, 0, 0, 0, 0], a), munten_f(s, f"#t{t}.f1", "v"))
        prijs = eco.prijs(E[0]["machines"][1], 0, a)
        zet_geld(s, "Anna", 10**6)
        voor = munten(s, "Anna"), munten(s, "Anna", "t")
        naar(s, b, t, *torens.knop_xz(1))
        s.c("tick freeze")
        kost = voor[0] - munten(s, "Anna") + munten(s, "Anna", "t") - voor[1]
        s.c("tick unfreeze")
        eis(f"  eerste machine kost {eco.toon(prijs)} en dat staat op de knop", kost == prijs and s.score(f"#t{t}.f1.m1", "lvl") == 1, kost)
        ervan(b, t)
    vol(s, t)
    n = zwevend(s, t)
    s.c(f"function wt:t{t}/herbouw")
    time.sleep(.3)
    eis("opnieuw opbouwen laat niets dubbel achter", zwevend(s, t) == n > 8, (n, zwevend(s, t)))
    eis("na vier keer is er geen Ascensie meer", "helemaal af" in tekst())
    naar_knop(s, b, t)
    ervan(b, t)
    naar_knop(s, b, t)
    eis("en de knop doet niets meer", s.score("Anna", "asc") == LAATST and s.score(f"#t{t}", "etages") == 8)
    for a in range(LAATST + 1):              # per ronde apart: een aanroep mag hoogstens 65.536 commando's doen
        s.c(f"function proef:reken{a}")
    r = s.c("data get storage proef:p")
    eis("alle prijzen en waarden kloppen in alle vijf rondes", "[0, 1, 2, 3, 4]" in r and "fout" not in r, r[:300])
    # een admin geeft de toren vrij: de Ascensies blijven van de speler
    s.c(f"scoreboard players set #t{t} wt.asc {LAATST}")
    gekocht, waarde = niveaus(s, t), munten_f(s, f"#t{t}.f1", "v")
    s.c(f"function wt:admin/geef_toren_vrij {{toren:{t}}}")
    time.sleep(.6)
    eis("vrijgegeven toren is weer een gewone toren", s.score(f"#t{t}", "asc") == 0 and telt(s, t, "obsidian") == 0 and telt(s, t, "deepslate_bricks") > 200 and s.score("Anna", "asc") == LAATST)
    u = t % 8 + 1
    x, z = pos(u, 0, 16)
    s.c(f"tp Anna {x} 64 {z}")
    b.wacht_op(x, z)
    b.loop(pos(u, 0, 13))
    time.sleep(.5)
    eis("in de nieuwe toren houdt de speler stijl, bonus en alle machines", s.score(f"#t{u}", "asc") == LAATST and telt(s, u, "obsidian") > 100 and niveaus(s, u) == gekocht and munten_f(s, f"#t{u}.f1", "v") == waarde)
    b.weg(), gast.weg()


def naar_poort(s, b, x, z):
    s.c(f"tp {b.naam} {x + .5} 64 {z + (2.5 if z > 0 else -1.5)}")
    b.wacht_op(x + .5, z + (2.5 if z > 0 else -1.5))
    b.loop((x + .5, z + .5))
    time.sleep(.3)


def af(b, z):
    b.loop((b.pos[0], b.pos[2] + (2 if z > 0 else -2)))
    time.sleep(.2)


def poort(s):
    print("De Grote Poort")
    a, b = kies(s, "Anna", 1), kies(s, "Bram", 2)
    for t in (1, 2):
        s.c(f"scoreboard players set #t{t}.f1 wt.timer 2000000000")       # geen inkomen tussendoor
    s.c("kill @e[type=item_display]")
    inhoud = lambda: munten_f(s, "#poort", "v")
    doel = lambda: munten_f(s, "#poort_doel", "v")
    D = eco.poortdoelen()
    eis("eerste doel klopt", doel() == D[0], eco.toon(doel()))
    for (x, z, deel), geld in zip(gp.KNOPPEN, (1_000_000_007, 2_345_678_901, 9_999_999, 35)):
        wie = a if z > 0 else b
        zet_geld(s, wie.naam, geld)
        voor = inhoud()
        naar_poort(s, wie, x, z)
        eis(f"knop {100 // deel}% geeft precies {100 // deel}%", munten(s, wie.naam) == geld - geld // deel and inhoud() == voor + geld // deel, (geld, munten(s, wie.naam), inhoud() - voor))
        af(wie, z)
    zet_geld(s, "Anna", 1)
    voor, sinds = inhoud(), time.time()
    naar_poort(s, a, -3, 9)
    eis("te weinig om te geven: melding", inhoud() == voor and a.zag("te weinig munten", sinds))
    af(a, 9)
    zet_geld(s, "Anna", 10**15)
    naar_poort(s, a, 3, 9)
    eis("nooit meer dan er nog in past, de rest houd je", munten(s, "Anna") == 10**15 - (D[0] - voor), munten(s, "Anna"))
    eis("vol: 60 minuten dubbel geld, poort deel 1, hoger doel", s.score("#poort_vol", "sys") == 1 and 71_000 < s.score("#dubbel", "sys") <= 72_000 and doel() == D[1] and inhoud() == 0, s.score("#dubbel", "sys"))
    time.sleep(1)
    eis("blijven staan geeft niet nog een keer", inhoud() == 0)
    af(a, 9)
    eis("een stuk van de poort is hersteld", all("passed" in s.c(f"execute if block {x} {y} {z} {blok}") for (x, y, z), blok in list(gp.delen()[0].b.items())[::7]))
    # dubbel geld telt voor iedereen
    for wie, t in (("Anna", 1), ("Bram", 2)):
        zet_geld(s, wie, 0)
    for t in (1, 2):
        s.c(f"scoreboard players set #t{t}.f1 wt.timer 1")
    time.sleep(20)                           # eerst de banden vol laten lopen
    s.c("tick freeze")
    v = [munten(s, w) for w in ("Anna", "Bram")]
    n = s.score("#tik", "sys")
    s.c("tick unfreeze")
    time.sleep(8)
    s.c("tick freeze")
    w = [munten(s, q) for q in ("Anna", "Bram")]
    aantal = (s.score("#tik", "sys") - n) / E[0]["bron_ticks"][0]
    s.c("tick unfreeze")
    eis("iedereen verdient twee keer zoveel", all(abs((w[i] - v[i]) / 4 - aantal) <= 1.1 for i in (0, 1)), (w, v, round(aantal, 1)))
    eis("de balk onderin laat het dubbele zien", any(b"nu 2x" in q for _, q in a.balk[-12:]))
    # herstart van de server: stand blijft
    zet_geld(s, "Anna", 10**10)
    naar_poort(s, a, -3, 9)
    af(a, 9)
    lees = lambda: (inhoud(), doel(), s.score("#poort_vol", "sys"))
    voor = lees(), s.score("#dubbel", "sys")
    a.weg(), b.weg()
    time.sleep(1)
    s.stop()
    s.start()
    time.sleep(3)
    eis("na een herstart staan spaargeld, doel en tijd er nog", lees() == voor[0] and voor[1] - 400 < s.score("#dubbel", "sys") <= voor[1], (lees(), s.score("#dubbel", "sys")))
    a = kies(s, "Anna", 1)
    rest = s.score("#dubbel", "sys")
    s.c(f"tick sprint {rest + 40}")
    for _ in range(900):                     # een uur speeltijd versneld; op een drukke computer duurt dat even
        if s.score("#dubbel", "sys") == 0:
            break
        time.sleep(.2)
    time.sleep(.5)
    eis("na een uur is het dubbele geld op", s.score("#dubbel", "sys") == 0 and "dubbel" not in s.c("data get storage wt:sys"))
    for i in range(2, gp.DELEN + 1):
        s.c("function wt:poort/vol")
    eis("na acht keer is de poort helemaal heel", s.score("#poort_vol", "sys") == 8 and doel() == D[min(8, len(D) - 1)] and "passed" in s.c(f"execute if block 0 {gp.MIDDEN + 11} 0 amethyst_cluster"))
    for i in range(4):
        s.c("function wt:poort/vol")
    eis("daarna blijft het hoogste doel staan", doel() == D[-1], eco.toon(doel()))
    s.c("scoreboard players set Anna wt.mh 2000000000")
    s.c("scoreboard players set Anna wt.th 2000000000")
    s.c("scoreboard players set #t1.f1 wt.timer 1")
    time.sleep(5)
    eis("op het maximum loopt geld niet over", s.score("Anna", "mh") == 2_000_000_000 and s.score("Anna", "th") == 2_000_000_000)
    a.weg()


def bijwerken(s, oud):
    print("Een wereld van deel 2 bijwerken")
    b = kies(s, "Anna", 1)
    zet_etages(s, 1, 8, 5)
    for m in range(6):
        s.c(f"scoreboard players set #t1.f8.m{m} wt.lvl 5")
    zet_geld(s, "Anna", 3 * 10**15 + 7)
    b.weg()
    time.sleep(.5)
    lees = lambda: (munten(s, "Anna"), munten(s, "Anna", "t"))
    voor, toren = lees(), niveaus(s, 1)
    r = s.c("execute if entity @e[type=block_display,tag=]")
    los = int(r.split("Count: ")[1]) if "Count: " in r else 0
    s.stop()
    s.pak()
    s.start()
    time.sleep(9)
    eis("losse kisten uit deel 2 zijn opgeruimd", los > 0 and "passed" not in s.c("execute if entity @e[type=block_display,tag=]"), los)
    b = kies(s, "Anna", 1)
    eis("geld, niveaus en etages blijven", lees()[0] >= voor[0] and lees()[1] >= voor[1] and niveaus(s, 1) == toren, voor)
    eis("de poort staat klaar", munten_f(s, "#poort_doel", "v") == eco.poortdoelen()[0] and "passed" in s.c("execute if block 3 64 9 light_weighted_pressure_plate"))
    eis("de Ascensie-knop staat klaar", "Vuur" in s.c("data get entity @e[tag=wt.k.1.8.6,limit=1] text"))
    for _ in range(2):
        naar_knop(s, b, 1)
        ervan(b, 1)
    time.sleep(.5)
    eis("en werkt", s.score("Anna", "asc") == 1 and s.score("#t1", "asc") == 1 and s.score("#t1", "etages") == 1)
    b.weg()


def main():
    map_, jar, java, poortnr, deel = *sys.argv[1:4], int(sys.argv[4]), sys.argv[5]
    s = Server(map_, jar, java, poortnr, nieuw=True)
    if deel == "ascensie":
        rekenhulp(s, int(sys.argv[6]))
    if deel == "bijwerken":
        shutil.copy(sys.argv[6], s.map / "world" / "datapacks" / "Wizard_Tower_datapack.zip")
    s.start()
    try:
        s.installeer()
        {"ascensie": lambda: ascensie(s, int(sys.argv[6])), "poort": lambda: poort(s), "bijwerken": lambda: bijwerken(s, sys.argv[6])}[deel]()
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
