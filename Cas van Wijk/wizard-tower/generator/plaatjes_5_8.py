"""Plaatjes van de producten op etage 5 tot en met 8, en de sterren op het plein."""
import colorsys
import math

import numpy as np

from doek import N, X, Y, Doek, binnen, buiten, cirkel, ellips, hex_, kromme, lijn, ster, veelhoek


def golem(n):
    d = Doek()
    klei = hex_("aab2c4" if n == 0 else "c8764a")
    if n == 0:                               # een klomp klei
        d.bol(ellips(16, 20, 9.5, 7.5) | cirkel(12, 15, 5) | cirkel(20, 16, 4.5), klei, diep=7)
        return d.omlijn(hex_("333a4c"))
    for x in (11.8, 20.2):                   # pootjes
        d.bol(ellips(x, 28, 3.1, 2.6), klei)
    d.bol(ellips(16, 21, 7.6, 7), klei, diep=6)
    d.bol(ellips(16, 10.5, 7, 6), klei, diep=6)
    if n >= 2:
        for k in (-1, 1):
            d.bol(lijn(16 + 7 * k, 17.5, 16 + 11 * k, 22, 4.2), klei)
            d.bol(cirkel(16 + 11.3 * k, 23.3, 2.7), klei)
    licht = hex_(("", "5a2a18", "5a2a18", "ffd83c", "62f4ff", "fff2a8")[n])
    for x in (13.2, 18.8):                   # ogen
        d.verf(ellips(x, 10.5, 1.9, 2.2), hex_("2a1410"))
        if n >= 3:
            d.verf(ellips(x, 10.5, 1.5, 1.8), licht)
            d.verf(cirkel(x - .4, 9.9, .6), (255, 255, 255))
    if n >= 3:
        d.verf(lijn(14.2, 14, 17.8, 14, 1), hex_("5a2a18"))
    d.verf(kromme([(12, 5.6), (13.5, 7), (12.8, 8)], .9) | kromme([(21.5, 25), (20, 24), (20.6, 22)], .9), hex_("7e3f22"))
    if n == 4:                               # ziel in zijn buik
        d.verf(cirkel(16, 21, 3.8), hex_("0e5a70"))
        d.verf(cirkel(16, 21.4, 2.6) | veelhoek((16, 16.4), (14.3, 20), (17.7, 20)), licht)
    if n == 5:                               # gouden hart en kroontje
        hart = cirkel(13.7, 20, 3) | cirkel(18.3, 20, 3) | veelhoek((10.8, 21), (21.2, 21), (16, 26.8))
        d.verf(buiten(hart), hex_("5a2408"))
        d.verf(hart, hex_("ffd23c"))
        d.verf(cirkel(13.3, 19.2, .9), (255, 255, 255))
        d.bol(veelhoek((10.5, 5.5), (10, 1), (13, 3), (16, 0), (19, 3), (22, 1), (21.5, 5.5)), hex_("ffc61c"))
        d.verf(cirkel(16, 3.8, .9), hex_("ff3d5a"))
    d.omlijn(hex_("3a1a12"))
    if n >= 3:
        d.gloed(hex_(("", "", "", "ffcf5a", "5fe8ff", "ffd94a")[n]), n - 1, .42)
    if n == 5:
        for x, y, r in ((4, 8, 2), (28, 9, 2), (3, 28, 1), (28, 29, 1)):
            d.glinster(x, y, r)
    return d


