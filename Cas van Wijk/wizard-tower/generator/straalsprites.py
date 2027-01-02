"""Alles van de stralen dat in het texture pack komt: bundels, koppen, glazen buisjes, de lichtflits en de wezens van licht."""
import math

import numpy as np
from PIL import Image

import straalplaatjes as P
from straalplaatjes import figuur, kl, meng, plat, rustig, straalmodel
from straalsoorten import VORM

FLITS = 64                                   # de flits is 64 bij 64, met drie lagen onder elkaar
BEELDEN = 8
KLEUREN = "white light_gray gray black brown red orange yellow lime green cyan light_blue blue purple magenta pink".split()
# gewone blokken die als vervanging dienen voor wie geen texture pack heeft, en met het pack verdwijnen
KAAL = [f"{c}_stained_glass" for c in KLEUREN] + [f"{c}_concrete" for c in KLEUREN] + ["nether_star", "shroomlight", "prismarine"]
MODEL = lambda naam, **x: {"type": "minecraft:model", "model": f"wt:item/{naam}", **x}


def flits(k):
    """Beeld k van de lichtflits. Laag 1 = gloed en stralen (eerste kleur), 2 = schokgolf en vonken (tweede kleur), 3 = witte kern."""
    n, t = FLITS, k / (BEELDEN - 1)
    y, x = np.mgrid[0:n, 0:n] + .5 - n / 2
    r, h = np.hypot(x, y), np.arctan2(y, x)
    rng = np.random.default_rng(3)
    open_ = 1 - (1 - t) ** 2.2               # springt snel open en dooft langzaam uit
    weg = np.clip(1.25 - t * 1.2, 0, 1)
    stralen = np.zeros((n, n))
    for i in range(14):
        a, lang = math.tau * i / 14 + rng.uniform(-.16, .16), rng.uniform(.55, 1) * (10 + 22 * open_)
        langs, dwars = x * math.cos(a) + y * math.sin(a), np.abs(-x * math.sin(a) + y * math.cos(a))
        q = np.clip(langs / lang, 0, 1)
        stralen = np.maximum(stralen, (langs > 0) * (langs < lang) * np.clip(2.9 * (1 - q) * (1 - t * .6) + .7 - dwars, 0, 1))
    gloed = .85 * np.exp(-(r / (7 + 15 * open_)) ** 2)
    a1 = np.maximum(gloed, stralen) * weg
    ring = 4 + 25 * open_
    a2 = np.exp(-((r - ring) / (2.6 - 1.7 * t)) ** 2) * (.72 + .28 * np.cos(9 * h)) * weg
    for i in range(34):
        a, v = rng.uniform(0, math.tau), rng.uniform(.35, 1.05)
        d = np.abs(x - math.cos(a) * 29 * v * open_) + np.abs(y - math.sin(a) * 29 * v * open_ - 3 * t * t)
        a2 = np.maximum(a2, np.clip(2.3 - 1.4 * t - d, 0, 1))
    a3 = np.clip(np.exp(-(r / (10 * (1 - t) ** 1.2 + .4)) ** 2) * 1.5, 0, 1) * (1 - t * .55)
    a3 = np.maximum(a3, .9 * (np.abs(x) * np.abs(y) < 9 * (1 - t) ** 2) * (r < 25 * (1 - t) + 2) * (t < .8))
    rand = np.clip((n / 2 - r) / 3, 0, 1)
    return rustig(np.concatenate([np.dstack([np.full((n, n, 3), 255.0), np.clip(a * rand, 0, 1) * 255]) for a in (a1, a2, a3)]).astype("uint8"))


def plaat(beelden, kleuren, maat=32):
    """Pixelfiguur met kleuren per teken, met een zachte gloed eromheen; elk beeld apart."""
    uit = []
    for rijen in beelden:
        a = np.zeros((maat, maat, 4))
        h, b = len(rijen), max(map(len, rijen))
        y0, x0 = (maat - h) // 2, (maat - b) // 2
        for j, rij in enumerate(rijen):
            for i, c in enumerate(rij):
                if c in kleuren:
                    a[y0 + j, x0 + i] = (*kl(kleuren[c][:6]), int(kleuren[c][6:] or "ff", 16))
        uit.append(a)
    return rustig(np.concatenate(uit).astype("uint8"))


