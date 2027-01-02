"""De stoffen waar de versieringen van gemaakt zijn: steen, brons, hout, vacht, veren... Elk een vakje van 64x64 in een groot plaatje."""
import numpy as np
from PIL import Image

VAK, RIJ = 64, 8
yy, xx = np.mgrid[0:VAK, 0:VAK].astype(float)


def kl(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def ruis(zaad, maat=8, lagen=4, rek=(1, 1)):
    """Vloeiende ruis van 0 tot 1 die aan de randen aansluit; rek maakt er strepen van."""
    r, uit, sterk = np.random.default_rng(zaad), np.zeros((VAK, VAK)), 1.0
    for i in range(lagen):
        ny, nx = max(1, int(VAK / maat / rek[0] * 2 ** i)), max(1, int(VAK / maat / rek[1] * 2 ** i))
        ny, nx = min(ny, VAK), min(nx, VAK)
        g = r.random((ny, nx))
        y, x = yy / VAK * ny, xx / VAK * nx
        a, b = y.astype(int), x.astype(int)
        f, h = (q * q * (3 - 2 * q) for q in (y - a, x - b))
        g2 = lambda p, q: g[p % ny, q % nx]
        uit += sterk * ((g2(a, b) * (1 - h) + g2(a, b + 1) * h) * (1 - f) + (g2(a + 1, b) * (1 - h) + g2(a + 1, b + 1) * h) * f)
        sterk *= .55
    uit -= uit.min()
    return uit / uit.max()


def verloop(t, *kleuren):
    t = np.clip(t, 0, 1) * (len(kleuren) - 1)
    k = np.array([kl(c) for c in kleuren] + [kl(kleuren[-1])])
    i = np.minimum(t.astype(int), len(kleuren) - 1)
    return k[i] + (k[i + 1] - k[i]) * (t - i)[..., None]


def steen(zaad, *k, scheur=.06):
    a = ruis(zaad, 16, 5) * .7 + ruis(zaad + 1, 4, 2) * .3
    b = verloop(a, *k)
    barst = np.abs(ruis(zaad + 2, 22, 3) - .5)
    b *= (1 - .38 * np.exp(-(barst / max(scheur * .25, 1e-4)) ** 2) * (scheur > 0))[..., None]
    return b


def metaal(zaad, *k, kras=.1, roest=None):
    a = .55 * ruis(zaad, 20, 4) + .45 * ruis(zaad + 1, 6, 3, (1, 5))
    b = verloop(a, *k) * (1 + kras * (ruis(zaad + 2, 3, 1, (.5, 14)) - .5))[..., None]
    if roest:
        m = np.clip((ruis(zaad + 3, 12, 4) - .56) * 5, 0, 1)[..., None]
        b = b * (1 - m) + kl(roest) * (.7 + .5 * ruis(zaad + 4, 4, 2))[..., None] * m
    return b


def hout(zaad, *k, plank=0):
    a = ruis(zaad, 10, 4, (6, 1)) * .6 + (np.sin((xx + 5 * ruis(zaad + 1, 24, 2, (3, 1))) * .9) * .5 + .5) * .4
    b = verloop(a, *k)
    if plank:
        b[:, (xx[0] % plank) < 1.3] *= .5
    return b


def schors(zaad, *k):
    g = np.abs(np.sin((xx + 9 * ruis(zaad, 20, 3, (2, 1))) * .42)) ** .6
    return verloop(g * .7 + ruis(zaad + 1, 5, 3) * .3, *k)


def doek(zaad, *k):
    weef = .5 + .25 * np.sin(xx * 2.1) * np.sin(yy * 2.1)
    plooi = ruis(zaad, 22, 2, (4, 1))
    return verloop(plooi * .7 + weef * .3, *k)


def vacht(zaad, *k):
    a = ruis(zaad, 4, 2, (6, 1)) * .6 + ruis(zaad + 1, 18, 3, (2, 1)) * .4
    return verloop(a, *k)


def dakpan(zaad, maat, *k, rond=.4):
    """Veertjes of schubben die over elkaar liggen: donker aan de wortel, licht aan de punt."""
    rij = (yy // maat).astype(int)
    u = (((xx + (rij % 2) * maat / 2) % maat) / maat - .5) * 2
    v = (yy % maat) / maat - rond * u * u
    return verloop(np.clip(.25 + .7 * v + .25 * (ruis(zaad, 10, 3) - .5), 0, 1), *k)


def leer(zaad, *k):
    return verloop(.5 * ruis(zaad, 5, 3) + .5 * ruis(zaad + 1, 24, 2), *k)


def pompoen():
    r = np.abs(np.sin(xx * np.pi / 16)) ** .55
    return verloop(r * .8 + .2 * ruis(40, 8, 3), "8a3606", "d8640e", "f88f22", "ffae45")


def blad(zaad, *k, dicht=.5, maat=7.0):
    """Losse blaadjes met gaten ertussen."""
    r, a = np.random.default_rng(zaad), np.zeros((VAK, VAK, 4))
    for _ in range(int(150 * dicht * (7 / maat) ** 2)):
        cx, cy, h, s, t = *(r.random(2) * VAK), r.random() * 6.283, maat * (.6 + .5 * r.random()), r.random()
        dx, dy = (xx - cx + VAK / 2) % VAK - VAK / 2, (yy - cy + VAK / 2) % VAK - VAK / 2
        p, q = dx * np.cos(h) + dy * np.sin(h), -dx * np.sin(h) + dy * np.cos(h)
        m = np.abs(q) < .42 * s * np.clip(1 - (p / s) ** 2, 0, 1)
        kleur = verloop(np.clip(t * .7 + .25 * (1 - np.abs(q) / s) + .1 * p / s, 0, 1), *k) * np.where(np.abs(q) < .5, .8, 1)[..., None]
        a[m] = np.dstack([kleur, np.full((VAK, VAK), 255.0)])[m]
    return a


def doorzicht(rgb, alfa):
    return np.dstack([rgb, np.broadcast_to(alfa, (VAK, VAK)).astype(float)])


def water():
    return doorzicht(verloop(ruis(60, 14, 4), "1d6fa8", "49b4dc", "b8f0ff"), 185)


STOFFEN = {
    "steen": lambda: steen(1, "56565c", "7d7c80", "9b9a98", "b4b1aa"), "steen_d": lambda: steen(5, "26262e", "3b3b46", "53535f", "6a6a76"), "marmer": lambda: steen(9, "b9b6b4", "dedad4", "f2efe9", "fbfaf6", scheur=.1),
    "obsidiaan": lambda: steen(13, "0b0910", "17131f", "241d33", "3b2f55"), "mossteen": lambda: np.where((ruis(18, 14, 4) > .5)[..., None], verloop(ruis(19, 5, 3), "2c4a1e", "4b7030", "6f9444"), steen(17, "4f5050", "77777a", "98968f")),
    "brons": lambda: metaal(20, "4a2c12", "8a5a26", "b9803a", "e0b068", roest="2f7d6c"), "ijzer": lambda: metaal(24, "1b1c21", "303238", "484b54", "6a6e79"), "staal": lambda: metaal(28, "6c727e", "969da8", "bcc3cd", "eef2f6", kras=.25),
    "goud": lambda: metaal(32, "8a5a10", "cf9322", "f2c247", "fff0a8", kras=.2), "zilver": lambda: metaal(36, "7d8698", "b2bccb", "dbe3ee", "ffffff", kras=.2), "messing": lambda: metaal(44, "5e4312", "a47a26", "cfa546", "f2d98c", kras=.25),
    "hout": lambda: hout(50, "2a1a0e", "4a2f19", "6b4726", "8a6238"), "hout_d": lambda: hout(53, "150d0a", "281911", "3d281a", "523826"), "planken": lambda: hout(56, "3a2413", "5f3e21", "83592f", "a37844", plank=16), "schors": lambda: schors(58, "1a120c", "3a2a1c", "5b4631", "7d664b"),
    "schors_d": lambda: schors(62, "0e0a0c", "221a1e", "3a2e33", "57474b"), "leer": lambda: leer(64, "2a160c", "4b2a16", "6e4324", "8f6038"), "leer_r": lambda: leer(66, "3a0a0c", "6b1518", "942529", "b84646"),
    "stof_r": lambda: doek(70, "4a070c", "8c1218", "b81e24", "da4a44"), "stof_b": lambda: doek(72, "0c1640", "1b2f78", "2c4ba6", "5577cc"), "stof_g": lambda: doek(74, "08301c", "125234", "1e7448", "46986a"),
    "stof_p": lambda: doek(76, "220a3e", "42186e", "622a98", "8c54c0"), "stof_w": lambda: doek(78, "a8a49c", "d0ccc2", "ece8de", "ffffff"), "stof_z": lambda: doek(80, "0c0b10", "1a181f", "2a2731", "413d4b"),
    "vacht_z": lambda: vacht(82, "121017", "26222c", "3d3643", "665c6a"), "vacht_b": lambda: vacht(84, "24140a", "452a16", "6e4826", "9a6f42"), "vacht_g": lambda: vacht(86, "3a3b40", "63656b", "8d8f94", "c2c3c6"),
    "wolk": lambda: vacht(87, "6c7280", "7c8392", "8c94a3", "9aa2b0"), "wolk_d": lambda: vacht(88, "2c303c", "363b48", "414756", "4c5363"),
    "veer_w": lambda: dakpan(88, 8, "9c9aa0", "d8d6d8", "f4f2f2", "ffffff"), "veer_b": lambda: dakpan(90, 8, "2e1d10", "6a4526", "9a6d40", "d8b482"), "veer_g": lambda: dakpan(92, 8, "26262c", "55555f", "85858f", "c4c4cc"),
    "papier": lambda: verloop(ruis(94, 18, 4) * .7 + ruis(95, 3, 2) * .3, "c9b183", "e4d2a8", "f3e7c8", "fbf4e0"), "was": lambda: verloop(ruis(96, 16, 3, (3, 1)), "d8c49a", "efe2c0", "faf3de", "fffdf4"), "pompoen": pompoen,
    "pompoen_st": lambda: hout(98, "2c3a12", "4f6420", "748a34", "9aac56"), "aarde": lambda: verloop(ruis(100, 6, 4), "20140c", "38241a", "523628", "6c4b38"), "mos": lambda: verloop(ruis(102, 5, 4), "1f3a14", "36591f", "52782f", "7a9e48"),
    "klei": lambda: metaal(104, "6e3018", "9a4a26", "bd6838", "d88a58"), "schub_r": lambda: dakpan(106, 8, "24060a", "641014", "a32018", "e2562a"), "schub_z": lambda: dakpan(108, 8, "08080e", "1a1b2a", "30324a", "565a80"),
    "schub_g": lambda: dakpan(110, 8, "06201a", "0f4634", "1e7052", "52a67c"), "buik": lambda: dakpan(112, 16, "6a4a20", "b08440", "d8b06a", "f2dca4", rond=.1), "vlies": lambda: leer(114, "3a0c10", "6e1a1a", "9c3222", "c85a34"),
    "hoorn": lambda: hout(116, "1c1612", "4a3c2e", "8a7458", "d2bf98"), "bot": lambda: verloop(ruis(118, 12, 4), "9c8f74", "cfc4a8", "ebe3cc", "faf6e8"), "zwart": lambda: verloop(ruis(120, 8, 2), "030305", "0a0a0e", "14141a"),
    "wit": lambda: verloop(ruis(122, 8, 2), "f0f0f4", "ffffff"), "gloed_g": lambda: verloop(ruis(124, 10, 3), "ffc24a", "ffe79a", "fffbe6"), "gloed_b": lambda: verloop(ruis(126, 10, 3), "2aa8ff", "8ae6ff", "f0feff"),
    "gloed_r": lambda: verloop(ruis(128, 8, 3), "ff3a08", "ff8a1c", "ffe070"), "gloed_p": lambda: verloop(ruis(130, 10, 3), "9a3cff", "cf96ff", "fbf0ff"), "gloed_gr": lambda: verloop(ruis(132, 10, 3), "2ad84a", "a0ff7a", "f6ffe0"),
    "kolen": lambda: verloop(ruis(134, 7, 4) ** 2.2, "100c0e", "2a1512", "b02c0a", "ffb648"), "water": water, "glas": lambda: doorzicht(verloop(ruis(136, 20, 2), "bfe6ee", "e6fbff", "ffffff"), 62 + 60 * (ruis(137, 12, 2, (4, 1)) > .72)),
    "spook": lambda: doorzicht(verloop(ruis(138, 18, 4, (3, 1)), "7fb4dc", "b8e2f6", "f2fdff"), 120 + 70 * ruis(139, 14, 3, (2, 1))), "blad": lambda: blad(140, "1e4a16", "3a7a24", "66a83a", "9ccc5c", dicht=1.0),
    "blad_d": lambda: blad(142, "0c2c18", "1a4c26", "2f6e34", "568e48", dicht=1.0), "klimop": lambda: blad(144, "173a14", "2c611f", "4b8a30", "7db052", dicht=.55, maat=9), "blad_h": lambda: blad(146, "7a2408", "b84a10", "e08a22", "f4c44e", dicht=.9),
    "blauw": lambda: metaal(148, "10204e", "1f3f8c", "3566c4", "7ea6ee"), "rood": lambda: metaal(150, "4c080a", "8e1216", "c42420", "ec6a50", kras=.06), "groen": lambda: metaal(152, "06301e", "0e5636", "1b7d50", "56b084"),
}
NR = {n: i for i, n in enumerate(STOFFEN)}
assert len(NR) <= RIJ * RIJ


def plaatje():
    a = np.zeros((VAK * RIJ, VAK * RIJ, 4))
    for n, maak in STOFFEN.items():
        i, b = NR[n], maak()
        b = b if b.shape[2] == 4 else doorzicht(b, 255)
        a[i // RIJ * VAK:(i // RIJ + 1) * VAK, i % RIJ * VAK:(i % RIJ + 1) * VAK] = b
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")


if __name__ == "__main__":
    plaatje().save("stoffen.png")
