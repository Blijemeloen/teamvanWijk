"""Een Ding is een onderdeel van een versiering: een model op een vaste plek bij de toren, dat ook kan bewegen.

De klok #vkl loopt elke vijf tikken een stap, en #vk8 is dezelfde klok die steeds tot 8 telt. Uit die klokken weet elk Ding zelf in
welke stand het hoort te staan, dus er hoeft niets onthouden te worden en alles loopt gelijk, hoeveel torens er ook zijn.
Elke beweging heeft een nummer; dat staat bij het voorwerp in de score wt.vb. Zo hoeft de server de voorwerpen zelf niet te lezen.
"""
import math


import feniksmodel
from beeld import rot
from bouwen import draai_xz
from pak import num
from straalvormen import kaal, mooi, vuur

STAP = 5                                     # tikken per stap van de klok
GEEN = "right_rotation:[0f,0f,0f,1f]"
KLOKKEN, NUMMERS = set(), {}                 # tot hoever er geteld wordt, en het nummer van elke beweging


def klok(n):
    KLOKKEN.add(n)
    return f"#vk{n} wt.sys"


def quat(m):
    """Draaimatrix naar quaternion (x, y, z, w)."""
    w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    if w > .01:
        return (m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w), w
    i = max(range(3), key=lambda k: m[k, k])
    a, b = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(0, 1 + m[i, i] - m[a, a] - m[b, b])) * 2
    q = [0.0, 0.0, 0.0, (m[b, a] - m[a, b]) / s]
    q[i], q[a], q[b] = s / 4, (m[a, i] + m[i, a]) / s, (m[b, i] + m[i, b]) / s
    return tuple(q)


rij = lambda v, c=3: "[" + ",".join(f"{num(round(float(q), c) + 0.0)}f" for q in v) + "]"