VLEER = [["##.........................##", "###.......................###", "#####........#.#........#####", "######......#####......######", "########...#######...########", "###########b#o#o#b###########", ".##########b#####b##########.", "..##b######b#www#b######b##..", "..#...#b###b#####b###b#...#..", "......#...#.#####.#...#......", "............#####............", ".............#.#............."],
         ["", "", ".............#.#.............", "............#####............", "....######.#######.######....", ".##########b#o#o#b##########.", "###########b#####b###########", "####b######b#www#b######b####", "##...##b###b#####b###b##...##", "#.....##..#.#####.#..##.....#", "............#####............", ".............#.#............."],
         ["", "", ".............#.#.............", "............#####............", "...........#######...........", ".......####b#o#o#b####.......", "....#######b#####b#######....", "..#########b#www#b#########..", "..###b#####b#####b#####b###..", "..##..##b##.#####.##b##..##..", "..#...##...#####...##.....#..", "......#......#.#......#......"]]
SPOOK = [["......####......", "....########....", "...##########...", "..############..", "..############..", ".###oo####oo###.", ".###oo####oo###.", ".##############.", ".######oo######.", ".#####oooo#####.", ".######oo######.", "###############.", "################", "################", "################", "###.#####.######", "##...###...###.#", "#.....#.....#..."],
         ["......####......", "....########....", "...##########...", "..############..", "..############..", ".###oo####oo###.", ".###oo####oo###.", ".##############.", ".######oo######.", ".#####oooo#####.", ".######oo######.", ".###############", "################", "################", "################", "######.#####.###", "#.###...###...##", "...#.....#.....#"]]


def kring():
    """De runenkring op de grond: twee ringen, een ster en runen ertussen."""
    n = 128
    y, x = np.mgrid[0:n, 0:n] + .5 - n / 2
    r, h = np.hypot(x, y), np.arctan2(y, x)
    v = np.zeros((n, n))
    for s, d in ((61, 1.5), (45, 1.1), (42, .6), (17, 1.0)):
        v = np.maximum(v, np.exp(-((r - s) / d) ** 2))
    punten = [(42 * math.cos(math.tau * q / 7 - math.pi / 2), 42 * math.sin(math.tau * q / 7 - math.pi / 2)) for q in range(7)]
    for i in range(7):                       # een ster met zeven punten
        P.lijn(v, [punten[i], punten[(i + 3) % 7]], 1.0, .95, x, y, .12)
    for i in range(14):
        a, rune = math.tau * i / 14, P.RUNE[i % 4]
        u, w = -x * math.sin(a) + y * math.cos(a), x * math.cos(a) + y * math.sin(a) - 53
        iu, iw = np.round(u / 1.7 + 2).astype(int), np.round(-w / 1.7 + 2.5).astype(int)
        m = (iu >= 0) & (iu < 5) & (iw >= 0) & (iw < 6)
        v = np.maximum(v, np.where(m, rune[np.clip(iw, 0, 5), np.clip(iu, 0, 4)], 0))
    gloed = .22 * np.clip(1 - np.abs(r - 30) / 34, 0, 1) * (r < 62)
    vol = np.maximum(np.clip(v * 1.3, 0, 1), gloed)
    return rustig(np.dstack([np.clip(meng(np.broadcast_to(kl("ff9818"), (n, n, 3)), kl("fff8d8"), v), 0, 255), vol * 255]).astype("uint8"))


def schijf():
    """De melkweg van boven: twee grote armen vol sterren."""
    n = 128
    y, x = np.mgrid[0:n, 0:n] + .5 - n / 2
    r, h = np.hypot(x, y) / (n / 2), np.arctan2(y, x)
    grof = P.ruis(np.random.default_rng(5), n, n, 8)
    arm = .5 + .5 * np.cos(2 * h - 9 * np.sqrt(r + .02) + 1.2 * (grof - .5))
    licht = np.clip(arm ** 2 * (1.25 - r) * 1.2 + np.exp(-(r / .16) ** 2) - .12, 0, 1) * (.65 + .6 * grof) * np.clip((1 - r) * 5, 0, 1)
    kleur = meng(meng(np.broadcast_to(kl("5060ff"), (n, n, 3)), kl("ff70d8"), 1.3 - r * 2 + (grof - .5)), kl("fff8e0"), np.exp(-(r / .24) ** 2) * 1.5)
    rng, s = np.random.default_rng(9), np.zeros((n, n))
    for _ in range(420):
        a, q = rng.uniform(0, math.tau), rng.uniform(.05, .97)
        i, j = int(n / 2 + n / 2 * q * math.sin(a)), int(n / 2 + n / 2 * q * math.cos(a))
        if arm[i, j] > rng.uniform(.1, .9):
            s[i, j] = rng.uniform(.6, 1)
    return rustig(np.dstack([np.clip(meng(kleur, kl("ffffff"), s), 0, 255), np.clip(np.maximum(licht, s), 0, 1) * 255]).astype("uint8"))


