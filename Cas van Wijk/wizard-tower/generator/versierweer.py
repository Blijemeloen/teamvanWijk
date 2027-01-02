"""Het weer om je toren: deeltjes, en twee soorten die echt boven je dak hangen: het poollicht en de onweerswolk."""
import math

from beeld import Beeld
from pak import num
from versierding import Ding

P = "particle "
DEELTJES = {
    "glitter": [P + "end_rod ~ ~14 ~ 9 8 9 .01 3 force", P + "wax_off ~ ~5 ~ 9 3 9 3 6 force", P + "dust{color:[1.,.9,.5],scale:1.6} ~ ~12 ~ 10 7 10 0 8 force"],
    "vonken": [P + "flame ~ ~5 ~ 9 3 9 .02 4 force", P + "small_flame ~ ~12 ~ 9 7 9 .02 6 force", P + "lava ~ ~7 ~ 9 1 9 0 2 force"],
    "bloesem": [P + "cherry_leaves ~ ~16 ~ 11 5 11 0 6 force", P + "cherry_leaves ~ ~7 ~ 12 3 12 0 4 force"],
    "krans": [P + f"dust{{color:[{k}],scale:1.8}} ~{num(round(14.5 * math.cos(i * math.pi / 15), 1))} ~{num(round(10 + 1.5 * math.sin(i * math.pi / 5), 1))} ~{num(round(14.5 * math.sin(i * math.pi / 15), 1))} .1 .1 .1 0 1 force"
              for i in range(30) for k in ("1.,.85,.35" if i % 3 else ".75,.5,1.",)] + [P + "end_rod ~ ~10 ~ 10 1 10 .01 2 force"],
    "sneeuw": [P + "snowflake ~ ~18 ~ 9 5 9 .01 12 force", P + "snowflake ~ ~7 ~13 7 4 4 .01 10 force", P + "dust{color:[1.,1.,1.],scale:1.1} ~ ~12 ~ 11 7 11 0 10 force"],
    "vliegjes": [P + "firefly ~ ~2.5 ~14 9 1.6 5 0 5 force", P + "firefly ~ ~9 ~ 12 6 12 0 5 force", P + "dust{color:[.85,1.,.35],scale:.7} ~ ~2.5 ~14 9 1.8 5 0 4 force", P + "dust{color:[1.,.95,.45],scale:.8} ~ ~10 ~ 12 7 12 0 5 force"],
}


def poollicht():
    """Drie golvende gordijnen van licht die langzaam om de hoed draaien."""
    uit = []
    for i, (r, y, hoog, rond, start) in enumerate(((11.5, 19, 9, 3, 0), (9.0, 23, 8, -4, 70), (12.5, 14.5, 7, 2, 190))):
        b, n = Beeld(zaad=270 + i, licht=15), 22
        for k in range(n):                   # een gordijn is een golvende strook van bijna driekwart rond
            a = [math.radians(250 * (k + q) / n) for q in (0, 1)]
            p = [((r + 1.3 * math.sin(h * 5)) * math.sin(h), (r + 1.3 * math.sin(h * 5)) * math.cos(h)) for h in a]
            d = (p[1][0] - p[0][0], p[1][1] - p[0][1])
            b.vlak(((p[0][0] + p[1][0]) / 2, .6 * math.sin(k * .7), (p[0][1] + p[1][1]) / 2), math.hypot(*d) * 1.01, hoog, "v_poollicht", y=-math.degrees(math.atan2(d[1], d[0])), uv=(16 * k / n, 0, 16 * (k + 1) / n, 16))
        uit.append(Ding(f"poollicht{i}", b, (0, y, 0), start, rond=rond, dak=True, beweeg=(60, [((0, 0, 2), (0, 0, 0)), ((2, 0, -2), (0, 1.2, 0)), ((-2, 0, 0), (0, .3, 0))]),
                        rook=["particle dust_color_transition{{from_color:[.4,1.,.6],to_color:[.6,.3,1.],scale:2}} ^ ^ ^ 8 2 8 0 2"]))
    return uit


def onweer():
    """Een dikke donkere wolk boven de punt van je hoed. Het regent, en soms slaat de bliksem in."""
    b, plek = Beeld(zaad=280, dicht=7), (2, 30.5, 1)
    for i in range(34):                      # bovenop grote lichte bollen, onderaan een platte donkere bodem
        boven = i % 3 == 0
        h, r = i * 2.4, (.72 if boven else 1.15) * math.sqrt(i)
        maat = (2.5 if boven else 2.1) - .13 * math.sqrt(i) + b.r.uniform(-.2, .3)
        b.bol((r * math.cos(h) * 1.3, (1.5 if boven else 0) + b.r.uniform(-.25, .35), r * math.sin(h)), maat, "wolk" if boven else "wolk_d", (1.25, .62 if boven else .42, 1.2), lagen=5, n=10)
    uit = [Ding("onweerswolk", b, plek, rond=2, los="gray_wool", maat=6, dak=True, beweeg=(60, [((0, 0, 0), (0, 0, 0)), ((0, 0, 0), (0, .5, 0))]),
                rook=["particle falling_water ^ ^-1.6 ^ 3.4 .1 3 0 14", "particle falling_water ^ ^-9 ^ 4.5 2 4.5 0 10", "particle electric_spark ^ ^-.5 ^ 3.5 1 3 .05 1"])]
    weg, flits = ((0, 0, 0), (0, 0, 0), (0, 0, 0)), ((0, 0, 0), (0, 0, 0), (1, 1, 1))
    for i, (x, z, d, op) in enumerate(((3.6, 1.8, 30, 7), (-3.9, -1, 100, 21), (.8, -3.8, 200, 33))):
        c = Beeld(zaad=281, licht=15)
        for y in (0, 90):
            c.vlak((0, -4.6, 0), 2.9, 8.8, "v_bliksem", y=y)
        uit.append(Ding(f"bliksem{i}", c, (plek[0] + x, plek[1] - .4, plek[2] + z), d, dak=True, beweeg=(5, [flits if q in (op, op + 2) else weg for q in range(40)]), snel=True,
                        knal=(op, ["playsound entity.lightning_bolt.thunder weather @a[distance=..60] ~ ~-20 ~ .35 1.3"])))
    return uit
