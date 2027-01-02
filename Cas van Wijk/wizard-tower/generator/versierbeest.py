"""De dure tuinversieringen: waterspuwers, een reuzenschaakspel, de Mopperwilg en de slapende hond met drie koppen."""
import math

from beeld import Beeld
from versierding import Ding


def waterspuwers():
    """Stenen monsters met vleugels, op een zuil. Ze spugen water en hun ogen gloeien."""
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=31, dicht=22)
        b.doos((0, .14, 0), (1.9, .28, 1.9), "steen_d"), b.doos((0, .36, 0), (1.6, .18, 1.6), "steen"), b.doos((0, 1.3, 0), (1.2, 1.75, 1.2), "steen_d"), b.doos((0, 2.24, 0), (1.5, .2, 1.5), "steen"), b.doos((0, 2.42, 0), (1.8, .18, 1.8), "steen_d")
        for x in (-1, 1):
            for z in (-1, 1):
                b.doos((x * .58, 1.3, z * .58), (.16, 1.7, .16), "steen")
        b.doos((0, 1.35, .61), (.62, .62, .06), "steen", z=45), b.bol((0, 1.35, .62), .16, "gloed_p", lagen=4, licht=10)
        with b.groep((0, 2.5, 0)):
            b.doos((0, .55, -.1), (.66, .78, .62), "steen", x=28), b.doos((0, .92, .12), (.78, .62, .58), "steen", x=14)
            for q in (-1, 1):                # poten, klauwen en vleugels
                b.doos((q * .42, .36, -.02), (.3, .62, .66), "steen", x=-16), b.doos((q * .44, .1, .28), (.26, .2, .5), "steen_d")
                b.pad([(q * .42, 1.05, .2), (q * .5, .62, .46), (q * .36, .12, .62)], .12, "steen", .09), b.doos((q * .36, .07, .7), (.24, .14, .28), "steen_d")
                for i in range(3):
                    b.doos((q * .36 + (i - 1) * .08, .05, .88), (.05, .08, .16), "hoorn", x=18), b.doos((q * .44 + (i - 1) * .08, .06, .58), (.05, .08, .16), "hoorn", x=18)
                with b.groep((q * .3, 1.12, -.22), 0, q * 34, q * -12):
                    b.pad([(0, 0, 0), (q * .35, .75, -.12), (q * .85, 1.25, -.22)], .07, "steen_d", .05), b.pad([(q * .85, 1.25, -.22), (q * .9, 1.48, -.2)], .05, "hoorn", .02)
                    for i, (x, y, l, d) in enumerate(((1.12, .78, 1.05, 24), (.86, .6, 1.12, 12), (.56, .45, 1.0, 2))):
                        b.doos((q * x, y, -.22 + .02 * i), (.34, l, .05), "steen", z=q * d), b.doos((q * (x + .16), y + .04, -.2 + .02 * i), (.05, l * 1.04, .07), "steen_d", z=q * d)
            with b.groep((0, 1.34, .38), 12):
                b.doos((0, .1, 0), (.54, .5, .5), "steen"), b.doos((0, .02, .34), (.4, .24, .36), "steen"), b.doos((0, -.2, .28), (.34, .1, .36), "steen_d", x=22), b.doos((0, -.09, .36), (.3, .08, .3), "zwart"), b.doos((0, .14, .52), (.2, .12, .1), "steen_d")
                for q in (-1, 1):
                    b.doos((q * .15, .17, .26), (.13, .08, .04), "gloed_p", z=q * 20, licht=15), b.doos((q * .16, .27, .25), (.24, .09, .14), "steen_d", z=q * 20)
                    b.pad([(q * .2, .3, -.05), (q * .34, .56, -.16), (q * .3, .82, -.3)], .08, "hoorn", .03), b.pad([(q * .26, .12, -.05), (q * .5, .24, -.16)], .09, "steen", .03)
                    b.doos((q * .13, -.07, .5), (.05, .14, .05), "bot"), b.doos((q * .1, -.15, .46), (.04, .1, .04), "bot")
            b.pad([(0, .3, -.4), (.3 * k, .1, -.75), (.7 * k, .12, -.62), (.86 * k, .3, -.3)], .09, "steen", .04), b.doos((.88 * k, .42, -.2), (.2, .2, .05), "steen_d", z=45)
        uit.append(Ding(f"waterspuwer{'lr'[k > 0]}", b, (5.6 * k, 1, 14.6), 0, los="chiseled_stone_bricks", maat=1.4, rook=["particle falling_water {0} .03 .03 .03 0 6", "particle splash {1} .18 .05 .18 0 8"], rookplek=((0, 3.66, 1.0), (0, .3, 1.5))))
    return uit


