"""Alles wat door de lucht vliegt: papieren vogels, toverboeken, brievenuilen en de huisspoken. Ze draaien rondjes met hun neus vooruit."""
import math

from beeld import Beeld
from versierding import Ding


def vlucht(naam, romp, vleugel, midden, straal, start, rond, schaal, los, maat, slag, hel=14, dak=False, tik=10, om=0, **k):
    """Romp en vleugels apart; de vleugels klappen door ze van boven naar onder om te rekken."""
    op = [((0, 0, 0), (0, .05, 0)), ((3, 0, 0), (0, .25, 0))]
    op = op[om:] + op[:om]
    klap = [(a, b, (1, s, 1)) for (a, b), s in zip(op, slag[om:] + slag[:om])]
    gelijk = dict(kant=start, schaal=schaal, rond=rond, arm=(straal, 0, 0), stand=(0, 0, hel), dak=dak)
    return [Ding(naam, romp, midden, los=los, maat=maat, beweeg=(tik, op), **gelijk, **k), Ding(naam + "_v", vleugel, midden, beweeg=(tik, klap), **gelijk)]


def papiervogels():
    """Gevouwen vogels van tovenaarspapier."""
    uit = []
    for i, (kleur, r, y, rond) in enumerate((("papier", 3.6, 13.6, 24), ("stof_r", 4.4, 14.4, 22), ("papier", 2.8, 15.2, 28), ("stof_b", 4.0, 15.9, 24), ("stof_g", 3.2, 14.0, 26), ("stof_p", 4.7, 15.3, 20))):
        b = Beeld(zaad=160 + i, dicht=30, licht=4)
        b.vlak((.06, .0, .0), .95, .34, stof=kleur, y=90, x=0, z=-4), b.vlak((-.06, .0, .0), .95, .34, stof=kleur, y=90, z=-4)
        b.vlak((0, .14, .58), .55, .13, stof=kleur, y=90, x=0, z=32), b.vlak((0, .33, .84), .24, .09, stof="papier" if kleur != "papier" else "stof_z", y=90, z=-30)
        b.vlak((0, .16, -.58), .6, .16, stof=kleur, y=90, z=-28)
        v = Beeld(zaad=170 + i, dicht=30, licht=4)
        for k in (-1, 1):
            v.vlak((k * .38, .24, .02), .8, .62, stof=kleur, x=90, z=k * 32, y=k * 8), v.vlak((k * .86, .55, -.06), .42, .4, stof=kleur, x=90, z=k * 38, y=k * 14)
            v.vlak((k * .4, .262, .02), .78, .03, stof="papier", x=90, z=k * 32, y=k * 8)
        uit += vlucht(f"vogel{i}", b, v, (0, y, 17), r, 60 * i, rond, 1.6, "paper", 1.3, [1, -.55], om=i % 2)
    return uit


def boeken():
    """Boeken uit de verboden afdeling: ze klapperen met hun kaften en strooien letters rond."""
    uit = []
    for i, (kaft, r, y, start, rond) in enumerate((("leer_r", 4.3, 13.8, 0, 16), ("stof_b", 3.4, 15.0, 95, 20), ("stof_g", 4.6, 16.0, 190, 15), ("stof_p", 3.0, 14.3, 280, 22))):
        b = Beeld(zaad=180 + i, dicht=26)
        b.doos((0, -.03, 0), (.2, .08, 1.02), kaft), b.doos((0, .02, 0), (.14, .06, .94), "papier"), b.vlak((.0, -.3, .44), .07, .6, stof="stof_r", x=14)
        for z in (-.3, .3):
            b.doos((0, -.06, z), (.24, .05, .06), "goud")
        gelijk = dict(kant=start, schaal=1.9, rond=rond, arm=(r, 0, 0), stand=(-12, 0, 12))
        uit.append(Ding(f"boek{i}", b, (0, y, 17), los="written_book", maat=1.0, beweeg=(10, [((0, 0, 0), (0, 0, 0)), ((4, 0, 0), (0, .2, 0))]), rook=["particle enchant {0} .2 .1 .2 .6 2"], rookplek=(0, .2, 0), **gelijk))
        for k in (-1, 1):
            v = Beeld(zaad=190 + i, dicht=26)
            v.doos((k * .37, -.02, 0), (.72, .05, 1.06), kaft), v.doos((k * .35, .05, 0), (.66, .1, .96), "papier"), v.vlak((k * .35, .108, 0), .64, .94, f"v_bladzij{(i + (k > 0)) % 3}", x=-90, licht=7)
            v.vlak((k * .36, .17, .0), .64, .92, f"v_bladzij{(i + 1) % 3}", x=-90, z=k * 9, licht=7)
            for z in (-1, 1):
                v.doos((k * .68, -.02, z * .49), (.14, .07, .12), "goud")
            v.doos((k * .37, -.05, 0), (.3, .03, .3), "goud", y=45), v.doos((k * .37, -.07, 0), (.14, .03, .14), "gloed_p", y=45, licht=12)
            uit.append(Ding(f"boek{i}_{'lr'[k > 0]}", v, (0, y, 17), beweeg=(10, [((0, 0, k * 42), (0, 0, 0)), ((4, 0, k * -14), (0, .2, 0))]), **gelijk))
    return uit