def bel():
    """Een zeepbel: dun in het midden, met een glimmende rand. Het spel geeft hem zijn kleur."""
    n = 64
    y, x = np.mgrid[0:n, 0:n] + .5 - n / 2
    r = np.hypot(x, y) / 30
    vol = np.where(r < 1, .1 + .75 * r ** 5, 0) + .8 * np.exp(-((r - .97) / .035) ** 2)
    glans = (np.hypot(x + 12, y + 14) < 4.5) | (np.abs(np.hypot(x, y) - 23) < 1.6) & (np.abs(np.arctan2(y, x) + 2.35) < .5) | (np.hypot(x - 14, y - 15) < 2.2)
    wit, tint = np.full((n, n, 3), 255.0), np.clip(vol * (r < 1.06), 0, 1)
    return rustig(np.concatenate([np.dstack([wit, tint * 255]), np.dstack([wit, glans * 215.0])]).astype("uint8"))


def huid(kleuren, zaad, n=16, dekking=255, stipjes=None):
    """Een vel met vlekjes: rijen van licht naar donker."""
    g = P.ruis(np.random.default_rng(zaad), n, n, 4) * .6 + np.random.default_rng(zaad + 1).random((n, n)) * .4
    k = np.array([kl(q) for q in kleuren])[np.clip((g * len(kleuren)).astype(int), 0, len(kleuren) - 1)]
    a = np.dstack([k, np.full((n, n), float(dekking))])
    if stipjes:
        for i, j in ((3, 4), (3, 11), (10, 4), (10, 11)):
            a[i:i + 3, j:j + 3], a[i + 1, j + 1] = (*kl(stipjes[0]), 255), (*kl(stipjes[1]), 255)
    return Image.fromarray(a.astype("uint8"), "RGBA")


def doos(van, tot, tex="#0", rot=None, licht=12, zijden=None, **extra):
    """rot = (as, graden, draaipunt)."""
    e = {"from": [round(q, 3) for q in van], "to": [round(q, 3) for q in tot], "light_emission": licht, "faces": {k: {"uv": [0, 0, 16, 16], "texture": (zijden or {}).get(k, tex)} for k in ("north", "south", "east", "west", "up", "down")}, **extra}
    if rot:
        e["rotation"] = {"origin": list(rot[1]), "x": 0, "y": 0, "z": 0} | rot[0]
    return e


def tentakel():
    """Een arm van de kraken: twaalf stukken die dunner worden en omkrullen, met zuignappen aan de binnenkant (+x)."""
    uit, x, y = [], 8.0, 8.0
    for i in range(12):
        d, h = 3.1 * (1 - i / 13.5), 2.0
        hoek = 16 * math.sin(i / 11 * math.pi * 1.35 - .5) - 4 + (34 * ((i - 7) / 4) ** 2 if i > 7 else 0)
        uit.append(doos((x - d, y - .25, 8 - d), (x + d, y + h + .25, 8 + d), "#0", ({"z": -hoek}, (x, y, 8)), 8, {"east": "#1"}))
        x, y = x + h * math.sin(math.radians(hoek)), y + h * math.cos(math.radians(hoek))
    return uit


