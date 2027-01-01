"""Plaatjes van de producten op etage 1 tot en met 4. Elke functie tekent stap 0 (bron) tot en met 5 (laatste machine)."""
import math

from doek import Doek, cirkel, ellips, hex_, kromme, lijn, ster, veelhoek


def kristal(n):
    """Manakristal: groeit en krijgt water, vuur, runen, ziel en sterrenlicht."""
    d = Doek()
    kl = hex_(("8f6ab8", "3fb4e8", "ff7a2a", "3d4fd8", "36d98a", "fff0a8")[n])
    s = (.62, .78, .86, .92, .97, 1.0)[n]
    p = lambda x, y: (16 + (x - 16) * s, 17 + (y - 17) * s)
    for dx, h, b in ((-7.5, 11, 3.4), (7.5, 9, 3.2)) if n else ():     # zijkristallen
        x = 16 + dx
        d.facet([p(x, 28 - h - 3), p(x - b, 28 - h + 1), p(x - b, 27), p(x, 29)], kl, 5)
        d.facet([p(x, 28 - h - 3), p(x + b, 28 - h + 1), p(x + b, 27), p(x, 29)], kl, 2)
    d.facet([p(16, 2), p(9.5, 9), p(9.5, 25), p(14, 30), p(14, 10)], kl, 6)
    d.facet([p(16, 2), p(14, 10), p(14, 30), p(18.5, 30), p(18.5, 10)], kl, 4)
    d.facet([p(16, 2), p(22.5, 9), p(22.5, 25), p(18.5, 30), p(18.5, 10)], kl, 2)
    d.facet([p(16, 2), p(9.5, 9), p(14, 10)], kl, 8)
    d.facet([p(16, 2), p(14, 10), p(18.5, 10)], kl, 7)
    d.verf(lijn(*p(11.3, 12), *p(11.3, 20), 1), (255, 255, 255), .7)
    if n == 1:
        for x, y in ((13, 24), (20, 17)):
            d.verf(cirkel(x, y, 1.6), (225, 250, 255), .9)
    if n == 2:
        d.verf(veelhoek((16, 11), (12.5, 20), (14, 27), (18.5, 27), (20, 20), (17.5, 17)), hex_("ffd23c"), .9)
        d.verf(veelhoek((16, 17), (14.5, 22), (15.5, 26), (17.5, 26), (18, 21)), (255, 255, 220))
    if n == 3:                               # runen
        for a in ([(16, 12), (16, 25)], [(16, 14), (19, 17)], [(16, 18), (13, 21)], [(16, 22), (19, 25)]):
            d.verf(lijn(*a[0], *a[1], 1), hex_("9ff4ff"))
    if n == 4:                               # een gezichtje van een ziel
        d.verf(cirkel(16, 17, 4.2), hex_("d8ffe9"), .85)
        d.verf(cirkel(14.5, 16.5, .9) | cirkel(17.8, 16.5, .9) | ellips(16.1, 19.3, .9, 1.1), hex_("0f5a3c"))
    if n == 5:
        d.verf(ster(16, 17.5, 6, 2.2, 4), (255, 255, 255))
    d.omlijn(tuple(int(c * .28) for c in kl) if n != 5 else hex_("8a5a10"))
    if n >= 2:
        d.gloed(kl, 2 + n // 2, .5)
    if n == 5:
        for x, y, r in ((5, 6, 2), (27, 11, 2), (4, 22, 1), (26, 3, 1)):
            d.glinster(x, y, r)
    return d


def drankje(n):
    d = Doek()
    vorm = cirkel(16, 20, 9.2) | veelhoek((13, 7), (19, 7), (19, 13), (13, 13))
    d.verf(vorm, hex_("cfe6f2"), .5)
    kl = [None, "4cc24a", "ff8a1f", "e03cc8", "58f0f0", "ffd21f"][n]
    if kl:
        vol = cirkel(16, 20, 7.8) & (ellips(16, 30, 30, 15))
        d.bol(vol, hex_(kl), .97)
        d.verf(vol & ~ellips(16, 31, 30, 15), (255, 255, 255), .45)
    if n == 1:                               # blaadjes
        for x, y, dx in ((12.5, 21, -1), (18.5, 23, 1), (16, 18.5, 1)):
            d.verf(ellips(x, y, 2.1, 1.2), hex_("1d6b2a"))
            d.verf(lijn(x - dx, y + .4, x + dx, y - .4, .6), hex_("a7f08c"))
    if n == 2:                               # bubbels
        for x, y, r in ((12, 23, 1.6), (17, 20, 2), (20, 24, 1.3), (15, 26, 1.1), (16, 11, 1.2), (14.8, 8.5, .8)):
            d.verf(cirkel(x, y, r), hex_("ffe3a0"))
            d.verf(cirkel(x - .4, y - .4, r * .4), (255, 255, 255))
    if n == 3:                               # verfkrul in drie kleuren
        for i, k in enumerate(("ffe23c", "3c8cff", "ff4f6a")):
            pt = [(16 + r * math.cos(h), 20.5 + r * math.sin(h)) for q in range(16) for r, h in [(.6 + q * .44, q * .5 + i * 2.1)]]
            d.verf(kromme(pt, 1.5) & cirkel(16, 20, 7.6), hex_(k))
    if n == 4:                               # spookje
        d.verf(cirkel(16, 19, 4) | veelhoek((12, 19), (20, 19), (20, 25), (18.5, 23.5), (17.3, 25.2), (16, 23.5), (14.7, 25.2), (13.4, 23.5), (12, 25)), (245, 255, 255))
        d.verf(cirkel(14.5, 19, .95) | cirkel(17.7, 19, .95), hex_("0b5260"))
    if n == 5:
        d.verf(ster(16, 20.5, 5, 2.1), (255, 253, 225))
    d.verf(lijn(9.8, 17, 9, 21, 1.3) | cirkel(11.2, 14.8, .8), (255, 255, 255), .85)
    d.bol(veelhoek((12, 6), (20, 6), (20, 8), (12, 8)), hex_("b9d4e4"))
    if n:
        d.bol(veelhoek((13.4, 2), (18.6, 2), (18, 7), (14, 7)), hex_("ffc928" if n == 5 else "a87142"))
    d.omlijn(hex_("6b3d08") if n == 5 else hex_("1c2c4a"))
    if n >= 3:
        d.gloed(hex_(kl), n - 1, .5)
    if n == 5:
        for x, y, r in ((4, 8, 2), (27, 6, 2), (28, 26, 1), (5, 27, 1)):
            d.glinster(x, y, r)
    return d


def plant(n):
    d = Doek()
    groen, steel = hex_("58c23c"), hex_("2f8a35")
    blad = lambda x, y, k: d.bol(ellips(x + 3 * k, y, 3.6, 1.9), groen)
    if n == 0:                               # een hoopje zaadjes
        for x, y, k in ((11, 20, "c98f4a"), (19, 21, "b57838"), (15, 15, "e0ab62"), (21, 14, "9c6430"), (14, 25, "d39a52")):
            d.bol(ellips(x, y, 2.5, 3.4), hex_(k))
            d.verf(cirkel(x - .7, y - 1.4, .7), (255, 240, 205))
        return d.omlijn(hex_("3d2410"))
    d.bol(veelhoek((9, 24), (23, 24), (21, 31), (11, 31)), hex_("c0693c"))         # bloempot
    d.bol(veelhoek((8, 22), (24, 22), (24, 25), (8, 25)), hex_("d67d4a"))
    top = (0, 15, 12, 12, 12, 9)[n]
    d.verf(lijn(16, 22, 16, top, 1.8), steel)
    if n == 1:
        blad(16, 16, 1), blad(16, 18, -1)
        d.bol(ellips(16, 13, 2.2, 3.4), hex_("8ee85c"))
        for x, y in ((21, 9), (9, 11), (16, 5)):                                 # regendruppels
            d.verf(veelhoek((x, y - 2.5), (x - 1.5, y + .5), (x, y + 2), (x + 1.5, y + .5)), hex_("7fd4ff"))
    if n == 2:                               # zonnebloem
        blad(16, 19, 1), blad(16, 19, -1)
        d.bol(ster(16, 10.5, 9.5, 5.6, 9), hex_("ffc91f"))
        d.bol(cirkel(16, 10.5, 3.9), hex_("8a4b1c"))
    if n == 3:                               # betoverde struik met krullen
        for h in range(0, 360, 60):
            r = math.radians(h)
            d.bol(cirkel(16 + 5 * math.cos(r), 12 + 4.6 * math.sin(r), 3.6), hex_("3fbf5a"))
        d.bol(cirkel(16, 12, 4), hex_("62dd6e"))
        for x, y in ((11, 10), (20, 9), (16, 14.5), (21, 15), (12, 15.5), (16, 7)):
            d.verf(ster(x, y, 2.2, 1, 5), hex_("ff8ae2"))
            d.verf(cirkel(x, y, .7), (255, 245, 170))
    if n == 4:                               # maanbloesem
        blad(16, 20, 1), blad(16, 18, -1)
        for h in range(-60, 61, 30):
            r = math.radians(h)
            x, y = 16 + 6 * math.sin(r), 13 - 6.5 * math.cos(r)
            d.bol(lijn(16, 14, x, y, 4.2), hex_("aebcff"))
        d.verf(cirkel(16, 12, 3.6) & ~cirkel(17.8, 11, 3.2), (255, 255, 235))
    if n == 5:                               # levensboompje
        d.bol(lijn(16, 23, 16, 14, 3.4) | lijn(16, 17, 11, 12, 1.8) | lijn(16, 16, 21, 12, 1.8), hex_("a8683a"))
        for x, y, r in ((10, 10, 5), (22, 10, 5), (16, 6.5, 5.6), (16, 11, 4.5)):
            d.bol(cirkel(x, y, r), hex_("ff9fd0"))
        for x, y in ((9, 11), (16, 6), (22, 9), (17, 12)):
            d.verf(cirkel(x, y, 1.5), hex_("ffe14a"))
    d.omlijn(hex_("1c3b20") if n < 4 else hex_("2a1c50"))
    if n >= 3:
        d.gloed(hex_(("", "", "", "8dffa0", "a8b8ff", "ffd0ec")[n]), n - 1, .5)
    if n == 5:
        for x, y, r in ((4, 20, 2), (28, 19, 2), (28, 2, 1), (3, 3, 1)):
            d.glinster(x, y, r, (255, 250, 190))
    return d


def staf(n):
    """Toverstaf, schuin van linksonder naar rechtsboven."""
    d = Doek()
    hout = hex_("a8743f" if n < 2 else "7a4a8c" if n < 5 else "5b2f86")
    if n == 0:
        d.bol(lijn(7, 26, 24, 8, 3.4), hout)
        for x, y in ((11, 21), (17, 15), (21, 11.5)):
            d.verf(lijn(x, y, x + 1.6, y + 1, 1), hex_("5e3a1c"))
        d.bol(lijn(15, 17.5, 13, 13, 2), hout)
        return d.omlijn(hex_("33200f"))
    d.bol(lijn(5, 28, 20, 12.5, 3.2), hout)
    krul = [(20 + .5, 12)] + [(21.5 + r * math.cos(h), 9 + r * math.sin(h)) for q in range(14) for r, h in [(6.2 - q * .3, 2.4 + q * .36)]]
    d.bol(kromme(krul, 2.7), hout)
    if n >= 2:                               # lichtende runen
        for x, y in ((8.5, 24.5), (12, 21), (15.5, 17.3)):
            d.verf(lijn(x - 1, y - 1, x + 1, y + 1, 1) | lijn(x + 1, y - 1, x + 1, y + .5, .8), hex_("7ff4ff"))
    if n >= 3:                               # edelsteen in de krul
        st = hex_(("", "", "", "ff3d6e", "4fd4ff", "ffe04a")[n])
        d.bol(veelhoek((21.5, 4.6), (25.6, 8.8), (21.5, 13.2), (17.6, 8.8)), st)
        d.verf(lijn(19.6, 8.4, 21.3, 6.4, 1), (255, 255, 255))
    if n >= 5:                               # gouden banden en een zegel
        for x, y in ((6.4, 26.5), (12, 21), (17.8, 14.8)):
            d.bol(lijn(x - 1.7, y - 1.7, x + 1.7, y + 1.7, 2.4), hex_("ffc928"))
    d.omlijn(hex_("24103c") if n >= 2 else hex_("33200f"))
    if n == 4:                               # bliksem
        for a in ([(21, 2), (17, 1), (15, 4), (11, 2)], [(27, 11), (30, 14), (27, 17), (30, 21)], [(17, 14), (22, 18), (20, 22), (24, 25)]):
            d.verf(kromme(a, 1.4), hex_("fff7a0"))
    if n >= 2:
        d.gloed(hex_(("", "", "5fdcff", "ff6f98", "8fe6ff", "ffe680")[n]), min(4, n), .45)
    if n == 5:
        for x, y, r in ((6, 6, 2), (28, 21, 2), (12, 11, 1), (29, 2, 1)):
            d.glinster(x, y, r)
    return d
