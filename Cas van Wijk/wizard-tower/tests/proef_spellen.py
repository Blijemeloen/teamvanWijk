"""Proef van de minigames op een echte server: de stralen, het Toverduel en het Drakenei.

Gebruik: python3 tests/proef_spellen.py <werkmap> <server.jar> <java> <poort> stralen|duel|draak|bijwerken [oud datapack.zip]
"""
import math
import re
import shutil
import sys
import time

import proef
import draak as dr
import draakmodel
import draakontwerp as E
import doolhofontwerp
import kluisontwerp
import reusontwerp
import duel as du
import spelontwerp as D
import steegontwerp
import waren
from proef import Bot, Server, eco, eis, munten, zet_geld
from proef_einde import geen_fabriek, heeft, in_leegte, proef_log, wacht
from proef_etages import kies
from proef_extra import tel
from proef_toveren import MENU, NR, aantal, effect, item, klaar, maat, pos, straal_naar, winkel

S = eco.S
TD, DE = S["toverduel"], S["drakenei"]
AX, AZ = D.ARENA
PLEIN = (.5, 64, 19.5)
stand = lambda s, wat: s.score("#" + wat, "sys")
zet = lambda s, wat, n: s.c(f"scoreboard players set #{wat} wt.sys {n}")
op_plein = lambda s, naam: not in_leegte(s, naam) and math.dist(pos(s, naam), PLEIN) < 1
spoor = lambda s: sum(tel(s, q) for q in ("wt.volg", "wt.pop", "wt.bol", "wt.fx", "wt.draakje"))
bits = lambda s, naam: (s.score(naam, "stralen") or 0) | (s.score(naam, "stralen2") or 0) << waren.PER_VAK
ALLE = 2 ** len(S["stralen"]) - 1
STOK = "execute as {0} run function wt:waar/eerste_stok"


def neer(s, b, x, y, z, yaw=0, pitch=0):
    s.c(f"execute in wt:leegte run tp {b.naam} {x} {y} {z} {yaw} {pitch}")
    time.sleep(.25)


def schiet(s, a, doel, hoog=1.0, wachten=.9):
    """Anna mikt op het midden van de ander en klikt."""
    x, y, z = pos(s, doel)
    s.c(f"scoreboard players set {a.naam} wt.wacht 0")
    a.tover(*straal_naar(s, a, x, y + hoog * maat(s, doel), z))
    time.sleep(wachten)


