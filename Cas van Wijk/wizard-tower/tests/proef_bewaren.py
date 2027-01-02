"""Proef: wie weggaat neemt zijn toren mee, wie terugkomt kiest een vrije toren en vindt daar alles terug.

Gebruik: python3 tests/proef_bewaren.py <werkmap> <server.jar> <java> <poort> wisselen|druk|namen
         python3 tests/proef_bewaren.py <werkmap> <server.jar> <java> <poort> bijwerken <datapack van versie 6.zip>
"""
import random
import re
import shutil
import sys
import time

import proef
from proef import NAMEN, Bot, Server, eco, eis, munten, munten_f, naar, pak, plein, pos, torens, zet_geld
from proef_einde import poort_in, proef_log, wacht
from proef_etages import kies

HOOG, TOT = 130, 176                          # afdrukken van een toren komen zoveel blokken hoger te staan


def tel(s, tag):
    r = s.c(f"execute if entity @e[tag={tag}]")
    return int(re.search(r"ount: (\d+)", r).group(1)) if "passed" in r else 0


def vak(t):
    x, z, _ = plein.TORENS[t - 1]
    return [(f"{x - 11} {y} {z - 11} {x + 11} {min(y + 29, TOT)} {z + 11}", x - 11, y, z - 11) for y in range(56, TOT + 1, 30)]


def afdruk(s, t, boven):
    """Bewaar hoe toren t er nu uitziet, hoog in de lucht boven toren `boven`."""
    bx, bz, _ = plein.TORENS[boven - 1]
    return ["error" in (r := s.c(f"clone {v} {bx - 11} {y + HOOG} {bz - 11}").lower()) or "cloned" not in r for v, _, y, _ in vak(t)].count(True) == 0


def zelfde(s, t, boven, mag=0):
    """Blok voor blok gelijk. In een afdruk vallen een paar hangplanten en lampjes weg en kaarsjes wisselen; daarvoor is `mag`."""
    bx, bz, _ = plein.TORENS[boven - 1]
    goed = all("passed" in s.c(f"execute if blocks {v} {bx - 11} {y + HOOG} {bz - 11} all") for v, _, y, _ in vak(t))
    if not goed:
        x, z = plein.TORENS[t - 1][0] - 11, plein.TORENS[t - 1][1] - 11
        anders = [(i, y, k) for y in range(56, TOT + 1) if "passed" not in s.c(f"execute if blocks {x} {y} {z} {x + 22} {y} {z + 22} {bx - 11} {y + HOOG} {bz - 11} all")
                  for i in range(23) for k in range(23) if "passed" not in s.c(f"execute if blocks {x + i} {y} {z + k} {x + i} {y} {z + k} {bx - 11 + i} {y + HOOG} {bz - 11 + k} all")]
        print("       andere blokken (x, y, z):", len(anders), [(x + i, y, z + k) for i, y, k in anders[:8]], flush=True)
        goed = len(anders) <= mag
    return goed


def zet_toren(s, naam, t, hoog, zaad, asc=0):
    """Een toren met willekeurige niveaus; alles wat je normaal gesproken bij elkaar speelt."""
    r = random.Random(zaad)
    for f in range(1, hoog + 1):
        for m in range(6):
            s.c(f"scoreboard players set #t{t}.f{f}.m{m} wt.lvl {max(r.randint(0, 5), m == 0)}")
        s.c(f"scoreboard players set #t{t}.f{f}.m6 wt.lvl {int(f < hoog)}")
    s.c(f"scoreboard players set #t{t} wt.etages {hoog}")
    for wie in (naam, f"#t{t}"):
        s.c(f"scoreboard players set {wie} wt.asc {asc}")
    s.c(f"function wt:t{t}/herbouw")


def niveaus(s, t):
    return [[s.score(f"#t{t}.f{f}.m{m}", "lvl") or 0 for m in range(7)] for f in range(1, 9)]


