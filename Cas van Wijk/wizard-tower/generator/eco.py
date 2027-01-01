"""Economie: getallen, prijzen en de simulator. Los te draaien: python3 generator/eco.py"""
import pathlib
import tomllib
from fractions import Fraction

MAP = pathlib.Path(__file__).resolve().parent.parent
S = tomllib.loads((MAP / "instellingen.toml").read_text("utf-8"))
ALG = S["algemeen"]
ETAGES = S["etages"]
MLD = 10**9


def toon(n):
    """Zelfde weergave als in het spel: 1.234.567 en vanaf een miljard 1,23 mld."""
    for grens, naam in ((10**18, "trln"), (10**15, "bld"), (10**12, "bln"), (10**9, "mld")):
        if n >= grens:
            return f"{n // grens},{n % grens * 100 // grens:02d} {naam}"
    return f"{n:,}".replace(",", ".")


def factor(machine, niveau):
    """Vermenigvuldiger van een machine op dit niveau (0 = niet gekocht)."""
    if niveau == 0:
        return Fraction(1)
    return Fraction(str(machine["waarde"])) * (100 + ALG["upgrade_procent"] * (niveau - 1)) / 100


def toon_factor(f):
    return f"{float(f):.2f}".rstrip("0").rstrip(".").replace(".", ",")


def waarde(etage, niveaus):
    w = Fraction(str(etage["machines"][0]["waarde"]))
    for m, n in zip(etage["machines"][1:], niveaus[1:]):
        w *= factor(m, n)
    return int(w)


def prijs(machine, niveau):
    """Prijs om van dit niveau naar het volgende te gaan; None bij maximaal."""
    return ([machine["prijs"]] + machine["upgrades"])[niveau] if niveau < 5 else None


def per_seconde(etage, niveaus):
    w = waarde(etage, niveaus)
    if niveaus[5]:
        w *= 1 + ALG["regenboog_kans"] / 100 * (ALG["regenboog_keer"] - 1)
    return w * 20 / etage["bron_ticks"][niveaus[0] - 1]


def simuleer(etages=None, strategie="normaal", bonus=1.0, band=17):
    """Speelt de hele toren uit, van kelder tot en met de laatste etage die klaar is.

    Normale speler: koopt steeds de goedkoopste upgrade als die minder kost dan de helft van de
    volgende machine, en anders de volgende machine. Geeft een lijst van aankopen als
    (seconde, wachttijd, etage, machine, nieuw niveau, prijs, inkomen per seconde).
    Machine 6 is de Zweefsteen naar de volgende etage. Andere speelstijl: "zuinig".
    """
    etages = etages or [e for e in ETAGES if e["klaar"]]
    n = [[1, 0, 0, 0, 0, 0]]
    geld, t, lijst = float(ALG["startmunten"]), float(band), []
    while True:
        f = len(n) - 1
        e = etages[f]
        vrij = next((i for i in range(1, 6) if not n[f][i]), None)
        doel = None
        if vrij:
            doel = (prijs(e["machines"][vrij], 0), f, vrij)
        elif f + 1 < len(ETAGES):
            doel = (ETAGES[f + 1]["prijs"], f, 6)
        ups = [(prijs(etages[g]["machines"][i], n[g][i]), g, i) for g in range(f + 1) for i in range(6) if 0 < n[g][i] < 5]
        inkomen = bonus * sum(per_seconde(etages[g], n[g]) for g in range(f + 1))
        keuze = doel
        if strategie == "normaal":
            if ups and (not doel or min(ups)[0] < doel[0] / 2):
                keuze = min(ups)
        elif strategie == "zuinig":          # koopt altijd het goedkoopste wat er ligt
            keuze = min(ups + ([doel] if doel else []), default=None)
        if keuze is None:
            return lijst
        p, g, i = keuze
        wacht = max(0.0, p - geld) / inkomen
        t += wacht
        geld += wacht * inkomen - p
        niveau = n[g][i] + 1 if i < 6 else 1
        lijst.append((t, wacht, g + 1, i, niveau, p, inkomen))
        if i < 6:
            n[g][i] = niveau
        elif f + 1 < len(etages):
            n.append([1, 0, 0, 0, 0, 0])
        else:
            return lijst


def per_etage(lijst):
    """Verdeelt de aankopen over de etages: een etage duurt tot de volgende gekocht is."""
    uit, begin, f, groep = [], 0.0, 1, []
    for r in lijst:
        groep.append(r)
        if r[3] == 6:
            uit.append((f, r[0] - begin, groep))
            begin, f, groep = r[0], f + 1, []
    if groep:
        uit.append((f, groep[-1][0] - begin, groep))
    return uit


def verslag():
    for s in ("normaal", "zuinig"):
        lijst = simuleer(strategie=s)
        print(f"\nSpeelstijl: {s}, eerste aankoop na {lijst[0][0]:.0f} s")
        print("etage              duur   streef  verschil  langste wacht  aankopen  duurste prijs  inkomen per seconde")
        for f, duur, groep in per_etage(lijst):
            e = ETAGES[f - 1]
            st = e["streeftijd_minuten"]
            print(f"{f} {e['naam']:<15} {duur / 3600:5.2f} u {st / 60:5.2f} u  {100 * (duur / 60 / st - 1):+6.1f}%  {max(r[1] for r in groep) / 60:8.1f} min"
                  f"  {len(groep):8}  {toon(max(r[5] for r in groep)):>13}  {toon(int(groep[-1][6])):>13}")
        print(f"samen {lijst[-1][0] / 3600:.1f} uur")


if __name__ == "__main__":
    verslag()
