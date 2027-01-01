"""De Nachtzwaluw: de eigen bezem van Wizard Tower, met een gevorkte staart van veren.

Zonder texture pack is hij van kleine Minecraft-blokken gemaakt. Met het texture pack verdwijnen die blokken en
verschijnt het echte model op de drager: een voorwerp dat zonder pack onzichtbaar is.
"""
import math

import numpy as np
from PIL import Image

MERK = "wt_bezem"
HOOGTE = -.24                                # de steel ligt zo ver onder de ruiter
merk = f'"minecraft:custom_model_data":{{strings:["{MERK}"]}}'
DRAGER = f'item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"minecraft:air",{merk}}}}}'
BLOKKEN = ("stripped_dark_oak_log", "gold_block", "amethyst_block", "hay_block", "purple_wool")


def staaf(blok, x, y, z, dik, lang, op=0, zij=0, breed=None):
    """Blok als staafje: midden, dikte en lengte in blokken, `op` en `zij` in graden. De lengte loopt naar voren."""
    a, b = math.radians(90 - op) / 2, math.radians(zij) / 2
    qx, qy = (math.sin(a), 0, 0, math.cos(a)), (0, math.sin(b), 0, math.cos(b))
    q = (qy[3] * qx[0], qy[1] * qx[3], -qy[1] * qx[0], qy[3] * qx[3])                  # eerst kantelen, dan draaien
    f = lambda rij: ",".join(f"{v:.4f}f" for v in rij)
    return (f'{{id:"minecraft:item_display",Tags:["wt.bz"],teleport_duration:2,brightness:{{sky:15,block:13}},item:{{id:"minecraft:{blok}",count:1,components:{{{merk}}}}},'
            f"transformation:{{translation:[{f((x, y + HOOGTE, z))}],scale:[{f((breed or dik, lang, dik))}],left_rotation:[{f(q)}],right_rotation:[0f,0f,0f,1f]}}}}")


def gewoon():
    """De bezem zonder texture pack."""
    r = [staaf("stripped_dark_oak_log", 0, 0, -.15, .11, 1.5), staaf("stripped_dark_oak_log", 0, .09, .86, .1, .62, op=16),
         staaf("amethyst_block", 0, .2, 1.2, .15, .2, op=16), staaf("purple_wool", 0, .07, -.1, .07, .55, breed=.24),
         staaf("gold_block", 0, 0, -.82, .17, .1), staaf("gold_block", 0, 0, -1.02, .2, .07)]
    for k in (-1, 1):                        # gevorkte staart
        r += [staaf("hay_block", k * .1, 0, -1.34, .11, .68, zij=k * 9), staaf("hay_block", k * .22, .01, -1.5, .07, .86, zij=k * 17)]
    return r + [staaf("hay_block", 0, 0, -1.24, .12, .44)]


# ---- texture pack -----------------------------------------------------------------------------------------------------
VAK = {"hout": 0, "goud": 1, "veer": 2, "veer2": 3, "kristal": 4, "zadel": 5, "maan": 6, "top": 7}     # vakken van 16x16 in een plaatje van 64x32