def toren(s, t):
    """Alles wat bij een toren hoort, los van de kleur."""
    hoog = s.score(f"#t{t}", "etages")
    return (hoog, niveaus(s, t), [s.score(f"#t{t}", o) or 0 for o in ("asc", "vlag", "licht", "deel", "tuin", "gevel", "lucht")],
            [(munten_f(s, f"#t{t}.f{f}", "v"), s.score(f"#t{t}.f{f}", "per")) for f in range(1, hoog + 1)])


def leeg(s, t):
    nu = (s.score(f"#t{t}", "bezet") or 0, s.score(f"#t{t}", "etages"), sum(map(sum, niveaus(s, t))), tel(s, f"wt.p{t}"), tel(s, f"wt.d{t}"), tel(s, f"wt.v{t}"), s.score(f"wt-toren-{t}", "top"),
            "has the following" in s.c(f"data get storage wt:sys torens.t{t}"))
    if nu != (0, 1, 8, 0, 0, 0, None, False):          # elke etage begint met een bron op niveau 1
        print("       niet leeg:", t, nu, flush=True)
    return nu == (0, 1, 8, 0, 0, 0, None, False)


def stop_fabriek(s, t):
    for f in range(1, 9):
        s.c(f"scoreboard players set #t{t}.f{f} wt.timer 2000000000")
    s.c(f"kill @e[type=item_display,tag=wt.p{t}]")


