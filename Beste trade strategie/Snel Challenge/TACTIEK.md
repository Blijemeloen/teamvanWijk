# Tactiek 1.3: challenge-stand met apart risico per fase (Team van Wijk V27.43, EA 2.23)

Tactiek 1.2 (`../Geen haast altijd slagen/`) met één wijziging:
- Basisrisico per fase: fase 1 (doel 10%) 1,00%, fase 2 (doel 5%) 0,80%. Per trade: goud-trend 0,70%, Azië 0,80%, BTC 0,50% (fase 1). Nooit boven 0,90%.
- De fase komt uit het doel in het FTMO-profiel onder Funded. Zonder doel: 0,80%.
- Het resultaatlijn-filter (×0,5) gebruikt dezelfde schaduw als 1.2 (plafond 4,5/0,70). Rem, plafond 4,5% en sluiten bij het fasedoel zijn ongewijzigd. De EA is ongewijzigd (2.23).

## Resultaat (2023–2026, 61 starts per jaar, beide fases binnen 90 dagen, hoge kosten)
`node o2/p38.cjs '{"r":1.0,"r2":0.8,"ef":60,"eg":0.5,"shCap":6.428571428571429}'` (map `../../Cas van Wijk/onderzoek`)

| Jaar | Voorheen (1.2) | Nieuw (1.3) | Percentage |
|---|---|---|---|
| 2023 | 20 | 25 | 41% |
| 2024 | 25 | 27 | 44% |
| 2025 | 46 | 51 | 84% |
| 2026 | 25 | 26 | 43% |

- 3× kosten: 18/25/49/25 (1.2: 16/24/40/25). Vier echte instapdagen per fase (`strictDays`): 24/26/50/25. 0 verloren accounts.
- Plateau: fase-1-risico 0,95–1,1 geeft steeds 23–27 in het zwakste jaar (`../../Cas van Wijk/onderzoek/o2/p38-fase-risico-grid.txt`).

## Beperkingen
- Over max 1 jaar slechter dan 1.2: 56/51/61, en starts jan–mrt 2026 29/61 (1.2: 61). Fase 2 blijft vaker hangen onder de rem.
- Het doel van 85% binnen 90 dagen is niet gehaald. Overlappende starts op dezelfde koersen. Geen demo. EA 2.23 niet gecompileerd in dit onderzoek: eerst demo.
- Kantoortests: keten-test fase 1 orderrisico Azië 0,40% en fase 2 0,32% (filter ×0,5), geen paginafouten (`../../Cas van Wijk/onderzoek/checks/fund-e2e5.cjs`). Regressie: funded 0,48, 1.1 0,56, 1.2 0,28. Pariteit 76/76.


## V27.43: nieuwswachter (optioneel)

Zie LEESMIJ. Standaard Schaduw (alleen vastleggen). In de stand Actief: risico ×0,5 bij VOORZICHTIG en ×0,25 bij PAUZE, nooit hoger. Niet terug getoetst. Keten-test: `Cas van Wijk/onderzoek/checks/fund-e2e6.cjs` (NEWS=uit/VOORZICHTIG/PAUZE): Azië-order fase 1 0,40/0,20/0,10%, fase 2 0,32/0,16%.

## Controle op oudere jaren (22 december 2026)

Dezelfde regels, zonder aanpassing, op 2018–2022. Aantal geslaagde starts van de 61, hoge kosten.

| Tactiek | 2018 | 2019 | 2020 | 2021 | 2022 | Samen |
|---|---|---|---|---|---|---|
| 1.3 binnen 90 dagen | 1 (2%) | 20 (33%) | 17 (28%) | 13 (21%) | 3 (5%) | 18% |

- De resultaten vanaf 2023 komen dus voor een groot deel door de sterke goudmarkt. Reken er niet op dat ze zo blijven.
- Accounts gingen er bijna niet verloren (1,0%). De missers haalden het doel niet op tijd.
- Gebruik deze tactiek eerst op een demo. Details: `../../Cas van Wijk/onderzoek/onderzoek-vanaf-96.md`, ronde 97.
