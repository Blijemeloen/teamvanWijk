# Tactiek 1.2: challenge-stand met resultaatlijn-filter (Team van Wijk V27.41, EA 2.23)

Tactiek 1.1 (`../../Cas van Wijk/tactieken/1.1 challenge/`) plus één regel:
- Het kantoor rekent het pakket elke dag na op vast risico (r1, plafond 4,5%/0,70, hoge kosten) over de lange MT5-historie (goud H1 7000 / M15 28000, BTC H1 3000 / M15 12000).
- Ligt het saldo van die resultaatlijn bij de start van gisteren onder het gemiddelde van de 60 dagen ervoor, dan risico × 0,5. Geen of te korte historie: × 0,5.
- Rekencode = onderzoekscode (`o2/engP`, `stratH`, `stratG`, `stratA`), ongewijzigd ingebed. Pariteit 76/76 datums (`checks/shadow-parity.cjs`).

## Resultaat (2023–2026, 61 starts per jaar, `o2/p38.cjs {"ef":60,"eg":0.5}`)
| Jaar | 1.1 zonder deadline | 1.2 zonder deadline | 1.2 binnen 90 dagen |
|---|---|---|---|
| 2023 | 57/61 | 56/61 (91,8%) | 20/61 |
| 2024 | 57/61 | 61/61 (100%) | 25/61 |
| 2025 | 61/61 | 61/61 (100%) | 46/61 |
| 2026* | 13/61 | 61/61 (100%) | 25/61 |

Zonder deadline = max 1 jaar; 2026: starts jan–mrt, tot 1 dec 2026. Hoge kosten, 0 verloren accounts.

## Beperkingen
- 3× kosten: 46/57/61/20. 2026 is in feite één marktperiode (overlappende starts).
- Bootstrap (4000 paden, nagerekend in ronde 91): binnen 1 jaar 79–83%, bij 3× kosten 70–74%, binnen 2 jaar 95–96%, verloren 0,0–0,1%.
- Binnen 18 maanden: 61/61 voor starts in 2023, 2024 en begin 2025 (3× kosten 49/58/61).
- Binnen 90 dagen geen verbetering. EA 2.23 niet gecompileerd in dit onderzoek: eerst demo.

## Controle op oudere jaren (22 december 2026)

Dezelfde regels, zonder aanpassing, op 2018–2022. Aantal geslaagde starts van de 61, hoge kosten.

| Tactiek | 2018 | 2019 | 2020 | 2021 | 2022 | Samen |
|---|---|---|---|---|---|---|
| 1.2 binnen 1 jaar | 0 (0%) | 34 (56%) | 39 (64%) | 6 (10%) | 0 (0%) | 26% |

- De resultaten vanaf 2023 komen dus voor een groot deel door de sterke goudmarkt. Reken er niet op dat ze zo blijven.
- Accounts gingen er binnen dat jaar niet verloren (0%). De missers haalden het doel niet op tijd.
- Meer geduld helpt maar deels: binnen 2 jaar slaagt 37%, binnen 3 jaar 50%. Bij 3× kosten gaat dan 10% (2 jaar) tot 24% (3 jaar) van de accounts verloren (ronde 99).
- Gebruik deze tactiek eerst op een demo. Details: `../../Cas van Wijk/onderzoek/onderzoek-vanaf-96.md`, ronde 97.
