"""Eigen plaatjes voor de versieringen: vlammen, bladeren, wapens op vaandels, schilderijen en wijzerplaten."""
import math

import numpy as np
from PIL import Image, ImageDraw

import versierschilder
import versiervlok
import wapens
from stoffen import kl, ruis, verloop


def vlam(beelden=8, *k, breed=32, hoog=48):
    """Vlam die omhoog lekt; de kleuren gaan van rand naar hart."""
    yy, xx = np.mgrid[0:hoog, 0:breed] + .5
    uit, r = [], ruis(7, 10, 3)
    for f in range(beelden):
        t = 1 - yy / hoog                    # 0 onder, 1 boven
        rij = ((yy * 1.2 + f * 64 / beelden) % 64).astype(int)
        golf = (r[rij, (xx * 64 / breed % 64).astype(int)] - .5) * (4 + 16 * t) * breed / 32 * (.5 if breed < 20 else 1)
        u = np.abs(xx + golf - breed / 2) / (breed / 2)
        vorm = np.clip(1.15 - t ** 1.6 * 1.05 - u * (1.05 + .5 * t), 0, 1)
        kleur = verloop(np.clip(vorm * 2.1, 0, 1), *k)
        uit.append(Image.fromarray(np.dstack([kleur, np.clip(vorm * 900, 0, 255)]).astype("uint8"), "RGBA"))
    return uit


def blad(*k, breed=32, hoog=48, kartel=.12):
    """Een los blad met nerven; de steel zit onder."""
    yy, xx = np.mgrid[0:hoog, 0:breed] + .5
    t, u = 1 - yy / hoog, np.abs(xx - breed / 2) / (breed / 2)
    wijd = np.sin(np.clip(t, 0, 1) ** .8 * math.pi) ** .75 * (1 - kartel * (np.sin(t * 46) > .2))
    vol = (u < wijd) | (u < .1) & (t < .2)
    nerf = (np.abs(xx - breed / 2) < .8) | (np.abs(((t * 9 + u * 1.2) % 1) - .5) < .07) & (u > .08)
    kleur = verloop(.25 + .5 * t + .25 * (1 - u), *k) * np.where(nerf, .72, 1)[..., None]
    return Image.fromarray(np.dstack([np.clip(kleur, 0, 255), vol * 255.0]).astype("uint8"), "RGBA")


def wilg(breed=32, hoog=64):
    """Een gordijntje van smalle wilgenblaadjes."""
    r, a = np.random.default_rng(3), np.zeros((hoog, breed, 4))
    yy, xx = np.mgrid[0:hoog, 0:breed] + .5
    for i in range(70):
        x, y, h, s = r.uniform(3, breed - 3), r.uniform(4, hoog - 4), r.uniform(-.6, .6), r.uniform(4, 8)
        dx, dy = xx - x, yy - y
        p, q = dy * math.cos(h) + dx * math.sin(h), dx * math.cos(h) - dy * math.sin(h)
        m = np.abs(q) < 1.5 * np.clip(1 - (p / s) ** 2, 0, 1)
        a[m] = (*(verloop(np.array([[r.random()]]), "2c4a18", "4e7428", "86a03a", "c2b24a")[0, 0]), 255)
    return Image.fromarray(a.astype("uint8"), "RGBA")


def klimop(n=64):
    """Een tros klimopbladeren, donker onderop en licht bovenop."""
    r, a = np.random.default_rng(8), np.zeros((n, n, 4))
    yy, xx = np.mgrid[0:n, 0:n] + .5
    for i in range(17):
        cx, cy, s, d = r.uniform(12, n - 12), r.uniform(12, n - 12), r.uniform(9, 13), r.uniform(-1, 1)
        x, y = (xx - cx) / s, (cy - yy) / s
        x, y = x * math.cos(d) - y * math.sin(d), x * math.sin(d) + y * math.cos(d)
        q, h = np.hypot(x, y), np.arctan2(x, y)
        rand = .5 + .5 * np.maximum.reduce([np.exp(-((np.angle(np.exp(1j * (h - m)))) / b) ** 2) * k for m, b, k in ((0, .36, 1), (1.15, .36, .82), (-1.15, .36, .82), (2.2, .4, .45), (-2.2, .4, .45))])
        vol = q < rand
        kleur = verloop(np.clip(.15 + .5 * i / 17 + .3 * (1 - q) + .1 * y, 0, 1), "0e2a0c", "1e5219", "357d28", "5aa23c", "8cc860")
        nerf = np.minimum.reduce([np.abs(np.sin(h - m)) * q + 9 * (np.cos(h - m) < 0) for m in (0, 1.15, -1.15)]) < .05
        kleur[nerf] = kleur[nerf] * .55 + kl("c4e6a0") * .45
        kleur[(q > rand - .12)] *= .72
        a[vol] = np.dstack([kleur, np.full((n, n), 255.0)])[vol]
    return Image.fromarray(a.astype("uint8"), "RGBA")


