"""Verlichting en versiering voor het texture pack: lantaarns, kaarsen, magische lampen, boekenkasten, glas-in-lood en bloemen."""
import math

import numpy as np

from doek import N, X, Y, Doek, cirkel, ellips, hex_, kromme, lijn, ster, tinten, veelhoek

GOUD, DIEP, CYAAN = hex_("ffc93c"), hex_("2a1640"), hex_("5fe8ff")
VERF = {"white": "f4f2ff", "orange": "ff9a3c", "magenta": "e25ad8", "light_blue": "6ec8ff", "yellow": "ffe14d", "lime": "9be84a", "pink": "ff9ccb", "gray": "5c5870", "light_gray": "b4b0c4", "cyan": "35c8c8",
        "purple": "9a4df0", "blue": "4a62f0", "brown": "9a6238", "green": "4ba84e", "red": "ea4040", "black": "2a2636"}
vak = lambda x1, y1, x2, y2: (X > x1) & (X < x2) & (Y > y1) & (Y < y2)
puls = lambda i, n=8, fase=0.0: .5 + .5 * math.sin((i / n + fase) * 2 * math.pi)
meng = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b))


def maan(x, y, r, uit=.45):
    return cirkel(x, y, r) & ~cirkel(x + r * uit, y - r * .2, r * .86)


def spikkels(zaad, n, x1=0, y1=0, x2=N, y2=N):
    r = np.random.default_rng(zaad)
    return [(int(r.integers(x1, x2)), int(r.integers(y1, y2)), r.random()) for _ in range(n)]


# ── Lantaarns ────────────────────────────────────────────────
def lantaarn(i, metaal, glas, licht, vorm):
    """Zelfde indeling als de Minecraft-lantaarn: zijkant 0-12 x 4-18, boven 0-12 x 18-30, kapje 2-10 x 0-4, ketting rechts."""
    d, p, t = Doek(), puls(i), tinten(metaal)
    d.verf(vak(0, 4, 12, 18), t[1])
    d.verf(vak(1, 5, 11, 17), hex_(glas))
    for s, a in ((5.2, .35), (4, .5), (2.8, .7)):                      # gloed
        d.verf(ellips(6, 11, s * (.9 + .2 * p), s * 1.25 * (.9 + .2 * p)) & vak(1, 5, 11, 17), hex_(licht), a)
    if vorm == "ster":
        d.verf(ster(6, 11, 4 + .7 * p, 1.7, 5, .1 * math.sin(i / 8 * 2 * math.pi)), (255, 250, 214))
    elif vorm == "maan":
        d.verf(maan(5.6, 11, 3.9), (236, 255, 255))
    else:                                    # dwaallicht dat heen en weer zweeft
        dx = 1.4 * math.sin(i / 8 * 2 * math.pi)
        d.verf(ellips(6 + dx, 12, 2, 2.6), (232, 255, 210)), d.verf(ellips(6 + dx * .4, 8.6, 1, 2), (200, 255, 190), .8)
    for k, (x, y, f) in enumerate(spikkels(3, 5, 2, 5, 10, 17)):       # vonkjes die opstijgen
        d.verf(vak(x, 5 + (y - 5 - i * 1.5 - k) % 12, x + 1, 6 + (y - 5 - i * 1.5 - k) % 12), (255, 255, 255), .55 + .4 * f)
    for x in (0, 11):                        # raamwerk met krulletjes
        d.verf(vak(x, 4, x + 1, 18), t[4 if x == 0 else 2])
    d.verf(vak(0, 4, 12, 5), t[5]), d.verf(vak(0, 16, 12, 18), t[3]), d.verf(vak(0, 17, 12, 18), t[1])
    for x, y in ((1, 5), (10, 5), (1, 15), (10, 15)):
        d.verf(vak(x, y, x + 1, y + 1), t[4])
    d.verf(vak(5.5, 14.8, 6.5, 16), t[5])
    d.verf(vak(0, 18, 12, 30), t[2]), d.verf(vak(1, 19, 11, 29), t[3]), d.verf(vak(2, 20, 10, 28), t[1]), d.verf(ster(6, 24, 4.2, 1.9, 4), t[5]), d.verf(ster(6, 24, 2.2, 1, 4), hex_(licht))
    d.verf(vak(2, 0, 10, 4), t[2]), d.verf(vak(2, 0, 10, 1), t[5]), d.verf(vak(2, 3, 10, 4), t[1])
    for x in (4, 6, 8):
        d.verf(vak(x - .5, 1.2, x + .6, 2.8), hex_(licht), .5 + .4 * p)
    for y in range(2, 24, 4):                # ketting
        d.verf(vak(23, y, 27, y + 3) & ~vak(24, y + .8, 26, y + 2.2), t[4]), d.verf(vak(24.4, y + 2, 25.6, y + 5), t[2])
    return d.beeld()


