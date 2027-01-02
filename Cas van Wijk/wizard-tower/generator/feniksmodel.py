"""De feniks: een vuurvogel met echte veren, een gebogen hals en vleugels in twee delen die slaan als bij een grote roofvogel.

Hij vliegt mee als familiar, komt uit de toverstok (de straal Feniks) en stijgt op bij een treffer. Maten in blokken; hij kijkt
naar +z en links is +x. Zonder texture pack is hij van blokjes, op hetzelfde geraamte.
"""
import math

import numpy as np
from PIL import Image

from draakmodel import EEN, X, Y, Z, draai, maal, plus, q_as
from pak import num
from straalvormen import FEL, kaal, mooi

SCHOUDER, POLS = (.13, .14, .12), .62        # waar de vleugel vastzit, en hoe lang het eerste stuk is
# vier standen van een vleugelslag: hoek van de bovenarm en van de hand, in graden omhoog
SLAG = [(38, 14), (4, 34), (-30, -6), (-4, -40)]


def stand(groep, fase):
    """Plek en draaiing van een onderdeel in deze stand van de vleugelslag."""
    arm, hand = SLAG[fase % 4]
    if groep == "lijf":
        return (0, (.0, .035, .05, .02)[fase % 4], 0), EEN
    if groep == "staart":
        return (0, (.0, .035, .05, .02)[fase % 4], -.42), q_as(X, (-5, 0, 6, 1)[fase % 4])
    k = 1 if groep[-1] == "l" else -1
    plek, q = (k * SCHOUDER[0], SCHOUDER[1] + (.0, .035, .05, .02)[fase % 4], SCHOUDER[2]), q_as(Z, k * arm)
    if groep.startswith("arm"):
        return plek, q
    return plus(plek, draai(q, (k * POLS, 0, 0))), q_as(Z, k * (arm + hand))


def _los():
    """De blokjes voor wie geen texture pack heeft: (groep, blok, midden, maat, draaiing)."""
    r = [("lijf", "orange_concrete", (0, 0, 0), (.3, .3, .62), q_as(X, -8)), ("lijf", "red_concrete", (0, .1, -.06), (.24, .2, .6), q_as(X, -8)), ("lijf", "yellow_concrete", (0, -.06, .2), (.24, .24, .24), q_as(X, -20)),
         ("lijf", "orange_concrete", (0, .2, .34), (.15, .3, .15), q_as(X, 24)), ("lijf", "red_concrete", (0, .38, .44), (.19, .18, .22), EEN), ("lijf", "gold_block", (0, .35, .6), (.07, .07, .14), q_as(X, 14)),
         ("lijf", "black_concrete", (.096, .41, .48), (.01, .05, .05), EEN), ("lijf", "black_concrete", (-.096, .41, .48), (.01, .05, .05), EEN)]
    r += [("lijf", "shroomlight", (0, .52 + .03 * i, .36 - .08 * i), (.035, .2, .06), q_as(X, -35 - 12 * i)) for i in range(3)]
    for k, n in ((1, "l"), (-1, "r")):
        r += [(f"arm{n}", "red_concrete", (k * .31, .02, .03), (.64, .07, .2), EEN), (f"arm{n}", "orange_concrete", (k * .33, 0, -.2), (.6, .03, .36), EEN),
              (f"hand{n}", "red_concrete", (k * .24, .01, .03), (.5, .05, .14), q_as(Y, k * 8)), (f"hand{n}", "orange_concrete", (k * .34, 0, -.16), (.66, .03, .32), q_as(Y, k * 14)), (f"hand{n}", "yellow_concrete", (k * .55, -.01, -.3), (.6, .025, .2), q_as(Y, k * 26))]
    r += [("staart", b, (x, 0, -lang / 2), (.1, .03, lang), q_as(Y, h)) for b, x, lang, h in (("red_concrete", 0, 1.1, 0), ("orange_concrete", .1, .95, -9), ("orange_concrete", -.1, .95, 9), ("yellow_concrete", .2, .75, -18), ("yellow_concrete", -.2, .75, 18))]
    return r


DELEN = [(g, mooi("feniks_" + g), (0, 0, 0), (1, 1, 1), EEN) for g in ("lijf", "staart", "arml", "armr", "handl", "handr")] + [(g, kaal(b), m, s, q) for g, b, m, s, q in _los()]


def zet(deel, fase, schaal, verschuif=(0, 0, 0)):
    groep, _, midden, maat, eigen = deel
    plek, q = stand(groep, fase)
    t = plus(tuple(v * schaal for v in plus(plek, draai(q, midden))), verschuif)
    f = lambda v, c=3: ",".join(f"{num(round(w, c))}f" for w in v)
    return f"transformation:{{translation:[{f(t)}],scale:[{f(v * schaal for v in maat)}],left_rotation:[{f(maal(q, eigen), 4)}],right_rotation:[0f,0f,0f,1f]}}"


