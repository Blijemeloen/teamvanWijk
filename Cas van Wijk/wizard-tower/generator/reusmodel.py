"""De reus uit De Leegte: een berg rotsblokken met een paarse gloed in de kieren. Van zijn heupen af steekt hij boven het strijdveld uit.

Maten zijn in blokken; (0, 0, 0) ligt op loophoogte onder het midden van zijn lijf en hij kijkt naar +z, naar de spelers.
Een houding zegt hoe het lijf leunt, waar de kop naar kijkt en waar de handen zijn; de ellebogen rekenen we daarbij uit.
"""
import math
import random

from draakmodel import EEN, Deel, X, Y, Z, draai, kijk, maal, plus, q_as

ROTS = ["deepslate", "stone", "cobbled_deepslate", "tuff", "andesite", "smooth_basalt", "deepslate", "tuff", "mossy_cobblestone"]
GLOED, KERN, HOORN, TAND = "magenta_concrete", "pearlescent_froglight", "bone_block", "calcite"
LICHT = {GLOED, KERN, "amethyst_block", "magenta_stained_glass", "crying_obsidian"}                          # deze delen geven zelf licht
HEUP = (0, -4, 0)
SCHOUDER, NEK, HART = (8.4, 16.2, .4), (0, 18.6, 2.2), (0, 10.6, 5.0)                                        # vanaf de heup
ARM = 11.6                                   # lengte van boven- en onderarm
# houding: zakken, leunen, draaien, kop (naar rechts, omlaag), kaak, hart open, linkerhand (x, y, z, draai, omlaag) en rechterhand
STEUN = lambda s, diep=0: (s * 11.5, 1.5 - diep, 11.2, 0, 10)
_h = {
    "onder": (-34, 0, 0, (0, 10), 4, 0, (-11.5, -24, 9, 0, -60), (11.5, -24, 9, 0, -60)),
    "grijp": (-24, 4, 0, (0, -10), 6, 0, STEUN(-1), STEUN(1)),
    "rust": (0, 7, 0, (0, 14), 5, 0, STEUN(-1), STEUN(1)),
    "adem": (-.7, 9, 0, (0, 17), 9, 0, STEUN(-1), STEUN(1)),
    "hef_l": (.6, -5, -12, (-24, 16), 14, 0, (-13, 27, 4, 0, -50), STEUN(1)),
    "sla_l": (1, 21, 15, (-16, 12), 18, 1, (-11, 1.9, 20, 0, 70), STEUN(1)),
    "hef_m": (.8, -8, 0, (0, 20), 16, 0, (-2.3, 30, 3, 0, -60), (2.3, 30, 3, 0, -60)),
    "sla_m": (4.5, 21, 0, (0, 14), 20, 1, (-2.5, 1.9, 20, 0, 70), (2.5, 1.9, 20, 0, 70)),
    "hef_b": (1, -9, 0, (0, 10), 24, 0, (-15, 27, 4, 20, -50), (15, 27, 4, -20, -50)),
    "sla_b": (1, 20, 0, (0, 6), 26, 1, (-9, 1.6, 13.4, 0, 75), (9, 1.6, 13.4, 0, 75)),
    "brul": (.8, -9, 0, (0, -30), 40, 1, (-20, 17, 5, -40, -70), (20, 17, 5, 40, -70)),
    "dood": (-4, 26, 6, (14, 46), 30, 1, (-12, .6, 13, -14, 20), (12, .2, 11.5, 20, 30)),
}
_om = lambda h: (h[0], h[1], -h[2], (-h[3][0], h[3][1]), *h[4:6], (-h[7][0], *h[7][1:3], -h[7][3], h[7][4]), (-h[6][0], *h[6][1:3], -h[6][3], h[6][4]))
HOUDING = {**_h, "hef_r": _om(_h["hef_l"]), "sla_r": _om(_h["sla_l"])}
GLIJ = {"onder": 2, "grijp": 24, "rust": 18, "adem": 30, "hef_l": 15, "hef_m": 15, "hef_r": 15, "hef_b": 15, "sla_l": 5, "sla_m": 5, "sla_r": 5, "sla_b": 5, "brul": 13, "dood": 22}