def wisselen(s):
    print("Weggaan en op een andere kleur terugkomen")
    bram = kies(s, "Bram", 1)
    eis("lege toren 3 vastgelegd", afdruk(s, 3, 3))
    kaal = tel(s, "wt.t3")
    anna = kies(s, "Anna", 3)
    zet_toren(s, "Anna", 3, 5, 1, asc=2)
    for o, w in (("vlag", 2), ("licht", 17), ("tuin", 22), ("gevel", 30), ("lucht", 39), ("sier", 2**21), ("dier", 3), ("dieren", 7), ("dbonus", 1), ("stok", 2)):
        s.c(f"scoreboard players set Anna wt.{o} {w}")
    s.c("execute as Anna run function wt:speler/versier")
    time.sleep(1.5)
    stop_fabriek(s, 3)
    zet_geld(s, "Anna", 7 * 10**12 + 123_456_789)
    time.sleep(.6)
    voor, geld, tot = toren(s, 3), munten(s, "Anna"), munten(s, "Anna", "t")
    eis("er staat een toren van vijf etages met vlaggen en een familiar", voor[0] == 5 and tel(s, "wt.v3") > 0 and tel(s, "wt.d3") > 0 and True)
    s.c("tp Bram 0.5 64 19.5")
    eis("en met Anna erin vastgelegd", afdruk(s, 3, 4))
    vol = tel(s, "wt.t3")
    x, z = pos(3, 2, 2)
    s.c(f"tp Bram {x} {pak.vloer_y(4) + 1} {z}")           # Bram kijkt rond op haar vierde etage
    bram.wacht_op(x, z)
    sinds = time.time()
    anna.weg()
    weg = wacht(lambda: s.score("#t3", "bezet") == 0, 5)
    eis("als Anna weggaat is haar toren binnen een paar tellen weg", weg and time.time() - sinds < 2, f"{time.time() - sinds:.1f} s")
    time.sleep(1)
    eis("alles is leeg: machines, producten, familiar, vlaggen en haar regel op de ranglijst", leeg(s, 3))
    eis("elk blok staat weer zoals bij een toren die nog nooit gekozen was", zelfde(s, 3, 3))
    eis("en er blijven geen losse knoppen of borden achter", tel(s, "wt.t3") == kaal, (kaal, tel(s, "wt.t3")))
    eis("wie binnen was staat veilig buiten", abs(bram.pos[1] - 64) < 1.1 and max(abs(a - b) for a, b in zip((bram.pos[0], bram.pos[2]), pos(3, 0, 20))) < 2, bram.pos)
    eis("de bewaarde munten staan er nog", munten(s, "Anna") == geld)
    casper = kies(s, "Casper", 3)
    eis("een ander kan die toren kiezen en begint gewoon bij het begin", s.score("#t3", "etages") == 1 and niveaus(s, 3)[0] == [1] + [0] * 6 and munten(s, "Casper") < 100 and s.score("#t3", "asc") == 0)
    sinds = time.time()
    anna = Bot("Anna", s.poort)
    time.sleep(1)
    eis("Anna komt terug: geen toren, wel uitleg, en ze staat op het plein", s.score("Anna", "toren") == 0 and anna.zag("Alles wat je had komt mee", sinds) and abs(anna.pos[0] - .5) < 1 and abs(anna.pos[2] - 19.5) < 1, anna.pos)
    eis("en heeft nog evenveel munten", (munten(s, "Anna"), munten(s, "Anna", "t")) == (geld, tot))
    anna.weg()
    time.sleep(.6)
    sinds = time.time()
    anna = kies(s, "Anna", 6)
    stop_fabriek(s, 6)
    time.sleep(1.5)
    na = toren(s, 6)
    eis("op een andere kleur staat alles er weer: etages, niveaus, Ascension, versiering en inkomen", na == voor, "" if na == voor else (voor, na))
    eis("evenveel knoppen, borden en machines als eerst", abs(tel(s, "wt.t6") - vol) <= 1, (vol, tel(s, "wt.t6")))
    eis("ook de familiar, de vlaggen en de toverstaf", tel(s, "wt.d6") > 0 and tel(s, "wt.v6") > 0 and s.score("Anna", "stok") == 2 and s.score("Anna", "sier") == 2**21)
    eis("met de naam op het bord en op de ranglijst", "Anna" in s.c("data get entity @e[tag=wt.naambord.6,limit=1] text") and wacht(lambda: s.score("wt-toren-6", "top") is not None, 4))
    eis("met een bericht, en geen munten erbij of eraf", anna.zag("alles wat je had staat er weer", sinds) and 0 <= munten(s, "Anna") - geld <= 2 * sum(v for v, _ in voor[3]), munten(s, "Anna") - geld)
    eis("aan de toren van Casper is niets veranderd", s.score("Casper", "toren") == 3 and niveaus(s, 3)[0] == [1] + [0] * 6)

    print("Verder spelen en nog een keer wisselen")
    zet_geld(s, "Anna", 9 * 10**17)
    s.c("scoreboard players set #t6.f5.m0 wt.lvl 1"), s.c("scoreboard players set #t6.f5.m1 wt.lvl 0"), s.c("function wt:t6/f5/herstel")
    naar(s, anna, 6, *torens.knop_xz(1), y=pak.vloer_y(5) + 1)
    time.sleep(.5)
    eis("kopen op de nieuwe plek werkt", s.score("#t6.f5.m1", "lvl") == 1 and munten(s, "Anna") < 9 * 10**17)
    s.c("scoreboard players set #t6.f5 wt.timer 1")
    n = munten(s, "Anna")
    eis("en de fabriek loopt", wacht(lambda: munten(s, "Anna") > n, 40))
    na, geld = toren(s, 6), munten(s, "Anna")
    anna.weg(), casper.weg()
    time.sleep(1.5)
    eis("twee tegelijk weg: allebei de torens leeg", leeg(s, 3) and leeg(s, 6) and zelfde(s, 3, 3))
    tik, geld = s.score("#tik", "sys"), munten(s, "Anna")
    time.sleep(4)
    eis("wie weg is verdient niets", munten(s, "Anna") == geld and s.score("#tik", "sys") > tik)
    anna = kies(s, "Anna", 3)
    time.sleep(1)
    eis("terug op de eerste plek, met wat er intussen gekocht is", toren(s, 3) == na)
    s.c("scoreboard players add @a wt.op 0")
    zet_toren(s, "Anna", 3, 5, 1, asc=2)
    time.sleep(1.5)
    eis("en het gebouw is blok voor blok weer zoals in het begin", zelfde(s, 3, 4, mag=12))

    print("Weggaan op rare momenten")
    for _ in range(4):
        s.c("function wt:admin/ascensie {toren:3}")
    time.sleep(1)
    zet_toren(s, "Anna", 3, 3, 9, asc=4)
    voor = toren(s, 3)
    poort_in(s, anna)
    anna.weg()
    time.sleep(1)
    sinds = time.time()
    anna = Bot("Anna", s.poort)
    time.sleep(1)
    eis("weggegaan in de Leegte: je komt terug op het plein om te kiezen", "overworld" in s.c("data get entity Anna Dimension") and anna.zag("Kies een vrije toren", sinds), anna.pos)
    anna.weg()
    anna = kies(s, "Anna", 8)
    eis("met de toren zoals hij was", toren(s, 8)[:3] == voor[:3])
    s.c("execute as Anna run function wt:intro/begin")
    time.sleep(1.5)
    anna.weg()
    time.sleep(1)
    anna = kies(s, "Anna", 5)
    eis("weggegaan tijdens de intro: geen kijkersstand meer en alles is er", "Spectator" not in s.c("data get entity Anna playerGameType") and "0" in s.c("data get entity Anna playerGameType").split(":")[-1].replace("2", "0") and toren(s, 5)[:3] == voor[:3])
    s.c("function wt:admin/geef_toren_vrij {toren:5}")
    time.sleep(.6)
    eis("een beheerder geeft haar toren vrij terwijl ze er is, ook als ze nog op de knop staat", s.score("Anna", "toren") == 0 and leeg(s, 5))
    anna.weg()
    anna = kies(s, "Anna", 2)
    eis("ook dan raakt ze niets kwijt", toren(s, 2)[:3] == voor[:3])
    for _ in range(3):                       # heel snel eruit en erin
        anna.weg()
        anna = Bot("Anna", s.poort)
    time.sleep(1.2)
    t = s.score("Anna", "toren")
    if not t:
        anna.weg()
        anna = kies(s, "Anna", 2)
    eis("heel snel eruit en erin: niets kwijt", toren(s, 2)[:3] == voor[:3], t)
    anna.weg(), bram.weg()


