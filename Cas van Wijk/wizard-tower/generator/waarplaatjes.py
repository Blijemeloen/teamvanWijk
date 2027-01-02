"""Plaatjes voor wat je in de Toversteeg koopt: spreuken, spreukboeken en snoep."""
import math

import numpy as np
from PIL import Image

from doek import N, X, Y, Doek, cirkel, ellips, hex_, kromme, lijn, ster, tinten, veelhoek

GOUD, WIT = hex_("ffc93c"), (255, 255, 255)
boog = lambda x, y, r, a, b, n=14: [(x + r * math.cos(math.radians(h)), y + r * math.sin(math.radians(h))) for h in np.linspace(a, b, n)]


# ── Spreuken ─────────────────────────────────────────────────
def lamp():
    d = Doek()
    for i in range(8):
        h = i * math.pi / 4
        r = 14 if i % 2 == 0 else 11.5
        d.verf(lijn(16 + 9.5 * math.cos(h), 16 + 9.5 * math.sin(h), 16 + r * math.cos(h), 16 + r * math.sin(h), 1.6), hex_("ffe27a"))
    d.bol(cirkel(16, 16, 8), hex_("ffd24a")), d.verf(cirkel(16, 16, 5.6), hex_("fff0a8")), d.verf(ster(16, 16, 5.4, 2.3, 5), WIT)
    return d.omlijn().gloed(hex_("ffe27a"), 3, .5)


def vonken():
    d = Doek()
    for i, k in enumerate(("ff5a8a", "ffd24a", "6ae0ff", "b47aff", "7af08a", "ff9a4a") * 2):
        h = i * math.tau / 12 + .12
        r = 13 if i % 2 == 0 else 9.5
        d.verf(lijn(16 + 4.5 * math.cos(h), 16 + 4.5 * math.sin(h), 16 + (r - 2.6) * math.cos(h), 16 + (r - 2.6) * math.sin(h), 1.5), hex_(k)), d.verf(ster(16 + r * math.cos(h), 16 + r * math.sin(h), 2.6, 1.1, 4), tinten(hex_(k))[5])
    return d.verf(ster(16, 16, 6, 2.5, 5), hex_("fff6c8")).verf(cirkel(16, 16, 1.8), WIT).omlijn()


def sleutel():
    d = Doek()
    m = (cirkel(10.5, 10.5, 7) & ~cirkel(10.5, 10.5, 3.6)) | lijn(15, 15, 27, 27, 3) | lijn(22, 22, 25.6, 18.4, 2.6) | lijn(26, 26, 29, 23, 2.6)
    d.bol(m, hex_("f2b630")), d.bol(ster(10.5, 10.5, 3, 1.5, 4), hex_("5fe8ff"))
    return d.omlijn().gloed(hex_("b25cff"), 3, .6).glinster(7, 6, 2).glinster(25, 11, 2, hex_("d79bff")).glinster(9, 26, 2, hex_("d79bff"))


def bloei():
    d = Doek()
    d.verf(kromme([(16, 31), (15, 25), (16, 17)], 1.8), hex_("3f9a5a"))
    for s in (1, -1):
        d.bol(veelhoek((16, 29), (16 + s * 7, 22), (16 + s * 13, 22), (16 + s * 9, 29)), hex_("4fb85a"))
    for i in range(6):
        h = i * math.pi / 3 + math.pi / 6
        d.bol(ellips(16 + 6.4 * math.cos(h), 12 + 6.4 * math.sin(h), 4.1, 4.1), hex_("ff7ac0" if i % 2 else "ff9ad4"))
    d.bol(cirkel(16, 12, 3.8), hex_("ffd24a"))
    return d.omlijn().glinster(5, 6, 2, hex_("ffe27a")).glinster(27, 5, 2, hex_("b8f4ff"))


def haas():
    d, k = Doek(), hex_("e8d2b0")
    for p in ((21, 9, 15, 1), (24, 9, 20.5, .5)):                      # oren naar achteren: hij rent
        d.bol(lijn(*p[:2], p[2], p[3] + 1.5, 3.4), k)
    d.bol(ellips(13, 17, 8.6, 5.6) | cirkel(7.5, 18, 5) | lijn(19, 14, 23, 11, 6), k), d.bol(cirkel(24, 11.5, 4.4), k)
    d.bol(lijn(8, 22, 2.5, 27.5, 3.2) | lijn(18, 20, 26.5, 23.5, 2.8) | lijn(16, 20, 23, 27, 2.6), k), d.bol(cirkel(3.4, 14, 2.6), (255, 250, 240))
    d.verf(cirkel(25.4, 10.6, 1.1), hex_("2a1420")), d.verf(cirkel(28, 12.6, .9), hex_("ff7a9a"))
    d.omlijn()
    for y, x1, x2 in ((22.5, 9, 14), (26, 10, 17), (30, 5, 13)):
        d.onder(lijn(x1, y, x2, y, 1.2), hex_("8ae8ff"))
    return d


