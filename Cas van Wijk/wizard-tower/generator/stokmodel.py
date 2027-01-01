"""De zes toverstokken voor het texture pack: elk met eigen hout, handvat, versiering en een lichtgevende punt."""
import math

from hoedmodel import Model

LENGTE, VOET = 15.5, 1.5                     # de steel loopt van VOET tot VOET + LENGTE


class Stok(Model):
    def __init__(self, bocht, dik=(2, 1), stukken=12):
        super().__init__()
        self.bocht, self.dik, self.stukken = bocht, dik, stukken

    def as_(self, t):
        """Midden van de steel op hoogte t (0 = bij het handvat, 1 = de punt)."""
        a, b = self.bocht
        return a * math.sin(t * math.pi * 2) * (1 - .3 * t), VOET + t * LENGTE, b * math.sin(t * math.pi * 1.4 + .6)

    def breed(self, t):
        return self.dik[0] + (self.dik[1] - self.dik[0]) * t

    def steel(self, kleuren):
        for i in range(self.stukken):
            t = i / self.stukken
            x, y, z = self.as_(t)
            d = self.breed(t)
            self.b(x, y, z, d, LENGTE / self.stukken + .25, d, kleuren[i % len(kleuren)], "y", (i * 15) % 45)

    def grip(self, profiel):
        """Gedraaid handvat, van onder naar boven: (hoogte, breedte, kleur)."""
        y = VOET - sum(h for h, *_ in profiel) + .6
        x, _, z = self.as_(0)
        for h, b, k in profiel:
            self.b(x, y, z, b, h, b, k), self.b(x, y, z, b, h, b, k, "y", 45)
            y += h

    def spiraal(self, kleuren, van=.08, tot=.9, rondes=3, per=12, maat=.62, licht=0, uit=.52):
        n = int(rondes * per)
        for i in range(n):
            t = van + (tot - van) * i / (n - 1)
            x, y, z = self.as_(t)
            r, h = self.breed(t) * uit + .22, i / per * math.tau
            k = kleuren[i * len(kleuren) // n]
            self.b(x + r * math.cos(h), y, z + r * math.sin(h), maat, maat * 1.15, maat, k, "y", -math.degrees(h) % 90, licht)

    def blad(self, t, h, kleur, lang=2.2):
        x, y, z = self.as_(t)
        r = self.breed(t) / 2 + lang * .42
        for f, br in ((.0, .9), (.34, 1.35), (.72, .8)):
            q = r + lang * (f - .3) * .8
            self.b(x + q * math.cos(h), y + f * 1.1, z + q * math.sin(h), lang * .42, .3, br, kleur, "y", -math.degrees(h))

    def ster(self, x, y, z, r, kleur, dikte=1.1, licht=14):
        for i in range(5):
            h = i * math.tau / 5
            for f, b in ((.22, .78), (.52, .5), (.82, .26)):
                self.b(x + r * f * math.sin(h), y + r * f * math.cos(h) - r * .16, z, r * b, r * .33, dikte * (1.15 - f * .5), kleur, "z", -math.degrees(h), licht)

    def klauw(self, kleur, r=1.5, hoog=3.4, n=4, draai=45):
        x, y, z = self.as_(1)
        for i in range(n):
            h = i * math.tau / n + math.radians(draai)
            for q, (f, yy) in enumerate(((.5, -.5), (1, .5), (1.08, 1.6), (.8, 2.7))):
                self.b(x + r * f * math.cos(h), y + yy * hoog / 3.4, z + r * f * math.sin(h), .62 - q * .07, hoog * .34, .62 - q * .07, kleur, "y", -math.degrees(h))


def kristal(m, x, y, z, b, h, kleur, top="ffffff", hoek=0, as_="z", licht=12):
    for q in (0, 45):
        m.b(x, y, z, b, h, b, kleur, "y", q, licht) if not hoek else None
    if hoek:
        m.b(x, y, z, b, h, b, kleur, as_, hoek, licht), m.b(x - math.sin(math.radians(hoek)) * (h * .55) * (as_ == "z"), y + h * .55, z + math.sin(math.radians(hoek)) * (h * .55) * (as_ == "x"), b * .55, h * .5, b * .55, top, as_, hoek, 15)
    else:
        m.b(x, y + h, z, b * .62, b * .7, b * .62, top, "y", 45, 15), m.b(x, y + h + b * .6, z, b * .3, b * .5, b * .3, top, "y", 0, 15)


def eik():
    m = Stok((.5, .35), (2.1, 1.15))
    m.steel(("8a5c30", "9c6c3a", "7a4e28", "a67844"))
    m.grip([(.9, 2.2, "ffd24a"), (.7, 2.9, "5a3a20"), (1.5, 2.3, "6e4826"), (.5, 2.7, "ffd24a"), (1.5, 2.2, "6e4826"), (.5, 2.7, "ffd24a"), (.9, 2.6, "5a3a20")])
    m.spiraal(("ffd24a", "fff2b0"), .06, .86, 2.5, 9, .55, 8)
    x, y, z = m.as_(1)
    m.b(x, y - .4, z, 1.9, .7, 1.9, "ffd24a", "y", 45), m.ster(x, y + 2.9, z, 3.1, "ffe27a", 1.3), m.ster(x, y + 2.9, z, 1.7, "fffbe0", 1.8, 15)
    for px, py, pz in ((-2.9, 1, 1), (2.9, .2, -1), (-2.2, 5.2, -1)):
        m.b(x + px, y + py, z + pz, .55, .55, .55, "fff2b0", "z", 45, 15)
    return m


def wilg():
    m = Stok((.8, .6), (1.7, .95))
    m.steel(("b4c286", "a2b274", "c4d09a", "94a468"))
    m.grip([(.8, 1.8, "eaf0ff"), (.6, 2.5, "5f6f4a"), (3.4, 1.95, "73845a"), (.6, 2.5, "c8d4f4"), (.8, 2.2, "5f6f4a")])
    for i, t in enumerate((.1, .24, .38, .52, .66, .8)):
        m.blad(t, i * 2.4, "7fb05a" if i % 2 else "98c86e", 2.3)
    x, y, z = m.as_(1)
    for i in range(13):                      # maansikkel, open naar boven
        h = math.radians(-144 + i * 24)
        b = 1.5 - abs(i - 6) * .17
        m.b(x + 2.5 * math.sin(h), y + 2.8 - 2.5 * math.cos(h), z, b, b, 1.25 - abs(i - 6) * .08, "dfe8ff", "z", math.degrees(h), 13)
    m.b(x, y + 2.3, z, 1.5, 1.5, 1.5, "ffffff", "y", 45, 15), m.b(x, y + 2.3, z, 1.5, 1.5, 1.5, "bcd2ff", "z", 45, 15)
    return m


def kers():
    m = Stok((.45, .5), (2, 1.1))
    m.steel(("b04a42", "9c3e38", "c05a50", "8c3430"))
    m.grip([(1, 2.1, "ffc2dc"), (.6, 2.8, "5c2420"), (1.1, 2.1, "74302a"), (.5, 2.5, "5c2420"), (1.1, 2.1, "74302a"), (.5, 2.5, "5c2420"), (1.1, 2.1, "74302a"), (.6, 2.8, "ffc2dc")])
    m.spiraal(("ff4a5a", "ff8a3a", "ffe14d", "5ae07a", "4ab0ff", "8a6aff", "e07aff"), .04, .96, 4.5, 11, .6, 9)
    x, y, z = m.as_(1)
    m.b(x, y - .5, z, 1.9, .8, 1.9, "ffc2dc", "y", 45), kristal(m, x, y + .3, z, 1.9, 3, "ffffff", "ffe8fa")
    for i in range(5):                       # kersenbloesem
        h = i * math.tau / 5
        m.b(x + 1.75 * math.cos(h), y + .2, z + 1.75 * math.sin(h), 1.3, .45, 1.3, "ff9cc8", "y", -math.degrees(h)), m.b(x + 1.9 * math.cos(h), y + .6, z + 1.9 * math.sin(h), .5, .25, .5, "fff0a0")
    for i, k in enumerate(("ff4a5a", "ffe14d", "5ae07a", "4ab0ff", "e07aff")):
        h = i * math.tau / 5 + .6
        m.b(x + 2 * math.cos(h), y + 2.6 + (i % 3) * .9, z + 2 * math.sin(h), .55, .55, .55, k, "y", 45, 15)
    return m


def zwarthout():
    m = Stok((.9, .7), (2.1, 1.1), 10)
    m.steel(("2a2230", "1c1622", "362c3e", "221a28"))
    m.grip([(1, 1.9, "b45aff"), (.6, 2.8, "120e16")] + [(.62, 2.7 - (i % 2) * .5, "5a2a9a" if i % 2 else "7a3fc4") for i in range(7)] + [(.6, 2.9, "120e16")])
    for i in range(9):                       # schubben die uitsteken
        t = .08 + i * .095
        x, y, z = m.as_(t)
        h = i * 2.1
        r = m.breed(t) / 2 + .15
        m.b(x + r * math.cos(h), y, z + r * math.sin(h), .5, 1.1, 1.05, "7a3fc4" if i % 2 else "9a5ae4", "y", -math.degrees(h))
    x, y, z = m.as_(1)
    m.b(x, y - .7, z, 1.9, .9, 1.9, "120e16", "y", 45), m.klauw("3e3248", 1.65, 4)
    for q in (0, 45):
        m.b(x, y + .3, z, 2.1, 2.1, 2.1, "b45aff", "y", q, 13), m.b(x, y + .3, z, 2.1, 2.1, 2.1, "9a3cf0", "x", q, 13)
    m.b(x, y + .85, z, 2.35, 1, .6, "f0c8ff", "y", 0, 15)               # drakenoog
    return m


def berk():
    m = Stok((.4, .3), (1.9, 1.1))
    m.steel(("f0eadc", "e4dccb", "f8f4ea", "dcd3c0"))
    for i in range(9):                       # donkere streepjes van berkenbast
        t = .07 + i * .1
        x, y, z = m.as_(t)
        h = i * 2.4
        r = m.breed(t) / 2
        m.b(x + r * math.cos(h), y, z + r * math.sin(h), .22, .35, 1.1, "4a443e", "y", -math.degrees(h))
    m.grip([(1, 1.9, "a8ecff"), (.6, 2.6, "e8f8ff"), (1.3, 2.1, "8aa4b4"), (.4, 2.5, "a8ecff"), (1.3, 2.1, "8aa4b4"), (.4, 2.5, "a8ecff"), (1.1, 2.1, "8aa4b4"), (.6, 2.6, "e8f8ff")])
    x, y, z = m.as_(1)
    kristal(m, x, y - .2, z, 1.7, 4.2, "8fe4ff", "f4feff")
    for h, as_, dx, dz, hoog in ((-32, "z", 1.15, 0, 2.7), (32, "z", -1.15, 0, 3), (32, "x", 0, 1.1, 2.4), (-32, "x", 0, -1.1, 2.6)):
        kristal(m, x + dx, y - .1, z + dz, 1, hoog, "b8f0ff", "ffffff", h, as_)
    for t, h in ((.72, 1), (.84, 3.4), (.6, 5)):
        qx, qy, qz = m.as_(t)
        m.b(qx + .9 * math.cos(h), qy, qz + .9 * math.sin(h), .6, 1.3, .6, "a8ecff", "y", 45, 10)
    return m


def hulst():
    m = Stok((.55, .5), (2, 1.15))
    m.steel(("5a4a2a", "4a3c22", "665636", "3e321c"))
    m.grip([(.9, 2.1, "ffb02e"), (.6, 2.8, "24401f"), (3.2, 2.15, "2f5a30"), (.5, 2.7, "d0342f"), (.8, 2.6, "24401f")])
    for i, t in enumerate((.08, .3, .52, .74)):
        h = i * 2.2
        m.blad(t, h, "2f8a3a", 2.5), m.blad(t, h + 1.5, "3fa04a", 2.3)
        x, y, z = m.as_(t)
        for q in (.45, 1.05):                # besjes
            r = m.breed(t) / 2 + .45
            m.b(x + r * math.cos(h + q), y + .5 + q * .3, z + r * math.sin(h + q), .85, .85, .85, "e8362e", "y", 45, 4)
    x, y, z = m.as_(1)
    m.b(x, y - .5, z, 1.9, .8, 1.9, "ffb02e", "y", 45), m.klauw("8a5a1e", 1.5, 3.2, 4, 0)
    for b, yy, h, k in ((2.1, .3, 1.5, "ff6a1e"), (2.3, 1.3, 1.5, "ff8a1e"), (1.7, 2.5, 1.3, "ffb02e"), (1.1, 3.6, 1.1, "ffe14d"), (.6, 4.6, .9, "fff6c0")):
        m.b(x, y + yy, z, b, h, b, k, "y", 45 if yy != 2.5 else 15, 15)
    m.b(x, y + .8, z, 1.1, 2.4, 2.45, "ffe98a", "y", 20, 15)
    return m


def stokken():
    return [eik(), wilg(), kers(), zwarthout(), berk(), hulst()]
