"""De allerduurste versieringen, rond het dak: de nachttrein, het planetarium en de torendraak."""
import math

from beeld import Beeld, rot
from torenstijl import hoed
from versierding import Ding

STRAAL = 11.9                                # de rails lopen in een kring om de tovenaarshoed


def wielen(b, plekken, r=.34):
    for z in plekken:
        for k in (-1, 1):
            b.rond((k * .62, .1, z), r, .14, "ijzer", as_="x", n=12), b.rond((k * .68, .1, z), r * .72, .1, "zilver", as_="x", n=8), b.rond((k * .72, .1, z), .09, .1, "goud", as_="x")
            for q in range(4):
                b.doos((k * .735, .1, z), (.03, r * 1.3, .06), "ijzer", x=45 * q)


def locomotief():
    b = Beeld(zaad=230, dicht=14)
    b.doos((0, .42, 0), (1.25, .2, 4.6), "ijzer"), b.rond((0, 1.15, .75), .62, 2.7, "blauw", as_="z", n=12), b.rond((0, 1.15, 2.14), .56, .14, "ijzer", as_="z", n=12), b.rond((0, 1.15, 2.2), .4, .14, "zilver", as_="z", n=12), b.doos((0, 1.15, 2.3), (.2, .2, .05), "gloed_g", z=45, licht=15)
    for z in (-.4, .35, 1.1, 1.85):
        b.rond((0, 1.15, z), .65, .08, "goud", as_="z", n=12)
    b.rond((0, 1.95, 1.65), .2, .6, "ijzer", n=8), b.kegel((0, 2.2, 1.65), .2, .36, .4, "ijzer", stappen=3), b.rond((0, 2.62, 1.65), .38, .09, "goud")          # schoorsteen
    b.rond((0, 1.86, .8), .24, .3, "goud"), b.bol((0, 2.02, .8), .24, "goud", lagen=4), b.rond((0, 1.84, .05), .14, .26, "goud"), b.rond((0, 2.1, .05), .07, .3, "messing")
    b.doos((0, 1.3, -1.45), (1.36, 1.6, 1.5), "blauw"), b.doos((0, 2.2, -1.5), (1.66, .14, 1.9), "stof_z"), b.doos((0, 2.32, -1.5), (1.2, .14, 1.9), "stof_z")
    for k in (-1, 1):                        # cabine, stangen en lampen
        b.doos((k * .69, 1.55, -1.3), (.05, .7, .8), "gloed_g", licht=14), b.doos((k * .71, 1.55, -1.3), (.04, .74, .07), "goud"), b.doos((k * .71, 1.14, -1.3), (.05, .08, .9), "goud"), b.doos((k * .71, 1.96, -1.3), (.05, .08, .9), "goud"), b.doos((k * .7, .8, -1.45), (.04, .4, 1.3), "goud"), b.doos((k * .71, .8, -1.45), (.04, .28, 1.15), "blauw")
        b.doos((k * .78, .14, .3), (.05, .1, 2.5), "zilver"), b.rond((k * .7, .35, 1.75), .2, .7, "messing", as_="z"), b.doos((k * .5, .8, 2.25), (.22, .24, .16), "goud"), b.doos((k * .5, .8, 2.34), (.15, .16, .05), "gloed_g", licht=15)
        b.doos((k * .24, 1.6, -.69 + .0), (.3, .3, .03), "gloed_g", licht=14), b.pad([(k * .6, 1.45, -.6), (k * .66, 1.42, .6), (k * .55, 1.4, 2.0)], .03, "goud")
    for q in range(-3, 4):                   # baanschuiver
        b.doos((q * .17, .12, 2.55 - .05 * abs(q)), (.07, .1, .9), "rood", x=-40, y=q * 6)
    b.doos((0, .42, 2.34), (1.4, .22, .12), "rood")
    wielen(b, (-1.5, -.6, .3), .42), wielen(b, (1.35, 2.0), .28)
    return b


