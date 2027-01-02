"""Versieringen voor de tuin bij je toren: van een pompoenenveldje tot een slapende hond met drie koppen.

Elke functie geeft een rij Dingen terug. Maten in blokken vanaf het midden van de toren: voorkant is +z, de grond is y = 1,
het pad ligt op x = -3..3 en links en rechts daarvan is gras (x = 4..11, z = 13..18).
"""
import math

from beeld import Beeld
from versierding import Ding


def pompoen(b, plek, straal, draai=0, gezicht=False, ribben=10):
    """Een pompoen van ribben die van onder naar boven om het hart buigen."""
    x, y, z = plek
    with b.groep((x, y + straal * .76, z), 0, draai, b.r.uniform(-6, 6)):
        dik = straal * 2.05 * math.sin(math.pi / ribben)
        for i in range(ribben):
            with b.groep((0, 0, 0), 0, 360 / ribben * i + 180 / ribben):
                for k in range(5):
                    u, v = (math.radians(-78 + 156 * (k + q) / 5) for q in (0, 1))
                    p, q = ((straal * .24 + straal * .6 * math.cos(w), straal * .74 * math.sin(w)) for w in (u, v))
                    m, lang = (u + v) / 2, math.dist(p, q)
                    breed = dik * (.42 + .58 * math.cos(m))
                    b.doos((0, (p[1] + q[1]) / 2, (p[0] + q[0]) / 2), (breed, lang * 1.16, straal * .3), "pompoen", x=-math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) * -1, dicht=16 / max(breed, .05), recht=True)
        b.rond((0, straal * .5, 0), straal * .42, straal * .2, "pompoen", n=8)
        b.pad([(0, straal * .68, 0), (straal * .03, straal * .95, 0), (straal * .2, straal * 1.18, straal * .05)], straal * .13, "pompoen_st", straal * .08)
        if gezicht:
            for k in (-1, 1):
                b.doos((k * straal * .36, straal * .2, straal * .93), (straal * .26, straal * .26, .03), "gloed_g", z=45, licht=13)
            b.doos((0, -.02, straal * 1.0), (straal * .14, straal * .14, .03), "gloed_g", z=45, licht=13)
            for i in range(-3, 4):
                b.doos((i * straal * .15, -straal * (.34 - .03 * abs(i)), straal * (1.01 - .012 * i * i)), (straal * .17, straal * (.2 if i % 2 else .11), .03), "gloed_g", z=i * 7, licht=13)


def veldje():
    """Het goedkoopste: een paar pompoenen in de modder."""
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=5 + k)
        b.rond((0, .05, 0), 1.9, .12, "aarde", n=12)
        b.rond((1.5 * k, .045, .5), 1.1, .1, "aarde", n=8)
        for x, z, s, d in ((0, .1, .72, 20), (1.35, .7, .46, 140), (-1.15, .75, .4, 80), (.9, -1.0, .36, 10), (-.9, -.85, .5, 200)):
            pompoen(b, (x * k, .08, z), s, d)
        rank = [(-1.7, .15, .2), (-1.1, .3, 0), (-.5, .16, .9), (.3, .22, 1.2), (.9, .14, 1.25), (1.9, .2, 1.1)]
        b.pad([(x * k, y, z) for x, y, z in rank], .035, "pompoen_st", .02)
        for x, y, z in rank + [(.6, .3, -.5), (-.3, .25, -1.2)]:
            b.vlak((x * k, y + .14, z), .55, .5, stof="klimop", x=-58, y=b.r.uniform(0, 360))
            b.vlak((x * k + .1, y + .1, z + .15), .45, .4, stof="klimop", x=-70, y=b.r.uniform(0, 360))
        uit.append(Ding(f"veldje{'lr'[k > 0]}", b, (7.2 * k, 1, 15), los="carved_pumpkin", maat=.9))
    return uit


