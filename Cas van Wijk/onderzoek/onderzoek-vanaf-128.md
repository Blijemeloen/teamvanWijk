# Onderzoek vanaf ronde 128

Vervolg op `onderzoek-vanaf-122.md`. Overzicht en regels staan in `OVERDRACHT.md`.

## Ronde 128: het risico van 1.3 Plus beter over de 90 dagen verdelen (Claude)

**Vraag van Cas (24 december 2026):** "Ga door met verbeteren van 1.3 voor de 90 dagen."

**Eerst gemeten: waarom mist 1.3 Plus?** (FTMO-kosten, 183 starts per jaar, beschrijvend, geen keuze)

| Jaar | Geslaagd | Fase 1 tijd op (eind onder de start) | Fase 2 tijd op (eind onder de start) | Kwijt |
|---|---|---|---|---|
| 2023 | 65 | 74 (64) | 44 (37) | 0 |
| 2024 | 84 | 73 (73) | 26 (21) | 0 |
| 2025 | 120 | 30 (23) | 29 (22) | 4 |
| 2026 | 72 | 82 (75) | 29 (22) | 0 |

- **Wie slaagt, is snel klaar:** fase 1 duurt dan in het midden 20 tot 24 dagen en fase 2 5 tot 10 dagen.
- **Wie mist, zit onder de start vast:** 337 van de 387 starts met tijd op eindigen onder het beginsaldo. Na een klein verlies zet de rem het risico op 0,7 tot 0,1 keer en is de rest van de 90 dagen te kort.
- **Net niet halen is zeldzaam:** 62 van de 732 starts kwamen ooit binnen 2% van het doel zonder het te halen. Winst vastzetten vlak voor het doel kan dus hoogstens 8 procentpunt schelen, en in ronde 39 en 103 leverde dat niets op.

**Waarom dit plan.** Alleen de verdeling van het risico gaf ooit duidelijk meer geslaagde starts (ronde 103: 60% tegen 53%), maar dat is gemeten op 1.3 met oude kosten, met OANDA als medebeslisser, en nooit op 1.3 Plus. *Al bekend dus niet blind:* op 2023–2026 was de vuistregel van ronde 103 met de oude kosten 26 tot 48 van 732 beter dan 1.3, en na een jaar slaagden er minder.

**Plan, vastgelegd vóór de uitkomst (24 december 2026)**

- **A. Vuistregel in plaats van rem en filter** (`regel` in `o2/p38.cjs`, alleen de eerste 90 dagen, daarna gewoon 1.3 Plus). Vast risico b keer de volle grootte van 1.3 Plus zolang het vermogen boven 94 + v staat, daaronder per punt 0,5 / 0,25 / 0,1 en dan 0 (v = 0) of 0,05. Buiten vorm geen instap zolang er in fase 1 nog meer dan 60 en in fase 2 meer dan 30 dagen over zijn. Kaart: b 0,5 / 0,6 / 0,7 / 0,8 / 0,9 / 1 en v 0 / 1 / 2 / 3, dus 24 versies. Nooit boven 0,90% per trade, plafond 4,5% en 2% per idee blijven.
- **C. Losse stukken daarvan op 1.3 Plus:** C1 buiten vorm wachten (60/30 dagen), C2 idem 45/20, C3 rem op het vermogen in plaats van het gesloten saldo, C4 en C5 alleen in fase 2 een mildere rem (1/0,7/0,4/0,1 en 1/1/0,5/0,1), C6 en C7 dezelfde twee in beide fases.
- **T. Berekende tabel** (dynamisch programmeren van ronde 103, geleerd met FTMO-kosten, steeds zonder het testjaar en het jaar erna). Vooral een bovengrens. Alleen door als hij 30 beter is dan de beste eenvoudige versie.
- **B. Regels van de volglijst en bijna-treffers uit de tijd dat alleen 2023 en later telde.** Ze lagen al vast en zijn nooit op 2018–2022 bekeken: snelle goudtrend (24/12 uur, stop 1,6 ATR, gewicht 0,5, buur 0,3), die samen met goud in de Aziatische uren (0,5 en 0,5), driehoek omhoog op goud en BTC (0,3, buur 0,5), terugkeer naar de mediaan van gisteren (0,5), en eruit na twee uurslotten onder het uitbraakniveau.
- **Kiezen op 2018–2022** (FTMO + eigen broker, 183 starts per jaar, 1.3 Plus = 372 van 1.830, 0,3% kwijt; na een jaar 39% geslaagd en 9% kwijt). Bij A telt het gemiddelde van een versie met haar directe buren in de kaart.
  - *Veilig:* de hoogste met minstens 402, hoogstens 2 procentpunt meer kwijt binnen 90 dagen, na een jaar niet minder geslaagd dan 1.3 Plus en hoogstens 2 procentpunt meer kwijt.
  - *Snel:* de hoogste met minstens 402 en hoogstens 2 procentpunt meer kwijt binnen 90 dagen, zonder eis voor het jaar.
  - Wachttijden en gas terug vlak voor het doel draaien alleen als buurcontrole bij de gekozen versie, niet om uit te kiezen.
  - Een regel uit B moet zelf 402 halen en zijn buur moet boven 372 zitten. Overlevers gaan samen met de gekozen A door de oude jaren en komen alleen in de controle als dat nog eens 30 beter is.
- **Eén controle op 2023–2026** voor Veilig en één voor Snel (één als het dezelfde is), op MT5 met FTMO-kosten, eigen broker en extra glijden: som minstens 1.104 van 2.196 (1.3 Plus 1.064), geen jaar per meting meer dan 9 lager, zwakste FTMO-jaar minstens 65, hoogstens 2 procentpunt meer kwijt. Veilig moet ook na een jaar (starts 2023–2025) hoogstens 2 procentpunt minder geslaagd en hoogstens 2 procentpunt meer kwijt zijn.
- **Haalt Veilig alles,** dan is het een voorstel als opvolger van 1.3 Plus. Haalt alleen Snel het, dan is het een keuze voor Cas, met de prijs erbij: hoeveel rekeningen na 90 dagen kwijt zijn of onder 92 vastzitten, en wat er na een jaar slaagt.
- Bij bijna 40 versies kan er door toeval één boven de eis komen. Daarom de buren en de ene controle.