def wagon(nr, laatste):
    b = Beeld(zaad=231 + nr, dicht=14)
    b.doos((0, .42, 0), (1.25, .16, 4.3), "ijzer"), b.doos((0, .82, 0), (1.3, .66, 4.1), ("rood", "blauw", "groen")[nr]), b.doos((0, 1.76, 0), (1.3, .22, 4.1), ("rood", "blauw", "groen")[nr]), b.doos((0, 1.4, 0), (1.18, .6, 3.95), "gloed_g", licht=13)
    b.doos((0, 1.95, 0), (1.5, .16, 4.35), "stof_z"), b.doos((0, 2.07, 0), (1.05, .12, 4.3), "stof_z"), b.doos((0, 1.17, 0), (1.35, .07, 4.14), "goud"), b.doos((0, 1.66, 0), (1.35, .06, 4.14), "goud"), b.doos((0, .55, 0), (1.35, .07, 4.14), "goud")
    for k in (-1, 1):
        for q in range(7):
            b.doos((k * .62, 1.4, -2.0 + .667 * q), (.12, .56, .14), "hout_d")
        for q in (0, 2, 3, 5):               # de reizigers
            z = -1.67 + .667 * q
            b.doos((k * .6, 1.32, z), (.02, .22, .24), "zwart"), b.doos((k * .6, 1.5, z), (.02, .16, .14), "zwart"), b.doos((k * .6, 1.6, z), (.02, .05, .26), "zwart")
        b.doos((k * .66, .84, 0), (.04, .2, .9), "goud"), b.doos((k * .67, .84, 0), (.04, .12, .7), "zwart")
    for z in (-2.2, 2.2):
        b.doos((0, .45, z), (.2, .14, .5), "ijzer")
    if laatste:
        for k in (-1, 1):
            b.doos((k * .45, .8, -2.1), (.18, .18, .06), "gloed_r", licht=15)
        b.doos((0, .7, -2.35), (1.3, .5, .05), "goud"), b.doos((0, .7, -2.33), (1.15, .38, .06), "zwart")
    wielen(b, (-1.5, -.85, .85, 1.5), .3)
    return b


def nachttrein():
    """Een stoomtrein met drie wagons. Hij rijdt 's nachts zonder rails om je toren."""
    uit, s, hoek = [], 1.35, 33.5
    for i in range(4):
        b = locomotief() if i == 0 else wagon(i - 1, i == 3)
        rook = ["particle campfire_cosy_smoke {0} .05 .05 .05 .01 1", "particle end_rod {1} .5 .05 .6 .01 1"] if i == 0 else ["particle dust{{color:[1.,.85,.4],scale:.7}} {1} .4 .03 1.4 0 3"]
        uit.append(Ding(f"trein{i}", b, (0, 12.2, 0), 90 - hoek * i, s, rond=9, arm=(STRAAL, 0, 0), stand=(0, 0, 5), los="minecart" if i == 0 else "chest_minecart", maat=3.6, dak=True,
                        beweeg=(20, [((1.5, 0, 0), (0, 0, 0)), ((-1.5, 0, 0), (0, .12, 0))][::-1 if i % 2 else 1]), rook=rook, rookplek=((0, 2.9, 1.65), (0, -.3, 0))))
    return uit


def ring(b, straal, dik, breed, stof, n=24, streep=None):
    zij = 2 * straal * math.tan(math.pi / n) * 1.04
    for i in range(n):
        with b.groep((0, 0, 0), 0, 360 / n * i, 0):
            b.doos((0, 0, straal), (zij, breed, dik), stof)
            if streep and i % 2 == 0:
                b.doos((0, 0, straal + dik * .55), (.16, breed * .6, .05), streep, z=45, licht=14)


