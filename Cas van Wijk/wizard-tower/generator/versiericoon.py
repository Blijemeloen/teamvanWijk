"""Plaatjes van de versieringen voor in het menu: we tekenen de echte modellen heel klein na."""
import math

import numpy as np
from PIL import Image

from beeld import KEER, Beeld, rot
from doek import Doek

HOEK = {"north": ((1, 1, 0), (-1, 0, 0), (0, -1, 0)), "south": ((0, 1, 1), (1, 0, 0), (0, -1, 0)), "west": ((0, 1, 0), (0, 0, 1), (0, -1, 0)),
        "east": ((1, 1, 1), (0, 0, -1), (0, -1, 0)), "up": ((0, 1, 0), (1, 0, 0), (0, 0, 1)), "down": ((0, 0, 1), (1, 0, 0), (0, 0, -1))}
LAMP = np.array((-.45, .75, .5))
# welke onderdelen op het plaatje staan (het begin van hun naam) en vanwaar we kijken (graden opzij, graden omlaag)
KIJK = {"glazen": (("glazenl",), 60, 12), "pompoenlicht": (("lamppompoen0",), -10, 10), "blauwvuur": (("vuurkorfl",), 10, 10), "pompoenen": (("veldjel",), 20, 18), "ketels": (("ketell",), 15, 22),
        "krijsplant": (("potl0", "wortelkind0"), 10, 8), "harnas": (("harnasl",), 0, 6), "spuwer": (("waterspuwerl",), 25, 6), "schaak": (("schaakpaard",), 55, 8), "wilg": (("mopperwilg", "wilgtak"), 20, 6), "hond": (("hondenkop",), 0, 10),
        "klimop": (("klimopl",), 0, 0), "portret": (("portret_tovenaar",), 0, 0), "roos": (("roosvenster",), 0, 0), "klok": (("klok", "wijzer", "tandwiel", "slinger"), 0, 0), "vuurkop": (("drakennek", "drakenkop", "drakenkaak"), 32, 10),
        "vogels": (("vogel0",), 30, 25), "boeken": (("boek0",), 25, 32), "uilen": (("uil0",), 30, 8), "spoken": (("spook_heer",), 10, 4), "trein": (("trein0",), -50, 12), "planeten": (("planeet2",), 20, -12), "torendraak": (("draakkop", "draakkaak"), 35, 10),
        "poollicht": (("poollicht0",), 0, -5), "onweer": (("onweerswolk", "bliksem"), 0, -4)}


def vlakken(model, schaal, plek, m):
    """Elk vlak als (hoek, breedte, hoogte, plaatje, uv, licht) in gewone blokmaten."""
    for e in model["elements"]:
        a, b = np.array(e["from"], float), np.array(e["to"], float)
        r = e.get("rotation")
        q, o = (rot(r["x"], r["y"], r["z"]), np.array(r["origin"], float)) if r else (np.eye(3), np.zeros(3))
        w = m @ KEER * schaal / 16
        for kant, f in e["faces"].items():
            h, u, v = (np.array(k, float) for k in HOEK[kant])
            yield w @ (q @ (a + h * (b - a) - o) + o - 8) + plek, w @ q @ (u * (b - a)), w @ q @ (v * (b - a)), model["textures"][f["texture"][1:]], f["uv"], e.get("light_emission", 0)


def feniks():
    """De vuurvogel bestaat uit de losse stukken van de feniks."""
    import feniksmodel as F
    for groep, delen in F.modellen().items():
        plek, q = F.stand(groep, 0)
        yield from vlakken({"textures": F.TEX, "elements": delen}, 1, np.array(plek, float), np.array([F.draai(q, as_) for as_ in np.eye(3)], float).T)


def teken(dingen, plaatjes, kijk, maat=32, fijn=6):
    zicht, alles = rot(kijk[1]) @ rot(0, -kijk[0]), [] if dingen else list(feniks())
    for d in dingen:
        nr = 7 if d.snel else 0
        st = d.beweeg[1][nr] if d.beweeg else ((0, 0, 0), (0, 0, 0))
        m = rot(0, 0 if d.rond else d.kant)
        rek = np.diag(st[2] if len(st) > 2 else (1, 1, 1))
        alles += vlakken(d.beeld.json(), d.beeld.schaal * d.schaal, np.array(d.plek, float) + m @ np.array(st[1], float), m @ rot(*d.stand) @ rot(*st[0]) @ rek)
    alles = [(zicht @ p, zicht @ u, zicht @ v, *rest) for p, u, v, *rest in alles]
    hoeken = np.array([p + u * i + v * k for p, u, v, *_ in alles for i in (0, 1) for k in (0, 1)])
    laag, hoog, n = hoeken.min(0), hoeken.max(0), maat * fijn
    px, mid = (n - 2 * fijn - 2) / max(hoog[0] - laag[0], hoog[1] - laag[1]), (laag + hoog) / 2
    beeld, diep = np.zeros((n, n, 4)), np.full((n, n), -1e9)
    for p, u, v, tex, uv, licht in alles:
        normaal = np.cross(v, u)
        lang = np.linalg.norm(normaal)
        if lang < 1e-12 or normaal[2] / lang < 1e-3:
            continue
        x0, y0 = (p[0] - mid[0]) * px + n / 2, n / 2 - (p[1] - mid[1]) * px
        a = np.array(((u[0], v[0]), (-u[1], -v[1]))) * px
        det = a[0, 0] * a[1, 1] - a[0, 1] * a[1, 0]
        if abs(det) < 1e-9:
            continue
        xs, ys = x0 + np.array((0, a[0, 0], a[0, 1], a[0].sum())), y0 + np.array((0, a[1, 0], a[1, 1], a[1].sum()))
        l, r, t, b = max(0, math.floor(xs.min())), min(n, math.ceil(xs.max())), max(0, math.floor(ys.min())), min(n, math.ceil(ys.max()))
        if r <= l or b <= t:
            continue
        yy, xx = np.mgrid[t:b, l:r] + .5
        s, w = (a[1, 1] * (xx - x0) - a[0, 1] * (yy - y0)) / det, (-a[1, 0] * (xx - x0) + a[0, 0] * (yy - y0)) / det
        im = plaatjes[tex]
        k = im[np.clip(((uv[1] + (uv[3] - uv[1]) * w) / 16 * im.shape[0]).astype(int), 0, im.shape[0] - 1), np.clip(((uv[0] + (uv[2] - uv[0]) * s) / 16 * im.shape[1]).astype(int), 0, im.shape[1] - 1)]
        ver = p[2] + u[2] * s + v[2] * w
        goed = (s >= 0) & (s < 1) & (w >= 0) & (w < 1) & (k[..., 3] > 90) & (ver > diep[t:b, l:r])
        sterk = 1.12 if licht >= 8 else .7 + .5 * max(0, float(normaal / lang @ LAMP))
        beeld[t:b, l:r][goed] = np.dstack([np.clip(k[..., :3] * sterk, 0, 255), np.full(s.shape, 255.0)])[goed]
        diep[t:b, l:r][goed] = ver[goed]
    a = beeld.reshape(maat, fijn, maat, fijn, 4)
    vol = a[..., 3].sum((1, 3)) / 255
    d = Doek()
    d.p[..., :3] = (a[..., :3] * (a[..., 3:] > 0)).sum((1, 3)) / np.maximum(vol, 1)[..., None]
    d.p[..., 3] = vol >= fijn * fijn * .2
    return d.omlijn((28, 14, 44)).beeld()


