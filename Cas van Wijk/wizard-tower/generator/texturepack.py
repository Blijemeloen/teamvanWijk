"""Maakt het losse, niet verplichte texture pack. Gebruik: python3 generator/texturepack.py (eerst: pip install pillow numpy)

Het spel werkt ook zonder. Producten krijgen in het datapack een merkje (custom_model_data); dit pack hangt daar
een plaatje aan. Wie het pack niet heeft, ziet gewoon het Minecraft-voorwerp.
"""
import colorsys
import hashlib
import json
import math
import shutil
import zipfile

import numpy as np
from PIL import Image

import bezemmodel
import feniksmodel
import gewaadplaatjes
import hoedmodel
import icoon3d
import plaatjes_1_4 as p1
import plaatjes_5_8 as p5
import sfeerplaatjes
import stokmodel
import straalsprites
import versierplaatjes
import waarplaatjes
import waren
import wijzer
from doek import N, X, Y, Doek, cirkel, ellips, hex_, kromme, lijn, ster, strook, veelhoek
from eco import ETAGES, MAP, S

FORMAAT = [97, 1]
TEKENAARS = [p1.kristal, p1.drankje, p1.plant, p1.staf, p5.golem, p5.drakenei, p5.zandloper, p5.gevangen_ster]
GOUD, PAARS, CYAAN, NACHT = hex_("ffc93c"), hex_("b25cff"), hex_("5fe8ff"), hex_("241636")


def band(beeld):
    """Bovenkant van de lopende band; schuift acht beelden per blok, precies zo snel als de producten."""
    d = Doek()
    y = (Y + beeld * 4) % N                  # patroon loopt naar boven in het plaatje
    d.verf(np.ones((N, N), bool), hex_("2b1c44"))
    d.verf((y % 16 < 1) | (y % 16 > 15), hex_("1a1030"))
    d.verf((y % 16 >= 1) & (y % 16 < 2), hex_("443066"))
    for v, k in ((0, "8a4be0"), (1.6, "d79bff")):                      # lichtende pijlen
        r = (y + np.abs(X - 16) * -.8 + 8) % 16
        d.verf((np.abs(r - 6) < 2.4 - v) & (np.abs(X - 16) < 9 - v), hex_(k))
    for x in (1, 3, 28, 30):                                          # rails
        d.verf(np.abs(X - x - .5) < 1, hex_("6a4a9a" if x in (1, 30) else "140c24"))
    for x in (2, 29):
        d.verf((np.abs(X - x - .5) < 1) & (y % 8 < 2), hex_("5fe8ff"))
    return d.beeld()


def band_zij(beeld):
    d = Doek()
    d.verf(np.ones((N, N), bool), hex_("2b1c44"))
    d.verf((Y < 2) | (Y > 30), hex_("6a4a9a"))
    for x in range(4, 32, 8):
        aan = .5 + .5 * math.sin((beeld / 8 + x / 32) * 2 * math.pi)
        d.verf(ster(x, 24, 2.6, 1.2, 4), hex_("d79bff"), .35 + .65 * aan)
    return d.beeld()


def knop(beeld):
    """Gouden runenknop met een kloppende magische cirkel."""
    d, puls = Doek(), .5 + .5 * math.sin(beeld / 8 * 2 * math.pi)
    d.verf(np.ones((N, N), bool), hex_("7a4a10"))
    d.verf((X > 3) & (X < 29) & (Y > 3) & (Y < 29), hex_("d9962a"))
    d.verf((X > 4) & (X < 28) & (Y > 4) & (Y < 28), hex_("f2b93c"))
    d.verf(cirkel(16, 16, 11), hex_("8a5212"))
    d.verf(cirkel(16, 16, 10), hex_("3a1f5c"))
    d.verf(cirkel(16, 16, 9) & ~cirkel(16, 16, 8), GOUD)
    d.verf(ster(16, 16, 8, 3.4, 5), tuple(int(a + (b - a) * puls) for a, b in zip(hex_("e0a02a"), (255, 250, 200))))
    d.verf(cirkel(16, 16.3, 1.8), hex_("3a1f5c"))
    for h in range(4):                       # runen in de hoeken
        a = math.pi / 4 + h * math.pi / 2
        d.verf(ster(16 + 14.6 * math.cos(a), 16 + 14.6 * math.sin(a), 2.2, 1, 4), (255, 245, 190))
    return d.beeld()


