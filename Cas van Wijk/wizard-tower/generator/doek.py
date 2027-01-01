"""Klein tekengereedschap voor pixelplaatjes van 32x32. Heeft Pillow en numpy nodig."""
import colorsys
import math

import numpy as np
from PIL import Image, ImageDraw

N = 32
Y, X = np.mgrid[0:N, 0:N] + .5


def tinten(kleur, stappen=6):
    """Van donker naar licht; donkere tinten schuiven naar paars, lichte naar warm wit."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in kleur))
    uit = []
    for i in range(stappen):
        f = i / (stappen - 1)
        dh = ((.75 - h + .5) % 1 - .5) * .28 * max(0, .5 - f) * 2
        r = colorsys.hsv_to_rgb((h + dh) % 1, min(1, s * (1.18 - .75 * max(0, f - .55) / .45)), min(1, v * (.46 + .82 * f) + .12 * max(0, f - .6)))
        uit.append(tuple(int(c * 255) for c in r))
    return uit


def hex_(k):
    return tuple(int(k[i:i + 2], 16) for i in (0, 2, 4))


def cirkel(x, y, r):
    return (X - x) ** 2 + (Y - y) ** 2 <= r * r


def ellips(x, y, rx, ry):
    return ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 <= 1


def veelhoek(*punten):
    k = 4                                    # fijner tekenen en dan afronden geeft nette randen
    im = Image.new("L", (N * k, N * k))
    ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in punten], fill=255)
    return np.asarray(im.resize((N, N), Image.BOX)) > 127


def lijn(x1, y1, x2, y2, dik=1.0):
    dx, dy = x2 - x1, y2 - y1
    t = np.clip(((X - x1) * dx + (Y - y1) * dy) / max(1e-9, dx * dx + dy * dy), 0, 1)
    return np.hypot(X - x1 - t * dx, Y - y1 - t * dy) <= dik / 2 + .05


def kromme(punten, dik=1.0):
    m = np.zeros((N, N), bool)
    for a, b in zip(punten, punten[1:]):
        m |= lijn(*a, *b, dik)
    return m


def ster(x, y, r, r2=None, punten=5, draai=0.0):
    r2 = r2 or r * .45
    return veelhoek(*[(x + (r if i % 2 == 0 else r2) * math.sin(i * math.pi / punten + draai), y - (r if i % 2 == 0 else r2) * math.cos(i * math.pi / punten + draai))
                      for i in range(2 * punten)])


def binnen(m):
    p = np.pad(m, 1)
    return m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]


def buiten(m):
    p = np.pad(m, 1)
    return m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


class Doek:
    def __init__(self):
        self.p = np.zeros((N, N, 4), float)

    def verf(self, m, kleur, alfa=1.0):
        a = np.where(m, alfa, 0.0)[..., None]
        k = np.array(kleur[:3], float)
        oud = self.p[..., 3:]
        nieuw = a + oud * (1 - a)
        self.p[..., :3] = np.where(nieuw > 0, (k * a + self.p[..., :3] * oud * (1 - a)) / np.maximum(nieuw, 1e-9), 0)
        self.p[..., 3:] = nieuw
        return self

    def bol(self, m, kleur, alfa=1.0, licht=(-.6, -.8), diep=5):
        """Vult een vorm met schaduw: licht van linksboven, donker rechtsonder."""
        t = tinten(kleur)
        hoog, laag = np.zeros((N, N)), m.copy()
        for _ in range(diep):
            hoog += laag
            laag = binnen(laag)
        gy, gx = np.gradient(np.pad(hoog, 1))
        gx, gy = gx[1:-1, 1:-1], gy[1:-1, 1:-1]
        s = .5 + .42 * (gx * -licht[0] + gy * -licht[1])      # helling naar het licht toe is licht
        ys, xs = np.nonzero(m)
        if len(ys):
            s = s + .22 * (1 - 2 * (Y - ys.min()) / max(1, np.ptp(ys) + 1))
        stap = np.clip((s * len(t)).astype(int), 0, len(t) - 1)
        for i, k in enumerate(t):
            self.verf(m & (stap == i), k, alfa)
        return self

    def facet(self, punten, kleur, toon, alfa=1.0):
        return self.verf(veelhoek(*punten), tinten(kleur, 9)[toon], alfa)

    def omlijn(self, kleur=(28, 14, 44)):
        m = self.p[..., 3] > .5
        return self.onder(buiten(m) & ~m, kleur)

    def onder(self, m, kleur, alfa=1.0):
        """Verf alleen waar nog niets staat."""
        return self.verf(m & (self.p[..., 3] < .5), kleur, alfa)

    def gloed(self, kleur, straal=4, sterk=.55):
        m = self.p[..., 3] > .5
        ring = m
        for i in range(straal):
            groter = buiten(ring)
            self.onder(groter & ~ring, kleur, sterk * (1 - i / straal) ** 1.3)
            ring = groter
        return self

    def glinster(self, x, y, r=2, kleur=(255, 255, 255)):
        x, y = int(x), int(y)
        for d in range(-r, r + 1):
            a = 1 - abs(d) / (r + 1)
            for px, py in ((x + d, y), (x, y + d)):
                if 0 <= px < N and 0 <= py < N:
                    m = np.zeros((N, N), bool)
                    m[py, px] = True
                    self.verf(m, kleur, a)
        return self

    def plus(self, ander):
        """Legt een andere tekening hier bovenop."""
        a = ander.p[..., 3:]
        oud = self.p[..., 3:]
        n = a + oud * (1 - a)
        self.p[..., :3] = np.where(n > 0, (ander.p[..., :3] * a + self.p[..., :3] * oud * (1 - a)) / np.maximum(n, 1e-9), 0)
        self.p[..., 3:] = n
        return self

    def beeld(self):
        q = self.p.copy()
        q[..., 3] *= 255
        return Image.fromarray(np.clip(q + .5, 0, 255).astype("uint8"), "RGBA")


def strook(beelden):
    """Meerdere beelden onder elkaar: zo wil Minecraft een animatie."""
    im = Image.new("RGBA", (beelden[0].width, sum(b.height for b in beelden)))
    for i, b in enumerate(beelden):
        im.paste(b, (0, i * b.height))
    return im