def zweef():
    d = Doek()
    for s in (-1, 1):                        # twee vleugels
        for i, (r, y, k) in enumerate(((14, 7, "ffffff"), (12, 11.5, "e4f2ff"), (9.4, 15.5, "c4e0ff"), (6.5, 19, "a4ccff"))):
            d.bol(veelhoek((16 + s * 2, 13 + i * 2), (16 + s * r * .6, y - 3), (16 + s * r, y - 1.5), (16 + s * r * .85, y + 2.4), (16 + s * 2, 17 + i * 2)), hex_(k))
    d.bol(veelhoek((16, 6), (19.4, 13), (16, 24), (12.6, 13)), hex_("7ac8ff")), d.omlijn()
    for x, y, h in ((9, 31, 4), (16, 31, 5), (23, 31, 4)):
        d.onder(lijn(x, y, x, y - h, 1.3) | lijn(x, y - h, x - 2, y - h + 2, 1.2) | lijn(x, y - h, x + 2, y - h + 2, 1.2), hex_("9af0ff"))
    return d


def gekke_hoed():
    d = Doek()
    d.bol(ellips(16, 24, 14, 4.4), hex_("7a3fc4")), d.bol(veelhoek((7, 23), (11, 9), (20, 3), (28, 6), (21, 9), (25, 23)), hex_("8f50dc"))
    d.verf(veelhoek((7.5, 23), (8.6, 18.6), (23.8, 18.6), (25, 23)) & ~ellips(16, 24, 14, 1.2), hex_("7af08a"))
    vraag = kromme([(12.6, 9.6), (13.6, 7.6), (17, 7.2), (18.8, 9.2), (17.6, 11.4), (16, 12.6), (16, 14)], 1.7) | cirkel(16, 16.5, 1.1)
    d.verf(np.roll(vraag, 1, (0, 1)), hex_("3c1a6a")), d.verf(vraag, hex_("ffe27a"))
    return d.omlijn().glinster(4, 10, 2, hex_("ffe27a")).glinster(28, 14, 2, hex_("7af08a"))


def klein():
    d, k = Doek(), hex_("a8a4b8")
    d.verf(kromme([(7, 24), (3, 22), (3, 17), (6, 14), (5, 10)], 1.6), hex_("ff9ab8"))
    d.bol(ellips(14.5, 21, 9.5, 7.2), k), d.bol(veelhoek((18, 15), (25, 14.6), (30, 22.5), (24, 26), (17, 26)), k)
    for x, y, r in ((16.5, 11.5, 4.8), (24, 12, 4)):
        d.bol(cirkel(x, y, r), k), d.verf(cirkel(x + .3, y + .4, r - 2), hex_("ffb4c8"))
    d.verf(cirkel(24.4, 19, 1.5), hex_("241430")), d.verf(cirkel(24, 18.5, .6), WIT), d.verf(cirkel(29.6, 22.2, 1.4), hex_("ff6a94"))
    for x in (11, 19):
        d.verf(ellips(x, 28.2, 2.6, 1.3), hex_("ffb4c8"))
    return d.omlijn().glinster(8, 6, 2, hex_("d79bff")).glinster(28, 5, 1, hex_("d79bff"))


def reus():
    """Een enorme laars naast een piepklein huisje."""
    d = Doek()
    d.bol(veelhoek((11, 2), (22, 2), (21.6, 17), (30, 21), (31, 28), (10, 28)), hex_("8a5230")), d.bol(veelhoek((9.6, 1), (23.4, 1), (23, 7), (10, 7)), hex_("c99a5a"))
    d.verf((X > 10) & (X < 31) & (Y > 27) & (Y < 30), hex_("3c2218")), d.verf((X > 10.6) & (X < 22) & (Y > 15) & (Y < 18), GOUD), d.verf((X > 14) & (X < 18) & (Y > 14.4) & (Y < 18.6) & ~((X > 15) & (X < 17) & (Y > 15.4) & (Y < 17.6)), hex_("ffe9a0"))
    d.bol((X > 1.6) & (X < 7.6) & (Y > 24) & (Y < 30), hex_("e8dcc0")), d.bol(veelhoek((.4, 24.6), (4.6, 20), (8.8, 24.6)), hex_("d8463c")), d.verf((X > 4) & (X < 6) & (Y > 27) & (Y < 30), hex_("5a3a20"))
    d.omlijn()
    return d.onder(lijn(4.6, 17, 4.6, 7, 1.5) | lijn(4.6, 7, 2, 10, 1.4) | lijn(4.6, 7, 7.2, 10, 1.4), hex_("7af08a"))


