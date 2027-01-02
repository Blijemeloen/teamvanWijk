"""Proef van de Diepe Kluis, het Spokenuur, de groeiende familiars en de Toverkaart, op een echte server.

Gebruik: python3 tests/proef_stad.py <werkmap> <server.jar> <java> <poort> kluis|spoken|groei|kaart
"""
import math
import re
import time

import proef  # eerst: die zet het pad naar de generator goed
import groei as GR
import kluis as KL
import kluisontwerp as K
import spoken as SP
from proef import Bot, eco, eis, munten, zet_geld
from proef_einde import geen_fabriek, heeft, wacht
from proef_etages import kies, zet_etages
from proef_extra import tel
from proef_reus import STOP, rustig
from proef_spellen import STOK, op_plein, stand, zet
from proef_toveren import draai, pos, straal_naar

S = eco.S
I, G, SPI = S["kluis"], S["familiars"]["groei"], S["spokenuur"]
V = K.ZY + 1
blok = lambda s, x, y, z, b: "passed" in s.c(f"execute if block {x} {y} {z} {b}").lower()
in_zaal = lambda s, n: pos(s, n)[1] < -25 and math.dist(pos(s, n), K.AANKOMST) < 2


def kluis(s):
    print("De Diepe Kluis")
    a, b = kies(s, "Anna", 1), kies(s, "Bram", 2)
    geen_fabriek(s, 1, 2), rustig(s)
    s.c("kill @e[type=item_display,tag=wt.ster]")
    x, z = K.KNOP_IN
    s.c(f"tp Anna {x + .5} 64 {z - 2.5}"), a.wacht_op(x + .5, z - 2.5), time.sleep(.2)
    a.loop((x + .5, 64.1, z + .5)), time.sleep(.3)
    eis("op de knop bij de ingang stappen zet je in het karretje", s.score("Anna", "baan") == KL.BAAN and "passed" in s.c("execute as Anna on vehicle if entity @s[tag=wt.kar]").lower(), pos(s, "Anna"))
    begin = time.time()
    time.sleep(4)
    b.typ(f"trigger wt.menu set {KL.NR}"), time.sleep(.5)
    eis("een tweede kar rijdt er gewoon achteraan", s.score("Bram", "baan") == KL.BAAN and tel(s, "wt.karw") == 2 and math.dist(pos(s, "Anna"), pos(s, "Bram")) > 8, (pos(s, "Anna"), pos(s, "Bram")))
    eis("hij rijdt naar beneden en zet je af in de zaal", wacht(lambda: not s.score("Anna", "baan"), 30) and in_zaal(s, "Anna"), pos(s, "Anna"))
    duur = time.time() - begin
    eis("de rit duurt ongeveer twintig tellen", 17 < duur < 27, round(duur, 1))
    eis("de tweede komt ook aan", wacht(lambda: not s.score("Bram", "baan"), 12) and in_zaal(s, "Bram"), pos(s, "Bram"))
    eis("er blijft geen karretje rondrijden", wacht(lambda: tel(s, "wt.kar") == 0, 3) and s.score("Anna", "kluis") == 1 and s.score("Bram", "kluis") == 1, tel(s, "wt.kar"))
    eis("prestatie voor je eerste rit", wacht(lambda: heeft(s, "Anna", "kluis1"), 4))
    # deuren
    dx, dz, kant = KL.deur(1)
    dicht = lambda t: blok(s, math.floor(KL.deur(t)[0]), V + 1, math.floor(KL.deur(t)[1]), "barrier")
    eis("alle deuren zijn dicht", all(dicht(t) for t in range(1, 9)))
    s.c(f"tp Bram {dx} {V} {dz - kant * 3}"), time.sleep(2.2)
    eis("voor een ander gaat jouw deur niet open", dicht(1) and not s.score("#t1", "kdeur"))
    s.c(f"tp Anna {dx} {V} {dz - kant * 3}")
    eis("voor jou wel", wacht(lambda: s.score("#t1", "kdeur") == 1 and not dicht(1), 5))
    eis("op de deur staat wie er woont en hoeveel er ligt", "Anna" in s.c("data get entity @e[type=text_display,tag=wt.kln1,limit=1] text") and "Bram" in s.c("data get entity @e[type=text_display,tag=wt.kln2,limit=1] text"))
    # de berg goud groeit mee
    d1, d2 = sorted((kant * 2, kant * K.DIEP))
    x0, z0 = K.KLUIZEN[0][0], math.floor(dz)
    def goud(t=1):
        x0, z0, k = K.KLUIZEN[t - 1][0], math.floor(KL.deur(t)[1]), KL.deur(t)[2]
        return sum(not blok(s, x0 + i, V + h, z0 + k * d, "air") for i in range(-4, 5, 2) for d in range(2, K.DIEP + 1, 2) for h in (0, 1, 2, 4))
    maten = []
    for geld in (5, 50_000, 5 * 10**8, 5 * 10**12, 5 * 10**16):
        zet_geld(s, "Anna", geld)
        time.sleep(.9)
        maten.append((s.score("#t1", "kberg"), goud()))
    eis("hoe rijker, hoe hoger de berg goud", [m[0] for m in maten] == sorted({m[0] for m in maten}) and [m[1] for m in maten] == sorted(m[1] for m in maten) and maten[-1][1] > maten[0][1] + 15, maten)
    eis("je munten blijven gewoon van jou", munten(s, "Anna") >= 5 * 10**16)
    zet_geld(s, "Anna", 0), time.sleep(.9)
    eis("is je geld op, dan is je kluis leeg", goud() == 0 and s.score("#t1", "kberg") == 0, goud())
    eis("bij een lege toren hoort een lege kluis", goud(6) == 0 and I["vrij"] in s.c("data get entity @e[type=text_display,tag=wt.kln6,limit=1] text"))
    s.c(f"tp Anna {dx - 16} {V} {K.AANKOMST[2]}"), s.c(f"tp Bram {dx} {V} {dz - kant * 3}")
    eis("ben je weg, dan rolt de deur weer dicht, ook als een ander er nog staat", wacht(lambda: dicht(1) and s.score("#t1", "kdeur") == 0, 6))
    # terug
    x, z = K.KNOP_TERUG[0]
    s.c(f"tp Anna {x + .5} {V} {z - 1.8}"), a.wacht_op(x + .5, z - 1.8), time.sleep(.2)
    a.loop((x + .5, V + .1, z + .5)), time.sleep(.5)
    eis("met de knop ben je zo weer op het plein", op_plein(s, "Anna"), pos(s, "Anna"))
    # uitstappen en wegvallen
    a.typ(f"trigger wt.menu set {KL.NR}"), time.sleep(4)
    a.toetsen(sluip=True), time.sleep(.6), a.toetsen()
    eis("sluipen slaat de rit over", wacht(lambda: not s.score("Anna", "baan") and in_zaal(s, "Anna"), 2) and tel(s, "wt.kar") == 0, pos(s, "Anna"))
    b.typ(f"trigger wt.menu set {KL.NR}"), time.sleep(3)
    b.weg()
    eis("valt iemand weg tijdens de rit, dan verdwijnt zijn karretje", wacht(lambda: tel(s, "wt.kar") == 0, 4), tel(s, "wt.kar"))
    b = Bot("Bram", s.poort)
    time.sleep(1)
    eis("bij terugkomst staat hij op een goede plek", not s.score("Bram", "baan") and (op_plein(s, "Bram") or in_zaal(s, "Bram")) and "passed" not in s.c("execute as Bram on vehicle if entity @s").lower(), pos(s, "Bram"))
    eis("op het plein staat nog steeds het karretje bij de ingang", tel(s, "wt.kluisding") > 20 and tel(s, "wt.kluisbord") == 2 + len(K.KNOP_TERUG), (tel(s, "wt.kluisding"), tel(s, "wt.kluisbord")))
    a.weg(), b.weg()


