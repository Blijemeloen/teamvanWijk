"""Dertig familiars, opgebouwd uit kleine zwevende blokjes. Maten in twintigsten van een blok; z wijst naar de kijker.

Een blokje is (blok, x, y, z, breed, hoog, diep): x en z zijn het midden, y is de onderkant.
"""
ZW, WIT, GOUD = "black_concrete", "white_concrete", "gold_block"


def ogen(x=2.2, y=6.2, z=6.1, maat=1.5, kleur=ZW, wit=False):
    uit = []
    for s in (-1, 1):
        if wit:
            uit.append((wit if isinstance(wit, str) else WIT, s * x, y - .7, z - .1, maat + 1.3, maat + 1.5, .3))
        uit.append((kleur, s * x, y, z + (.15 if wit else 0), maat, maat * 1.15, .3))
    return uit


def oren(soort, blok, binnen=None):
    b, h, x, y = {"punt": (2.4, 2.8, 2.9, 10), "rond": (3.4, 3.4, 3.6, 9), "lang": (1.8, 6.5, 2, 10), "hang": (1.6, 4.6, 4.7, 4.6)}[soort]
    uit = []
    for s in (-1, 1):
        uit.append((blok, s * x, y, 3, b, h, 1.4))
        if soort == "punt":
            uit.append((blok, s * (x + .3), y + h, 3, 1.1, 1.3, 1.2))
        if binnen:
            uit.append((binnen, s * x, y + .6, 3.8, b - 1.2, h - 1.2, .2))
    return uit


def dier(lijf, kop=None, oor=None, oog=None, snuit=None, neus=None, staart=None, poot=None, buik=None, extra=()):
    """Standaard beestje: lijf achter, grote kop ervoor."""
    d = [(lijf, 0, 0, -2, 7, 6, 8), (kop or lijf, 0, 3, 3, 8.4, 7.2, 6)]
    d += oog if oog is not None else ogen()
    d += oor or []
    if snuit:
        d.append((snuit, 0, 3.6, 6.3, 3.8, 2.4, 1.2))
    if neus:
        d.append((neus, 0, 5.2, 6.9, 1.4, 1, .5))
    if staart:
        d.append((staart, 4.6, 2, -4, 2, 6, 2))
    if buik:
        d.append((buik, 0, .3, 2.1, 5, 3, .3))
    for s in (-1, 1) if poot is not False else ():
        d.append((poot or lijf, s * 2.2, -1.4, 1, 2, 1.8, 2.4))
    return d + list(extra)


def vleugels(blok, breed=6, hoog=5, y=3, z=-2, punt=None):
    uit = []
    for s in (-1, 1):
        uit.append((blok, s * (3.6 + breed / 2), y, z, breed, hoog, .8))
        uit.append((punt or blok, s * (3.6 + breed * .85), y + hoog, z, breed * .6, hoog * .4, .8))
    return uit


def slak():
    return [("yellow_terracotta", 0, 0, 1, 5, 2.4, 11), ("yellow_terracotta", 0, 2, 5, 4.6, 4.4, 3.4), ("brown_terracotta", 0, 2.2, -2, 6, 7.4, 7.4), ("orange_terracotta", 0, 3.8, 1.8, 3.4, 4.2, .4),
            ("yellow_terracotta", -1.4, 6.4, 5, .8, 2.6, .8), ("yellow_terracotta", 1.4, 6.4, 5, .8, 2.6, .8)] + ogen(1.4, 8.8, 5, 1.5, ZW) + [("pink_concrete", 0, 3, 6.8, 2, .7, .2)]


def bij():
    return [("yellow_wool", 0, 1, 1, 8, 7, 9)] + [(ZW, 0, .9, z, 8.3, 7.2, 1.6) for z in (-1.4, 1.8)] + ogen(2.2, 4.2, 5.6, 1.7) + [
        ("white_stained_glass", -3.6, 8, 0, 5.4, .5, 4.4), ("white_stained_glass", 3.6, 8, 0, 5.4, .5, 4.4), (ZW, -1.6, 8, 4.6, .7, 2.6, .7), (ZW, 1.6, 8, 4.6, .7, 2.6, .7), ("pink_concrete", 0, 2.6, 5.6, 1.8, .7, .2)]


