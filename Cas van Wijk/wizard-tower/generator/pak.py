"""Verzamelt alle functies en schrijft het datapack weg."""
import json
import math
import shutil

import eco
import plein
from bouwen import draai_xz
from toren import HOOG

T = eco.S["teksten"]
ETAGES = eco.ETAGES
KLAAR = [f for f, e in enumerate(ETAGES, 1) if e["klaar"]]
TORENS = range(1, 9)
NF = len(ETAGES)
BASIS_Y = plein.GROND - 4          # vloerblok van de kelder
OP, NEER = (4, 6), (0, 6)          # Zweefstenen (x, z), buiten de looproutes naar de machines
TMP = "wt.tmp"


def j(x):
    return json.dumps(x, ensure_ascii=False)


def snbt(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def kleur_int(argb):
    return argb - 2**32 if argb >= 2**31 else argb


GROEN, DONKER, PAARS = kleur_int(0xD0127A2E), kleur_int(0xB0101018), kleur_int(0xB0401A66)


def vloer_y(f):
    return BASIS_Y + HOOG * (f - 1)


def plek(t, x, y, z):
    """Torenmaat naar wereldmaat (blokmidden)."""
    tx, tz, r = plein.TORENS[t - 1]
    x, z = draai_xz(x, z, r)
    return f"{num(tx + x + .5)} {num(y)} {num(tz + z + .5)}"


def blok(t, x, y, z):
    tx, tz, r = plein.TORENS[t - 1]
    x, z = draai_xz(x, z, r)
    return f"{math.floor(tx + x)} {y} {math.floor(tz + z)}"


def num(v):
    v = round(v, 3)
    return str(int(v)) if v == int(v) else str(v)


def doos(t, straal, y, hoog):
    tx, tz, _ = plein.TORENS[t - 1]
    return f"x={tx - straal},y={y},z={tz - straal},dx={2 * straal},dy={hoog},dz={2 * straal}"


class Pak:
    def __init__(self):
        self.f = {}
        self.los = {}                        # andere bestanden van het datapack: pad -> inhoud

    def js(self, pad, inhoud):
        assert pad not in self.los, pad
        self.los[pad] = inhoud

    def zet(self, naam, regels):
        if isinstance(regels, str):
            regels = regels.strip().splitlines()
        assert naam not in self.f, naam
        regels = [r.strip().lstrip("$") for r in regels if r.strip()]
        self.f[naam] = ["$" + r if "$(" in r else r for r in regels]      # macroregels herkennen we zelf

    def schrijf(self, doel):
        if doel.exists():
            shutil.rmtree(doel)
        basis = doel / "data" / "wt" / "function"
        for naam, regels in self.f.items():
            p = basis / f"{naam}.mcfunction"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("\n".join(regels) + "\n", "utf-8")
        def js(pad, inhoud):
            p = doel / pad
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(inhoud, ensure_ascii=False, indent=1), "utf-8")
        js("pack.mcmeta", {"pack": {"min_format": 121, "max_format": 121, "description": T["titel"]},
                           # geen meldingen over recepten: die horen niet bij dit spel
                           "filter": {"block": [{"namespace": "minecraft", "path": "advancement/recipes/.*"}]}})
        js("data/minecraft/tags/function/load.json", {"values": ["wt:laad"]})
        js("data/minecraft/tags/function/tick.json", {"values": ["wt:tik"]})
        for pad, inhoud in self.los.items():
            js(pad, inhoud)
        js("data/wt/tags/block/knop.json", {"values": [
            "minecraft:light_weighted_pressure_plate", "minecraft:warped_pressure_plate"]})
        return sum(len(r) for r in self.f.values())
