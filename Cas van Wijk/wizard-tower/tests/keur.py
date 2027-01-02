"""Controleert alle blokken, voorwerpen, deeltjes en geluiden in pack/ tegen de officiële lijsten, en of het texture pack compleet is.

Gebruik: python3 tests/keur.py <map met blocks.json en registries.json>
"""
import json
import pathlib
import re
import struct
import sys
import zipfile

MAP = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MAP / "generator"))
import waren

R = pathlib.Path(sys.argv[1])
B = json.loads((R / "blocks.json").read_text())
REG = json.loads((R / "registries.json").read_text())
lijst = lambda n: set(REG["minecraft:" + n]["entries"])
ITEM, DEEL, GELUID = lijst("item"), lijst("particle_type"), lijst("sound_event")
ns = lambda n: n if ":" in n else "minecraft:" + n
fout = set()


INVUL = {m for f in (MAP / "pack/data/wt/function/kaart").rglob("*.mcfunction") for m in re.findall(r'blok:"([a-z_]+)"', f.read_text("utf-8"))}


def blok(naam, staat, waar):
    if "$(blok)" in naam:                    # wordt pas in het spel ingevuld: kijk elke kleur na
        assert INVUL, "geen kleuren gevonden om in te vullen"
        for kleur in INVUL:
            blok(naam.replace("$(blok)", kleur), staat, waar)
        return
    b = B.get(ns(naam))
    if not b:
        return fout.add((waar, "blok", naam))
    for s, w in staat:
        if w not in b.get("properties", {}).get(s, []):
            fout.add((waar, "staat", f"{naam}[{s}={w}]"))


n = 0
BASIS = MAP / "pack" / "data" / "wt" / "function"
FUNCTIES = {str(p.relative_to(BASIS))[:-11] for p in BASIS.rglob("*.mcfunction")}
for p in (MAP / "pack").rglob("*.mcfunction"):
    waar = p.name
    for naam in set(re.findall(r"function wt:([a-z0-9_/$()]+)", p.read_text("utf-8"))):        # $(..) wordt pas in het spel ingevuld
        vorm = re.compile(re.sub(r"\\\$\\\([a-z0-9_]+\\\)", "[a-z0-9_]+", re.escape(naam)))
        if not (naam in FUNCTIES if "$(" not in naam else any(vorm.fullmatch(q) for q in FUNCTIES)):
            fout.add((waar, "functie", naam))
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
# texture pack: elk eigen plaatje en model bestaat, alles wat te koop is heeft er een, en de maten kloppen
with zipfile.ZipFile(MAP / "oplevering" / "Wizard_Tower_texturepack.zip") as z:
    namen = set(z.namelist())
    alles = {q: z.read(q).decode() for q in namen if q.endswith((".json", ".mcmeta"))}
    for q, tekst in alles.items():
        json.loads(tekst)
        for soort, naam in re.findall(r'"(model|[a-z0-9_]+)": ?"wt:([^"]+)"', tekst):
            pad = f"assets/wt/models/{naam}.json" if soort in ("model", "parent") else f"assets/wt/textures/{naam.removesuffix('.png')}.png"
            if pad not in namen:
                fout.add((q, "ontbreekt", pad))
        if q.startswith("assets/minecraft/items/") and ns(pathlib.Path(q).stem) not in ITEM:
            fout.add((q, "voorwerp", q))
    for q, tekst in alles.items():           # een model mag geen plaatjes van voorwerpen en blokken door elkaar gebruiken
        if q.startswith("assets/wt/models/item/") and '"elements"' in tekst and "wt:item/" in tekst and re.search(r'"[^"]+": ?"(minecraft|wt):block/', tekst):
            fout.add((q, "plaatjes door elkaar", q))
        for e in json.loads(tekst).get("elements", []) if "/models/" in q else []:
            if not all(-16 <= v <= 32 for v in e["from"] + e["to"]):
                fout.add((q, "model te groot", q))
    merkjes = set(re.findall(r'"when": ?"(wt_[a-z0-9_]+)"', "".join(alles.values())))
    for soort in ("hoed", "stok", "gewaad"):
        for i in range(1, len(waren.SOORTEN[soort][0]) + 1):
            if f"wt_{soort}{i}" not in merkjes:
                fout.add(("texture pack", "geen eigen uiterlijk", f"{soort} {i}"))
    for soort, l in waren.PLAAT.items():
        for q in l:
            if f"assets/minecraft/textures/item/{q}.png" not in namen:
                fout.add(("texture pack", "geen plaatje", f"{soort} {q}"))
    for q in namen:
        if q.endswith(".png"):
            b, h = struct.unpack(">II", z.read(q)[16:24])
            if "/textures/block/" in q and (h % b or h > b and q + ".mcmeta" not in namen):
                fout.add((q, "maat", f"{b}x{h}"))
# elk merkje dat het spel gebruikt moet in het texture pack bestaan ("niets" en "knal_uit" zijn met opzet onzichtbaar)
gebruikt = {m for f in (MAP / "pack").rglob("*.mcfunction") for m in re.findall(r'"(wt_[a-z0-9_]+)"', f.read_text("utf-8"))}
for q in sorted(gebruikt - merkjes - {"wt_niets", "wt_knal_uit"}):
    fout.add(("texture pack", "merkje zonder uiterlijk", q))
for blok in {m for f in (MAP / "pack").rglob("*.mcfunction") for m in re.findall(r'id:"minecraft:([a-z_]+)",count:1,components:\{"minecraft:custom_model_data":\{strings:\["wt_kaal"', f.read_text("utf-8"))}:
    if "wt_kaal" not in alles.get(f"assets/minecraft/items/{blok}.json", ""):
        fout.add(("texture pack", "verdwijnt niet met het pack", blok))
# rekenen met een vast getal (#4) dat nergens gezet wordt, telt stilletjes als nul
tekst = "\n".join(f.read_text() for f in (MAP / "pack").rglob("*.mcfunction"))
for c in sorted(set(re.findall(r"= (#-?\d+) wt\.sys", tekst))):
    if f"scoreboard players set {c} wt.sys {c[1:]}\n" not in tekst:
        fout.add(("rekenen", "getal nooit gezet", c))
for f in sorted({(s, w) for _, s, w in fout}):
    print("FOUT", *f, [a for a, s, w in fout if (s, w) == f][:2])
print(f"{n} regels en {len(namen)} bestanden van het texture pack bekeken, {len(fout)} fouten")
sys.exit(bool(fout))
