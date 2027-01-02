"""De draak Oude Smook: een model van ongeveer honderd blokjes dat soepel van houding wisselt.

Maten zijn in blokken, met (0, 0, 0) op de grond onder het midden van zijn lijf; hij kijkt naar +z. Per houding rekenen we
voor elk bewegend deel uit waar het hoort; het spel laat de blokjes daar dan zelf naartoe glijden.
"""
import math

from pak import num

HUID, SCHUB, BUIK, RUG, HOORN, VLIES, VEL = "dark_prismarine", "waxed_oxidized_cut_copper", "smooth_sandstone", "amethyst_block", "bone_block[axis=y]", "purple_terracotta", "magenta_terracotta"
OOG, PUPIL, BEK = "ochre_froglight[axis=y]", "black_concrete", "red_terracotta"


def q_as(as_, graden):
    h = math.radians(graden) / 2
    return tuple(math.sin(h) * v for v in as_) + (math.cos(h),)


def maal(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def draai(q, v):
    x, y, z, _ = maal(maal(q, (*v, 0)), (-q[0], -q[1], -q[2], q[3]))
    return x, y, z


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
EEN = (0, 0, 0, 1)
kijk = lambda yaw, omlaag: maal(q_as(Y, yaw), q_as(X, omlaag))          # yaw: naar +x, omlaag in graden
plus = lambda a, b: tuple(p + q for p, q in zip(a, b))


class Deel:
    """Een blokje: midden en maat in zijn eigen groep, met eventueel een eigen draaiing."""

    def __init__(self, groep, blok, midden, maat, q=EEN):
        self.groep, self.blok, self.midden, self.maat, self.q = groep, blok, midden, maat, q

    def zet(self, plek, q, schaal=1.0, maat=None):
        """De transformatie als deze groep op die plek staat en zo gedraaid is."""
        m = tuple(v * schaal for v in (maat or self.maat))
        qq = maal(q, self.q)
        hoek = plus(plus(plek, draai(q, tuple(v * schaal for v in self.midden))), tuple(-v for v in draai(qq, tuple(v / 2 for v in m))))
        f = lambda v, c=3: ",".join(f"{num(round(w, c))}f" for w in v)
        return f"transformation:{{translation:[{f(hoek)}],scale:[{f(m)}],left_rotation:[{f(qq)}],right_rotation:[0f,0f,0f,1f]}}"


def lijf():
    """Alles wat blijft liggen: romp, poten en staart. De romp ademt."""
    d = []
    r = lambda *a, **k: d.append(Deel("romp", *a, **k))
    r(HUID, (0, 1.9, -.2), (5, 3.4, 7.4)), r(HUID, (0, 3.5, -.6), (3.9, 1.3, 6)), r(HUID, (0, 1.9, 3.9), (4.2, 3, 2)), r(HUID, (0, 1.7, -4.6), (4.4, 2.9, 2.2))
    r(BUIK, (0, .55, .1), (5.2, 1.1, 6.6)), r(BUIK, (0, 1.1, 4.75), (3, 1.7, .6))
    for x in (-1, 1):
        for z in (-2.4, 0, 2.4):
            r(SCHUB, (x * 2.48, 2.3, z), (.16, 1.7, 1.9), q_as(Z, 6 * x))
    for i, z in enumerate((3.9, 2.5, 1.1, -.4, -1.9, -3.3, -4.7)):
        s = (.75, .95, 1.1, 1.15, 1.05, .9, .7)[i]
        r(RUG, (0, 4.1 - .09 * (i - 2) ** 2, z), (.34, s, s), q_as(X, 45))
    v = lambda *a, **k: d.append(Deel("vast", *a, **k))
    for x in (-1, 1):                        # voorpoten naar voren, achterpoten opgevouwen
        v(HUID, (x * 2.9, 1.5, 2.9), (1.2, 2.5, 1.5), q_as(X, -18)), v(HUID, (x * 3, .5, 4.9), (1.05, 1, 3.2)), v(HUID, (x * 2.9, 1.5, -3.5), (1.5, 2.8, 2.9)), v(HUID, (x * 3.2, .42, -2), (1.15, .84, 2.9))
        for k in (-.36, 0, .36):
            v(HOORN, (x * 3 + k, .26, 6.7), (.2, .36, .7), q_as(X, 12)), v(HOORN, (x * 3.2 + k, .22, -.35), (.2, .32, .6), q_as(X, 12))
    p, hoek = (0, 1.1, -5.4), 180            # de staart krult rechtsom naar voren
    for i in range(10):
        dik, lang = 2 - .165 * i, 2.2
        ver = draai(q_as(Y, hoek), (0, 0, lang / 2))
        v(HUID if i % 2 == 0 else SCHUB, (p[0] + ver[0], max(dik * .42, 1.1 - .09 * i), p[2] + ver[2]), (dik, dik * .84, lang * 1.16), q_as(Y, hoek))
        if i % 2 == 0:
            v(RUG, (p[0] + ver[0], max(dik * .84, 1.1 - .09 * i + dik * .42), p[2] + ver[2]), (.24, .7 - .05 * i, .7 - .05 * i), maal(q_as(Y, hoek), q_as(X, 45)))
        p = (p[0] + 2 * ver[0], p[1], p[2] + 2 * ver[2])
        hoek += (38, 36, 30, 26, 22, 16, 12, 4, -6, -14)[i]
    eind = draai(q_as(Y, hoek), (0, 0, .7))
    v(RUG, (p[0] + eind[0], .32, p[2] + eind[2]), (1.1, .24, 1.1), maal(q_as(Y, hoek), q_as(Y, 45)))
    return d


def kop():
    """Oorsprong = waar de nek aan de kop vastzit; de snuit wijst naar +z."""
    d = []
    k = lambda *a, **kw: d.append(Deel("kop", *a, **kw))
    k(HUID, (0, .35, .9), (2, 1.5, 2)), k(SCHUB, (0, 1.12, .85), (1.5, .2, 1.7)), k(HUID, (0, .22, 2.7), (1.5, .8, 2)), k(SCHUB, (0, .66, 2.5), (.8, .18, 1.9)), k(HUID, (0, .36, 3.6), (1.36, .66, .5))
    for x in (-1, 1):
        k(PUPIL, (x * .36, .56, 3.84), (.24, .2, .08)), k(HUID, (x * .78, .96, 1.55), (.5, .28, .95), q_as(Z, 14 * -x))
        k(HOORN, (x * .68, 1.35, -.15), (.34, .34, 1.5), maal(q_as(Y, 10 * -x), q_as(X, 28))), k(HOORN, (x * .84, 1.95, -1.25), (.24, .24, 1.2), maal(q_as(Y, 14 * -x), q_as(X, 48)))
        k(RUG, (x * 1.12, .2, .3), (.12, .85, 1.1), maal(q_as(Y, 28 * -x), q_as(X, 20)))
        for z in (2.2, 2.9, 3.6):
            k(HOORN, (x * .6, -.26, z), (.13, .3, .15))
        d.append(Deel("oog", OOG, (x * 1.0, .6, 1.5), (.14, .62, .74))), d.append(Deel("pupil", PUPIL, (x * 1.07, .6, 1.64), (.06, .56, .17)))
    # de onderkaak draait om zijn scharnier op (0, -.25, .9)
    d.append(Deel("kaak", HUID, (0, -.22, 1.35), (1.3, .38, 2.7))), d.append(Deel("kaak", BEK, (0, .0, 1.3), (.9, .1, 2.3)))
    for x in (-1, 1):
        d.append(Deel("kaak", HOORN, (x * .5, .1, 2.45), (.14, .3, .14)))
    return d


NEK = 6


def nek():
    return [Deel(f"nek{i}", HUID if i % 2 else SCHUB, (0, 0, 0), (2.3 - .17 * i, 2.2 - .17 * i, 1)) for i in range(NEK)] + [Deel(f"nekrug{i}", RUG, (0, 1.15 - .08 * i, 0), (.26, .8, .8), q_as(X, 45)) for i in range(1, NEK)]


def vleugels():
    """Per vleugel een arm, twee vingers en drie vliezen; ze zitten vast op de schouder en klappen als een waaier open."""
    d = []
    for naam in ("l", "r"):
        d += [Deel(f"arm{naam}", SCHUB, (0, 0, 2.2), (.55, .55, 4.4)), Deel(f"vinger1{naam}", HOORN, (0, 0, 3.1), (.26, .26, 6.2)), Deel(f"vinger2{naam}", HOORN, (0, 0, 2.9), (.22, .22, 5.8)), Deel(f"klauw{naam}", HOORN, (0, .5, .1), (.2, .9, .2))]
        d += [Deel(f"vlies{k}{naam}", VLIES if k % 2 else VEL, (0, 0, (2.9, 2.7, 2.3)[k - 1]), (.1, 2.5, (5.6, 5.2, 4.4)[k - 1])) for k in (1, 2, 3)]
    return d


DELEN = lijf() + kop() + nek() + vleugels()
NEKVOET = (0, 2.9, 4.2)
# houding: plek van de kop, kijkrichting (yaw, omlaag), hoe ver de bek open staat, hoe open de ogen zijn en hoe ver de vleugels
HOUDING = {
    "slaap": ((3.5, .78, 8.0), (-14, 2), 0, .0, 0), "half": ((2.9, 2.5, 8.6), (-8, 12), 6, .45, .12),
    "midden": ((0, 7.6, 7.2), (0, 27), 8, 1, .45), "links": ((1.2, 7.4, 7.0), (36, 26), 8, 1, .45), "rechts": ((-1.2, 7.4, 7.0), (-36, 26), 8, 1, .45),
    "vuur_midden": ((0, 6.4, 8.6), (0, 24), 34, 1, .7), "vuur_links": ((1.8, 6.3, 8.2), (36, 24), 34, 1, .7), "vuur_rechts": ((-1.8, 6.3, 8.2), (-36, 24), 34, 1, .7),
    "brul": ((0, 9.6, 5.4), (0, -30), 42, 1, 1)}


def boog(h):
    """Plekken, richting en lengte van de nekstukken, langs een vloeiende lijn van de schouders naar de kop."""
    (hx, hy, hz), (yaw, omlaag), *_ = HOUDING[h]
    eind = draai(kijk(yaw, omlaag), (0, 0, 1))
    hoog = min(1, max(0, (hy - 2) / 5))
    a, d = NEKVOET, (hx + .2 * eind[0], hy + .3, hz + .2 * eind[2])
    b = (0 + .25 * hx * (1 - hoog), a[1] + .6 + 2.6 * hoog, a[2] + 2.1)
    c = tuple(d[i] - 2.3 * eind[i] * (.9 if i == 1 else 1) for i in range(3))
    c = (c[0], c[1] + .5 * (1 - hoog) + .5 * hoog, c[2])
    p = lambda t: tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i] + t ** 3 * d[i] for i in range(3))
    uit = []
    for i in range(NEK):
        u, v = p(i / NEK), p((i + 1) / NEK)
        r = tuple(v[k] - u[k] for k in range(3))
        lang = math.hypot(*r)
        uit.append((tuple((u[k] + v[k]) / 2 for k in range(3)), kijk(math.degrees(math.atan2(r[0], r[2])), -math.degrees(math.asin(r[1] / lang))), lang))
    return uit


