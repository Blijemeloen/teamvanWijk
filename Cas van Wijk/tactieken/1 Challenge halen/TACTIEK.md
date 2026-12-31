# Challenge halen

**Waarvoor:** zo snel mogelijk beide fases van de FTMO 2-Step halen.
**Stand:** TVW-Plus 1.41 en kantoor V27.54, 27 december 2026. Getest op oude koersen, nog nooit bij een echte broker.

## Wat hij doet
Goudtrend, het Azië-deel op goud en de bitcointrend. Dit is 1.3 Plus, maar zonder rem in fase 2.

Het kantoor opent sinds V27.54 geen goudtrade in de laatste twee uur voordat goud sluit en rond groot dollarnieuws, want dat verbiedt FTMO. Test 2023 tot en met 2026: 88,7% met de regel, 88,1% zonder. **De robot heeft deze regel nog niet.** Voor een echte challenge is het kantoor dus de betere keuze.

## Zo zet je hem aan
1. Koop bij FTMO een 2-Step van 10.000 dollar, rekeningtype Standard. Kies een rekening in **dollars**, niet in euro's. Goud en bitcoin rekenen in dollars, en bij een euro-rekening haalt FTMO van elke winst 0,7% af en telt 0,7% op bij elk verlies (regel van 28 juli 2026).
2. Zet `TVW-Plus.mq5` uit deze map in MetaTrader 5, druk in MetaEditor op F7 en sleep hem op de grafiek van goud.
3. Zet deze instellingen goed. De rest laat je staan.

| Instelling | Fase 1 | Fase 2 |
|---|---|---|
| ChallengeRekening | nummer van fase 1 | nummer van fase 2 |
| BeginFase | 1 | 2 |
| DemoRekening, FundedRekening, EigenRekening | 0 | 0 |
| NieuweNa | 60 (0 bij je derde challenge) | doet niets |
| RemInFase2 | false (true als je er maar een koopt) | zelfde |

4. MetaTrader moet dag en nacht aan staan, dus zet hem op een VPS.
5. Staat fase 1 na 60 dagen onder de start, dan zegt de robot: tijd voor een nieuwe challenge. Hoogstens drie in een half jaar.

In het kantoor (map `Cas van Wijk/kantoor`) zit dezelfde tactiek onder de knop Challenge halen. Gebruik de robot of het kantoor, nooit allebei op een rekening.

## Cijfers uit de test
Beide fases binnen een half jaar, met hoogstens drie challenges:

| Jaar | Voorheen (1.3 Plus) | Nieuw | Verschil |
|---|---|---|---|
| 2023 | 75% | 87% | +12 |
| 2024 | 86% | 90% | +4 |
| 2025 | 96% | 98% | +2 |
| **2026 (zwakste)** | 72% | **78%** | +6 |
| Samen | 82% | 88% | +6 |

- Binnen 30, 60 en 90 dagen: 20, 39 en 56%.
- Met maar een challenge: 72% geslaagd, 15% kwijt.
- In 2018 tot en met 2022 was het veel lager: ongeveer 49% (gemiddelde van vier klokken).
- In 2013 tot en met 2017 was het 82%. Die jaren zijn nooit gebruikt om iets te kiezen (ronde 162).
- Per 100 keer beginnen raak je onderweg 11 rekeningen kwijt.

## Let op
- Na het slagen over op `2 Funded houden`. Vul je funded nummer **nooit** in bij ChallengeRekening.
- Oefen eerst op een demo: vul dan alleen DemoRekening in.