def bladzij(n=48, zaad=1, helder=False):
    """Een bladzijde vol krabbels met een toverteken."""
    r = np.random.default_rng(zaad)
    im = Image.fromarray(verloop(np.tile(ruis(95, 14, 3), (1, 1))[:n, :n] * .6 + .35, "b89a66", "e6d2a4", "fbf0d2").astype("uint8")).resize((n * 4, n * 4), Image.BICUBIC).convert("RGBA")
    d, kleur = ImageDraw.Draw(im), "#4a2c14"
    for y in range(5, n - 4, 4):
        x = 5
        while x < n - 7:
            w = r.uniform(2, 7)
            if not (y > 14 and y < 34 and x + w > 12 and x < n - 12):
                d.line([(x * 4, y * 4 + r.uniform(-2, 2)), (min(x + w, n - 5) * 4, y * 4 + r.uniform(-2, 2))], fill=kleur, width=5)
            x += w + 1.6
    c, s = n * 2, 34
    k = ("#7a1ac0", "#b0301a", "#1a5ac0")[zaad % 3]
    d.ellipse((c - s, c - s, c + s, c + s), outline=k, width=5)
    p = [(c + s * math.sin(i * 6 * math.pi / 7), c - s * math.cos(i * 6 * math.pi / 7)) for i in range(8)]
    d.line(p, fill=k, width=4)
    return im.resize((n, n), Image.LANCZOS)


def bloem(n=32, k=("6a1a9a", "a84ae0", "d89aff", "fbe8ff")):
    """Paarse toverbloem met een gouden hart."""
    yy, xx = np.mgrid[0:n, 0:n] + .5
    x, y = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2)
    r, h = np.hypot(x, y), np.arctan2(x, y)
    rand = .45 + .5 * np.abs(np.cos(h * 2.5)) ** .6
    a = verloop(np.clip(1.05 - r - .25 * (np.abs(np.cos(h * 2.5)) < .25), 0, 1), *k)
    a[r < .2] = verloop(np.clip(1 - r * 4, 0, 1), "b0640a", "ffc83a", "fff6b8")[r < .2]
    return Image.fromarray(np.dstack([a, (r < rand) * 255.0]).astype("uint8"), "RGBA")


def letters(tekst, breed, hoog, kleur, achter=(0, 0, 0, 0), dik=3, rand=None):
    """Zelfgeschilderde letters, met opzet een beetje scheef."""
    from PIL import ImageFont
    im = Image.new("RGBA", (breed * 4, hoog * 4), achter)
    regels = tekst.split("\n")
    f = ImageFont.load_default(size=int(hoog * 4 / len(regels) * .8))
    for i, regel in enumerate(regels):
        ImageDraw.Draw(im).text((breed * 2, hoog * 4 * (i + .5) / len(regels)), regel, font=f, fill=kleur, anchor="mm", stroke_width=dik, stroke_fill=rand or kleur)
    return im.resize((breed, hoog), Image.LANCZOS)


def poollicht(breed=128, hoog=64):
    """Een gordijn van licht: onder groen en scherp, naar boven paars en weg."""
    yy, xx = np.mgrid[0:hoog, 0:breed] + .5
    u, t = xx / breed * 2 * math.pi, 1 - yy / hoog
    rand = .1 + .07 * np.sin(u * 2) + .04 * np.sin(u * 5 + 1)
    streep = .62 + .2 * np.sin(u * 9 + 2 * np.sin(u * 2)) + .18 * np.sin(u * 23 + np.sin(u * 3))
    a = np.clip((t - rand) * 14, 0, 1) * np.clip(1.02 - (t - rand) * 1.05, 0, 1) ** 1.5 * streep
    kleur = verloop(np.clip((t - rand) * 1.35, 0, 1), "d8ffe0", "4affa0", "2ad0b0", "5a6af0", "b04af0", "e05ad0")
    return Image.fromarray(np.dstack([kleur, np.clip(a * 235, 0, 255)]).astype("uint8"), "RGBA")