def ketels():
    """Twee gietijzeren heksenketels boven een houtvuur; er borrelt iets groens in."""
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=3)
        b.bol((0, 1.25, 0), .95, "ijzer", (1, .86, 1), lagen=8, n=12)
        b.rond((0, 1.93, 0), .84, .14, "ijzer", n=12), b.rond((0, 2.03, 0), .93, .09, "staal", n=12), b.rond((0, 2.055, 0), .74, .07, "gloed_gr", n=12, licht=12)
        b.rond((0, 1.3, 0), 1.0, .07, "staal", n=12)
        for i, (x, z, s) in enumerate(((.25, .2, .17), (-.3, .1, .12), (.05, -.35, .14), (-.15, .42, .1), (.45, -.15, .09))):
            b.bol((x, 2.1, z), s, "gloed_gr", lagen=4, n=8, licht=13)
        for i in range(3):                   # poten
            h = math.radians(120 * i + 30)
            b.pad([(.72 * math.cos(h), .75, .72 * math.sin(h)), (.86 * math.cos(h), .35, .86 * math.sin(h)), (.98 * math.cos(h), .03, .98 * math.sin(h))], .1, "ijzer", .07)
        for s in (-1, 1):                    # hengsels met een ring
            b.doos((s * 1.0, 1.62, 0), (.16, .16, .22), "staal")
            for i in range(8):
                a, c = (math.pi * 2 * (i + q) / 8 for q in (0, .5))
                b.doos((s * 1.08, 1.45 + .2 * math.cos(a), .2 * math.sin(a)), (.05, .05, .17), "staal", x=math.degrees(a))
        for i in range(7):                   # houtvuur
            h = 360 / 7 * i
            with b.groep((0, .13, 0), 0, h):
                b.doos((0, .02, .5), (.17, .17, .8), "schors", x=-14, voor="kolen", achter="kolen")
        b.bol((0, .12, 0), .42, "kolen", (1, .45, 1), lagen=3, n=8, licht=10)
        for i in range(5):
            b.vlak((0, .42, 0), .9, .75, "v_vuur", y=36 * i, licht=15)
        for i in range(9):                   # steentjes eromheen
            h = math.radians(40 * i)
            b.doos((1.22 * math.cos(h), .09, 1.22 * math.sin(h)), (.3, .22, .26), "steen_d", y=b.r.uniform(0, 90), x=b.r.uniform(-10, 10))
        uit.append(Ding(f"ketel{'lr'[k > 0]}", b, (6.7 * k, 1, 15.2), 25 * k, los="cauldron", maat=1.4, rook=["particle dust_color_transition{{from_color:[.5,1.,.35],to_color:[.85,1.,.8],scale:1.6}} {0} .35 .1 .35 0 2", "particle bubble_pop {0} .4 .05 .4 .02 3"], rookplek=(0, 2.3, 0)))
    return uit


def krijsplantjes():
    """Potten met een boos wortelkind erin. Ze wiebelen en gillen (zonder geluid)."""
    uit = []
    for k in (-1, 1):
        for i, (x, z, s) in enumerate(((4.9, 14.2, .95), (6.9, 15.2, 1.2), (9.0, 14.4, 1.05))):
            b = Beeld(zaad=10 + i, dicht=26)
            b.kegel((0, 0, 0), .34, .5, .62, "klei", stappen=5, n=12), b.rond((0, .68, 0), .56, .17, "klei", n=12), b.rond((0, .75, 0), .47, .06, "aarde", n=12)
            uit.append(Ding(f"pot{'lr'[k > 0]}{i}", b, (x * k, 1, z), 0, s, los="flower_pot", maat=1.6))
            b = Beeld(zaad=20 + i, dicht=26)
            b.bol((0, .12, 0), .27, "hoorn", (1, 1.1, .9), lagen=5, n=8), b.bol((0, .52, .01), .3, "hoorn", (1, .95, .95), lagen=6, n=8)
            for q in (-1, 1):                # armpjes, dichtgeknepen ogen en boze rimpels
                b.pad([(q * .2, .22, .02), (q * .42, .32, .1), (q * .5, .5, .14), (q * .46, .62, .17)], .06, "hoorn", .025)
                b.pad([(q * .46, .6, .17), (q * .56, .7, .19)], .022, "hoorn", .012), b.pad([(q * .46, .6, .17), (q * .44, .73, .2)], .02, "hoorn", .012)
                b.doos((q * .115, .575, .285), (.13, .03, .03), "zwart", z=q * 24), b.doos((q * .115, .635, .285), (.16, .035, .04), "schors", z=q * -22)
            b.bol((0, .42, .25), .1, "zwart", (1, 1.25, .5), lagen=4, n=8), b.doos((0, .36, .295), (.07, .04, .03), "leer_r"), b.doos((0, .525, .3), (.06, .07, .07), "hoorn", x=10)
            for q in range(9):               # bos bladeren
                h, op = 40 * q + 15, 62 - 24 * (q % 2)
                with b.groep((0, .76, 0), 0, h):
                    b.pad([(0, 0, 0), (0, .18, .1)], .025, "pompoen_st", .018)
                    b.vlak((0, .36 + .06 * (q % 2), .2 + .1 * (q % 2)), .3, .55, "v_blad", x=90 - op - 40)
            fase = [((0, 0, 7), (0, 0, 0)), ((6, 12, -7), (0, .05, 0)), ((-4, -10, 5), (0, 0, 0)), ((3, 6, -8), (0, .07, 0))]
            uit.append(Ding(f"wortelkind{i}", b, (x * k, 1 + .74 * s, z), 0, s, los="beetroot", maat=.9, beweeg=(10, fase[i % 2:] + fase[:i % 2]), gang=f"wortelkind{'lr'[k > 0]}{i}"))
    return uit


