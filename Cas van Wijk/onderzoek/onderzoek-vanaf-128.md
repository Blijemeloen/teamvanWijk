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

**Uitkomst op 2018–2022** (FTMO + eigen broker, 1.3 Plus = 372 van 1.830 geslaagd, 0,3% kwijt)

Kaart A, geslaagd / kwijt in % binnen 90 dagen (v = zoveel punten hoger begint het afbouwen van het risico):

| Risico b | v 0 | v 1 | v 2 | v 3 |
|---|---|---|---|---|
| 0,5 | 436 / 0,1 | 432 / 0,0 | 398 / 0,1 | 324 / 0,0 |
| 0,6 | 550 / 1,1 | 514 / 1,2 | 507 / 1,2 | 406 / 1,2 |
| 0,7 | 589 / 2,4 | **572 / 1,3** | 523 / 1,1 | 450 / 1,1 |
| 0,8 | 613 / 4,9 | 598 / 3,1 | 541 / 2,3 | **525 / 1,9** |
| 0,9 | 622 / 5,1 | 579 / 3,3 | 520 / 2,1 | 465 / 1,5 |
| 1 | 597 / 5,0 | 551 / 3,2 | 491 / 2,1 | 472 / 1,6 |

- **C:** buiten vorm wachten C1 450 en **C2 467** (0,1% kwijt), mildere rem in beide fases C6 454 en C7 437, rem alleen in fase 2 milder C4 381 en C5 389, rem op het vermogen C3 376.
- **T:** berekende tabel 583 (4,2% kwijt) en met waarde voor later slagen 536 (2,0%). Niet 30 beter dan de beste eenvoudige versie, dus klaar. De vuistregel zit al bij het berekende maximum.
- **B: geen enkele haalt 402.** Driehoek 0,3 en 0,5: 396 en 394 (1,5% en 0,9% kwijt), net te laag. Terugkeer naar de mediaan 362, snelle goudtrend 0,3 en 0,5: 361 en 348, uit na mislukte uitbraak 359, snelle goudtrend met Aziatische uren 304. De snelle goudtrend gaat van de volglijst af.

Na een jaar (61 starts per jaar, van 610; 90 / 180 / 365 dagen):

| Versie | Geslaagd | Kwijt na een jaar | Jaar-eis |
|---|---|---|---|
| 1.3 Plus | 130 / 185 / 235 | 9,0% | – |
| **C2 wachten 45/20** | 160 / 238 / 276 | 5,9% | gehaald |
| C1 wachten 60/30 | 158 / 228 / 261 | 6,4% | gehaald |
| b 0,8 v 3 | 167 / 228 / 281 | 9,7% | gehaald |
| b 0,9 v 3 | 151 / 207 / 260 | 9,5% | gehaald |
| b 0,7 v 3 | 149 / 206 / 265 | 8,7% | gehaald |
| b 0,7 v 1 | 193 / 223 / 260 | 20,5% | nee |
| b 0,8 v 2, b 0,7 v 2, b 0,9 v 2, b 1 v 2, b 0,6 v 0–2, b 1 v 3, b 0,5 v 0, C6 | 146–182 / 171–221 / 208–268 | 11,2–31,1% | nee |

**Keuze, vastgelegd vóór de controle**

- **Snel = b 0,7 v 1** (hoogste gemiddelde met de buren, 559, binnen de grens van 2,3% kwijt).
- **Veilig = b 0,8 v 3.** Met de buren staat b 0,9 v 3 een kwart start hoger (495,5 tegen 495,25). Dat is gelijk, dus kies ik de versie die zelf ook het hoogst is (525 tegen 465) en midden in de kaart ligt.
- **C2 gaat als derde mee.** Dat is een afwijking van het plan (drie blikken in plaats van twee). Reden: het is maar één extra regel op 1.3 Plus, en op de oude jaren is hij als enige op alles beter: meer geslaagd na 90, 180 en 365 dagen en minder kwijt. Voor C2 gelden dezelfde eisen als voor Veilig.
- **Buurcontrole:** Snel 496–583 (niet wachten 496, wachten 45/20 583, gas terug voor het doel 576, half risico buiten vorm 504), Veilig 408–548 (niet wachten 408), C2 met wachten 30/10, 60/30, 75/45 of nooit handelen buiten vorm: 479, 450, 415 en 457. Alles boven 372.
- **Waarschuwing vooraf:** in ronde 113 hielp wachten op een goed moment niet op 2023–2026 (46–47% tegen 50%), en in ronde 103 maakte het wachten daar niets uit. Op 2018–2022 is het juist de sterkste hefboom.

### Uitkomst van de ene controle (2023–2026): geen van de drie haalt de eisen

Geslaagd binnen 90 dagen, van 183 starts per jaar (2023 / 2024 / 2025 / 2026):

| Versie | FTMO-kosten | Eigen broker | Extra glijden | Som van 2.196 | Kwijt |
|---|---|---|---|---|---|
| 1.3 Plus | 65 / 84 / 120 / 72 | 72 / 86 / 145 / 74 | 62 / 79 / 133 / 72 | 1.064 | 0,5% |
| Snel (b 0,7 v 1) | 100 / 61 / 138 / 79 | 106 / 77 / 156 / 75 | 97 / 64 / 135 / 81 | **1.169** | 0,9% |
| Veilig (b 0,8 v 3) | 91 / 56 / 123 / 73 | 95 / 58 / 151 / 70 | 88 / 61 / 119 / 71 | 1.056 | 0,0% |
| C2 (wachten 45/20) | 80 / 82 / 100 / 72 | 88 / 83 / 144 / 73 | 81 / 75 / 114 / 72 | 1.064 | 0,5% |

- **Snel afgekeurd.** De som is ruim genoeg (eis 1.104), maar 2024 zakt met 23 (FTMO) en 15 (extra glijden), en het zwakste FTMO-jaar wordt 61 in plaats van 65. In 2024 kwam de winst langzaam: met minder risico per trade is 90 dagen dan te kort.
- **Veilig en C2 afgekeurd** op de som. C2 schuift alleen: 2023 beter, 2025 slechter.
- Acht losse runs van deze versies met de gewone testmotor gaven precies dezelfde aantallen als de snelle draaier.

### Kruiscontrole: haalt risicoverdeling hier hoe dan ook nog iets? (plan vóór de uitkomst)

De keuze hierboven leunt op 2018–2022, jaren met veel minder trend. Daarom nog één proef die alle jaren gebruikt zonder het testjaar te zien. Dit is een tweede blik op 2023–2026, dus de eis gaat omhoog.

- Dezelfde 24 versies van kaart A, niets erbij.
- Per testjaar (2023, 2024, 2025, 2026) kies ik op de andere jaren, zonder het jaar ervoor en erna. Score = gemiddeld percentage geslaagd (elk jaar telt even zwaar; oude jaren FTMO en eigen broker, nieuwe jaren ook extra glijden), gemiddeld met de directe buren in de kaart. Grens: in die andere jaren hoogstens 2 procentpunt meer kwijt dan 1.3 Plus.
- Eis: som minstens 1.130 van 2.196, geen jaar per meting meer dan 9 lager, zwakste FTMO-jaar minstens 65, hoogstens 2 procentpunt meer kwijt.
- Haalt het dat niet, dan is risicoverdeling voor de 90 dagen afgesloten. Als informatie noem ik ook de beste van de 24 achteraf: dat is het plafond, geen keuze.