def hemelbol():
    """Een planetarium met een eigen zon. De planeten en de gouden ringen draaien echt."""
    plek, uit = (2.0, 38, 1.6), []
    b = Beeld(zaad=240, dicht=12, licht=15)
    b.bol((0, 0, 0), 1.35, "gloed_g", lagen=8, n=12)
    for i in range(16):                      # vlammen van de zon
        h, op = b.r.uniform(0, 360), b.r.uniform(-80, 80)
        with b.groep((0, 0, 0), op, h, 0):
            b.vlak((0, 1.55, 0), .9, 1.1, "v_vuur", y=b.r.uniform(0, 180), licht=15)
    uit.append(Ding("zon", b, plek, rond=6, los="shroomlight", maat=2.6, dak=True, rook=["particle dust{{color:[1.,.8,.3],scale:1.5}} {0} 1.4 1.4 1.4 0 4", "particle end_rod {0} 4 4 4 .01 2"]))
    for i, (r, stof, streep, kant, rond) in enumerate(((5.4, "goud", "gloed_b", ((0, 0, 24), (40, 0, 24)), 8), (4.75, "messing", None, ((66, 0, 0), (66, 0, 40)), -11), (4.15, "zilver", "gloed_p", ((20, 0, 78), (-20, 0, 78)), 14))):
        b = Beeld(zaad=241 + i, dicht=12)
        ring(b, r, .16, .5, stof, 24, streep)
        uit.append(Ding(f"ring{i}", b, plek, 40 * i, rond=rond, los=None, dak=True, beweeg=(80, [(kant[0], (0, 0, 0)), (kant[1], (0, 0, 0))])))
    for i, (r, straal, y, rond, start, soort) in enumerate(((2.3, .36, .2, 24, 0, "klei"), (3.2, .62, -.3, 16, 130, "aarde"), (6.6, .95, .5, 10, 240, "ring"), (7.9, .72, -.6, 7, 40, "blauw"))):
        b = Beeld(zaad=245 + i, dicht=16)
        if soort == "aarde":
            b.bol((0, 0, 0), straal, "water", lagen=7, n=12, licht=5), b.bol((0, 0, 0), straal * .8, "blauw", lagen=5, n=12)
            for _ in range(9):
                with b.groep((0, 0, 0), b.r.uniform(-50, 50), b.r.uniform(0, 360)):
                    b.doos((0, 0, straal * .93), (b.r.uniform(.25, .55), b.r.uniform(.2, .45), .12), "mos", z=b.r.uniform(0, 90))
            b.bol((1.1, .35, 0), .17, "was", lagen=4, licht=6)
        elif soort == "ring":
            b.bol((0, 0, 0), straal, "was", lagen=8, n=12)
            for y2 in (-.3, .12, .45):
                b.rond((0, y2, 0), straal * math.sqrt(1 - (y2 / straal) ** 2) * 1.03, .12, "messing", n=12)
            with b.groep((0, 0, 0), 24):
                for rr, st in ((1.5, "goud"), (1.78, "was"), (2.05, "messing")):
                    ring(b, rr, .24, .04, st, 16)
        else:
            b.bol((0, 0, 0), straal, soort if soort != "klei" else "klei", lagen=6, n=12)
            b.doos((.1, .2, straal * .9), (.2, .2, .1), "zwart" if soort == "klei" else "gloed_b", z=30)
        uit.append(Ding(f"planeet{i}", b, (plek[0], plek[1] + y, plek[2]), start, rond=rond, arm=(r, 0, 0), los=("heavy_core", "heart_of_the_sea", "slime_ball", "ender_pearl")[i], maat=1.6, dak=True, beweeg=(40, [((0, 0, 0), (0, -.3, 0)), ((0, 90, 8), (0, .3, 0)), ((0, 180, 0), (0, -.3, 0)), ((0, 270, -8), (0, .3, 0))])))
    return [d.groter(1.36, plek) for d in uit]


def slinger(hoog):
    """Punten van het drakenlijf: in een spiraal om de hoed omhoog, tot de nek loskomt en over de rand hangt."""
    uit = []
    for i in range(44):
        t = i / 43
        y, h = 4.6 + 11.6 * t ** 1.05, math.radians(-200 + 590 * t)
        r, bx, bz = hoed(y)
        r += .75 + .35 * math.sin(t * math.pi)
        uit.append((bx + r * math.sin(h), y, bz + r * math.cos(h)))
    return uit