def wolf():
    """De maanwolf in volle ren, van zilver licht; zijn neus wijst naar -z. Achter hem aan slierten maanlicht."""
    uit = [doos((5.4, 7.6, 2.2), (10.6, 13, 8.5)), doos((5.9, 8.2, 8), (10.1, 12.3, 15)), doos((5.0, 9, .6), (11, 14.2, 4.6), rot=({"x": -14}, (8, 11, 3))),
           doos((6.1, 11.4, -3.6), (9.9, 15.4, 2), rot=({"x": 30}, (8, 13, 1))), doos((5.7, 13.2, -6.2), (10.3, 17.2, -2)), doos((6.8, 13.3, -9.4), (9.2, 15.4, -6)), doos((7.3, 15.0, -9.7), (8.7, 15.7, -8.9), "#3"),
           doos((5.8, 17, -4), (7.2, 19.8, -2.9), rot=({"z": 8}, (6.5, 17, -3.5))), doos((8.8, 17, -4), (10.2, 19.8, -2.9), rot=({"z": -8}, (9.5, 17, -3.5)))]
    uit += [doos((x - .5, 15.3, -6.35), (x + .5, 16.2, -6.1), "#3", licht=15) for x in (6.7, 9.3)]
    for x, voor in ((6.2, True), (9.8, True), (6.5, False), (9.5, False)):       # poten: voor ver naar voren, achter ver naar achteren
        a = (58 if x < 8 else 40) * (1 if voor else -1)
        z, y = (3, 9.4) if voor else (13.6, 9.6)
        dr = (x, y, z)
        uit += [doos((x - .95, y - 5, z - 1.1), (x + .95, y + .6, z + 1.1), rot=({"x": a}, dr))]
        kx, ky = z - 4.6 * math.sin(math.radians(a)), y - 4.6 * math.cos(math.radians(a))
        uit += [doos((x - .75, ky - 4.4, kx - .8), (x + .75, ky + .4, kx + .8), rot=({"x": a * (.35 if voor else 1.15)}, (x, ky, kx)))]
    uit += [doos((7, 10.4, 14.4), (9, 12.6, 20), rot=({"x": -18}, (8, 11.5, 14.6))), doos((6.6, 12, 18.6), (9.4, 14.8, 24.5), rot=({"x": -4}, (8, 13.4, 18.8)))]
    vlak = lambda y, h, z1, z2, zrot: {"from": [8, y - h, z1], "to": [8, y + h, z2], "shade": False, "light_emission": 15, "rotation": {"origin": [8, y, 8], "x": 0, "y": 0, "z": zrot}, "faces": {"east": {"uv": [16, 0, 0, 16], "texture": "#2"}, "west": {"uv": [0, 0, 16, 16], "texture": "#2"}}}
    return uit + [vlak(11, 7.5, -4, 32, 0), vlak(11, 6.5, -2, 32, 58), vlak(11, 6.5, -2, 32, -58)]


def wolk():
    """Een regenwolkje van losse bollen watten."""
    return [doos(a, b, licht=13) for a, b in (((1, 2, 2), (15, 8, 14)), ((-1, 3, 5), (4, 9, 11)), ((12, 3, 4), (17, 10, 11)), ((3, 7, 4), (9, 14, 11)), ((8, 7, 5), (13, 12, 13)), ((5, 11, 6), (8, 16, 10)), ((3, 3, 0), (8, 8, 4)), ((8, 3, 12), (13, 9, 16)))]


def buisje(id_):
    """Een glazen buisje met koperen doppen en de straal erin. Vult een heel blok; in de winkel wordt hij smal en hoog gezet."""
    vlak = {"uv": [0, 0, 16, 16], "texture": "#0"}
    licht = [{"from": [0, 0, 8], "to": [16, 16, 8], "shade": False, "light_emission": 15, "rotation": {"origin": [8, 8, 8], "x": 0, "y": g, "z": 0}, "faces": {"north": {**vlak, "rotation": 270}, "south": {**vlak, "rotation": 270}}} for g in (45, -45)]
    glas = {"from": [1.5, .5, 1.5], "to": [14.5, 15.5, 14.5], "shade": False, "light_emission": 9, "faces": {k: {"uv": [0, 0, 16, 16], "texture": "#1"} for k in ("north", "south", "east", "west")}}
    return {"textures": {"0": f"wt:item/straal_{id_}", "1": "wt:item/straalglas", "2": "wt:item/koper", "particle": "wt:item/koper"}, "elements": [*licht, glas, doos((0, 0, 0), (16, .8, 16), "#2", licht=4), doos((0, 15.2, 0), (16, 16, 16), "#2", licht=4)]}


def glasplaat():
    a = np.zeros((16, 16, 4))
    a[..., :3], a[..., 3] = 255, 20
    a[:, 0:1, 3] = a[:, 15:, 3] = 120
    a[:, 3:5, 3] = 95
    a[:, 11, 3] = 45
    return Image.fromarray(a.astype("uint8"), "RGBA")