def druk(s):
    print("Acht volle torens tegelijk weg en terug")
    bots = [kies(s, n, t) for t, n in enumerate(NAMEN, 1)]
    for t, n in enumerate(NAMEN, 1):
        zet_toren(s, n, t, 8, t, asc=t % 5)
        zet_geld(s, n, 10**15 + t)
    gast = Bot("Gast", s.poort)
    time.sleep(8)
    eis("de bezoeker ziet dat alles bezet is", gast.zag("Alle torens zijn bezet", 0))
    for t in range(1, 9):
        stop_fabriek(s, t)
    voor = {n: toren(s, t) for t, n in enumerate(NAMEN, 1)}
    sinds = time.time()
    bots[4].weg()
    wacht(lambda: s.score("#t5", "bezet") == 0, 5)
    time.sleep(.6)
    eis("een vertrekt: de bezoeker hoort meteen dat er plek is", gast.zag("Toren 5", sinds) and leeg(s, 5))
    r = s.c("tick query")
    eis("een toren van acht etages opruimen geeft hoogstens een korte hapering", float(re.search(r"P99: ([\d.]+)", r).group(1)) < 1000, r.replace("\n", " ")[70:260])
    for b in bots[:4] + bots[5:]:
        b.weg()
    time.sleep(3)
    r = s.c("tick query")
    eis("allemaal tegelijk weg: alle torens leeg", all(leeg(s, t) for t in range(1, 9)), r.replace("\n", " ")[70:260])
    gast.weg()
    bots = []
    for t, n in enumerate(reversed(NAMEN), 1):
        bots.append(kies(s, n, t))
        stop_fabriek(s, t)
    time.sleep(1)
    r = s.c("tick query")
    eis("acht torens van acht etages komen terug op een andere plek", all(toren(s, t) == voor[n] for t, n in enumerate(reversed(NAMEN), 1)), r.replace("\n", " ")[70:260])
    eis("met ieders munten", all(munten(s, n) >= 10**15 + t and s.score(n, "toren") == 9 - t for t, n in enumerate(NAMEN, 1)))

    print("De server valt uit terwijl iedereen speelt")
    s.c("save-all flush")
    geld = {n: munten(s, n) for n in NAMEN}
    s.p.kill(), s.p.wait()
    for b in bots:
        b.weg()
    s.start()
    eis("na de crash worden alle torens leeg en vrij", wacht(lambda: all(s.score(f"#t{t}", "bezet") == 0 for t in range(1, 9)), 25))
    time.sleep(1)
    eis("zonder resten", all(leeg(s, t) for t in range(1, 9)))
    anna, fleur = kies(s, "Anna", 4), kies(s, "Fleur", 1)
    for t in (1, 4):
        stop_fabriek(s, t)
    eis("en is niemand iets kwijt", toren(s, 4) == voor["Anna"] and toren(s, 1) == voor["Fleur"] and all(munten(s, n) >= geld[n] - 10**9 for n in NAMEN))
    anna.weg(), fleur.weg()
    s.stop(), s.start()                      # netjes stoppen direct nadat iemand weg is
    time.sleep(9)
    anna = kies(s, "Anna", 7)
    eis("ook na gewoon stoppen en starten", toren(s, 7)[:3] == voor["Anna"][:3] and leeg(s, 4) and leeg(s, 1))
    anna.weg()


