"""Proef van de reus uit De Leegte en het Levende Doolhof, op een echte server.

Gebruik: python3 tests/proef_reus.py <werkmap> <server.jar> <java> <poort> reus|weg|doolhof
"""
import math
import time

import proef  # eerst: die zet het pad naar de generator goed
import doolhof as DH
import doolhofontwerp as D
import reus as RE
import reusontwerp as R
import spelontwerp
from proef import Bot, eco, eis, munten, zet_geld
from proef_einde import geen_fabriek, heeft, in_leegte, wacht
from proef_etages import kies
from proef_extra import tel
from proef_spellen import STOK, neer, op_plein, stand, zet
from proef_toveren import draai, pos, straal_naar

S = eco.S
I, DO = S["reus"], S["doolhof"]
RX, RZ = R.PLEK
PX, PZ = D.PLEK
G = R.Y + 1
MEE, DMEE = f"trigger wt.menu set {RE.NR_MEE}", f"trigger wt.menu set {DH.NR_MEE}"
STOP = "trigger wt.menu set 5"
geladen = lambda s, x, z: "forceloaded" in s.c(f"execute in wt:leegte run forceload query {x} {z}") and "not" not in s.c(f"execute in wt:leegte run forceload query {x} {z}").lower()


def rustig(s):
    """De andere gebeurtenissen komen niet vanzelf tussendoor."""
    for q in ("ster_tijd", "glim_wacht", "spook_wacht", "rs_wacht"):
        zet(s, q, 99_999_999)


def mik(s, b, soort):
    """De bot kijkt naar het midden van een trefvlak van de reus en klikt."""
    import re
    d = s.c(f"data get entity @e[type=interaction,tag=wt.rv_{soort},limit=1] Pos")
    x, y, z = (float(v) for v in re.findall(r"(-?[\d.]+)d", d))
    h = float(re.findall(r"(-?[\d.]+)f", s.c(f"data get entity @e[type=interaction,tag=wt.rv_{soort},limit=1] height"))[0])
    s.c(f"scoreboard players set {b.naam} wt.wacht 0")
    b.tover(*straal_naar(s, b, x, y + h / 2, z))
    time.sleep(.5)


def aanval(s, k, tot):
    """Zet een aanval klaar en wacht tot hij op tik `tot` is."""
    zet(s, "rs_at", 0), zet(s, "rs_a", k)
    return wacht(lambda: stand(s, "rs_a") != k or stand(s, "rs_at") >= tot, 8)


def adem(s):
    zet(s, "rs_open", 0), zet(s, "rs_at", 99_999), zet(s, "rs_a", 0)