def spoken(s):
    print("Het Spokenuur")
    a, b, c = kies(s, "Anna", 1), kies(s, "Bram", 2), Bot("Chris", s.poort)
    geen_fabriek(s, 1, 2), rustig(s)
    s.c("kill @e[type=item_display,tag=wt.ster]"), s.c(STOK.format("Anna")), s.c(STOK.format("Chris"))
    zet_geld(s, "Anna", 1000), zet_geld(s, "Bram", 1000)
    tijd = lambda: int(re.search(r"at (\d+)", s.c("time query day")).group(1))
    dag = tijd()
    zet(s, "rs_t", 99_999), zet(s, "reus", 1), zet(s, "spook_wacht", 3), time.sleep(.5)
    eis("zolang de reus er is komt er geen Spokenuur", stand(s, "spook") == 0 and stand(s, "spook_wacht") > 1000)
    s.c("function wt:reus/sluit"), rustig(s)
    sinds = time.time() - .1
    zet(s, "spook_wacht", 3)
    eis("het begint vanzelf, met een berichtje", wacht(lambda: stand(s, "spook") == 1, 3) and time.sleep(.3) is None and b.zag(SPI["begint"][:20], sinds))
    eis("het wordt donker en er komen spoken, een paar voor iedereen", wacht(lambda: stand(s, "spook") == 2, 9) and tel(s, "wt.spook", ",type=item_display") == 3 * SPI["per_speler"] and abs(tijd() - SP.NACHT) < 200, (tel(s, "wt.spook", ",type=item_display"), tijd()))
    eis("iedereen ziet hoeveel er nog zijn", "3 player" in s.c("bossbar get wt:spook players").lower(), s.c("bossbar get wt:spook players"))
    def plekken():
        uit = s.c("execute as @e[type=item_display,tag=wt.spook] run data get entity @s Pos")
        return [[float(v) for v in re.findall(r"(-?[\d.]+)d", q)] for q in re.findall(r"\[([^\]]*d)\]", uit)]
    was, ver = plekken(), None
    for _ in range(6):                       # een spook kan net een bochtje draaien: kijk hoe ver ze in totaal komen
        time.sleep(.5)
        nu = plekken()
        ver = [(ver[i] if ver else 0) + math.dist(p, q) for i, (p, q) in enumerate(zip(was, nu))]
        was = nu
    eis("ze zweven allemaal rond", len(ver) == tel(s, "wt.spook", ",type=item_display") and min(ver) > .8, sorted(round(v, 1) for v in ver)[:5])
    # vangen met de stok
    s.c("tick freeze")
    n = tel(s, "wt.spook", ",type=item_display")
    x, y, z = pos(s, "Anna")
    s.c(f"execute as @e[type=item_display,tag=wt.spook,limit=1] run tp @s {x} {y + 3} {z + 12}")
    s.c("scoreboard players set Anna wt.wacht 0"), s.c("scoreboard players set Anna wt.spreuk 1")
    s.c("tick unfreeze")
    a.tover(*straal_naar(s, a, x, y + 3, z + 12)), time.sleep(.6)
    eis("een tik van je toverstok vangt een spook, en dat is geld waard", s.score("Anna", "spk") == 1 and s.score("Anna", "spook") == 1 and munten(s, "Anna") >= 1020, (s.score("Anna", "spk"), munten(s, "Anna")))
    eis("het gevangen spook is weg", wacht(lambda: tel(s, "wt.spook", ",type=item_display") <= n - 1 and tel(s, "wt.spookweg") == 0, 3))
    s.c("scoreboard players set Anna wt.wacht 0")
    was = s.score("Anna", "spk")
    a.tover(0.0, 80.0), time.sleep(.4)
    eis("naar de grond tikken vangt niets", s.score("Anna", "spk") == was)
    # zonder stok aanraken
    x, y, z = pos(s, "Bram")
    s.c(f"execute as @e[type=item_display,tag=wt.spook,limit=1] run tp @s {x} {y + 1} {z}"), time.sleep(.6)
    eis("wie nog geen stok heeft vangt ze door ze aan te raken", (s.score("Bram", "spk") or 0) >= 1 and munten(s, "Bram") > 1000, s.score("Bram", "spk"))
    s.c("scoreboard players set Anna wt.spook 50")
    eis("prestaties voor je eerste en vijftigste spook", wacht(lambda: heeft(s, "Anna", "spook1") and heeft(s, "Anna", "spook50"), 4))
    # alle spoken gevangen
    geld = munten(s, "Anna"), munten(s, "Bram")
    sinds = time.time()
    s.c("execute as @e[type=item_display,tag=wt.spook] on passengers run kill @s"), s.c("kill @e[type=item_display,tag=wt.spook]"), time.sleep(.6)
    eis("zijn ze allemaal gevangen, dan krijgt wie hielp nog wat extra", a.zag(SPI["alles"][:20], sinds) and munten(s, "Anna") >= geld[0] + 25 * SPI["alle_prijs"] and munten(s, "Bram") > geld[1], (geld, munten(s, "Anna"), munten(s, "Bram")))
    eis("iedereen hoort wie de meeste ving", c.zag("ving de meeste spoken", sinds))
    eis("daarna wordt het weer licht en is alles opgeruimd", wacht(lambda: stand(s, "spook") == 0, 8) and abs(tijd() - dag) < 60 and tel(s, "wt.spookding") == 0 and "no players" in s.c("bossbar get wt:spook players").lower(), (dag, tijd(), tel(s, "wt.spookding")))
    # de tijd is op, en niemand ving er een
    s.c("function wt:admin/spokenuur_nu"), wacht(lambda: stand(s, "spook") == 2, 9)
    for w in ("Anna", "Bram", "Chris"):
        s.c(f"scoreboard players set {w} wt.spk 0")
    sinds = time.time() - .1
    zet(s, "sp_t", 2), time.sleep(.5)
    eis("is de tijd op, dan gaan de spoken slapen", stand(s, "spook") == 3 and a.zag(SPI["niemand"][:20], sinds) and wacht(lambda: stand(s, "spook") == 0 and tel(s, "wt.spookding") == 0, 8))
    eis("de klok staat weer voor de volgende keer", SPI["elke_minuten"] * 1200 - 400 < stand(s, "spook_wacht") <= SPI["elke_minuten"] * 1200)
    # herstart midden in het Spokenuur
    s.c("function wt:admin/spokenuur_nu"), wacht(lambda: stand(s, "spook") == 2, 9)
    s.c("reload"), time.sleep(2)
    eis("een herstart midden in het Spokenuur laat niets achter", stand(s, "spook") == 0 and tel(s, "wt.spookding") == 0 and abs(tijd() - dag) < 200, (stand(s, "spook"), tel(s, "wt.spookding"), tijd()))
    a.weg(), b.weg(), c.weg()