def pak(js, png, gevallen):
    doel = gevallen.setdefault("air", [])
    beweeg = lambda pad, b, h, tijd=1: js(pad + ".mcmeta", {"animation": {"frametime": tijd, "width": b, "height": h}})
    tex = lambda naam: f"assets/wt/textures/item/{naam}.png"
    def model(naam, elementen, **plaatjes):
        js(f"assets/wt/models/item/{naam}.json", {"textures": {**{k[1:]: f"wt:item/{v}" for k, v in plaatjes.items()}, "particle": "wt:item/" + next(iter(plaatjes.values()))}, "elements": elementen})
        doel.append((f"wt_{naam}", MODEL(naam)))

    for i, (id_, v) in enumerate(VORM.items(), 1):
        d = {"id": id_, "stijl": v["stijl"], "kleur": v["basis"], "licht": v["licht"], "tweede": v["tweede"], "donker": v["tweede"] in DONKER}
        for naam, beeld, b, h in ((f"straal_{id_}", P.strook(d, i), P.L, P.H), (f"kop_{id_}", P.bijzondere_kop(d) or P.kop(d, i), P.K, P.K)):
            png(tex(naam), beeld)
            beweeg(tex(naam), b, h)
        js(f"assets/wt/models/item/straal_{id_}.json", straalmodel(f"wt:item/straal_{id_}"))
        doel.append((f"wt_straal_{id_}", MODEL(f"straal_{id_}")))
        model(f"kop_{id_}", [plat("#0")], _0=f"kop_{id_}")
        js(f"assets/wt/models/item/buis_{id_}.json", buisje(id_))
        gevallen.setdefault(f"{v['glas']}_stained_glass", []).append((f"wt_buis_{id_}", MODEL(f"buis_{id_}")))
    png(tex("straalglas"), glasplaat()), png(tex("koper"), huid(("8a5212", "d9962a", "f2b93c", "ffe08a"), 13))

    tinten = [{"type": "minecraft:custom_model_data", "index": i, "default": 16777215} for i in range(2)]
    for k in range(BEELDEN):
        png(tex(f"knal{k}"), flits(k))
        lagen = []
        for laag in range(3):
            e = plat("#0", laag if laag < 2 else None, 8 + .04 * (laag - 1))
            for f in e["faces"].values():
                f["uv"] = [0, round(16 * laag / 3, 4), 16, round(16 * (laag + 1) / 3, 4)]
            lagen.append(e)
        js(f"assets/wt/models/item/knal{k}.json", {"textures": {"0": f"wt:item/knal{k}", "particle": f"wt:item/knal{k}"}, "elements": lagen})
        doel.append((f"wt_knal{k}", MODEL(f"knal{k}", tints=tinten)))

    png(tex("bel"), bel())
    lagen = [plat("#0", 0, 8), plat("#0", None, 8.03), plat("#0", None, 7.97)]
    for laag, e in zip((0, 1, 1), lagen):
        for f in e["faces"].values():
            f["uv"] = [0, 8 * laag, 16, 8 * laag + 8]
    js("assets/wt/models/item/bel.json", {"textures": {"0": "wt:item/bel", "particle": "wt:item/bel"}, "elements": lagen})
    doel.append(("wt_bel", MODEL("bel", tints=tinten[:1])))
    png(tex("vleer"), plaat([VLEER[i] for i in (0, 1, 2, 1)], {"#": "38204f", "b": "6a3a9a", "o": "ff5040", "w": "ffffff"}))
    png(tex("spookje"), plaat(SPOOK, {"#": "c8ffe8c0", "o": "103828ff"}))
    beweeg(tex("vleer"), 32, 32, 2), beweeg(tex("spookje"), 32, 32, 5)
    model("vleer", [plat("#0")], _0="vleer"), model("spookje", [plat("#0")], _0="spookje")
    png(tex("kring"), kring()), png(tex("schijf"), schijf())
    for naam in ("kring", "schijf"):
        model(naam, [{"from": [0, 8, 0], "to": [16, 8, 16], "shade": False, "light_emission": 15, "faces": {k: {"uv": [0, 0, 16, 16], "texture": "#0"} for k in ("up", "down")}}], _0=naam)
    png(tex("tentakel"), huid(("0a5a68", "108890", "18a8a8", "30c8b8"), 3)), png(tex("zuignap"), huid(("7048b0", "8a60c8", "a078d8"), 5, stipjes=("ffd0f0", "b070c8")))
    model("tentakel", tentakel(), _0="tentakel", _1="zuignap")
    png(tex("wolf"), huid(("90b4ff", "b8d0ff", "dce8ff", "ffffff"), 7, dekking=204)), png(tex("wolfoog"), huid(("203060", "284080"), 2))
    model("wolf", wolf(), _0="wolf", _2="straal_maanwolf", _3="wolfoog")
    png(tex("wolk"), huid(("58607c", "6c7694", "848eac"), 11))
    js("assets/wt/models/item/wolk.json", {"textures": {"0": "wt:item/wolk", "particle": "wt:item/wolk"}, "elements": wolk()})
    gevallen.setdefault("gray_wool", []).append(("wt_wolk", MODEL("wolk")))
    for blok in KAAL:
        if ("wt_kaal", {"type": "minecraft:empty"}) not in gevallen.setdefault(blok, []):
            gevallen[blok].append(("wt_kaal", {"type": "minecraft:empty"}))


DONKER = {"281040", "080c20", "0c2818"}      # stralen met een donkere tweede kleur: daar hoort geen wit in
