"""Speelt de hele toren uit op een echte server, versneld, en meet de speeltijd per etage in speltikken.

De testspeler koopt steeds zoals de normale speler uit de simulator. Het lopen naar de knoppen zit in proef_etages.py.
Gebruik: python3 tests/speelronde.py <werkmap> <server.jar> <java> <poort> [laatste etage] [eerste etage] [hoe vaak al opnieuw begonnen]
Met een eerste etage worden de etages daaronder meteen gekocht; zo kunnen stukken naast elkaar draaien.
"""
import sys
import time

from proef import Server, eco, munten, zet_geld
from proef_etages import kies


def main():
    poort, tot = int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else len(eco.ETAGES)
    van = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    asc = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    s = Server(*sys.argv[1:4], poort, nieuw=True).start()
    try:
        s.installeer()
        kies(s, "Anna", 1)
        for _ in range(asc):
            s.c("function wt:admin/ascensie {toren:1}")
        assert (s.score("#t1", "asc") or 0) == asc
        print(f"ronde {asc + 1}: {eco.ASC[asc]['naam']}" if asc else "eerste toren", flush=True)
        begin = vorige = etage_begin = s.score("#tik", "sys")
        s.c("tp Anna 0.5 64 19.5")
        langste = 0
        for _, _, f, m, niveau, prijs, inkomen in eco.simuleer(asc=asc):
            if f < van:
                zet_geld(s, "Anna", prijs)
            while (tekort := prijs - munten(s, "Anna")) > 0:           # vooruitspoelen tot er genoeg is
                tik = s.score("#tik", "sys")
                n = max(20, min(20_000, int(tekort / inkomen * 20 * .97)))
                s.c(f"tick sprint {n}")
                while s.score("#tik", "sys") < tik + n:
                    time.sleep(.02)
            s.c(f"execute as Anna at @s run function wt:toren/koop {{t:1,f:{f},m:{m}}}")
            nu = s.score("#tik", "sys")
            assert s.score(f"#t1.f{f}.m{m}", "lvl") == niveau, (f, m, niveau)
            langste, vorige = max(langste, nu - vorige), nu
            if f < van:
                begin = vorige = etage_begin = nu
                langste = 0
                continue
            if m == 6 or (f == len(eco.ETAGES) and niveau == 5 and all(s.score(f"#t1.f{f}.m{i}", "lvl") == 5 for i in range(6))):
                e = eco.ETAGES[f - 1]
                duur = (nu - etage_begin) / 1200
                streef = e["streeftijd_minuten"] * (eco.simuleer(asc=asc)[-1][0] / eco.simuleer()[-1][0])
                print(f"etage {f} {e['naam']:<16} {duur / 60:5.2f} uur  streef {streef / 60:5.2f}  ({100 * (duur / streef - 1):+.1f}%)"
                      f"  langste wachttijd {langste / 1200:4.1f} min", flush=True)
                etage_begin, langste = nu, 0
                if f == tot:
                    break
        print(f"samen {(nu - begin) / 72000:.1f} uur")
    finally:
        s.stop()


if __name__ == "__main__":
    main()
