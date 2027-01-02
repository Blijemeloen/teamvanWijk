"""Versieringen aan de gevel, boven de ingang: klimop, portretten, een roosvenster, de Toverklok en een vuurspuwende drakenkop."""
import math

from beeld import Beeld
from versierding import Ding

Y, Z = 10.4, 12.6                            # het midden boven de deur, net voor de dakrand


def klimop():
    """Oude klimop met bloemen, die aan weerskanten van de deur omhoog kruipt."""
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=110 + k, dicht=18)
        for s in range(5):                   # de stengels slingeren naar boven en waaieren uit
            x, punten = k * (3.0 + .9 * s), []
            for i in range(7):
                punten.append((x + k * (.35 * math.sin(i * 1.1 + s * 2) + .11 * i * (s - 2)), .05 + i * (1.02 + .1 * (s % 3)), .12 + .07 * math.sin(i * 2 + s)))
            b.pad(punten, .085, "schors", .035)
            for i, (px, py, pz) in enumerate(punten):
                for j in range(4):
                    dx, dy = b.r.uniform(-.55, .55), b.r.uniform(-.5, .5)
                    b.vlak((px + dx, py + dy + .2, pz + .08 + .2 * b.r.random()), 1.15, 1.15, "v_klimop", x=b.r.uniform(-40, 5), y=b.r.uniform(-40, 40), z=b.r.uniform(-60, 60), schaduw=True)
                if (i + s) % 2 and i:
                    b.vlak((px + b.r.uniform(-.3, .3), py + .2, pz + .38), .5, .5, "v_bloem", x=-14, y=b.r.uniform(-25, 25), z=b.r.uniform(0, 90), licht=7)
        uit.append(Ding(f"klimop{'lr'[k > 0]}", b, (0, 1, 12.0), los=[("flowering_azalea_leaves", (5.6 * k, 1 + 1.9 * q, .4), 1.9 - .2 * q) for q in range(4)]))
    return uit


def lijst(b, breed, hoog, plaatje, stof="goud"):
    """Zware vergulde schilderijlijst met krullen in de hoeken."""
    w, h = breed / 2, hoog / 2
    b.doos((0, 0, -.08), (breed + .3, hoog + .3, .1), "hout_d")
    b.vlak((0, 0, .0), breed, hoog, plaatje, licht=9)
    for k in (-1, 1):
        b.doos((k * (w + .1), 0, .03), (.26, hoog + .34, .2), stof), b.doos((0, k * (h + .1), .03), (breed + .34, .26, .2), stof)
        b.doos((k * (w + .2), 0, .09), (.1, hoog + .5, .2), stof, z=0), b.doos((0, k * (h + .2), .09), (breed + .5, .1, .2), stof), b.doos((k * (w - .02), 0, .09), (.05, hoog, .1), stof), b.doos((0, k * (h - .02), .09), (breed, .05, .1), stof)
        for q in (-1, 1):
            b.doos((k * (w + .16), q * (h + .16), .12), (.42, .42, .22), stof, z=45), b.bol((k * (w + .16), q * (h + .16), .25), .11, stof, lagen=4)
            b.pad([(k * (w + .16), q * (h * .55), .2), (k * (w + .32), q * (h * .72), .2), (k * (w + .24), q * (h * .9), .2)], .05, stof, .03)
    b.bol((0, h + .34, .1), .2, stof, (1.5, 1, .7), lagen=4), b.pad([(-.5, h + .24, .1), (-.26, h + .46, .1), (0, h + .5, .1), (.26, h + .46, .1), (.5, h + .24, .1)], .055, stof)
    b.doos((0, -h - .13, .17), (.9, .2, .1), "messing")


def portretten():
    """Vier schilderijen die knipperen, om zich heen kijken en soms knipogen. Ze praten ook."""
    uit = []
    for i, (naam, x, y, s, kant) in enumerate((("tovenaar", -3.5, 10.6, 1.0, 6), ("heks", 3.5, 10.3, 1.0, -6), ("kater", -7.6, 9.3, .8, 12), ("dame", 7.6, 9.5, .8, -12))):
        b = Beeld(zaad=120 + i, dicht=18)
        with b.groep((0, 0, 0), 0, 0, (2, -2, -3, 2.5)[i]):
            lijst(b, 2.4, 3.0, f"v_schilder_{naam}", ("goud", "goud", "messing", "zilver")[i])
        for q in (-1, 1):                    # aan een ketting, aan niets
            b.pad([(q * .9, 1.8, -.06), (q * .45, 2.2, -.06), (0, 2.5, -.06)], .03, "ijzer")
        b.bol((0, 2.52, -.06), .09, "goud", lagen=4)
        uit.append(Ding(f"portret_{naam}", b, (x, y, Z), kant, s, los="painting", maat=2.4, beweeg=(40, [((0, 0, -1.2), (0, 0, 0)), ((0, 0, 1.2), (0, .1, 0))][::1 if i % 2 else -1]), praat=naam))
    return uit


