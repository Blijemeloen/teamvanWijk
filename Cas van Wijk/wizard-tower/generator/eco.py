"""Economie: getallen, prijzen en de simulator. Los te draaien: python3 generator/eco.py"""
import pathlib
import tomllib
from fractions import Fraction

MAP = pathlib.Path(__file__).resolve().parent.parent
S = tomllib.loads((MAP / "instellingen.toml").read_text("utf-8"))
ALG = S["algemeen"]
ETAGES = S["etages"]
ASC = [{"naam": "", "bonus": 1, "prijs_keer": 1}] + S["ascensie"]      # 0 = nog nooit opnieuw begonnen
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


def bonus(asc):
    return Fraction(str(ASC[asc]["bonus"]))


def waarde(etage, niveaus, asc=0):
    w = Fraction(str(etage["machines"][0]["waarde"])) * bonus(asc)
    for m, n in zip(etage["machines"][1:], niveaus[1:]):
        w *= factor(m, n)
    return int(w)


def prijs(machine, niveau, asc=0):
    """Prijs om van dit niveau naar het volgende te gaan; None bij maximaal."""
    return int(([machine["prijs"]] + machine["upgrades"])[niveau] * ASC[asc]["prijs_keer"]) if niveau < 5 else None


def prijs_etage(f, asc=0):
    """Prijs van de Zweefsteen die etage f opent."""
    return int(ETAGES[f - 1]["prijs"] * ASC[asc]["prijs_keer"])


def poortdoelen():
    """Doelen van de Grote Poort, elk hoger dan het vorige; het laatste blijft daarna staan."""
    d, uit = S["poort"]["eerste_doel"], []
    while d < 10**18:
        uit.append(int(d))
        d *= S["poort"]["doel_keer"]
    return uit + [10**18]


def per_seconde(etage, niveaus, asc=0):
    w = waarde(etage, niveaus, asc)
    if niveaus[5]:
        w *= 1 + ALG["regenboog_kans"] / 100 * (ALG["regenboog_keer"] - 1)
    return w * 20 / etage["bron_ticks"][niveaus[0] - 1]


def simuleer(strategie="normaal", band=17, asc=0, samen=0, poort=None):
    """Speelt de hele toren uit, van kelder tot en met alles op de laatste etage.

    Normale speler: koopt steeds de goedkoopste upgrade als die minder kost dan de helft van de
    volgende machine, en anders de volgende machine. Geeft een lijst van aankopen als
    (seconde, wachttijd, etage, machine, nieuw niveau, prijs, inkomen per seconde).
    Machine 6 is de Zweefsteen naar de volgende etage. Andere speelstijl: "zuinig".
    asc = hoe vaak deze speler al opnieuw is begonnen. Met samen = aantal spelers vult de groep ook de
    Grote Poort, zodra een vol doel ieder hoogstens drie kwartier inkomen kost. De stand staat in poort.
    """
    n = [[1, 0, 0, 0, 0, 0]]
    geld, t, lijst = float(ALG["startmunten"]), float(band), []
    poort = poort if poort is not None else {"vol": 0, "dubbel": 0.0, "klok": 0.0}
    doelen = poortdoelen()
    while True:
        f = len(n) - 1
        e = ETAGES[f]
        vrij = next((i for i in range(1, 6) if not n[f][i]), None)
        doel = None
        if vrij:
            doel = (prijs(e["machines"][vrij], 0, asc), f, vrij)
        elif f + 1 < len(ETAGES):
            doel = (prijs_etage(f + 2, asc), f, 6)
        ups = [(prijs(ETAGES[g]["machines"][i], n[g][i], asc), g, i) for g in range(f + 1) for i in range(6) if 0 < n[g][i] < 5]
        inkomen = sum(per_seconde(ETAGES[g], n[g], asc) for g in range(f + 1))
        keuze = doel
        if strategie == "normaal":
            if ups and (not doel or min(ups)[0] < doel[0] / 2):
                keuze = min(ups)
        elif strategie == "zuinig":          # koopt altijd het goedkoopste wat er ligt
            keuze = min(ups + ([doel] if doel else []), default=None)
        if keuze is None:
            poort["klok"] += t
            return lijst
        p, g, i = keuze
        wacht = 0.0
        while True:
            nu = poort["klok"] + t
            dubbel = poort["dubbel"] - nu    # zolang geeft de poort nog twee keer zoveel geld
            deel = doelen[min(poort["vol"], len(doelen) - 1)] / samen if samen else None
            if deel and dubbel <= 0 and deel <= 2700 * inkomen and geld >= deel:
                geld -= deel
                poort["vol"] += 1
                poort["dubbel"] = nu + S["poort"]["minuten"] * 60
                continue
            wens = max(p, deel) if deel and dubbel <= 0 and deel <= 2700 * inkomen else p
            if geld >= wens:
                break
            stap = (wens - geld) / (inkomen * (2 if dubbel > 0 else 1))
            stap = min(stap, dubbel) if dubbel > 0 else stap
            t, wacht, geld = t + stap, wacht + stap, geld + stap * inkomen * (2 if dubbel > 0 else 1) + 1e-9 * p
        geld -= p
        niveau = n[g][i] + 1 if i < 6 else 1
        lijst.append((t, wacht, g + 1, i, niveau, p, inkomen))
        if i < 6:
            n[g][i] = niveau
        else:
            n.append([1, 0, 0, 0, 0, 0])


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