def reus(s):
    print("De reus")
    a, b, c = kies(s, "Anna", 1), kies(s, "Bram", 2), Bot("Chris", s.poort)
    geen_fabriek(s, 1, 2), rustig(s)
    s.c("kill @e[type=item_display,tag=wt.ster]")
    time.sleep(.5)
    eis("eerst staat er een oefenklare arena en is er geen reus", stand(s, "reus") == 0 and tel(s, "wt.rlijf") == 0)
    sinds = time.time()
    a.typ(MEE), time.sleep(.4)
    eis("is hij er niet, dan hoor je over hoeveel minuten hij komt", a.zag(I["wanneer"][:20], sinds) and not s.score("Anna", "baan"))
    # hij komt vanzelf, en wacht op het Spokenuur
    zet(s, "spook", 2), zet(s, "sp_t", 99_999), zet(s, "rs_wacht", 3), time.sleep(.5)
    eis("tijdens het Spokenuur komt de reus niet", stand(s, "reus") == 0 and stand(s, "rs_wacht") > 1000)
    zet(s, "spook", 0), zet(s, "rs_wacht", 3)
    sinds = time.time() - .1
    eis("hij komt vanzelf langs, en iedereen krijgt een uitnodiging", wacht(lambda: stand(s, "reus") == 1, 3) and time.sleep(.3) is None and all(q.zag(I["oproep_onder"][:25], sinds) for q in (a, b, c)))
    eis("maar niemand wordt zomaar meegenomen", not any(s.score(n, "baan") for n in ("Anna", "Bram", "Chris")))
    zet(s, "rs_t", 3)
    eis("doet niemand mee, dan gaat hij gewoon weer weg", wacht(lambda: stand(s, "reus") == 0, 3) and a.zag(I["niemand"][:20], sinds) and wacht(lambda: not geladen(s, RX, RZ), 5))
    # meedoen
    s.c("function wt:admin/reus_nu")
    sinds = time.time()
    a.typ(MEE), time.sleep(.4)
    eis("zonder toverstok hoor je dat je er een nodig hebt", not s.score("Anna", "baan") and a.zag(I["geen_stok"][:20], sinds))
    for n in ("Anna", "Bram", "Chris"):
        s.c(STOK.format(n))
    zet_geld(s, "Anna", 5000), zet_geld(s, "Bram", 5000)
    x, z = spelontwerp.KNOP_REUS
    s.c(f"tp Anna {x + 1.9} 64 {z + .5}"), a.wacht_op(x + 1.9, z + .5)
    a.loop((x + .5, 64.1, z + .5)), time.sleep(.4)
    eis("de knop bij de Speelpoort brengt je naar de reus", s.score("Anna", "baan") == RE.BAAN and in_leegte(s, "Anna"), pos(s, "Anna"))
    b.typ(MEE), c.typ(MEE), time.sleep(.5)
    per = I["leven_per_speler"]
    eis("met meer spelers is hij sterker", stand(s, "rs_max") == 3 * per and stand(s, "rs_hp") == 3 * per, stand(s, "rs_max"))
    eis("iedereen heeft een eigen nummer", len({s.score(n, "did") for n in ("Anna", "Bram", "Chris")}) == 3)
    eis("hij wordt klaargezet onder de rand", wacht(lambda: tel(s, "wt.rlijf") > 100, 5), tel(s, "wt.rlijf"))
    zet(s, "rs_t", 3)
    eis("dan klimt hij omhoog", wacht(lambda: stand(s, "reus") == 2, 3))
    eis("en begint het gevecht, met een balk voor zijn leven", wacht(lambda: stand(s, "reus") == 3, 9) and "3 player" in s.c("bossbar get wt:reus players").lower().replace("has ", ""), s.c("bossbar get wt:reus players"))
    adem(s)
    # schieten
    neer(s, a, RX + .5, G, RZ + 2.5, 180), neer(s, b, RX - 12.5, G, RZ + 10.5, 180), neer(s, c, RX + 12.5, G, RZ + 10.5, 180)
    hp = stand(s, "rs_hp")
    mik(s, a, "hart")
    eis("een straal op de dichte borst doet gewone schade", stand(s, "rs_hp") == hp - 1 and s.score("Anna", "raakt") == 1, (hp, stand(s, "rs_hp")))
    zet(s, "rs_open", 1), mik(s, a, "hart")
    eis("is zijn hart open, dan telt het drie keer", stand(s, "rs_hp") == hp - 1 - RE.KRIT and s.score("Anna", "raakt") == 1 + RE.KRIT, stand(s, "rs_hp"))
    adem(s)
    hp = stand(s, "rs_hp")
    s.c("scoreboard players set Anna wt.wacht 0"), a.tover(0.0, 0.0), time.sleep(.8)
    eis("mis is mis", stand(s, "rs_hp") == hp)
    # aanvallen
    harten = lambda: [s.score(n, "hart") for n in ("Anna", "Bram", "Chris")]
    veilig = lambda: [s.c(f"scoreboard players set {n} wt.{q}") for n in ("Anna", "Bram", "Chris") for q in (f"hart {RE.HARTEN}", "veilig 0", "snap 0")]
    veilig(), neer(s, a, RX + .5, G, RZ + R.KLAP_Z + 2, 180)
    aanval(s, 2, 26)
    eerst = harten()
    wacht(lambda: stand(s, "rs_at") >= 34, 3)
    eis("zijn vuist raakt alleen wie in de rode cirkel staat", eerst == [3, 3, 3] and harten() == [2, 3, 3], (eerst, harten()))
    eis("je verliest er geen echt leven of munten mee", "20.0f" in s.c("data get entity Anna Health") and munten(s, "Anna") >= 5000, (s.c("data get entity Anna Health"), munten(s, "Anna")))
    eis("na de klap gaat zijn hart open", wacht(lambda: stand(s, "rs_open") == 1, 3) and wacht(lambda: stand(s, "rs_open") == 0 and stand(s, "rs_a") == 0, 8))
    adem(s), veilig()
    neer(s, a, RX + .5, G, RZ + 4.5, 180), neer(s, b, RX - 6.5, G, RZ + 4.5, 180), neer(s, c, RX + 6.5, G, RZ + 4.5, 180)
    aanval(s, 4, 32)
    s.c(f"execute in wt:leegte run tp Bram {RX - 6.5} {G + 1.3} {RZ + 4.5}")                      # Bram hangt in de lucht, alsof hij springt
    for _ in range(60):
        b.pos = (RX - 6.5, G + 1.3, RZ + 4.5)
        time.sleep(.04)
    wacht(lambda: stand(s, "rs_golf") == 0, 6)
    eis("over de schokgolf kun je springen", harten() == [2, 3, 2], harten())
    adem(s), veilig()
    neer(s, a, RX + .5, G, RZ + 2.5), neer(s, b, RX - 12.5, G, RZ + 14.5), neer(s, c, RX + 12.5, G, RZ + 14.5)
    aanval(s, 5, 20)
    stenen = tel(s, "wt.rsteen")
    a.loop((RX + 5.5, RZ + 8.5))                          # Anna loopt weg, de anderen blijven staan
    wacht(lambda: stand(s, "rs_at") >= 42, 4)
    h = harten()
    eis("vallende rotsen raken wie blijft staan, niet wie wegloopt", stenen >= 3 and h[1] == 2 and h[2] == 2 and h[0] >= 2, (stenen, h))
    wacht(lambda: stand(s, "rs_a") == 0, 9), adem(s), veilig()
    s.c(f"execute in wt:leegte run tp Chris {RX + 40} 70 {RZ}"), time.sleep(.6)
    eis("wie eraf valt staat meteen weer op het veld", abs(pos(s, "Chris")[1] - G) < 1.5 and s.score("Chris", "hart") == 2, pos(s, "Chris"))
    s.c("scoreboard players set Chris wt.hart 1"), s.c("scoreboard players set Chris wt.veilig 0"), s.c("execute as Chris at @s run function wt:reus/au"), time.sleep(.3)
    hp = stand(s, "rs_hp")
    neer(s, c, RX + 3.5, G, RZ + 4.5, 180), mik(s, c, "hart")
    eis("zonder harten ben je even versuft en kun je niet schieten", s.score("Chris", "snap") > 0 and stand(s, "rs_hp") == hp, s.score("Chris", "snap"))
    eis("daarna doe je gewoon weer mee", wacht(lambda: s.score("Chris", "snap") == 0, 7) and s.score("Chris", "hart") == RE.HARTEN)
    # weggaan
    voor, maxi = stand(s, "rs_hp"), stand(s, "rs_max")
    c.typ(STOP), time.sleep(.5)
    eis("stoppen kan altijd; de reus wordt dan naar verhouding zwakker", op_plein(s, "Chris") and not s.score("Chris", "baan") and stand(s, "rs_max") == maxi - per and abs(stand(s, "rs_hp") / (maxi - per) - voor / maxi) < .02, (voor, maxi, stand(s, "rs_hp"), stand(s, "rs_max")))
    s.c(f"execute in wt:leegte run tp Bram {RX + R.STOP[0] + 3.5} {G} {RZ + R.STOP[1] + .5}"), b.wacht_op(RX + R.STOP[0] + 3.5, RZ + R.STOP[1] + .5), time.sleep(.2)
    b.loop((RX + R.STOP[0] + .5, G + .1, RZ + R.STOP[1] + .5)), time.sleep(.4)
    eis("op de stopknop stappen brengt je ook terug", op_plein(s, "Bram") and not s.score("Bram", "baan"), pos(s, "Bram"))
    b.typ(MEE), c.typ(MEE), time.sleep(.5)
    eis("tijdens het gevecht kun je er nog bij komen", s.score("Bram", "baan") == RE.BAAN and stand(s, "rs_max") == 3 * per, stand(s, "rs_max"))
    # winnen
    s.c(f"scoreboard players set Anna wt.raakt {I['minstens_raak']}"), s.c(f"scoreboard players set Bram wt.raakt {I['minstens_raak'] - 1}"), s.c("scoreboard players set Chris wt.raakt 20")
    neer(s, a, RX + .5, G, RZ + 2.5, 180), zet(s, "rs_open", 1), zet(s, "rs_hp", 2)
    sinds = time.time()
    mik(s, a, "hart")
    eis("de laatste treffer verslaat hem", wacht(lambda: stand(s, "reus") == 4, 2))
    eis("iedereen op de server hoort wie er gewonnen hebben", wacht(lambda: b.zag(I["bericht"][:20], sinds), 9))
    time.sleep(.3)
    eis("wie meevocht krijgt geld en een trofee", munten(s, "Anna") > 5000 and s.score("Anna", "trof") == 1)
    eis("wie nauwelijks raakte niet, maar verliest ook niets", 5000 <= munten(s, "Bram") < 5050 and not s.score("Bram", "trof"), (munten(s, "Bram"), s.score("Bram", "trof")))
    eis("wie nog geen toren heeft, houdt zijn trofee te goed", s.score("Chris", "trof") == 1 and c.zag(I["geen_toren"][:20], sinds))
    eis("de trofee staat bij de toren van Anna en niet bij die van Bram", s.score("#t1", "trof") == 1 and tel(s, "wt.v1") > 20 and not s.score("#t2", "trof") , tel(s, "wt.v1"))
    eis("prestatie voor je eerste reus", wacht(lambda: heeft(s, "Anna", "reus1"), 4) and not heeft(s, "Bram", "reus1"))
    eis("daarna staat iedereen weer op het plein en is alles weg", wacht(lambda: stand(s, "reus") == 0, 16) and time.sleep(.5) is None and all(op_plein(s, n) and not s.score(n, "baan") for n in ("Anna", "Bram", "Chris")) and sum(tel(s, q) for q in ("wt.rlijf", "wt.rding", "wt.rvlak")) == 0 and "no players" in s.c("bossbar get wt:reus players").lower())
    eis("het veld staat niet onnodig aan en de klok loopt weer", wacht(lambda: not geladen(s, RX, RZ), 5) and I["elke_minuten"] * 1200 - 400 < stand(s, "rs_wacht") <= I["elke_minuten"] * 1200, stand(s, "rs_wacht"))
    a.weg(), b.weg(), c.weg()