def spoor():
    d = Doek()
    for i, k in enumerate(("ff5a6a", "ffa03c", "ffe14d", "6ae07a", "5ab8ff", "b47aff")):
        r = 14.4 - i * 1.7
        d.verf(cirkel(16, 20, r) & (Y < 23), hex_(k))
    d.verf(cirkel(16, 20, 4.2), (0, 0, 0))
    d.p[cirkel(16, 20, 4.2) | (Y >= 23)] = 0
    for x in (6.6, 25.4):
        d.bol(cirkel(x - 2.6, 25.4, 3) | cirkel(x + 2.6, 25.6, 2.8) | cirkel(x, 23.6, 3.6) | ((np.abs(X - x) < 4.4) & (Y > 24.6) & (Y < 28.4)), (244, 248, 255))
    return d.omlijn().glinster(16, 15, 3).glinster(5, 6, 2, hex_("ffe27a")).glinster(27, 6, 2, hex_("ffe27a"))


def dier():
    """Sterrenbeeld van een vos op een nachtblauwe schijf."""
    d = Doek()
    d.bol(cirkel(16, 16, 14.6), hex_("2a3a94")), d.verf(cirkel(16, 16, 13), hex_("16205c"))
    for x, y in ((6, 11), (25, 24), (14, 5.5), (23, 20), (8, 25), (18, 27)):
        d.verf(cirkel(x, y, .7), hex_("9ab0ff"))
    p = [(20, 6.4), (21.6, 10.4), (26, 13), (21, 14.6), (19.6, 18), (20.6, 25), (17.6, 19), (11.6, 18.4), (9.6, 25), (9, 17.4), (4.6, 12.4), (11.4, 14), (17, 12.6), (17.4, 7.6), (20, 6.4)]
    d.verf(veelhoek(*p), hex_("4a6af0"), .55), d.verf(kromme(p, 1), hex_("a8d8ff"))
    for i, (x, y) in enumerate(p):
        d.verf(ster(x, y, 2.4 if i % 3 == 0 else 1.5, .8, 4), WIT)
    return d.verf(cirkel(22.4, 12.2, .9), hex_("ffe27a")).omlijn().gloed(hex_("6a8aff"), 1, .5)


def straal():
    """Een lichtstraal schuin door de lucht, half groen en half rood, met een knal waar hij raakt."""
    d = Doek()
    d.verf(lijn(3, 29, 14, 18, 4.4), hex_("2fdc5a")), d.verf(lijn(12, 20, 22, 10, 4.4), hex_("ff3a4a")), d.verf(lijn(3, 29, 22, 10, 1.7), WIT)
    d.bol(ster(23, 9, 8.4, 3.4, 8), hex_("ffe27a")), d.verf(ster(23, 9, 4.2, 1.8, 4), WIT)
    return d.omlijn().gloed(hex_("7affa0"), 2, .5).glinster(8, 12, 2, hex_("7affa0")).glinster(26, 24, 2, hex_("ff9aa4"))


SPREUKEN = {"lamp": (lamp, "c98a1e"), "vonken": (vonken, "3a2a8a"), "sleutel": (sleutel, "6a2fa8"), "bloei": (bloei, "2f7a48"), "haas": (haas, "2a7ab0"), "zweef": (zweef, "4a62c8"), "hoed": (gekke_hoed, "b83a7a"),
            "klein": (klein, "4a8a8a"), "reus": (reus, "a8452a"), "spoor": (spoor, "e8e4f4"), "dier": (dier, "1a2050"), "straal": (straal, "0f5a3a")}


