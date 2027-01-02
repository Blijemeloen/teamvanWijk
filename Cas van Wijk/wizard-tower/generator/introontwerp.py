"""Ontwerp van de intro: vliegroutes van de tovenaars, de camerashots en het eiland met de voorbeeldtoren."""
import math
import random

import baanontwerp as B
import plein
import steegontwerp as D
from bouwen import Tekening
from eco import ETAGES, S
from leegte import boompje, rots

I = S["intro"]
STAP = 5                                     # om de zoveel tikken een nieuw punt; het spel vult de beweging ertussen zelf in
RITME = 16                                   # na zoveel stappen vliegt de volgende tovenaar op dezelfde plek
RONDE = 96                                   # stappen tot alles weer precies hetzelfde is
G = plein.GROND
TOREN = 9                                    # nummer van de voorbeeldtoren: telt nergens mee en heeft geen knoppen
TX, TZ = 288, 0                              # in de Leegte, ver weg van het eiland met de machine
OOG = 1.62
SPAWN = (.5, G + 1, 19.5)


def spoor(punten, n, dicht=False):
    """n punten met gelijke tussenafstand op een vloeiende lijn door `punten`. Dicht = een rondje."""
    m = len(punten)
    p = lambda i: punten[i % m] if dicht else punten[max(0, min(m - 1, i))]
    fijn = []
    for i in range(m if dicht else m - 1):
        a, b, c, d = (p(i + k) for k in (-1, 0, 1, 2))
        for s in range(40):
            t = s / 40
            fijn.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    fijn.append(punten[0] if dicht else punten[-1])
    lang = [0]
    for a, b in zip(fijn, fijn[1:]):
        lang.append(lang[-1] + math.dist(a[:3], b[:3]))
    uit, i = [], 0
    for k in range(n):
        doel = lang[-1] * k / (n if dicht else n - 1)
        while i < len(fijn) - 2 and lang[i + 1] < doel:
            i += 1
        f = (doel - lang[i]) / ((lang[i + 1] - lang[i]) or 1)
        uit.append(tuple(fijn[i][j] + (fijn[i + 1][j] - fijn[i][j]) * f for j in range(len(fijn[i]))))
    return uit


def kijk(a, b):
    """Draaiing om van a naar b te kijken."""
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    return math.degrees(math.atan2(-dx, dz)), -math.degrees(math.atan2(dy, math.hypot(dx, dz)))


def rond(mx, mz, straal, y, golf, n=12, links=False):
    return [(mx + straal * math.cos(h), y + golf * math.sin(2 * h), mz + straal * math.sin(h)) for h in (math.tau * k / n * (-1 if links else 1) for k in range(n))]


