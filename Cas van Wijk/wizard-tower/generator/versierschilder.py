"""Schilderijen die knipogen, de wijzerplaat van de Toverklok en het glas-in-lood van het roosvenster."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from stoffen import kl, ruis, verloop

B, H, K = 64, 80, 5


class Verf:
    def __init__(self, *achter):
        yy, xx = np.mgrid[0:H, 0:B] + .5
        r = np.tile(ruis(len(achter[0]) + int(achter[0][:2], 16), 14, 4), (2, 1))[:H, :B]
        a = verloop(.25 + .5 * r + .45 * np.exp(-((xx - 26) ** 2 + (yy - 26) ** 2) / 900) - .1, *achter)
        self.im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((B * K, H * K), Image.BICUBIC)
        self.d = ImageDraw.Draw(self.im)

    def v(self, kleur, *punten):
        self.d.polygon([(x * K, y * K) for x, y in punten], fill="#" + kleur)

    def o(self, kleur, x, y, rx, ry=None):
        ry = ry or rx
        self.d.ellipse(((x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K), fill="#" + kleur)

    def l(self, kleur, dik, *punten):
        self.d.line([(x * K, y * K) for x, y in punten], fill="#" + kleur, width=int(dik * K), joint="curve")

    def klaar(self, zaad):
        """Penseelstreken en een laagje vernis."""
        im = self.im.filter(ImageFilter.ModeFilter(5)).resize((B, H), Image.LANCZOS)
        a = np.asarray(im, float)
        a = a * (.9 + .2 * np.tile(ruis(zaad, 3, 2, (.6, 3)), (2, 1))[:H, :B])[..., None]
        yy, xx = np.mgrid[0:H, 0:B]
        a *= np.clip(1.12 - ((xx - 32) / 46) ** 2 - ((yy - 38) / 62) ** 2, .45, 1)[..., None]
        return Image.fromarray(np.dstack([np.clip(a, 0, 255), np.full((H, B), 255.0)]).astype("uint8"), "RGBA")


def ogen(t, x1, x2, y, iris, stand, huid, r=3.0):
    for x in (x1, x2):
        if stand == "dicht" or stand == "knipoog" and x == x2:
            t.l("3a2016", .8, (x - r, y), (x, y + 1), (x + r, y))
            continue
        t.o("fbf6ea", x, y, r, r * .72), t.o(iris, x + {"links": -1.2, "rechts": 1.2}.get(stand, 0), y, r * .58), t.o("0c0608", x + {"links": -1.2, "rechts": 1.2}.get(stand, 0), y, r * .3), t.o("ffffff", x + .8, y - .7, .45)
        t.l(huid, 1.0, (x - r, y - 1.6), (x, y - 2.5), (x + r, y - 1.6))


def tovenaar(stand):
    """Oude meester met een lange baard."""
    t = Verf("1a2418", "34492e", "5a6e42", "8a9058")
    t.v("3c1468", (6, 80), (12, 56), (24, 48), (40, 48), (52, 56), (58, 80)), t.v("d9a632", (22, 49), (32, 62), (42, 49), (38, 47), (26, 47))
    t.o("dba882", 32, 33, 11.5, 14), t.o("c98e6a", 32, 37, 2.6, 3.4), t.o("e6b896", 31.4, 36, 1.8, 2.4)
    t.v("eceaf2", (20, 36), (22, 52), (27, 68), (33, 77), (38, 67), (43, 52), (44, 36), (40, 42), (32, 43), (24, 42))
    for i in range(5):
        t.l("bdbacb", .9, (24 + 4 * i, 46), (26 + 3 * i, 58), (30 + 1.4 * i, 70))
    t.v("ffffff", (22, 42), (32, 39.5), (42, 42), (37, 45), (32, 43), (27, 45)), t.o("7a2a26", 32, 46 if stand != "knipoog" else 46.5, 2.6, .9 if stand != "knipoog" else 1.6)
    t.v("4a1c80", (13, 27), (30, 22), (51, 27), (42, 20), (37, 6), (43, 1), (30, 3), (23, 19)), t.v("d9a632", (20, 23), (31, 19.5), (44, 23), (43.5, 20), (32, 16.5), (22, 20)), t.o("ffe48a", 32, 11, 1.6)
    ogen(t, 27, 37, 32, "3a7ac0", stand, "f4f2fa")
    return t.klaar(3)


def heks(stand):
    t = Verf("2a0e14", "54202a", "7e3a32", "b46a42")
    t.v("0e2e26", (4, 80), (10, 58), (24, 50), (40, 50), (54, 58), (60, 80)), t.v("b8302a", (17, 26), (13, 52), (20, 62), (24, 40), (40, 40), (44, 62), (51, 52), (47, 26))
    t.o("ecc4a4", 32, 35, 10.5, 13.5), t.v("ecc4a4", (28, 46), (36, 46), (38, 54), (26, 54)), t.v("d9a632", (26, 54), (32, 60), (38, 54), (36, 52), (28, 52)), t.o("3ac28a", 32, 59, 2.2)
    t.v("b8302a", (21, 30), (26, 23), (38, 23), (43, 30), (40, 27), (33, 25), (25, 28))
    t.l("c98a6a", 1, (32, 35), (33.4, 39.5), (31.6, 40.4)), t.v("c02a3a", (28, 43.6), (32, 42.6), (36, 43.6), (32, 45.4 + (stand == "knipoog")))
    t.v("14101e", (8, 27), (32, 21), (56, 27), (43, 19), (35, 3), (26, 10), (22, 19)), t.v("7a3ac0", (21, 21.5), (32, 18.5), (43, 21.5), (42, 18), (33, 15), (23, 18)), t.v("e8c04a", (30, 16), (35, 16.4), (34.6, 20.4), (29.8, 20))
    ogen(t, 27.4, 36.6, 34, "2aa05a", stand, "8a2a22", 2.7)
    return t.klaar(5)


def kater(stand):
    """De schoolkat, in vol ornaat."""
    t = Verf("101a30", "22365a", "3e5c82", "7a90a8")
    t.v("7a1420", (8, 80), (16, 58), (48, 58), (56, 80)), t.v("f2ead8", (26, 58), (32, 70), (38, 58)), t.v("d9a632", (24, 60), (32, 64), (40, 60), (40, 66), (32, 64.5), (24, 66))
    t.v("5a5660", (15, 34), (14, 12), (26, 22), (38, 22), (50, 12), (49, 34)), t.v("d09a96", (17, 24), (17, 16), (23, 22)), t.v("d09a96", (47, 24), (47, 16), (41, 22)), t.o("6a6670", 32, 38, 17.5, 16.5), t.o("8a8690", 32, 46, 9, 7.5)
    for x in (-1, 1):
        for i in range(3):
            t.l("3a3640", 1.2, (32 + x * 17, 34 + 4 * i), (32 + x * 11, 35 + 3.4 * i)), t.l("f4f2f4", .45, (32 + x * 6, 45 + i * 1.6), (32 + x * 22, 42 + i * 4))
    for x in (28, 32, 36):
        t.l("3a3640", 1.3, (x, 22), (32 + (x - 32) * .7, 29))
    t.v("d0787a", (30, 42), (34, 42), (32, 44.6)), t.l("3a2a30", .7, (32, 44.6), (32, 47), (28.5, 49)), t.l("3a2a30", .7, (32, 47), (35.5, 49))
    ogen(t, 25, 39, 35.5, "e8c020", stand, "4a4650", 3.9)
    return t.klaar(7)


def dame(stand):
    """Een spookachtige gravin met een hoge kraag."""
    t = Verf("0a1418", "1a3238", "34585a", "6a8c80")
    t.v("20343e", (6, 80), (16, 60), (26, 52), (38, 52), (48, 60), (58, 80)), t.v("cfe0e2", (14, 52), (20, 42), (26, 54), (32, 60), (38, 54), (44, 42), (50, 52), (44, 60), (32, 66), (20, 60))
    for i in range(6):
        t.l("9ab4ba", .7, (15 + i * 2, 53 - i), (22 + i * 1.6, 58))
        t.l("9ab4ba", .7, (49 - i * 2, 53 - i), (42 - i * 1.6, 58))
    t.v("e8eef4", (20, 32), (17, 14), (25, 4), (39, 3), (48, 14), (44, 32), (40, 24), (24, 24)), t.o("f0e6dc", 32, 35, 10.3, 13.5)
    for x, y in ((21, 17), (28, 9), (37, 8), (43, 17)):
        t.o("c8d2dc", x, y, 4.4, 5), t.o("f4f8fb", x - .8, y - 1, 2.6, 3)
    t.o("4a9ad0", 32, 17, 2.4), t.o("bfe6ff", 31.4, 16.3, .9), t.l("d0b6a8", 1, (32, 35), (33, 39.5), (31.4, 40.4)), t.o("b0485a", 32, 44, 2.6, 1.1 + .6 * (stand == "knipoog")), t.o("3a1418", 27.4, 42, .6)
    ogen(t, 27.4, 36.6, 34, "5a6a9a", stand, "b8a89c", 2.7)
    return t.klaar(9)


STANDEN = ("gewoon", "dicht", "links", "rechts", "knipoog")
SCHILDERS = {"tovenaar": tovenaar, "heks": heks, "kater": kater, "dame": dame}
# welke stand wanneer, en hoe lang (in tikken); elk schilderij begint op een ander moment
LOOP = [(0, 70), (1, 3), (0, 40), (2, 30), (1, 3), (3, 34), (0, 50), (1, 3), (0, 6), (1, 3), (0, 60), (4, 24)]


def wijzerplaat(n=192):
    yy, xx = np.mgrid[0:n, 0:n] + .5
    r, h = np.hypot(xx - n / 2, yy - n / 2) / (n / 2), np.arctan2(yy - n / 2, xx - n / 2)
    grond = np.tile(ruis(150, 20, 4), (3, 3))[:n, :n]
    a = verloop(.35 + .3 * grond + .4 * (1 - r), "b89a5a", "e8d4a0", "f8ecc8", "fffaf0")
    nacht = r < .46
    a[nacht] = verloop(.2 + .6 * grond + .3 * (1 - r), "0a0e30", "182460", "2c3c8c")[nacht]
    for i in range(60):
        hh = i * math.pi / 30
        d = np.abs(np.cos(hh) * (yy - n / 2) - np.sin(hh) * (xx - n / 2)) / (n / 2)
        voor = np.cos(h - hh) > 0
        a[(d < (.016 if i % 5 == 0 else .006)) & voor & (r > .84) & (r < .93)] = kl("3a1a0a")
    for s in (.95, .83, .47):
        a[np.abs(r - s) < .012] = kl("8a5a18")
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((n * 3, n * 3), Image.BICUBIC)
    d = ImageDraw.Draw(im)
    from PIL import ImageFont
    f = ImageFont.load_default(size=int(n * .42 * .8))
    for i, s in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        hh = math.radians(30 * i)
        q = Image.new("RGBA", (n, n // 2))
        ImageDraw.Draw(q).text((n / 2, n / 4), s, font=f, fill="#2a1206", anchor="mm", stroke_width=3, stroke_fill="#2a1206")
        q = q.resize((int(n * .62), int(n * .36))).rotate(-30 * i, expand=True, resample=Image.BICUBIC)
        im.paste(q, (int(n * 1.5 + .65 * n * 1.5 * math.sin(hh) - q.width / 2), int(n * 1.5 - .65 * n * 1.5 * math.cos(hh) - q.height / 2)), q)
    c = n * 1.5
    d.ellipse((c - n * .42, c - n * .46, c + n * .1, c + n * .06), fill="#ffe9a8"), d.ellipse((c - n * .3, c - n * .52, c + n * .18, c - n * .04), fill="#182460")           # maan en sterren
    for x, y, s in ((.2, -.3, .07), (.32, .05, .05), (.02, .3, .08), (-.3, .25, .05), (.24, .3, .04), (-.02, -.1, .05)):
        p = [(c + n * (x + s * (1 if i % 2 == 0 else .35) * math.sin(i * math.pi / 4)), c + n * (y - s * (1 if i % 2 == 0 else .35) * math.cos(i * math.pi / 4))) for i in range(8)]
        d.polygon(p, fill="#fff4c0")
    im = im.resize((n, n), Image.LANCZOS)
    return Image.fromarray(np.dstack([np.asarray(im), (r < .985) * 255]).astype("uint8"), "RGBA")


def tandwiel(n=96, tanden=14, gaten=5):
    yy, xx = np.mgrid[0:n, 0:n] + .5
    r, h = np.hypot(xx - n / 2, yy - n / 2) / (n / 2), np.arctan2(yy - n / 2, xx - n / 2)
    buiten = .84 + .13 * np.clip(np.cos(h * tanden) * 3, -1, 1)
    gat = (np.cos(h * gaten) > -.45) & (r > .34) & (r < .66) | (r < .1)
    a = verloop(.3 + .5 * np.tile(ruis(160, 12, 3, (1, 4)), (2, 2))[:n, :n] + .2 * np.cos(h - 2.2), "6a4612", "b8862a", "e0b850", "fff0b0")
    rand = (np.abs(r - buiten) < .035) | (np.abs(r - .68) < .025) | (np.abs(r - .32) < .025)
    a[rand] *= .62
    return Image.fromarray(np.dstack([np.clip(a, 0, 255), ((r < buiten) & ~gat) * 255.0]).astype("uint8"), "RGBA")


def roos(n=256):
    """Rond glas-in-loodraam met twaalf bladen; donkere loodlijnen ertussen."""
    yy, xx = np.mgrid[0:n, 0:n] + .5
    x, y = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2)
    r, h = np.hypot(x, y), np.arctan2(y, x)
    a, lood = np.zeros((n, n, 3)), np.zeros((n, n), bool)
    grond = np.tile(ruis(170, 10, 4), (4, 4))[:n, :n]
    helder = .45 + .6 * grond

    def glas(m, *k):
        a[m] = verloop(helder, *k)[m]
    sector = np.round(h / (math.pi / 6)).astype(int) % 12
    u = (h / (math.pi / 6) + .5) % 1 - .5                # -0.5 .. 0.5 binnen een blad
    glas(r < 1, "0c1a5a", "1a3ab0", "4a86ff")
    blad = np.abs(u) < .43 * np.sin(np.clip((r - .36) / .5, 0, 1) * math.pi) ** .5
    for i, k in enumerate((("7a0a1a", "d81e2e", "ff7a5a"), ("5a1a8a", "a03ae0", "e09aff"), ("8a4a04", "f0a01c", "ffe88a"), ("0a5a3a", "1eb070", "9affc8"))):
        glas(blad & (sector % 4 == i), *k)
    glas((np.hypot(r - .9, u * r * .52) < .075), "8a5a04", "ffc42a", "fff6b0")
    glas(r < .33, "3a0a5a", "8a2ad0", "d08aff")
    ster = r < .3 * (.55 + .45 * np.abs(np.cos(h * 4)) ** 1.5)
    glas(ster, "b06a04", "ffd03a", "fffbe0")
    vak = (blad * (sector + 2)) + (r < .33) * 20 + ster * 40 + (np.hypot(r - .9, u * r * .52) < .075) * 80
    for d in (1, 2):
        for as_ in (0, 1):
            lood |= np.roll(vak, d, as_) != vak
    lood |= (np.abs(np.abs(u) - .5) * r < .02) & (r > .33) | (np.abs(r - .6) < .008) & blad
    a[lood] = kl("14101a")
    a[r < .05] = kl("ffffff")
    return Image.fromarray(np.dstack([np.clip(a, 0, 255), (r < .99) * 255.0]).astype("uint8"), "RGBA")


def alle():
    uit = {f"v_schilder_{n}": [f(s) for s in STANDEN] for n, f in SCHILDERS.items()}
    return uit | {"v_wijzerplaat": wijzerplaat(), "v_tandwiel": tandwiel(), "v_roos": roos()}