def delen():
    r, d = random.Random(7), []

    def brok(groep, midden, maat, blok=None, q=EEN, wild=9):
        w = lambda: r.uniform(-wild, wild)
        d.append(Deel(groep, blok or r.choice(ROTS), midden, maat, maal(q, maal(q_as(Y, w()), maal(q_as(X, w()), q_as(Z, w())))) if wild else q))

    # het lijf in lagen: een donkere kern, een gloeiende binnenkant en daar rotsblokken voor
    lagen = ((-12, 2.2, 1.9), (-8.6, 3.4, 2.5), (-5.2, 4.3, 3), (-1.8, 4.9, 3.4), (1.6, 5.3, 3.7), (5, 6.2, 4), (8.4, 7.3, 4.3), (11.8, 7.9, 4.3), (15.2, 7.2, 3.9), (17.6, 4, 3))
    for i, (y, b, diep) in enumerate(lagen):
        d.append(Deel("romp", "deepslate", (0, y, -.9), (1.7 * b, 3.7, 1.35 * diep)))
        if 0 < i < 9:
            d.append(Deel("romp", GLOED, (0, y, diep * .28), (1.72 * b, 3.2, diep * .8)))
        n = max(1, round(2 * b / 3.1))
        for k in range(n):
            x = (k - (n - 1) / 2) * 2 * b / n + (.6 if i % 2 else -.6) * (n > 1)
            if 7 < y < 13 and abs(x) < 2.3:
                continue                     # hier zit zijn hart
            brok("romp", (x, y + r.uniform(-.35, .35), diep * math.sqrt(max(.2, 1 - .62 * (x / b) ** 2)) - .9), (2 * b / n - r.uniform(.3, .75), 3.2 - r.uniform(0, .6), 2.6))
        for s in (-1, 1):
            brok("romp", (s * b * .96, y + r.uniform(-.4, .4), -.4), (2.3, 3.4, 1.5 * diep))
    for x, y, q in ((0, 14.1, 4), (0, 7.1, -4)):                                # richels boven en onder het hart
        brok("romp", (x, y, 4.1), (5.6, 1.5, 2.3), "polished_blackstone", wild=3)
    for s in (-1, 1):                        # schouders: grote keien met kristallen erop
        brok("romp", (s * 8.6, 17.6, -.2), (5.4, 4.4, 5.4)), brok("romp", (s * 10.4, 15.8, .3), (3.4, 4, 4.4)), brok("romp", (s * 6.2, 18.6, .6), (3.6, 3, 4))
        for dx, dz, lang, a, b in ((.2, -.6, 6.4, 12, -14), (2.0, .6, 4.6, 32, 6), (-1.5, .5, 4, -6, 14), (1.2, -2, 4.4, 26, -34)):
            q = maal(q_as(Z, -s * a), q_as(X, b))
            d.append(Deel("romp", "amethyst_block", plus((s * (8.6 + dx), 19.2, dz), draai(q, (0, lang / 2 - .6, 0))), (1.15, lang, 1.15), maal(q, q_as(Y, 45))))
            d.append(Deel("romp", "magenta_stained_glass", plus((s * (8.6 + dx), 19.2, dz), draai(q, (0, lang - .4, 0))), (.7, .9, .7), maal(q, q_as(Y, 45))))
    # het hart: een kristal dat opengaat als hij net heeft uitgehaald
    for blok, maat, q in ((KERN, 1.5, q_as(Y, 45)), ("amethyst_block", 2.0, maal(q_as(Z, 45), q_as(X, 45))), ("amethyst_block", 2.0, maal(q_as(X, 45), q_as(Y, 45))), ("magenta_stained_glass", 2.7, maal(q_as(Z, 45), q_as(Y, 20)))):
        d.append(Deel("hart", blok, (0, 0, 0), (maat,) * 3, q))
    for s, g in ((-1, "luikl"), (1, "luikr")):
        for y, h in ((1.35, 2.4), (-1.15, 2.5)):
            d.append(Deel(g, "polished_blackstone" if y > 0 else "blackstone", (s * 1.25, y, 0), (2.4, h, 1.1), maal(q_as(Z, s * 5), q_as(Y, s * 8))))
    kop(d, brok)
    for g, s in (("l", -1), ("r", 1)):
        arm(d, brok, g, s)
    return d


