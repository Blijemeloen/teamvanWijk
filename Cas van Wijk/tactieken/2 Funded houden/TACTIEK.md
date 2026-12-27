# Funded houden

**Waarvoor:** je funded rekening bij FTMO houden en laten groeien, nadat je beide fases hebt gehaald.
**Stand:** TVW-Plus 1.41 en kantoor V27.54, 27 december 2026. Getest op oude koersen, nog nooit bij een echte broker.

## Wat hij doet
Dezelfde drie onderdelen als Challenge halen, op ongeveer de helft van de grootte: goudtrend 0,42%, Azië 0,48% en bitcoin 0,30% risico per trade. Alles gaat dicht in het weekend. Goud gaat ook dicht op feestdagen en rond groot dollarnieuws.

## Zo zet je hem aan
1. Zet `TVW-Plus.mq5` uit deze map in MetaTrader 5, druk in MetaEditor op F7 en sleep hem op de grafiek van goud.
2. Zet deze instellingen goed. De rest laat je staan.

| Instelling | Waarde |
|---|---|
| FundedRekening | nummer van je funded rekening |
| DemoRekening, ChallengeRekening, EigenRekening | 0 |

3. MetaTrader moet dag en nacht aan staan, dus zet hem op een VPS.
4. Uitbetalen: laat 3% boven de start staan en vraag het in het weekend aan.

In het kantoor (map `Cas van Wijk/kantoor`) zit dezelfde tactiek onder de knop Funded houden. Gebruik de robot of het kantoor, nooit allebei op een rekening.

## Cijfers uit de test

| Jaar | Winst per maand |
|---|---|
| 2018 tot en met 2022 | 0,7% |
| 2023 | 2,1% |
| 2024 | 1,6% |
| 2025 | 2,7% |
| **2026 (zwakste sinds 2023)** | **0,9%** |
| 2023 tot en met 2026 samen | 1,9% |

- Van 1.116 nagespeelde rekeningen ging er binnen een jaar geen een kwijt. De diepste stand was 8,6% onder de start; bij 10% ben je hem kwijt.
- Het doel van 3 tot 4% per maand haalt hij niet.

## Swing-rekening (alleen in het kantoor)
Heb je bij FTMO een Swing-rekening, kies die dan in het kantoor bij Funded houden. Alles blijft dan open in het weekend en rond nieuws. Kleinere test, winst per maand:

| Jaar | Standard | Swing | Verschil |
|---|---|---|---|
| 2023 | 2,00% | 2,61% | +0,61 |
| **2024 (zwakste op Swing)** | 0,96% | **0,80%** | −0,16 |
| 2025 | 2,31% | 3,51% | +1,20 |
| 2026 | 0,91% | 1,06% | +0,15 |
| Samen | 1,60% | 2,07% | +0,47 |

- Geen rekening kwijt in deze test. Een challenge op Swing slaagt iets minder vaak: 86% tegen 88%.
- Geldt bij jouw Swing een dagverlies van 3%? Koop dan Standard. Het kantoor rekent met 5%.
- De robot kan geen Swing en sluit altijd voor het weekend.

## Let op
Oefenen kan: vul bij FundedRekening het nummer van een demo in.