def weg(s):
    print("De reus: de trofee verhuist mee, de tijd is op, en plotseling weg")
    a, b = kies(s, "Anna", 1), kies(s, "Bram", 2)
    geen_fabriek(s, 1, 2), rustig(s)
    for n in ("Anna", "Bram"):
        s.c(STOK.format(n))
    s.c("scoreboard players set Anna wt.trof 1"), s.c("execute as Anna at @s run function wt:speler/versier"), time.sleep(.4)
    eis("de trofee staat bij de toren", s.score("#t1", "trof") == 1 and tel(s, "wt.v1") > 20, tel(s, "wt.v1"))
    a.weg(), time.sleep(.6)
    eis("ga je weg, dan is de trofee ook weg bij de toren", not s.score("#t1", "trof") and tel(s, "wt.v1") == 0, (s.score("#t1", "trof"), tel(s, "wt.v1")))
    a = kies(s, "Anna", 5)
    eis("en hij staat bij de toren die je daarna kiest", wacht(lambda: s.score("#t5", "trof") == 1 and tel(s, "wt.v5") > 20, 3), tel(s, "wt.v5"))
    rustig(s)
    # de tijd is op, en plotseling weg
    s.c("function wt:admin/reus_nu"), a.typ(MEE), b.typ(MEE), time.sleep(.6), zet(s, "rs_t", 2)
    wacht(lambda: stand(s, "reus") == 2, 3), zet(s, "rs_t", 5), wacht(lambda: stand(s, "reus") == 3, 3), adem(s)
    b.weg(), time.sleep(.5)
    eis("valt iemand van de server, dan gaat het gevecht door", stand(s, "reus") == 3 and stand(s, "rs_n") == 1)
    b = Bot("Bram", s.poort)
    time.sleep(1)
    eis("en die staat bij terugkomst op het plein", op_plein(s, "Bram") and not s.score("Bram", "baan"), pos(s, "Bram"))
    geld, trof = munten(s, "Anna"), s.score("Anna", "trof")
    s.c("scoreboard players set Anna wt.raakt 30")
    sinds = time.time()
    zet(s, "rs_t", 2)
    eis("is de tijd op, dan zakt hij weg en krijg je toch iets voor de moeite, maar geen trofee", wacht(lambda: stand(s, "reus") == 5, 2) and time.sleep(.4) is None and munten(s, "Anna") > geld and s.score("Anna", "trof") == trof, (geld, munten(s, "Anna")))
    eis("en is alles weer opgeruimd", wacht(lambda: stand(s, "reus") == 0, 8) and time.sleep(.5) is None and op_plein(s, "Anna") and tel(s, "wt.rlijf") + tel(s, "wt.rvlak") + tel(s, "wt.rding") == 0)
    s.c("function wt:admin/reus_nu"), a.typ(MEE), time.sleep(.6), zet(s, "rs_t", 2), wacht(lambda: stand(s, "reus") == 2, 3), zet(s, "rs_t", 5), wacht(lambda: stand(s, "reus") == 3, 3)
    a.weg()
    eis("gaat iedereen weg, dan stopt het vanzelf", wacht(lambda: stand(s, "reus") == 0, 3) and time.sleep(.5) is None and tel(s, "wt.rlijf") + tel(s, "wt.rvlak") == 0)
    b.weg()


