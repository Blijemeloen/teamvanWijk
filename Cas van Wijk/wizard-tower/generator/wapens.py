"""De wapens op de vaandels: dieren en tekens, geborduurd op zwaar fluweel met een gouden rand."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from stoffen import kl, ruis, verloop

B, H, K = 128, 256, 4                        # maat van het doek, en zo veel keer groter tekenen we


class Pen:
    """Tekent in eigen maten: (0, 0) is het midden van het wapen, 1 is een halve doekbreedte. Spiegelt vanzelf links en rechts."""

    def __init__(self, midden=.47):
        self.im = Image.new("RGBA", (B * K, H * K))
        self.d, self.m = ImageDraw.Draw(self.im), (B * K / 2, H * K * midden)
        self.rand = "#2a1206"

    def p(self, x, y):
        return self.m[0] + x * B * K / 2, self.m[1] + y * B * K / 2

    def vorm(self, punten, kleur, rand=True, spiegel=True):
        if spiegel and punten[0][0] == punten[-1][0] == 0:       # loopt van het midden naar het midden: een geheel van maken
            punten, spiegel = [*punten, *((-x, y) for x, y in punten[-2:0:-1])], False
        for k in ((1, -1) if spiegel else (1,)):
            q = [self.p(x * k, y) for x, y in punten]
            self.d.polygon(q, fill="#" + kleur)
            if rand:
                self.d.line([*q, q[0], q[1]], fill=self.rand, width=7, joint="curve")

    def bol(self, x, y, r, kleur, ry=None, rand=True, spiegel=True):
        for k in ((1, -1) if spiegel and x else (1,)):
            a, b = self.p(x * k - r, y - (ry or r)), self.p(x * k + r, y + (ry or r))
            self.d.ellipse((*a, *b), fill="#" + kleur, outline=self.rand if rand else None, width=6)

    def lijn(self, punten, kleur, dik=.04, spiegel=True):
        for k in ((1, -1) if spiegel else (1,)):
            self.d.line([self.p(x * k, y) for x, y in punten], fill="#" + kleur, width=int(dik * B * K / 2), joint="curve")

    def ster(self, x, y, r, kleur, punten=5, diep=.42, spiegel=True, draai=0.0):
        self.vorm([(x + r * (1 if i % 2 == 0 else diep) * math.sin(i * math.pi / punten + draai), y - r * (1 if i % 2 == 0 else diep) * math.cos(i * math.pi / punten + draai)) for i in range(2 * punten)], kleur, spiegel=spiegel and bool(x))


def vos(t):
    t.vorm([(0, -.1), (.22, -.28), (.34, -.74), (.58, -.3), (.62, .05), (.44, .3), (.16, .56), (0, .68)], "e06a1a")
    t.vorm([(.27, -.3), (.36, -.6), (.48, -.28)], "3a1408", False), t.vorm([(0, .2), (.14, .1), (.5, .02), (.6, .08), (.44, .3), (.16, .55), (0, .67)], "fff0d8")
    t.vorm([(.14, .02), (.38, -.1), (.34, .06), (.2, .1)], "ffd24a"), t.bol(.27, .0, .045, "1a0a06", .07, False), t.bol(0, .6, .1, "1a0a06", .08), t.vorm([(0, -.1), (.1, .1), (.06, .46), (0, .5)], "f08a34", False)


def uil(t):
    t.vorm([(0, -.34), (.24, -.5), (.56, -.74), (.52, -.3), (.6, .1), (.48, .5), (.22, .78), (0, .84)], "c8d4ea")
    for y in range(5):                       # borstveertjes
        for x in range(-3 + y // 2, 4 - y // 2):
            t.vorm([(x * .13 - .07, .24 + y * .11), (x * .13 + .07, .24 + y * .11), (x * .13, .38 + y * .11)], ("8fa4cc", "aebfe0")[(x + y) % 2], False, False)
    t.vorm([(.34, .1), (.58, .0), (.62, .34), (.42, .62)], "7f95c0"), t.bol(.24, -.14, .235, "f4f8ff"), t.bol(.24, -.14, .15, "ffc83a"), t.bol(.24, -.14, .075, "14101c", rand=False), t.bol(.27, -.18, .025, "ffffff", rand=False)
    t.vorm([(0, -.1), (.07, .0), (0, .2)], "e8962a"), t.vorm([(0, -.24), (.06, -.34), (.5, -.62), (.3, -.38)], "8fa4cc")


def hert(t):
    t.lijn([(.13, -.28), (.24, -.5), (.5, -.62), (.62, -.92)], "b98a3c", .085), t.lijn([(.3, -.54), (.34, -.84)], "b98a3c", .065), t.lijn([(.5, -.62), (.74, -.64)], "b98a3c", .06), t.lijn([(.57, -.78), (.46, -.98)], "b98a3c", .05), t.lijn([(.22, -.46), (.4, -.42)], "b98a3c", .05)
    t.vorm([(.18, -.2), (.5, -.34), (.56, -.2), (.3, -.02)], "8a5226"), t.vorm([(.26, -.16), (.46, -.27), (.48, -.2), (.3, -.08)], "e0b088", False)
    t.vorm([(0, -.34), (.2, -.28), (.26, .0), (.2, .34), (.17, .6), (.08, .74), (0, .76)], "a8682e"), t.vorm([(0, -.3), (.07, -.1), (.07, .4), (0, .5)], "c88a4a", False), t.bol(.165, .04, .05, "1a0c06", .065), t.bol(0, .62, .12, "24120a", .08), t.vorm([(.04, .74), (.14, .66), (.1, .8), (0, .84)], "f0dcc0", False)
    t.ster(0, -.5, .12, "ffe08a", 4, .35)


def eenhoorn(t):
    for i in range(6):                       # manen
        t.vorm([(.14 + .05 * i, -.36 + .17 * i), (.42 + .03 * (i % 2), -.3 + .17 * i), (.5 - .02 * i, -.02 + .17 * i), (.2, -.1 + .17 * i)], ("c07aff", "ff9ade", "8ac8ff")[i % 3])
    t.vorm([(.14, -.34), (.3, -.62), (.34, -.3), (.24, -.14)], "f0ecfa"), t.vorm([(0, -.4), (.2, -.34), (.25, .0), (.18, .34), (.2, .58), (.1, .74), (0, .76)], "ffffff"), t.vorm([(0, .44), (.16, .46), (.19, .58), (.1, .73), (0, .75)], "e4d4ee", False)
    t.vorm([(0, -1.0), (.085, -.3), (0, -.22)], "ffd75a")
    for i in range(4):
        t.lijn([(-.02 - .016 * i, -.78 + .13 * i), (.03 + .016 * i, -.84 + .13 * i)], "b9851a", .025, False)
    t.vorm([(.09, .06), (.2, -.0), (.2, .08), (.13, .12)], "5a2a8c"), t.bol(.08, .6, .03, "8a5aa8", rand=False)
    for x, y, r in ((.66, -.6, .1), (.7, .1, .07), (.6, .66, .08)):
        t.ster(x, y, r, "ffe08a", 4, .3)


def draak(t):
    t.vorm([(.2, -.3), (.34, -.72), (.58, -.96), (.5, -.56), (.38, -.2)], "e8d3a0"), t.vorm([(.36, -.1), (.78, -.34), (.66, -.06), (.8, .12), (.58, .14), (.6, .36), (.34, .26)], "8c1a10")
    t.vorm([(0, -.42), (.2, -.36), (.42, -.1), (.38, .16), (.24, .34), (.22, .62), (.1, .76), (0, .78)], "d23a1c"), t.vorm([(0, -.42), (.08, -.2), (.09, .5), (0, .6)], "f07a34", False)
    t.vorm([(.1, .0), (.36, -.14), (.3, .06), (.18, .1)], "ffe04a"), t.vorm([(.22, -.06), (.26, -.06), (.25, .06), (.22, .06)], "14060a", False), t.vorm([(.06, -.08), (.4, -.26), (.38, -.15), (.1, .02)], "6a100a"), t.bol(.1, .58, .04, "2a0606", rand=False)
    for x in (.06, .16):
        t.vorm([(x - .04, .72), (x + .04, .7), (x, .9)], "fff4dc")


def maan(t):
    t.bol(0, 0, .62, "ffe08a"), t.d.ellipse((*t.p(-.26, -.62), *t.p(.74, .38)), fill=(0, 0, 0, 0)), t.ster(.22, -.08, .22, "ffffff", 5, spiegel=False)
    for x, y, r in ((.62, -.62, .09), (-.6, -.72, .12), (.66, .5, .1), (.3, .74, .07), (-.66, .66, .08)):
        t.ster(x, y, r, "ffe9b0", 4, .3, spiegel=False)


def toverster(t):
    t.lijn([(-.5, .8), (.18, -.2)], "1a0c06", .17, False), t.lijn([(-.5, .8), (.18, -.2)], "8a5a2a", .11, False), t.lijn([(-.5, .8), (-.34, .56)], "ffd75a", .13, False)
    for i in range(12):
        h = i * math.pi / 6
        t.lijn([(.24 + .42 * math.cos(h), -.3 + .42 * math.sin(h)), (.24 + (.62 if i % 2 else .54) * math.cos(h), -.3 + (.62 if i % 2 else .54) * math.sin(h))], "ffe9a0", .035, False)
    t.ster(.24, -.3, .4, "ffd23a", 5, .45, spiegel=False, draai=.3), t.ster(.24, -.3, .2, "fff6c8", 5, .45, spiegel=False, draai=.3)
    for x, y, r in ((-.5, -.5, .13), (.6, .5, .11), (.1, .7, .08), (-.64, .12, .08)):
        t.ster(x, y, r, "ffffff", 4, .28, spiegel=False)


def regenboog(t):
    for i, c in enumerate(("e02a2a", "f58a1c", "ffe03a", "3ac24a", "2a8ae8", "8a3ad0")):
        r = .78 - .09 * i
        t.d.pieslice((*t.p(-r, .25 - r), *t.p(r, .25 + r)), 180, 360, fill="#" + c)
    t.d.pieslice((*t.p(-.24, .01), *t.p(.24, .49)), 180, 360, fill="#1a1030")
    for x in (-.52, .52):
        for dx, dy, r in ((-.16, .06, .14), (0, -.03, .18), (.17, .06, .14), (.0, .1, .15)):
            t.bol(x + dx, .28 + dy, r, "ffffff", rand=False, spiegel=False)
    t.ster(0, -.02, .17, "ffe98a", 5), t.ster(.0, .76, .12, "ffe98a", 4, .3)


SOORTEN = {"vos": (vos, ("3c0608", "7e1016", "a81c1e"), "ffcf4a"), "uil": (uil, ("0a1236", "16286a", "26409a"), "dfe8f8"), "hert": (hert, ("06261a", "0e4a30", "1a6a46"), "e0a860"), "eenhoorn": (eenhoorn, ("2a1046", "4c2280", "7038b0"), "f0e0ff"),
           "draak": (draak, ("120a0c", "2a1416", "44201f"), "ff9a2a"), "maan": (maan, ("0a1030", "14225c", "20388a"), "ffe08a"), "toverster": (toverster, ("1e0836", "3c1468", "5a2494"), "ffd24a"), "regenboog": (regenboog, ("0c0a20", "1a1638", "2c2656"), "ffffff")}


def doek(naam):
    """Het hele vaandel: fluweel met een ruitpatroon, gouden rand, zwaluwstaart en franje."""
    teken, stof, goud = SOORTEN[naam]
    yy, xx = np.mgrid[0:H, 0:B] + .5
    u, v = xx / B, yy / H
    plooi = .5 + .5 * np.sin(u * 19 + 1.3 * np.sin(v * 5))
    ruw = np.tile(ruis(77, 6, 3), (4, 2))[:H, :B]
    a = verloop(.2 + .5 * plooi + .25 * ruw, *stof)
    ruit = np.abs(((xx + yy) / 21.34) % 1 - .5) < .04
    ruit |= np.abs(((xx - yy) / 21.34) % 1 - .5) < .04
    a[ruit] = a[ruit] * .75 + kl(goud) * .25
    punt = H - 34 + 26 * np.abs(u - .5) * 2              # zwaluwstaart: in het midden korter
    rand = (xx < 5) | (xx > B - 5) | (yy > punt - 9) & (yy < punt - 4) | (yy < 5)
    a[rand] = kl(goud) * (.72 + .3 * (((xx + yy) % 4) < 2))[rand][..., None]
    a[((xx > 7) & (xx < 8.5)) | ((xx < B - 7) & (xx > B - 8.5))] = kl(goud) * .6
    vol = yy < punt
    franje = (yy >= punt) & (yy < punt + 7) & (xx % 4 < 2.6)
    a[franje] = kl(goud) * (.7 + .3 * ((xx % 8) < 4))[franje][..., None]
    im = Image.fromarray(np.dstack([np.clip(a, 0, 255), (vol | franje) * 255.0]).astype("uint8"), "RGBA")
    t = Pen()
    teken(t)
    w = t.im.resize((B, H), Image.LANCZOS)
    alfa = w.split()[3]
    im.paste(Image.new("RGBA", (B, H), (0, 0, 0, 255)), (2, 3), alfa.filter(ImageFilter.GaussianBlur(2)).point(lambda q: int(q * .5)))
    g = np.asarray(w, float).copy()          # draadjes van het borduursel
    g[..., :3] *= (.9 + .16 * (((xx * 1 + yy * 2) % 4) < 2))[..., None]
    w = Image.fromarray(np.clip(g, 0, 255).astype("uint8"), "RGBA")
    im.paste(w, (0, 0), alfa)
    uit = np.asarray(im).copy()
    uit[..., 3] = np.where(vol | franje, 255, 0)
    return Image.fromarray(uit, "RGBA")