class Ding:
    """plek = waar hij staat (vanaf het midden van de toren), kant = draaiing in graden, schaal = vergroting.

    beweeg = (tikken per stand, [((x, y, z) graden, (x, y, z) verschuiving, eventueel (x, y, z) rek), ...]): hij glijdt van stand naar stand.
    snel = hij springt van stand naar stand. rond = graden per halve seconde om zijn plek heen, arm = hoe ver hij daar vandaan
    hangt: zo vliegt hij rondjes (kant is dan de plek in de kring). stand = vaste kanteling.
    los = het gewone Minecraft-voorwerp dat je zonder texture pack ziet, en maat = hoe groot dat dan is;
    of een rijtje van meer voorwerpen: (voorwerp, plek, maat).
    rook = deeltjes die er steeds uitkomen; {0} is de plek (rookplek, in maten van het model).
    fel = standen waarin hij vuur spuwt, knal = (stand, regels) voor een geluid, praat = de naam van wie er iets roept,
    gang = eigen naam voor de beweging als twee dingen hetzelfde model hebben.
    dak = de plek telt vanaf het dak, dus hij gaat mee omhoog als de toren groeit.
    """

    def __init__(self, naam, beeld, plek, kant=0, schaal=1.0, los=None, maat=1.0, beweeg=None, rond=0, arm=(0, 0, 0), rook=(), rookplek=(0, 0, 0), fel=None, dak=False, stand=(0, 0, 0), snel=False, knal=None, praat=None, gang=None):
        self.naam, self.beeld, self.plek, self.kant, self.schaal, self.los, self.maat = naam, beeld, plek, kant, schaal, los, maat
        self.beweeg, self.rond, self.arm, self.rook, self.rookplek, self.fel, self.dak, self.stand = beweeg, rond, arm, rook, rookplek, fel, dak, stand
        self.snel, self.knal, self.praat, self.gang = snel, knal, praat, gang or naam
        assert not beweeg or beweeg[0] % STAP == 0

    def groter(self, f, om):
        """Maak hem f keer zo groot, gerekend vanaf het punt om."""
        keer = lambda p: tuple(q * f for q in p)
        self.plek, self.arm, self.schaal, self.maat = tuple(o + (p - o) * f for p, o in zip(self.plek, om)), keer(self.arm), self.schaal * f, self.maat * f
        if self.beweeg:
            self.beweeg = self.beweeg[0], [(st[0], keer(st[1]), *st[2:]) for st in self.beweeg[1]]
        return self

    # ── neerzetten ──
    def vorm(self, nr):
        st = self.beweeg[1][nr % len(self.beweeg[1])] if self.beweeg else ((0, 0, 0), (0, 0, 0))
        m, s = rot(*self.stand) @ rot(*st[0]), self.beeld.schaal * self.schaal
        rek = st[2] if len(st) > 2 else (1, 1, 1)
        return f"transformation:{{translation:{rij([a + b for a, b in zip(self.arm, st[1])])},scale:{rij([s * q for q in rek])},left_rotation:{rij(quat(m), 4)},{GEEN}}}"

    def zet(self, r, soort, wat, extra=""):
        x, z = draai_xz(self.plek[0], self.plek[2], r)
        yaw = (90 * r + (self.kant if self.rond else -self.kant)) % 360
        leeft = f',"wt.vb"],data:{{n:{NUMMERS.setdefault(soort, len(NUMMERS) + 1)}}}' if soort else "]"
        gelijk = "teleport_duration:10," if self.rond else ""
        return f'summon item_display ~{num(round(x, 3))} ~{num(round(self.plek[1], 3))} ~{num(round(z, 3))} {{Tags:["wt.vnieuw"{leeft},Rotation:[{num(round(yaw, 2))}f,0f],{gelijk}view_range:{2.5 if self.dak else 1.5}f,brightness:{{sky:15,block:9}},{wat}{extra}}}'

    def neer(self, r):
        """De regels die hem bij een toren met draaiing r neerzetten."""
        uit = [self.zet(r, self.gang if self.leeft() else "", mooi("v_" + self.naam) + "," + self.vorm(0))]
        for los, plek, maat in self.gewoon():
            uit.append(self.zet(r, f"rond{self.rond}" if self.rond else "", kaal(los) + f",transformation:{{translation:{rij([a + b for a, b in zip(self.arm, plek)])},scale:{rij([maat] * 3)},left_rotation:[0f,0f,0f,1f],{GEEN}}}"))
        return uit

    def gewoon(self):
        """Wat je zonder texture pack ziet."""
        return [(self.los, (0, 0, 0), self.maat)] if isinstance(self.los, str) else self.los or []

    # ── bewegen ──
    def leeft(self):
        return bool(self.beweeg or self.rond or self.rook)

    def regels(self):
        """Wordt elke stap van de klok uitgevoerd door het voorwerp zelf, op zijn eigen plek en kijkrichting."""
        uit, hier = [], lambda p: " ".join(f"^{num(round(a + b * self.schaal, 2))}" for a, b in zip(self.arm, p))
        if self.rond or self.rook:
            plekken = [hier(p) for p in (self.rookplek if isinstance(self.rookplek[0], tuple) else (self.rookplek,))]
            uit += ([draai(self.rond)] if self.rond else []) + [f"execute if score {klok(2)} matches 0 run " + r.format(*plekken, *plekken) for r in self.rook]
        if self.beweeg:
            tikken, standen = self.beweeg
            n, s = len(standen), tikken // STAP
            k = klok(n * s)
            for i in range(n):
                volgende = (i + 1) % n
                if standen[i] == standen[volgende]:
                    continue
                if self.snel:
                    uit.append(f"execute if score {k} matches {volgende * s} run data merge entity @s {{{self.vorm(volgende)}}}")
                else:
                    uit.append(f"execute if score {k} matches {i * s} run data merge entity @s {{start_interpolation:0,interpolation_duration:{tikken},{self.vorm(volgende)}}}")
            if self.fel:
                uit.append(f"execute if score {k} matches {self.fel[0] * s}..{(self.fel[-1] + 1) * s - 1} positioned {hier(self.rookplek)} run function wt:versier/spuw{'_groot' if self.dak else ''}")
                uit.append(f"execute if score {k} matches {self.fel[0] * s} run playsound entity.blaze.shoot block @a[distance=..28] ~ ~ ~ .7 .6")
            if self.knal:
                uit += [f"execute if score {k} matches {self.knal[0] * s} run " + r for r in self.knal[1]]
            if self.praat:
                uit.append(f"execute if score {k} matches 0 run function wt:versier/praat_{self.praat}")
        return uit


def draai(graden):
    return f"execute if score {klok(2)} matches 0 run rotate @s ~{num(graden)} ~"


class Veerdeel(Ding):
    """Een onderdeel van de grote vuurvogel; het model is dat van de feniks die je als familiar kunt vinden."""

    def __init__(self, nr, deel, schaal, plek, straal, rond, rook=()):
        echt = nr < 6                        # de rest zie je alleen zonder texture pack; die delen vliegen mee maar klapperen niet
        super().__init__(f"vuurvogel{nr}", None, plek, 0, schaal, rond=rond, arm=(straal, 0, 0), rook=rook, rookplek=(0, 0, -.9), dak=True, beweeg=(10, [0, 1, 2, 3]) if echt else None, gang=None if echt else f"rond{rond}")
        self.deel = deel

    def vorm(self, nr):
        return feniksmodel.zet(self.deel, nr, self.schaal, self.arm)

    def neer(self, r):
        return [self.zet(r, self.gang, self.deel[1] + "," + self.vorm(0))]


def vuurvogel():
    grof = [d for n, d in enumerate(feniksmodel.DELEN) if n < 6 or min(d[3]) >= .025 and sorted(d[3])[1] > .09]
    rook = [vuur("{0}", .7, 6, 3), "particle lava {0} .3 .2 .3 0 1"]
    return [Veerdeel(n, d, 5.0, (0, 16, 0), 11, 9, [r.replace("{", "{{").replace("}", "}}").replace("{{0}}", "{0}") for r in rook] if n == 0 else ()) for n, d in enumerate(grof)]