def groei(s):
    print("Familiars die groeien")
    a, b = kies(s, "Anna", 1), kies(s, "Bram", 2)
    geen_fabriek(s, 1, 2), rustig(s)
    s.c("kill @e[type=item_display,tag=wt.ster]")
    dier = S["familiars"]["dier"]
    s.c("scoreboard players set Anna wt.dieren 7"), s.c("scoreboard players set Anna wt.dtel 3")
    a.typ("trigger wt.menu set 101"), time.sleep(.6)
    eis("een nieuw dier begint jong", s.score("Anna", "dier") == 1 and s.score("Anna", "dlvl") == 1 and s.score("Anna", "dbonus") == dier[0]["bonus"])
    schaal = lambda: max([float(v) for v in re.findall(r"(-?[\d.]+)f", s.c("execute as @e[type=block_display,tag=wt.d1] run data get entity @s transformation.scale"))] or [0])
    wacht(lambda: schaal() > 0, 3)
    klein = schaal()
    def rondje(n=1):
        for _ in range(n):
            s.c("tp Anna 0.5 64 8.5"), a.wacht_op(.5, 8.5)
            a.loop((.5, 64, 18.5), (.5, 64, 8.5))
    voor = (s.score("Anna", "g1") or 0) * 1000 + (s.score("Anna", "gl") or 0)
    rondje(2), time.sleep(2.5)
    na = (s.score("Anna", "g1") or 0) * 1000 + (s.score("Anna", "gl") or 0)
    eis("samen lopen telt, per blok", 2800 < na - voor < 5000, (voor, na))
    time.sleep(4.5)
    eis("stilstaan telt niet", (s.score("Anna", "g1") or 0) * 1000 + (s.score("Anna", "gl") or 0) == na)
    s.c(f"scoreboard players set Anna wt.g1 {GR.DREMPEL[1] - 1}"), s.c("scoreboard players set Anna wt.gl 900")
    sinds = time.time()
    rondje(), time.sleep(2.5)
    eis("genoeg gelopen: je dier groeit en leert een trucje", s.score("Anna", "dlvl") == 2 and a.zag("is gegroeid", sinds) and a.zag(G["nieuw_trucje"][:12], sinds), s.score("Anna", "dlvl"))
    wacht(lambda: tel(s, "wt.dw1") == 1, 4), time.sleep(.5)
    eis("hij is ook echt groter", schaal() > klein * 1.1 > 0, (klein, schaal()))
    for n in (3, 4, 5):
        s.c(f"scoreboard players set Anna wt.g1 {GR.DREMPEL[n - 1] - 1}"), s.c("scoreboard players set Anna wt.gl 900"), rondje(), time.sleep(2.3)
    eis("op het hoogste niveau geeft hij extra bonus", s.score("Anna", "dlvl") == 5 and s.score("Anna", "dbonus") == dier[0]["bonus"] + G["bonus"][4], (s.score("Anna", "dlvl"), s.score("Anna", "dbonus")))
    eis("iedereen hoort van je koninklijke dier", b.zag(G["ander"].strip()[:18], sinds))
    eis("prestatie Dierenvriend", wacht(lambda: heeft(s, "Anna", "dier5"), 4))
    # trucjes
    gedaan = set()
    for _ in range(40):
        s.c("scoreboard players set Anna wt.truc 0"), a.typ(f"trigger wt.menu set {GR.NR_TRUC}"), time.sleep(.3)
        gedaan.add(s.score("Anna", "tsoort"))
        if gedaan == {1, 2, 3, 4}:
            break
    eis("met de knop doet hij een van zijn vier trucjes", gedaan == {1, 2, 3, 4}, gedaan)
    eis("en daarna zweeft hij weer gewoon mee", wacht(lambda: s.score("Anna", "truc") <= 0, 6) and wacht(lambda: "passed" in s.c("execute at Anna if entity @e[tag=wt.dw1,distance=..4]").lower(), 3))
    zet_geld(s, "Anna", 0), s.c("scoreboard players set Anna wt.tschat 0")
    s.c("execute as Anna at @s run function wt:dier/schat"), time.sleep(.2)
    eerste = munten(s, "Anna")
    s.c("execute as Anna at @s run function wt:dier/schat"), s.c("execute as Anna at @s run function wt:dier/schat"), time.sleep(.2)
    eis("een opgegraven schat is geld waard, maar niet steeds opnieuw", eerste > 0 and munten(s, "Anna") - eerste < 50, (eerste, munten(s, "Anna")))
    # elk dier zijn eigen niveau, en het blijft bewaard
    a.typ("trigger wt.menu set 102"), time.sleep(.6)
    eis("een ander dier begint zelf weer klein", s.score("Anna", "dier") == 2 and s.score("Anna", "dlvl") == 1 and s.score("Anna", "dbonus") == dier[1]["bonus"])
    a.typ("trigger wt.menu set 101"), time.sleep(.6)
    eis("je eerste dier is zijn niveau niet kwijt", s.score("Anna", "dlvl") == 5)
    a.weg()
    a = kies(s, "Anna", 7)
    eis("na uitloggen en een andere toren ook niet", wacht(lambda: s.score("Anna", "dlvl") == 5 and s.score("Anna", "dbonus") == dier[0]["bonus"] + G["bonus"][4] and tel(s, "wt.dw7") == 1, 5), (s.score("Anna", "dlvl"), tel(s, "wt.dw7")))
    eis("Bram zonder dier merkt er niets van", not s.score("Bram", "dbonus") and tel(s, "wt.d2") == 0)
    a.typ("trigger wt.menu set 8"), time.sleep(.4)
    a.weg(), b.weg()