def kaars(kleur, aan):
    """Twee keer zo fijn als de rest: een kaars is maar twee puntjes breed. Strook links, zoals in Minecraft."""
    from PIL import Image
    t = tinten(hex_(VERF.get(kleur, "f3dfb0")), 8)
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    for x in range(8):
        for y in range(32, 64):              # zijkant met druipend kaarsvet en een gouden bandje
            k = t[min(7, max(0, 5 - abs(x - 2) // 1 + (2 if aan and y < 38 else 0)))]
            if y - 32 < 3 + [3, 5, 1, 4, 7, 2, 5, 2][x]:
                k = t[7 if aan else 6]
            if 46 <= y <= 48:
                k = (255, 214, 92) if y != 48 else (176, 120, 30)
            if (x, y) in ((3, 42), (2, 43), (3, 43), (4, 43), (3, 44)):
                k = (255, 246, 190)
            px[x, y] = (*k, 255)
        for y in range(24, 32):              # bovenkant
            r = math.hypot(x - 3.5, y - 27.5)
            px[x, y] = (*(((255, 236, 160) if aan else t[3]) if r < 2 else t[7 if r < 3.2 else 5]), 255)
    for x in range(4):
        for y in range(20, 24):
            px[x, y] = (*((255, 190, 90) if aan and y < 22 else (52, 34, 40)), 255)
    return im


def vlam():
    """Vlammetje met een sterretje erin."""
    d = Doek()
    for m, k in ((veelhoek((16, 1), (23, 13), (25, 21), (16, 31), (7, 21), (9, 13)), "b04dff"), (veelhoek((16, 6), (21, 16), (22, 22), (16, 29), (10, 22), (11, 16)), "ff6fc8"), (veelhoek((16, 11), (19.5, 19), (16, 27), (12.5, 19)), "ffd24a")):
        d.verf(m, hex_(k))
    return d.verf(ster(16, 20, 5, 2, 4), (255, 255, 236)).beeld()


def staafje(i):
    """Zwevende kaarsstaf: de Minecraft-endstaaf als opaal kristal met een gouden voet."""
    d = Doek()
    for y in range(30):
        k = meng(hex_("fff6d8"), hex_("b98cff"), .5 + .5 * math.sin(y * .42 - i / 8 * 2 * math.pi))
        d.verf(vak(0, y, 4, y + 1), k), d.verf(vak(0, y, 1, y + 1), (255, 255, 255), .75), d.verf(vak(3, y, 4, y + 1), hex_("6a3ab0"), .35)
    for y in (5, 15, 25):
        d.verf(vak(0, y, 4, y + 1), GOUD)
    d.verf(vak(4, 4, 12, 12), hex_("e0a02a")), d.verf(vak(5, 5, 11, 11), hex_("ffe08a")), d.verf(ster(8, 8, 3, 1.2, 4), (255, 255, 255)), d.verf(vak(4, 12, 12, 14), hex_("b8741a")), d.verf(vak(4, 0, 8, 4), (255, 255, 255))
    return d.beeld()


def ketting(metaal):
    d, t = Doek(), tinten(metaal)
    for x0 in (0, 6):
        for y in range(-2 if x0 else 0, 32, 8):
            d.verf(vak(x0 + 1, y, x0 + 5, y + 6) & ~vak(x0 + 2, y + 1, x0 + 4, y + 5), t[4]), d.verf(vak(x0 + 1, y, x0 + 2, y + 6), t[5]), d.verf(vak(x0 + 4, y, x0 + 5, y + 6), t[2]), d.verf(vak(x0 + 2.4, y + 5, x0 + 3.6, y + 9), t[3])
    return d.beeld()


# ── Lampen ───────────────────────────────────────────────────
def zeelamp(i):
    """Kristal met een ster erin; in de Sterrenkoepel zijn dit de sterren."""
    d, r = Doek(), np.hypot(X - 16, Y - 16)
    d.verf(np.ones((N, N), bool), hex_("3b63c8"))
    for s, k in ((17, "5a92ea"), (14, "86c6ff"), (10 + puls(i, 5), "c2ecff"), (6 + puls(i, 5), "f2fdff")):
        d.verf(r < s, hex_(k))
    d.verf(ster(16, 16, 14, 3.4, 4), (255, 255, 255)), d.verf(ster(16, 16, 9, 3, 4, math.pi / 4), (255, 255, 255), .8)
    for a, b in (((0, 0), (32, 0)), ((32, 0), (32, 32)), ((32, 32), (0, 32)), ((0, 32), (0, 0))):
        d.verf(lijn(*a, *b, 2.4), hex_("9fd8ff"))
    for x, y in ((3, 3), (29, 3), (3, 29), (29, 29)):
        d.verf(ster(x, y, 3.2, 1.2, 4), (255, 255, 255))
    return d.beeld()


def bol(i, licht, midden, donker, teken, n=8):
    """Gloeiende steen met een teken: maan, blad of rune."""
    d, r, p = Doek(), np.hypot(X - 16, Y - 16), puls(i, n)
    d.verf(np.ones((N, N), bool), hex_(donker))
    golf = np.sin(X * .5 + 2 * np.sin(Y * .35 + i / n * 2 * math.pi)) * .5 + .5
    d.verf(golf > .55, hex_(midden), .55), d.verf(golf > .85, hex_(licht), .5)
    for s, a in ((13, .35), (10.5, .6), (8.5 + p, .95)):
        d.verf(r < s, hex_(licht), a)
    if teken == "maan":
        d.verf(maan(15.2, 16, 7), hex_(donker)), d.verf(ster(21, 13, 2.6, 1, 4), hex_(donker))
    elif teken == "blad":
        d.verf(veelhoek((16, 7), (22, 13), (21, 20), (16, 25), (11, 20), (10, 13)), hex_(donker)), d.verf(lijn(16, 9, 16, 25, 1), hex_(licht))
        for y in (13, 17, 21):
            d.verf(lijn(16, y, 20, y - 3, .8) | lijn(16, y, 12, y - 3, .8), hex_(licht))
    else:
        d.verf(kromme([(12, 9), (20, 9), (12, 16), (20, 23), (12, 23)], 2) | lijn(16, 7, 16, 25, 1.4), hex_(donker))
    rand = (X < 2) | (X > 30) | (Y < 2) | (Y > 30)
    d.verf(rand, hex_(midden)), d.verf((X < 1) | (Y < 1), hex_(licht), .8)
    return d.beeld()


# ── Boekenkasten ─────────────────────────────────────────────
RUGGEN = ["8a2f3c", "2f5aa8", "3c8a4a", "7a3fb8", "c0762a", "226a78", "a83a86", "4a4a9a", "b89a3a", "5a2a5a", "3a7a6a", "a04a2a"]


def planken(d):
    hout = tinten(hex_("6a4326"), 7)
    d.verf(np.ones((N, N), bool), hout[3])
    for y in range(32):
        d.verf(vak(0, y, 32, y + 1) & (np.sin(X * .4 + y * 2.1) > .7), hout[2])
    return hout


def rug(d, x, y, breed, hoog, kleur, versier, gloed=0.0):
    t = tinten(kleur, 7)
    d.verf(vak(x, y, x + breed, y + hoog), t[3]), d.verf(vak(x, y, x + 1, y + hoog), t[5]), d.verf(vak(x + breed - 1, y, x + breed, y + hoog), t[1])
    for q in (1, hoog - 2):
        d.verf(vak(x, y + q, x + breed, y + q + 1), hex_("ffd666"))
    mx, my = x + breed / 2, y + hoog / 2
    wit = meng(hex_("ffe9a0"), (255, 255, 255), gloed)
    if gloed:
        d.verf(vak(x + 1, y + 3, x + breed - 1, y + hoog - 3), hex_("a8f4ff"), .5 * gloed)
    if versier == 0:
        d.verf(ster(mx, my, min(breed, 5) / 2 + .6, .8, 4), wit)
    elif versier == 1:
        d.verf(vak(x + 1, my - 1, x + breed - 1, my), wit), d.verf(vak(x + 1, my + 1, x + breed - 1, my + 2), wit, .7)
    elif versier == 2:
        d.verf(maan(mx, my, min(breed, 5) / 2 + .2), wit)


def boekenkast(i):
    """Twee planken vol toverboeken; af en toe licht er een ruggetje op."""
    d, hout, r = Doek(), None, np.random.default_rng(12)
    hout = planken(d)
    nr = 0
    for y in (2, 18):
        d.verf(vak(1, y, 31, y + 12), hex_("1c1020"))
        x = 1
        while x < 31:
            b = min(int(r.integers(3, 6)), 31 - x)
            if b < 3:
                break
            h = int(r.integers(9, 13))
            rug(d, x, y + 12 - h, b, h, hex_(RUGGEN[nr * 5 % len(RUGGEN)]), nr % 3, puls(i, 8, nr * .37) if nr % 4 == 1 else 0)
            x, nr = x + b, nr + 1
    for y in (0, 14, 16, 30):
        d.verf(vak(0, y, 32, y + 2), hout[4 if y % 16 == 0 else 2]), d.verf(vak(0, y, 32, y + 1), hout[5])
    for x in (0, 31):
        d.verf(vak(x, 0, x + 1, 32), hout[2])
    return d.beeld()


def vakkenkast(vol):
    d = Doek()
    hout = planken(d)
    for rij in range(2):
        for k in range(3):
            x, y = 1 + k * 10.4, 2 + rij * 15
            x = round(x)
            d.verf(vak(x, y, x + 9, y + 12), hex_("180d1c")), d.verf(vak(x, y, x + 9, y + 1), hex_("0c0610"))
            if vol:
                nr = rij * 3 + k
                rug(d, x + 1, y + 1, 4, 11, hex_(RUGGEN[nr * 2]), nr % 3), rug(d, x + 5, y + 2, 3, 10, hex_(RUGGEN[nr * 2 + 1 if nr < 5 else 3]), (nr + 1) % 3)
    d.verf((X < 1) | (X > 31) | (Y < 1) | (Y > 31), hout[5])
    for x in (10.6, 21):
        d.verf(vak(x - .6, 1, x + .6, 31), hout[4])
    for x, y in ((10.6, 16), (21, 16)):
        d.verf(ster(x, y, 2.6, 1.1, 4), GOUD)
    return d.beeld()


def kastzij():
    d = Doek()
    hout = planken(d)
    d.verf((X < 2) | (X > 30) | (Y < 2) | (Y > 30), hout[5]), d.verf(vak(5, 5, 27, 27) & ~vak(6, 6, 26, 26), GOUD)
    d.verf(maan(15, 16, 7), GOUD), d.verf(ster(21, 12, 3, 1.2, 4), GOUD)
    return d.beeld()


# ── Steen en metaal ──────────────────────────────────────────
def goud():
    d = Doek()
    d.bol(np.ones((N, N), bool), hex_("f0b428"))
    d.verf(np.ones((N, N), bool), hex_("f2ba34"))
    t = tinten(hex_("f2b632"), 8)
    d.verf((X < 2) | (Y < 2), t[7]), d.verf((X > 30) | (Y > 30), t[1]), d.verf(vak(3, 3, 29, 29) & ~vak(4, 4, 28, 28), t[2])
    for hx, hy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):                # krullen in de hoeken
        p = [(16 + hx * (10.5 - 6 * math.cos(a) * (1 - a / 8)), 16 + hy * (10.5 - 6 * math.sin(a) * (1 - a / 8))) for a in np.linspace(-.3, 4.6, 14)]
        d.verf(kromme([(x + .7, y + .7) for x, y in p], 1.1), t[1]), d.verf(kromme(p, 1.1), t[7])
    d.verf(ster(16.6, 16.6, 7, 2.8, 8), t[1]), d.verf(ster(16, 16, 7, 2.8, 8), t[6]), d.verf(cirkel(16, 16, 2.2), t[2]), d.verf(cirkel(15.6, 15.6, 1.4), (255, 255, 240))
    return d.beeld()


def steen(kleur, licht, teken):
    """Oude steen met een oplichtend teken erin gebeiteld."""
    d, t, r = Doek(), tinten(hex_(kleur), 9), np.random.default_rng(len(teken) * 7)
    ruis = r.random((N // 2, N // 2)).repeat(2, 0).repeat(2, 1)
    for i in range(4):
        d.verf((ruis > i / 4), t[3 + i // 2])
    d.verf((X < 1.5) | (Y < 1.5), t[7]), d.verf((X > 30.5) | (Y > 30.5), t[1]), d.verf(vak(3, 3, 29, 29) & ~vak(4.2, 4.2, 27.8, 27.8), t[1]), d.verf(vak(4.2, 4.2, 29, 5.2) | vak(4.2, 4.2, 5.2, 29), t[6])
    if teken == "maan":
        m = maan(15, 16, 8.4) | ster(21.5, 14.5, 3.6, 1.4, 5)
    elif teken == "oog":
        m = (ellips(16, 16, 10, 6) & ~ellips(16, 16, 8.4, 4.4)) | cirkel(16, 16, 2.6) | lijn(16, 6, 16, 8.4, 1.4) | lijn(9, 7.6, 10.6, 9.6, 1.4) | lijn(23, 7.6, 21.4, 9.6, 1.4) | lijn(16, 23.6, 16, 26, 1.4)
    else:
        m = (ster(16, 16, 11, 2.6, 4) | ster(16, 16, 7.4, 2.6, 4, math.pi / 4)) & ~cirkel(16, 16, 2.6) | cirkel(16, 16, 1.4)
    s = np.roll(m, 1, (0, 1)) & ~m
    return d.verf(s, t[0]).verf(m, hex_(licht)).beeld()


def huilsteen(i):
    """Magische deur en gloeiend gesteente: paarse wervels met runen die aan en uit gaan."""
    d = Doek()
    d.verf(np.ones((N, N), bool), hex_("150a26"))
    f = i / 8 * 2 * math.pi
    g = np.sin(X / N * 4 * math.pi + 1.6 * np.sin(Y / N * 2 * math.pi + f)) + np.sin(Y / N * 4 * math.pi + 1.3 * np.sin(X / N * 2 * math.pi - f))
    for grens, k in ((.3, "2c1150"), (.9, "4c1c8c"), (1.35, "7c36d8"), (1.72, "c48cff")):
        d.verf(g > grens, hex_(k))
    for k, (x, y) in enumerate(((6, 7), (23, 6), (14, 18), (27, 22), (6, 26))):
        a = puls(i, 8, k * .21)
        m = [ster(x, y, 3.4, 1.3, 4), kromme([(x - 2, y - 3), (x + 2, y - 3), (x - 2, y + 3), (x + 2, y + 3)], 1), maan(x, y, 3), lijn(x, y - 3, x, y + 3, 1) | lijn(x, y - 1, x + 2, y - 3, 1) | lijn(x, y + 1, x - 2, y - 1, 1)][k % 4]
        d.verf(m, hex_("f6d8ff"), .25 + .75 * a)
    return d.beeld()


# ── Glas-in-lood ─────────────────────────────────────────────
def glas(kleur):
    d, k = Doek(), hex_(VERF[kleur])
    t = tinten(k, 9)
    u, v = (X + Y) % 16, (X - Y) % 16
    veld = ((X + Y) // 16 + (X - Y + 32) // 16) % 3
    for i, k2 in enumerate((k, t[7], t[5])):
        d.verf(veld == i, k2, .58)
    d.verf((u > 3) & (u < 4.6) & (v > 3) & (v < 11), (255, 255, 255), .45)                 # glans in elk ruitje
    lood = (np.minimum(u, 16 - u) < .8) | (np.minimum(v, 16 - v) < .8)
    d.verf(lood, hex_("4a4058")), d.verf((np.minimum(u, 16 - u) < .8) & (v > 1), hex_("7a6e8c"), .6)
    d.verf(cirkel(16, 16, 5.6), hex_("4a4058")), d.verf(cirkel(16, 16, 4.5), t[7], .85), d.verf(ster(16, 16, 4.4, 1.9, 5), (255, 250, 220))
    for x, y in ((0, 0), (32, 0), (0, 32), (32, 32)):
        d.verf(cirkel(x, y, 3), hex_("d9a441"))
    d.verf((X < 1) | (X > 31) | (Y < 1) | (Y > 31), hex_("3a3048"))
    return d.beeld()


def glasrand():
    d = Doek()
    d.verf(vak(14, 0, 18, 32), hex_("4a4058")), d.verf(vak(14, 0, 15, 32), hex_("7a6e8c"))
    for y in range(4, 32, 8):
        d.verf(vak(14, y, 18, y + 2), hex_("d9a441"))
    return d.beeld()


# ── Bloemen ──────────────────────────────────────────────────
def bloem(soort, blad, hart, tweede=None):
    """Lichtgevende toverbloem. soort: ster, klok, tulp, pluis, kelk, veld."""
    d, k = Doek(), hex_(blad)
    groen = hex_("3f9a5a")
    steel = lambda p: (d.bol(buiten_(kromme(p, 1.2)), groen), d.verf(kromme(p, .8), hex_("7ee08a")))
    loof = lambda x, y, r: d.bol(veelhoek((x, y), (x + r * 5, y - 7), (x + r * 8, y - 8), (x + r * 6, y - 1)), groen)
    if soort == "ster":
        steel([(16, 32), (15.4, 24), (16, 14)]), loof(16, 30, 1), loof(15, 28, -1)
        d.bol(ster(16, 10, 9.4, 4.2, 5), k), d.verf(ster(16, 10, 5, 2.2, 5), tinten(k)[5]), d.bol(cirkel(16, 10, 2.6), hex_(hart))
    elif soort == "klok":
        steel([(13, 32), (13, 20), (16, 9), (21, 7)]), loof(13, 31, -1), loof(13, 27, 1)
        for x, y, s in ((21, 9, 1), (11, 14, .8), (19, 18, .75)):
            d.bol(veelhoek((x - 2 * s, y), (x + 2 * s, y), (x + 5 * s, y + 8 * s), (x + 2 * s, y + 7 * s), (x, y + 9 * s), (x - 2 * s, y + 7 * s), (x - 5 * s, y + 8 * s)), k), d.verf(cirkel(x, y + 9.5 * s, 1.3 * s), hex_(hart))
    elif soort == "tulp":
        steel([(16, 32), (16, 16)]), loof(16, 32, 1), loof(16, 32, -1)
        d.bol(veelhoek((9, 5), (12.6, 8.6), (16, 3), (19.4, 8.6), (23, 5), (22.4, 14), (16, 18), (9.6, 14)), k), d.verf(veelhoek((16, 6), (18.6, 12), (16, 16), (13.4, 12)), tinten(k)[5]), d.verf(ster(16, 11.5, 2.4, 1, 4), hex_(hart))
    elif soort == "pluis":
        steel([(16, 32), (16.6, 22), (16, 10)]), loof(16, 31, 1)
        for i in range(14):
            h = i * math.tau / 14
            d.verf(lijn(16, 10, 16 + 7.6 * math.cos(h), 10 + 7.6 * math.sin(h), .7), tinten(k)[3 + i % 2]), d.verf(ster(16 + 7.8 * math.cos(h), 10 + 7.8 * math.sin(h), 2.2, .9, 4), k if i % 2 else hex_(tweede or hart))
        d.bol(cirkel(16, 10, 2.8), hex_(hart))
    elif soort == "kelk":
        steel([(16, 32), (17, 24), (15, 17), (16, 12)]), loof(16, 30, -1), loof(16, 26, 1)
        for h in (-1.15, 1.15, -.55, .55, 0):
            d.bol(veelhoek((16, 15), (16 + 9 * math.sin(h) - 2.4, 12 - 8 * math.cos(h)), (16 + 12 * math.sin(h), 13 - 11 * math.cos(h)), (16 + 9 * math.sin(h) + 2.4, 12 - 8 * math.cos(h))), k)
        d.verf(cirkel(16, 13, 2.2), hex_(hart))
    else:                                    # een veldje kleine bloemetjes
        for x, y, s in ((7, 12, 3.6), (16, 7, 4), (25, 12, 3.6), (11, 20, 3), (21, 20, 3.2)):
            steel([(16 + (x - 16) * .3, 32), (x, y)]), d.bol(ster(x, y, s, s * .55, 5), k), d.verf(cirkel(x, y, 1.1), hex_(hart))
    return d.gloed(k, 1, .35).beeld()


def buiten_(m):
    from doek import buiten
    return buiten(m)


BLOEMEN = {"allium": ("pluis", "c07aff", "ffd6ff", "ff8ae0"), "blue_orchid": ("kelk", "4ac8ff", "fff6b0"), "cornflower": ("ster", "4a6aff", "a8f4ff"), "azure_bluet": ("veld", "eaf6ff", "ffd24a"), "oxeye_daisy": ("ster", "ffffff", "ffb82a"),
           "lily_of_the_valley": ("klok", "f2fff6", "ffe27a"), "poppy": ("kelk", "ff4a5a", "ffe27a"), "dandelion": ("pluis", "ffd93a", "fff6c0"), "pink_tulip": ("tulp", "ff8ac8", "fff0b0"), "orange_tulip": ("tulp", "ff9a3a", "fff0b0"),
           "white_tulip": ("tulp", "f6f2ff", "c8a0ff"), "red_tulip": ("tulp", "f0404a", "ffd24a")}
LAMPEN = {"lantern": ("e8a83a", "3a1550", "ff9a5a", "ster"), "soul_lantern": ("a8b4d8", "0e2a48", "6af0ff", "maan"), "copper_lantern": ("d8785a", "12361e", "9aff8a", "dwaal")}


def pak(js, png):
    acht, tb = range(8), "assets/minecraft/textures/block/"
    for naam, (m, g, l, v) in LAMPEN.items():
        png(f"{tb}{naam}.png", [lantaarn(i, hex_(m), g, l, v) for i in acht], 3)
    for kleur in (None, *VERF):
        for aan in (False, True):
            png(f"{tb}{kleur + '_' if kleur else ''}candle{'_lit' if aan else ''}.png", kaars(kleur, aan))
    png("assets/minecraft/textures/particle/flame.png", vlam())
    png(f"{tb}end_rod.png", [staafje(i) for i in acht], 3)
    png(f"{tb}iron_chain.png", ketting(hex_("e0a838"))), png(f"{tb}copper_chain.png", ketting(hex_("d8785a")))
    png(f"{tb}sea_lantern.png", [zeelamp(i) for i in range(5)], 5)
    for naam, a in {"pearlescent_froglight": ("fff0ff", "e0a0ff", "7a48c8", "maan"), "verdant_froglight": ("f0ffd8", "a0f08a", "2f8a4a", "blad")}.items():
        for kant in ("side", "top"):
            png(f"{tb}{naam}_{kant}.png", [bol(i, *a) for i in acht], 4)
    png(f"{tb}shroomlight.png", [bol(i, "fff2c0", "ffb84a", "b8581a", "rune") for i in acht], 4)
    png(f"{tb}redstone_lamp_on.png", [bol(i, "ffe0c0", "ff8a4a", "9a2418", "rune") for i in acht], 4)
    png(f"{tb}bookshelf.png", [boekenkast(i) for i in acht], 5)
    png(f"{tb}chiseled_bookshelf_occupied.png", vakkenkast(True)), png(f"{tb}chiseled_bookshelf_empty.png", vakkenkast(False)), png(f"{tb}chiseled_bookshelf_side.png", kastzij()), png(f"{tb}chiseled_bookshelf_top.png", kastzij())
    png(f"{tb}gold_block.png", goud()), png(f"{tb}crying_obsidian.png", [huilsteen(i) for i in acht], 4)
    png(f"{tb}chiseled_stone_bricks.png", steen("8a8894", "9af4ff", "maan")), png(f"{tb}chiseled_deepslate.png", steen("4a4a58", "c69aff", "oog")), png(f"{tb}chiseled_polished_blackstone.png", steen("3a3446", "ffcf5a", "ster"))
    for kleur in VERF:
        png(f"{tb}{kleur}_stained_glass.png", glas(kleur)), png(f"{tb}{kleur}_stained_glass_pane_top.png", glasrand())
    for naam, a in BLOEMEN.items():
        png(f"{tb}{naam}.png", bloem(*a))
        js(f"assets/minecraft/models/block/{naam}.json", {"ambientocclusion": False, "textures": {"particle": f"minecraft:block/{naam}", "cross": f"minecraft:block/{naam}"}, "elements": [
            {"from": [.8, 0, 8], "to": [15.2, 16, 8], "light_emission": 9, "shade": False, "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True}, "faces": {k: {"uv": [0, 0, 16, 16], "texture": "#cross"} for k in ("north", "south")}},
            {"from": [8, 0, .8], "to": [8, 16, 15.2], "light_emission": 9, "shade": False, "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True}, "faces": {k: {"uv": [0, 0, 16, 16], "texture": "#cross"} for k in ("west", "east")}}]})