def voet(b, stof, rand):
    b.rond((0, .14, 0), 1.0, .28, stof, n=12), b.rond((0, .32, 0), .88, .12, rand, n=12), b.kegel((0, .38, 0), .82, .44, .5, stof, stappen=5, n=12, macht=.7)


def reuzenschaak():
    """Een wit paard en een zwarte koning, twee keer zo groot als jij."""
    b = Beeld(zaad=41, dicht=18)
    voet(b, "marmer", "goud"), b.rond((0, .95, 0), .56, .1, "goud", n=12)
    nek = [(0, .95, -.1), (0, 1.5, -.22), (0, 2.1, -.2), (0, 2.65, .0)]
    for i, (p, q) in enumerate(zip(nek, nek[1:])):
        b.doos(tuple((u + v) / 2 for u, v in zip(p, q)), (.62 - .07 * i, math.dist(p, q) * 1.22, .98 - .13 * i), "marmer", x=math.degrees(math.atan2(q[2] - p[2], q[1] - p[1])))
    b.doos((0, 1.35, .28), (.5, .75, .4), "marmer", x=-14)
    with b.groep((0, 2.78, .1), 24):
        b.doos((0, .02, .12), (.5, .54, .6), "marmer"), b.doos((0, -.05, .58), (.38, .38, .5), "marmer", x=4), b.doos((0, -.1, .86), (.34, .3, .16), "marmer"), b.doos((0, -.27, .4), (.28, .12, .62), "marmer", x=-6)
        b.doos((0, -.2, .9), (.28, .03, .1), "zwart")
        for q in (-1, 1):
            b.doos((q * .252, .1, .24), (.02, .11, .15), "zwart", x=-14), b.doos((q * .25, .18, .24), (.05, .05, .24), "goud", x=-14), b.doos((q * .13, -.06, .945), (.07, .07, .02), "zwart")
            b.doos((q * .17, .4, -.06), (.12, .32, .14), "marmer", x=-12, z=q * -10)
            b.doos((q * .2, -.06, .62), (.03, .44, .06), "goud"), b.doos((q * .262, .0, .1), (.02, .06, .74), "goud", x=8)
        b.doos((0, .15, .62), (.42, .05, .06), "goud")
    for i in range(9):                       # manen
        t = i / 8
        b.doos((0, 3.18 - 1.95 * t, -.3 - .28 * math.sin(t * 2.6)), (.2, .36, .3), "goud" if i % 2 else "marmer", x=-34 + 26 * t)
    c = Beeld(zaad=42, dicht=18)
    voet(c, "obsidiaan", "zilver"), c.kegel((0, .88, 0), .46, .3, 1.35, "obsidiaan", stappen=7, n=12, macht=.6), c.rond((0, 2.26, 0), .5, .1, "zilver", n=12), c.rond((0, 2.38, 0), .42, .14, "obsidiaan", n=12), c.rond((0, 2.48, 0), .46, .06, "zilver", n=12)
    c.kegel((0, 2.5, 0), .32, .5, .62, "obsidiaan", stappen=5, n=12), c.rond((0, 3.15, 0), .52, .08, "zilver", n=12)
    for i in range(8):                       # kroon
        with c.groep((0, 3.22, 0), 0, 45 * i):
            c.doos((0, .08, .44), (.16, .26, .1), "zilver", x=10), c.doos((0, .26, .47), (.1, .1, .08), "gloed_p", z=45, licht=10)
    c.bol((0, 3.25, 0), .38, "obsidiaan", (1, .6, 1), lagen=5, n=12), c.doos((0, 3.72, 0), (.13, .56, .12), "zilver"), c.doos((0, 3.78, 0), (.42, .13, .12), "zilver"), c.doos((0, 3.78, 0), (.18, .18, .16), "gloed_p", z=45, licht=12)
    hup = [((0, 0, 0), (0, 0, 0))] * 6 + [((0, 12, 0), (0, .5, 0)), ((0, 24, 0), (0, 0, 0))] + [((0, 24, 0), (0, 0, 0))] * 6 + [((0, 12, 0), (0, .5, 0)), ((0, 0, 0), (0, 0, 0))]
    return [Ding("schaakpaard", b, (-7, 1, 15.2), 22, 1.35, los="quartz_pillar", maat=2, beweeg=(10, hup)), Ding("schaakkoning", c, (7, 1, 15.2), -10, 1.35, los="crying_obsidian", maat=2, beweeg=(10, hup[7:] + hup[:7]))]