def boek(d_id):
    """Spreukboek: band in eigen kleur, gouden hoeken en sluiting, met de spreuk op de voorkant."""
    teken, kleur = SPREUKEN[d_id]
    d, t = Doek(), tinten(hex_(kleur), 8)
    d.verf((X > 5) & (X < 29) & (Y > 4) & (Y < 31), hex_("f2e6c8"))
    for y in range(6, 31, 2):
        d.verf((X > 26) & (X < 28) & (Y > y) & (Y < y + 1), hex_("c8b890"))
    for x in range(7, 27, 3):
        d.verf((Y > 28) & (Y < 30) & (X > x) & (X < x + 1), hex_("c8b890"))
    d.verf((X > 3) & (X < 27) & (Y > 1) & (Y < 28), t[3]), d.verf((X > 3) & (X < 27) & (Y > 1) & (Y < 2), t[6]), d.verf((X > 26) & (X < 27) & (Y > 1) & (Y < 28), t[5]), d.verf((X > 3) & (X < 27) & (Y > 27) & (Y < 28), t[1])
    d.verf((X > 3) & (X < 7) & (Y > 1) & (Y < 31), t[1]), d.verf((X > 4) & (X < 5) & (Y > 1) & (Y < 31), t[4]), d.verf((X > 3) & (X < 29) & (Y > 30) & (Y < 31), t[1]), d.verf((X > 28) & (X < 29) & (Y > 5) & (Y < 31), t[2])
    for y in (6, 22):                        # ribben op de rug
        d.verf((X > 3) & (X < 7) & (Y > y) & (Y < y + 1), GOUD)
    for hx, hy, sx, sy in ((26, 2, -1, 1), (26, 27, -1, -1), (8, 2, 1, 1), (8, 27, 1, -1)):
        d.verf(veelhoek((hx, hy), (hx + sx * 4.6, hy), (hx, hy + sy * 4.6)), GOUD), d.verf(veelhoek((hx, hy), (hx + sx * 2, hy), (hx, hy + sy * 2)), hex_("fff0b0"))
    d.verf(cirkel(17, 14.6, 8.6), t[1]), d.verf(cirkel(17, 14.6, 8.6) & ~cirkel(17, 14.6, 7.7), GOUD)
    im = d.omlijn().beeld()
    klein_ = teken().beeld().resize((15, 15), Image.LANCZOS)
    im.alpha_composite(klein_, (9, 7))
    return im


# ── Snoep ────────────────────────────────────────────────────
def boon():
    d = Doek()
    for x, y, h, k in ((10, 11, .5, "ff5a8a"), (22, 10, -.6, "6ad8f0"), (8, 23, -.4, "ffd24a"), (20, 23, .35, "9ae04a"), (16, 16.6, 1.2, "b06af0")):
        c, s = math.cos(h), math.sin(h)
        u, v = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c
        m = (u / 6.8) ** 2 + ((v - .09 * u * u + 1.2) / 4.2) ** 2 <= 1
        b = Doek().bol(m, hex_(k))
        r = np.random.default_rng(int(x))
        for _ in range(7):
            q = r.random(2) * 9 - 4.5
            b.verf(cirkel(x + q[0], y + q[1], .6) & m, tinten(hex_(k))[1])
        b.verf(((u + 2.6) / 2) ** 2 + ((v + 1.5) / .9) ** 2 <= 1, WIT, .85)
        d.plus(b.omlijn())
    return d


def kikker():
    d, k = Doek(), hex_("3c4a34")
    d.bol(ellips(6.6, 24, 5.6, 4.6) | ellips(25.4, 24, 5.6, 4.6), k), d.bol(ellips(16, 20, 10.4, 9.4), k), d.bol(cirkel(10, 9.4, 4.4) | cirkel(22, 9.4, 4.4), k)
    for x in (10, 22):
        d.bol(cirkel(x, 9, 2.9), hex_("ffe14d")), d.verf(ellips(x, 9, 2.2, 1), hex_("16101a")), d.verf(cirkel(x - 1, 8, .6), WIT)
    d.verf(ellips(16, 24, 6.4, 4), hex_("6a7c52")), d.verf(kromme([(9, 17), (12, 19), (16, 19.8), (20, 19), (23, 17)], 1.2), hex_("141812"))
    for x in (3, 6.4, 9.8, 22.2, 25.6, 29):
        d.bol(cirkel(x, 28.6, 1.7), k)
    r = np.random.default_rng(4)
    for _ in range(26):                      # suiker
        x, y = r.integers(5, 27), r.integers(11, 28)
        d.verf((X > x) & (X < x + 1) & (Y > y) & (Y < y + 1) & (d.p[..., 3] > .5), (226, 246, 210), .8)
    return d.omlijn()


def veer():
    d = Doek()
    as_ = [(5, 29), (10, 22), (16, 15), (23, 8), (28, 3)]
    for i in range(15):
        t = i / 14
        x, y = 9 + 18 * t, 23 - 19 * t
        b = 7.4 * math.sin(math.pi * (.16 + .78 * t))
        k = [hex_(q) for q in ("ffe14d", "ffb84a", "ff7ab0", "c07af0", "6ac8ff")][min(4, int(t * 5))]
        d.verf(lijn(x, y, x - b * .75, y - b * .95, 1.9), tinten(k)[4]), d.verf(lijn(x, y, x + b * .95, y + b * .5, 1.9), tinten(k)[3])
    d.verf(kromme(as_, 1.5), WIT)
    r = np.random.default_rng(8)
    vol = d.p[..., 3] > .5
    for _ in range(38):
        x, y = r.integers(4, 30), r.integers(2, 29)
        d.verf((X > x) & (X < x + 1) & (Y > y) & (Y < y + 1) & vol, WIT, .9)
    return d.omlijn()


