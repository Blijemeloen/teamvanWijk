"""Gewaden voor het texture pack: leren kleding wordt een echte toverjas, met per gewaad een eigen borduursel.

De jas zelf is grijs; Minecraft kleurt hem. Het borduursel vervangt de randversiering en krijgt zijn kleur van de
stof in de instellingen (goud, koper, diamant ...). Alles op dubbele fijnheid: 128x64.
"""
import numpy as np
from PIL import Image, ImageDraw

from doek import X, Y, Doek, hex_, tinten, veelhoek

# borduurpatroontjes: cijfers zijn tinten van licht (1) naar donker (4)
MOTIEF = {
    "ster": ("...1...", "...1...", "1112111", ".12221.", "..121..", ".12.21.", ".1...1."),
    "blad": ("....11.", "..1121.", ".11221.", ".12121.", ".1211..", ".211...", "3......"),
    "golf": ("..111...", ".12221..", "12...21.", "1..1.12.", "2...112.", "322..222", "33322233"),
    "vlam": ("...1...", "..11...", ".1121..", ".122.1.", "1223211", "1233221", ".13331."),
    "wolk": ("...11...", "..1221..", ".122211.", "12222221", "22222222", "........", ".1.1.1.1"),
    "maan": ("..111..", ".111...", "111...1", "111.111", "111...1", ".111...", "..111.."),
    "ruit": ("...1...", "..121..", ".12321.", "1233321", ".23332.", "..232..", "...3..."),
    "rune": ("11.1.11", "1..1..1", ".1.1.1.", "..121..", ".1.1.1.", "2..1..2", "22.1.22"),
}
# per gewaad: patroontje en de kleur ervan op het plaatje in de winkel
SOORTEN = ({"rand": "sentry", "motief": "ster", "kleur": "ffd24a"}, {"rand": "wild", "motief": "blad", "kleur": "f0935a"}, {"rand": "tide", "motief": "golf", "kleur": "8ff4f0"}, {"rand": "flow", "motief": "vlam", "kleur": "ffd24a"},
           {"rand": "spire", "motief": "wolk", "kleur": "fffaf4"}, {"rand": "eye", "motief": "maan", "kleur": "c98cff"}, {"rand": "ward", "motief": "ruit", "kleur": "5af08a"}, {"rand": "silence", "motief": "rune", "kleur": "ffd24a"})
TINT = {"1": 224, "2": 192, "3": 160, "4": 128}                        # vaste grijzen die Minecraft zelf omkleurt
# vlakken op de kleding in gewone maat (64x32): x, y, breed, hoog
LIJF = {"rechts": (16, 20, 4, 12), "voor": (20, 20, 8, 12), "links": (28, 20, 4, 12), "achter": (32, 20, 8, 12)}
ARM = {"buiten": (40, 20, 4, 12), "voor": (44, 20, 4, 12), "binnen": (48, 20, 4, 12), "achter": (52, 20, 4, 12)}
BEEN = {"buiten": (0, 20, 4, 12), "voor": (4, 20, 4, 12), "binnen": (8, 20, 4, 12), "achter": (12, 20, 4, 12)}


class Stof:
    def __init__(self):
        self.a = np.zeros((64, 128, 4), float)

    def vul(self, x, y, b, h, grijs):
        """grijs: getal, of functie van (x, y) binnen het vlak."""
        yy, xx = np.mgrid[0:h, 0:b]
        g = grijs(xx, yy) if callable(grijs) else np.full((h, b), float(grijs))
        self.a[y:y + h, x:x + b, :3], self.a[y:y + h, x:x + b, 3] = np.clip(g, 0, 255)[..., None], 255

    def kleur(self, x, y, b, h, k):
        self.a[y:y + h, x:x + b] = (*hex_(k), 255)

    def patroon(self, naam, x, y):
        for j, rij in enumerate(MOTIEF[naam]):
            for i, c in enumerate(rij):
                if c != "." and 0 <= y + j < 64:
                    self.a[y + j, x + i] = (*(TINT[c],) * 3, 255)

    def beeld(self):
        return Image.fromarray(self.a.astype("uint8"), "RGBA")