def namen(s):
    print("Een nieuwe spelersnaam")
    for hoe in ("toren al vrij", "toren nog niet vrij"):
        anna = kies(s, "Anna", 2)
        zet_toren(s, "Anna", 2, 4, 3, asc=1)
        zet_geld(s, "Anna", 5 * 10**12)
        voor = toren(s, 2)
        nieuw = Bot("Annabel", s.poort)
        time.sleep(1)
        vast = hoe != "toren al vrij"
        if vast:
            s.c("scoreboard players set #rust wt.sys 1000000")       # alsof de server net opstart
        for pad in ('spelers[{naam:"Anna"}]', "torens.t2"):
            s.c(f"data modify storage wt:sys {pad}.uuid set from entity Annabel UUID")       # doet alsof Anna nu Annabel heet
        nieuw.weg(), anna.weg()
        time.sleep(1)
        s.c("scoreboard players reset Annabel")
        eis(f"{hoe}: klaargezet", (s.score("#t2", "bezet") == 1) == vast)
        sinds = time.time()
        nieuw = Bot("Annabel", s.poort)
        time.sleep(1.2)
        if vast:
            eis("de toren staat er nog en is meteen van Annabel", s.score("Annabel", "toren") == 2 and "Annabel" in s.c("data get entity @e[tag=wt.naambord.2,limit=1] text"))
            s.c("scoreboard players set #rust wt.sys 0")
        else:
            eis("Annabel krijgt geen intro maar mag kiezen", nieuw.zag("Alles wat je had komt mee", sinds) and not s.score("Annabel", "intro"))
        nieuw.weg()
        time.sleep(1)
        nieuw = kies(s, "Annabel", 7)
        eis("alles is meeverhuisd", toren(s, 7)[:3] == voor[:3] and munten(s, "Annabel") >= 5 * 10**12 and s.score("Anna", "mh") is None)
        r = s.c("data get storage wt:sys spelers")
        eis("en staat een keer in de lijst, onder de nieuwe naam", r.count("naam:") == 1 and 'naam: "Annabel"' in r.replace("naam:", "naam: ").replace("  ", " "), r[-160:])
        nieuw.weg()
        time.sleep(1)
        s.c("scoreboard players reset Annabel"), s.c("data remove storage wt:sys spelers")