def doolhof(s):
    print("Het Levende Doolhof")
    a, b = kies(s, "Anna", 1), kies(s, "Bram", 2)
    geen_fabriek(s, 1, 2), rustig(s)
    s.c("kill @e[type=item_display,tag=wt.ster]")
    for n in ("Anna", "Bram"):
        s.c(STOK.format(n)), zet_geld(s, n, 1000)
    V = D.Y + 1
    hoek = lambda k: (PX + .5 + D.vak(D.HOEKEN[k])[0], PZ + .5 + D.vak(D.HOEKEN[k])[1])
    sinds = time.time()
    x, z = spelontwerp.KNOP_DOOLHOF
    s.c(f"tp Anna {x + 1.9} 64 {z + .5}"), a.wacht_op(x + 1.9, z + .5)
    a.loop((x + .5, 64.1, z + .5)), time.sleep(.6)
    eis("je kunt alleen het doolhof in", s.score("Anna", "baan") == DH.BAAN and in_leegte(s, "Anna") and stand(s, "dool") == 1)
    eis("de ander krijgt een uitnodiging en blijft gewoon staan", b.zag(DO["begonnen"].strip()[:20], sinds) and not s.score("Bram", "baan"))
    eis("je staat in een hoek", min(math.dist(pos(s, "Anna")[::2], hoek(k)) for k in range(4)) < 1, pos(s, "Anna"))
    eis("de gouden beker staat in het midden", wacht(lambda: tel(s, "wt.dbeker") == 1, 5))
    b.typ(DMEE), time.sleep(.5)
    eis("met z'n tweeën begin je elk in een eigen hoek", s.score("Bram", "baan") == DH.BAAN and math.dist(pos(s, "Anna"), pos(s, "Bram")) > 20)
    start = pos(s, "Anna")
    neer(s, a, PX + .5, V, PZ + 8.5), time.sleep(.3)
    eis("voor de bel kun je nog niet weg", math.dist(pos(s, "Anna"), start) < 2.5 and stand(s, "dool") == 1, pos(s, "Anna"))
    zet(s, "dl_t", 3)
    eis("dan gaat de bel", wacht(lambda: stand(s, "dool") == 2, 3))
    # de heggen: welke staan er echt?
    def heggen():
        uit = set()
        for i, w in enumerate(D.BANEN):
            for r in w:
                x, z, dx, dz, _ = D.heg(r)
                open_ = "passed" in s.c(f"execute in wt:leegte if block {PX + x} {V} {PZ + z} air").lower() and "passed" in s.c(f"execute in wt:leegte if block {PX + x + dx - 1} {V + D.HOOG - 1} {PZ + z + dz - 1} air").lower()
                if open_:
                    uit.add(w)
                break
        return uit
    zet(s, "dl_s", 99_999)
    nu = stand(s, "dl_z")
    eis("de heggen staan precies volgens het plan", heggen() == set(D.STAND[nu if nu < len(D.STAPPEN) else 2 * len(D.STAPPEN) - nu]), nu)
    # in de weg staan
    op, dicht = D.STAPPEN[nu] if nu < len(D.STAPPEN) else D.STAPPEN[2 * len(D.STAPPEN) - 1 - nu][::-1]
    x, z, dx, dz, _ = D.heg(dicht[0][0])
    s.c(f"execute in wt:leegte run tp Bram {PX + x + dx / 2} {V} {PZ + z + dz / 2}"), time.sleep(.2)
    zet(s, "dl_s", 3)
    eis("de heggen schuiven", wacht(lambda: stand(s, "dl_m") >= 0, 3) and wacht(lambda: stand(s, "dl_m") == -1, 5) and stand(s, "dl_z") != nu)
    time.sleep(.3)
    zet(s, "dl_s", 99_999)
    q = pos(s, "Bram")
    eis("wie in de weg staat wordt opzij geduwd, niet ingegroeid", all("passed" in s.c(f"execute in wt:leegte if block {math.floor(q[0])} {V + h} {math.floor(q[2])} air").lower() for h in (0, 1)), q)
    na = stand(s, "dl_z")
    wil = set(D.STAND[na if na < len(D.STAPPEN) else 2 * len(D.STAPPEN) - na])
    eis("en staan daarna weer precies goed", heggen() == wil and wil & set(op) == set(op))
    # snoeien
    w = next(w for w in D.BANEN if w not in wil)
    x, z, dx, dz, _ = D.heg(w[0])
    langs_x = dx > dz
    mx, mz = PX + x + dx / 2, PZ + z + dz / 2
    neer(s, a, mx if langs_x else mx - 2, V, mz - 2 if langs_x else mz)
    gat = lambda: "passed" in s.c(f"execute in wt:leegte if block {math.floor(mx)} {V + 1} {math.floor(mz)} air").lower()
    was = gat()
    s.c("scoreboard players set Anna wt.wacht 0"), a.tover(*straal_naar(s, a, mx, V + 1.5, mz)), time.sleep(.5)
    eis("met je toverstok snoei je een heg weg", not was and gat() and s.score("Anna", "schw") == DO["snoeien"] - 1, (was, gat(), s.score("Anna", "schw")))
    s.c("scoreboard players set Anna wt.schw 0")
    s.c("scoreboard players set Bram wt.wacht 0")
    zet(s, "dl_s", 3), wacht(lambda: stand(s, "dl_m") >= 0, 3), wacht(lambda: stand(s, "dl_m") == -1, 5), time.sleep(.2), zet(s, "dl_s", 99_999)
    na = stand(s, "dl_z")
    eis("bij de volgende keer schuiven groeit de gesnoeide heg weer dicht", heggen() == set(D.STAND[na if na < len(D.STAPPEN) else 2 * len(D.STAPPEN) - na]))
    w = next(w for w in D.BANEN if w not in set(D.STAND[na if na < len(D.STAPPEN) else 2 * len(D.STAPPEN) - na]))
    x, z, dx, dz, _ = D.heg(w[0])
    langs_x, mx, mz = dx > dz, PX + x + dx / 2, PZ + z + dz / 2
    neer(s, a, mx if langs_x else mx - 2, V, mz - 2 if langs_x else mz)
    s.c("scoreboard players set Anna wt.wacht 0"), a.tover(*straal_naar(s, a, mx, V + 1.5, mz)), time.sleep(.5)
    eis("op is op", not gat() and s.score("Anna", "schw") == 0)
    s.c(f"execute in wt:leegte run tp Anna {PX + 60} 120 {PZ}"), time.sleep(.5)
    eis("buiten het doolhof komen kan niet", abs(pos(s, "Anna")[0] - PX) < D.HALF + 1 and pos(s, "Anna")[1] < V + 2, pos(s, "Anna"))
    # winnen
    sinds = time.time()
    neer(s, a, PX + .5, V, PZ + 5.5), a.wacht_op(PX + .5, PZ + 5.5), a.loop((PX + .5, PZ + 2.4)), time.sleep(.4)
    eis("wie bij de beker is wint", stand(s, "dool") == 3 and s.score("Anna", "dool") == 1 and not s.score("Bram", "dool") and b.zag("vond de gouden beker", sinds), stand(s, "dool"))
    eis("de winnaar krijgt geld, de ander verliest niets", munten(s, "Anna") >= 1000 + 25 * DO["prijs_winnaar"] and 1000 <= munten(s, "Bram") < 1025, (munten(s, "Anna"), munten(s, "Bram")))
    eis("je snelste tijd wordt bewaard", (s.score("Anna", "dtijd") or 0) > 0 and a.zag(DO["record"][:12], sinds))
    eis("prestatie voor je eerste beker", wacht(lambda: heeft(s, "Anna", "dool1"), 4))
    eis("daarna staat iedereen weer op het plein", wacht(lambda: stand(s, "dool") == 0, 9) and time.sleep(.4) is None and all(op_plein(s, n) and not s.score(n, "baan") for n in ("Anna", "Bram")))
    eis("alles is opgeruimd", wacht(lambda: tel(s, "wt.dool") == 0, 3) and "no players" in s.c("bossbar get wt:dool players").lower() and wacht(lambda: not geladen(s, PX, PZ), 5), tel(s, "wt.dool"))
    # de tijd is op
    time.sleep(.5)
    b.typ(DMEE), time.sleep(.6), zet(s, "dl_t", 3), wacht(lambda: stand(s, "dool") == 2, 3), zet(s, "dl_t", 3)
    sinds = time.time() - 1
    eis("is de tijd op, dan wint niemand", wacht(lambda: stand(s, "dool") == 3, 3) and time.sleep(.3) is None and b.zag(DO["niemand"][:20], sinds) and not s.score("Bram", "dool") and wacht(lambda: stand(s, "dool") == 0 and op_plein(s, "Bram"), 6))
    # stoppen en wegvallen
    a.typ(DMEE), b.typ(DMEE), time.sleep(.6), zet(s, "dl_t", 3), wacht(lambda: stand(s, "dool") == 2, 3)
    b.typ(STOP), time.sleep(.4)
    eis("stoppen kan altijd via het Toverboek, de ander speelt door", op_plein(s, "Bram") and not s.score("Bram", "baan") and s.score("Anna", "baan") == DH.BAAN and stand(s, "dool") == 2)
    a.weg()
    eis("is iedereen weg, dan gaat het doolhof dicht", wacht(lambda: stand(s, "dool") == 0 and tel(s, "wt.dool") == 0, 4))
    a = Bot("Anna", s.poort)
    time.sleep(1)
    eis("wie weer inlogt staat op het plein", op_plein(s, "Anna") and not s.score("Anna", "baan"), pos(s, "Anna"))
    a.weg(), b.weg()


if __name__ == "__main__":
    draai({"reus": reus, "weg": weg, "doolhof": doolhof})