def delen(schaal, tags, duur=1, verschuif=(0, 0, 0), zicht="1f"):
    """Alle onderdelen als passagiers; deel n krijgt het merkje wt.v<n>, zodat de vleugelslag hem kan vinden."""
    return [f'{{id:"minecraft:item_display",Tags:[{tags},"wt.v{n}"],teleport_duration:{duur},{FEL},view_range:{zicht},{d[1]},{zet(d, 0, schaal, verschuif)}}}' for n, d in enumerate(DELEN)]


def slag(fase, schaal, duur, verschuif=(0, 0, 0)):
    """Regels die alle passagiers naar de volgende stand laten glijden."""
    return [f"execute on passengers if entity @s[tag=wt.v{n}] run data merge entity @s {{start_interpolation:0,interpolation_duration:{duur},{zet(d, fase, schaal, verschuif)}}}" for n, d in enumerate(DELEN)
            if not (d[0] == "lijf" and n > 5)]          # de blokjes van het lijf hoeven niet mee te deinen


# ── Texture pack ─────────────────────────────────────────────
kl = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def verloop(t, *kleuren):
    """Kleurverloop langs t (0..1) over een rij kleuren."""
    t = np.clip(t, 0, 1) * (len(kleuren) - 1)
    k = np.array([kl(c) for c in kleuren] + [kl(kleuren[-1])])
    i = np.minimum(t.astype(int), len(kleuren) - 1)
    return k[i] + (k[i + 1] - k[i]) * (t - i)[..., None]