def vis():
    return [("orange_concrete", 0, 1, 0, 6.4, 7, 9), ("orange_wool", 0, 8, -1, 1.2, 3, 5), ("yellow_concrete", -4.6, 2.6, 0, 3.4, 3, 1), ("yellow_concrete", 4.6, 2.6, 0, 3.4, 3, 1), (WIT, 0, 1, 2, 6.6, 2.2, 3),
            ("orange_wool", 0, 7, -6, 1.2, 5, 3.4)] + ogen(2, 4.8, 4.6, 1.5, ZW, True) + [("red_concrete", 0, 2.6, 4.6, 1.8, .8, .3)]


def schildpad():
    return [("green_terracotta", 0, 1.4, -2, 10, 5.4, 9), ("green_concrete", 0, 6.6, -2, 6.4, 1.6, 6), ("lime_terracotta", 0, .6, -2, 11, 1.4, 10), ("lime_terracotta", 0, 2.4, 4.4, 5.6, 5.4, 5)] + ogen(1.6, 5, 7, 1.3) + [
        ("green_concrete", 0, 3.4, 7, 2.2, .6, .2)] + [("lime_terracotta", s * 4.4, -.8, z, 2.4, 2, 2.4) for s in (-1, 1) for z in (1.6, -5)]


def kikker():
    return [("lime_concrete", 0, 0, 0, 9.4, 5.6, 8), ("lime_wool", 0, 0, 3.9, 7, 2.4, .6)] + [(WIT, s * 2.9, 5.4, 2, 3, 3, 3) for s in (-1, 1)] + ogen(2.9, 6.2, 3.6, 1.5) + [("green_concrete", 0, 3, 4.1, 5.6, .6, .3),
            ("green_concrete", -5, -.6, 1.6, 2.6, 1.6, 4), ("green_concrete", 5, -.6, 1.6, 2.6, 1.6, 4)]


def egel():
    stekels = [("brown_concrete", x, 3 + y, -2.4 + z, 1, 1, 6.4) for x, y, z in ((-3, 4.8, 0), (0, 5.8, 0), (3, 4.8, 0), (-4.6, 2, 0), (4.6, 2, 0), (-1.5, 6, -1), (1.5, 6, -1))]
    return [("brown_terracotta", 0, 0, -1.4, 9, 8, 7), ("smooth_sandstone", 0, .6, 3, 6.6, 5.4, 3)] + stekels + ogen(1.7, 3.4, 4.6, 1.3) + [("smooth_sandstone", 0, 1.6, 5, 2.4, 2, 1.6), (ZW, 0, 2.8, 5.8, 1.2, 1, .5)]


def uil():
    return [("brown_wool", 0, 0, 0, 8.4, 10, 7), ("brown_terracotta", -4.6, 1, 0, 1.4, 6.6, 5), ("brown_terracotta", 4.6, 1, 0, 1.4, 6.6, 5), ("white_terracotta", 0, .6, 3.5, 5, 4, .4)] + ogen(2, 6.2, 3.7, 1.4, ZW, "yellow_concrete") + [
        ("orange_concrete", 0, 4.4, 4, 1.4, 1.6, 1), ("brown_wool", -3, 10, 0, 1.8, 2, 1.4), ("brown_wool", 3, 10, 0, 1.8, 2, 1.4)]


def pinguin():
    return [(ZW, 0, 0, 0, 8, 10.6, 7), (WIT, 0, .6, 3.5, 5.6, 5, .4), (WIT, 0, 5.2, 3.5, 6.4, 3.4, .35)] + ogen(1.9, 6.2, 3.8, 1.3) + [("orange_concrete", 0, 4.8, 4.1, 2, 1.2, 1.3), (ZW, -4.7, 1.6, 0, 1.2, 5.6, 4), (ZW, 4.7, 1.6, 0, 1.2, 5.6, 4),
            ("orange_concrete", -2, -1, 2, 2.6, 1, 4), ("orange_concrete", 2, -1, 2, 2.6, 1, 4)]


