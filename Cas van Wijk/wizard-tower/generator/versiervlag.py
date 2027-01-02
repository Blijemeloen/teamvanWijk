"""Vaandels naast het pad en lichtjes bij de ingang."""
import math

from beeld import Beeld
from versierding import Ding

KLEUR = {"vos": "red", "uil": "blue", "hert": "green", "eenhoorn": "magenta", "draak": "black", "maan": "blue", "toverster": "purple", "regenboog": "white"}


def vaandel(naam):
    """Twee zware vaandels aan smeedijzeren masten; het doek deint in de wind."""
    metaal = "zilver" if naam in ("uil", "eenhoorn", "regenboog") else "goud"
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=70, dicht=20)
        b.rond((0, .18, 0), .5, .36, "steen_d", n=8), b.rond((0, .42, 0), .38, .14, "steen", n=8), b.rond((0, 4.0, 0), .1, 7.3, "ijzer", n=8)
        for y in (.6, 3.2, 5.4, 7.0):
            b.rond((0, y, 0), .16, .1, metaal, n=8)
        b.bol((0, 7.75, 0), .2, metaal, lagen=6), b.kegel((0, 7.9, 0), .1, .01, .5, metaal, stappen=4, n=4)
        b.rond((1.2 * k, 7.15, 0), .07, 2.6, "ijzer", as_="x", n=8), b.bol((2.55 * k, 7.15, 0), .13, metaal, lagen=4)
        b.pad([(0, 6.3, 0), (.45 * k, 6.5, 0), (.8 * k, 6.85, 0), (.85 * k, 7.1, 0)], .045, "ijzer")           # krul
        b.pad([(.45 * k, 6.5, 0), (.62 * k, 6.36, 0), (.5 * k, 6.24, 0)], .035, "ijzer", .02)
        for x in (.45, 1.0, 1.55, 2.1):      # ringen waar het doek aan hangt
            b.doos((x * k, 7.1, 0), (.07, .24, .2), metaal)
        uit.append(Ding(f"mast{'zg'[metaal == 'goud']}{'lr'[k > 0]}", b, (4.0 * k, 1, 12.9)))
        c, n = Beeld(zaad=71), 10
        y, z = 0.0, 0.0
        for i in range(n):                   # het doek bestaat uit stroken die een golf maken
            h = math.radians(7.5 * math.sin(i * .95 + .6) * (.35 + i / n))
            lang = 4.2 / n
            c.vlak((0, y - lang / 2 * math.cos(h), z + lang / 2 * math.sin(h)), 2.1, lang * 1.02, f"v_{naam}", x=-math.degrees(h), uv=(0, 16 * i / n, 16, 16 * (i + 1) / n), schaduw=True)
            y, z = y - lang * math.cos(h), z + lang * math.sin(h)
        wind = [((-3, 0, 0), (0, 0, 0)), ((4, 2, 0), (0, 0, 0)), ((-1, -2, 0), (0, 0, 0)), ((6, 0, 0), (0, 0, 0))]
        uit.append(Ding(f"doek_{naam}", c, ((4.0 + 1.28) * k, 1 + 7.02, 12.9), los=f"{KLEUR[naam]}_banner", maat=1.9, beweeg=(30, wind if k < 0 else wind[1:] + wind[:1]), gang=f"doek_{naam}{'lr'[k > 0]}"))
    return uit


def kaars(b, x, y, z, lang, dik=.075):
    """Druipende kaars met een vlam."""
    b.rond((x, y + lang / 2, z), dik, lang, "was", n=8, licht=6)
    for i in range(3):
        h = b.r.uniform(0, 6.28)
        b.doos((x + dik * math.cos(h), y + lang - .06 - .05 * i, z + dik * math.sin(h)), (.035, .14 + .07 * i, .035), "was", licht=6)
    b.doos((x, y + lang + .03, z), (.018, .07, .018), "zwart")
    for q in (0, 90):
        b.vlak((x, y + lang + .15, z), .17, .27, "v_kaarsvlam", y=q + 20, licht=15)


def kaarsen():
    """Zwevende kaarsen boven het pad, als in een oude eetzaal."""
    uit = []
    for g in range(4):
        b = Beeld(zaad=80 + g, dicht=26, licht=4)
        for i in range(9):
            kaars(b, b.r.uniform(-3.6, 3.6), b.r.uniform(-1.3, 1.5), b.r.uniform(-1.6, 1.6), b.r.uniform(.45, .8), .085)
        op = [((0, 0, 0), (0, 0, 0)), ((0, 2, 0), (0, .28, 0))]
        uit.append(Ding(f"kaarsen{g}", b, ((-2.3, 2.3, -2.3, 2.3)[g], (6.0, 6.5, 7.3, 6.9)[g], (14.6, 15.4, 17.4, 18.2)[g]), 0, los="candle", maat=2.5, beweeg=(40, op if g % 2 else op[::-1])))
    return uit


