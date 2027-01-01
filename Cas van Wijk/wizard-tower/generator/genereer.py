"""Maakt het datapack uit instellingen.toml. Gebruik: python3 generator/genereer.py"""
import zipfile

import getal
import spel
import torens
from eco import MAP
from pak import TORENS, Pak


def main():
    p = Pak()
    getal.maak(p)
    torens.gedeeld(p)
    for t in TORENS:
        torens.per_toren(p, t)
    spel.maak(p)
    doel = MAP / "pack"
    n = p.schrijf(doel)
    uit = MAP / "oplevering"
    uit.mkdir(exist_ok=True)
    with zipfile.ZipFile(uit / "Wizard_Tower_datapack.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(doel.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(doel))
    print(f"{len(p.f)} functies, {n} regels")


if __name__ == "__main__":
    main()