def kop(d, brok):
    """Oorsprong = de nek; het gezicht kijkt naar +z."""
    k = lambda blok, midden, maat, q=EEN: d.append(Deel("kop", blok, midden, maat, q))
    k("deepslate", (0, 3.2, -.2), (5.2, 4.8, 4.6)), k(GLOED, (0, 3.1, .6), (4.7, 3.2, 3.7))
    for s in (-1, 1):
        brok("kop", (s * 1.5, 5.6, .6), (2.9, 1.9, 4.4), wild=5), brok("kop", (s * 2.6, 3.6, .1), (1.5, 3.2, 3.6), wild=6)
        brok("kop", (s * 1.55, 4.55, 2.35), (2.7, 1.15, 1.5), "polished_blackstone", q_as(Z, s * 13), 2)                  # boze wenkbrauw
        brok("kop", (s * 1.75, 2.1, 2.2), (1.7, 1.5, 1.5), wild=7)                                                       # wang
        d.append(Deel("oog", KERN, (s * 1.3, 3.45, 2.46), (1.55, .85, .6), q_as(Z, s * 12)))
        for (x, y, z), lang, dik, a, b in (((3.0, 5.3, 0), 2.4, 1.3, 62, 8), ((4.9, 6.6, .3), 2.5, 1.0, 26, 16), ((5.7, 8.6, .9), 2.2, .66, 2, 30)):    # hoorns
            d.append(Deel("kop", HOORN, (s * x, y, z), (dik, lang, dik), maal(q_as(Z, -s * a), q_as(X, b))))
        d.append(Deel("kop", "amethyst_block", (s * 5.75, 10.2, 1.6), (.4, 1.3, .4), maal(q_as(Z, s * 4), q_as(X, 36))))
    brok("kop", (0, 2.9, 2.75), (1.15, 2.1, 1.3), "smooth_basalt", wild=3), brok("kop", (0, 1.45, 2.3), (3.2, .8, 1.3), wild=3)                            # neus en bovenlip
    for x, y, z, lang, a in ((0, 6.4, -.8, 2.6, -8), (-1.3, 6.1, -1.2, 2, -18), (1.4, 6.1, -1.1, 2.2, -16)):                                                # kristallen kam
        d.append(Deel("kop", "amethyst_block", (x, y + lang / 2 - .5, z), (.9, lang, .9), maal(q_as(Z, -9 * x), maal(q_as(X, a), q_as(Y, 45)))))
    for x in (-1.1, -.4, .4, 1.1):
        d.append(Deel("kop", TAND, (x, .95, 2.7), (.36, .7, .36), q_as(Y, 20)))
    # de onderkaak draait om (0, 1.2, -.6); met een baard van steen
    j = lambda blok, midden, maat, q=EEN: d.append(Deel("kaak", blok, midden, maat, q))
    brok("kaak", (0, -.75, 1.9), (4.3, 1.5, 3.7), "polished_blackstone", wild=2), j(GLOED, (0, .02, 1.9), (3.3, .16, 2.9))
    for x in (-1.55, -.75, .75, 1.55):
        j(TAND, (x, .35, 3.3), (.42, .95, .42), q_as(Y, 15))
    for x, lang, z in ((-1.5, 2.6, 2.9), (-.5, 3.5, 3.1), (.6, 3.2, 3.2), (1.6, 2.4, 2.8)):
        brok("kaak", (x, -1.3 - lang / 2, z), (1.0, lang, .9), wild=6)


def arm(d, brok, g, s):
    """Langs de arm is z een deel van de lengte (0 = begin, 1 = eind)."""
    boven, onder, hand = f"boven{g}", f"onder{g}", f"hand{g}"
    d += [Deel(boven, GLOED, (0, 0, .5), (1.9, 1.9, .9)), Deel(onder, GLOED, (0, 0, .5), (2.1, 2.1, .9))]
    for z, m in ((.13, 3.9), (.42, 3.5), (.72, 3.2)):
        brok(boven, (0, 0, z), (m, m, 3.3), wild=12)
    for z, m in ((.0, 3.3), (.26, 3.7), (.55, 4.1), (.84, 4.3)):
        brok(onder, (0, 0, z), (m, m, 3.1), wild=12)
    for z, lang, a in ((.3, 2.6, -30), (.55, 3.2, -24), (.78, 2.4, -18)):       # stekels op de onderarm
        for k in (-1, 1):
            d.append(Deel(onder, "amethyst_block", (k * .9, 2.5, z + .05 * k), (.85, lang + .4 * k, .85), maal(maal(q_as(Z, -14 * k), q_as(X, a)), q_as(Y, 45))))
    brok(hand, (0, 0, 1.5), (4.3, 3.2, 3.5), wild=3), d.append(Deel(hand, GLOED, (0, -.1, 3), (3.7, 2, 1.4)))
    for x in (-1.65, -.55, .55, 1.65):
        brok(hand, (x, .15, 3.9), (.98, 2.1, 2), wild=5), brok(hand, (x, -1.1, 4.5), (.9, 1.5, 1.7), q=q_as(X, 35), wild=5)
    brok(hand, (-s * 2.5, -.4, 2.3), (1.2, 1.4, 2.8), q=q_as(Y, s * 18), wild=4)


DELEN = delen()


def kijkt(van, naar):
    v = tuple(b - a for a, b in zip(van, naar))
    lang = math.hypot(*v)
    return kijk(math.degrees(math.atan2(v[0], v[2])), -math.degrees(math.asin(v[1] / lang))), lang