def verslag_ascensie():
    print("\nOpnieuw beginnen     bonus  prijzen     duur  langste wacht  inkomen vlak voor de laatste upgrade")
    for a in range(len(ASC)):
        lijst = simuleer(asc=a)
        print(f"{a} {ASC[a]['naam'] or 'eerste toren':<17} x{toon_factor(bonus(a)):<5} x{ASC[a]['prijs_keer']:<7} {lijst[-1][0] / 3600:5.2f} u  {max(r[1] for r in lijst) / 60:8.1f} min  {toon(int(lijst[-1][6])):>13} per seconde")
    print("\nMet de Grote Poort erbij (groep die hem steeds samen vult):")
    for samen in (0, 1, 4, 8):
        stand, uren = {"vol": 0, "dubbel": 0.0, "klok": 0.0}, []
        for a in range(len(ASC)):
            uren.append(simuleer(asc=a, samen=samen, poort=stand)[-1][0] / 3600)
        print(f"{samen} spelers: " + " + ".join(f"{u:.1f}" for u in uren) + f" = {sum(uren):.1f} uur, poort {stand['vol']} keer vol")


def verslag_eindmachine():
    """De prijs is per bouwer, dus alleen of met acht: de groep doet er samen even lang over."""
    per = sum(per_seconde(e, [5] * 6, len(ASC) - 1) for e in ETAGES)
    print(f"\nEindmachine (elke bouwer verdient {toon(int(per))} per seconde)")
    som = 0
    for i, d in enumerate(S["leegte"]["delen"], 1):
        som += d["prijs"]
        print(f"  {i:2} {d['naam']:<18} {toon(d['prijs']):>10} voor 1, {toon(d['prijs'] * 4):>11} voor 4, {toon(d['prijs'] * 8):>11} voor 8  {d['prijs'] / per / 3600:4.1f} uur, samen {som / per / 3600:4.1f}")


def verslag_winkels():
    """Hoe lang moet je spelen voor iets uit de winkels? Gerekend voor wie gewoon aan zijn toren bouwt en op het beste moment begint te sparen."""
    lijn, begin, winkels = [], 0.0, ("versieringen", "stralen", "hoeden", "gewaden", "bezems", "stokken", "spreuken")
    for a in range(len(ASC)):
        lijst = simuleer(asc=a)
        lijn += [(begin + r[0], r[6]) for r in lijst]
        begin += lijst[-1][0]
    print("\nWinkels              prijs  op zijn vroegst na (sparen telt mee)")
    for soort in winkels:
        for d in sorted((d for d in S[soort] if d["prijs"] > 0), key=lambda d: d["prijs"]):
            klaar, start = min((tijd + d["prijs"] / per, tijd) for tijd, per in lijn)
            print(f"  {soort:<13} {d['naam']:<24} {toon(d['prijs']):>12}  {klaar / 3600:5.1f} uur spelen, waarvan {(klaar - start) / 60:4.0f} min sparen  {d.get('soort', '')}")
    # iemand die echt alles wil: koopt een ding zodra hij er hoogstens een half uur voor hoeft te sparen, en bouwt ondertussen verder
    nog, extra, grens = sorted((d["prijs"], s, d["naam"]) for s in winkels for d in S[s] if d["prijs"] > 0), 0.0, [10, 20, 30, 40, 50, 60, 70, 80]
    alles = len(nog)
    print(f"\nWie alles wil hebben ({alles} dingen), heeft er na")
    for tijd, per in lijn:
        while nog and nog[0][0] <= per * 1800:
            extra += nog.pop(0)[0] / per
        while grens and tijd + extra >= grens[0] * 3600:
            print(f"  {grens.pop(0):3} uur: {alles - len(nog)}")
    print(f"  {(tijd + extra) / 3600:3.0f} uur: {alles - len(nog)}; en na {(tijd + extra + sum(q[0] for q in nog) / per) / 3600:.0f} uur echt alles (zonder de Eindmachine)")


if __name__ == "__main__":
    verslag()
    verslag_ascensie()
    verslag_eindmachine()
    verslag_winkels()