def zweefsteen(beeld):
    """Draaikolk voor de Zweefsteen."""
    d = Doek()
    d.verf(np.ones((N, N), bool), hex_("2a1248"))
    r, h = np.hypot(X - 16, Y - 16), np.arctan2(Y - 16, X - 16)
    g = np.sin(3 * h + r * .62 - beeld / 8 * 2 * math.pi)
    for grens, k in ((-.3, "5a2a9a"), (.2, "8a4be0"), (.62, "c98cff"), (.9, "a8f4ff")):
        d.verf((g > grens) & (r < 13), hex_(k))
    d.verf((r < 14.2) & (r > 12.8), hex_("d79bff"))
    d.verf(cirkel(16, 16, 2.6), (255, 255, 255))
    d.verf((X < 3) | (X > 29) | (Y < 3) | (Y > 29), hex_("6a3ab0"))
    return d.beeld()


def lamp(beeld, aan, boven=False):
    """Niveaulampje: een lantaarn met een ster erin."""
    d, puls = Doek(), .5 + .5 * math.sin(beeld / 8 * 2 * math.pi)
    r = np.hypot(X - 16, Y - 16)
    if aan:
        d.verf(np.ones((N, N), bool), hex_("ffb52e"))
        for g, k in ((14, "ffc94a"), (11, "ffdc74"), (8 + puls, "fff0ae")):
            d.verf(r < g, hex_(k))
        d.verf(ster(16, 16, 9.5, 4.2, 5 if not boven else 4), (255, 255, 240))
    else:
        d.verf(np.ones((N, N), bool), hex_("2a1c40"), .42)
        d.verf(ster(16, 16, 9.5, 4.2, 5) & ~ster(16, 16, 7, 3, 5), hex_("8d78b8"), .85)
    lijst = (X < 3) | (X > 29) | (Y < 3) | (Y > 29)
    d.verf(lijst, hex_("8a5212" if aan else "3c2a5c"))
    d.verf(((X > 1) & (X < 2)) | ((Y > 1) & (Y < 2)), hex_("e0a02a" if aan else "5c4488"))
    for x in (2, 30):
        for y in (2, 30):
            d.verf(cirkel(x, y, 3), hex_("ffe08a" if aan else "6d55a0"))
    return d.beeld()


def hemel(soort):
    """Zon en maan als magische cirkels (zwart is onzichtbaar aan de hemel)."""
    g, k = 128, 2
    yy, xx = (np.mgrid[0:g, 0:g] + .5) / k
    r, h = np.hypot(xx - 32, yy - 32), np.arctan2(yy - 32, xx - 32)
    a = np.zeros((g, g, 3))
    kern, rand = ((1, .86, .45), (1, .5, .25)) if soort == "zon" else ((.86, .88, 1), (.62, .42, 1))
    def doe(m, kl, s=1.0):
        a[:] = np.maximum(a, (np.clip(m, 0, 1)[..., None] * np.array(kl) * s))
    doe(np.exp(-(np.maximum(0, r - 13) / 6) ** 2) * (r < 31), rand, .55)
    doe((r < 13).astype(float), kern)
    for s, e in ((17, 18), (24.5, 25.5), (27, 27.6)):
        doe(((r > s) & (r < e)).astype(float), kern, .9)
    for q in range(12):
        hh = q * math.pi / 6
        x, y = 32 + 21.2 * math.cos(hh), 32 + 21.2 * math.sin(hh)
        doe((np.abs(xx - x) + np.abs(yy - y) < (2.6 if q % 3 == 0 else 1.5)).astype(float), kern)
    if soort == "maan":
        sikkel = (r < 13) & (np.hypot(xx - 38, yy - 29) < 11.5)
        a[sikkel] = np.array((.3, .2, .5))
        for x, y, q in ((40, 28, 2.4), (36, 36, 1.5), (43, 35, 1.2)):
            a[(np.abs(xx - x) + np.abs(yy - y) < q)] = kern
    else:
        a[(r < 11) & (np.cos(8 * h) > .55) & (r > 7)] = np.array((1, .62, .2))
        a[r < 5] = np.array((1, 1, .9))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"), "RGB").convert("RGBA")