def stralen(s):
    print("Stralen")
    a = kies(s, "Anna", 1)
    geen_fabriek(s, 1)
    s.c("kill @e[type=item_display,tag=wt.p1]")
    b = Bot("Bram", s.poort)
    time.sleep(.5)
    s.c(STOK.format("Anna")), time.sleep(.3)
    eis("bij je eerste stok zitten de lichtstraal en twee kleuren", s.score("Anna", "spreuken") & waren.LICHT and bits(s, "Anna") == 3)
    # in de winkel
    x, z, _ = steegontwerp.waar("stok", -1, -3)
    vx, vz, _ = steegontwerp.waar("stok", 1.2, -1)            # net binnen de deur
    s.c(f"tp Anna {vx} 64 {vz}"), time.sleep(.5)
    eis("zolang er niemand op de knop staat zie je in de winkel geen stralen", tel(s, "wt.rek") == 0)
    sinds, menus = time.time(), a.menus
    a.loop((vx, 64.1, z), (x, 64.1, z))
    eis("stap je erop, dan verschijnen ze allemaal om je heen, met hun naam", wacht(lambda: tel(s, "wt.rek") == 2 * len(S["stralen"]), 2), tel(s, "wt.rek"))
    eis("de knop links in de winkel opent het menu met stralen", wacht(lambda: a.menus > menus, 3) and a.zag(S["spellen"]["stralen_groet"][:20], sinds), (menus, a.menus, pos(s, "Anna")))
    fout = []
    for k, (q, l) in enumerate(waren.BLADEN):                              # per zeldzaamheid een bladzijde, met alle namen erop
        sinds, menus = time.time(), a.menus
        a.typ(f"trigger wt.menu set {waren.BLAD_NR + k}")
        if not wacht(lambda: a.menus > menus, 2) or not all(a.zag(S["stralen"][i - 1]["naam"], sinds) for i in l):
            fout.append(q)
    eis("elke zeldzaamheid heeft zijn eigen bladzijde en samen staan alle stralen erin", not fout and sorted(i for _, l in waren.BLADEN for i in l) == list(range(1, len(S["stralen"]) + 1)), fout)
    duur = next(i for i, d in enumerate(S["stralen"], 1) if d["prijs"] > 0)
    zet_geld(s, "Anna", S["stralen"][duur - 1]["prijs"] - 1)
    a.typ(f"trigger wt.menu set {MENU['straal'] + duur}"), time.sleep(.4)
    eis("met te weinig geld koop je geen straal", bits(s, "Anna") == 3)
    fout = []
    for i, d in enumerate(S["stralen"], 1):
        had = bits(s, "Anna")
        zet_geld(s, "Anna", 10 ** 18), time.sleep(.1)
        a.typ(f"trigger wt.menu set {MENU['straal'] + i}")
        wacht(lambda: s.score("Anna", "straal") == i, 1)
        if bits(s, "Anna") != had | 1 << (i - 1) or s.score("Anna", "straal") != i or munten(s, "Anna") != 10 ** 18 - (0 if had >> (i - 1) & 1 else d["prijs"]):
            fout.append((d["naam"], munten(s, "Anna")))
    eis("elke straal kost precies wat erop staat en zit dan meteen in je stok", not fout, fout)
    prijzen = [S["stralen"][i - 1]["prijs"] for _, l in waren.BLADEN for i in l]
    eis("hoe zeldzamer, hoe duurder", prijzen == sorted(prijzen))
    s.c(f"tp Anna {vx} 64 {vz}")
    eis("en van de knop af zijn ze weer weg", wacht(lambda: tel(s, "wt.rek") == 0, 3), tel(s, "wt.rek"))
    eis("prestatie voor wie ze allemaal heeft", wacht(lambda: heeft(s, "Anna", "straal"), 4))
    # op het plein: mooi, maar je kunt er niemand mee lastigvallen
    s.c("tp Anna 0.5 64 24.5"), s.c("tp Bram 0.5 64 15.5"), time.sleep(.5)
    s.c(f"scoreboard players set Anna wt.spreuk {NR['spreuk']['straal']}")
    plek, geld, fout = pos(s, "Bram"), munten(s, "Anna"), []
    for i, d in enumerate(S["stralen"], 1):
        s.c(f"scoreboard players set Anna wt.straal {i}"), s.c("scoreboard players set Anna wt.wacht 0")
        a.tover(*straal_naar(s, a, .5, 65, 15.5))
        if not wacht(lambda: tel(s, "wt.bol") > 0, .5):
            fout.append(("vliegt niet", d["naam"]))
        time.sleep(.45)
        if effect(s, "Bram", "slowness") or maat(s, "Bram") != 1 or math.dist(pos(s, "Bram"), plek) > .1 or item(s, "Bram", "armor.head", "wt:1b"):
            fout.append(("doet iets", d["naam"]))
    eis("alle stralen vliegen, en buiten het duel merkt een ander er niets van", not fout, fout)
    eis("toveren kost geen munten", munten(s, "Anna") == geld)
    eis("alle lichtjes ruimen zichzelf op", wacht(lambda: spoor(s) == 0 and stand(s, "bol_tijd") <= 0, 6), (spoor(s), stand(s, "bol_tijd")))
    for i in (17, len(S["stralen"])):
        b.typ(f"trigger wt.menu set {MENU['straal'] + i}"), time.sleep(.4)
    eis("zelf een nummer intypen levert geen straal op", bits(s, "Bram") in (0, 3) and (s.score("Bram", "straal") or 1) == 1)
    a.weg(), b.weg()