def spook():
    return [("white_stained_glass", 0, 0, 0, 9, 11, 8), ("white_wool", 0, 1.6, 0, 7, 8.4, 6)] + ogen(1.8, 6, 4.2, 1.7) + [(ZW, 0, 3.4, 4.2, 1.6, 1.8, .3), ("pink_concrete", -3, 4.8, 4.15, 1.3, .8, .2), ("pink_concrete", 3, 4.8, 4.15, 1.3, .8, .2),
            ("white_stained_glass", -5.6, 4, 1, 2.4, 2, 2), ("white_stained_glass", 5.6, 4, 1, 2.4, 2, 2)]


def zwam():
    return [("white_terracotta", 0, 0, 0, 6, 6, 6), ("red_concrete", 0, 5.4, 0, 11, 3, 11), ("red_concrete", 0, 8.2, 0, 7.4, 2, 7.4)] + [(WIT, x, y, z, b, h, d) for x, y, z, b, h, d in (
        (-3, 6, 5.5, 2, 1.6, .3), (2.4, 6.4, 5.5, 1.6, 1.3, .3), (0, 10.1, 1, 2.2, .3, 2.2), (3.9, 8.3, 2.6, 1.4, .4, 1.4), (-4, 8.3, 1.6, 1.6, .4, 1.6))] + ogen(1.5, 2.8, 3.1, 1.2) + [("pink_concrete", 0, 1.8, 3.05, 1.6, .6, .2)]


def kever():
    return [("amethyst_block", 0, 1.4, -1, 8.6, 6.4, 9), ("purple_concrete", 0, 7.6, -1, .8, .5, 9), ("polished_blackstone", 0, .6, 4, 6, 5, 3)] + ogen(1.8, 3, 5.6, 1.5, "light_blue_concrete") + [(ZW, -1.6, 5.4, 5, .6, 3.4, .6), (ZW, 1.6, 5.4, 5, .6, 3.4, .6),
            ("amethyst_block", -1.6, 8.6, 5, 1.2, 1.2, 1.2), ("amethyst_block", 1.6, 8.6, 5, 1.2, 1.2, 1.2)] + [(ZW, s * 4.8, -.4, z, 1.6, 2, 1) for s in (-1, 1) for z in (2, -1, -4)]


def vuurgeest():
    return [("magma_block", 0, 0, 0, 7.4, 7.4, 7.4), ("orange_stained_glass", 0, -.6, 0, 9, 9, 9), ("shroomlight", 0, 8, 0, 5, 2.6, 5), ("yellow_stained_glass", -1, 10.4, 0, 2.4, 2.6, 2.4), ("orange_stained_glass", 1.8, 10.4, 0, 1.8, 1.6, 1.8)] + ogen(1.9, 4, 4.7, 1.8, WIT) + [
        (WIT, 0, 2, 4.7, 2.6, .8, .3)]


def draak(huid, buik, vleugel, hoorn, oog=ZW, extra=()):
    return dier(huid, oog=ogen(2.4, 6.6, 6.1, 1.6, oog), snuit=huid, buik=buik, staart=None, extra=vleugels(vleugel, 6.4, 5.4, 4) + [
        (hoorn, -2.6, 10, 2.4, 1.2, 3, 1.2), (hoorn, 2.6, 10, 2.4, 1.2, 3, 1.2), (hoorn, 0, 10, 1.2, 1, 1.4, 3), (ZW, -.9, 4.9, 6.95, .6, .6, .2), (ZW, .9, 4.9, 6.95, .6, .6, .2), (huid, 0, .4, -7.4, 2, 2, 4)] + list(extra))