def huid():
    """Vakken van 16x16: rug, borst, goud (snavel en klauwen), oog, kop, dekveertjes."""
    yy, xx = np.mgrid[0:16, 0:16]
    a = np.zeros((32, 64, 4))
    a[..., 3] = 255

    def vak(n, beeld):
        a[n // 4 * 16:n // 4 * 16 + 16, n % 4 * 16:n % 4 * 16 + 16, :3] = np.clip(beeld, 0, 255)
    # veertjes als dakpannen: donker aan de wortel, licht aan de punt
    rij = yy // 4
    u = ((xx + (rij % 2) * 2) % 4 - 1.5) / 2
    punt = ((yy % 4) / 3 - .35 * u * u * 2)
    vak(0, verloop(.1 + .75 * punt + .012 * yy, "7a0c0c", "c81e10", "f05a14"))
    vak(1, verloop(.15 + .8 * punt + .012 * yy, "d8480c", "ff9a1c", "ffe070"))
    vak(2, verloop((np.sin(xx * .8) + 1) / 2 * .6 + yy / 40, "b0761a", "f0b030", "ffe89a"))
    oog = verloop(np.hypot(xx - 7.5, yy - 7.5) / 8, "100404", "100404", "ffd850", "ff8a10", "8a1408")
    oog[3:6, 4:7] = 255
    vak(3, oog)
    vak(4, verloop(.25 + .6 * punt + (15 - yy) * .01, "a01408", "e83a10", "ffa030"))
    vak(5, verloop(.1 + .9 * punt, "b02008", "ff6a14", "ffd050"))
    return Image.fromarray(a.astype("uint8"), "RGBA")


def veer(breed, hoog, wortel, midden, punt, oog=False, vlam=None):
    """Een veer van boven (wortel) naar onder (punt) met een schacht, schuine baardjes en een rafelige rand."""
    yy, xx = np.mgrid[0:hoog, 0:breed] + .5
    m, t = breed / 2, yy / hoog
    wijd = (breed * .46) * np.minimum(1, t * 7) ** .6 * np.clip((1.02 - t) / .16, 0, 1) ** .55
    if oog:                                  # lange sierveer: smal, met een vurig oog aan het eind
        wijd = breed * (.15 + .1 * np.sin(t * 26)) * np.minimum(1, t * 8) + breed * .42 * np.exp(-((t - .87) / .085) ** 2)
    rafel = ((yy + np.abs(xx - m) * 1.1).astype(int) % 5 == 0) * 1.1
    vol = (np.abs(xx - m) <= wijd - rafel) | (np.abs(xx - m) < .6) & (wijd > .8)
    kleur = verloop(t ** 1.15, wortel, midden, midden, punt) * (.86 + .2 * (((yy - np.abs(xx - m) * 1.1) % 3) < 1.5))[..., None]
    kleur[np.abs(xx - m) < .6] = kl("ffe6b0")
    if oog:
        r = np.hypot((xx - m) * 1.5, (yy - hoog * .87) * .8)
        for g, c in ((breed * .34, "ffe060"), (breed * .23, "ff5a10"), (breed * .12, "6a0c30"), (breed * .06, "fff8d0")):
            kleur[r < g] = kl(c)
    beelden = []
    for f in range(6 if vlam else 1):
        a = np.dstack([np.clip(kleur, 0, 255), vol * 255.0])
        if vlam:                             # een gloed die over de veer naar de punt loopt, en vlammetjes aan de rand
            g = np.exp(-(((t - f / 6 + .5) % 1 - .5) / .12) ** 2)[..., None] * .55
            a[..., :3] = np.clip(a[..., :3] + (kl("fff4c0") - a[..., :3]) * g, 0, 255)
            rand = ~vol & (np.abs(xx - m) <= wijd + 1.6 + 1.4 * np.sin(yy * .9 + f * 2.1)) & (t > .25) & (t < .97)
            a[rand] = (*kl("ff8a20"), 130)
        beelden.append(a)
    return Image.fromarray(np.concatenate(beelden).astype("uint8"), "RGBA")


def element(midden, maat, vakken, rot=None, draaipunt=None):
    """Een doosje in vogelmaat (blokken) naar Minecraft-maat; het spel zet een voorwerp achterstevoren neer, dus x en z keren om."""
    om = lambda p: [8 - 16 * p[0], 8 + 16 * p[1], 8 - 16 * p[2]]
    c, h = om(midden), [v * 8 for v in maat]
    uv = lambda n: [n % 4 * 4, n // 4 * 8, n % 4 * 4 + 4, n // 4 * 8 + 8]
    v = vakken if isinstance(vakken, dict) else dict.fromkeys(("north", "south", "east", "west", "up", "down"), vakken)
    e = {"from": [round(c[i] - h[i], 3) for i in range(3)], "to": [round(c[i] + h[i], 3) for i in range(3)], "light_emission": 9, "faces": {k: {"uv": uv(n), "texture": "#0"} for k, n in v.items()}}
    if rot:
        x, y, z = rot
        e["rotation"] = {"origin": [round(q, 3) for q in om(draaipunt or midden)], "x": -x, "y": y, "z": -z}
    return e


def vlak(tex, wortel, breed, lang, yaw, op=0, rol=0):
    """Een platte veer: begint op `wortel` en wijst naar achteren (-z), gedraaid om y (yaw) en omhoog (op)."""
    c = [8 - 16 * wortel[0], 8 + 16 * wortel[1], 8 - 16 * wortel[2]]
    f = {"uv": [0, 0, 16, 16], "texture": tex}
    return {"from": [round(c[0] - 8 * breed, 3), round(c[1], 3), round(c[2], 3)], "to": [round(c[0] + 8 * breed, 3), round(c[1], 3), round(c[2] + 16 * lang, 3)], "light_emission": 11, "shade": False,
            "rotation": {"origin": [round(v, 3) for v in c], "x": -op, "y": yaw, "z": -rol}, "faces": {"up": f, "down": {**f, "uv": [0, 16, 16, 0]}}}


TEX = {"0": "wt:item/feniks", "particle": "wt:item/feniks", "pen": "wt:item/feniks_pen", "dek": "wt:item/feniks_dek", "pluim": "wt:item/feniks_pluim"}


def modellen():
    lijf = [element((0, 0, -.02), (.28, .27, .5), {"up": 0, "down": 1, "north": 1, "south": 0, "east": 0, "west": 0}, (-8, 0, 0)), element((0, -.045, .1), (.25, .25, .34), {"up": 0, "down": 1, "north": 1, "south": 1, "east": 1, "west": 1}, (-22, 0, 0)),
            element((0, .02, -.3), (.2, .18, .28), 0, (4, 0, 0)), element((0, .1, .26), (.18, .2, .2), {"up": 0, "down": 1, "north": 1, "south": 0, "east": 4, "west": 4}, (-40, 0, 0)),
            element((0, .23, .35), (.14, .2, .15), {"up": 0, "down": 1, "north": 1, "south": 0, "east": 4, "west": 4}, (-12, 0, 0)), element((0, .375, .41), (.165, .15, .2), 4), element((0, .35, .5), (.12, .1, .08), 4)]
    lijf += [element((0, .365, .57), (.07, .06, .12), 2, (6, 0, 0)), element((0, .335, .63), (.05, .07, .045), 2, (24, 0, 0)), element((0, .32, .56), (.055, .025, .09), 2)]
    lijf += [element((k * .084, .39, .455), (.006, .055, .055), 3) for k in (1, -1)]
    lijf += [element((k * .07, -.17, -.05), (.035, .12, .035), 2, (50, 0, 0)) for k in (1, -1)] + [element((k * .07 + d, -.22, -.13), (.016, .016, .09), 2, (20, d * 500, 0)) for k in (1, -1) for d in (-.02, .02)]
    lijf += [vlak("#pluim", (x, .44 - .008 * i, .4 - .025 * i), .07, .3 - .02 * i, yaw, 38 - 9 * i) for i, (x, yaw) in enumerate(((0, 0), (.02, 9), (-.02, -9), (.035, 17), (-.035, -17)))]      # kuif
    lijf += [vlak("#dek", (x, .12 - abs(x) * .3, .1 - .13 * i), .14, .24, x * 60, 5, x * 120) for i in range(3) for x in (-.07, 0, .07)]
    staart = [vlak("#pen", (x, 0 - abs(x) * .1, .06), .15, .52, yaw, 0, yaw) for x, yaw in ((.09, 26), (-.09, -26), (.06, 15), (-.06, -15), (0, 0))]
    staart += [vlak("#pluim", (x, .015 + .006 * i, .04), .2, lang, yaw, op) for i, (x, yaw, lang, op) in enumerate(((.07, 17, 1.05, -4), (-.07, -17, 1.05, -4), (.035, 8, 1.3, -1), (-.035, -8, 1.3, -1), (0, 0, 1.45, 3)))]
    uit = {"lijf": lijf, "staart": staart}
    for k, n in ((1, "l"), (-1, "r")):
        # een yaw met de klok mee draait de punt van een veer naar buiten
        arm = [element((k * .3, .02, .04), (.66, .07, .13), {"up": 0, "down": 1, "north": 5, "south": 0, "east": 0, "west": 0}), element((k * .1, .01, .0), (.22, .1, .2), 0)]
        arm += [vlak("#pen", (k * (.07 + .1 * i), 0 + .002 * i, 0), .15, .46 + .035 * i, k * (2 + 2.5 * i)) for i in range(7)]
        arm += [vlak("#dek", (k * (.08 + .115 * i), .045 + .002 * i, .06), .16, .26, k * 4) for i in range(6)] + [vlak("#dek", (k * (.08 + .115 * i), -.02 - .002 * i, .04), .16, .26, k * 4) for i in range(6)]
        hand = [element((k * .2, .02, .045), (.44, .055, .09), {"up": 0, "down": 1, "north": 5, "south": 0, "east": 0, "west": 0}, (0, k * 8, 0), (0, .02, .045))]
        hand += [vlak("#pen", (k * (.02 + .052 * i), .004 * i, .0 - .004 * i), .14, .66 + .052 * i - (.16 if i == 8 else 0), k * (12 + 8.4 * i), 0) for i in range(9)]
        hand += [vlak("#dek", (k * (.03 + .09 * i), .04 + .003 * i, .05), .15, .3, k * (10 + 11 * i)) for i in range(5)] + [vlak("#dek", (k * (.03 + .09 * i), -.02 - .003 * i, .04), .15, .28, k * (10 + 11 * i)) for i in range(5)]
        uit |= {f"arm{n}": arm, f"hand{n}": hand}
    for naam, e in uit.items():
        for q in e:
            assert all(-16 <= v <= 32 for h in ("from", "to") for v in q[h]), (naam, q)
    return uit


def pak(js, png, gevallen):
    png("assets/wt/textures/item/feniks.png", huid())
    png("assets/wt/textures/item/feniks_pen.png", veer(16, 64, "8a1008", "e84010", "ffd040"))
    png("assets/wt/textures/item/feniks_dek.png", veer(16, 32, "a81a0a", "f06014", "ffb838"))
    png("assets/wt/textures/item/feniks_pluim.png", veer(16, 96, "c02408", "ff8418", "ffe060", True, True))
    js("assets/wt/textures/item/feniks_pluim.png.mcmeta", {"animation": {"frametime": 2, "width": 16, "height": 96}})
    for naam, e in modellen().items():
        js(f"assets/wt/models/item/feniks_{naam}.json", {"textures": TEX, "elements": e})
        gevallen.setdefault("air", []).append((f"wt_feniks_{naam}", {"type": "minecraft:model", "model": f"wt:item/feniks_{naam}"}))
    for d in DELEN[6:]:
        blok = d[1].split('"minecraft:')[1].split('"')[0]
        if ("wt_kaal", {"type": "minecraft:empty"}) not in gevallen.setdefault(blok, []):
            gevallen[blok].append(("wt_kaal", {"type": "minecraft:empty"}))