def houding(h, adem=False):
    """{nummer van het deel: transformatie} voor alle delen; adem = de romp is iets uitgezet."""
    plek, (yaw, omlaag), open_, ogen, wijd = HOUDING[h]
    qk, stukken, uit = kijk(yaw, omlaag), boog(h), {}
    kaak = plus(plek, draai(qk, (0, -.25, .9)))
    for n, d in enumerate(DELEN):
        g = d.groep
        if g == "vast":
            uit[n] = d.zet((0, 0, 0), EEN)
        elif g == "romp":
            uit[n] = d.zet((0, .1, 0), EEN, 1.035) if adem else d.zet((0, 0, 0), EEN)
        elif g == "kop":
            uit[n] = d.zet(plek, qk)
        elif g in ("oog", "pupil"):          # dicht = een smal streepje
            uit[n] = d.zet(plek, qk, maat=(d.maat[0], max(.03, d.maat[1] * ogen), d.maat[2] if g == "oog" else d.maat[2] * (ogen > 0)))
        elif g == "kaak":
            uit[n] = d.zet(kaak, maal(qk, q_as(X, open_)))
        elif g.startswith("nek"):
            p, q, lang = stukken[int(g[-1])]
            uit[n] = d.zet(p, q, maat=(d.maat[0], d.maat[1], lang * 1.3)) if not g.startswith("nekrug") else d.zet(p, q)
        else:
            uit[n] = vleugel(d, wijd)
    return uit