def eenhoorn():
    manen = [(b, x, y, 1.6, 2, 2.4, 5) for b, x, y in (("magenta_wool", -4.2, 8), ("purple_wool", -4.6, 5.6), ("light_blue_wool", -4.4, 3.2), ("magenta_wool", 0, 9.6))]
    return dier("white_concrete", oor=oren("punt", WIT, "pink_concrete"), snuit="pink_terracotta", staart="purple_wool", poot="light_gray_concrete", extra=manen + [(GOUD, 0, 10.2, 4.6, 1.6, 2.4, 1.6), (GOUD, 0, 12.6, 4.6, .9, 2.4, .9)])


def maankat():
    maan = [(GOUD, x, y, 3.4, b, h, .8) for x, y, b, h in ((-.6, 13, 3.4, 1), (-1.6, 14, 1.4, 1.2), (-2, 15.2, 1.4, 2), (-1.6, 17.2, 1.4, 1.2), (-.6, 18.2, 3.4, 1))]
    return dier("blue_terracotta", kop="blue_concrete", oog=ogen(2.2, 6, 6.1, 1.7, "yellow_concrete"), oor=oren("punt", "blue_concrete", "light_blue_concrete"), snuit="light_blue_concrete", neus="pink_concrete", staart="blue_concrete", extra=maan + [
        ("pearlescent_froglight", -2.6, 3, 2.3, 1, 1, .3), ("pearlescent_froglight", 4.6, 7.8, -4, 2.2, 2.2, 2.2), (GOUD, 0, 8.6, 6.05, 1.4, 1, .25)])


def sterrendraak():
    return draak("obsidian", "pearlescent_froglight", "purple_stained_glass", GOUD, "yellow_concrete", [("sea_lantern", -3.4, 8.4, 6.05, .7, .7, .2), ("sea_lantern", 3.2, 4.4, 6.05, .7, .7, .2), ("sea_lantern", 1.2, 9, 6.05, .6, .6, .2),
                 (GOUD, 0, 14.2, 2, 1.2, 4, .8), (GOUD, 0, 15.6, 2, 4, 1.2, .8), ("sea_lantern", 0, 15.4, 2.1, 1.6, 1.6, 1)])


