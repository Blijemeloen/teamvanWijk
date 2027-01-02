"""Beeldhouwen: modellen voor het texture pack uit draaibare blokjes en vlakken, in gewone blokmaten.

Een Beeld kijkt naar +z, links is +x en y is omhoog. (0, 0, 0) is het draaipunt. Het spel staat modellen toe van hoogstens drie
blokken groot; een groter beeld maken we kleiner en laten we door het spel weer opblazen (zie `schaal`).
"""
import math
import random

import numpy as np

import stoffen

VAK = stoffen.VAK                            # pixels per vakje stof
RIJ = stoffen.RIJ                            # vakjes per rij in het grote plaatje
PLAATJE = "wt:item/stoffen"


def rot(x=0, y=0, z=0):
    """Draaiing in graden: eerst om x, dan om y, dan om z (net als Minecraft)."""
    a, b, c = (math.radians(v) for v in (x, y, z))
    rx = np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))))
    ry = np.array(((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b))))
    rz = np.array(((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1)))
    return rz @ ry @ rx


def hoeken(m):
    """De drie hoeken terug uit een draaimatrix."""
    b = math.asin(max(-1, min(1, -m[2, 0])))
    if abs(m[2, 0]) > .99999:
        return math.degrees(math.atan2(-m[1, 2], m[1, 1])), math.degrees(b), 0.0
    return math.degrees(math.atan2(m[2, 1], m[2, 2])), math.degrees(b), math.degrees(math.atan2(m[1, 0], m[0, 0]))


KEER = np.diag((-1.0, 1.0, -1.0))            # het spel zet een voorwerp achterstevoren neer
KANT = {"voor": ("north", 0, 1), "achter": ("south", 0, 1), "links": ("west", 2, 1), "rechts": ("east", 2, 1), "boven": ("up", 0, 2), "onder": ("down", 0, 2)}