def uilen():
    """Drie uilen die post brengen: een bruine, een sneeuwuil en een grijze."""
    uit = []
    for i, (veer, buik, r, y, start, rond) in enumerate((("veer_b", "papier", 11.9, 11.5, 20, 12), ("veer_w", "veer_w", 11.2, 14.5, 150, 14), ("veer_g", "was", 12.3, 13.0, 265, 11))):
        b = Beeld(zaad=200 + i, dicht=26)
        b.bol((0, 0, 0), .34, veer, (.95, .85, 1.35), lagen=6), b.bol((0, -.06, .05), .31, buik, (.9, .8, 1.25), lagen=5), b.bol((0, .16, .46), .29, veer, (1.05, .95, .9), lagen=6)
        for k in (-1, 1):
            b.rond((k * .125, .18, .69), .135, .05, buik, as_="z"), b.rond((k * .125, .18, .715), .08, .03, "gloed_g", as_="z", licht=8), b.rond((k * .125, .18, .735), .042, .02, "zwart", as_="z")
            b.doos((k * .17, .4, .44), (.07, .2, .09), veer, z=k * -24, x=-10), b.doos((k * .12, .32, .68), (.2, .06, .1), veer, z=k * 18)
            b.doos((k * .12, -.34, .12), (.07, .2, .07), "messing", x=-16)
            for q in (-1, 0, 1):
                b.doos((k * .12 + q * .045, -.45, .17), (.028, .05, .13), "hoorn", x=24)
        b.doos((0, .09, .75), (.065, .14, .09), "hoorn", x=18)
        for q in range(-2, 3):               # staart
            b.vlak((q * .07, .03, -.62), .15, .5, stof=veer, x=-82, z=0, y=0), b.vlak((q * .1, .0, -.72), .14, .42, stof=veer, x=-86, z=q * 9)
        b.doos((0, -.53, .2), (.72, .05, .46), "papier"), b.vlak((0, -.5, .2), .7, .44, stof="was", x=-90), b.rond((0, -.5, .2), .09, .05, "stof_r")           # de brief, met een lakzegel
        b.doos((.17, -.498, .2), (.4, .012, .02), "schors", y=33), b.doos((-.17, -.498, .2), (.4, .012, .02), "schors", y=-33)
        v = Beeld(zaad=210 + i, dicht=24)
        for k in (-1, 1):
            for q in range(5):               # slagpennen in een waaier
                v.vlak((k * (.95 + .07 * q - .03 * q * q), .5 - .03 * q, .05 - .15 * q), .78 - .05 * q, .2, stof=veer, x=90, z=k * 20, y=k * (-10 + 13 * q))
            v.vlak((k * .5, .28, -.06), .74, .6, stof=veer, x=90, z=k * 33), v.vlak((k * .5, .31, .06), .74, .34, stof=buik, x=90, z=k * 33), v.vlak((k * .9, .49, .1), .5, .2, stof=buik, x=90, z=k * 22, y=k * -8), v.vlak((k * .55, .36, .22), .9, .09, stof=veer, x=90, z=k * 31, y=k * -5)
        uit += vlucht(f"uil{i}", b, v, (0, y, 0), r, start, rond, 3.0, "feather", 2, [1, -.5], dak=True, om=i % 2, rook=["particle dust{{color:[1.,1.,1.],scale:.5}} {0} .3 .2 .3 0 1"], rookplek=(0, 0, -.8))
    return uit


