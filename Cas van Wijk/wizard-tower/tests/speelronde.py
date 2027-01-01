"""Speelt de kelder echt uit met een testspeler, versneld, en meet de speeltijd in het spel.

Gebruik: python3 tests/speelronde.py <werkmap> <server.jar> <java> [poort] [versnelling]
"""
import sys
import time

from proef import E1, Bot, Server, eco, munten, naar, pak, pos, torens


def main():
    poort, snel = int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 25
    s = Server(*sys.argv[1:4], poort, nieuw=True).start()
    try:
        s.installeer()
        b = Bot("Anna", poort)
        x, z = pos(1, 0, 16)
        s.c(f"tp Anna {x} 64 {z}")
        b.wacht_op(x, z)
        b.loop(pos(1, 0, 13))
        time.sleep(.3)
        begin = s.score("#tik", "sys")
        tijd = lambda: (s.score("#tik", "sys") - begin) / 1200
        s.c(f"tick rate {20 * snel}")
        n, doel, vorige, langste = [1, 0, 0, 0, 0, 0], eco.ETAGES[1]["prijs"], 0, 0
        while True:
            vrij = next((i for i in range(1, 6) if not n[i]), 6)
            p = eco.prijs(E1["machines"][vrij], 0) if vrij < 6 else doel
            ups = [(eco.prijs(E1["machines"][i], n[i]), i) for i in range(6) if 0 < n[i] < 5]
            kies = min(ups) if ups and min(ups)[0] < p / 2 else (p, vrij)
            while munten(s, "Anna") < kies[0]:
                time.sleep(.01)
            naar(s, b, 1, *(torens.knop_xz(kies[1]) if kies[1] < 6 else pak.OP))
            s.c("execute as Anna at @s run function wt:speler/tik")
            nu = tijd()
            langste, vorige = max(langste, nu - vorige), nu
            print(f"{nu:6.1f} min  {E1['machines'][kies[1]]['naam'] if kies[1] < 6 else 'Zweefsteen'} "
                  f"niveau {n[kies[1]] + 1 if kies[1] < 6 else ''}", flush=True)
            if kies[1] == 6:
                break
            n[kies[1]] += 1
            assert s.score(f"#t1.f1.m{kies[1]}", "lvl") == n[kies[1]]
            b.loop(pos(1, 0, 0), stap=2)
        print(f"Kelder uitgespeeld in {nu:.1f} minuten, langste wachttijd {langste:.1f} min, etages: {s.score('#t1', 'etages')}")
    finally:
        s.stop()


if __name__ == "__main__":
    main()
