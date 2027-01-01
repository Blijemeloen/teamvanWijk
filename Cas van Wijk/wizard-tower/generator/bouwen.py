"""Blokkentekening die zichzelf kan draaien en zo weinig mogelijk fill-commando's maakt.

Assen: x = oost, y = omhoog, z = zuid. Een kwartslag met de klok mee maakt van zuid west.
"""
import random
import re

RICHTING = ["north", "east", "south", "west"]
HECHT = re.compile(r"(lantern|torch|carpet|pressure_plate|dragon_head|wall_banner|vine|ladder|cluster|bud\b"
                   r"|chain|candle|flower|azalea|fern|short_grass|petals|moss_carpet|end_rod|campfire|tulip|orchid|allium|bluet|poppy|lily|mushroom\b"
                   r"|fire\b|hanging_moss|bush|blossom|sapling|_bell|\bbell|dripleaf|roots\b|sugar_cane|egg\b|flower_pot|potted|tripwire|lever)")


def draai_xz(x, z, k):
    for _ in range(k % 4):
        x, z = -z, x
    return x, z


def draai_blok(blok, k):
    k %= 4
    if not k or "[" not in blok:
        return blok
    naam, rest = blok.split("[", 1)
    staart = ""
    staat, staart = rest.split("]", 1)
    uit = []
    for deel in staat.split(","):
        s, w = deel.split("=")
        if s == "facing" and w in RICHTING:
            w = RICHTING[(RICHTING.index(w) + k) % 4]
        elif s == "axis" and k % 2 and w in "xz":
            w = "z" if w == "x" else "x"
        elif s == "rotation":
            w = str((int(w) + 4 * k) % 16)
        elif s in RICHTING:
            s = RICHTING[(RICHTING.index(s) + k) % 4]
        uit.append(f"{s}={w}")
    return f"{naam}[{','.join(uit)}]{staart}"


class Tekening:
    def __init__(self, zaad=1):
        self.b = {}
        self.r = random.Random(zaad)

    def zet(self, x, y, z, blok):
        if isinstance(blok, (list, tuple)):
            blok = self.r.choice(blok)
        if blok is None:
            self.b.pop((x, y, z), None)
        else:
            self.b[x, y, z] = blok

    def vul(self, x1, y1, z1, x2, y2, z2, blok):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.zet(x, y, z, blok)

    def plak(self, ander, k=0, dx=0, dy=0, dz=0):
        """Neemt een andere tekening over, k kwartslagen gedraaid en daarna verschoven."""
        for (x, y, z), blok in ander.b.items():
            x, z = draai_xz(x, z, k)
            self.b[x + dx, y + dy, z + dz] = draai_blok(blok, k)
        return self

    def gedraaid(self, k):
        return Tekening().plak(self, k)

    def commandos(self, rel=True, lucht_weg=False):
        """Setblock/fill-regels; losse versiering (lantaarns, tapijt) komt als laatste."""
        groepen = {}
        for p, blok in self.b.items():
            if lucht_weg and blok == "air":
                continue
            groepen.setdefault(blok, set()).add(p)
        teken = "~" if rel else ""
        f = lambda *p: " ".join(f"{teken}{v if v or not rel else ''}" for v in p)
        uit = []
        for blok in sorted(groepen, key=lambda b: (b != "air", bool(HECHT.search(b)), b)):
            over = groepen[blok]
            while over:
                x, y, z = min(over, key=lambda p: (p[1], p[2], p[0]))
                a = [x, y, z]
                e = [x, y, z]
                for as_ in (0, 2, 1):
                    while True:
                        rand = [range(a[i], e[i] + 1) for i in range(3)]
                        rand[as_] = [e[as_] + 1]
                        cel = [(i, j, k) for i in rand[0] for j in rand[1] for k in rand[2]]
                        maat = 1
                        for i in range(3):
                            maat *= e[i] - a[i] + 1 + (i == as_)
                        if maat > 32000 or not all(c in over for c in cel):
                            break
                        e[as_] += 1
                for i in range(a[0], e[0] + 1):
                    for j in range(a[1], e[1] + 1):
                        for k in range(a[2], e[2] + 1):
                            over.discard((i, j, k))
                uit.append(f"setblock {f(*a)} {blok}" if a == e else f"fill {f(*a)} {f(*e)} {blok}")
        return uit


def lucht(x1, y1, z1, x2, y2, z2, rel=True, blok="air"):
    """Maakt een ruimte leeg in hapjes die onder de limiet blijven."""
    t = "~" if rel else ""
    per = max(1, 32000 // ((abs(x2 - x1) + 1) * (abs(z2 - z1) + 1)))
    uit = []
    for y in range(y1, y2 + 1, per):
        uit.append(f"fill {t}{x1} {t}{y} {t}{z1} {t}{x2} {t}{min(y2, y + per - 1)} {t}{z2} {blok}")
    return uit