def pompoenlampen():
    """Uitgeholde pompoenen met een lichtje erin, die boven het pad zweven."""
    from versiertuin import pompoen
    uit = []
    for i, (x, y, z, s, d) in enumerate(((-3.6, 4.6, 14.4, .55, 18), (3.5, 5.1, 14.2, .5, -20), (-2.5, 6.2, 16.6, .42, 8), (2.7, 6.4, 17.0, .46, -10), (-5.6, 5.4, 15.8, .44, 26), (5.4, 5.9, 16.0, .4, -24), (0, 7.1, 15.0, .6, 0))):
        b = Beeld(zaad=90 + i, licht=3)
        pompoen(b, (0, 0, 0), s, 0, True, 8)
        b.bol((0, s * .7, 0), s * .74, "gloed_g", (1, .8, 1), lagen=4, licht=12)
        op = [((0, 8, 4), (0, 0, 0)), ((0, -8, -4), (0, .3, 0))]
        uit.append(Ding(f"lamppompoen{i}", b, (x, y, z), d, los="jack_o_lantern", maat=s * 1.7, beweeg=(30 + 10 * (i % 2), op if i % 2 else op[::-1])))
    return uit


def glazen():
    """Jampotjes met vuurvliegjes, aan een touw langs het pad. Simpel, maar gezellig."""
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=95, dicht=24)
        for z in (-2.3, 2.3):
            b.pad([(0, 0, z), (.04 * k, 1.3, z), (0, 2.5, z), (-.35 * k, 2.95, z * .97)], .09, "schors", .05)
        lijn = [(0, 2.55 - .55 * (1 - (q / 2.3) ** 2), q) for q in (-2.3, -1.5, -.75, 0, .75, 1.5, 2.3)]
        b.pad(lijn, .018, "leer")
        for i, (x, y, z) in enumerate(lijn[1:-1]):
            b.doos((x, y - .1, z), (.02, .2, .02), "leer"), b.rond((x, y - .24, z), .13, .07, "messing", n=8), b.rond((x, y - .48, z), .17, .4, "glas", n=8)
            for _ in range(4):
                b.doos((x + b.r.uniform(-.09, .09), y - .48 + b.r.uniform(-.13, .13), z + b.r.uniform(-.09, .09)), (.045, .045, .045), "gloed_g", licht=15)
        uit.append(Ding(f"glazen{'lr'[k > 0]}", b, (3.7 * k, 1, 16), 0, los="lantern", maat=1.2, rook=["particle dust{{color:[1.,.9,.4],scale:.5}} {0} .3 .2 1.5 0 1"], rookplek=(0, 2.0, 0)))
    return uit


def vuurkorven():
    """Zwarte ijzeren korven met blauw vuur dat nooit uitgaat."""
    uit = []
    for k in (-1, 1):
        b = Beeld(zaad=98, dicht=22)
        b.doos((0, .15, 0), (1.3, .3, 1.3), "obsidiaan"), b.rond((0, .4, 0), .5, .2, "steen_d", n=8)
        for i in range(3):                   # drie slangen dragen de schaal
            h = 120 * i
            pt = lambda a, r, y: (r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a)))
            b.pad([pt(h, .42, .45), pt(h + 40, .24, .95), pt(h + 95, .22, 1.5), pt(h + 150, .3, 2.0), pt(h + 190, .62, 2.3)], .09, "ijzer", .07, n=8)
            x, y, z = pt(h + 196, .78, 2.34)
            b.doos((x, y, z), (.2, .15, .28), "ijzer", y=90 - h - 196), b.doos((x, y + .05, z), (.215, .05, .08), "gloed_b", y=90 - h - 196, licht=15)
        b.kegel((0, 2.05, 0), .3, .85, .5, "ijzer", stappen=4, n=12), b.rond((0, 2.58, 0), .92, .1, "zilver", n=12), b.rond((0, 2.6, 0), .78, .1, "kolen", n=12, licht=6)
        for i in range(8):
            h = math.radians(45 * i)
            b.pad([(.88 * math.cos(h), 2.6, .88 * math.sin(h)), (1.02 * math.cos(h), 3.0, 1.02 * math.sin(h)), (.9 * math.cos(h), 3.35, .9 * math.sin(h))], .05, "ijzer", .015)
        for i in range(6):
            b.vlak((0, 3.5, 0), 1.7, 2.0, "v_blauwvuur", y=30 * i, licht=15)
        uit.append(Ding(f"vuurkorf{'lr'[k > 0]}", b, (4.1 * k, 1, 18.7), 0, 1.1, los="soul_campfire", maat=1.6, rook=["particle dust_color_transition{{from_color:[.5,.9,1.],to_color:[.1,.2,1.],scale:1.2}} {0} .25 .4 .25 0 2"], rookplek=(0, 4.2, 0)))
    return uit
