# Opbouw

```
web/ (React, TypeScript, Tailwind)  --HTTP en WebSocket-->  bedrijf/server.py (FastAPI, alleen 127.0.0.1)
                                                              |
                                              bedrijf/motor.py (lussen, één proces)
        analyse en besluit                    onderzoek                       orders
  procedure.py  analyse.py  smc.py     onderzoek.py  backtest.py     risico.py --Besluit--> uitvoering.py --> mt5.py
  medewerkers.py  opleiding.py         statistiek.py  ml.py          (veto, noodstop)       papier of demo   MetaTrader 5
  brein.py  bronnen.py  taalmodel.py   strategieen.py
                                              |
                       koppeling.py --> koppelingen/*.py, elk in een eigen omgeving
```

| Keuze | Reden |
|---|---|
| Risico staat los van de medewerkers | `risico.py` maakt een ondertekend besluit dat één keer en kort geldig is. `uitvoering.py` weigert zonder. Er is één plek in de code die orders stuurt (`mt5.py`), en die controleert vlak ervoor of de rekening demo is |
| Taalmodel beslist niets | Het schrijft alleen het debat uit en maakt toetsen. Getallen komen uit code |
| Zes GitHub-projecten in eigen omgevingen, TradingAgents via npm | Hun pakketten botsen onderling. Ze krijgen een vraag als JSON en geven JSON terug. Sleutels gaan alleen naar het project dat ze nodig heeft |
| socratic-tutor ingebouwd | Het is een beschrijving van regels en geen programma |
| SQLite met FTS5, vectoren in dezelfde database | Eén bestand om te bewaren; een aparte vectordatabase voegt bij deze omvang niets toe |
| Geen Docker | De MetaTrader5-module praat met de MetaTrader op Windows zelf en werkt niet vanuit een container |
| Internettekst is alleen gegevens | Titels worden ontdaan van opmaak en nooit als opdracht gebruikt |

Tijden van koersen zijn servertijd (New York + 7 uur). Trainen op 2023 en 2024, kiezen op 2025, en 2026 gaat pas open als alle eisen gehaald zijn.