def steunen(b, y=-2.0, breed=1.5, diep=3.2, stof="steen_d"):
    """Stenen balken naar achteren, zodat het werk aan de toren vastzit."""
    for k in (-1, 1):
        b.doos((k * breed, y, -diep / 2 - .1), (.5, .5, diep), stof), b.doos((k * breed, y - .36, -.5), (.4, .5, .9), stof, x=-30), b.doos((k * breed, y, .12), (.66, .66, .3), "steen")


def roosvenster():
    """Een rond kerkraam van glas-in-lood. Het gloeit van binnenuit."""
    b = Beeld(zaad=130, dicht=16)
    b.vlak((0, 0, .1), 4.7, 4.7, "v_roos", licht=15), b.rond((0, 0, -.12), 2.35, .2, "steen_d", as_="z", n=12)
    for i in range(24):                      # de rand van gehouwen stenen
        with b.groep((0, 0, 0), 0, 0, 15 * i):
            b.doos((0, 2.52, .05), (.7, .5, .6 + .08 * (i % 2)), "steen" if i % 2 else "steen_d"), b.doos((0, 2.84, .0), (.8, .18, .42), "steen")
            if i % 2 == 0:
                b.doos((0, 2.54, .4), (.16, .16, .08), "goud", z=45)
    for i in range(12):                      # fijn maaswerk voor het glas langs
        with b.groep((0, 0, 0), 0, 0, 30 * i + 15):
            b.doos((0, 1.55, .17), (.07, 1.5, .1), "steen"), b.doos((0, 2.2, .17), (.3, .07, .1), "steen", z=25), b.doos((0, 2.2, .17), (.3, .07, .1), "steen", z=-25)
    for i in range(12):
        with b.groep((0, 0, 0), 0, 0, 30 * i):
            b.doos((0, .8, .17), (.44, .08, .1), "steen")
    b.rond((0, 0, .2), .17, .16, "goud", as_="z", n=8)
    steunen(b)
    for k in (-1, 1):                        # torentjes ernaast
        b.doos((k * 3.05, -.6, -.1), (.55, 3.6, .55), "steen_d"), b.doos((k * 3.05, 1.25, -.1), (.72, .2, .72), "steen"), b.kegel((k * 3.05, 1.35, -.1), .32, .03, 1.5, "steen", stappen=6, n=4), b.bol((k * 3.05, 2.9, -.1), .12, "goud", lagen=4)
        b.doos((k * 3.05, -2.45, -.1), (.72, .2, .72), "steen"), b.kegel((k * 3.05, -3.3, -.1), .06, .3, .8, "steen", stappen=4, n=4)
        for y in (-1.6, .4):
            b.doos((k * 3.05, y, .2), (.16, .8, .06), "gloed_p", licht=12)
    return [Ding("roosvenster", b, (0, Y + .3, Z), los="magenta_stained_glass", maat=3, rook=["particle dust{{color:[.75,.5,1.],scale:.8}} {0} 2.2 2.2 .3 0 2", "particle dust{{color:[1.,.85,.4],scale:.7}} {1} 1.6 1. .5 0 2"], rookplek=((0, 0, .6), (0, -2.4, 1.0)))]