def spoken():
    """De vier huisspoken. Ze zweven om de toren en soms gewoon dwars door de muur."""
    uit = []
    for i, (wie, r, y, start, rond) in enumerate((("heer", 11.6, 6.2, 0, 7), ("dame", 12.2, 8.6, 95, 6), ("ridder", 11.4, 11.0, 185, 8), ("kat", 12.0, 6.8, 280, 9))):
        b = Beeld(zaad=220 + i, dicht=16, licht=9)
        if wie == "kat":
            b.bol((0, .7, 0), .36, "spook", (.8, .85, 1.7), lagen=5), b.bol((0, 1.0, .68), .3, "spook", (1, .95, .95), lagen=5), b.pad([(0, .8, -.5), (0, 1.2, -.85), (0, 1.6, -.75), (0, 1.9, -.95)], .1, "spook", .04)
            for k in (-1, 1):
                b.doos((k * .18, 1.32, .66), (.14, .26, .08), "spook", z=k * -18), b.doos((k * .12, 1.05, .965), (.09, .1, .03), "zwart"), b.doos((k * .12, 1.06, .98), (.03, .08, .03), "gloed_gr", licht=15)
                for z in (-.38, .36):
                    b.pad([(k * .17, .55, z), (k * .18, .22, z + .06), (k * .15, -.05, z - .1)], .085, "spook", .02)
            b.doos((0, .95, .97), (.06, .04, .04), "zwart")
        else:
            for q in range(9):               # gewaad dat onderaan in flarden vervaagt
                h = math.radians(40 * q)
                x, z = math.cos(h), math.sin(h)
                lang = .55 + .25 * (q % 3)
                b.pad([(.34 * x, .9, .3 * z), (.44 * x, .35, .4 * z - .1), (.4 * x, -.1, .36 * z - .34), (.3 * x, -.1 - lang, .24 * z - .75)], .15, "spook", .04)
            b.kegel((0, .8, 0), .46, .27, .95, "spook", stappen=5), b.bol((0, 2.02, .04), .3, "spook", (.92, 1.1, .96), lagen=6)
            for k in (-1, 1):
                b.doos((k * .11, 2.06, .315), (.11, .13, .04), "zwart"), b.doos((k * .11, 2.06, .33), (.045, .06, .04), "gloed_b", licht=15)
                b.pad([(k * .28, 1.66, 0), (k * .55, 1.38, .22), (k * .5, 1.32, .68)], .12, "spook", .09), b.bol((k * .5, 1.32, .76), .1, "spook", lagen=4)
            b.doos((0, 1.88, .31), (.12, .1 if wie != "dame" else .05, .04), "zwart")
            if wie == "heer":                # hoge hoed, snor en zijn eigen hoofd onder controle
                b.rond((0, 2.3, .02), .46, .05, "stof_z"), b.rond((0, 2.56, .02), .28, .5, "stof_z"), b.rond((0, 2.38, .02), .29, .08, "stof_b"), b.pad([(-.22, 1.9, .3), (-.1, 1.95, .35), (0, 1.93, .36), (.1, 1.95, .35), (.22, 1.9, .3)], .035, "zilver")
                b.pad([(.5, 1.34, .8), (.5, .3, .95)], .03, "hout_d"), b.bol((.5, 1.42, .8), .06, "zilver", lagen=4)
            elif wie == "dame":              # lang haar, een kroontje en een kandelaar
                for q in range(-3, 4):
                    b.pad([(.09 * q, 2.28, -.1), (.12 * q, 1.8, -.34), (.16 * q, 1.2, -.5), (.2 * q, .7, -.8)], .09, "spook", .03)
                for q in range(5):
                    h = math.radians(-60 + 30 * q)
                    b.doos((.24 * math.sin(h), 2.4, .04 + .24 * math.cos(h)), (.06, .2, .05), "zilver")
                b.rond((.5, 1.42, .78), .11, .03, "zilver"), b.rond((.5, 1.56, .78), .04, .26, "was"), b.vlak((.5, 1.79, .78), .15, .24, "v_kaarsvlam", licht=15)
            else:                            # helm met pluim, kettingen
                b.bol((0, 2.08, .02), .34, "staal", (.95, 1.05, .98), lagen=6), b.doos((0, 2.1, .36), (.44, .13, .06), "zwart"), b.doos((0, 1.9, .36), (.07, .34, .1), "staal")
                for k in (-1, 1):
                    b.doos((k * .12, 2.1, .385), (.08, .06, .03), "gloed_b", licht=15), b.bol((k * .38, 1.66, 0), .2, "staal", lagen=4)
                    for q in range(5):
                        b.rond((k * .5, 1.18 - .13 * q, .76 + .02 * (q % 2)), .06, .035, "ijzer", as_=("x", "z")[q % 2], n=8)
                b.pad([(0, 2.42, .1), (0, 2.66, -.05), (0, 2.6, -.35), (0, 2.3, -.5)], .09, "stof_r", .04)
        op = [((4, 0, 0), (0, 0, 0)), ((-4, 0, 5), (0, .7, 0)), ((6, 8, 0), (0, .1, 0)), ((0, -8, -5), (0, .8, 0))]
        uit.append(Ding(f"spook_{wie}", b, (0, y, 0), start, 2.3 if wie != "kat" else 2.0, rond=rond, arm=(r, 0, 0), stand=(8, 0, 4), los="white_stained_glass", maat=2.2, dak=True, beweeg=(30, op[i:] + op[:i]), rook=["particle dust{{color:[.75,.95,1.],scale:.8}} {0} .3 .5 .3 0 1"], rookplek=(0, .4, -.5)))
    return uit