dubbel = lambda v: tuple(q * 2 for q in v)
omslag = lambda j: max(0, 5 - j * 6 // 10)   # halve breedte van de V op de borst


def plooi(sterk=26, basis=196, zaad=0):
    """Stof die in plooien valt: naar onderen dieper, met een donkere zoom."""
    def f(xx, yy):
        h, b = xx.shape
        golf = np.sin((xx + zaad) * 1.25 + yy * .06) * .6 + np.sin((xx + zaad) * .62 + 1.3) * .4
        g = basis + golf * sterk * (.35 + .65 * yy / h) - 14 * yy / h
        g += (np.random.default_rng(zaad + b).random((h, b)) - .5) * 9
        g[:1] += 22
        g[-1:] -= 46
        return g
    return f


def jas():
    """Bovenstuk met wijde mouwen, kraag en omslag, plus puntschoenen."""
    s = Stof()
    for i, v in enumerate(LIJF.values()):
        s.vul(*dubbel(v), plooi(zaad=i * 5))
    for i, v in enumerate(ARM.values()):
        x, y, b, h = dubbel(v)
        s.vul(x, y, b, h, plooi(18, 190, i * 3)), s.vul(x, y + h - 6, b, 6, plooi(12, 226, i)), s.vul(x, y + h - 7, b, 1, 128)
    for x, y, b, h, g in ((20, 16, 8, 4, 214), (28, 16, 8, 4, 120), (44, 16, 4, 4, 210), (48, 16, 4, 4, 88)):
        s.vul(*dubbel((x, y, b, h)), g)
    x, y, b, h = dubbel(LIJF["voor"])
    for j in range(13):                      # omslag in een V, met een lichtere onderjas ertussen
        w = omslag(j)
        s.vul(x + 8 - w, y + j, w * 2, 1, 238 if j % 3 else 222) if w else None
        for k in (x + 7 - w, x + 8 + w):
            s.vul(k, y + j, 1, 1, 130)
    s.vul(x + 7, y + 13, 2, h - 13, lambda xx, yy: np.where(xx == 0, 120., 222.))
    x, y, b, h = dubbel(LIJF["achter"])      # capuchon op de rug
    s.vul(x + 2, y, b - 4, 8, lambda xx, yy: 214. - yy * 9 - np.abs(xx - 5.5) * 3), s.vul(x + 4, y + 8, b - 8, 2, 130)
    for i, v in enumerate(BEEN.values()):
        x, y, b, h = dubbel(v)
        s.vul(x, y + 13, b, h - 13, plooi(8, 176, i)), s.vul(x, y + 13, b, 2, 232), s.vul(x, y + h - 2, b, 2, 84)
    s.vul(*dubbel((8, 16, 4, 4)), 70)
    return s.beeld()


def rok():
    """Onderstuk: een lange rok van stof over de benen."""
    s = Stof()
    for i, v in enumerate(LIJF.values()):
        x, y, b, h = dubbel(v)
        s.vul(x, y + 14, b, h - 14, plooi(14, 186, i * 5))
    for i, v in enumerate(BEEN.values()):
        s.vul(*dubbel(v), plooi(34, 188, i * 7))
    s.vul(*dubbel((4, 16, 4, 4)), 180), s.vul(*dubbel((8, 16, 4, 4)), 80)
    return s.beeld()


def extra_jas():
    """Wat niet meekleurt: riem met gesp en buideltje, speld op de borst en gespen op de schoenen."""
    s = Stof()
    for naam, v in LIJF.items():
        x, y, b, h = dubbel(v)
        s.kleur(x, y + 15, b, 3, "5a3a20"), s.kleur(x, y + 15, b, 1, "7c5230")
        if naam == "voor":
            s.kleur(x + 6, y + 14, 4, 5, "ffd24a"), s.kleur(x + 7, y + 15, 2, 3, "5a3a20"), s.kleur(x + 6, y + 14, 4, 1, "fff0a8")
            s.kleur(x + 12, y + 16, 3, 5, "8a5a30"), s.kleur(x + 12, y + 16, 3, 2, "a87040"), s.kleur(x + 13, y + 18, 1, 1, "ffd24a")
            s.kleur(x + 7, y + 11, 2, 2, "5fe8ff"), s.kleur(x + 6, y + 11, 1, 2, "ffd24a"), s.kleur(x + 9, y + 11, 1, 2, "ffd24a"), s.kleur(x + 7, y + 13, 2, 1, "ffd24a")
    x, y, b, h = dubbel(BEEN["voor"])
    s.kleur(x + 2, y + 17, 4, 3, "ffd24a"), s.kleur(x + 3, y + 18, 2, 1, "5a3a20")
    return s.beeld()


def borduur(motief, boven):
    """Borduursel voor bovenstuk en schoenen (boven) of voor de rok."""
    s = Stof()
    rand = lambda x, y, b: (s.vul(x, y, b, 1, 224), s.vul(x, y + 1, b, 1, 160))
    if boven:
        for naam, v in LIJF.items():
            x, y, b, h = dubbel(v)
            rand(x, y + h - 2, b)
            if naam in ("voor", "achter"):
                for dx, dy in (((-1, 7), (10, 7)) if naam == "voor" else ((4, 12),)):
                    s.patroon(motief, x + dx, y + dy)
            if naam == "voor":
                for j in range(13):          # bies langs de omslag
                    w = omslag(j)
                    s.vul(x + 7 - w, y + j, 1, 1, 224), s.vul(x + 8 + w, y + j, 1, 1, 192)
        for naam, v in ARM.items():
            x, y, b, h = dubbel(v)
            rand(x, y + h - 2, b), s.vul(x, y + h - 7, b, 1, 192), rand(x, y, b)
            if naam in ("buiten", "voor", "achter"):
                s.patroon(motief, x, y + 7)
        for v in BEEN.values():
            x, y, b, h = dubbel(v)
            rand(x, y + 13, b)
    else:
        for naam, v in BEEN.items():
            x, y, b, h = dubbel(v)
            rand(x, y + h - 3, b), s.vul(x, y + h - 12, b, 1, 192)
            if naam != "binnen":
                s.patroon(motief, x, y + h - 11), s.patroon(motief, x, y + 2) if naam == "buiten" else None
    return s.beeld()


def icoon(stuk, kleur, motief, draad):
    """Plaatje van 32x32 voor in je hand, de winkel en de menu's."""
    d, k, g = Doek(), (kleur >> 16 & 255, kleur >> 8 & 255, kleur & 255), hex_(draad)
    t = tinten(k, 8)
    if stuk == "chestplate":
        mouw = lambda s: veelhoek((16 + s * 7, 5), (16 + s * 10.5, 7), (16 + s * 15.4, 21), (16 + s * 9.4, 23.6), (16 + s * 7, 15))
        d.bol(mouw(1), k), d.bol(mouw(-1), k)
        d.bol(veelhoek((9, 4), (23, 4), (24, 18), (26.6, 31), (5.4, 31), (8, 18)), k)
        for x in (10.5, 21.5):
            d.verf(veelhoek((x, 19), (x + 1, 19), (x + (x - 16) * .25 + 1, 30), (x + (x - 16) * .25, 30)), t[1], .6)
        d.verf(veelhoek((11, 3), (21, 3), (16.6, 15), (15.4, 15)), t[1]), d.verf(veelhoek((12.6, 3), (19.4, 3), (16, 12)), (244, 238, 226))
        d.verf((np.abs(X - 16) < 1) & (Y > 15) & (Y < 31), g), d.verf((np.abs(X - 15.5) < .6) & (Y > 15) & (Y < 31), tinten(g)[5])
        for s in (-1, 1):
            d.verf(veelhoek((16 + s * 5.4, 3.4), (16 + s * 4, 3.4), (16, 14.6), (16 + s * .4, 16.4)), g), d.verf(veelhoek((16 + s * 14.6, 18.6), (16 + s * 15.4, 21), (16 + s * 9.4, 23.6), (16 + s * 8.8, 21.4)), g)
        d.verf((Y > 29) & (Y < 30) & (X > 5) & (X < 27), g), d.verf((Y > 17) & (Y < 20) & (X > 8) & (X < 24), hex_("5a3a20")), d.verf((Y > 16.4) & (Y < 20.6) & (X > 14) & (X < 18), hex_("ffd24a")), d.verf((Y > 17.6) & (Y < 19.4) & (X > 15) & (X < 17), hex_("5a3a20"))
        plekken = ((6, 22), (19, 22))
    elif stuk == "leggings":
        d.bol(veelhoek((8, 3), (24, 3), (28, 30), (4, 30)), k)
        for x in (-7, -2.6, 2.6, 7):
            d.verf(veelhoek((16 + x * .6, 7), (16 + x * .6 + 1, 7), (16 + x + 1, 29), (16 + x, 29)), t[1], .6)
        d.verf((Y > 3) & (Y < 6) & (X > 7.4) & (X < 24.6), hex_("5a3a20")), d.verf((Y > 28) & (Y < 29) & (X > 4) & (X < 28), g)
        plekken = ((5, 20), (13, 20), (20, 20))
    else:
        for x in (1, 16):
            d.bol(veelhoek((x + 3, 7), (x + 11, 7), (x + 11, 18), (x + 14, 24), (x + 15, 21), (x + 15, 27), (x + 3, 27)), k), d.verf((X > x + 2.6) & (X < x + 14.6) & (Y > 26) & (Y < 28), t[0]), d.verf((X > x + 2.6) & (X < x + 11.4) & (Y > 7) & (Y < 9.4), g), d.verf((X > x + 5) & (X < x + 9) & (Y > 19) & (Y < 22), hex_("ffd24a"))
        plekken = ()
    im = d.omlijn().beeld().copy()
    px, lg = im.load(), tinten(g, 6)
    for x0, y0 in plekken:
        for j, rij in enumerate(MOTIEF[motief]):
            for i, c in enumerate(rij):
                if c != "." and px[x0 + i, y0 + j][3] > 200:
                    px[x0 + i, y0 + j] = (*lg[{"1": 5, "2": 4, "3": 3, "4": 2}[c]], 255)
    return im


def voorbeeld(i, kleuren):
    """Hoe iemand eruitziet in dit gewaad; alleen om zelf te bekijken."""
    im = Image.new("RGBA", (64, 72))
    t = SOORTEN[i]
    def leg(v, x, y, laag, k=None, boven=True):
        q = laag.crop((v[0] * 2, v[1] * 2, (v[0] + v[2]) * 2, (v[1] + v[3]) * 2))
        if k is not None:
            a = np.asarray(q, float).copy()
            a[..., :3] *= np.array((k >> 16 & 255, k >> 8 & 255, k & 255)) / 255
            q = Image.fromarray(a.astype("uint8"), "RGBA")
        im.alpha_composite(q, (x, y))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 0, 39, 15), fill=(224, 176, 140))
    def naar_draad(b):
        a, lk = np.asarray(b, float).copy(), tinten(hex_(t["kleur"]), 6)
        for c, n in TINT.items():
            a[(a[..., 0] == n) & (a[..., 3] > 0), :3] = lk[{"1": 5, "2": 4, "3": 3, "4": 2}[c]]
        return Image.fromarray(a.astype("uint8"), "RGBA")
    for lagen, k, delen in (((rok(), None, borduur(t["motief"], False)), kleuren[1], ("been",)), ((jas(), extra_jas(), borduur(t["motief"], True)), kleuren[2], ("been",)), ((jas(), extra_jas(), borduur(t["motief"], True)), kleuren[0], ("lijf", "arm"))):
        for deel in delen:
            for v, x, y in {"been": ((BEEN["voor"], 24, 40), (BEEN["voor"], 32, 40)), "lijf": ((LIJF["voor"], 24, 16),), "arm": ((ARM["voor"], 16, 16), (ARM["voor"], 40, 16))}[deel]:
                leg(v, x, y, lagen[0], k)
                if lagen[1]:
                    leg(v, x, y, lagen[1])
                leg(v, x, y, naar_draad(lagen[2]))
    return im