def bijwerken(s):
    print("Een wereld van versie 6 krijgt het nieuwe pack")
    bots = [kies(s, n, t) for t, n in enumerate(NAMEN[:4], 1)]
    for t, n in enumerate(NAMEN[:4], 1):
        zet_toren(s, n, t, 2 * t, 20 + t, asc=t)
        zet_geld(s, n, 10**14 + t)
    for o, w in (("vlag", 2), ("dier", 2), ("dieren", 3), ("titel", 2)):
        s.c(f"scoreboard players set Anna wt.{o} {w}")
    s.c("execute as Anna run function wt:speler/versier")
    s.c("function wt:eind/begin")
    s.c("scoreboard players set #t4 wt.mee 1")
    time.sleep(3)
    for t in range(1, 5):
        stop_fabriek(s, t)
    voor, geld = {n: toren(s, t) for t, n in enumerate(NAMEN[:4], 1)}, {n: (munten(s, n), munten(s, n, "t")) for n in NAMEN[:4]}
    doel = munten_f(s, "#eind_doel", "v")
    s.c('data modify storage wt:sys eind_namen set value {t2:{regel:"Bram\\n"},t4:{regel:"Daan\\n"}}')
    for b in bots:
        b.weg()
    time.sleep(1)
    eis("in versie 6 blijft een toren staan als je weg bent", s.score("#t3", "bezet") == 1)
    s.stop()
    s.pak()
    s.start()
    eis("na de update worden de torens vrij", wacht(lambda: all(not s.score(f"#t{t}", "bezet") for t in range(1, 5)), 25) and s.score("#versie", "sys") == eco.ALG["versie"])
    time.sleep(3)
    eis("en zijn ze echt leeg", all(leeg(s, t) for t in range(1, 5)))
    bots = []
    for t, n in zip((8, 5, 1, 2), NAMEN):
        bots.append(kies(s, n, t))
        stop_fabriek(s, t)
    time.sleep(1)
    eis("iedereen vindt alles terug op een andere kleur", all(toren(s, t) == voor[n] for t, n in zip((8, 5, 1, 2), NAMEN)))
    eis("met alle munten", all(munten(s, n) >= geld[n][0] and munten(s, n, "t") >= geld[n][1] for n in NAMEN[:4]))
    eis("ook titel, familiar en vlaggen", s.score("Anna", "titel") == 2 and s.score("Anna", "dier") == 2 and tel(s, "wt.v8") > 0 and wacht(lambda: tel(s, "wt.d8") > 0, 4))
    eis("de eindmachine staat waar hij stond", s.score("#eind_deel", "sys") == 1 and munten_f(s, "#eind_doel", "v") == doel and s.score("#eind_bij", "sys") == 1 and s.score("Daan", "mee") == s.score("#eind_ronde", "sys"))
    r = s.c("data get storage wt:sys eind_lijst")
    eis("namen op een bestaand standbeeld blijven", r.count("text:") == 2 and '"Bram"' in r and '"Daan"' in r, r[-150:])
    s.c("reload")
    time.sleep(8)
    eis("opnieuw laden terwijl iedereen er is verandert niets", all(s.score(n, "toren") == t and toren(s, t)[:3] == voor[n][:3] for t, n in zip((8, 5, 1, 2), NAMEN)))
    for b in bots:
        b.weg()


def main():
    map_, jar, java, poort, deel = *sys.argv[1:4], int(sys.argv[4]), sys.argv[5]
    s = Server(map_, jar, java, poort, nieuw=True)
    if deel == "bijwerken":
        shutil.copy(sys.argv[6], s.map / "world" / "datapacks" / "Wizard_Tower_datapack.zip")
    s.start()
    try:
        s.installeer()
        s.c("function wt:admin/intro_uit")
        {"wisselen": wisselen, "druk": druk, "namen": namen, "bijwerken": bijwerken}[deel](s)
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