def mopperwilg():
    """Een chagrijnige oude boom die met zijn takken zwaait. Niet aanraken!"""
    b = Beeld(zaad=51, dicht=14)
    b.kegel((0, 0, 0), 1.25, .78, 1.1, "schors", stappen=4, n=8, macht=.55), b.kegel((0, 1.05, 0), .8, .95, 1.5, "schors", stappen=5, n=8), b.kegel((0, 2.5, 0), .98, 1.12, .7, "schors", stappen=3, n=8)
    for i in range(7):                       # wortels
        h = math.radians(360 / 7 * i + 12)
        x, z = math.cos(h), math.sin(h)
        b.pad([(x * .7, .75, z * .7), (x * 1.25, .32, z * 1.25), (x * 1.75, .16, z * 1.7), (x * 2.1, -.04, z * 2.2)], .24, "schors", .08)
    with b.groep((0, 1.75, .78)):            # het gezicht: een frons, gloeiende ogen, een neus en een bozige mond
        for q in (-1, 1):
            b.doos((q * .34, .26, .1), (.36, .26, .1), "zwart", z=q * 8), b.doos((q * .32, .24, .15), (.17, .15, .06), "gloed_r", z=45, licht=14), b.doos((q * .36, .46, .17), (.56, .2, .24), "schors_d", z=q * 26)
            b.doos((q * .44, .04, .1), (.34, .14, .14), "schors_d", z=q * -14), b.doos((q * .33, -.52, .12), (.34, .13, .16), "schors_d", z=q * 30)
        b.pad([(0, .32, .1), (0, .08, .34), (0, -.1, .4)], .13, "schors", .18), b.doos((0, -.4, .08), (.8, .24, .12), "zwart")
        for i in range(-3, 4):
            b.doos((i * .11, -.33 - .02 * abs(i), .14), (.06, .13, .05), "bot", z=i * 6)
    for h, op, l in ((40, 50, .9), (160, 56, .8), (275, 48, .9)):                       # dikke afgeknotte takken
        with b.groep((0, 3.05, 0), 0, h):
            b.pad([(0, 0, .55), (0, .35, 1.0), (0, .8, 1.25)], .32, "schors", .2)
    for i in range(6):
        b.bol((.55 * math.cos(i * 1.05), 3.15 + .1 * (i % 2), .55 * math.sin(i * 1.05)), .42, "schors_d", lagen=4, n=8)
    uit = [Ding("mopperwilg", b, (-7.4, 1, 15.4), 20, 1.25, los="pale_oak_log", maat=2.5)]
    slag = [[((0, 0, 0), (0, 0, 0)), ((-8, 14, 4), (0, 0, 0)), ((4, -6, 0), (0, 0, 0)), ((38, -34, -10), (0, -.1, .3)), ((20, 30, 8), (0, 0, .2)), ((-6, 4, 0), (0, 0, 0))], [((0, 0, 0), (0, 0, 0)), ((6, -10, 5), (0, 0, 0)), ((-6, 8, -5), (0, 0, 0)), ((0, 14, 3), (0, 0, 0))],
            [((4, 0, -4), (0, 0, 0)), ((-5, 12, 4), (0, 0, 0)), ((6, -8, 0), (0, 0, 0)), ((-2, -14, 6), (0, 0, 0))]]
    for n, h in enumerate((20, 140, 262)):   # drie bossen zweepdunne takken, elk met hun eigen zwaai
        c = Beeld(zaad=52 + n, dicht=12)
        for i in range(9):
            a, op = -52 + 13 * i + c.r.uniform(-4, 4), (1.5, 2.3, 1.1)[i % 3]
            with c.groep((0, 0, 0), 0, a):
                ver = 1.5 + .35 * (i % 3)
                punten = [(0, .2, .35), (0, op * .7, ver * .55), (0, op, ver), (0, op * .72, ver * 1.35), (0, op * .15, ver * 1.55), (0, -.55, ver * 1.6)]
                c.pad(punten, .15, "schors", .035)
                for j, (p, q) in enumerate(zip(punten[2:], punten[3:])):
                    for s in (0, 1):
                        m = [(u + v) / 2 for u, v in zip(p, q)]
                        c.vlak((.02, m[1] - .15, m[2]), .5 - .06 * j, math.dist(p, q) * 1.25, "v_wilg", y=90 * s + 20, x=(-28, -10, 0)[j] * (1 - s), z=(-28, -10, 0)[j] * -s)
        uit.append(Ding(f"wilgtak{n}", c, (-7.4, 1 + 3.2 * 1.25, 15.4), 20 + h, 1.25, beweeg=(10, slag[n])))
    d = Beeld(zaad=58, dicht=20)             # aan de andere kant: een waarschuwing, en wat er van de vorige bezoeker over is
    d.doos((-.55, .9, 0), (.16, 1.9, .16), "hout", z=3), d.doos((.55, .85, 0), (.16, 1.8, .16), "hout", z=-4), d.doos((0, 1.45, .1), (1.9, .95, .1), "planken", z=-4)
    d.vlak((0, 1.45, .165), 1.8, .86, "v_bord", z=-4)
    d.pad([(-1.0, .07, 1.0), (.25, .1, 1.35)], .06, "hout_d"), d.pad([(.5, .08, 1.1), (1.15, .16, .85)], .06, "hout_d")
    for i in range(7):
        d.pad([(1.15, .16, .85), (1.5 + .05 * i, .08 + .03 * (i % 3), .45 + .1 * i)], .035, "pompoen_st", .02)
    return uit + [Ding("wilgbord", d, (6.3, 1, 14.6), -14, 1.1, los="oak_sign", maat=1.6)]