def duel(s):
    print("Toverduel")
    a, b = kies(s, "Anna", 1), Bot("Bram", s.poort)
    geen_fabriek(s, 1)
    s.c("kill @e[type=item_display,tag=wt.p1]")
    time.sleep(.5)
    sinds = time.time()
    b.typ(f"trigger wt.menu set {du.NR_MEE}"), time.sleep(.5)
    eis("zonder toverstok kun je niet duelleren, je hoort waar je er een haalt", not s.score("Bram", "baan") and b.zag(TD["geen_stok"][:20], sinds))
    for wie in ("Anna", "Bram"):
        s.c(STOK.format(wie))
        s.c(f"scoreboard players set {wie} wt.stralen {ALLE % 2 ** waren.PER_VAK}"), s.c(f"scoreboard players set {wie} wt.stralen2 {ALLE >> waren.PER_VAK}")
    zet_geld(s, "Anna", 1000)
    # via de knop op het plein
    s.c(f"tp Anna {D.KNOP_DUEL[0] + 1.9} 64 {D.KNOP_DUEL[1] + .5}"), time.sleep(.5)
    sinds = time.time()
    a.loop((D.KNOP_DUEL[0] + .5, 64.1, D.KNOP_DUEL[1] + .5)), time.sleep(.5)
    eis("op de gouden knop bij de Speelpoort stappen brengt je naar de arena", s.score("Anna", "baan") == 6 and in_leegte(s, "Anna") and stand(s, "duel") == 1)
    eis("de ander krijgt een uitnodiging, maar blijft gewoon staan", b.zag(TD["gezocht"].strip(), sinds) and not s.score("Bram", "baan"))
    eis("alleen: er komt een oefenpop", wacht(lambda: tel(s, "wt.pop", ",type=mannequin") == 1, 3))
    sinds = time.time()
    neer(s, a, AX + .5, 91, AZ - 6.5)
    pop = lambda: tuple(float(v) for v in re.findall(r"(-?[\d.]+)d", s.c("data get entity @e[type=mannequin,tag=wt.pop,limit=1] Pos")))
    for _ in range(5):
        x, y, z = pop()
        s.c("scoreboard players set Anna wt.wacht 0"), a.tover(*straal_naar(s, a, x, y + 1, z)), time.sleep(.6)
    eis("op de oefenpop kun je schieten", a.zag(TD["raak"], sinds) and s.score("Anna", "hart") == TD["harten"])
    # de tweede speler
    b.typ(f"trigger wt.menu set {du.NR_MEE}"), time.sleep(.5)
    eis("met z'n tweeën begint het aftellen", s.score("Bram", "baan") == 6 and stand(s, "duel") == 2 and {s.score("Anna", "did"), s.score("Bram", "did")} == {1, 2})
    zet(s, "duel_tijd", 62), time.sleep(.6)
    p, q = pos(s, "Anna"), pos(s, "Bram")
    eis("je staat recht tegenover elkaar en de pop is weg", math.dist(p, q) > 26 and tel(s, "wt.pop") == 0, (p, q))
    s.c("scoreboard players set Anna wt.wacht 0"), a.tover(0.0, 0.0), time.sleep(.2)
    eis("tijdens 3-2-1 kun je nog niet toveren", tel(s, "wt.bol") == 0)
    eis("en dan begint het", wacht(lambda: stand(s, "duel") == 3, 5))
    eis("iedereen heeft harten boven zijn hoofd", wacht(lambda: tel(s, "wt.hartje") == 2, 2), tel(s, "wt.hartje"))
    c = Bot("Chris", s.poort)
    time.sleep(.5)
    c.typ(f"trigger wt.menu set {du.NR_KIJK}"), time.sleep(.5)
    eis("een ander kan vanaf het balkon kijken", s.score("Chris", "baan") == 8 and abs(pos(s, "Chris")[1] - D.BALKON_Y - 1) < .1 and tel(s, "wt.hartje") == 2)
    # raken, met elke straal
    veilig = lambda: [s.c(f"scoreboard players set {w} wt.veilig 0") for w in ("Anna", "Bram")]
    rij, fout = lambda n: s.score(n, "hart"), []
    neer(s, a, AX - 4.5, 91, AZ + 14.5), neer(s, b, AX + 5.5, 91, AZ + 14.5)
    for i, d in enumerate(S["stralen"], 1):
        s.c(f"scoreboard players set Anna wt.straal {i}"), s.c(f"scoreboard players set Bram wt.hart {TD['harten']}"), veilig()
        neer(s, b, AX + 5.5, 91, AZ + 14.5)
        schiet(s, a, "Bram")
        if rij("Bram") != TD["harten"] - 1 or s.score("Anna", "hart") != TD["harten"]:
            fout.append((d["naam"], rij("Bram"), maat(s, "Bram")))
    eis("elke straal raakt precies een hart, ook als de ander gekrompen is", not fout, fout)
    s.c("scoreboard players set Bram wt.maat 1"), time.sleep(.4)
    eis("krimpen gaat vanzelf weer over", maat(s, "Bram") == 1)
    # schild kaatst terug
    s.c("scoreboard players set Anna wt.straal 1"), veilig(), s.c(f"scoreboard players set Bram wt.hart {TD['harten']}"), s.c("scoreboard players set Bram wt.schw 0")
    sinds = time.time()
    b.toetsen(sluip=True), time.sleep(.15), b.tover(90.0, 0.0), time.sleep(.25)
    eis("sluipen + klik geeft een schild", s.score("Bram", "schild") > 0 and tel(s, "wt.schildje") > 0)
    schiet(s, a, "Bram", wachten=1.2)
    b.toetsen()
    eis("een straal op een schild komt terug", rij("Bram") == TD["harten"] and rij("Anna") == TD["harten"] - 1 and a.zag(TD["gekaatst"], sinds) | b.zag(TD["gekaatst"], sinds), (rij("Anna"), rij("Bram")))
    eis("het schild gaat weg en heeft dan even tijd nodig", wacht(lambda: s.score("Bram", "schild") == 0 and tel(s, "wt.schildje") == 0, 3) and s.score("Bram", "schw") > 0)
    # zuil houdt tegen
    neer(s, b, AX - .5, 91, AZ + 7.5)
    zuil = next(((x, z) for x in range(-10, 11) for z in range(2, 12) if all((x, y, z) in D.arena().b for y in (91, 92, 93, 94))), None)
    neer(s, a, AX + zuil[0] + .5, 91, AZ + zuil[1] + 4.5), neer(s, b, AX + zuil[0] + .5, 91, AZ + zuil[1] - 3.5)
    veilig(), schiet(s, a, "Bram")
    eis("achter een zuil ben je veilig", rij("Bram") == TD["harten"], zuil)
    # twee stralen tegen elkaar
    neer(s, a, AX - 5.5, 91, AZ + 14.5), neer(s, b, AX + 6.5, 91, AZ + 14.5), veilig()
    s.c("tick freeze")
    s.c("execute as Anna at @s rotated -90 0 run function wt:straal/schiet"), s.c("execute as Bram at @s rotated 90 0 run function wt:straal/schiet")
    sinds = time.time()
    s.c("tick unfreeze"), time.sleep(1.2)
    eis("twee stralen die elkaar raken botsen", rij("Bram") == TD["harten"] and rij("Anna") == TD["harten"] - 1 and a.zag("botsen", sinds), (rij("Anna"), rij("Bram")))
    # van het eiland vallen
    neer(s, b, AX + 28, 70, AZ), time.sleep(.5)
    eis("wie eraf valt staat meteen weer in de arena, een hart kwijt", rij("Bram") == TD["harten"] - 1 and abs(pos(s, "Bram")[1] - 91) < .6)
    # kikker
    neer(s, a, AX - 4.5, 91, AZ + 14.5), neer(s, b, AX + 5.5, 91, AZ + 14.5)
    s.c("scoreboard players set Bram wt.hart 1"), veilig()
    schiet(s, a, "Bram")
    eis("zonder harten ben je even een kikker", s.score("Bram", "kik") > 0 and maat(s, "Bram") < .1 and tel(s, "wt.kwaak") == 1 and "passed" in s.c("execute if entity @a[name=Bram,gamemode=adventure]"))
    eis("de schutter krijgt een punt", s.score("Anna", "punt") == 1 and s.score("Anna", "duel") == 1)
    b.tover(90.0, 0.0), time.sleep(.2)
    eis("een kikker kan niet toveren", tel(s, "wt.bol") == 0)
    eis("na drie tellen ben je weer mens, met alle harten", wacht(lambda: s.score("Bram", "kik") == 0, 5) and maat(s, "Bram") == 1 and rij("Bram") == TD["harten"] and tel(s, "wt.kwaak") == 0)
    eis("prestatie voor je eerste punt", wacht(lambda: heeft(s, "Anna", "duel1"), 4))
    eis("niemand verliest munten of spullen", munten(s, "Anna") == 1000 and aantal(s, "Bram", f"wt_stok:{s.score('Bram', 'stok')}") == 1 and "20.0f" in s.c("data get entity Bram Health"))
    # einde; de ander heeft ook een punt, maar minder
    s.c("scoreboard players set Anna wt.punt 2"), s.c("scoreboard players set Bram wt.punt 1")
    sinds = time.time()
    zet(s, "duel_tijd", 2), time.sleep(.6)
    eis("wie de meeste punten heeft wint", stand(s, "duel") == 4 and c.zag("wint het Toverduel met", sinds) and munten(s, "Anna") > 1000 and not s.score("Bram", "kik") and math.dist(pos(s, "Anna"), (AX + .5, 91.2, AZ + .5)) < 1.5, (munten(s, "Anna"), pos(s, "Anna")))
    eis("de verliezer krijgt een kip op zijn hoofd", tel(s, "wt.kipje") == 1)
    eis("daarna staat iedereen weer op het plein", wacht(lambda: stand(s, "duel") == 0, 9) and all(op_plein(s, n) and not s.score(n, "baan") for n in ("Anna", "Bram", "Chris")))
    eis("alles is opgeruimd", wacht(lambda: spoor(s) == 0, 5) and "forceloaded" not in s.c(f"execute in wt:leegte run forceload query {AX} {AZ}") and "no players" in s.c("bossbar get wt:duel players").lower(), (spoor(s), s.c("bossbar get wt:duel players")))
    # plotseling weg
    a.typ(f"trigger wt.menu set {du.NR_MEE}"), time.sleep(.3), b.typ(f"trigger wt.menu set {du.NR_MEE}"), time.sleep(.3)
    zet(s, "duel_tijd", 61), time.sleep(3.6)
    neer(s, a, AX - 4.5, 91, AZ + 14.5), neer(s, b, AX + 5.5, 91, AZ + 14.5)
    s.c("scoreboard players set Bram wt.hart 1"), s.c("scoreboard players set Bram wt.veilig 0")
    schiet(s, a, "Bram", wachten=.6)
    was = s.score("Bram", "kik")
    b.weg()
    eis("loopt de ander weg, dan is het duel netjes voorbij", was > 0 and wacht(lambda: stand(s, "duel") == 4, 3) and wacht(lambda: stand(s, "duel") == 0 and op_plein(s, "Anna"), 9), (was, stand(s, "duel")))
    b = Bot("Bram", s.poort)
    time.sleep(1)
    eis("wie als kikker wegging komt gewoon als mens terug op het plein", maat(s, "Bram") == 1 and not s.score("Bram", "baan") and op_plein(s, "Bram") and not s.score("Bram", "kik") and spoor(s) == 0, (maat(s, "Bram"), pos(s, "Bram"), spoor(s)))
    # (met de oefenpop erbij: die moet weg zijn voordat het veld uit het geheugen gaat, anders klaagt het serverlog)
    a.typ(f"trigger wt.menu set {du.NR_MEE}"), wacht(lambda: tel(s, "wt.pop") == 2, 4), a.typ("trigger wt.menu set 5"), time.sleep(.5)
    eis("stoppen kan altijd via het Toverboek", not s.score("Anna", "baan") and op_plein(s, "Anna") and stand(s, "duel") == 0)
    time.sleep(3)
    eis("en daarna staat het veld niet meer onnodig aan", "forceloaded" not in s.c(f"execute in wt:leegte run forceload query {AX} {AZ}"))
    # negen tegelijk: acht duelleren, de negende kijkt
    meer = [Bot(f"Speler{i}", s.poort) for i in range(7)]
    time.sleep(.5)
    for q in meer:
        s.c(STOK.format(q.naam))
    for q in (a, b, *meer):
        q.typ(f"trigger wt.menu set {du.NR_MEE}"), time.sleep(.25)
    zet(s, "duel_tijd", 61), time.sleep(.6)
    rij = [pos(s, q.naam) for q in (a, b, *meer[:6])]
    eis("acht kunnen er tegelijk duelleren, elk op een eigen plek; de negende mag kijken", sorted(s.score(q.naam, "did") for q in (a, b, *meer[:6])) == list(range(1, 9)) and min(math.dist(p, q) for i, p in enumerate(rij) for q in rij[:i]) > 9 and s.score("Speler6", "baan") == 8)
    for q in (a, b, c, *meer):
        q.weg()
    eis("iedereen weg: het spel ruimt zichzelf op", wacht(lambda: stand(s, "duel") == 0 and spoor(s) == 0, 5), (stand(s, "duel"), spoor(s)))


