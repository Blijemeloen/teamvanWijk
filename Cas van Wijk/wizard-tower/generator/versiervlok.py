"""Wat er door de lucht dwarrelt: sneeuw, bloesem, glitters, vonken en vuurvliegjes, en de sterrenkrans.

Het zijn doorzichtige schermen rond de toren met een bewegend plaatje erop, net zoals Minecraft zelf regen tekent. Het bewegen doet
het texture pack; de server hoeft er niets voor te doen. Zonder texture pack zie je de deeltjes uit versierweer.py.
"""
import functools
import math

import numpy as np
from PIL import Image

from beeld import Beeld
from stoffen import kl
from versierding import Ding

N, BEELDEN = 64, 64                          # pixels van een tegel, en hoeveel beelden hij heeft; daarna past hij weer op zichzelf
SOORTEN = ("sneeuw", "bloesem", "glitter", "vonken", "vliegjes")
VORM = {                                     # letters: a = hoofdkleur, b = licht, c = donker, d = gloed
    "sneeuw": ["a.a.a\n.aba.\nabbba\n.aba.\na.a.a", ".a.\naba\n.a.", "aa\naa", "a"],
    "bloesem": [".aa.\nabba\naabc\n.ac.", "ab.\nabb\n.ca", "aab\ncca", "ba\nac"],
    "glitter": ["..a..\n..a..\naabaa\n..a..\n..a..", ".a.\naba\n.a.", "a", "b"],
    "vonken": [".c.\ncac\naba\ncac\n.c.", "ca\nab\nca", "b\na\nc", "a"],
}
KLEUR = {"sneeuw": ("f2f8ff", "ffffff", "cfe2f6"), "bloesem": ("ff9fd2", "ffe2f2", "e8609f"), "glitter": ("ffd34a", "fffbe0", "d08a10"), "vonken": ("ff9a24", "fff2a8", "e8420c")}
VAL = {"sneeuw": (1, 2.5), "bloesem": (1, 6), "glitter": (1, 1.5), "vonken": (-1, 3)}          # hoeveel tegels hij zakt in een rondje, en hoe ver hij zwaait
AANTAL = {"sneeuw": (3, 8, 7, 5), "bloesem": (4, 4, 3, 3), "glitter": (4, 6, 5, 5), "vonken": (2, 4, 4, 6)}


def zet(a, x, y, kleur, dek=255):
    """Een pixel; over de rand heen komt hij er aan de andere kant weer in."""
    x, y = int(math.floor(x)) % N, int(math.floor(y)) % N
    if dek >= a[y, x, 3]:
        a[y, x] = (*kleur, dek)


def dwarrel(soort):
    """De beelden van een tegel vol vlokken; ieder zakt (of stijgt) in een rondje precies een tegel, dus het loopt altijd door."""
    r, (val, zwaai), uit = np.random.default_rng(len(soort) * 7), VAL[soort], []
    kleur = dict(zip("abc", (kl(k) for k in KLEUR[soort])))
    vlok = [(VORM[soort][i].split("\n"), r.uniform(0, N), (k + r.random()) * N / n, zwaai * r.uniform(.5, 1), r.uniform(0, math.tau), r.integers(1, 3))
            for i, n in enumerate(AANTAL[soort]) for k in range(n)]
    for b in range(BEELDEN):
        a, t = np.zeros((N, N, 4)), b / BEELDEN
        for vorm, x, y, ver, fase, keer in vlok:
            s = math.sin(math.tau * keer * t + fase)
            if soort in ("glitter", "vonken") and len(vorm) > 1 and s < -.35:
                vorm = ["a"]                 # glinsteren: even is hij maar een puntje
            if soort == "bloesem" and s > .3:
                vorm = [q[::-1] for q in vorm]                 # het blaadje draait om
            for dy, rij in enumerate(vorm):
                for dx, q in enumerate(rij):
                    if q != ".":
                        zet(a, x + ver * s + dx, y + val * N * t + dy, kleur[q])
        uit.append(Image.fromarray(a.astype("uint8"), "RGBA"))
    return uit


def zwerm():
    """Vuurvliegjes: ze zweven in lusjes en gaan langzaam aan en uit."""
    r, uit = np.random.default_rng(12), []
    vlieg = [(r.uniform(0, N), r.uniform(0, N), r.uniform(3, 9), r.uniform(2, 6), r.uniform(0, math.tau), r.uniform(0, math.tau), r.integers(1, 3)) for _ in range(13)]
    for b in range(BEELDEN):
        a, t = np.zeros((N, N, 4)), math.tau * b / BEELDEN
        for x, y, rx, ry, f, g, keer in vlieg:
            px, py, aan = x + rx * math.sin(t + f), y + ry * math.sin(2 * t + g), max(0, .5 + .75 * math.sin(keer * t + g))
            if aan < .12:
                continue
            for dx in range(-2, 4):
                for dy in range(-2, 4):
                    d = math.hypot(dx - .5, dy - .5)
                    if d < 1:
                        zet(a, px + dx, py + dy, kl("fdffc0"), int(255 * min(1, aan)))
                    elif d < 3:
                        zet(a, px + dx, py + dy, kl("b8f03a" if d < 2 else "8ad020"), int((130 if d < 2 else 45) * min(1, aan)))
        uit.append(Image.fromarray(a.astype("uint8"), "RGBA"))
    return uit