class Beeld:
    def __init__(self, zaad=1, dicht=24, licht=0):
        self.delen, self.plaatjes, self.r, self.dicht, self.licht = [], {}, random.Random(zaad), dicht, licht
        self.stapel = [(np.zeros(3), np.eye(3))]

    # ── groepen: alles wat binnen `with b.groep(...)` gemaakt wordt zit daaraan vast ──
    def groep(self, plek=(0, 0, 0), x=0, y=0, z=0):
        beeld = self

        class G:
            def __enter__(self):
                p, m = beeld.stapel[-1]
                beeld.stapel.append((p + m @ np.array(plek, float), m @ rot(x, y, z)))

            def __exit__(self, *_):
                beeld.stapel.pop()
        return G()

    def plek(self, p):
        o, m = self.stapel[-1]
        return o + m @ np.array(p, float)

    def doos(self, midden, maat, stof, x=0, y=0, z=0, dicht=None, licht=None, recht=False, **kanten):
        """Blokje; kanten: voor=, achter=, links=, rechts=, boven=, onder= een andere stof, of None om weg te laten."""
        o, m = self.stapel[-1]
        vlak = {}
        for kant, (naam, a, b) in KANT.items():
            s = kanten.get(kant, stof)
            if s is None or min(maat[a], maat[b]) < .004:
                continue
            vlak[naam] = self.uit(s, maat[a], maat[b], dicht or self.dicht, recht)
        self.delen.append((o + m @ np.array(midden, float), np.array(maat, float), m @ rot(x, y, z), vlak, self.licht if licht is None else licht, True))

    def uit(self, stof, breed, hoog, dicht, recht=False):
        """Een willekeurig hapje uit de stof, zo groot als het vlak; recht = altijd vanaf de linkerkant."""
        n = stoffen.NR[stof]
        w, h = (min(VAK - 2, max(1.5, v * dicht)) for v in (breed, hoog))
        u, v = n % RIJ * VAK + (0 if recht else 1 + self.r.random() * (VAK - 2 - w)), n // RIJ * VAK + 1 + self.r.random() * (VAK - 2 - h)
        k = 16 / (VAK * RIJ)
        return {"uv": [round(q * k, 4) for q in (u, v, u + w, v + h)], "texture": "#0"}

    def vlak(self, midden, breed, hoog, plaatje=None, x=0, y=0, z=0, licht=None, uv=(0, 0, 16, 16), stof=None, tint=None, schaduw=False):
        """Plat vel van twee kanten, met zijn gezicht naar +z. plaatje = naam van een eigen plaatje, of stof = uit het grote plaatje."""
        o, m = self.stapel[-1]
        if plaatje:
            sleutel = self.plaatjes.setdefault(plaatje, f"p{len(self.plaatjes)}")
            f = {"uv": [round(q, 4) for q in uv], "texture": "#" + sleutel}
        else:
            f = self.uit(stof, breed, hoog, self.dicht)
        f |= {"tintindex": tint} if tint is not None else {}
        a, b, c, d = f["uv"]
        self.delen.append((o + m @ np.array(midden, float), np.array((breed, hoog, 0.0)), m @ rot(x, y, z), {"north": f, "south": {**f, "uv": [c, b, a, d]}}, self.licht if licht is None else licht, schaduw))

    def rond(self, midden, straal, hoog, stof, as_="y", n=8, x=0, y=0, z=0, licht=None, dicht=None, top=None):
        """Zuil met n zijden (n = 8 of 12), gemaakt van gedraaide blokjes."""
        zij = 2 * straal * math.tan(math.pi / n)
        with self.groep(midden, x, y, z):
            with self.groep((0, 0, 0), x=90 * (as_ == "z"), z=90 * (as_ == "x")):
                for i in range(n // 2):
                    self.doos((0, 0, 0), (2 * straal, hoog - .0016 * i * min(1, straal * 2), zij), stof, y=360 / n * i, licht=licht, dicht=dicht, voor=None, achter=None, boven=top or stof, onder=top or stof)

    def kegel(self, midden, onder, boven, hoog, stof, stappen=6, n=8, licht=None, macht=1.0):
        """Taps toelopende stapel van zuilen."""
        for i in range(stappen):
            f = (i + .5) / stappen
            self.rond((midden[0], midden[1] + hoog * f, midden[2]), onder + (boven - onder) * f ** macht, hoog / stappen * 1.02, stof, n=n, licht=licht)

    def bol(self, midden, straal, stof, rek=(1, 1, 1), lagen=6, n=8, licht=None, dicht=None):
        """Bol van schijven; rek maakt er een ei of een buik van."""
        for i in range(lagen):
            a, b = (-1 + 2 * (i + q) / lagen for q in (0, 1))
            r = math.sqrt(max(.05, 1 - ((a + b) / 2) ** 2))
            zij = 2 * straal * r * math.tan(math.pi / n)
            for k in range(n // 2):
                h = math.pi * 2 / n * k
                lang = math.hypot(math.cos(h) * rek[0], math.sin(h) * rek[2])
                dwars = math.hypot(math.sin(h) * rek[0], math.cos(h) * rek[2])
                self.doos((midden[0], midden[1] + straal * rek[1] * (a + b) / 2, midden[2]), (2 * straal * r * lang, straal * rek[1] * (b - a) * 1.01 - .0012 * k, zij * dwars), stof, y=-math.degrees(h), licht=licht, dicht=dicht, voor=None, achter=None)

    def pad(self, punten, dik, stof, eind=None, n=4, licht=None, **k):
        """Gebogen tak, staart of slang langs een rij punten; loopt van dik naar eind."""
        eind = dik if eind is None else eind
        for i, (a, b) in enumerate(zip(punten, punten[1:])):
            a, b = np.array(a, float), np.array(b, float)
            d = b - a
            lang = float(np.linalg.norm(d))
            r = dik + (eind - dik) * (i + .5) / (len(punten) - 1)
            om = -math.degrees(math.asin(max(-1, min(1, d[1] / lang))))
            yaw = math.degrees(math.atan2(d[0], d[2]))
            with self.groep((a + b) / 2, 0, yaw, 0):
                with self.groep((0, 0, 0), om):
                    for q in range(n // 4):
                        self.doos((0, 0, 0), (r * 2, r * 2, lang + r * 1.1), stof, z=45 * q, licht=licht, **k)

    # ── klaar ──
    def grens(self):
        uit = []
        for c, maat, m, *_ in self.delen:
            uit.append(np.abs(c) + maat.max() * .5)          # ruim genomen: ook het blokje zelf moet erin passen
        return float(np.max(uit))

    @property
    def schaal(self):
        """Zo veel keer groter moet het spel het model neerzetten."""
        return max(.25, math.ceil(self.grens() / 1.49 * 100) / 100)

    def json(self):
        k, uit = 16 / self.schaal, []
        for c, maat, m, vlak, licht, schaduw in self.delen:
            c, m = KEER @ c * k + 8, KEER @ m @ KEER
            h = maat * k / 2
            x, y, z = (round(v, 2) + 0.0 for v in hoeken(m))
            e = {"from": [round(v, 3) for v in c - h], "to": [round(v, 3) for v in c + h], "faces": vlak}
            if x or y or z:
                e["rotation"] = {"origin": [round(v, 3) for v in c], "x": x, "y": y, "z": z}
            if licht:
                e["light_emission"] = licht
            if not schaduw:
                e["shade"] = False
            assert all(-16 <= v <= 32 for q in ("from", "to") for v in e[q]), e
            uit.append(e)
        return {"textures": {"0": PLAATJE, "particle": PLAATJE, **{s: f"wt:item/{p}" for p, s in self.plaatjes.items()}}, "elements": uit}
