# Tactiek 1.1: challenge-stand (Team van Wijk V27.39, EA 2.22)

Voor de FTMO 2-Step challenge (fase 1 +10%, fase 2 +5%; dagverlies 5%, max verlies 10% statisch, minstens 4 handelsdagen per fase, **geen tijdslimiet**).
Na het halen: funded-tactiek 1.0 (`../funded-tactiek-1.0/`).

## Onderdelen ("Challenge-portefeuille goud + BTC (0,80%) · tactiek 1.1")
Dezelfde drie onderdelen als tactiek 1.0, basisrisico 0,80%:

| Onderdeel | Markt | Risico per trade |
|---|---|---|
| Goud-trend (48-uurs uitbraak, long, tot 4 eenheden) | XAUUSD | 0,56% |
| Azië adaptief (02:00 UTC, long/short) | XAUUSD | 0,64% |
| BTC-trend (96-uurs uitbraak, long, tot 3 eenheden) | BTCUSD | 0,40% |

## Bescherming
- Rem in stappen t.o.v. het startsaldo van de fase: ×0,7 / ×0,4 / ×0,25 / ×0,1 vanaf 0,5% / 2% / 4% / 6% eronder.
- Plafond open risico 4,5% van het vermogen × remfactor (stops strakker).
- Fasedoel gehaald: kantoor en EA (`ChallengeStartSaldo`, `ChallengeDoelPct`) sluiten alles en plaatsen geen nieuwe orders.

## Resultaat (2023–2026, hoge kosten, 61 verspreide starts per jaar, `o2/p36.cjs`)
| Binnen | Geslaagd | Account verloren |
|---|---|---|
| 90 dagen | 51% | 0% |
| 180 dagen | 71% | 0% |
| 1 jaar | 96% (2023 57/61, 2024 58/61, 2025 61/61) | 0% |
| 1 jaar, 3× kosten | 86% | 0% |

Mediaan 72 dagen, 10% van de starts duurt langer dan ~9 maanden.

## Beperkingen
- Starts in 2026 niet over een jaar te toetsen; 4 jaar data in een stijgende goudmarkt; instellingen gekozen op dezelfde data.
- EA 2.22 niet gecompileerd in MetaEditor binnen dit onderzoek: eerst op demo.