def harnassen():
    """Twee ridders zonder ridder erin. Af en toe draaien ze hun helm."""
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=7, dicht=22)
        b.doos((0, .16, 0), (1.7, .32, 1.4), "steen"), b.doos((0, .38, 0), (1.45, .14, 1.18), "marmer")
        for q in (-1, 1):
            b.doos((q * .25, .54, .12), (.26, .18, .56), "staal", x=-3), b.doos((q * .25, .52, .42), (.2, .12, .2), "staal"), b.rond((q * .25, .98, 0), .155, .76, "staal"), b.rond((q * .25, 1.36, .02), .185, .2, "zilver"), b.doos((q * .25, 1.37, .2), (.16, .2, .07), "goud", z=45)
            b.rond((q * .24, 1.75, 0), .2, .62, "staal")
            b.bol((q * .57, 2.95, 0), .29, "zilver", (1, .9, 1), lagen=5, n=8), b.rond((q * .6, 2.68, 0), .26, .07, "goud")
        b.kegel((0, 1.98, 0), .44, .36, .22, "staal", stappen=3, n=8)
        for i in range(8):                   # kettingrok
            h = 45 * i
            with b.groep((0, 1.95, 0), 0, h):
                b.doos((0, -.08, .37), (.31, .42, .05), "staal", x=-12), b.doos((0, -.27, .415), (.3, .06, .06), "goud", x=-12)
        b.kegel((0, 2.15, 0), .34, .47, .5, "staal", stappen=4, n=8), b.kegel((0, 2.65, 0), .47, .4, .42, "staal", stappen=3, n=8)
        b.doos((0, 2.58, .36), (.1, .85, .2), "zilver", x=-3), b.rond((0, 2.17, 0), .38, .09, "leer", n=8), b.doos((0, 2.17, .37), (.17, .15, .06), "goud")
        b.doos((0, 2.72, .475), (.26, .26, .05), "goud", z=45), b.doos((0, 2.72, .5), (.15, .15, .05), "rood", z=45)
        v = -k                               # de arm aan de padkant houdt een hellebaard vast
        b.pad([(v * .62, 2.86, 0), (v * .74, 2.4, .1), (v * .72, 2.18, .46)], .14, "staal", .11), b.bol((v * .72, 2.18, .5), .15, "zilver", lagen=4)
        b.pad([(-v * .62, 2.86, 0), (-v * .72, 2.35, .02), (-v * .6, 1.95, .2)], .14, "staal", .11), b.bol((-v * .59, 1.9, .22), .14, "zilver", lagen=4)
        b.rond((v * .74, 2.35, .56), .05, 3.9, "hout_d"), b.kegel((v * .74, 4.3, .56), .07, .01, .7, "staal", stappen=5, n=4), b.rond((v * .74, 4.25, .56), .075, .14, "goud")
        for i in range(5):                   # bijl en haak
            b.doos((v * (.84 + .09 * i), 4.02, .56), (.1, .42 + .085 * i, .05 - .007 * i), "zilver")
        b.doos((v * .56, 4.05, .56), (.3, .12, .04), "staal", z=v * 14)
        with b.groep((0, 2.55, -.42), 9):    # mantel
            for i in range(5):
                b.doos(((i - 2) * .22, -.72, -.03 * (i % 2)), (.235, 1.9, .05), "stof_r" if k < 0 else "stof_b")
        uit.append(Ding(f"harnas{'lr'[k > 0]}", b, (6.5 * k, 1, 14.4), 0, 1.15, los="armor_stand", maat=3))
        b = Beeld(zaad=8, dicht=24)
        b.rond((0, .04, 0), .22, .2, "staal"), b.bol((0, .36, 0), .31, "staal", (.95, 1.1, 1.08), lagen=7, n=8), b.doos((0, .36, .27), (.5, .07, .16), "zwart"), b.doos((0, .2, .3), (.4, .24, .13), "zilver", x=14), b.doos((0, .13, .37), (.1, .3, .07), "zilver", x=14)
        for i in range(-2, 3):
            b.doos((i * .075, .16, .385), (.02, .14, .02), "zwart", x=14)
        b.doos((0, .5, .05), (.09, .44, .56), "goud", x=-12)
        for i in range(6):                   # pluim
            b.doos((0, .8 - .035 * i * i * .5, .05 - .12 * i), (.11, .3 - .02 * i, .17), "stof_r" if k < 0 else "stof_b", x=-20 - 14 * i)
        uit.append(Ding(f"helm{'lr'[k > 0]}", b, (6.5 * k, 1 + 3.06 * 1.15, 14.4), 0, 1.15, beweeg=(20, [((0, 0, 0), (0, 0, 0)), ((0, 0, 0), (0, 0, 0)), ((4, -42 * k, 0), (0, 0, 0)), ((4, -42 * k, 0), (0, 0, 0)), ((0, 0, 0), (0, 0, 0)), ((6, 30 * k, 0), (0, 0, 0))])))
    return uit