def plaat():
    yy, xx = np.mgrid[0:16, 0:16]
    rng = np.random.default_rng(7)
    a = np.zeros((32, 64, 3))

    def vak(naam, beeld):
        n = VAK[naam]
        a[n // 4 * 16:n // 4 * 16 + 16, n % 4 * 16:n % 4 * 16 + 16] = np.clip(beeld, 0, 255)
    kl = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    meng = lambda p, q, t: kl(p) + (kl(q) - kl(p)) * np.clip(t, 0, 1)[..., None]
    nerf = np.repeat(rng.random((1, 16)), 16, 0) * .7 + rng.random((16, 16)) * .3
    hout = meng("1f2450", "3b4690", nerf)
    hout[(xx == 7) | (xx == 8)] = kl("7fe3e0")                          # ingelegde lichte lijn
    hout[((xx == 7) | (xx == 8)) & (yy % 8 == 3)] = kl("e8fffb")
    vak("hout", hout)
    vak("top", meng("1f2450", "4a58a8", 1 - np.hypot(xx - 7.5, yy - 7.5) / 9))
    vak("goud", meng("b8862b", "ffe08a", (np.sin(xx * .9) + 1) / 2 * .8 + (yy < 3) * .3))
    for naam, p, q in (("veer", "4b2a8c", "38c6c0"), ("veer2", "7a3fc4", "ff9ad5")):
        v = meng(p, q, (yy / 15) ** 1.6)
        v *= (.82 + .18 * ((xx + yy) % 4 < 2))[..., None]               # baarden van de veer
        v[(xx == 7) | (xx == 8)] = kl("efe6ff")                         # schacht
        v[yy == 15] = kl("fff3c4")
        vak(naam, v)
    vak("kristal", meng("3fd8e8", "f2ffff", ((xx + yy) % 9 < 3) * .8 + rng.random((16, 16)) * .2))
    z = meng("5a1f7a", "8a3cb0", rng.random((16, 16)) * .6 + .2)
    z[(xx < 2) | (xx > 13) | (yy < 2) | (yy > 13)] = kl("f0c050")
    z[(np.abs(xx - 7.5) + np.abs(yy - 7.5)) < 2.6] = kl("ffe08a")
    vak("zadel", z)
    vak("maan", meng("cfd6ff", "ffffff", rng.random((16, 16))))
    return Image.fromarray(a.astype("uint8"), "RGB").convert("RGBA")


def model():
    """Het model in zestienden van een blok; midden (8, 8, 8), de punt wijst naar -z."""
    delen = []

    def balk(vak, x, y, z, b, h, lang, op=0, zij=0, kop=None):
        def uv(v):
            u, w = VAK[v] % 4 * 4, VAK[v] // 4 * 8
            return [u, w, u + 4, w + 8]
        lengte = {"texture": "#0", "uv": uv(vak)}
        eind = {"texture": "#0", "uv": uv(kop or vak)}
        draai = {"rotation": {"origin": [8 + x, 8 + y, 8 + z], "x": op, "y": zij, "z": 0}} if op or zij else {}
        delen.append({"from": [round(8 + x - b / 2, 3), round(8 + y - h / 2, 3), round(8 + z - lang / 2, 3)], "to": [round(8 + x + b / 2, 3), round(8 + y + h / 2, 3), round(8 + z + lang / 2, 3)], **draai,
                      "faces": {"up": lengte, "down": lengte, "north": eind, "south": eind, "east": {**lengte, "rotation": 90}, "west": {**lengte, "rotation": 90}}})
    # steel: een zachte S-bocht, naar voren dunner
    punten = [(z, .9 * math.sin((9 - z) / 25 * math.pi * 1.25) + max(0, -z - 2) ** 1.7 * .035) for z in np.linspace(11, -18, 11)]
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(punten, punten[1:])):
        d = 1.75 - i * .055
        balk("hout", 0, (y0 + y1) / 2, (z0 + z1) / 2, d, d, math.hypot(z1 - z0, y1 - y0) + .25, op=math.degrees(math.atan2(y1 - y0, z0 - z1)), kop="top")
    hoog = lambda z: float(np.interp(-z, [-p[0] for p in punten], [p[1] for p in punten]))
    # zadel
    balk("zadel", 0, hoog(1) + 1.1, 1, 3.6, .9, 7.5)
    balk("zadel", 0, hoog(4.6) + 1.7, 4.9, 3.2, 1.1, 1.6, op=-18)
    # maansikkel met kristal voorop
    yt = hoog(-18)
    for hoek in range(-120, 121, 24):
        r = math.radians(hoek)
        balk("maan", 0, yt + .2 - 2.5 * math.cos(r), -20.4 + 2.5 * math.sin(r) * .9, 1.5 - abs(hoek) * .0075, .75, 1.25, op=-hoek)
    balk("kristal", 0, yt + .5, -20.4, 1.7, 1.7, 1.7, op=45, zij=45)
    # gouden banden
    for z, d in ((9.2, 2.5), (10.9, 3), (12.3, 2.5)):
        balk("goud", 0, hoog(min(z, 11)), z, d, d, .8)
    # staart: twee waaiers van veren, met een inkeping in het midden
    y0 = hoog(11)
    for k in (-1, 1):
        for i in range(6):
            zij, lang = 4 + i * 5.2, 6.9 + i * 1.2
            r = math.radians(zij)
            balk("veer" if i % 2 else "veer2", k * (.35 + i * .12 + math.sin(r) * lang / 2), y0 + .25 - .1 * i + (i % 2) * .22, 11.8 + math.cos(r) * lang / 2, 2 - i * .07, .3, lang, zij=k * zij, op=(i % 3 - 1) * 2.5)
        for i in range(3):                   # kleine dekveren
            zij = 8 + i * 9
            r = math.radians(zij)
            balk("veer", k * (.5 + math.sin(r) * 2.4), y0 + .95 - i * .25, 11.6 + math.cos(r) * 2.4, 1.5, .28, 4.8, zij=k * zij, op=5)
    assert all(-16 <= v <= 32 for d in delen for k in ("from", "to") for v in d[k]), "buiten de grens van Minecraft"
    return {"textures": {"0": "wt:item/bezem", "particle": "wt:item/bezem"}, "elements": delen}


def pak(js, png, gewone):
    png("assets/wt/textures/item/bezem.png", plaat())
    js("assets/wt/models/item/bezem.json", model())
    for naam in ("air", *BLOKKEN):
        beeld = {"type": "minecraft:model", "model": "wt:item/bezem"} if naam == "air" else {"type": "minecraft:empty"}
        js(f"assets/minecraft/items/{naam}.json", {**gewone[naam], "model": {
            "type": "minecraft:select", "property": "minecraft:custom_model_data", "cases": [{"when": MERK, "model": beeld}], "fallback": gewone[naam]["model"]}})
