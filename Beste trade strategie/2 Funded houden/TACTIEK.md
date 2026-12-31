# Funded houden

**Waarvoor:** je funded rekening bij FTMO houden en laten groeien, nadat je beide fases hebt gehaald.
**Stand:** TVW-Plus 1.41 en kantoor V27.57, 29 december 2026. Getest op oude koersen, nog nooit bij een echte broker.

## Wat hij doet
Dezelfde drie onderdelen als Challenge halen, op ongeveer de helft van de grootte: goudtrend 0,42%, Azië 0,48% en bitcoin 0,30% risico per trade. Alles gaat dicht in het weekend. Goud gaat ook dicht op feestdagen en rond groot dollarnieuws.

## Zo zet je hem aan
1. Zet `TVW-Plus.mq5` uit deze map in MetaTrader 5, druk in MetaEditor op F7 en sleep hem op de grafiek van goud.
2. Zet deze instellingen goed. De rest laat je staan.

| Instelling | Waarde |
|---|---|
| FundedRekening | nummer van je funded rekening |
| StartSaldo | de grootte van je rekening, bijvoorbeeld 10000 |
| DemoRekening, ChallengeRekening, EigenRekening | 0 |

3. MetaTrader moet dag en nacht aan staan, dus zet hem op een VPS.
4. Uitbetalen: laat 3% boven de start staan (bij FTMO heet dat Rollover) en vraag het in het weekend aan.

In het kantoor (map `Cas van Wijk/kantoor`) zit dezelfde tactiek onder de knop Funded houden. Gebruik de robot of het kantoor, nooit allebei op een rekening.

## Na elke uitbetaling
FTMO geeft je dan een nieuwe rekening met een nieuw nummer. De 3% die je liet staan gaat mee. De eerste keer krijg je daardoor 60 dollar minder (op 10.000), want de winstdeling gaat er dan al af. Dat geld krijg je terug als je stopt.
1. Log in MetaTrader in op de nieuwe rekening.
2. Kantoor: kies Funded houden, laat bij Startsaldo de grootte staan (10000, niet 10300) en klik op Start sessie.
3. Robot: vul het nieuwe nummer in bij FundedRekening en laat StartSaldo op de grootte staan. **Nooit 0:** dan rekent hij met 10300 als start en betaalt hij maar half zoveel uit.

## Rekening groter laten maken
FTMO maakt je rekening 25% groter en geeft je daarna 90% van de winst in plaats van 80%. Dat gaat niet vanzelf: je vraagt het aan bij een uitbetaling. Het kan als dit klopt:
- minstens 4 maanden gehandeld sinds het begin of de vorige vergroting;
- in die 4 maanden 10% winst en al 2 uitbetalingen gehad;
- je saldo staat boven de start.

Kijk er dus bij elke uitbetaling naar. Daarna is je Startsaldo 12500 in plaats van 10000. Vul dat zelf in.

Naar jou uitbetaald in een jaar, op 10.000 dollar:

| Jaar | Zonder vergroten | Met vergroten | Verschil |
|---|---|---|---|
| 2018 tot en met 2022 | 720 | 810 | +90 |
| 2023 | 1.950 | 2.170 | +220 |
| 2024 | 810 | 880 | +70 |
| 2025 | 2.110 | 2.370 | +260 |
| **2026 (zwakste sinds 2023)** | **540** | **540** | 0 |
| 2023 tot en met 2026 samen | 1.350 | 1.490 | +140 |

Binnen een jaar lukt het in 46% van de gevallen (2023–2026). De tactiek zelf verandert niet.

## Cijfers uit de test

| Jaar | Winst per maand |
|---|---|
| 2013 tot en met 2017 (nooit gebruikt om te kiezen) | 1,1% |
| 2018 tot en met 2022 | 0,7% |
| 2023 | 2,1% |
| 2024 | 1,6% |
| 2025 | 2,7% |
| **2026 (zwakste sinds 2023)** | **0,9%** |
| 2023 tot en met 2026 samen | 1,9% |

- Van 1.116 nagespeelde rekeningen ging er binnen een jaar geen een kwijt. De diepste stand was 8,6% onder de start; bij 10% ben je hem kwijt.
- Het doel van 3 tot 4% per maand haalt hij niet.
- **Stilstaan na een dip:** zakt een rekening van 10.000 onder 98% van de start, dan is het kleinste goudlot te groot en neemt hij geen goudtrades meer. Over twee jaar had 38% van de rekeningen (2023–2024) een jaar of langer geen uitbetaling. Ook dan ging er geen rekening kwijt.
- Er is een betere versie getest die dit oplost (ronde 156, 29 december 2026). Hij zit nog **niet** in de robot of het kantoor.

## Swing-rekening: niet kopen
Bij het kopen van een challenge kies je Standard of Swing. **Kies Standard.** Op Swing mag alles in het weekend open blijven, en dat geeft na het slagen iets meer winst. Maar je slaagt minder vaak, want op Swing kun je minder groot handelen (lagere hefboom). Gemeten op vier klokken:

| | Standard | Swing | Verschil |
|---|---|---|---|
| Challenge gehaald binnen een half jaar, 2023 tot en met 2026 | 88,5% | 84,6% | −3,9 |
| **Zwakste jaar (2026)** | **78,7%** | **70,1%** | −8,6 |
| Winst per maand na het slagen, 2018 tot en met 2022 | 0,68% | 0,81% | +0,13 |
| Winst per maand na het slagen, 2023 tot en met 2026 | 1,93% | 2,25% | +0,32 |
| Geld na twee jaar, begonnen in 2018 tot en met 2020 | 501 dollar | 512 dollar | +11 |
| Geld na twee jaar, begonnen in 2023 of 2024 | 1.385 dollar | 2.429 dollar | +1.044 |

- Op een rekening van 50.000 is het hetzelfde: 86% tegen 82%, en in 2026 75% tegen 64%.
- In sommige landen heeft Swing 3% dagverlies en 6% doel in fase 2. Dan slaagt hij in 80%, en in 2026 in 60%.
- Van Standard kun je later geen Swing maken. Andersom kan wel.
- Heb je al Swing met 5% dagverlies? Het kantoor kan ermee werken, de robot niet. Uitbetalen: stop op vrijdag voor 22.30 uur de sessie, sluit alles en vraag het dan pas aan. FTMO betaalt alleen uit als alles dicht is.
- Tot 31 december 2026 stond hier 2,07% per maand voor Swing. Dat was te mooi: in die test liepen de trades bij een uitbetaling gewoon door.

## Let op
Oefenen kan: vul bij FundedRekening het nummer van een demo in.
