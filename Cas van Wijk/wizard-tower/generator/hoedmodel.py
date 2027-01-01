"""Hoeden, toverstokken en de Glimmer voor het texture pack: modellen van gekleurde blokjes.

Alle kleuren zitten in één plaatje met vakjes van 8x8; elk blokje wijst zijn vakje aan. Maten in zestienden van een blok,
met het midden op (8, 8, 8). Een hoofd vult ongeveer 1,6 tot 14,4, dus een hoed begint rond y = 13. Voorkant = -z.
"""
import math

import numpy as np
from PIL import Image

KLEUREN = []
VAKKEN = 16                                  # 16 x 16 vakjes


def vak(kleur):
    if kleur not in KLEUREN:
        KLEUREN.append(kleur)
    n = KLEUREN.index(kleur)
    assert n < VAKKEN ** 2
    return [n % VAKKEN, n // VAKKEN, n % VAKKEN + 1, n // VAKKEN + 1]


class Model:
    def __init__(self):
        self.d = []

    def b(self, x, y, z, br, h, d, kleur, as_=None, hoek=0, licht=0):
        """Blokje: x en z vanaf het midden, y = onderkant."""
        x0, y0, z0 = 8 + x - br / 2, y, 8 + z - d / 2
        van, tot = [round(v, 3) for v in (x0, y0, z0)], [round(v, 3) for v in (x0 + br, y0 + h, z0 + d)]
        assert all(-16 <= v <= 32 for v in van + tot), ("buiten de grens van Minecraft", van, tot)
        f = {"texture": "#0", "uv": vak(kleur)}
        self.d.append({"from": van, "to": tot, **({"rotation": {"origin": [8 + x, y + h / 2, 8 + z], "axis": as_, "angle": hoek}} if hoek else {}),
                       **({"light_emission": licht, "shade": False} if licht else {}), "faces": {k: f for k in ("up", "down", "north", "south", "east", "west")}})

    def json(self, tonen):
        return {"textures": {"0": "wt:item/kleuren", "particle": "wt:item/kleuren"}, "display": tonen, "elements": self.d}


HOOFD = {"gui": {"rotation": [20, 205, 0], "translation": [0, -5.5, 0], "scale": [.62] * 3}, "fixed": {"rotation": [0, 180, 0], "translation": [0, -4, 0], "scale": [.5] * 3}, "ground": {"translation": [0, 0, 0], "scale": [.4] * 3},
         "thirdperson_righthand": {"scale": [.4] * 3}, "firstperson_righthand": {"scale": [.4] * 3}}
HAND = {"gui": {"rotation": [0, 0, -45], "scale": [.85] * 3}, "fixed": {"rotation": [0, 180, 0], "scale": [1] * 3}, "ground": {"scale": [.5] * 3},
        "thirdperson_righthand": {"rotation": [0, -90, 15], "translation": [0, 5, .5], "scale": [.85] * 3}, "thirdperson_lefthand": {"rotation": [0, 90, -15], "translation": [0, 5, .5], "scale": [.85] * 3},
        "firstperson_righthand": {"rotation": [0, -90, -15], "translation": [1.13, 4.2, 1.13], "scale": [.68] * 3}, "firstperson_lefthand": {"rotation": [0, 90, 15], "translation": [1.13, 4.2, 1.13], "scale": [.68] * 3}}


def punthoed(stof, donker, band, rand=21, buiging=0.0, hoogte=17, gesp=None, sterren=None):
    """Kegel van steeds kleinere blokjes; `buiging` laat de punt naar achteren en opzij zakken."""
    m = Model()
    m.b(0, 13, 0, rand, .9, rand - 4, donker), m.b(0, 13, 0, rand - 4, .9, rand, donker), m.b(0, 13.3, 0, rand - 3, .9, rand - 3, stof)
    m.b(0, 14.1, 0, 14.4, 2.2, 14.4, band)
    n = 9
    for i in range(n):
        t = i / (n - 1)
        b = 13.6 * (1 - t) ** 1.15 + 1.3
        y = 15.6 + (hoogte - 1.6) * (t * (1 - .28 * buiging * t))
        m.b(buiging * 3.2 * t ** 2.4, min(y, 29.9), buiging * 6 * t ** 2, b, 2.05, b, stof if i % 2 == 0 else donker)
    if gesp:
        m.b(0, 13.9, -7.3, 4, 2.7, .5, gesp), m.b(0, 14.5, -7.5, 2.4, 1.5, .4, band)
    for x, y, z, maat in sterren or ():
        for h in (0, 45):
            m.b(x, y, z, maat, maat, .5, "ffe27a", "z", h, 10)
    return m


def hoeden():
    bloem = ["ff6fae", "ffd24a", "ffffff", "b388ff", "ff8a4a", "7ad0ff"]
    krans = Model()
    for i in range(20):
        h = math.tau * i / 20
        x, z = 8.1 * math.cos(h), 8.1 * math.sin(h)
        krans.b(x, 11.6 + .5 * (i % 2), z, 2.8, 2, 2.8, "3f8a3a" if i % 2 else "5aa84a", "y", [-45, -22.5, 0, 22.5][i % 4])
        if i % 2 == 0:
            k = bloem[i // 2 % 6]
            krans.b(x * 1.1, 12.2, z * 1.1, 3, 1, 3, k), krans.b(x * 1.1, 11.7, z * 1.1, 1.6, 2.2, 1.6, "fff3b0" if k != "ffffff" else "ffd24a"), krans.b(x * 1.1, 12.2, z * 1.1, 3, 1, 3, k, "y", 45)
    zwam = Model()
    for y, b, k in ((11.2, 17, "e8d8c0"), (12.4, 20, "d8342c"), (14.6, 20.6, "e23e34"), (17, 18.6, "e8483c"), (19.4, 15, "ee5244"), (21.6, 9.6, "f2604e")):
        h = 1.2 if y < 12 else 2.4
        zwam.b(0, y, 0, b, h, b * .72, k), zwam.b(0, y, 0, b * .72, h, b, k), zwam.b(0, y, 0, b * .88, h, b * .88, k)
    for x, y, z, b in ((-4, 14, -10.2, 4), (4.5, 16.4, -9, 3.4), (10.2, 14.4, 2, 3.8), (-10.2, 15, 3, 3.6), (2, 14, 10.2, 4), (-2, 23.2, 1, 4), (4.6, 21, 4, 3)):
        zwam.b(x, y, z, b if abs(x) < 10 else .8, b if y < 20 else 1, b if abs(z) < 9 else .8, "fff6ea")
    uil = Model()
    uil.b(0, 11, 0, 15, 8, 15, "8a5a34"), uil.b(0, 19, 0, 13, 2, 13, "7a4c2a"), uil.b(0, 10.4, 0, 15.6, 1.4, 15.6, "5e3a20")
    for k in (-1, 1):
        uil.b(k * 5, 20, -2, 3, 4.5, 2.4, "5e3a20", "z", -k * 22.5), uil.b(k * 5, 20, -3, 1.6, 3, 1, "c89a6a", "z", -k * 22.5)
        uil.b(k * 3.4, 12.6, -7.7, 5.4, 5.4, .8, "f3e6c8"), uil.b(k * 3.3, 13.5, -8.2, 3.4, 3.4, .6, "ffc62e"), uil.b(k * 3.1, 14.3, -8.6, 1.8, 1.8, .5, "1a1220"), uil.b(k * 3.1 + .5, 15.3, -8.9, .6, .6, .3, "ffffff")
        uil.b(k * 7.9, 12, 1, .9, 5.5, 8, "a87448")
    uil.b(0, 12.3, -8.6, 1.8, 2.6, 1.6, "ff9a2e")
    for i in range(4):
        uil.b(-4.5 + 3 * i, 11.6 + (i % 2) * .8, 7.7, 2, 3, .6, "a87448")
    kristal = Model()
    kristal.b(0, 12.4, 0, 16, 2.4, 16, "c9a8ff"), kristal.b(0, 12.9, 0, 16.6, 1, 16.6, "ffe08a")
    for i in range(12):
        h = math.tau * i / 12
        x, z, hoog = 7.3 * math.cos(h), 7.3 * math.sin(h), 9 if i % 3 == 0 else 6.2 if i % 3 == 1 else 4.6
        kristal.b(x, 14, z, 2.4, hoog, 2.4, "9a5cf0" if i % 2 else "b784ff", "y", 45, 6), kristal.b(x, 14 + hoog - .6, z, 1.3, 2.4, 1.3, "f0dcff", "y", 45, 10)
    kristal.b(0, 12.2, -8.4, 3, 3, 1, "ff7ad0", "z", 45, 8)
    kroon = Model()
    kroon.b(0, 12.4, 0, 16, 2.6, 16, "1a1f5c"), kroon.b(0, 12.2, 0, 16.4, .6, 16.4, "ffe08a"), kroon.b(0, 14.8, 0, 16.4, .6, 16.4, "ffe08a")
    for i in range(8):
        h = math.tau * i / 8
        x, z, hoog = 7.5 * math.cos(h), 7.5 * math.sin(h), 7 if i % 2 == 0 else 4
        kroon.b(x, 15, z, 1.2, hoog, 1.2, "ffe08a")
        for q in (0, 45):
            kroon.b(x, 15 + hoog, z, 3 if i % 2 == 0 else 2, 3 if i % 2 == 0 else 2, 1, "fff7c2", "z", q, 15), kroon.b(x, 15 + hoog, z, 1, 3 if i % 2 == 0 else 2, 3 if i % 2 == 0 else 2, "fff7c2", "x", q, 15)
    for x, y, z in ((-5, 13.2, -8.1), (0, 13.6, -8.1), (5, 13, -8.1), (-8.1, 13.4, 2), (8.1, 13.2, -3), (3, 13.3, 8.1)):
        kroon.b(x, y, z, .9, .9, .9, "ffffff", "z", 45, 15)
    return {"leerling": punthoed("3346b8", "28379a", "ffd24a", sterren=[(-3.4, 16.8, -6.4, 2), (3, 20, -4.8, 1.6), (6.3, 17.6, 1, 1.5)]), "bloemen": krans,
            "heks": punthoed("6a2fa8", "55248a", "2a1040", 23, 1.0, 15, gesp="ffd24a"), "zwam": zwam, "uil": uil, "kristal": kristal,
            "goud": punthoed("ffcc3a", "f0b020", "8a1f3a", 22, .55, 16, gesp="7af0ff", sterren=[(-3.6, 17, -6.2, 1.8), (3.2, 19.4, -5, 1.5)]), "sterren": kroon}


def stok(hout, donker, punt, handvat, ringen=(), soort="ster"):
    m = Model()
    bocht = [0, .35, .5, .2, -.25, -.4, -.1, .25]
    for i, a in enumerate(bocht):            # licht kromme steel, naar boven dunner
        d = 1.9 - i * .13
        m.b(a, i * 2.1, bocht[-1 - i] * .6, d, 2.2, d, hout if i % 2 else donker)
    m.b(0, -2.2, 0, 2.6, 4.2, 2.6, handvat), m.b(0, -3, 0, 3.2, 1.1, 3.2, donker), m.b(0, 1.8, 0, 3, .9, 3, ringen[0] if ringen else donker)
    for i, k in enumerate(ringen):
        m.b(bocht[1 + i % 6], 4 + i * 1.75, 0, 2.3 - i * .1, .8, 2.3 - i * .1, k)
    x, y = .25, 16.6
    if soort == "ster":
        for q in (0, 45):
            m.b(x, y, 0, 3.4, 3.4, 1, punt, "z", q, 12), m.b(x, y + 1.2, 0, 1, 1, 3, punt, "x", q, 12)
    elif soort == "maan":
        for h in range(-120, 121, 30):
            r = math.radians(h)
            m.b(x + 2.1 * math.sin(r), y + 1.6 - 2.1 * math.cos(r), 0, 1.3 - abs(h) * .005, 1.3, 1, punt, licht=12)
    elif soort == "kristal":
        m.b(x, y - .3, 0, 2.2, 3.6, 2.2, punt, "y", 45, 12), m.b(x, y + 3, 0, 1.2, 1.5, 1.2, "ffffff", "y", 45, 15)
        for k in (-1, 1):
            m.b(x + k * 1.3, y - .8, 0, 1, 2.2, 1, punt, "z", -k * 22.5, 12)
    else:                                    # vlam
        m.b(x, y - .3, 0, 2.6, 2.2, 2.6, "ff8a1e", "y", 45, 14), m.b(x, y + 1.4, 0, 1.8, 1.8, 1.8, punt, "y", 0, 15), m.b(x, y + 2.9, 0, 1, 1.6, 1, "fff6c0", "y", 45, 15)
    return m


def stokken():
    return [stok("9a6a3a", "7c5230", "ffe27a", "5a3a20", ("ffe27a",)), stok("b9c48a", "98a66e", "eaf0ff", "5f6f4a", ("dfe6ff",), "maan"), stok("b8524a", "94403c", "ffffff", "5c2420", ("ff5a5a", "ffb04a", "ffec5a", "6ae07a", "5ab8ff", "b47aff")),
            stok("2c2430", "1e1822", "b45aff", "120e16", ("7a3fc4", "5a2a9a", "7a3fc4"), "kristal"), stok("efe9da", "cfc6b0", "a8ecff", "8a8272", ("8fdcff",), "kristal"), stok("5a4a2a", "46391f", "ffd24a", "2f5a30", ("d0342f", "2f7a3a"), "vlam")]


def glimmer():
    m = Model()
    for b, h in ((3.4, 9), (5.6, 7.6), (7.4, 5.4)):
        m.b(0, 8 - h / 2, 0, b, h, b, "ffc93a", licht=8)
    m.b(0, 8 - 1.7, 0, 9, 3.4, 3.4, "ffc93a", licht=8), m.b(0, 8 - 1.7, 0, 3.4, 3.4, 9, "ffc93a", licht=8), m.b(0, 7.6, 0, 7.8, .9, 7.8, "fff0a8", licht=12)
    for x, z in ((4.3, 0), (-4.3, 0), (0, 4.3), (0, -4.3)):
        m.b(x, 7.1, z, 1.4, 1.8, 1.4, "b8741a")
    return m


def plaatje():
    """Elk vakje een kleur, met wat korrel en een lichter bovenrandje."""
    r = np.random.default_rng(5)
    a = np.zeros((VAKKEN * 8, VAKKEN * 8, 3))
    for i, k in enumerate(KLEUREN):
        y, x = i // VAKKEN * 8, i % VAKKEN * 8
        c = np.array([int(k[q:q + 2], 16) for q in (0, 2, 4)], float)
        blok = c * (.93 + .12 * r.random((8, 8, 1)))
        blok[0], blok[7] = blok[0] * 1.07, blok[7] * .9
        a[y:y + 8, x:x + 8] = np.clip(blok, 0, 255)
    return Image.fromarray(a.astype("uint8"), "RGB").convert("RGBA")


def pak(js, png, gevallen, S):
    def erbij(voorwerp, merk, naam, model, tonen):
        js(f"assets/wt/models/item/{naam}.json", model.json(tonen))
        gevallen.setdefault(voorwerp, []).append((merk, {"type": "minecraft:model", "model": f"wt:item/{naam}"}))
    h = hoeden()
    for i, d in enumerate(S["hoeden"], 1):
        if d["id"] in h:                     # de drakenkop is van zichzelf al mooi
            erbij(d["voorwerp"], f"wt_hoed{i}", f"hoed_{d['id']}", h[d["id"]], HOOFD)
    for i, (d, m) in enumerate(zip(S["stokken"], stokken(), strict=True), 1):
        erbij(d["voorwerp"], f"wt_stok{i}", f"stok{i}", m, HAND)
    erbij("gold_block", "wt_glim", "glimmer", glimmer(), {})
    png("assets/wt/textures/item/kleuren.png", plaatje())