NAMEN = {
    "Muis": lambda: dier("light_gray_wool", oor=oren("rond", "light_gray_wool", "pink_concrete"), snuit="white_wool", neus="pink_concrete", staart="pink_terracotta"),
    "Slak": slak,
    "Kuiken": lambda: dier("yellow_wool", poot="orange_concrete", extra=[("orange_concrete", 0, 4.6, 6.6, 2.4, 1.6, 1.6), ("yellow_wool", 0, 10.2, 3, 1.4, 1.6, 1.4), ("yellow_concrete", -4, 1.4, -2, 1.2, 3.4, 5), ("yellow_concrete", 4, 1.4, -2, 1.2, 3.4, 5)]),
    "Slijmpje": lambda: [("slime_block", 0, 0, 0, 10, 9.4, 10), ("lime_concrete", 0, 2, 0, 5.4, 5.4, 5.4)] + ogen(2.2, 4.6, 5.1, 1.9) + [(ZW, .4, 2.6, 5.1, 1.8, .8, .3)],
    "Bij": bij,
    "Goudvis": vis,
    "Konijn": lambda: dier("white_wool", oor=oren("lang", "white_wool", "pink_concrete"), neus="pink_concrete", extra=[("white_concrete", 0, 1.4, -6.6, 2.8, 2.8, 2)]),
    "Schildpad": schildpad,
    "Lammetje": lambda: dier("white_wool", kop="pink_terracotta", oor=oren("hang", "pink_terracotta"), poot="gray_concrete", neus=ZW, extra=[("white_wool", 0, 8.8, 2.4, 9, 3, 6)]),
    "Kikker": kikker,
    "Biggetje": lambda: dier("pink_wool", oor=oren("punt", "pink_concrete"), extra=[("pink_concrete", 0, 3.8, 6.5, 4, 2.8, 1.2), (ZW, -.9, 4.7, 7.15, .7, .9, .2), (ZW, .9, 4.7, 7.15, .7, .9, .2)]),
    "Egel": egel,
    "Kat": lambda: dier("orange_wool", oor=oren("punt", "orange_wool", "pink_concrete"), snuit=WIT, neus="pink_concrete", staart="orange_wool", poot=WIT, extra=[("orange_terracotta", 0, 9.4, 6.05, 1, 1, .2), ("orange_terracotta", 1.8, 9.4, 6.05, .7, 1, .2), ("orange_terracotta", -1.8, 9.4, 6.05, .7, 1, .2)]),
    "Uil": uil,
    "Vos": lambda: dier("orange_concrete", oor=oren("punt", "orange_concrete", ZW), snuit=WIT, neus=ZW, poot=ZW, extra=[("orange_concrete", 5, 1, -4, 3, 5, 3), (WIT, 5, 6, -4, 2.6, 2, 2.6), (WIT, -3.4, 3.4, 6.02, 1.6, 2.6, .2), (WIT, 3.4, 3.4, 6.02, 1.6, 2.6, .2)]),
    "Papegaai": lambda: dier("red_wool", oog=ogen(2.3, 6.4, 6.1, 1.3, ZW, True), poot="gray_concrete", extra=[("yellow_concrete", 0, 4, 6.9, 2.2, 2.8, 1.8), ("blue_wool", -4.2, 1, -2, 1.4, 5, 6), ("blue_wool", 4.2, 1, -2, 1.4, 5, 6), ("yellow_wool", 0, 10.2, 2, 1.4, 2.4, 3)]),
    "Vleermuis": lambda: dier("gray_wool", oor=oren("punt", "gray_wool", "pink_terracotta"), snuit="light_gray_concrete", poot=False, extra=vleugels("gray_concrete", 7, 4, 3.4) + [(WIT, -1, 3, 6.6, .6, 1, .3), (WIT, 1, 3, 6.6, .6, 1, .3)]),
    "Axolotl": lambda: dier("pink_concrete", extra=[("magenta_concrete", s * (4.6 + i * .4), y, 2, 2.6, .9, .8) for s in (-1, 1) for i, y in enumerate((4.6, 6.8, 9))] + [("magenta_concrete", 0, 4.6, 6.05, 2.6, .6, .2), ("pink_wool", 0, 1.6, -7, 1, 3.4, 4)]),
    "Pinguïn": pinguin,
    "Panda": lambda: dier("white_wool", oog=ogen(2.2, 6, 6.15, 1.2, WIT, ZW), oor=oren("rond", "black_wool"), neus=ZW, poot="black_wool", extra=[("black_wool", 0, 0, 1, 7.4, 2.4, 2)]),
    "Spookje": spook,
    "Zwammetje": zwam,
    "Kristalkever": kever,
    "IJsvos": lambda: dier("packed_ice", oor=oren("punt", "packed_ice", "light_blue_concrete"), oog=ogen(2.2, 6.2, 6.1, 1.6, "blue_concrete"), snuit=WIT, neus="blue_concrete", poot="blue_ice", extra=[("blue_ice", 5, 1, -4, 3, 5, 3), (WIT, 5, 6, -4, 2.4, 2.4, 2.4)]),
    "Vuurgeest": vuurgeest,
    "Babydraak": lambda: draak("purple_concrete", "magenta_concrete", "magenta_stained_glass", WIT, "yellow_concrete"),
    "Feniks": lambda: dier("red_concrete", kop="orange_concrete", poot="yellow_concrete", extra=vleugels("orange_wool", 6.6, 5, 4, punt="yellow_wool") + [("yellow_concrete", 0, 4.4, 6.9, 2, 1.8, 1.8), ("shroomlight", 0, 10.2, 2.4, 1.6, 4, 1.6), ("red_wool", -1.8, 10.2, 2, 1.2, 2.4, 1.4), ("red_wool", 1.8, 10.2, 2, 1.2, 2.4, 1.4)]),
    "Eenhoorn": eenhoorn,
    "Maankat": maankat,
    "Sterrendraak": sterrendraak,
}