def toverklok():
    """Een grote klok met draaiende wijzers, tandwielen en een slinger. Niemand weet hoe laat het echt is."""
    b = Beeld(zaad=140, dicht=16)
    b.rond((0, 0, -.15), 2.35, .5, "hout_d", as_="z", n=12), b.vlak((0, 0, .13), 4.1, 4.1, "v_wijzerplaat", licht=10)
    for i in range(24):
        with b.groep((0, 0, 0), 0, 0, 15 * i):
            b.doos((0, 2.18, .06), (.6, .34, .42), "goud"), b.doos((0, 2.4, -.02), (.68, .16, .3), "messing")
            if i % 2 == 0:
                b.doos((0, 2.56, .0), (.2, .34, .18), "goud"), b.bol((0, 2.78, .0), .1, "gloed_b" if i % 4 == 0 else "goud", lagen=4, licht=12 if i % 4 == 0 else 0)
    steunen(b, -1.7, 1.9)
    b.doos((0, 2.95, -.1), (1.9, .34, .7), "hout_d"), b.kegel((0, 3.1, -.1), .8, .06, 1.9, "blauw", stappen=7, n=8), b.bol((0, 5.1, -.1), .18, "goud", lagen=5), b.doos((0, 5.4, -.1), (.08, .5, .08), "goud")      # hoedje
    for q in range(3):
        b.doos((.3 * (q - 1), 3.5 + .22 * q, .58 - .12 * q), (.16, .16, .04), "gloed_g", z=45, licht=10)
    for k in (-1, 1):                        # zuiltjes met een kristal
        b.rond((k * 2.75, -1.1, -.1), .17, 2.2, "messing", n=8), b.rond((k * 2.75, .05, -.1), .26, .12, "goud", n=8), b.rond((k * 2.75, -2.2, -.1), .26, .14, "goud", n=8), b.doos((k * 2.75, .45, -.1), (.24, .62, .24), "gloed_b", y=45, licht=14)
        b.pad([(k * 2.75, -1.9, -.1), (k * 2.3, -2.3, -.05), (k * 1.6, -2.45, 0)], .08, "messing", .05)
    uit = [Ding("klok", b, (0, Y + .2, Z), los="clock", maat=3.6)]
    for n, lang, breed, z, stappen, tik in (("groot", 1.62, .12, .3, 24, 10), ("klein", 1.05, .17, .24, 24, 60)):
        c = Beeld(zaad=141, dicht=20)
        c.doos((0, lang * .42, 0), (breed * .6, lang * .9, .05), "zwart"), c.doos((0, lang * .78, 0), (breed * 1.9, breed * 1.9, .05), "zwart", z=45), c.doos((0, lang * .78, .005), (breed * .9, breed * .9, .055), "gloed_b", z=45, licht=14), c.doos((0, lang * .98, 0), (breed * .9, breed * .9, .05), "zwart", z=45), c.doos((0, -lang * .14, 0), (breed * .8, lang * .2, .05), "zwart"), c.rond((0, 0, .02), breed * 1.1, .08, "goud", as_="z")
        uit.append(Ding(f"wijzer_{n}", c, (0, Y + .2, Z + z), beweeg=(tik, [((0, 0, -360 / stappen * i), (0, 0, 0)) for i in range(stappen)])))
    for i, (x, y, s, r) in enumerate(((-2.75, 1.75, 1.9, 1), (2.85, 1.5, 1.6, -1), (-1.5, 2.95, 1.25, -1))):
        c = Beeld(zaad=145 + i, dicht=16)
        for q in (-.07, 0, .07):
            c.vlak((0, 0, q), s, s, "v_tandwiel", schaduw=True)
        c.rond((0, 0, 0), .14 * s / 1.6, .26, "ijzer", as_="z")
        uit.append(Ding(f"tandwiel{i}", c, (x, Y + .2 + y, Z - .35 - .12 * i), beweeg=(20, [((0, 0, r * 45 * q), (0, 0, 0)) for q in range(8)])))
    c = Beeld(zaad=149, dicht=18)            # de slinger
    c.doos((0, -.95, 0), (.08, 1.9, .05), "messing"), c.rond((0, -1.9, 0), .42, .12, "goud", as_="z", n=12), c.rond((0, -1.9, .05), .28, .1, "blauw", as_="z", n=12), c.doos((0, -1.9, .12), (.2, .2, .04), "gloed_g", z=45, licht=13), c.kegel((0, -2.6, 0), .02, .08, .3, "goud", stappen=2, n=4)
    uit.append(Ding("slinger", c, (0, Y - 1.9, Z - .1), beweeg=(20, [((0, 0, -20), (0, 0, 0)), ((0, 0, 20), (0, 0, 0))])))
    return uit