def icoon():
    im = Image.new("RGBA", (128, 128), (*NACHT, 255))
    im.alpha_composite(p1.kristal(5).beeld().resize((128, 128), Image.NEAREST))
    return im


def koopwaar(js, png, gevallen):
    """De plaatjes naast de namen in de winkelmenu's, de spreukboeken in de boekwinkel en het snoep."""
    alles = hoedmodel.hoeden()
    stokken = [m.json({}) for m in stokmodel.stokken()]
    kleuren = hoedmodel.plaatje()
    beelden = {"spreuk": [waarplaatjes.SPREUKEN[d["id"]][0]().beeld() for d in S["spreuken"]], "snoep": [waarplaatjes.SNOEP[d["id"]]().beeld() for d in S["snoep"]],
               "hoed": [icoon3d.teken(alles[d["id"]].json({}), kleuren, [("y", 205), ("x", 18)]) for d in S["hoeden"]], "stok": [icoon3d.teken(m, kleuren, [("y", 20), ("z", -45)]) for m in stokken],
               "bezem": [icoon3d.teken(bezemmodel.model(k), bezemmodel.plaat(k), [("y", -62), ("x", 26), ("z", 24)]) for k in range(1, len(S["bezems"]) + 1)],
               "gewaad": [gewaadplaatjes.icoon("chestplate", d["kleur"][0], q["motief"], q["kleur"]) for d, q in zip(S["gewaden"], gewaadplaatjes.SOORTEN)]}
    for soort, rij in beelden.items():
        for naam, beeld in zip(waren.PLAAT[soort], rij, strict=True):
            png(f"assets/minecraft/textures/item/{naam}.png", beeld)
    for i, d in enumerate(S["spreuken"], 1):
        png(f"assets/wt/textures/item/boek{i}.png", waarplaatjes.boek(d["id"]))
        js(f"assets/wt/models/item/boek{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"wt:item/boek{i}"}})
        gevallen.setdefault("book", []).append((f"wt_boek{i}", {"type": "minecraft:model", "model": f"wt:item/boek{i}"}))


def maak(doel):
    def js(pad, inhoud):
        p = doel / pad
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(inhoud, ensure_ascii=False, separators=(",", ":")), "utf-8")

    def png(pad, beelden, tijd=None):
        p = doel / pad
        p.parent.mkdir(parents=True, exist_ok=True)
        (strook(beelden) if isinstance(beelden, list) else beelden).save(p, optimize=True)
        if tijd:
            js(pad + ".mcmeta", {"animation": {"frametime": tijd}})
    js("pack.mcmeta", {"pack": {"min_format": FORMAAT, "max_format": FORMAAT, "description": S["teksten"]["texturepack"]}})
    png("pack.png", icoon())

    # producten: welk Minecraft-voorwerp krijgt bij welk merkje welk plaatje
    per = {}
    for f, (e, teken) in enumerate(zip(ETAGES, TEKENAARS), 1):
        for m, ma in enumerate(e["machines"]):
            naam = f"f{f}_m{m}"
            png(f"assets/wt/textures/item/{naam}.png", teken(m).beeld())
            per.setdefault(ma["item"].split("[")[0], []).append(naam)
    for naam, teken, voorwerp in (("ster", p5.vallende_ster, "nether_star"), ("regenboog", p5.regenboog, "end_crystal")):
        png(f"assets/wt/textures/item/{naam}.png", [teken(i).beeld() for i in range(8)], 3)
        per.setdefault(voorwerp, []).append(naam)
    gewoon = json.loads((MAP / "generator" / "minecraft_items.json").read_text("utf-8"))
    gevallen = {}                            # voorwerp -> [(merkje, model)]
    for voorwerp, namen in per.items():
        for n in namen:
            js(f"assets/wt/models/item/{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"wt:item/{n}"}})
            gevallen.setdefault(voorwerp, []).append((f"wt_{n}", {"type": "minecraft:model", "model": f"wt:item/{n}"}))
    bezemmodel.pak(js, png, gevallen)
    hoedmodel.pak(js, png, gevallen, S)
    gewaadplaatjes.pak(js, png, gevallen, S)
    koopwaar(js, png, gevallen)
    feniksmodel.pak(js, png, gevallen)
    straalsprites.pak(js, png, gevallen)
    versierplaatjes.pak(js, png, gevallen)
    sfeerplaatjes.pak(js, png)
    wijzer.pak(js, png)
    for voorwerp, rij in gevallen.items():
        js(f"assets/minecraft/items/{voorwerp}.json", {**gewoon[voorwerp], "model": {"type": "minecraft:select", "property": "minecraft:custom_model_data",
                                                                                     "cases": [{"when": merk, "model": model} for merk, model in rij], "fallback": gewoon[voorwerp]["model"]}})

    # blokken
    acht = range(8)
    png("assets/wt/textures/block/band.png", [band(i) for i in acht], 1)
    png("assets/wt/textures/block/band_zij.png", [band_zij(i) for i in acht], 3)
    vlak = lambda t, **x: {"uv": [0, 0, 16, 16], "texture": t, **x}
    js("assets/minecraft/models/block/magenta_glazed_terracotta.json", {
        "parent": "minecraft:block/cube", "textures": {"particle": "wt:block/band", "boven": "wt:block/band", "zij": "wt:block/band_zij"},
        "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {
            "up": vlak("#boven", cullface="up"), "down": vlak("#zij", cullface="down"), **{k: vlak("#zij", cullface=k) for k in ("north", "south", "east", "west")}}}]})
    for blok, teken, tijd in (("light_weighted_pressure_plate", knop, 3), ("warped_pressure_plate", zweefsteen, 2)):
        png(f"assets/wt/textures/block/{blok}.png", [teken(i) for i in acht], tijd)
        for stand, ouder in (("", "up"), ("_down", "down")):
            js(f"assets/minecraft/models/block/{blok}{stand}.json", {"parent": f"minecraft:block/pressure_plate_{ouder}", "textures": {"texture": f"wt:block/{blok}"}})
    for kant in ("side", "top"):
        png(f"assets/minecraft/textures/block/ochre_froglight_{kant}.png", [lamp(i, True, kant == "top") for i in acht], 4)
    png("assets/minecraft/textures/block/tinted_glass.png", lamp(0, False))
    png("assets/minecraft/textures/environment/celestial/sun.png", hemel("zon"))
    png("assets/minecraft/textures/environment/celestial/moon/full_moon.png", hemel("maan"))


def main():
    doel = MAP / "texturepack"
    if doel.exists():
        shutil.rmtree(doel)
    maak(doel)
    zip_ = MAP / "oplevering" / "Wizard_Tower_texturepack.zip"
    with zipfile.ZipFile(zip_, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(doel.rglob("*")):
            if f.is_file():                  # vaste datum: zelfde inhoud geeft dezelfde sha1
                info = zipfile.ZipInfo(str(f.relative_to(doel)), (2026, 1, 1, 0, 0, 0))
                z.writestr(info, f.read_bytes(), zipfile.ZIP_DEFLATED)
    print(f"{zip_.name}: {zip_.stat().st_size // 1024} KB, sha1 {hashlib.sha1(zip_.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