def los_lampje(soort):
    """Plaatjes voor de slingers en het weer, die geen model hebben."""
    from doek import X, Y, cirkel, hex_, ster
    d = Doek()
    if soort in ("feest", "maanlicht", "vuur", "ster"):
        boog = 7 + 5 * (1 - ((X - 16) / 16) ** 2)
        d.verf(np.abs(Y - boog) < 1, hex_("5a5a6a"))
        for i, x in enumerate((5, 16, 27)):
            y = 7 + 5 * (1 - ((x - 16) / 16) ** 2) + 6
            kl = {"feest": ("e83a3a", "ffe03a", "3ac8ff")[i], "maanlicht": "dff0ff", "vuur": "ff9a2a", "ster": "ffe98a"}[soort]
            vorm = ster(x, y, 5.4, 2.2, 5) if soort == "ster" else cirkel(x, y, 4)
            d.verf(vorm, hex_(kl)), d.verf(cirkel(x - 1, y - 1, 1.4), (255, 255, 250))
        return d.omlijn((28, 14, 44)).beeld()
    r = np.random.default_rng(len(soort))
    kl = {"glitter": ("ffd23a", "fff2a0"), "vonken": ("ff5a1a", "ffc23a"), "bloesem": ("ff9ad0", "ffd8ee"), "krans": ("ffd75a", "c88aff"), "sneeuw": ("ffffff", "cfe8ff"), "vliegjes": ("b8ff4a", "fff07a")}[soort]
    for i in range(13):
        h = i * math.tau / 13
        x, y = (16 + 11.5 * math.cos(h), 16 + 11.5 * math.sin(h)) if soort == "krans" else (r.uniform(4, 28), 4 + 24 * i / 12)
        m = r.uniform(1.8, 4)
        d.verf(cirkel(x, y, m * .7) if soort in ("sneeuw", "vliegjes") else ster(x, y, m, m * .35, 4), hex_(kl[i % 2]))
    return d.omlijn((28, 14, 44)).beeld()


def alle(plaatjes):
    """Per versiering een plaatje van 32 bij 32. plaatjes = naam van het plaatje -> beeld."""
    import feniksmodel as F
    import versiering
    import wapens
    from versierding import Ding
    from versiervlag import kaars
    tex = {f"wt:item/{n}": np.asarray((b[0] if isinstance(b, list) else b).convert("RGBA"), float) for n, b in plaatjes.items()}
    veren = {"feniks": F.huid(), "feniks_pen": F.veer(16, 64, "8a1008", "e84010", "ffd040"), "feniks_dek": F.veer(16, 32, "a81a0a", "f06014", "ffb838"), "feniks_pluim": F.veer(16, 96, "c02408", "ff8418", "ffe060", True)}
    tex, uit = tex | {f"wt:item/{n}": np.asarray(b.convert("RGBA"), float) for n, b in veren.items()}, {}
    for v in versiering.LIJST:
        id_ = v["id"]
        if id_ in wapens.SOORTEN:
            doek = Image.new("RGBA", (256, 256))
            doek.paste(wapens.doek(id_), (64, 0))
            uit[id_] = doek.resize((32, 32), Image.LANCZOS)
        elif id_ == "kaarsen":
            b = Beeld(zaad=3, dicht=26)
            for x, y, lang in ((-.34, .05, .8), (0, .35, .9), (.34, -.1, .75)):
                kaars(b, x, y, 0, lang, .11)
            uit[id_] = teken([Ding("kaars", b, (0, 0, 0))], tex, (0, 0))
        elif id_ == "feniks":
            uit[id_] = teken([], tex, (25, 20))
        elif id_ in KIJK:
            begin, *kijk = KIJK[id_]
            uit[id_] = teken([d for d in versiering.dingen(id_) if d.naam.startswith(begin) and (id_ != "krijsplant" or d.plek[0] < 0)], tex, kijk)
        else:
            uit[id_] = los_lampje(id_)
    return uit