def torendraak():
    """Een reusachtige groene draak ligt om je toren gekruld en bewaakt je goud."""
    b = Beeld(zaad=250, dicht=7)
    lijf = slinger(0)
    dik = lambda t: .16 + 1.3 * math.sin(min(1, t * 1.25) * math.pi * .62) ** 1.1 if t < .8 else 1.32 - 1.9 * (t - .8)
    n = len(lijf)
    for i, (p, q) in enumerate(zip(lijf, lijf[1:])):
        d, m = [v - u for u, v in zip(p, q)], [(u + v) / 2 for u, v in zip(p, q)]
        lang, r = math.hypot(*d), dik(i / (n - 1))
        with b.groep(m, 0, math.degrees(math.atan2(d[0], d[2]))):
            with b.groep((0, 0, 0), -math.degrees(math.asin(d[1] / lang))):
                for k in range(3):           # zeskant lijf, met buikplaten en een kam
                    b.doos((0, 0, 0), (r * 2, r * 1.16, lang + r * .5), "schub_g", z=60 * k)
                b.doos((0, -r * .86, 0), (r * 1.2, r * .5, lang * 1.02), "buik")
                if i % 1 == 0 and r > .3:
                    b.doos((0, r * 1.25, 0), (.18, r * .95, r * .8), "hoorn", x=-34)
                if r > .9 and i % 2:
                    for k in (-1, 1):
                        b.doos((k * r * .8, r * .72, 0), (.16, r * .5, r * .5), "hoorn", x=-34, z=k * -40)
    uit = [Ding("torendraak", b, (0, 0, 0), dak=True, los=[("green_concrete", q, 1.2 + 1.1 * math.sin(i / 11 * math.pi)) for i, q in enumerate(lijf[3::4])])]
    p = lijf[int(n * .62)]
    for k, naam, punt, kant in ((1, "l", lijf[int(n * .49)], 16), (-1, "r", lijf[int(n * .80)], -16)):     # de vleugels slaan langzaam open en dicht
        v = Beeld(zaad=251, dicht=8)
        schouder, elleboog, pols = (0, 0, 0), (k * 2.2, 1.7, -.3), (k * 3.6, 4.2, -.2)
        v.pad([schouder, elleboog, pols], .34, "schub_g", .2, n=8), v.pad([pols, (k * 3.5, 4.9, .2)], .12, "hoorn", .03)
        vingers = [(k * 9.0, 3.9, -.6), (k * 8.3, .9, -.7), (k * 6.2, -1.3, -.7), (k * 3.6, -2.0, -.5)]
        for f in vingers:
            v.pad([pols, tuple(a + (c - a) * .55 + (0, .45, 0)[j] for j, (a, c) in enumerate(zip(pols, f))), f], .15, "schub_g", .04)
        rij = [*vingers, (k * .3, -1.5, 0)]
        for f, g in zip(rij, rij[1:]):       # het vlies, in banen van de pols naar de rand
            for q in range(6):
                a, c = (tuple(u + (w - u) * (q + e) / 6 for u, w in zip(f, g)) for e in (0, 1))
                boog = .55 * math.sin((q + .5) / 6 * math.pi)
                eind = [(u + w) / 2 for u, w in zip(a, c)]
                wortel = pols if f is not vingers[3] else tuple(pols[j] + (elleboog[j] * .5 - pols[j]) * (q + .5) / 6 for j in range(3))
                dx, dy = eind[0] - wortel[0], eind[1] + boog - wortel[1]
                l = math.hypot(dx, dy)
                v.vlak((wortel[0] + dx / 2, wortel[1] + dy / 2, -.45 - .012 * q), math.dist(a, c) * 1.12, l, stof="vlies", z=math.degrees(math.atan2(dy, dx)) - 90)
        uit.append(Ding(f"draakvleugel_{naam}", v, (punt[0], punt[1] + .8 + .6 * k, punt[2]), kant, 1.05, dak=True, los=[("red_concrete", (k * (2 + 1.5 * q), 1.6 + .7 * q, 0), 1.7 - .2 * q) for q in range(4)], beweeg=(40, [((-8, k * 8, k * 4), (0, 0, 0)), ((-4, k * -4, k * 24), (0, .3, 0)), ((-6, k * 10, k * 12), (0, .1, 0)), ((-4, 0, k * 27), (0, .3, 0))])))
    c = Beeld(zaad=255, dicht=9)             # nek en kop, hangen naar voren over de dakrand
    nek = [(0, 2.3 * math.sin(i / 10 * math.pi * .93) - .055 * i, .94 * i) for i in range(11)]
    c.pad(nek, 1.3, "schub_g", 1.0, n=10)
    for i, (p, q) in enumerate(zip(nek, nek[1:])):
        helt, r = -math.degrees(math.atan2(q[1] - p[1], q[2] - p[2])), 1.3 - .03 * i
        with c.groep(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2), helt):
            c.doos((0, r + .25, 0), (.18, 1.15 - .05 * i, .8), "hoorn", x=-32), c.doos((0, -r * .86, 0), (1.3, .4, .9), "buik")
    uit.append(Ding("draakhals", c, lijf[-1], 8, 1.0, dak=True, beweeg=(60, [((0, 0, 0), (0, 0, 0)), ((-2, 0, 0), (0, .1, 0))])))
    from versiergevel import drakendelen
    kop, kaak = drakendelen("schub_g", "gloed_r", 256)
    o = tuple(a + c2 for a, c2 in zip(lijf[-1], rot(0, 8, 0) @ (0, nek[-1][1] + .1, nek[-1][2] - .2)))
    kijk = [((16, 0, 0), (0, 0, 0)), ((14, 26, 4), (0, .1, 0)), ((18, 22, 4), (0, 0, 0)), ((14, -24, -4), (0, .1, 0)), ((17, -20, -4), (0, 0, 0)), ((6, 0, 0), (0, .5, .2))]
    uit.append(Ding("draakkop", kop, o, 8, 2.05, dak=True, los="dragon_head", maat=4, beweeg=(60, kijk), rook=["particle smoke {0} .05 .05 .05 .01 1", "particle smoke {1} .05 .05 .05 .01 1"], rookplek=((.24, .5, 2.95), (-.24, .5, 2.95))))
    uit.append(Ding("draakkaak", kaak, o, 8, 2.05, dak=True, beweeg=(60, [((a[0] + h, a[1], a[2]), v) for (a, v), h in zip(kijk, (9, 9, 11, 9, 9, 34))]), fel=(5,), rookplek=(0, .2, 2.6)))
    return uit