def routes():
    """(wereld, punten per stap, aantal tovenaars). Elke route is een rondje."""
    race = [(x + .5, y + .5, z + .5) for x, y, z in ((45, 97, 45), (59, 92, 27), (61, 93, 0), (59, 93, -27), (45, 101, -45), (27, 101, -59), (0, 102, -61), (-27, 105, -59), (-46, 108, -46),
                                                    (-60, 96, -26), (-61, 92, 1), (-59, 88, 28), (-45, 88, 45), (-27, 92, 59), (0, 94, 61), (27, 96, 59))]
    return [("overworld", spoor(race, RONDE, True), RONDE // RITME),
            ("overworld", spoor(rond(.5, .5, 19, 82, 4), 32, True), 2),
            ("leegte", spoor(rond(TX + .5, TZ + .5, 21, 92, 7), 32, True), 2),
            ("leegte", spoor(rond(TX + .5, TZ + .5, 26, 128, 8, links=True), 48, True), 3)]


def vliegers():
    """Alle tovenaars: (wereld, lijst van RONDE plekken met draaiing)."""
    uit = []
    for wereld, p, n in routes():
        m = len(p)
        for i in range(n):
            rij = []
            for k in range(RONDE):
                a, b = p[(k + i * m // n) % m], p[(k + i * m // n + 1) % m]
                yaw, pitch = kijk(a, b)
                rij.append((*a, yaw, pitch))
            uit.append((wereld, rij))
    return uit


def shots():
    """De film: per shot (wereld, wachten, punten met kijkrichting, tekst). Wachten = stappen om de wereld te laden."""
    uit = []
    midden = (.5, 74, .5)
    naar = lambda plekken, n, doelen: [(*a, *kijk(a, d)) for a, d in zip(spoor(plekken, n), spoor(doelen, n))]
    uit.append(("overworld", 8, naar([(60, 124, 60), (45, 106, 45), (25, 90, 25)], 28, [midden, (.5, 74, .5001)]), "titel"))
    uit.append(("overworld", 0, naar([(17, 79, 17), (2, 77, 22), (-15, 80, 15), (-21, 84, 1)], 28, [(38, 78, 2), (30, 77, -30), (2, 78, -40), (-20, 82, -38)]), "plein"))
    f = lambda x, y, z: (TX + .5 + x, y, TZ + .5 + z)
    spiraal = [f(40 * math.sin(h), 70 + 84 * i / 8, 40 * math.cos(h)) for i, h in enumerate(math.radians(-25 + 27 * i) for i in range(9))]
    uit.append(("leegte", 8, naar(spiraal, 36, [f(0, 84, 0), f(0, 104, 0), f(0, 122, 0), f(0, 132, 0)]), "toren"))
    uit.append(("leegte", 0, naar([f(0, 67.2, 25), f(0, 66.2, 15), f(0, 65.5, 11), f(.6, 64.9, 8.6), f(1.6, 63, 4.6), f(1.2, 62.7, .5)], 22, [f(0, 65, 9), f(0, 63, 0), f(-3, 61.5, -4), f(-7, 61, -3)]), "band"))
    for nr in range(2, len(ETAGES) + 1):     # een kijkje op elke etage, om en om van links en van rechts
        y, k = G - 4 + 9 * (nr - 1), 1 if nr % 2 else -1
        uit.append(("leegte", 0, naar([f(k * 3.8, y + 5.5, 8.2), f(k * 1.4, y + 4.9, 6.9)], 7, [f(-k * 5, y + 2, -5), f(-k * 6, y + 2, -4)]), nr))
    jaag = routes()[0][1]
    start, n = 2 * RITME, 24             # vlak achter een tovenaar aan over de race
    t0 = (sum(w + len(p) for _, w, p, _ in uit) + 8) % RITME
    rij = []
    for i in range(n):
        plek_ = lambda d: jaag[(start + t0 + i + d) % RONDE]
        a = plek_(-1)
        a = (a[0], a[1] + 1.9, a[2])
        rij.append((*a, *kijk(a, plek_(2))))
    uit.append(("overworld", 8, rij, "race"))
    uit += rondleiding(naar)
    eind = (SPAWN[0], SPAWN[1] + OOG, SPAWN[2])
    uit.append(("overworld", 8, naar([(20, 88, 20), (13, 77, 24), (4, 69, 23), eind], 22, [(.5, 72, .5), (.5, 70, .5), (.5, eind[1], .5)]), "kies"))
    return uit


def rondleiding(naar):
    """Door de poort de Toversteeg in, bij elke winkel even naar binnen en tot slot de sterrentoren."""
    uit = [("overworld", 8, naar([(.5, G + 15, -15), (.5, G + 11, -30), (.5, G + 5.4, -47), (.5, G + 3.6, -56), (.5, G + 3.2, -64)], 22, [(.5, G + 5, -45), (.5, G + 4, -62), (.5, G + 4, -74), (.5, G + 6, -90)]), "steeg")]
    for w in S["steeg"]["winkels"]:          # door de deur naar binnen, met de blik op de winkelier en de toonbank
        q = lambda x, y, z: (lambda a: (a[0], G + y, a[1]))(D.waar(w["id"], x, z))
        uit.append(("overworld", 0, naar([q(1.5, 2.55, 1.5), q(1.5, 2.55, 0), q(.9, 2.65, -1.2), q(0, 2.8, -1.7)], 10, [q(.6, 2.5, -6), q(0, 2.5, -6), q(-.2, 2.6, -7)]), "winkel:" + w["id"]))
    uit.append(("overworld", 0, naar([(.5, G + 2.6, -71), (.5, G + 2.4, -76), (2.2, G + 3, -80.5)], 12, [(.5, G + 4, -87), (.5, G + 7.5, -87), (.5, G + 9, -87)]), "ster"))
    return uit


def gidsen():
    """Drie tovenaars die bij het begin vlak voor de camera uit het plein op duiken: per gids een plek per stap van de film."""
    wacht, eerste, tweede = shots()[0][1], len(shots()[0][2]), len(shots()[1][2])
    lijn = [(60, 124, 60), (45, 107, 45), (28, 95, 28)]
    tempo = sum(math.dist(a, b) for a, b in zip(lijn, lijn[1:])) / (eerste - 3)
    lijn += [(13, 87, 14), (-2, 84, 16), (-14, 88, 11), (-20, 97, -4), (-24, 110, -22), (-40, 118, -40)]
    p = spoor(lijn, round(sum(math.dist(a, b) for a, b in zip(lijn, lijn[1:])) / tempo))
    uit = []
    for voor, breed, hoog in ((4.6, 0, -2.6), (3.2, -3.2, -1.4), (3.2, 3.2, -2.2)):
        rij = []
        for i in range(wacht + eerste + tweede):
            s = max(0, min(len(p) - 2, max(0, i - wacht) * (1 + max(0, i - wacht) / 170) + voor))      # ze vliegen langzaam van de camera weg
            k, d = int(s), s - int(s)
            a, b = p[k], p[k + 1]
            yaw, pitch = kijk(a, b)
            h = math.radians(yaw)
            zij = breed * max(.25, min(1, abs(math.hypot(a[0], a[2]) - 38) / 14))       # tussen twee torens door is het smal
            rij.append((a[0] + (b[0] - a[0]) * d + zij * math.cos(h), a[1] + (b[1] - a[1]) * d + hoog, a[2] + (b[2] - a[2]) * d + zij * math.sin(h), yaw, pitch))
        uit.append(rij)
    return uit


def eiland():
    """Zwevend eiland in de Leegte voor de voorbeeldtoren; de bovenkant ligt op de hoogte van het plein."""
    t = Tekening(33)
    r = random.Random(33)

    def top(x, z, d, r):
        if abs(x) <= 2 and z > 9:
            return "purpur_pillar[axis=y]" if abs(x) == 2 else "end_stone_bricks"
        if max(abs(x), abs(z)) <= 13:
            return "end_stone_bricks"
        vlek = math.sin(x * .31 + 1) * math.cos(z * .27) + .6 * math.sin(x * .13 - z * .19 + 2) + .25 * r.random()
        return "end_stone" if d > .96 else "moss_block" if vlek > .5 else "amethyst_block" if vlek < -1.1 else "end_stone"
    rots(t, 0, G, 0, 29, 26, r, top, ["end_stone", "end_stone", "obsidian", "crying_obsidian"])
    for x, z, hoog, kleur in ((-21, 8, 7, "magenta"), (21, 4, 8, "light_blue"), (-18, -17, 8, "purple"), (18, -18, 7, "magenta"), (0, -23, 8, "light_blue"), (-13, 21, 6, "light_blue"), (14, 20, 6, "purple")):
        boompje(t, x, G + 1, z, hoog, kleur, r)
    for z in (16, 22):
        for x in (-4, 4):
            t.vul(x, G + 1, z, x, G + 3, z, "purpur_pillar[axis=y]"), t.zet(x, G + 4, z, "pearlescent_froglight[axis=y]"), t.zet(x, G + 5, z, "end_rod[facing=up]")
    for _ in range(40):
        h, a = r.uniform(0, 6.28), r.uniform(16, 25)
        x, z = round(a * math.cos(h)), round(a * math.sin(h))
        if abs(x) > 4 and (x, G + 1, z) not in t.b and t.b.get((x, G, z)):
            t.zet(x, G + 1, z, r.choice(["amethyst_cluster[facing=up]", "large_amethyst_bud[facing=up]", "allium", "chorus_flower"]))
    for i in range(9):
        h, a, s = math.radians(i * 40 + 17), r.uniform(44, 47), r.choice([3, 4])
        rots(t, round(a * math.cos(h)), G + r.randint(-14, 70), round(a * math.sin(h)), s, s + 3, r, lambda x, z, d, r: r.choice(["end_stone", "moss_block"]), ["end_stone", "obsidian"])
    return {(x + TX, y, z + TZ): b for (x, y, z), b in t.b.items()}


def binnen():
    """Alle blokken van de voorbeeldtoren: muren, spullen en machines op alle etages."""
    import machines as M
    import toren
    uit = {}
    for f in range(1, len(ETAGES) + 1):
        t = toren.etage(f, "purple", "magenta")
        for (x, z, k), maak in zip(M.PLEKKEN, M.MACHINES[f]):
            t.plak(maak(), k, x, 0, z)
        uit |= {(x + TX, y + G - 4 + toren.HOOG * (f - 1), z + TZ): str(b) for (x, y, z), b in t.b.items() if b != "air" and not str(b).startswith("light[")}
    return uit


def controle():
    """Niets vliegt door een toren, boom of baan, en de camera blijft binnen het geladen stuk."""
    vol = {q: b for q, (_, b) in B.controle().items() if b != "air"}
    bomen, rotsen = D.kap()[1], {q: b for q, b in eiland().items() if max(abs(q[0] - TX), abs(q[2] - TZ)) > 10} | binnen()
    toren = lambda x, z, ruim: any(abs(x - a) <= 12 + ruim and abs(z - c) <= 12 + ruim for a, c, _ in plein.TORENS[:8])

    steeg = {q for q, b in D.steeg().b.items() if b != "air" and not any(v in str(b) for v in ("carpet", "light[", "pressure_plate", "candle"))}

    def vrij(wereld, q, ruim, wat):
        x, y, z = q[:3]
        blok = lambda dx, dy, dz: (math.floor(x + dx), math.floor(y + dy), math.floor(z + dz))
        rondom = [blok(dx, dy, dz) for dx in (-ruim, 0, ruim) for dy in (-ruim, 0, ruim) for dz in (-ruim, 0, ruim)]
        if wereld == "overworld":
            assert max(abs(x), abs(z)) < (98 if wat[0] == "camera" else 63), (wat, q)           # de camera neemt zijn kijker mee, dus daar is het land geladen
            raak = [v for v in rondom if v in steeg]
            assert not raak, ("door de steeg", wat, q, raak[:3])
            assert not toren(x - .5, z - .5, ruim), ("door een toren", wat, q)
            assert not any(v in vol or v in bomen for v in rondom), ("door een baan of boom", wat, q)
            assert not (math.hypot(x, z) < 12 and abs(z) < 4 and y < 88), ("door de poort", wat, q)
        else:
            assert max(abs(x - TX), abs(z - TZ)) < 47, (wat, q)
            raak = [(v, rotsen[v]) for v in rondom if v in rotsen]
            assert not raak, ("door iets heen", wat, q, raak[:3])
    for i, (wereld, rij) in enumerate([*vliegers(), *(("overworld", r + r[-2::-1]) for r in gidsen())]):
        for a, b in zip(rij, rij[1:] + rij[:1]):
            for s in range(5):
                vrij(wereld, [a[k] + (b[k] - a[k]) * s / 5 for k in range(3)], 1, ("tovenaar", i))
    for nr, (wereld, _, rij, naam) in enumerate(shots()):
        for a, b in zip(rij, rij[1:]):
            for s in range(5):
                vrij(wereld, [a[k] + (b[k] - a[k]) * s / 5 for k in range(3)], .3, ("camera", naam))
    return sum(w + len(r) for _, w, r, _ in shots())


if __name__ == "__main__":
    n = controle()
    print(f"{n} stappen, {n * STAP / 20:.0f} seconden, {len(vliegers())} tovenaars")