def gloei():
    d = Doek()
    d.bol(cirkel(18, 12, 10.4), hex_("7cf25a"), diep=8), d.verf(cirkel(18, 12, 6), hex_("c8ff9a"), .5), d.verf(ellips(13.6, 7, 2.8, 1.8), WIT, .95), d.verf(cirkel(23, 17, 1.2), WIT, .7)
    d.bol(veelhoek((3, 20), (10, 18), (16, 25), (13, 31), (5, 30)), hex_("ff7ac0"))
    for a, b in (((6, 21), (12, 28)), ((4.4, 25), (9, 30))):
        d.verf(lijn(*a, *b, 1), hex_("ffd0e8"))
    d.verf(ster(8, 25, 2.8, 1.2, 5), WIT)
    return d.omlijn().gloed(hex_("a8ff6a"), 3, .6).glinster(28, 24, 2, hex_("d8ffb0")).glinster(4, 8, 2, hex_("d8ffb0"))


def peper():
    d = Doek()
    for m, k in ((veelhoek((20, 31), (14, 24), (15, 19), (18, 22), (20, 15), (24, 21), (27, 18), (29, 25), (26, 31)), "ff8a1e"), (veelhoek((21, 31), (18, 26), (21, 21), (24, 25), (26, 23), (26, 29)), "ffe14d")):
        d.verf(m, hex_(k))
    u = Doek()
    u.bol(veelhoek((9, 7), (16, 5), (20, 10), (20, 17), (16, 24), (8, 30), (3, 31), (8, 25), (10, 18), (8, 12)), hex_("e0281e"))
    u.verf(kromme([(11, 10), (13, 16), (11, 22)], 1.6), (255, 190, 170), .9), u.bol(veelhoek((7, 8), (10, 4), (16, 3), (20, 7), (17, 8), (14, 7), (11, 10)), hex_("4fae3c")), u.bol(lijn(13.6, 4.6, 16, 1, 2.2), hex_("3c8a30"))
    for x, y in ((15, 12), (16.4, 16.4), (13, 21)):                    # schubben, net een draak
        u.verf(kromme(boog(x, y, 2, 10, 120), .9), hex_("8a1010"))
    return d.omlijn().plus(u.omlijn()).glinster(27, 11, 2, hex_("ffe14d"))


def dieren():
    d = Doek()
    d.bol(lijn(16, 20, 16, 31, 2.2), (250, 244, 236))
    d.bol(veelhoek((5, 2), (13, 6), (6, 13)) | veelhoek((27, 2), (19, 6), (26, 13)) | ellips(16, 13, 11, 9.6), hex_("ff9a4a"))
    d.verf(veelhoek((7, 4.6), (11, 7), (7.6, 10)) | veelhoek((25, 4.6), (21, 7), (24.4, 10)), hex_("ffd0e0")), d.verf(ellips(16, 17.6, 6, 4), hex_("fff0dc"))
    for s in (-1, 1):
        d.verf(ellips(16 + s * 4.6, 12, 1.7, 2.2), hex_("2a1420")), d.verf(cirkel(16 + s * 4.6 - .6, 11.2, .7), WIT), d.verf(lijn(16 + s * 8, 16, 16 + s * 13.4, 15 + s * 0, .9) | lijn(16 + s * 8, 18, 16 + s * 13, 19, .9), hex_("fff6e6"))
        d.verf(kromme([(16, 17), (16 + s * 1.4, 19), (16 + s * 3.2, 18.4)], 1), hex_("7a2a30"))
    for y in (5, 7.4):
        d.verf(lijn(14 - (y - 5) * .2, y, 18 + (y - 5) * .2, y, 1.1), hex_("e0661e"))
    d.verf(veelhoek((14.6, 15), (17.4, 15), (16, 17)), hex_("ff5a8a")), d.bol(veelhoek((16, 25), (10, 22), (10, 28)) | veelhoek((16, 25), (22, 22), (22, 28)), hex_("6ac8ff")), d.verf(cirkel(16, 25, 1.5), hex_("e0f4ff"))
    return d.omlijn()


SNOEP = {"boon": boon, "kikker": kikker, "veer": veer, "gloei": gloei, "peper": peper, "dieren": dieren}