def kaart(s):
    print("De Toverkaart")
    import kaart as KA
    a, b = kies(s, "Anna", 1), Bot("Bram", s.poort)
    geen_fabriek(s, 1), rustig(s)
    x1, z1, x2, z2 = KA.TAFEL
    s.c(f"tp Anna {x2 + 3} 64 {(z1 + z2) / 2 + .5}")
    eis("iedereen staat als poppetje op de kaart", wacht(lambda: tel(s, "wt.kpop", ",type=mannequin") == 2, 5), tel(s, "wt.kpop", ",type=mannequin"))
    def pop(naam):
        k = s.score(naam, "kid")
        r = s.c(f"data get entity @e[type=mannequin,tag=wt.kpop,scores={{wt.kid={k}}},limit=1] Pos")
        return [float(v) for v in re.findall(r"(-?[\d.]+)d", r)]
    plekken = []
    for x, z in ((-30.5, -30.5), (30.5, -30.5), (30.5, 30.5)):
        s.c(f"tp Bram {x} 80 {z}"), time.sleep(.6)
        plekken.append(pop("Bram"))
    eis("je poppetje loopt mee, in de goede richting", plekken[1][0] > plekken[0][0] + 1 and abs(plekken[1][2] - plekken[0][2]) < .2 and plekken[2][2] > plekken[1][2] + 1 and x1 <= plekken[0][0] <= x2 + 1, plekken)
    s.c("execute in wt:leegte run tp Bram 0.5 120 0.5"), time.sleep(.8)
    p = pop("Bram")
    eis("wie in de Leegte is staat op het eilandje van de kaart", len(p) == 3 and x1 - 1 <= p[0] <= x2 + 2 and z1 - 1 <= p[2] <= z2 + 2, p)
    zet_etages(s, 1, 5), time.sleep(2.5)
    eis("een toren die groeit, groeit ook op de kaart", s.score("#t1", "kt") == 5, s.score("#t1", "kt"))
    b.weg()
    eis("wie weggaat verdwijnt van de kaart", wacht(lambda: tel(s, "wt.kpop", ",type=mannequin") == 1, 5))
    s.c("execute in wt:leegte run tp Anna 0.5 120 0.5"), time.sleep(.6)
    eis("kijkt er niemand, dan rust de kaart", wacht(lambda: tel(s, "wt.kpop") == 0, 3))
    a.weg()


if __name__ == "__main__":
    draai({"kluis": kluis, "spoken": spoken, "groei": groei, "kaart": kaart})