def geraamte(h):
    """Per groep: (plek, draaiing, lengte voor armen). Ook 'hart' en de handen, want daar hoort een trefvlak bij."""
    zak, leun, turn, (yaw, laag), kaak, open_, lh, rh = HOUDING[h]
    q = maal(q_as(Y, turn), q_as(X, leun))
    heup = plus(HEUP, (0, zak, 0))
    op = lambda v: plus(heup, draai(q, v))
    uit = {"romp": (heup, q), "hart": (op(HART), q), "kop": (op(NEK), kijk(yaw, laag))}
    uit["oog"] = uit["kop"]
    uit["kaak"] = (plus(uit["kop"][0], draai(uit["kop"][1], (0, 1.2, -.6))), maal(uit["kop"][1], q_as(X, kaak)))
    for g, s in (("luikl", -1), ("luikr", 1)):
        uit[g] = (op(plus(HART, (s * 2.6 * open_, 0, 1.55 - .5 * open_))), maal(q, q_as(Y, s * 58 * open_)))
    for g, s, (hx, hy, hz, hyaw, hlaag) in (("l", -1, lh), ("r", 1, rh)):
        a, b = op((s * SCHOUDER[0], *SCHOUDER[1:])), (hx, hy, hz)
        ver = math.dist(a, b)
        lang = max(ARM, ver / 2 + .25)       # iets te ver weg? Dan rekt hij zich uit
        r = tuple((y - x) / ver for x, y in zip(a, b))
        pool = (s * 1.0, .55, -.5)           # de elleboog steekt naar buiten en iets omhoog
        langs = sum(x * y for x, y in zip(pool, r))
        p = tuple(x - langs * y for x, y in zip(pool, r))
        n, uitw = math.hypot(*p), math.sqrt(max(0, lang ** 2 - (ver / 2) ** 2))
        el = tuple(a[i] + r[i] * ver / 2 + p[i] / n * uitw for i in range(3))
        uit[f"boven{g}"], uit[f"onder{g}"] = (a, *kijkt(a, el)), (el, *kijkt(el, b))
        uit[f"hand{g}"] = (b, kijk(hyaw, hlaag))
    return uit


def houding(h):
    """{nummer van het deel: transformatie}."""
    g, open_, uit = geraamte(h), HOUDING[h][5], {}
    for n, d in enumerate(DELEN):
        plek, q, *lang = g[d.groep]
        if lang:                             # op een arm schuiven de blokken mee met de lengte
            e = Deel(d.groep, d.blok, (*d.midden[:2], d.midden[2] * lang[0]), (*d.maat[:2], d.maat[2] * (lang[0] if d.blok == GLOED else 1)), d.q)
            uit[n] = e.zet(plek, q)
        else:
            uit[n] = d.zet(plek, q, 1.15 if d.groep == "hart" and open_ else .7 if d.groep == "hart" else 1)
    return uit


def trefvlak(h):
    """Waar je hem kunt raken: {naam: (x, y, z van de onderkant, breedte, hoogte)}."""
    g = geraamte(h)
    hx, hy, hz = g["hart"][0]
    kx, ky, kz = plus(g["kop"][0], draai(g["kop"][1], (0, 2.6, .4)))
    bx, by, bz = plus(g["romp"][0], draai(g["romp"][1], (0, 12, -.6)))
    uit = {"hart": (hx, hy - 2.3, hz + .9, 4.4, 4.6), "kop": (kx, ky - 3.4, kz, 6.2, 7.4), "buik": (g["romp"][0][0], g["romp"][0][1] - 2, g["romp"][0][2] - .6, 8.6, 11)}
    for k, s in (("borstl", -1), ("borstr", 1)):
        px, _, pz = draai(g["romp"][1], (s * 4.6, 12, -.6))
        uit[k] = (px, by - 4.6, pz, 7.4, 10)
    for k in "lr":
        x, y, z = plus(g[f"hand{k}"][0], draai(g[f"hand{k}"][1], (0, 0, 1.6)))
        uit[f"hand{k}"] = (x, y - 2.3, z, 4.6, 4.8)
        ex, ey, ez = plus(g[f"onder{k}"][0], draai(g[f"onder{k}"][1], (0, 0, .5 * g[f"onder{k}"][2])))
        uit[f"arm{k}"] = (ex, ey - 2.5, ez, 5, 5)
    return uit


if __name__ == "__main__":
    print(len(DELEN), "delen")
    for h in HOUDING:
        t = trefvlak(h)
        print(h, {k: tuple(round(v, 1) for v in t[k][:3]) for k in ("hart", "kop", "handl")}, "armlengte", round(geraamte(h)["bovenl"][2], 1))