def ster(kleuren, n=32):
    """Een vijfpuntige ster met lichte en donkere kanten, zodat hij dik lijkt."""
    yy, xx = np.mgrid[0:n, 0:n] + .5 - n / 2
    h, d = (np.arctan2(xx, -yy) + 2 * math.pi) % (math.tau / 5), np.hypot(xx, yy) / (n / 2)
    q = np.minimum(h, math.tau / 5 - h) / (math.pi / 5)         # 0 = punt, 1 = oksel
    buiten, binnen = .97, .42
    p, o = np.array((buiten, 0.0)), np.array((binnen * math.cos(math.pi / 5), binnen * math.sin(math.pi / 5)))
    hoek = q * math.pi / 5
    rand = (p[0] * o[1] - p[1] * o[0]) / (np.cos(hoek) * (o[1] - p[1]) - np.sin(hoek) * (o[0] - p[0]))
    a, licht = np.zeros((n, n, 4)), h < math.pi / 5
    for grens, k in ((1, (kleuren[2], kleuren[2])), (.84, (kleuren[1], kleuren[0])), (.3, (kleuren[3], kleuren[3]))):
        for kant, z in ((licht, k[0]), (~licht, k[1])):
            a[(d < rand * grens) & kant] = (*kl(z), 255)
    return Image.fromarray(a.astype("uint8"), "RGBA")


def plaatjes():
    return {**{f"v_{s}": dwarrel(s) for s in SOORTEN[:4]}, "v_vliegjes": zwerm(), "v_ster_goud": ster(("f0b020", "ffe37a", "a86408", "fffbe0")), "v_ster_paars": ster(("a85cf0", "dcb0ff", "5a1ca0", "fdf4ff"))}


# ── De schermen ──────────────────────────────────────────────
def scherm(b, plaatje, midden, breed, hoog, tegel, y=0):
    """Een scherm van breed bij hoog, belegd met tegels; om de andere kolom gespiegeld zodat je geen patroon ziet."""
    with b.groep(midden, y=y):
        n, m = round(breed / tegel), round(hoog / tegel)
        for i in range(n):
            for k in range(m):
                b.vlak(((i + .5 - n / 2) * tegel, (k + .5 - m / 2) * tegel, 0), tegel, tegel, plaatje, uv=(0, 0, 16, 16) if i % 2 else (16, 0, 0, 16))


@functools.cache
def schermen(soort, tegel):
    licht = 0 if soort in ("sneeuw", "bloesem") else 15
    laag, hoog, p = Beeld(zaad=300, licht=licht), Beeld(zaad=301, licht=licht), f"v_{soort}"
    h = 6 * tegel
    for z, maat, draai in ((13.6, 1, 2), (16.4, .84, -5), (19.6, 1.12, 4)):             # voor de deur, waar je er echt tussendoor loopt
        scherm(laag, p, (0, h / 2, z), 24 if z < 20 else 20, h, tegel * maat, draai)
    for x, z, y in ((-12.75, 0, 90), (12.75, 0, 90), (0, -13.2, 0)):
        scherm(laag, p, (x, h / 2, z), 24, h, tegel, y)
    for i in range(4):                       # boven: een ruime doos om het dak en een krans dichter om de hoed
        a = math.pi / 2 * i
        scherm(hoog, p, (12.6 * math.sin(a), -2, 12.6 * math.cos(a)), 24, 6 * tegel, tegel, 90 * i)
    for i in range(6):
        a = math.tau * i / 6 + .3
        scherm(hoog, p, (8.6 * math.sin(a), 9, 8.6 * math.cos(a)), 2 * tegel * .8, 4 * tegel * .8, tegel * .8, math.degrees(a))
    return laag, hoog


def weer(soort):
    laag, hoog = schermen(soort, 6 if soort in ("sneeuw", "bloesem") else 5)
    return [Ding(f"{soort}_laag", laag, (0, 0, 0)), Ding(f"{soort}_dak", hoog, (0, 0, 0), dak=True)]


def sterrenkrans():
    """Twee scheve ringen vol sterren die tegen elkaar in om je hoed draaien."""
    uit = []
    for naam, straal, y, scheef, rond, n, maat in (("krans_groot", 11.8, 9.5, 13, 3, 16, 3.6), ("krans_klein", 7.8, 16, -15, -5, 10, 2.8)):
        b, zij = Beeld(zaad=310, dicht=12, licht=12), 2 * straal * math.tan(math.pi / (2 * n))
        for i in range(2 * n):
            a = math.tau * i / (2 * n)
            p = (straal * math.sin(a), 0, straal * math.cos(a))
            b.doos(p, (zij * 1.02, .2, .2), "goud", y=math.degrees(a))
            if i % 2 == 0:
                soort = "v_ster_goud" if i % 4 else "v_ster_paars"
                groot = maat * (1 if i % 4 else .78)
                with b.groep((p[0] * 1.03, .12 * math.sin(3 * a), p[2] * 1.03), y=math.degrees(a)):
                    for z in (.11, -.11):    # twee vellen met een randje ertussen: zo lijkt hij dik
                        b.vlak((0, 0, z), groot, groot, soort, licht=15)
                    b.vlak((0, 0, 0), groot * .94, groot * .94, soort, licht=6)
            else:
                b.bol((p[0], 0, p[2]), .24, "goud", lagen=3, n=8)
        uit.append(Ding(naam, b, (0, y, 0), stand=(scheef, 0, 0), rond=rond, dak=True, rook=[f"particle end_rod ^ ^ ^ {straal * .6:.1f} 1 {straal * .6:.1f} .01 2"]))
    return uit