def drakenei(n):
    d = Doek()
    ei = (((X - 16) / (9.6 - .16 * np.maximum(0, 18 - Y))) ** 2 + ((Y - 17) / np.where(Y < 17, 14, 12)) ** 2) <= 1
    kl = hex_(("efe3c8", "f2a35e", "3fae7c", "d9402a", "8a4be0", "2b1b46")[n])
    d.bol(ei, kl, diep=7)
    rand = binnen(ei)
    if n in (0, 1):
        for x, y, r in ((12, 12, 1.4), (20, 15, 1.7), (14, 21, 1.9), (20, 24, 1.3), (17, 8, 1)):
            d.verf(cirkel(x, y, r) & rand, hex_("c9b48c" if n == 0 else "d9622c"))
    if n == 1:
        d.verf(cirkel(16, 19, 4.5) & rand, hex_("ffd98a"), .6)
    if n >= 2:                               # schubben
        donker = tuple(int(c * .55) for c in kl)
        licht = tuple(min(255, int(c * 1.35 + 20)) for c in kl)
        for r, y in enumerate(range(6, 31, 4)):
            for x in range(4 - 3 * (r % 2), 32, 6):
                boog = cirkel(x, y, 3.4) & ~cirkel(x, y - 1, 3.2) & (Y > y)
                d.verf(boog & rand, donker, .9)
                d.verf(cirkel(x - 1, y + .4, .8) & rand, licht, .8)
    if n == 3:                               # vlammen
        d.verf((veelhoek((7, 30), (8, 21), (11, 25), (13, 15), (16, 22), (19, 14), (21, 25), (24, 20), (25, 30))) & rand, hex_("ff9a1f"))
        d.verf((veelhoek((10, 30), (11, 26), (13, 28), (14.5, 21), (16.5, 26), (18.5, 21), (20, 28), (22, 25), (22, 30))) & rand, hex_("ffe65a"))
    if n == 4:                               # noot
        d.verf(lijn(14, 22, 14, 11, 1.5) | lijn(20, 20, 20, 9.5, 1.5) | lijn(14, 11, 20, 9.5, 2.4) | ellips(12.6, 22.3, 2.4, 1.8) | ellips(18.6, 20.3, 2.4, 1.8), (255, 240, 255))
    if n == 5:                               # het oog van de oerdraak
        scheur = kromme([(8, 12), (12, 9), (15, 11), (19, 7), (23, 11)], 1.3) | kromme([(9, 25), (13, 27), (17, 25), (22, 27)], 1.3)
        d.verf(scheur & ei, hex_("ffc928"))
        d.verf(ellips(16, 18, 6, 4.2), hex_("ffb01f"))
        d.verf(ellips(16, 18, 4.6, 3.2), hex_("fff08a"))
        d.verf(ellips(16, 18, 1.3, 3.6), hex_("1a0a2a"))
        d.verf(cirkel(14, 16.6, .8), (255, 255, 255))
    d.omlijn(tuple(int(c * .25) for c in kl) if n != 5 else hex_("12081f"))
    if n in (1, 3, 4, 5):
        d.gloed(hex_(("", "ffb45a", "", "ff7a2a", "c48aff", "c04aff")[n]), 2 + n // 2, .55)
    if n == 5:
        for x, y, r in ((4, 5, 2), (28, 6, 2), (3, 26, 1), (28, 27, 1)):
            d.glinster(x, y, r, (255, 225, 255))
    return d


def zandloper(n):
    d = Doek()
    glas = veelhoek((9, 6), (23, 6), (17.6, 16), (23, 26), (9, 26), (14.4, 16)) | ellips(16, 8, 7, 3.5) | ellips(16, 24, 7, 3.5)
    d.verf(glas, hex_("d8f2fa"), .6)
    zand = hex_(("", "f2cf78", "f2cf78", "6ff0e4", "f0a04a", "d79bff")[n]) if n else None
    if n:
        d.bol(glas & (Y > 9) & (Y < 16) & binnen(glas), zand)
        d.bol(binnen(glas) & (Y > 25 - 5 * (1 - np.abs(X - 16) / 8)), zand)
        d.verf(lijn(16, 15, 16, 24, 1), zand)
    d.verf(lijn(11.5, 7.5, 13, 11, 1) | lijn(11.3, 25, 12.6, 21.5, 1), (255, 255, 255), .8)
    hout = hex_(("9c6b3c", "9c6b3c", "e0a52a", "3fa89a", "7a4a2a", "ffc928")[n])
    for y in (3.6, 28.4):
        d.bol(veelhoek((6, y - 1.9), (26, y - 1.9), (26, y + 1.9), (6, y + 1.9)), hout)
    for x in (7.5, 24.5):
        d.bol(lijn(x, 5, x, 27, 1.8), hout)
    if n == 2:                               # tandwiel
        d.bol(ster(24, 22, 6, 4.3, 8), hex_("ffc928"))
        d.verf(cirkel(24, 22, 1.7), hex_("5a3a08"))
    if n == 3:                               # tijdspoel eromheen
        pt = [(16 + 13 * math.cos(h), 16 + 4.6 * math.sin(h)) for h in np.linspace(.15, 2.99, 16)]
        d.verf(kromme(pt, 2), hex_("bffcf4"))
        pt = [(16 + 13 * math.cos(h), 11 + 4.6 * math.sin(h)) for h in np.linspace(.15, 2.99, 16)]
        d.verf(kromme(pt, 1.4), hex_("4fe0d2"))
    if n == 4:                               # slinger
        d.verf(lijn(16, 5, 21, 19, 1.2), hex_("fff0c0"))
        d.bol(cirkel(21.5, 20.5, 3.9), hex_("ffc928"))
        d.verf(cirkel(20.5, 19.3, 1), (255, 255, 255))
    if n == 5:                               # oneindigheid
        pt = [(16 + 10.5 * math.cos(h) / (1 + math.sin(h) ** 2), 16 + 13 * math.sin(h) * math.cos(h) / (1 + math.sin(h) ** 2)) for h in np.linspace(0, 2 * math.pi, 40)]
        d.verf(kromme(pt, 4), hex_("4a1a7a"))
        d.verf(kromme(pt, 2.2), (255, 245, 200))
    d.omlijn(hex_("2c1a10") if n < 5 else hex_("3a1a50"))
    if n >= 3:
        d.gloed(hex_(("", "", "", "6ff0e4", "ffc060", "d79bff")[n]), n - 1, .45)
    if n == 5:
        for x, y, r in ((3, 3, 2), (28, 15, 1), (3, 20, 1), (29, 29, 2)):
            d.glinster(x, y, r)
    return d


def gevangen_ster(n):
    d = Doek()
    if n == 2:                               # staart van de komeet
        d.verf(veelhoek((31, 1), (27, 13), (18, 25), (8, 16), (18, 6)), hex_("ff6a1f"), .55)
        d.verf(veelhoek((28, 4), (24, 13), (17, 22), (10, 16), (18, 9)), hex_("ffc23c"), .8)
    kl = hex_(("8d93b0", "dfe8ff", "ffe27a", "ff8ae8", "ffc61c", "7a5cff")[n])
    mx, my = (13, 19) if n == 2 else (16, 16.5)
    r = (9.5, 11, 9, 11.5, 10, 13)[n]
    if n == 4:                               # zonnekroon
        d.bol(ster(mx, my, 15, 9.5, 12), hex_("ff8a1f"))
    if n == 5:
        d.verf(cirkel(16, 16, 14.5) & ~cirkel(16, 16, 12.8), hex_("58e0ff"), .9)
    d.bol(ster(mx, my, r, r * .5), kl, diep=6)
    if n == 1:                               # maansikkel
        d.verf(cirkel(mx, my + .5, 3.8) & ~cirkel(mx + 2, my - .6, 3.4), hex_("7d8fd8"))
    if n == 3:                               # nevelkleuren
        m = ster(mx, my, r - 1, r * .45)
        d.verf(m & (np.sin(X * .7 + Y * .5) > .35), hex_("7a5cff"), .8)
        d.verf(m & (np.sin(X * .5 - Y * .8 + 1) > .6), hex_("5fe8ff"), .85)
    if n in (0, 1, 2, 3, 4):                 # oogjes: het is een levende ster
        y = my - .2 + (1 if n == 1 else 0)
        for x in (mx - 2.2, mx + 2.2) if n != 1 else ():
            d.verf(ellips(x, y, .95, 1.5), hex_("2a1a40"))
    if n == 5:                               # een heel heelal in een ster
        for x, y, k in ((12, 13, "ffffff"), (20, 14, "ffe27a"), (16, 9, "9ff4ff"), (13, 21, "ff9ae8"), (19, 20, "ffffff"), (9, 14.5, "9ff4ff"), (23, 14.5, "ffffff")):
            d.verf(cirkel(x, y, .8), hex_(k))
        d.verf(kromme([(16 + q * .42 * math.cos(q * .55), 17 + q * .34 * math.sin(q * .55)) for q in range(13)], 1), (255, 235, 255))
        for h, k, g in ((.6, "ff7a4a", 2.1), (2.7, "5fe07a", 1.7), (4.4, "ffd23c", 1.9)):
            d.bol(cirkel(16 + 13.6 * math.cos(h), 16 + 13.6 * math.sin(h), g), hex_(k))
    if n == 0:                               # nog in het net
        for q in range(-24, 50, 9):
            d.verf((lijn(q, 4, q + 24, 30, .8) | lijn(q + 24, 4, q, 30, .8)) & cirkel(16, 17, 12.5), hex_("e8ecff"), .8)
    d.omlijn(hex_("1c1a3c") if n not in (2, 4) else hex_("5a2408"))
    if n:
        d.gloed(hex_(("", "cfe0ff", "ffb03c", "ff9af0", "ffd95a", "9a7cff")[n]), 2 + n // 2, .55)
    if n == 5:
        for x, y, q in ((3, 3, 2), (28, 28, 1), (3, 29, 1), (28, 4, 1)):
            d.glinster(x, y, q)
    return d


def vallende_ster(beeld, van=8):
    """Gouden ster op het plein, draait zachtjes."""
    d = Doek()
    h = .18 * math.sin(beeld / van * 2 * math.pi)
    d.bol(ster(16, 17, 12, 5.6, 5, h), hex_("ffd02a"), diep=6)
    d.verf(ster(15.4, 16.2, 5, 2.3, 5, h), (255, 255, 225))
    d.omlijn(hex_("7a4708")).gloed(hex_("ffe67a"), 4, .6)
    return d.glinster(*((5, 7), (26, 6), (28, 24), (5, 26))[beeld // 2 % 4], 2)


def regenboog(beeld, van=8):
    """Regenboogproduct: een geslepen steen waar de kleuren doorheen lopen."""
    d = Doek()
    vorm = veelhoek((16, 1), (27, 11), (16, 31), (5, 11))
    kleur = lambda f, v: tuple(int(c * 255) for c in colorsys.hsv_to_rgb(f % 1, .62, v))
    for i in range(N):
        d.verf(vorm & (np.abs((X + Y * .6) - i * 1.7) < 1), kleur(i / N + beeld / van, 1))
    d.verf(vorm & (X > 16) & (Y > 11), (40, 10, 70), .28)
    d.verf(veelhoek((16, 1), (5, 11), (12, 11)), (255, 255, 255), .55)
    d.verf(veelhoek((16, 1), (12, 11), (20, 11)), (255, 255, 255), .25)
    d.verf(lijn(5, 11, 27, 11, 1) | lijn(12, 11, 16, 30, .8) | lijn(20, 11, 16, 30, .8), (255, 255, 255), .7)
    d.omlijn(hex_("3a1a60")).gloed(kleur(beeld / van, 1), 4, .6)
    return d.glinster(*((7, 5), (26, 7), (24, 24), (7, 23))[beeld // 2 % 4], 2)
