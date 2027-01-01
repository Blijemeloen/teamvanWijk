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


def simuleer(etage, volgende_prijs, strategie="normaal", start=0.0, extra=0.0, band=17):
    """Speelt een etage uit. Geeft (seconden, langste wachttijd, lijst aankopen)."""
    n, geld, t = [1, 0, 0, 0, 0, 0], start, float(band)
    langste, lijst, vorige = 0, [], 0.0
    while True:
        open_ = next((i for i in range(1, 6) if not n[i]), None)
        doel = (prijs(etage["machines"][open_], 0), open_) if open_ else (volgende_prijs, 6)
        ups = [(prijs(etage["machines"][i], n[i]), i) for i in range(6) if 0 < n[i] < 5]
        inkomen = per_seconde(etage, n) + extra
        keuze = doel
        if strategie == "normaal":
            if ups and min(ups)[0] < doel[0] / 2:
                keuze = min(ups)
        else:  # perfect: koop een upgrade zodra die het doel eerder bereikbaar maakt
            beste = max(0, doel[0] - geld) / inkomen
            for p, i in ups:
                m = n[:]
                m[i] += 1
                w = max(0, p - geld) / inkomen
                over = geld + w * inkomen - p
                tot = w + max(0, doel[0] - over) / (per_seconde(etage, m) + extra)
                if tot < beste:
                    beste, keuze = tot, (p, i)
        wacht = max(0, keuze[0] - geld) / inkomen
        t += wacht
        geld += wacht * inkomen - keuze[0]
        langste = max(langste, t - vorige)
        vorige = t
        lijst.append((t, keuze[1]))
        if keuze[1] == 6:
            return t, langste, lijst
        n[keuze[1]] += 1


if __name__ == "__main__":
    for nr, e in enumerate(ETAGES, 1):
        if not e["klaar"]:
            continue
        doel = ETAGES[nr]["prijs"]
        for s in ("normaal", "perfect"):
            t, langste, lijst = simuleer(e, doel, s)
            print(f"Etage {nr} {e['naam']:<12} {s:<8} {t / 60:5.1f} min (streef {e['streeftijd_minuten']}), "
                  f"langste wacht {langste / 60:.1f} min, eerste aankoop na {lijst[0][0]:.0f} s, {len(lijst)} aankopen")
