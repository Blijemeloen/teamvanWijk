"""De echte lichtstralen voor het texture pack: een witte kern met gekleurde gloed en knetterende vonken eromheen.

Van elke straal: een lange strook licht (de straal zelf), een kop en een plaatje van glas met de straal erin voor in de winkel.
Alles beweegt: elk plaatje is een rij beelden onder elkaar. x loopt van de staart (links) naar de kop (rechts).
"""
import math

import numpy as np
from PIL import Image

L, H, B = 256, 32, 6                         # lengte en breedte van de strook, en het aantal beelden
K = 32                                       # de kop is een vierkant
yy, xx = np.mgrid[0:H, 0:L] + .5
ky, kx = np.mgrid[0:K, 0:K] + .5
MID = H / 2


def kl(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def meng(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def ruis(rng, h, b, grof):
    """Zachte vlekken die in de lengte naadloos rond lopen."""
    g = rng.random((h // grof + 2, b // grof))
    y, x = np.mgrid[0:h, 0:b] / grof
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    n = g.shape[1]
    q = lambda a, c: g[a, c % n]
    return (q(y0, x0) * (1 - fx) + q(y0, x0 + 1) * fx) * (1 - fy) + (q(y0 + 1, x0) * (1 - fx) + q(y0 + 1, x0 + 1) * fx) * fy


def lijn(veld, punten, dik, sterk, xs=xx, ys=yy, gloed=.16):
    """Een gloeiend lijntje: fel in het midden, en een zachte gloed die snel minder wordt."""
    d = np.full(veld.shape, 99.0)
    for (x1, y1), (x2, y2) in zip(punten, punten[1:]):
        dx, dy = x2 - x1, y2 - y1
        t = np.clip(((xs - x1) * dx + (ys - y1) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
        d = np.minimum(d, np.hypot(xs - x1 - t * dx, ys - y1 - t * dy))
    np.maximum(veld, sterk * (np.exp(-(d / dik) ** 2) + gloed * np.exp(-d / (dik * 2.6))), out=veld)


def zigzag(rng, x1, x2, y1, y2, hoog, stap=7):
    n = max(2, int(abs(x2 - x1) / stap))
    x = np.linspace(x1, x2, n + 1) + rng.uniform(-stap * .3, stap * .3, n + 1) * np.r_[0, np.ones(n - 1), 0]
    y = np.linspace(y1, y2, n + 1) + rng.uniform(-hoog, hoog, n + 1) * np.r_[0, np.ones(n - 1), 0]
    return list(zip(x, y))


def bliksem(rng, veld, hoog=4.5, takken=8, dik=1.15):
    """Een knetterende lijn over de hele lengte, met zijtakken."""
    p = zigzag(rng, 0, L - 6, MID, MID, hoog)
    lijn(veld, p, dik, 1)
    for _ in range(takken):
        x, y = p[rng.integers(1, len(p) - 2)]
        lijn(veld, zigzag(rng, x, x + rng.uniform(12, 30) * rng.choice((-1, 1)), y, MID + rng.choice((-1, 1)) * rng.uniform(8, 14), 2.4, 5), dik * .6, .62)


def kern(veld, dik=2.0, sterk=1.0, y=MID, golf=0.0, per=3, fase=0.0):
    """De straal zelf: een felle lijn die naar de staart toe dunner wordt."""
    c = y + golf * np.sin(math.tau * (2 * per * xx / L + fase))
    d = np.abs(yy - c)
    w = dik * (.35 + .65 * (xx / L) ** .7)
    np.maximum(veld, sterk * (np.exp(-(d / w) ** 2) + .3 * np.exp(-d / (w * 2.2))), out=veld)


def vonken(rng, veld, n, breed=12, maat=1.0):
    for _ in range(n):
        x, y = rng.uniform(4, L - 4), MID + rng.normal(0, breed * .5)
        d = np.abs(xx - x) * .8 + np.abs(yy - y) * 1.1
        np.maximum(veld, rng.uniform(.5, 1) * np.clip(1.5 - d / maat, 0, 1), out=veld)


def vormpjes(rng, veld, masker, n, f, breed=8, groot=1.0):
    """Figuurtjes (hartjes, sterren, noten) die met de straal meedrijven."""
    h, b = masker.shape
    for i in range(n):
        x = (L * i / n + 8 + L / n * f) % (L - b)
        y = MID + breed * math.sin(i * 2.4 + 1) - h / 2
        iy, ix = int(round(y)), int(x)
        for a in range(h):
            if 0 <= iy + a < H:
                r = veld[iy + a, ix:ix + b]
                np.maximum(r, masker[a] * (.75 + .25 * math.sin(i * 1.7)) * groot, out=r)


def figuur(*rijen):
    return np.array([[{"#": 1.0, "+": .62, ".": 0.0}[c] for c in r] for r in rijen])


HART = figuur(".##.##.", "#######", "#######", ".#####.", "..###..", "...#...")
STER = figuur("...#...", "...#...", ".#####.", "#######", ".#####.", "...#...", "...#...")
NOOT = figuur("..####", "..#..#", "..#..#", "..#..#", "###.##", "###.##")
VEER = figuur("......##", "...####.", ".#####..", "#####...", "##......")
BLAD = figuur("..##.", ".####", "#####", "####.", "##...")
VLEER = figuur("#.....#.....#", "##...###...##", "#############", ".###########.", "..##.###.##..", "......#......")
VLOK = figuur("..#.#..", "#..#..#", ".#.#.#.", "..###..", ".#.#.#.", "#..#..#", "..#.#..")
RUNE = [figuur("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"), figuur("..#..", ".###.", "#.#.#", "..#..", "..#..", "..#.."), figuur("####.", "#...#", "####.", "#.#..", "#..#.", "#...#"), figuur("#####", "..#..", ".###.", "..#..", "..#..", "#####")]
SCHEDEL = figuur(".#####.", "#######", "#..#..#", "#######", ".##.##.", ".#.#.#.")

POMPOEN = figuur("....#....", ".###.###.", "#########", "##.###.##", "#########", "#.#.#.#.#", "##.....##", ".#######.")


# ── De soorten stralen: elk vult een veld met licht (0 = niets, 1 = wit) voor beeld f ────
def s_glad(rng, v, v2, f):
    kern(v, 2.3 + .35 * math.sin(f * 2.1)), vonken(rng, v, 20), lijn(v2, zigzag(rng, 10, L - 8, MID, MID, 7, 9), .7, .8), lijn(v, zigzag(rng, L * .3, L - 8, MID, MID, 5, 8), .6, .7)


def s_knetter(rng, v, v2, f):
    kern(v, 1.5), bliksem(rng, v, 5, 10), bliksem(rng, v2, 8, 7, .8), vonken(rng, v, 18)


def s_vlecht(rng, v, v2, f):
    kern(v, .9, .55)
    for i in range(3):
        kern(v if i != 1 else v2, 1.5, .95, golf=7.5, per=4, fase=-f / B + i / 3)
    vonken(rng, v, 20)


def s_vlam(rng, v, v2, f):
    n = ruis(np.random.default_rng(5), H, L, 8)
    n2 = ruis(np.random.default_rng(6), H, L, 4)
    q = .62 * np.roll(n, -int(L / B * f), 1) + .38 * np.roll(n2, -int(2 * L / B * f) % L, 1)
    breed = 3 + 11 * np.sin(np.pi * np.clip(xx / L, 0, 1) ** 1.6) ** .8
    np.maximum(v, np.clip(1.35 - np.abs(yy - MID - 5 * (q - .5)) / breed - .9 * (1 - q), 0, 1) ** .8, out=v)
    kern(v, 1.5, .9), vonken(rng, v2, 24, 16)


def vlamveld(f, golf=0.0, per=3, dik=1.0):
    """Vuur dat naar achteren wappert, eventueel kronkelend."""
    n, n2 = ruis(np.random.default_rng(5), H, L, 8), ruis(np.random.default_rng(6), H, L, 4)
    q = .62 * np.roll(n, -int(L / B * f), 1) + .38 * np.roll(n2, -int(2 * L / B * f) % L, 1)
    breed = dik * (3 + 8 * np.sin(np.pi * np.clip(xx / L, 0, 1) ** 1.6) ** .8)
    c = MID + golf * np.sin(math.tau * (per * xx / L - f / B)) * np.clip(1.4 - xx / L, 0, 1)
    return np.clip(1.35 - np.abs(yy - c - 5 * (q - .5)) / breed - .9 * (1 - q), 0, 1) ** .8


def s_slang(rng, v, v2, f):
    np.maximum(v, vlamveld(f, 8, 3, .62), out=v), np.maximum(v2, .8 * vlamveld(f, 9, 3, .9), out=v2), vonken(rng, v2, 30, 16)


def s_schim(rng, v, v2, f):
    """Zwarte rook met groen vuur erin."""
    np.maximum(v2, np.clip(vlamveld(f, 3, 2, 1.5) * 1.5, 0, .95), out=v2), np.maximum(v, .62 * vlamveld(f + 2, 5, 4, .5), out=v), bliksem(rng, v, 5, 4, .7)


def s_nova(rng, v, v2, f):
    np.maximum(v, vlamveld(f, 0, 1, .95), out=v), kern(v, 2.2, 1)
    for i in range(9):                       # schokgolven om de straal heen
        d = np.hypot((xx - (i + f / B) * L / 9) * 2.1, yy - MID)
        np.maximum(v2, .95 * np.exp(-((d - 12.5) / 1.2) ** 2), out=v2)
    vonken(rng, v2, 30, 16)


def s_kralen(rng, v, v2, f):
    kern(v, 1, .7)
    for i in range(12):
        x = (i + f / B) * L / 12
        d = np.hypot((xx - x) * .7, yy - MID)
        np.maximum(v, np.exp(-(d / 4.4) ** 2), out=v), np.maximum(v2, .7 * np.exp(-((d - 7.5) / 1.1) ** 2), out=v2)


def s_ringen(rng, v, v2, f):
    kern(v, 1.5)
    for i in range(16):                      # pijlpunten die naar voren schieten
        x = (i + f / B) * L / 16
        d = np.abs(xx - x + np.abs(yy - MID) * .9)
        np.maximum(v2 if i % 2 else v, .95 * np.exp(-(d / 1.4) ** 2) * (np.abs(yy - MID) < 11), out=v2 if i % 2 else v)


def s_rook(rng, v, v2, f):
    n = ruis(np.random.default_rng(9), H, L, 8)
    q = np.roll(n, -int(L / B * f), 1)
    np.maximum(v2, np.clip(1.25 - np.abs(yy - MID) / (5 + 9 * q) - .25 * q, 0, .95), out=v2)
    kern(v, .9, .9, golf=2.5, per=3, fase=-f / B), bliksem(rng, v, 6, 5, .6)


def s_kristal(rng, v, v2, f):
    kern(v, 1.1)
    r = np.random.default_rng(3)
    for i in range(26):
        x, y, a = (L * i / 26 + L / 26 * f / B * 2) % L, MID + r.uniform(-8, 8), r.uniform(4, 9)
        d = np.abs(xx - x) / a + np.abs(yy - y) / (a * .36)
        np.maximum(v if i % 2 else v2, (d < 1) * (.55 + .45 * ((xx - x) > 0) * (yy < y)), out=v if i % 2 else v2)


def s_drup(rng, v, v2, f):
    c = MID + 2 * np.sin(math.tau * (4 * xx / L - f / B))
    w = 3.2 + 2.6 * np.sin(math.tau * (8 * xx / L - f / B * 2)) * (xx / L) + 2 * (xx / L)
    np.maximum(v2, np.clip(1.5 - np.abs(yy - c) / w, 0, .78), out=v2), np.maximum(v, .95 * np.exp(-((yy - c + w * .45) / .9) ** 2), out=v)
    for i in range(12):
        x = (L * i / 12 + 9) % L
        d = np.hypot((xx - x) * .8, yy - (c + w + 1 + (f / B + i * .37) % 1 * 8))
        np.maximum(v2, .78 * (d < 1.9), out=v2)


def met(masker, n, breed=8, basis=1.0, tweede=True):
    def doe(rng, v, v2, f):
        kern(v, basis, .9), vonken(rng, v, 14), lijn(v, zigzag(rng, 10, L - 8, MID, MID, 3, 8), .5, .6), vormpjes(rng, v2 if tweede else v, masker, n, f / B, breed)
    return doe


def s_runen(rng, v, v2, f):
    kern(v, 1.0), kern(v2, .7, .8, MID - 9), kern(v2, .7, .8, MID + 9)
    for i in range(20):
        vormpjes(rng, v2, RUNE[i % 4], 1, (i + f / B) / 20, 0)


def s_wervel(rng, v, v2, f):
    for i in range(5):
        kern(v if i % 2 else v2, .8, .8, golf=3 + 2.2 * i, per=5, fase=-f / B + i * .21)
    vonken(rng, v, 14)


def s_sterren(rng, v, v2, f):
    kern(v, .8, .7), vonken(np.random.default_rng(f // 2), v2, 80, 14, 1.3), vormpjes(rng, v, STER, 10, f / B, 7)


def s_gordijn(rng, v, v2, f):
    """Noorderlicht: wapperende doeken van licht."""
    for i, veld in enumerate((v2, v)):
        c = MID + 5 * np.sin(math.tau * (3 * xx / L - f / B + i * .3)) + 2 * np.sin(math.tau * (8 * xx / L + f / B))
        d = c - yy
        np.maximum(veld, np.where(d > 0, np.exp(-d / 6), np.exp(-(d / 1.2) ** 2)) * (.7 + .3 * np.sin(xx * 1.3)), out=veld)


STIJL = {"glad": s_glad, "knetter": s_knetter, "vlecht": s_vlecht, "vlam": s_vlam, "kralen": s_kralen, "ringen": s_ringen, "rook": s_rook, "kristal": s_kristal, "drup": s_drup, "runen": s_runen, "wervel": s_wervel, "sterren": s_sterren, "gordijn": s_gordijn, "slang": s_slang, "schim": s_schim, "nova": s_nova,
         "hart": met(HART, 12, 7), "noot": met(NOOT, 13, 8), "veer": met(VEER, 17, 9, 1.2), "blad": met(BLAD, 23, 9), "vlok": met(VLOK, 13, 7, 1.3), "schedel": met(SCHEDEL, 10, 6), "vleermuis": met(VLEER, 9, 8, .8), "pompoen": met(POMPOEN, 9, 6, 1.3)}


# ── Stralen met veel kleuren tegelijk: geven meteen kleur en dekking terug ──
BOOG7 = ["ff3030", "ff9020", "ffee30", "40f050", "30b0ff", "5050ff", "d050ff"]


def k_regenboog(rng, f):
    """Zeven banen licht naast elkaar die samen door de lucht golven."""
    c = MID + 2.6 * np.sin(math.tau * (3 * xx / L - f / B))
    breed = 1.1 + 1.9 * (xx / L) ** .6
    baan = (yy - c) / breed + 3.5
    nr = np.clip(baan.astype(int), 0, 6)
    kleur = np.array([kl(q) for q in BOOG7])[nr]
    v = np.zeros((H, L))
    vonken(rng, v, 40, 14, 1.3)
    vol = np.where((baan >= 0) & (baan < 7), .92, .55 * np.exp(-np.maximum(-baan, baan - 7) * breed / 2.2))
    wit = np.clip(np.exp(-((baan - 3.5) / .5) ** 2) * .55 + v, 0, 1)
    return meng(kleur, kl("ffffff"), wit), np.maximum(vol, v)


def k_confetti(rng, f):
    r = np.random.default_rng(4)
    v = np.zeros((H, L))
    kern(v, 1.1, .95), vonken(rng, v, 12)
    kleur, vol = meng(np.broadcast_to(kl("ffd0f0"), (H, L, 3)), kl("ffffff"), v), v * .95
    for i in range(95):
        x, y = (r.uniform(0, L) + L * f / B) % L, MID + r.normal(0, 6.2)
        b, h = ((2.2, 1), (1.2, 2), (1.9, 1.6))[(i + f) % 3]
        m = (np.abs(xx - x) < b) & (np.abs(yy - y) < h)
        kleur, vol = np.where(m[..., None], kl(BOOG7[i % 7]), kleur), np.where(m, 1, vol)
    return kleur, vol


def k_melkweg(rng, f):
    """Een sluier van paars, roze en blauw met honderden sterren erin."""
    n = np.roll(ruis(np.random.default_rng(21), H, L, 8), -int(L / B * f), 1)
    m = np.roll(ruis(np.random.default_rng(22), H, L, 16), -int(L / B * f), 1)
    c = MID + 4 * np.sin(math.tau * (3 * xx / L - f / B))
    d = np.abs(yy - c)
    kleur = meng(meng(np.broadcast_to(kl("3a48e8"), (H, L, 3)), kl("e050d8"), (m - .25) * 2), kl("70c8ff"), (n - .55) * 2.4)
    vol = np.clip(1.25 - d / (4 + 11 * n), 0, .9)
    v = np.zeros((H, L))
    kern(v, 1.2, 1), vonken(np.random.default_rng(30 + f // 2), v, 90, 15, 1.1)
    for i in range(2):
        kern(v, .7, .7, golf=9, per=3, fase=-f / B + .5 * i)
    return meng(kleur, kl("ffffff"), v * 1.1), np.maximum(vol, np.clip(v * 1.4, 0, 1))


KLEURIG = {"regenboog": k_regenboog, "confetti": k_confetti, "melkweg": k_melkweg}


def verf(v, v2, licht, kleur, tweede, zwart=False):
    """Van licht naar kleur: in het midden wit, dan licht, dan de volle kleur die uitdooft. zwart = de tweede laag is rook."""
    a, b = np.clip(v, 0, 1), np.clip(v2, 0, 1)
    def laag(q, k1, k2, wit=True):
        c = meng(k2, k1, (q - .3) / .35)
        c = meng(c, np.array([255.] * 3), (q - .68) / .25) if wit else c
        return c, np.clip(q * 1.75, 0, 1) ** 1.25
    c1, a1 = laag(a, kl(licht), kl(kleur))
    c2, a2 = laag(b * .9, meng(kl(tweede), kl("ffffff"), np.array(.06 if zwart else .35)), kl(tweede), not zwart)
    uit = a1 + a2 * (1 - a1)
    c = (c1 * a1[..., None] + c2 * (a2 * (1 - a1))[..., None]) / np.maximum(uit, 1e-6)[..., None]
    return np.dstack([np.clip(c, 0, 255), uit * 255])


def rustig(im):
    """Minder tinten: dat houdt het texture pack klein en geeft het pixelgevoel van Minecraft."""
    a = np.asarray(im).astype(int)
    a[..., 3] = np.round(a[..., 3] / 17) * 17
    a[..., :3] = np.clip(np.round(a[..., :3] / 12) * 12, 0, 255)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a.astype("uint8"), "RGBA")


def strook(d, zaad):
    """De straal zelf, beeld voor beeld onder elkaar."""
    uit = np.zeros((H * B, L, 4))
    for f in range(B):
        rng = np.random.default_rng(zaad * 100 + f)
        v, v2 = np.zeros((H, L)), np.zeros((H, L))
        uit_ = np.clip(xx / L * 2.2, 0, 1) ** .8 * np.clip((L - xx) / 9, 0, 1) ** .5 * np.clip(1.25 - np.abs(yy - MID) / MID, 0, 1) ** .6
        if d["stijl"] in KLEURIG:
            kleur, vol = KLEURIG[d["stijl"]](rng, f)
            uit[f * H:f * H + H] = np.dstack([np.clip(kleur, 0, 255), np.clip(vol * uit_, 0, 1) * 255])
            continue
        STIJL[d["stijl"]](rng, v, v2, f)
        uit[f * H:f * H + H] = verf(v * uit_, v2 * uit_, d["licht"], d["kleur"], d["tweede"], d.get("donker"))
    return rustig(uit.astype("uint8"))


def kop(d, zaad):
    """De bol voorop: een felle kern, een gloed en stralen die draaien."""
    uit = np.zeros((K * B, K, 4))
    r, h = np.hypot(kx - K / 2, ky - K / 2), np.arctan2(ky - K / 2, kx - K / 2)
    for f in range(B):
        rng = np.random.default_rng(zaad * 77 + f)
        puls = 1 + .1 * math.sin(f * 2.1)
        v = 1.1 * np.exp(-(r / (4.2 * puls)) ** 2) + .55 * np.exp(-r / 4.6)
        v2 = .9 * np.clip(np.cos(4 * h + f * .5) ** 12 * 1.3 - r / 15, 0, 1) + .8 * np.clip(np.cos(3 * h - f * .9) ** 20 - r / 11, 0, 1)
        for _ in range(3):
            a = rng.uniform(0, math.tau)
            p = [(K / 2 + q * math.cos(a + rng.uniform(-.35, .35)), K / 2 + q * math.sin(a + rng.uniform(-.35, .35))) for q in (2, 6, 10, 14)]
            lijn(v, p, .7, .8, kx, ky)
        rand = np.clip((K / 2 - r) / 4, 0, 1)
        uit[f * K:f * K + K] = verf(v * rand, v2 * rand, d["licht"], d["kleur"], d["tweede"], d.get("donker"))
    return rustig(uit.astype("uint8"))


def kop_gat(f):
    """Een zwart gat: pikzwart in het midden, met een draaiende schijf van licht eromheen."""
    x, y = (kx - K / 2), (ky - K / 2)
    r, h = np.hypot(x, y), np.arctan2(y, x)
    arm = .5 + .5 * np.cos(3 * h - r * .55 + f * math.tau / B)
    ring, slier = np.exp(-((r - 6.6) / 1.1) ** 2), np.clip(1.25 - np.abs(r - 9.5) / 6, 0, 1) * arm ** 1.5
    kleur = meng(meng(np.broadcast_to(kl("5a28ff"), (K, K, 3)), kl("50d0ff"), arm * 1.2 - .5), kl("fff4d8"), ring * 1.3)
    vol = np.maximum(ring, slier * .95)
    gat = r < 5.8
    return np.where(gat[..., None], 0, kleur), np.where(gat, 1, vol)


def kop_zon(f):
    """Een ster die op springen staat: kolkend vuur met vlammen eromheen."""
    x, y = (kx - K / 2), (ky - K / 2)
    r, h = np.hypot(x, y), np.arctan2(y, x)
    n = np.roll(ruis(np.random.default_rng(8), K, K, 4), f * 5, 1)
    tong = 8.2 + 2.6 * np.sin(5 * h + f * math.tau / B) * np.sin(3 * h - f * math.tau / B) + 3.4 * n
    bol = np.clip(1 - r / 9.5, 0, 1)
    kleur = meng(meng(np.broadcast_to(kl("ff4a08"), (K, K, 3)), kl("ffc830"), 1.5 - r / 8 + .5 * (n - .5)), kl("ffffff"), bol * 1.9 - .25 + .5 * (n - .5))
    return kleur, np.clip((tong - r) / 2.2, 0, 1) + .35 * np.clip(1 - r / 15.5, 0, 1)


def kop_veel(d, f):
    v, v2 = np.zeros((K, K)), np.zeros((K, K))
    r, h = np.hypot(kx - K / 2, ky - K / 2), np.arctan2(ky - K / 2, kx - K / 2)
    nr = ((h + f * .35) / math.tau * 7 * (1 if d["stijl"] == "regenboog" else 2)).astype(int) % 7
    straal = np.clip(np.cos(7 * h + f * 1.05) ** 4 * 1.25 - r / 14, 0, 1)
    wit = np.exp(-(r / 4.4) ** 2)
    return meng(np.array([kl(q) for q in BOOG7])[nr], kl("ffffff"), wit * 1.5), np.maximum(np.maximum(straal, wit), .55 * np.exp(-r / 5))


def bijzondere_kop(d):
    """De stralen waarvan de kop niet gewoon een bol licht is."""
    teken = {"gat": kop_gat, "supernova": kop_zon}.get(d.get("id")) or (lambda f: kop_veel(d, f) if d["stijl"] in ("regenboog", "confetti") else None)
    if teken(0) is None:
        return None
    return rustig(np.concatenate([np.dstack([np.clip(k, 0, 255), np.clip(v, 0, 1) * 255]) for k, v in map(teken, range(B))]).astype("uint8"))


# ── Modellen ─────────────────────────────────────────────────
def straalmodel(plaat):
    """Drie gekruiste vlakken: van elke kant zie je een bundel licht. De kop wijst naar -z, in het spel is dat naar voren."""
    vlak = {"uv": [0, 0, 16, 16], "texture": "#0", "rotation": 270}
    return {"textures": {"0": plaat, "particle": plaat}, "elements": [
        {"from": [0, 8, -16], "to": [16, 8, 32], "shade": False, "light_emission": 15, "rotation": {"origin": [8, 8, 8], "x": 0, "y": 0, "z": g}, "faces": {"up": vlak, "down": {**vlak, "rotation": 90, "uv": [0, 0, 16, 16]}}} for g in (0, 60, 120)]}


def plat(plaat, tint=None, z=8.0):
    """Een plaatje dat altijd naar de kijker toe draait."""
    t = {} if tint is None else {"tintindex": tint}
    return {"from": [0, 0, z], "to": [16, 16, z], "shade": False, "light_emission": 15, "faces": {k: {"uv": [0, 0, 16, 16], "texture": plaat, **t} for k in ("north", "south")}}