def pak(js, png, gevallen, S):
    tb = "assets/minecraft/textures/"
    for laag, a, b in (("humanoid", jas(), extra_jas()), ("humanoid_leggings", rok(), None)):
        png(f"{tb}entity/equipment/{laag}/leather.png", a)
        png(f"{tb}entity/equipment/{laag}/leather_overlay.png", b or Image.new("RGBA", (128, 64)))
    for i, (d, s) in enumerate(zip(S["gewaden"], SOORTEN, strict=True), 1):
        assert d["rand"][0] == s["rand"], (d["naam"], "ander borduursel in de instellingen")
        for laag, boven in (("humanoid", True), ("humanoid_leggings", False)):
            n = f"{tb}trims/entity/{laag}/{s['rand']}.png"
            png(n, borduur(s["motief"], boven)), js(n + ".mcmeta", {"palette": {"base_palette": "trim_base"}})
        for stuk, k in zip(("chestplate", "leggings", "boots"), d["kleur"]):
            naam = f"gewaad{i}_{stuk}"
            png(f"assets/wt/textures/item/{naam}.png", icoon(stuk, k, s["motief"], s["kleur"]))
            js(f"assets/wt/models/item/{naam}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"wt:item/{naam}"}})
            gevallen.setdefault(f"leather_{stuk}", []).append((f"wt_gewaad{i}", {"type": "minecraft:model", "model": f"wt:item/{naam}"}))