def vleugel(d, w):
    """w = 0 opgevouwen langs het lijf, 1 = wijd open."""
    kant = 1 if d.groep[-1] == "l" else -1
    mix = lambda a, b: a + (b - a) * w
    schouder = (kant * 2.1, 3.5, 2.4)
    arm = maal(q_as(Y, kant * mix(172, 104)), q_as(X, mix(-12, -44)))
    groot = mix(1, 1.5)                      # bij het openklappen rekt hij zich helemaal uit
    pols = plus(schouder, draai(arm, (0, 0, 4.3 * groot)))
    v1 = maal(q_as(Y, kant * mix(184, 112)), q_as(X, mix(10, 4)))
    v2 = maal(q_as(Y, kant * mix(186, 146)), q_as(X, mix(20, 12)))
    naam = d.groep[:-1]
    if naam == "arm":
        return d.zet(schouder, arm, groot)
    if naam == "klauw":
        return d.zet(pols, arm, groot)
    if naam.startswith("vinger"):
        return d.zet(pols, v1 if naam[-1] == "1" else v2, groot)
    # een vlies hangt als een plat vel tussen twee botten in
    hoek, zak, hel = {"1": (mix(185, 128), mix(16, 9), mix(20, 74)), "2": (mix(186, 156), mix(28, 18), mix(24, 66)), "3": (mix(188, 182), mix(38, 26), mix(28, 56))}[naam[-1]]
    return d.zet(plus(pols, (0, -.35, 0)), maal(maal(q_as(Y, kant * hoek), q_as(X, zak)), q_as(Z, kant * hel)), groot)


def bek(h):
    """Waar het vuur uit zijn bek komt, en waar zijn ogen zitten."""
    plek, (yaw, omlaag), *_ = HOUDING[h]
    q = kijk(yaw, omlaag)
    return plus(plek, draai(q, (0, -.2, 3.9))), plus(plek, draai(q, (0, .8, 1.5)))


if __name__ == "__main__":
    print(len(DELEN), "delen", {h: [round(v, 1) for v in bek(h)[1]] for h in HOUDING})