def draak(s):
    print("Drakenei")
    a, b = kies(s, "Anna", 1), Bot("Bram", s.poort)
    geen_fabriek(s, 1)
    s.c("kill @e[type=item_display,tag=wt.p1]"), zet_geld(s, "Anna", 1000)
    s.c(f"tp Anna {D.KNOP_DRAAK[0] + 1.9} 64 {D.KNOP_DRAAK[1] + .5}"), time.sleep(.5)
    sinds = time.time()
    a.loop((D.KNOP_DRAAK[0] + .5, 64.1, D.KNOP_DRAAK[1] + .5)), time.sleep(.6)
    eis("op de andere gouden knop stappen brengt je naar het drakenhol", s.score("Anna", "baan") == 7 and in_leegte(s, "Anna") and stand(s, "draak") == 1)
    eis("anderen horen het, maar blijven gewoon staan", b.zag(DE["begonnen"].strip(), sinds) and not s.score("Bram", "baan"))
    heel = len(draakmodel.DELEN) + 2 + len(dr.ei())
    eis("Oude Smook ligt op zijn goud, in een stuk", wacht(lambda: tel(s, "wt.draakje") == heel, 4), (tel(s, "wt.draakje"), heel))
    px, pz = E.PLEK
    z0 = pz + E.START_Z
    neer(s, a, px + .5, 91, z0 - 1.5), time.sleep(.3)
    eis("voor het begin blijf je achter de streep", pos(s, "Anna")[2] > z0)
    b.typ(f"trigger wt.menu set {dr.NR_MEE}"), time.sleep(.5)
    eis("een tweede speler kan erbij", s.score("Bram", "baan") == 7)
    zet(s, "dr_t", 1), time.sleep(.5)
    eis("de ronde begint terwijl hij slaapt", stand(s, "draak") == 2 and stand(s, "dr_fase") == 0)
    # een rots, een plek erachter en een open plek
    zie = lambda: (s.c("execute as Anna at @s run function wt:draak/kijk"), s.score("#zie", "tmp"))[1]
    fout = []
    zet(s, "dr_ft", 100000)
    kop = draakmodel.bek("midden")[1]
    oog = (E.DRAAK[0] + kop[0], E.DRAAK[1] + kop[2])
    for x, z, _ in E.ROTSEN:
        ver = math.hypot(x - oog[0], z - oog[1])       # aan de kant waar de draak niet is
        neer(s, a, px + x + .5 + 2.4 * (x - oog[0]) / ver, 91, pz + z + .5 + 2.4 * (z - oog[1]) / ver)
        if zie():
            fout.append((x, z))
    eis("achter elke rots kan hij je niet zien", not fout, fout)
    open_ = None
    for x, z in ((0, 20), (5, 19), (-2, 11), (3, 5), (-6, 12), (4, 20), (-4, 21)):
        neer(s, a, px + x + .5, 91, pz + z + .5)
        if zie():
            open_ = (x, z)
            break
    eis("op een open plek wel", open_ is not None)
    plek = (px + open_[0] + .5, 91, pz + open_[1] + .5)
    rots = (px + E.ROTSEN[2][0] + .5, 91, pz + E.ROTSEN[2][1] + 2.5)
    a.toetsen(vooruit=True), time.sleep(.6)
    eis("zolang hij slaapt mag je lopen", s.score("Anna", "snap") == 0 and math.dist(pos(s, "Anna"), plek) < .5)
    a.toetsen()
    neer(s, b, *rots)

    def wakker(tijd=80):
        zet(s, "dr_fase", 1), zet(s, "dr_ft", 1), time.sleep(.15), zet(s, "dr_ft", tijd)
        return stand(s, "dr_fase")
    eis("dan wordt hij wakker", wakker() == 2)
    b.toetsen(vooruit=True), time.sleep(1)
    eis("wie stilstaat ziet hij niet, wie achter een rots beweegt ook niet", s.score("Anna", "snap") == 0 and s.score("Bram", "snap") == 0 and math.dist(pos(s, "Anna"), plek) < .5)
    b.toetsen()
    sinds = time.time()
    zet(s, "dr_ft", 80), a.toetsen(links=True)
    eis("wie beweegt waar hij hem ziet is betrapt", wacht(lambda: s.score("Anna", "snap") > 0, 1) and a.zag(DE["betrapt"], sinds))
    a.toetsen()
    eis("hij spuwt vuur en je begint opnieuw, met een roetzwart hoofd", wacht(lambda: pos(s, "Anna")[2] > z0, 3) and item(s, "Anna", "armor.head", "wt_gek:1b") and not s.score("Bram", "snap"))
    eis("je gaat niet dood en verliest niets", "20.0f" in s.c("data get entity Anna Health") and munten(s, "Anna") == 1000)
    eis("daarna valt hij weer in slaap", wacht(lambda: stand(s, "dr_fase") == 0, 8))
    # botten kraken
    zet(s, "dr_ft", 2000)
    bot = next((x, z) for (x, y, z), q in E.grot().b.items() if y == E.Y and q.startswith("bone_block"))
    sinds = time.time()
    neer(s, a, px + bot[0] + .5, 91, pz + bot[1] + .5), a.toetsen(vooruit=True), time.sleep(.4), a.toetsen()
    eis("op een bot lopen maakt hem wakker", a.zag(DE["krak"], sinds) and stand(s, "dr_fase") in (1, 2), stand(s, "dr_fase"))
    # het ei
    for ronde in range(1, DE["rondes"] + 1):
        if ronde > 1:
            zet(s, "dr_t", 1), time.sleep(.4), zet(s, "dr_t", 1), time.sleep(.4)
        voor, sinds = munten(s, "Anna"), time.time()
        goed = stand(s, "draak") == 2 and stand(s, "dr_ronde") == ronde
        wie = a if ronde != 2 else b
        neer(s, wie, px + E.EI[0] + .5, 92, pz + E.EI[1] + 1.6), time.sleep(.4)
        eis(f"ronde {ronde}: wie bij het ei komt heeft het", goed and stand(s, "draak") == 3 and s.score(wie.naam, "punt") == (1 if ronde < 3 else 2) and a.zag(DE["heeft_ei"].strip(), sinds) and (munten(s, "Anna") > voor) == (wie is a), (goed, stand(s, "draak"), stand(s, "dr_ronde")))
    eis("prestatie voor je eerste ei", wacht(lambda: heeft(s, "Anna", "ei1"), 4))
    voor, sinds = munten(s, "Anna"), time.time()
    zet(s, "dr_t", 1), time.sleep(.6)
    eis("wie de meeste eieren heeft wint, en iedereen staat weer op het plein", stand(s, "draak") == 0 and b.zag("wint Drakenei met", sinds) and munten(s, "Anna") > voor and op_plein(s, "Anna") and op_plein(s, "Bram") and not s.score("Anna", "baan"), (stand(s, "draak"), b.zag("wint Drakenei met", sinds), voor, munten(s, "Anna"), pos(s, "Anna"), pos(s, "Bram")))
    eis("de draak en het ei zijn opgeruimd", wacht(lambda: spoor(s) == 0, 5) and "forceloaded" not in s.c(f"execute in wt:leegte run forceload query {px} {pz}"), spoor(s))
    eis("je gewone hoofd is terug", wacht(lambda: not item(s, "Anna", "armor.head", "wt_gek:1b"), 6))
    # tijd op, stoppen, weglopen
    a.typ(f"trigger wt.menu set {dr.NR_MEE}"), time.sleep(.5), zet(s, "dr_t", 1), time.sleep(.3)
    sinds = time.time()
    zet(s, "dr_t", 1), time.sleep(.4)
    eis("is de tijd op, dan volgt de volgende ronde", a.zag(DE["tijd_op"][:20], sinds) and stand(s, "draak") == 3 and (zet(s, "dr_t", 1), time.sleep(.3), stand(s, "dr_ronde"))[2] == 2)
    neer(s, a, px + E.STOP[0] + .5, 91.1, pz + E.STOP[1] - 2), time.sleep(.3), a.loop((px + E.STOP[0] + .5, 91.1, pz + E.STOP[1] + .5)), time.sleep(.5)
    eis("op de gouden knop stoppen brengt je terug en sluit het hol", op_plein(s, "Anna") and stand(s, "draak") == 0 and wacht(lambda: spoor(s) == 0, 3))
    a.typ(f"trigger wt.menu set {dr.NR_MEE}"), time.sleep(.5)
    a.weg(), b.weg()
    eis("plotseling weg: alles ruimt zichzelf op", wacht(lambda: stand(s, "draak") == 0 and spoor(s) == 0, 5))
    a = Bot("Anna", s.poort)
    time.sleep(1)
    eis("en je komt gewoon op het plein terug", op_plein(s, "Anna") and not s.score("Anna", "baan"))