def hondenkop(b, oor=0, oog="zwart"):
    """Kop van de hond; oorsprong is waar hij aan de nek vastzit, de snuit wijst naar +z."""
    b.doos((0, .1, .38), (.92, .82, .86), "vacht_z"), b.doos((0, .36, .5), (.74, .36, .62), "vacht_z", x=14), b.doos((0, -.06, 1.05), (.58, .42, .72), "vacht_z", x=4), b.doos((0, .04, 1.36), (.42, .2, .26), "vacht_b"), b.doos((0, .1, 1.5), (.3, .2, .12), "zwart")
    b.doos((0, -.3, .9), (.46, .14, .86), "vacht_z", x=4), b.doos((0, -.225, .98), (.38, .03, .7), "leer_r", x=4)
    for q in (-1, 1):
        b.doos((q * .3, -.2, 1.12), (.12, .3, .56), "vacht_z", x=4), b.doos((q * .22, -.3, 1.36), (.07, .17, .07), "bot"), b.doos((q * .16, -.27, 1.4), (.05, .09, .05), "bot"), b.doos((q * .27, .27, .8), (.22, .06 if oog == "zwart" else .11, .12), oog, z=q * -6, licht=0 if oog == "zwart" else 14), b.doos((q * .27, .33, .81), (.28, .09, .16), "vacht_z", z=q * 10)
        b.doos((q * .5, .42, .18), (.14, .58, .4), "vacht_z", z=q * (34 + oor), x=-8), b.doos((q * .66, .18, .2), (.12, .44, .36), "vacht_b", z=q * (14 + oor), x=-8)