def bliksem(breed=32, hoog=96):
    """Een zigzag van wit licht met een blauwe gloed."""
    r, a = np.random.default_rng(5), np.zeros((hoog, breed, 4))
    yy, xx = np.mgrid[0:hoog, 0:breed] + .5

    def straal(x, y, tot, dik):
        while y < tot:
            x2, y2 = np.clip(x + r.uniform(-7, 7), 5, breed - 5), y + r.uniform(5, 11)
            s = np.clip(((xx - x) * (x2 - x) + (yy - y) * (y2 - y)) / ((x2 - x) ** 2 + (y2 - y) ** 2), 0, 1)
            d = np.hypot(xx - x - s * (x2 - x), yy - y - s * (y2 - y))
            for g, k in ((dik * 2.6, "3a6aff"), (dik * 1.6, "9ac8ff"), (dik, "ffffff")):
                m = (d < g) & (a[..., 3] <= (0 if g > dik * 2 else 255))
                a[m] = (*kl(k), 255)
            if dik > .8 and r.random() < .3:
                straal(x2, y2, y2 + 18, .5)
            x, y = x2, y2
    straal(breed / 2, 0, hoog, 1.1)
    return Image.fromarray(a.astype("uint8"), "RGBA")


def pak(js, png, gevallen):
    """Zet alle modellen en plaatjes van de versieringen in het texture pack."""
    import stoffen
    import versiering
    png("assets/wt/textures/item/stoffen.png", stoffen.plaatje())
    for naam, beeld in alle().items():
        pad = f"assets/wt/textures/item/{naam}.png"
        png(pad, beeld)
        if isinstance(beeld, list):
            maat = {"width": beeld[0].width, "height": beeld[0].height}
            if naam.startswith("v_schilder"):    # elk schilderij begint ergens anders in het rijtje
                k = 3 * sorted(versierschilder.SCHILDERS).index(naam[11:])
                js(pad + ".mcmeta", {"animation": {**maat, "frames": [{"index": i, "time": n} for i, n in versierschilder.LOOP[k:] + versierschilder.LOOP[:k]]}})
            else:
                js(pad + ".mcmeta", {"animation": {**maat, "frametime": 1 if len(beeld) == versiervlok.BEELDEN and naam != "v_vliegjes" else 2}})
    for d in versiering.modellen().values():
        js(f"assets/wt/models/item/v_{d.naam}.json", d.beeld.json())
        gevallen.setdefault("air", []).append((f"wt_v_{d.naam}", {"type": "minecraft:model", "model": f"wt:item/v_{d.naam}"}))
    import versiericoon
    import versierwinkel
    for id_, beeld in versiericoon.alle({"stoffen": stoffen.plaatje(), **alle()}).items():
        png(f"assets/minecraft/textures/item/{versierwinkel.PLAAT[id_]}.png", beeld)
    for blok in versiering.losse():
        if ("wt_kaal", {"type": "minecraft:empty"}) not in gevallen.setdefault(blok, []):
            gevallen[blok].append(("wt_kaal", {"type": "minecraft:empty"}))


def alle():
    """naam -> plaatje, of een rij beelden voor een bewegend plaatje."""
    return {"v_vuur": vlam(8, "a01c04", "e8480a", "ff9a1e", "ffe27a", "fffbe0"), "v_blad": blad("1c4416", "2f6e22", "56a034", "8cc850"), "v_wilg": wilg(), "v_poollicht": poollicht(), "v_bliksem": bliksem(), "v_klimop": klimop(), "v_bloem": bloem(), **{f"v_bladzij{i}": bladzij(zaad=i) for i in range(3)}, **versierschilder.alle(), **versiervlok.plaatjes(), "v_bord": letters("NIET\nAANRAKEN!", 128, 64, "#7a1210"), "v_kaarsvlam": vlam(8, "d83a06", "ff8a1a", "ffc23a", "ffe98a", "fffbe0", breed=16, hoog=32), "v_blauwvuur": vlam(8, "1420a0", "1f5cf0", "3fc4ff", "b8f6ff", "ffffff"), **{f"v_{n}": wapens.doek(n) for n in wapens.SOORTEN},
            "v_hap": letters("HAP", 64, 32, "#f4e4b0")}