def drakendelen(huid="schub_r", oog="gloed_g", zaad=151):
    """Kop en onderkaak van een draak; het scharnier zit in (0, 0, 0)."""
    k = Beeld(zaad=zaad, dicht=14)            # de bovenkant van de kop
    k.doos((0, .35, .35), (1.55, 1.05, 1.3), huid), k.doos((0, .42, 1.25), (1.2, .78, 1.0), huid, x=6), k.doos((0, .24, 2.05), (1.0, .6, 1.0), huid, x=5), k.doos((0, .2, 2.62), (.86, .5, .4), huid, x=10), k.doos((0, .86, .9), (.7, .2, 1.3), huid, x=12), k.doos((0, -.06, 1.6), (1.02, .1, 2.2), "buik", x=3), k.doos((0, .62, 1.9), (.2, .18, 1.3), huid, x=8)
    for q in (-1, 1):
        k.doos((q * .62, .58, 1.06), (.3, .24, .5), oog, z=q * -14, licht=15), k.doos((q * .76, .58, 1.1), (.04, .26, .09), "zwart", z=q * -14), k.doos((q * .6, .83, 1.0), (.5, .2, .9), huid, z=q * 16, x=10), k.doos((q * .72, .36, 1.0), (.34, .2, .8), huid, z=q * -20)
        k.doos((q * .24, .48, 2.72), (.22, .2, .24), huid, x=10), k.doos((q * .24, .47, 2.85), (.12, .11, .06), "zwart", x=10)
        k.pad([(q * .5, .8, .1), (q * .8, 1.25, -.5), (q * 1.0, 1.5, -1.3), (q * .92, 1.9, -2.0)], .22, "hoorn", .05, n=8)
        k.pad([(q * .75, .35, .0), (q * 1.15, .5, -.55), (q * 1.3, .72, -1.15)], .14, "hoorn", .03), k.pad([(q * .78, .0, .15), (q * 1.1, .0, -.35), (q * 1.25, .1, -.8)], .11, "hoorn", .03)
        for i in range(7):                   # tanden
            k.doos((q * (.5 - .016 * i), -.2, .85 + .3 * i), (.11, .32 - .03 * (i % 2) + .12 * (i == 5), .13), "bot", z=q * 6), k.doos((q * (.5 - .016 * i), -.38, .85 + .3 * i), (.06, .16, .07), "bot", z=q * 6)
        for i in range(3):
            k.doos((q * .95, .25 - .2 * i, -.1 - .1 * i), (.06, .1, .9), "hoorn", y=q * 32, x=-8 + 14 * i), k.doos((q * .98, .18 - .1 * i, -.05), (.04, .5, .7), "vlies", y=q * 32)
    for x in (-.2, .2):
        k.doos((x, -.18, 2.78), (.1, .26, .1), "bot")
    j = Beeld(zaad=zaad + 1, dicht=14)            # de onderkaak, scharniert achterin
    j.doos((0, -.1, 1.15), (1.05, .28, 2.2), huid), j.doos((0, -.24, 1.1), (.8, .16, 1.9), "buik"), j.doos((0, -.06, 2.3), (.74, .24, .4), huid, x=-10), j.doos((0, .06, 1.2), (.74, .08, 1.9), "leer_r"), j.doos((0, .13, 1.5), (.44, .1, 1.5), "leer_r", x=-6), j.doos((0, .1, .5), (.6, .3, .5), "gloed_g", licht=15)
    for q in (-1, 1):
        j.doos((q * .6, .0, .15), (.3, .6, .6), huid), j.pad([(q * .3, -.3, .7), (q * .36, -.65, .5), (q * .3, -.95, .2)], .08, "hoorn", .02)
        for i in range(6):
            j.doos((q * .44, .17, .8 + .3 * i), (.1, .28 + .1 * (i == 5), .12), "bot", z=q * -5)
    return k, j


def drakenkop():
    """De kop van een oeroude draak steekt uit de muur. Hij gromt en spuwt echt vuur."""
    b = Beeld(zaad=150, dicht=12)
    for i in range(14):                      # het gat in de muur, met losse stenen
        h = math.radians(360 / 14 * i)
        b.doos((2.15 * math.cos(h), 2.0 * math.sin(h), -.1 + .12 * (i % 3)), (1.0, .72, .9), ("steen_d", "steen", "mossteen")[i % 3], z=math.degrees(h) + 90 + b.r.uniform(-9, 9))
    steunen(b, -1.9, 1.5)
    nek = [(0, -.2, -1.2), (0, .25, 0), (0, .45, 1.0), (0, .3, 1.9)]
    b.pad(nek, 1.2, "schub_r", .92, n=8)
    for i, (x, y, z) in enumerate(((0, 1.45, -.2), (0, 1.55, .5), (0, 1.5, 1.2))):
        b.doos((0, y + .1, z), (.16, .8, .5), "hoorn", x=-32)
    for i in range(5):
        b.doos((0, -.75 - .02 * i, -.3 + .5 * i), (1.3, .3, .46), "buik", x=-4)
    k, j = drakendelen()
    plek, kopplek = (0, Y - .2, Z), (0, .35, 1.9)
    rust, til = ((6, 0, 0), (0, 0, 0)), ((-6, 0, 0), (0, .2, 0))
    stil = [rust, ((2, 14, 0), (0, .05, 0)), ((5, 16, 2), (0, 0, 0)), ((4, -14, 0), (0, 0, 0)), ((3, -16, -2), (0, .05, 0)), ((5, 2, 0), (0, 0, 0))]
    kop = [*stil, *stil, rust, til, ((0, 0, 0), (0, .1, .2)), ((2, 0, 0), (0, .1, .25))]
    hap = [10, 12, 10, 8, 10, 9] * 2 + [10, 20, 42, 40]
    kaak = [((a[0][0] + h, a[0][1], a[0][2]), a[1]) for a, h in zip(kop, hap)]
    hier = tuple(a + c for a, c in zip(plek, kopplek))
    return [Ding("drakennek", b, plek, los="red_nether_bricks", maat=2), Ding("drakenkop", k, hier, los="dragon_head", maat=3, beweeg=(20, kop)), Ding("drakenkaak", j, hier, beweeg=(20, kaak), rook=["particle smoke {0} .3 .1 .2 .01 2"], rookplek=(0, .2, 2.6), fel=(14, 15))]