def waakhond():
    """Een reusachtige hond met drie koppen. Hij slaapt, maar de middelste kop houdt soms een oogje in het zeil."""
    b = Beeld(zaad=61, dicht=12)
    b.bol((0, 1.0, -1.5), 1.28, "vacht_z", (1.02, .86, 1.12), lagen=7, n=12), b.bol((0, 1.05, .0), 1.32, "vacht_z", (1.12, .88, 1.05), lagen=7, n=12), b.doos((0, .95, -.7), (2.3, 1.7, 1.7), "vacht_z"), b.doos((0, 1.72, -.6), (1.2, .5, 2.6), "vacht_z", x=3)
    for i in range(9):                       # borstelige rug
        b.doos((.1 * (-1) ** i, 2.12 - .03 * (i - 3) ** 2 * .6, .9 - .42 * i), (.16, .42, .34), "stof_z", x=-38, z=8 * (-1) ** i)
    for q in (-1, 1):
        b.bol((q * 1.15, .72, -1.9), .78, "vacht_z", (.7, .95, 1.15), lagen=5, n=8), b.doos((q * 1.25, .2, -1.15), (.5, .38, 1.1), "vacht_z"), b.doos((q * 1.25, .17, -.5), (.56, .32, .4), "vacht_b")
        b.bol((q * 1.15, .85, .4), .62, "vacht_z", (.7, 1.1, .95), lagen=5, n=8), b.doos((q * 1.0, .24, 1.5), (.52, .44, 2.0), "vacht_z"), b.doos((q * 1.0, .2, 2.5), (.62, .38, .5), "vacht_b")
        for i in (-1, 0, 1):
            b.doos((q * 1.0 + i * .19, .1, 2.78), (.1, .12, .18), "hoorn", x=14), b.doos((q * 1.25 + i * .17, .09, -.28), (.09, .1, .15), "hoorn", x=14)
    b.pad([(0, 1.0, -2.6), (.5, .5, -3.3), (1.3, .26, -3.4), (2.0, .22, -2.8), (2.2, .2, -2.0)], .26, "vacht_z", .1, n=8)
    for q in (-1, 0, 1):                     # drie nekken met een ketting
        n = [(q * .5, 1.35, .7), (q * .95, 1.35 + .35 * (q == 0), 1.25), (q * 1.28, 1.05 + .55 * (q == 0), 1.75)]
        b.pad(n, .56, "vacht_z", .46, n=8)
    with b.groep((0, 1.35, .95), 18):
        for i in range(14):
            h = math.radians(360 / 14 * i)
            b.doos((1.24 * math.cos(h), .78 * math.sin(h), .05 * (i % 2)), (.34, .15, .12) if i % 2 else (.3, .14, .2), "goud", z=math.degrees(h) + 90)
    adem = [((0, 0, 0), (0, 0, 0)), ((-1.6, 0, 0), (0, .06, 0))]
    plek, kant, s = (7.6, 1, 15.6), -22, 1.0
    uit = [Ding("waakhond", b, plek, kant, s, los="black_wool", maat=3, beweeg=(40, adem))]
    draai = lambda x, z: (x * math.cos(math.radians(kant)) + z * math.sin(math.radians(kant)), -x * math.sin(math.radians(kant)) + z * math.cos(math.radians(kant)))
    slaapt = lambda y, k: [((14, y, k), (0, 0, 0)), ((11, y, k), (0, .05, 0))]
    wakker = [((10, 0, 0), (0, 0, 0)), ((7, 0, 0), (0, .05, 0)), ((10, 0, 0), (0, 0, 0)), ((-14, -34, 6), (0, .55, .1)), ((-12, 36, -6), (0, .6, .1)), ((-10, 8, 14), (0, .5, .1)), ((10, 0, 0), (0, 0, 0)), ((7, 0, 0), (0, .05, 0))]
    for i, (x, y, z, st) in enumerate(((-1.36, .78, 1.85, slaapt(-16, -5)), (0, 1.58, 1.95, wakker), (1.36, .78, 1.85, slaapt(18, 6)))):
        c = Beeld(zaad=65 + i, dicht=16)
        hondenkop(c, (0, -16, 8)[i], "gloed_g" if i == 1 else "zwart")
        dx, dz = draai(x, z)
        uit.append(Ding(f"hondenkop{i}", c, (plek[0] + dx * s, plek[1] + y * s, plek[2] + dz * s), kant, s, beweeg=(40 if i != 1 else 30, st)))
    d = Beeld(zaad=69, dicht=18)             # zijn etensbak en een kluif
    d.kegel((0, 0, 0), 1.0, .8, .55, "blauw", stappen=3, n=12), d.rond((0, .56, 0), .86, .08, "zilver", n=12), d.rond((0, .57, 0), .72, .08, "leer", n=12), d.vlak((0, .3, .955), 1.3, .42, "v_hap", x=-20)
    with d.groep((.1, .78, 0), 0, 28, 9):
        d.rond((0, 0, 0), .13, 1.5, "bot", as_="x")
        for q in (-1, 1):
            for w in (-1, 1):
                d.bol((q * .78, .0, w * .14), .19, "bot", lagen=4)
    with d.groep((1.5, .12, .8), 0, -35):
        d.rond((0, 0, 0), .1, 1.1, "bot", as_="x")
        for q in (-1, 1):
            for w in (-1, 1):
                d.bol((q * .58, .0, w * .11), .15, "bot", lagen=4)
    return uit + [Ding("etensbak", d, (-6.6, 1, 15), 14, 1.1, los="cauldron", maat=1.2)]
