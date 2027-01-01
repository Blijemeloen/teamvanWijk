"""Controleert alle blokken, voorwerpen, deeltjes en geluiden in pack/ tegen de officiële lijsten.

Gebruik: python3 tests/keur.py <map met blocks.json en registries.json>
"""
import json
import pathlib
import re
import sys

R = pathlib.Path(sys.argv[1])
B = json.loads((R / "blocks.json").read_text())
REG = json.loads((R / "registries.json").read_text())
lijst = lambda n: set(REG["minecraft:" + n]["entries"])
ITEM, DEEL, GELUID = lijst("item"), lijst("particle_type"), lijst("sound_event")
ns = lambda n: n if ":" in n else "minecraft:" + n
fout = set()


def blok(naam, staat, waar):
    b = B.get(ns(naam))
    if not b:
        return fout.add((waar, "blok", naam))
    for s, w in staat:
        if w not in b.get("properties", {}).get(s, []):
            fout.add((waar, "staat", f"{naam}[{s}={w}]"))


n = 0
for p in (pathlib.Path(__file__).resolve().parent.parent / "pack").rglob("*.mcfunction"):
    waar = p.name
    for r in set(p.read_text("utf-8").splitlines()):
        n += 1
        for m in re.finditer(r"(?:setblock \S+ \S+ \S+|fill \S+ \S+ \S+ \S+ \S+ \S+) ([a-z_:]+)(?:\[([^\]]*)\])?", r):
            blok(m[1], [x.split("=") for x in (m[2] or "").split(",") if x], waar)
        for m in re.finditer(r'block_state:\{id:"([^"]+)"(?:,properties:\{([^}]*)\})?', r):
            blok(m[1], [(a, b) for a, b in re.findall(r'(\w+):"([^"]*)"', m[2] or "")], waar)
        for m in re.finditer(r'[{,]item:\{id:"([^"]+)"|contents with ([a-z_]+)', r):
            if ns(m[1] or m[2]) not in ITEM:
                fout.add((waar, "voorwerp", m[1] or m[2]))
        for m in re.finditer(r"(?:^|run )particle ([a-z_]+)", r):
            if ns(m[1]) not in DEEL:
                fout.add((waar, "deeltje", m[1]))
        for m in re.finditer(r"(?:^|run )playsound ([a-z_.]+)", r):
            if ns(m[1]) not in GELUID:
                fout.add((waar, "geluid", m[1]))
for f in sorted({(s, w) for _, s, w in fout}):
    print("FOUT", *f, [a for a, s, w in fout if (s, w) == f][:2])
print(f"{n} regels bekeken, {len(fout)} fouten")
sys.exit(bool(fout))