def bijwerken(werk, jar, java, poort, oud):
    """Een wereld van de vorige versie krijgt de Speelpoort en de speelvelden erbij en verliest niets."""
    print("Bijwerken van een bestaande wereld")
    s = Server(werk, jar, java, poort, nieuw=True)
    shutil.copy(oud, s.map / "world" / "datapacks" / "Wizard_Tower_datapack.zip")
    s.start()
    s.installeer()
    a = kies(s, "Anna", 2)
    geen_fabriek(s, 2)
    s.c(STOK.format("Anna")), zet_geld(s, "Anna", 123_456_789_012)
    for i in range(3):
        s.c(f"scoreboard players set #t2.f1.m{i} wt.lvl {i + 1}")
    s.c("scoreboard players set Anna wt.ster 7"), s.c("scoreboard players set Anna wt.glim 4"), s.c("scoreboard players set Anna wt.hoeden 5"), s.c("scoreboard players set Anna wt.hoed 3")
    s.c("scoreboard players set Anna wt.dieren 4"), s.c("scoreboard players set Anna wt.dtel 1"), s.c("scoreboard players set Anna wt.dier 3")
    time.sleep(.5)
    s.c("scoreboard players set Anna wt.stralen 67")                       # alleen in versies die al stralen hadden
    gekocht = 67 if s.score("Anna", "stralen") == 67 else 3
    BEL = next(q for q in S["prestaties"] if q.get("beloning") == S["versieringen"][0]["id"])
    s.c(f"advancement grant Anna only wt:p/{BEL['id']}"), [s.c(f"scoreboard players set Anna wt.{k} {w}") for k, w in (("vlag", 1), ("licht", 7), ("deel", 11))]
    s.c("execute as Anna run function wt:speler/versier")
    vast = ("ster", "glim", "hoeden", "hoed", "stok", "stokken", "bezems", "toren", "vlag", "licht", "deel")
    voor, geld = [s.score("Anna", q) for q in vast], munten(s, "Anna")
    a.weg()
    s.stop()
    s.pak()
    s.start()
    try:
        eis("de speelvelden worden vanzelf gebouwd", wacht(lambda: stand(s, "spel_klaar") == 1, 60) and stand(s, "versie") == next(d["versie"] for d in (S, *S.values()) if isinstance(d, dict) and "versie" in d))
        for naam, teken, (x0, z0) in (("arena", D.arena(), D.ARENA), ("drakenhol", E.grot(), E.PLEK), ("doolhof", doolhofontwerp.tuin(), doolhofontwerp.PLEK), ("reuzenveld", reusontwerp.veld(), reusontwerp.PLEK)):
            steek = [q for q in teken.b.items() if not q[1].startswith(("light", "amethyst", "pointed", "azalea", "flowering"))][::331]
            s.c(f"execute in wt:leegte run forceload add {x0 - 32} {z0 - 48} {x0 + 31} {z0 + 47}"), time.sleep(1)
            mis = [(x, y, z, b) for (x, y, z), b in steek if "passed" not in s.c(f"execute in wt:leegte if block {x + x0} {y} {z + z0} {b.split('[')[0]}").lower()]
            s.c(f"execute in wt:leegte run forceload remove {x0 - 32} {z0 - 48} {x0 + 31} {z0 + 47}")
            eis(f"het {naam} staat er helemaal", not mis, (len(mis), len(steek), mis[:3]))
        eis("de Diepe Kluis wordt vanzelf uitgegraven", wacht(lambda: stand(s, "kluis_klaar") == 1, 30))
        steek = [q for q in kluisontwerp.alles().b.items() if q[1].split("[")[0] in ("rail", "powered_rail", "polished_blackstone_bricks", "gold_block", "deepslate_bricks", "air", "barrier")][::397]
        mis = [q for q in steek if "passed" not in s.c(f"execute if block {q[0][0]} {q[0][1]} {q[0][2]} {q[1].split('[')[0]}").lower()]
        eis("en klopt", len(steek) > 20 and not mis, (len(mis), len(steek), mis[:3]))
        eis("de Toverkaart staat er", tel(s, "wt.kaart") > 50, tel(s, "wt.kaart"))
        eis("de Speelpoort staat op het plein", tel(s, "wt.spelbord") == 5 and all("passed" in s.c(f"execute if block {x} 64 {z} light_weighted_pressure_plate").lower() for x, z in (D.KNOP_DUEL, D.KNOP_DRAAK)), tel(s, "wt.spelbord"))
        a = kies(s, "Anna", 2)
        time.sleep(1)
        eis("geld, sterren, hoeden, stok en toren zijn er nog", munten(s, "Anna") >= geld and [s.score("Anna", q) for q in vast] == voor, (munten(s, "Anna"), [s.score("Anna", q) for q in vast], voor))
        a.typ("trigger wt.menu set 4"), time.sleep(.5)
        eis("de versiering hangt er nog, en wat je verdiend had is ook in de winkel van jou", tel(s, "wt.v2") > 15 and (s.score("Anna", "sier") or 0) & 1, (tel(s, "wt.v2"), s.score("Anna", "sier")))
        eis("een familiar van eerst is er nog en kan nu groeien", s.score("Anna", "dier") == 3 and s.score("Anna", "dlvl") == 1 and s.score("Anna", "dieren") == 4, [s.score("Anna", q) for q in ("dier", "dlvl", "dieren")])
        eis("de niveaus ook", [s.score(f"#t2.f1.m{i}", "lvl") for i in range(3)] == [1, 2, 3])
        eis("wie al een stok had krijgt de lichtstraal en twee kleuren erbij, en gekochte stralen blijven", s.score("Anna", "spreuken") & waren.LICHT and bits(s, "Anna") == gekocht, bits(s, "Anna"))
        eis("het oude rek met gloeiende stokjes is weg uit de winkel", wacht(lambda: stand(s, "steeg_klaar") == 1, 20) and "passed" not in s.c("execute if entity @e[type=block_display,tag=wt.steeg,nbt={Glowing:1b}]").lower() and tel(s, "wt.rek") == 0 and tel(s, "wt.steeg") > 50)
        a.typ(f"trigger wt.menu set {du.NR_MEE}"), time.sleep(.6)
        eis("en kan meteen naar het Toverduel", s.score("Anna", "baan") == 6)
        a.weg()
        s.stop(), s.start()
        time.sleep(6)
        eis("na nog een herstart wordt niets opnieuw gebouwd of dubbel gezet", stand(s, "spel_klaar") == 1 and "forceloaded" not in s.c(f"execute in wt:leegte run forceload query {AX} {AZ}") and stand(s, "duel") == 0 and spoor(s) == 0)
        a = Bot("Anna", poort)
        time.sleep(1)
        eis("er staat nog steeds een Speelpoort", tel(s, "wt.spelbord") == 5, tel(s, "wt.spelbord"))
        proef_log(s, alles=False)
    finally:
        s.stop()
    klaar()


if __name__ == "__main__":
    if sys.argv[5] == "bijwerken":
        bijwerken(*sys.argv[1:4], int(sys.argv[4]), sys.argv[6])
    else:
        from proef_toveren import draai
        draai({"stralen": stralen, "duel": duel, "draak": draak})
