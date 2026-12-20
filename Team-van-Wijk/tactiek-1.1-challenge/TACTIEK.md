# Tactiek 1.1: challenge-stand (Team van Wijk V27.40, EA 2.22)

Voor de FTMO 2-Step challenge (fase 1 +10%, fase 2 +5%; dagverlies 5%, max verlies 10% statisch, minstens 4 handelsdagen per fase, **geen tijdslimiet**).
Na het halen: funded-tactiek 1.0 (`../funded-tactiek-1.0/`).

## Onderdelen ("Challenge-portefeuille goud + BTC (0,70%) · tactiek 1.1")
Dezelfde drie onderdelen als tactiek 1.0, basisrisico 0,70%:

| Onderdeel | Markt | Risico per trade |
|---|---|---|
| Goud-trend (48-uurs uitbraak, long, tot 4 eenheden) | XAUUSD | 0,49% |
| Azië adaptief (02:00 UTC, long/short) | XAUUSD | 0,56% |
| BTC-trend (96-uurs uitbraak, long, tot 3 eenheden) | BTCUSD | 0,35% |

## Bescherming
- Rem in stappen t.o.v. het startsaldo van de fase: ×0,7 / ×0,4 / ×0,25 / ×0,1 vanaf 0,5% / 2% / 4% / 6% eronder.
- Plafond open risico 4,5% van het vermogen × remfactor (stops strakker).
- Fasedoel gehaald: kantoor en EA (`ChallengeStartSaldo`, `ChallengeDoelPct`) sluiten alles en plaatsen geen nieuwe orders.

## Resultaat (2023–2026, 61 verspreide starts per jaar, `o2/p36.cjs`; bootstrap `o2/p37.cjs`)
| Binnen | Echte volgorde, hoge kosten | 3× kosten | Bootstrap (4000 paden), hoge kosten |
|---|---|---|---|
| 90 dagen | 48% | 46% | 43–48% |
| 180 dagen | 73% | 64% | 64–67% |
| 1 jaar | 96% | 88% | 82–85% |
| Account verloren | 0% | 0% | 0,0–0,5% (3× kosten 0,4–1,3%) |

Mediaan ongeveer 85 dagen. Geen tijdslimiet bij FTMO: wat na een jaar nog loopt, is niet verloren.

## Beperkingen
- Starts in 2026 niet over een jaar te toetsen; 4 jaar data in een stijgende goudmarkt; instellingen gekozen op dezelfde data.
- EA 2.22 niet gecompileerd in MetaEditor binnen dit onderzoek: eerst op demo.
