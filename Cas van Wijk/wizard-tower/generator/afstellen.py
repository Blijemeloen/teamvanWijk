"""Zoekt prijzen voor etage 2 en hoger bij de streeftijden en drukt ze af. Heeft scipy nodig (pip install scipy).

Alleen nodig om alles opnieuw af te stellen; losse prijzen verander je gewoon in instellingen.toml.
Idee: kies per aankoop een wachttijd. De prijs is dan inkomen keer wachttijd. De wachttijden zijn zo gekozen dat
de normale speler uit eco.py de aankopen in deze volgorde doet, precies de streeftijd haalt en nooit lang wacht.
"""
import copy
import json
import sys

import numpy as np
from scipy.optimize import linprog

import eco

GROEI = 7.26                                 # zoveel keer meer inkomen na elke etage
# machines in volgorde van kopen; een tweede keer hetzelfde nummer is de volgende upgrade, 6 = Zweefsteen
VOLGORDE = [1, 2, 0, 3, 1, 4, 2, 5, 0, 3, 1, 4, 2, 5, 3, 0, 1, 4, 2, 5, 3, 4, 1, 5, 0, 2, 3, 4, 5, 6]


def mooi(x):
    """Rond af op twee cijfers."""
    stap = 10 ** max(0, len(str(int(x))) - 2)
    return int(round(x / stap) * stap)


def wachttijden(inkomen, stappen, standen, doel, grens):
    """Lineair probleem: wachttijden (minuten) dicht bij een rustig oplopende lijn, binnen de koopregels."""
    k_ = len(stappen)
    a, b = [], []

    def hoogstens(k, x, j, y):               # x * prijs k <= y * prijs j
        r = np.zeros(2 * k_)
        s = max(inkomen[k], inkomen[j])
        r[k] += x * inkomen[k] / s
        r[j] -= y * inkomen[j] / s
        a.append(r)
        b.append(0)
    nieuw = [m == 6 or n == 1 for m, n in stappen]
    for j in range(k_):
        vorige = max([i for i in range(j) if nieuw[i]], default=-1)
        for k, (m, n) in enumerate(stappen):
            if nieuw[k] or k == j:
                continue
            if nieuw[j] and vorige < k < j:
                hoogstens(k, 1, j, .46)
            elif k > j and standen[j][m] == n - 1:
                hoogstens(j, .54 if nieuw[j] else 1.03, k, 1)
    lijn = np.array([.35 + .65 * min(1, k / (k_ * .35)) for k in range(k_)])
    lijn = np.minimum(lijn * doel / lijn.sum(), grens)
    for k in range(k_):
        for teken in (1, -1):
            r = np.zeros(2 * k_)
            r[k], r[k_ + k] = teken, -1
            a.append(r)
            b.append(teken * lijn[k])
    som = np.zeros((1, 2 * k_))
    som[0, :k_] = 1
    r = linprog(np.r_[np.zeros(k_), 1 / lijn], A_ub=np.array(a), b_ub=b, A_eq=som, b_eq=[doel],
                bounds=[(.3, grens)] * k_ + [(0, None)] * k_)
    return r.x[:k_] if r.status == 0 else None


def main():
    etages = copy.deepcopy(eco.ETAGES)
    onder = eco.per_seconde(etages[0], [5] * 6)
    uit, zweef = {}, etages[1]["prijs"]
    for f, e in enumerate(etages[1:], 2):
        e["machines"][0]["waarde"] = 1
        vol = eco.ALG["regenboog_kans"] / 100 * (eco.ALG["regenboog_keer"] - 1) + 1
        for m in e["machines"][1:]:
            vol *= float(eco.factor(m, 5))
        basis = mooi(onder * (GROEI - 1) / (vol * 20 / e["bron_ticks"][4]))
        e["machines"][0]["waarde"] = basis
        n, stappen, standen, inkomen = [1, 0, 0, 0, 0, 0], [], [], []
        for m in VOLGORDE[:None if f < len(etages) else -1]:
            standen.append(n[:])
            inkomen.append(60 * (onder + eco.per_seconde(e, n)))
            if m < 6:
                n[m] += 1
            stappen.append((m, n[m] if m < 6 else 1))
        grens = 8.0
        while (w := wachttijden(inkomen, stappen, standen, e["streeftijd_minuten"], grens)) is None:
            grens += .25
        prijzen = {s: mooi(w[k] * inkomen[k]) for k, s in enumerate(stappen)}
        print(f"etage {f} {e['naam']}: bron {basis}, langste wachttijd {grens} min")
        for m in range(6):
            print(f"  {e['machines'][m]['naam']:<15}", f"prijs = {prijzen.get((m, 1), 0):_}  upgrades =",
                  "[" + ", ".join(f"{prijzen[m, q]:_}" for q in range(2, 6)) + "]")
        if (6, 1) in prijzen:
            print(f"  Zweefsteen naar {f + 1}: {prijzen[6, 1]:_}")
        uit[f] = {"prijs": zweef, "bron": basis, "m": [[prijzen.get((m, q), 0) for q in range(1, 6)] for m in range(6)]}
        zweef = prijzen.get((6, 1))
        onder += eco.per_seconde(e, [5] * 6)
    if len(sys.argv) > 1:                    # ook als bestand, om verder te verwerken
        with open(sys.argv[1], "w") as b:
            json.dump(uit, b)


if __name__ == "__main__":
    main()
