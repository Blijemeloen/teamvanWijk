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

- **Snel afgekeurd.** De som is ruim genoeg (eis 1.104), maar 2024 zakt met 23 (FTMO) en 15 (extra glijden), en het zwakste FTMO-jaar wordt 61 in plaats van 65. Waarom 2024 lager is, staat onder de kruiscontrole.
- **Veilig en C2 afgekeurd** op de som. C2 schuift alleen: 2023 beter, 2025 slechter.
- Acht losse runs van deze versies met de gewone testmotor gaven precies dezelfde aantallen als de snelle draaier.

### Kruiscontrole: haalt risicoverdeling hier hoe dan ook nog iets? (plan vóór de uitkomst)

De keuze hierboven leunt op 2018–2022, jaren met veel minder trend. Daarom nog één proef die alle jaren gebruikt zonder het testjaar te zien. Dit is een tweede blik op 2023–2026, dus de eis gaat omhoog.

- Dezelfde 24 versies van kaart A, niets erbij.
- Per testjaar (2023, 2024, 2025, 2026) kies ik op de andere jaren, zonder het jaar ervoor en erna. Score = gemiddeld percentage geslaagd (elk jaar telt even zwaar; oude jaren FTMO en eigen broker, nieuwe jaren ook extra glijden), gemiddeld met de directe buren in de kaart. Grens: in die andere jaren hoogstens 2 procentpunt meer kwijt dan 1.3 Plus.
- Eis: som minstens 1.130 van 2.196, geen jaar per meting meer dan 9 lager, zwakste FTMO-jaar minstens 65, hoogstens 2 procentpunt meer kwijt.
- Haalt het dat niet, dan is risicoverdeling voor de 90 dagen afgesloten. Als informatie noem ik ook de beste van de 24 achteraf: dat is het plafond, geen keuze.

**Uitkomst van de kruiscontrole: afgewezen, weer op 2024**

| Testjaar | Gekozen op de andere jaren | FTMO | Eigen broker | Extra glijden |
|---|---|---|---|---|
| 2023 | b 0,8 v 0 | 65 → 108 | 72 → 110 | 62 → 104 |
| 2024 | b 0,7 v 0 | 84 → **63** | 86 → 77 | 79 → **64** |
| 2025 | b 0,7 v 0 | 120 → 140 | 145 → 158 | 133 → 140 |
| 2026 | b 0,7 v 0 | 72 → 79 | 74 → 77 | 72 → 80 |

- Som 1.064 → **1.200** (eis 1.130, gehaald), kwijt 0,5% → 0,0%. Maar 2024 is 21 en 15 lager (hoogstens 9 mocht) en het zwakste FTMO-jaar wordt 63 (minstens 65 moest). Op 2018–2022 kiest dezelfde werkwijze steeds b 0,7 v 0: 372 → 589, met in 2019 14% (FTMO) en 9% (eigen broker) kwijt binnen 90 dagen.
- **In alle 24 versies is 2024 lager dan bij 1.3 Plus** (FTMO 56 tot en met 73 tegen 84). Ontleed op 2024 (drie metingen samen, van 549): 1.3 Plus 249, plan 204. De kleinere inzet kost er 38 en het wachten buiten vorm 18; de ruimere rem en geen filter leveren er 11 op.
- **Plafond.** De beste van de 24 achteraf haalt bij FTMO 395 van 732 (54%). Een berekend plan dat de dagresultaten van elk jaar al kent (`ZELF=1`, geen keuze maar een bovengrens onder de aanname dat dagen los van elkaar zijn) haalt 109/69/152/71 = 401 (55%). Met deze trades is er voor de 90 dagen met risico verdelen dus niet veel meer te halen dan ongeveer 55%.

**Wat het plan kost** (b 0,7 v 0 tegen 1.3 Plus)

| | 1.3 Plus | Plan |
|---|---|---|
| Na 90 dagen onder 92, FTMO 2023–2026 (van 732) | 11 (2%) | 209 (29%) |
| Na 90 dagen onder 92, FTMO 2018–2022 (van 915) | 2 (0%) | 473 (52%) |
| Geslaagd binnen 90 / 180 / 365 dagen, starts 2023–2025, drie metingen (van 549) | 288 / 387 / 517 (52 / 70 / 94%) | 318 / 367 / 446 (58 / 67 / 81%) |
| Kwijt na een jaar, zelfde starts | 0,0% | 7,8% |
| 10.000 dollar met hele lots zoals het kantoor (FTMO, van 732) | 76/73/137/75 = 361 (49%) | 104/66/136/79 = 385 (53%) |

- Het plan is een sprint: iets vaker klaar binnen 90 dagen, maar na een half jaar al slechter, en wie het niet haalt staat meestal diep in de min. Met hele lots blijft er 3 procentpunt winst over.

**Wat wel helpt is tijd.** 1.3 Plus bij FTMO-kosten, beide fases klaar binnen zoveel maanden (183 starts per jaar, laatste start 1 december 2025):

| Starts | 1 | 2 | 3 | 4 | 6 | 9 | 12 maanden | Kwijt na een jaar |
|---|---|---|---|---|---|---|---|---|
| 2023 | 16% | 29% | 36% | 48% | 53% | 71% | 95% | 0% |
| 2024 | 17% | 31% | 46% | 51% | 58% | 62% | 83% | 0% |
| 2025 | 23% | 48% | 67% | 69% | 85% | 96% | 99% | 1% |
| 2023–2025 samen | 19% | 36% | 50% | 56% | 66% | 76% | 93% | 0,2% |
| 2018–2022 samen | 7% | 16% | 20% | 23% | 28% | 32% | 34% | 9,6% |

FTMO heeft geen tijdslimiet. 2026 telt hier niet mee, want daar is nog geen jaar koers na.

### Eindoordeel ronde 128: niets overgenomen, 1.3 Plus blijft precies zoals hij is

- Risico anders verdelen, wachten buiten vorm, een mildere rem, een rem op vermogen en een berekend plan zijn hiermee afgesloten voor de 90 dagen. Niet opnieuw proberen op deze koersen.
- De volglijst is op 2018–2022 gemeten. De snelle goudtrend, de terugkeer naar de mediaan en de mislukte uitbraak gaan eraf (alle drie slechter dan 1.3 Plus). De driehoek blijft op de volglijst: 396 en 394 tegen 372, beter maar onder de eis van 402.
- Beperkingen: 2023–2026 is al vaak bekeken, de starts overlappen, en 1.3 Plus is zelf op die jaren gekozen. Alleen nieuwe koersen of echte trades geven nog een schone toets.

**Maken en narekenen:** `python3 -I mini/kruis.py lijst > versies.txt`, daarna per meting en jaar `node mini/veel.cjs <meting> <jaar> < versies.txt >> uit.txt` en `python3 -I mini/kruis.py uit.txt`. Berekend plan: `leer` in `o2/p38.cjs`, dan `node o2/p103.cjs <uitvoer> 2 0 <dagen.json>` (met `ZELF=1` de bovengrens) en `"r":1,"r2":1,"stuur":"<uitvoer>-{jaar}.json"`. De driehoek: `detect` uit `patronen/bekend.py` op H1 van `oud/laad.cjs`, zonder overlap binnen 24 uur; op 2023+ geeft dat precies de 194 en 272 signalen van ronde 93. Nieuwe velden: `regelTot`, `wachtVorm`, `remEq` en `regel.uv`. De gewone testmotor en `mini/veel.cjs` geven dezelfde aantallen (13 runs vergeleken, plus de bekende aantallen van 1.3 Plus in alle 22 metingen).

## Ronde 129: 1.3 Plus voor een half jaar (Claude)

**Vraag van Cas (24 december 2026):** "Ja, verbeter 1.3 Plus voor een half jaar." Het hoofddoel is daarmee: beide fases samen binnen 180 dagen, in elk startjaar zo vaak mogelijk, streven 85%. De grens van 90 dagen vervalt.

**Eerst gemeten: waar staat 1.3 Plus?** (FTMO-kosten, 183 starts per jaar, beschrijvend, geen keuze; laatste start 2026 is 4 juni)

| Startjaar | Geslaagd binnen 180 dagen | Fase 1 tijd op | Fase 2 tijd op | Kwijt | Stand van wie het niet haalt (midden) |
|---|---|---|---|---|---|
| 2023 | 97 (53%) | 58 | 28 | 0 | 95,0 |
| 2024 | 107 (58%) | 49 | 27 | 0 | 94,6 |
| 2025 | 152 (83%) | 2 | 25 | 4 | 94,7 |
| 2026 | 127 (69%) | 45 | 11 | 0 | 93,7 |
| 2018 / 2019 / 2020 / 2021 / 2022 | 48 / 71 / 99 / 22 / 15 (28%) | 452 | 206 | 2 | 92,5–96,4 |

- Alle metingen: 2023–2026 FTMO 97/107/152/127, eigen broker 123/118/179/125, extra glijden 96/105/175/125, samen **1.529 van 2.196 (70%), 0,5% kwijt**. 2018–2022 FTMO 255 en eigen broker 49/91/120/27/18 = 305, samen 560 van 1.830 (31%), 0,3% kwijt.
- **Wie het niet haalt, staat na een half jaar 5 tot 6% onder de start.** Daar zet de rem het risico op een kwart of een tiende, en dan komt de rekening bijna niet meer vooruit.
- **Hoe goed moeten de trades zijn?** Schatting met de dagresultaten los van elkaar en het best mogelijke risicoplan: 1.3 Plus had in 2023–2026 een Sharpe van 1,8, en daarmee is ongeveer 73% binnen een half jaar het hoogst haalbare. Voor 85% is ongeveer 2,5 nodig. Alleen het risico anders verdelen is dus waarschijnlijk niet genoeg; daarom ook andere trades.

**Al gezien, dus niet blind:** (1) R (beide trends rustig, zonder Azië) haalt binnen 180 dagen bij FTMO 32/28/58/10 van 61 tegen 33/35/51/43 voor 1.3 Plus, op 2018–2022 77 tegen 85 van 305. (2) Ronde 128, 180 dagen, 2018–2022: wachten 45/20 238, 60/30 228 en b 0,8 v 3 228 tegen 185 van 610, maar het 90-dagenplan b 0,7 v 0 was op starts 2023–2025 slechter (367 tegen 387 van 549). (3) Losse onderdelen op 2018–2022 bij FTMO-kosten (Sharpe): goudtrend 0,11, rustige goudtrend 0,39, Azië −0,58, BTC-trend 0,95, rustige BTC-trend 144/36 1,25. Op 2023–2026 uit ronde 110: goud 1,56 en rustig 1,71, BTC 0,94 en rustig 1,20.

**Plan, vastgelegd vóór de uitkomst (24 december 2026)**

- **Versies: 52, plus 1.3 Plus zelf** (`mini/half.py lijst`). Nooit boven 0,90% per trade, 2% per idee, plafond 4,5% en 2 dagen controle tussen de fases blijven. Eerder afgewezen voor 90 dagen, nu eerlijk opnieuw omdat het doel een ander is.
  - *W, wachten:* buiten vorm geen instap zolang er meer dan 30/15, 45/20, 60/30, 90/45 of 120/60 dagen over zijn (fase 1/2), of altijd wachten. 6 versies.
  - *M, vast risico tot 94 + v in plaats van rem en filter, wachten 60/30:* b 0,5–1 en v 0–3. 24 versies.
  - *R, mildere rem in beide fases* (1/0,7/0,4/0,1 en 1/1/0,5/0,1), zonder en met wachten. 4 versies.
  - *F, vormlijn van 30, 40, 90 of 120 dagen in plaats van 60,* met wachten 60/30. 4 versies.
  - *T, andere trades,* elk zonder en met wachten: rustige BTC-trend (0,625% en 0,90%), rustige goudtrend (0,90%), beide rustig met Azië, zonder Azië, zonder Azië met rustige BTC-trend, en een langzame trend náást de gewone (goud 240/96, BTC 240/48, 2 eenheden, 0,5%). 14 versies.
- **Kiezen met de kruiscontrole, vanaf het begin.** Per testjaar 2018–2026 kies ik op de andere jaren, zonder het jaar ervoor en erna. Score: gemiddeld percentage geslaagd, elk jaar even zwaar, gemiddeld met de buren die in `mini/half.py` vastliggen. Hoogstens 2 punten meer kwijt dan 1.3 Plus, en minstens 2 punten beter dan 1.3 Plus, anders blijft het voor dat testjaar 1.3 Plus. 61 starts per jaar (starts liggen dan 6 dagen uit elkaar; dichter op elkaar geeft bijna geen nieuwe informatie), 22 metingen.
- **Eisen:** som 2023–2026 minstens 3 punten beter dan 1.3 Plus, som 2018–2022 niet lager, geen jaar per meting in 2023–2026 meer dan 5 punten lager, zwakste FTMO-jaar niet lager, hoogstens 2 punten meer kwijt binnen 180 dagen.
- **De vaste regel** is de keuze op alle negen jaren samen. Die moet dezelfde eisen halen met 183 starts per jaar, na een jaar hoogstens 2 punten minder geslaagd en hoogstens 2 punten meer kwijt zijn (starts 2018–2025), en ook met hele lots op 10.000 dollar beter zijn dan 1.3 Plus.
- **Eén vervolgstap mag:** is de beste T-versie op alle negen jaren samen met haar buren minstens 2 punten beter dan 1.3 Plus, dan gaat de beste verdeling uit W, M, R en F ook op die trades, als één extra versie met dezelfde eisen.
- **Berekend plan** (dynamisch programmeren voor 180 dagen, steeds geleerd zonder het testjaar en het jaar erna, en één keer mét het testjaar) alleen als bovengrens. Als keuze telt het pas als het 3 punten beter is dan de beste eenvoudige versie.
- Haalt een versie alles, dan is het een voorstel als aparte keuze naast 1.3 Plus, alleen voor een demo, en bouw ik pas na een ja van Cas.

**Uitkomst kruiscontrole (53 versies, 22 metingen, 61 starts per jaar): afgewezen**

| Testjaar | Gekozen op de andere jaren | Uitkomst (FTMO / eigen / glijden) | 1.3 Plus |
|---|---|---|---|
| 2018 / 2019 | M b 0,5 v 0 / M b 0,6 v 0 | 19/27 en 33/34 | 16/17 en 26/29 |
| 2020 / 2021 / 2022 | 1.3 Plus / M b 0,6 v 0 / M b 0,5 v 0 | 32/39, 29/44, 0/0 | 32/39, 8/10, 3/5 |
| 2023 | M b 0,5 v 0 | 42/43/43 | 33/41/32 |
| 2024 | M b 0,6 v 0 | **19/29/23** | 35/41/36 |
| 2025 | M b 0,7 v 0 | 58/60/59 | 51/60/58 |
| 2026 | M b 0,7 v 0 | 33/44/33 | 43/42/42 |

- 2018–2022: 257 tegen 185 van 610, 2023–2026: **486 tegen 514 van 732** (eis minstens 536). Net als bij 90 dagen gaat het mis in 2024.
- Vaste regel op alle negen jaren: M b 0,6 v 0 (vast 0,6 keer de volle grootte tot 94, buiten vorm wachten). 2018–2022 319 tegen 185, 2023–2026 512 tegen 514, FTMO 46/19/59/42 tegen 33/35/51/43. Even goed in goede jaren, veel beter in slechte, maar 2024 zakt van 57% naar 31%.
- Geen enkele van de 52 versies is op 2023–2026 meer dan 1 procentpunt beter dan 1.3 Plus: vormlijn 90, 40 en 30 dagen 521, 520 en 519, rustige goudtrend 516. 1.3 Plus is op die jaren gekozen, dus elke stap opzij kost daar iets en levert op 2018–2022 bijna altijd iets op.
- **Bovengrens:** een berekend plan dat elk jaar al kent haalt op 2023–2026 528 van 732 (72%, FTMO 42/42/60/37) en op 2018–2022 341 van 610. Geleerd zonder het testjaar 492 (met waarde voor later 488) en 289 (258). Risico anders verdelen kan met deze trades dus hoogstens 2 procentpunt opleveren. Die hefboom is hiermee ook voor een half jaar afgesloten.
- **Vervolgstap uit het plan** (langzame trend ernaast, met M b 0,6 v 0): 477 van 732, 2026 21 van 61. Afgewezen.

**Daarna gemeten zonder iets te kiezen: waar zit nog ruimte in de trades zelf?** Maat: de dagresultaten van een heel pakket met het best mogelijke risicoplan voor 180 dagen, dagen los van elkaar. Dat zegt niets over een echte start, maar wel welke set trades beter is, zonder het geluk van de startdatum.

- De grens van 2% per idee remt de rustige trends niet (3% en 4,5% geven hetzelfde). Het plafond van 4,5% wel: rustige trends hebben een stop die ver weg ligt.
- *Azië kost te veel ten opzichte van de stop?* Nee. De kosten zijn elk jaar 0,08 tot 0,18R en hangen niet samen met de uitkomst. Azië levert op 2007–2022 na FTMO-kosten in 11 van de 16 jaren verlies (3.559 trades), op 2023–2026 −0,02 / +0,02 / +0,29 / +0,08R per trade.
- **Wel gevonden: Azië weegt te zwaar.** Het heeft het hoogste risico per trade (0,90%) en de laagste opbrengst. Kans binnen 180 dagen bij het best mogelijke plan, 2018–2022 / 2023–2026:

| Azië-gewicht (risico per trade) | 0 | 0,2 (0,25%) | 0,4 (0,50%) | 0,6 (0,75%) | 0,8 (0,90%, nu) |
|---|---|---|---|---|---|
| Trends zoals nu, BTC 0,625% | 43 / 75% | 43 / 77% | 45 / 77% | 46 / 75% | 41 / 73% |
| Trends zoals nu, BTC 0,90% | 45 / 73% | 44 / 73% | 44 / 74% | 41 / 73% | 41 / 72% |
| Beide trends rustig, BTC 0,90% | 51 / 75% | 49 / 78% | 47 / 77% | 45 / 75% | 42 / 71% |
| Beide trends rustig, BTC 0,625% | 47 / 74% | 42 / 77% | 42 / 76% | 44 / 73% | 39 / 69% |

- *Vier pakketten met een eigen berekend plan* (geleerd zonder het testjaar, risico keer 0,7) op echte starts, 2023–2026 van 732: zoals nu 484, beide trends rustig 454, zonder Azië met rustige BTC-trend 423, zonder Azië met beide trends rustig 416 (2026 0 van 61). Geen ervan komt bij 1.3 Plus (514) in de buurt.

**Vervolg B, vastgelegd vóór de uitkomst: minder Azië**

Dit is een stap meer dan de ene vervolgstap uit het plan, omdat de meting hierboven iets nieuws liet zien. De eisen blijven daarom precies gelijk, en hierna komt er geen derde.

- 36 versies: Azië-gewicht 0 / 0,2 / 0,4 / 0,6 × trades (zoals nu; goud rustig; goud en BTC rustig met BTC 0,90%) × risico (zoals 1.3 Plus; idem met wachten 45/20; M b 0,6 v 0). De versies met 0,8 zijn al gemeten en doen mee. Buren: het Azië-gewicht ernaast en de trades ernaast bij hetzelfde risico.
- **Zelfde kruiscontrole over alle versies samen** (de 53 en deze 36) en dezelfde eisen: som 2023–2026 minstens 536 van 732, 2018–2022 niet lager, geen jaar per meting meer dan 3 van 61 lager, zwakste FTMO-jaar niet lager, hoogstens 2 punten meer kwijt.
- *Al gezien:* zonder Azië bij risico zoals 1.3 Plus FTMO 40/50/61/6 (T-zonderA) en 36/39/60/11 (met rustige BTC-trend). 2026 leunt dus op Azië en 2024 heeft er last van. De vraag is of een kleiner deel beide jaren redt.

**Uitkomst B: afgewezen.** Kruiscontrole over alle 89 versies: 2018–2022 273 tegen 185 van 610, 2023–2026 **497 tegen 514 van 732** (eis 536), grootste daling 2024 bij FTMO van 35 naar 24. Er wordt nooit een versie met minder Azië gekozen.

| Azië-gewicht, verder zoals 1.3 Plus | 2018–2022 (van 610) | 2023–2026 (van 732) | FTMO 2023/24/25/26 (van 61) |
|---|---|---|---|
| 0,8 (0,90%, nu) | 185 | 514 | 33/35/51/43 |
| 0,6 (0,75%) | 166 | 531 | 37/36/61/43 |
| 0,4 (0,50%) | 173 | 453 | 39/44/61/**5** |
| 0,2 (0,25%) | 179 | 441 | 38/38/61/**6** |
| 0 | 200 | 473 | 40/50/61/**6** |

- Tussen 0,6 en 0,4 zakt 2026 van 43 naar 5 van de 61. Eén klein stapje in het risico van Azië beslist dus over het hele jaar 2026. Zo gevoelig is de uitkomst van één jaar: bijna alle starts van dat jaar hangen aan dezelfde paar trades. Verschillen van een paar punten in één jaar zeggen daarom weinig.
- De schatting met losse dagen (minder Azië beter) klopt niet voor echte starts. Die maat is dus hoogstens een aanwijzing, geen bewijs.

**Conclusie ronde 129:** 1.3 Plus wordt met één challenge niet aantoonbaar beter voor een half jaar. 89 eenvoudige versies en zeven berekende plannen: de beste op 2023–2026 is 2 punten beter, het plafond met perfect verdeeld risico ook. Wel is er een versie die in slechte jaren veel beter is en in goede jaren even goed: M b 0,6 v 0 (30% → 52% in 2018–2022, 70% → 70% in 2023–2026), maar 2024 zakt daarmee van 57 naar 31%. Voor 85% in een half jaar zijn betere trades nodig (Sharpe ongeveer 2,5 in plaats van 1,8), meer tijd (na een jaar 95/83/99%), of een tweede kans. Dat laatste is ronde 130.

## Ronde 130: een half jaar, met een tweede challenge achter de hand (Claude)

**Waarom.** Met één challenge is het plafond voor een half jaar ongeveer 72% (ronde 129), ook als het risico perfect verdeeld wordt. Wie het niet haalt, zit vast op 5 tot 6% onder de start. Een nieuwe challenge begint weer op 100, en in een half jaar is daar tijd voor. De snelle versie (V27.49) doet dat al voor 90 dagen: 73% geslaagd, maar in 23% van de starts zijn dan allebei de challenges kwijt. Nog nooit gemeten: een half jaar met een rustige tweede challenge, of de eerste op tijd opgeven. Alles met tactieken die al in het kantoor zitten, dus misschien hoeft er niets voor gebouwd te worden.

**Al gezien, dus niet blind:** (1) 90 dagen, FTMO-kosten, van 183: snel en daarna snel 143/119/180/91; na een jaar 80% geslaagd en 20% allebei kwijt. (2) Snel en daarna 1.3 op 2018–2022 binnen 90 dagen 623 tegen 768 van 1.830, 0% allebei kwijt. (3) 1.3, en na 40 dagen onder de start een nieuwe: 48% tegen 43%.

**Plan, vastgelegd vóór de uitkomst (24 december 2026)**

- **Versies: 225** (`mini/tweede.py half`), naam = challenge 1 > wanneer daarmee stoppen > challenge 2.
  - *Tactieken, vijf bestaande, voor beide challenges:* P = 1.3 Plus; R1 = 1.3 Plus met mildere rem (1/0,7/0,4/0,1); D = 1.3 Plus zonder filter (ronde 117); S = de snelle versie (vast 1,25 keer, geen rem, geen filter); S1 = zelfde met 1 keer.
  - *Challenge 1 stoppen:* pas als hij kwijt is; of in fase 1 zodra hij na 30, 45, 60 of 90 dagen onder de start staat; of in fase 1 op −3, −4, −5 of −6%.
- **Vaste regels:** hoogstens twee challenges per start en nooit twee tegelijk. Na verlies begint de volgende de dag erna, bij opgeven dezelfde dag. 2 dagen controle tussen fase 1 en 2, hoogstens 0,90% per trade en 2% per idee, plafond 4,5%. Geslaagd = één van de twee haalt beide fases binnen 180 dagen na de eerste start.
- **Kiezen met dezelfde kruiscontrole als ronde 129** (per testjaar kiezen op de andere jaren zonder het jaar ervoor en erna, gemiddeld met de buren, 22 metingen), nu met 183 starts per jaar. Allebei kwijt telt als kwijt en mag hoogstens 2 punten hoger zijn dan bij 1.3 Plus met één challenge.
- **Eisen.** Een tweede challenge kost geld (€89 voor 10.000), dus de winst moet groot zijn: som 2023–2026 minstens 10 punten hoger dan 1.3 Plus met één challenge, som 2018–2022 minstens 5 punten hoger, geen jaar per meting meer dan 5 punten lager, zwakste FTMO-jaar niet lager, allebei kwijt hoogstens 2 punten meer. En ook beter dan de snelle versie met twee challenges in dezelfde 180 dagen, of hoogstens 3 punten lager met minstens gehalveerde kans dat allebei kwijt zijn.
- **Eenvoud gaat voor:** haalt een versie zonder stopregel op alle negen jaren samen (met haar buren) hoogstens 2 punten minder dan de beste, dan wordt het die.
- **Berekend plan voor twee challenges** (`o2/p107.cjs`, 180 dagen, een extra challenge kost 0,05, de laatste kwijt kost 1): geleerd zonder het testjaar en het jaar erna, en één keer mét het testjaar als bovengrens. Als keuze telt het pas als het 3 punten beter is dan de beste eenvoudige versie.
- **Het doel is alleen gehaald** als elk jaar 2023–2026 bij FTMO-kosten minstens 85% haalt.
- **Na de keuze meten:** aantal challenges, hoe vaak challenge 1 kwijt is, na een jaar (starts 2018–2025), per kwartaal geloot, en met hele lots op 10.000 dollar zoals het kantoor.
- Haalt een versie alles, dan is het een voorstel aan Cas, alleen voor een demo. Meer dan twee challenges, of twee tegelijk, blijft buiten beeld: daar is geen ja op.

**Uitkomst ronde 130, deel A: een tweede challenge achter de hand helpt duidelijk**

IJking klopt precies: 1.3 Plus met één challenge 97/107/152/127 (FTMO), 123/118/179/125, 96/105/175/125 en oud 48/71/99/22/15, 49/91/120/27/18; snel en daarna snel gelijk aan de motor (FTMO 2023 en 2026 143 en 68, glijden 2024 en 2025 125 en 179).

Kruiscontrole, keuze per testjaar op de andere jaren (geslaagd binnen 180 dagen van 183; FTMO/eigen/glijden):

| Testjaar | Keuze | Uitkomst | 1.3 Plus, één challenge |
|---|---|---|---|
| 2018 / 2019 | D>60d>D | 81/82 en 145/146 | 48/49 en 71/91 |
| 2020 / 2021 | D>90d>D | 136/126 en 49/54 | 99/120 en 22/27 |
| 2022 | D>60d>D | 40/40 | 15/18 |
| 2023 | D>60d>D | 122/143/115 | 97/123/96 |
| 2024 | D>90d>D | 143/153/141 | 107/118/105 |
| 2025 | D>60d>R1 | 176/183/181 | 152/179/175 |
| 2026 | D>60d>D | 132/134/132 | 127/125/125 |

- Som 2023–2026 **1.755 tegen 1.529 van 2.196 (80% tegen 70%)**, som 2018–2022 899 tegen 560 van 1.830 (49% tegen 31%). Grootste daling −2 punten, zwakste FTMO-jaar 67% tegen 53%. Allebei kwijt 0,0% in 2023–2026 en 2,4% in 2018–2022 (tegen 0,3%, dus daar net boven de grens van 2 punten; over alles samen eronder). Het doel van 85% in elk jaar is **niet** gehaald: FTMO 67/78/96/72%.
- Elf van de 225 versies halen los ook elke eis. Eén daarvan heeft geen stopregel en bestaat al helemaal: **S>geen>P, eerst de snelle versie en na verlies 1.3 Plus.** 2023–2026 80% (FTMO 123/129/182/132, samen 77%), 2018–2022 46%, allebei kwijt 0,0% en 0,4%. De eerste challenge gaat dan wel in 53% van de starts kwijt (2018–2022 72%). S>geen>D zit binnen 2 punten van de beste, maar daar zijn in 2018–2022 in 8% van de starts allebei kwijt, dus die valt af.
- Alleen 1.3 Plus, en na 60 dagen onder de start een nieuwe (P>60d>P): 78% en 44%. Net onder de eis van 10 punten, bijna nooit een challenge echt kwijt. Gekocht worden in al deze versies gemiddeld ongeveer 1,5 challenges per half jaar (2018–2022 1,6 tot 1,7).
- Snel en daarna weer snel (nu in het kantoor) is over een half jaar niet goed: 71%, en in 29% van de starts zijn allebei kwijt (FTMO 2026: 63%).
- Geloot per half jaar van de startdag: D>60d>D +10,5 punten (95% tussen +6 en +18) en S>geen>P +10,8 (+6 tot +17) boven één challenge met 1.3 Plus. Onderling is er in 2023–2026 geen aantoonbaar verschil.
- Binnen een jaar (starts 2018–2025): één challenge 93% en 39%, P>60d>P 96% en 53%, S>geen>P 96% en 54%, D>60d>D 98% en 60%.

**Berekend plan voor twee challenges** (geleerd zonder het testjaar en het jaar erna, 183 starts, zelfde metingen):

| | FTMO 2023/24/25/26 | 2023–2026 | 2018–2022 | allebei kwijt |
|---|---|---|---|---|
| Berekend plan | 161/130/181/132 (88/71/99/72%) | 1.814 (83%) | 1.126 (62%) | 0,0% en 3,5% |
| Kruiscontrole hierboven | 122/143/176/132 | 1.755 (80%) | 899 (49%) | 0,0% en 2,4% |
| 1.3 Plus, één challenge | 97/107/152/127 | 1.529 (70%) | 560 (31%) | 0,5% en 0,3% |

Beter dan 1.3 Plus met één challenge in alle 22 metingen, en over negen jaar samen 73% tegen hoogstens 67% voor de beste eenvoudige versie. Geleerd mét het testjaar 80% en 67%: geen echte bovengrens, want het plan rekent met losse dagen. De negen geleerde plannen lijken bijna precies op elkaar. In gewone taal: **uit vorm (resultaatlijn onder haar gemiddelde van 60 dagen) niet handelen; eerste challenge in fase 1 op volle grootte (1,25 keer), dicht bij het doel minder; fase 2 op ongeveer de helft; de tweede challenge op 0,75 keer met een rem onder −6%.** Zelf opgeven doet het plan bijna nooit.

**Vervolg C, vastgelegd vóór de uitkomst: kan dat eenvoudiger, en past het bij de regels van Cas?**

Twee bezwaren tegen het volledige plan: het verhoogt het risico als de tijd opraakt (FTMO heeft geen tijdslimiet, dus dat dient alleen onze eigen telling) en het neemt onder de start soms iets meer risico dan op de start. Cas wil geen verliesverdubbeling. Daarom versies zonder klok, waarbij het risico onder de start nooit hoger is dan op de start:

- **C1 "stil":** de kolom "120 dagen over" uit het geleerde plan (zonder testjaar en jaar erna), voor alle dagen gelijk, onder de start afgekapt op het risico van de start. Buren ter controle: 90 en 150 dagen.
- **C2 "hand":** dezelfde vorm met een handvol getallen, voor elk jaar gelijk. Uit vorm 0. Eerste challenge fase 1: 1,25, vanaf +4% 1, vanaf +6% 0,75, vanaf +8% 0,5. Eerste challenge fase 2: 0,5, vanaf +3% 0,25, vanaf +4% 0,1. Tweede challenge fase 1: 0,75, vanaf +8% 0,5, vanaf −6% 0,5, vanaf −8% 0,25, vanaf −9% 0,1. Tweede challenge fase 2: 0,5, vanaf +3% 0,25, vanaf +4% 0,1, vanaf −6% 0,25, vanaf −9% 0,1. Deze getallen zijn op alle jaren gezien; C1 is de eerlijke tegenhanger.
- **C3, wat doet elk deel** (hand, telkens één ding anders): uit vorm half risico in plaats van 0; geen afbouw bij het doel; fase 2 van de eerste challenge even groot als fase 1; geen rem in de tweede; en alleen "uit vorm 0" toegevoegd aan S>geen>P.
- **C4, strengste splitsing:** het volledige plan en C1 geleerd op alleen 2018–2022 en getoetst op 2023–2026, en andersom. En het plan met andere prijzen (extra challenge 0,02 of 0,10; laatste kwijt 0,5 of 2).
- **Keuze:** de eenvoudigste (hand vóór stil vóór volledig) die over de negen jaren hoogstens 2 punten onder het volledige plan zit, 2023–2026 niet lager dan S>geen>P (80,5%) en over negen jaar minstens 3 punten beter dan de beste eenvoudige versie van deel A (67,4%). Allebei kwijt over alles samen hoogstens 2 punten meer dan nu. In C4 moet elke variant minstens 10 (nieuw) en 5 punten (oud) boven 1.3 Plus met één challenge blijven.
- **Daarna van de gekozen versie meten:** na een jaar, aantal challenges en hoe vaak één kwijt is, langste tijd zonder trades (FTMO kan een stille rekening sluiten), en met hele lots op 10.000 dollar op de momenten van het kantoor.

**Uitkomst C: de versies zonder klok vallen af, maar twee onderdelen steken eruit** (183 starts, binnen 180 dagen)

| Versie | FTMO 2023/24/25/26 | 2023–2026 | 2018–2022 | negen jaar | allebei kwijt (nieuw / oud) |
|---|---|---|---|---|---|
| 1.3 Plus, één challenge | 97/107/152/127 | 69,6% | 30,6% | 51,9% | 0,5 / 0,3% |
| S>geen>P (deel A) | 123/129/182/132 | 80,5% | 45,7% | 64,7% | 0,0 / 0,4% |
| Berekend plan, volledig | 161/130/181/132 | 82,6% | 61,5% | 73,0% | 0,0 / 3,5% |
| C1 stil, 120 dagen (90 / 150) | 164/136/178/113 | 80,4% (70,6 / 79,0) | 42,8% (46,4 / 41,1) | 63,3% | 0,0 / 1,7% |
| C2 hand | 145/138/180/113 | 78,1% | 53,3% | 66,9% | 0,8 / 2,0% |
| C3 half risico uit vorm | 144/144/182/78 | 74,4% | 51,1% | 63,8% | 0,0 / 2,1% |
| C3 geen afbouw bij het doel | 142/138/176/113 | 77,7% | 57,4% | 68,5% | 1,0 / 2,1% |
| C3 geen rem in de tweede | 145/139/180/113 | 78,9% | 53,4% | 67,3% | 3,8 / 5,3% |
| **C3 fase 2 even groot als fase 1** | **161/148/180/147** | **85,8%** | 60,2% | 74,2% | 0,8 / 1,0% |
| **C3 S>geen>P met "uit vorm 0"** | **171/145/183/132** | **83,7%** | **62,6%** | **74,1%** | 0,2 / 0,7% |
| C4 geleerd op alleen het andere tijdvak, volledig | 164/126/180/139 | 83,2% | 56,5% | 71,0% | 0,3 / 0,7% |
| C4 idem, stil | 163/135/180/124 | 80,7% | 39,7% | 62,1% | 0,1 / 0,7% |
| C4 andere prijzen (vier varianten) | | 82,6 tot 83,3% | 61,1 tot 62,2% | 73,1 tot 73,5% | tot 0,2 / tot 3,9% |

- Volgens de keuzeregel vallen stil en hand af (meer dan 2 punten onder het volledige plan). Het volledige plan houdt overal stand, ook in de strengste splitsing: geleerd op 2018–2022 haalt het 83% op 2023–2026, en andersom 57%.
- De twee vetgedrukte versies waren bedoeld om te zien wat elk deel doet, niet om te kiezen. Dat ze boven het volledige plan uitkomen is dus nog geen bewijs. Wel hebben ze hetzelfde gemeen: **uit vorm niet handelen, en de eerste challenge in beide fases op volle grootte.**
- Waarom "uit vorm" telt: op dagen dat de resultaatlijn onder haar gemiddelde van 60 dagen staat, verdient het pakket 2018–2022 −0,11% per dag en in vorm +0,15%. In 2023–2026 +0,10% tegen +0,28%. Het filter is gekozen op 2023 en later, dus de oude jaren zijn hier een echte controle.
- **Regel van FTMO om rekening mee te houden** (Challenge-voorwaarden van 12 oktober 2026, 13.2.3): FTMO mag een rekening sluiten als er 30 dagen achter elkaar geen trade is geopend, of als het verlies langer dan 30 dagen tussen 8 en 10% blijft staan. "Uit vorm" duurde sinds 2018 15 keer langer dan 30 dagen (langst 205 dagen in 2022, 84 in 2026). Zonder handelen is dan minstens één kleine trade per maand nodig. De tweede regel raakt 1.3 Plus in 1,3% van de fases, 1.3 Plus zonder filter in 4,5% (2018–2022 15%), en de snelle versie nooit.

**C in de praktijk en na een jaar** (hele lots op 10.000 dollar op de momenten van het kantoor, 180 dagen; daarnaast zonder afronden binnen een jaar, starts 2018–2025):

| Versie | 2023–2026 hele lots, FTMO | samen (allebei kwijt) | 2018–2022 | na een jaar 2023–2025 | na een jaar 2018–2022 |
|---|---|---|---|---|---|
| 1.3 Plus, één challenge | 109/108/180/**72** | 64,8% (1,5%) | 34,5% (6,1%) | 93% | 39% |
| Berekend plan, volledig | 161/130/181/146 | 85,0% (0,0%) | 62,8% (4,2%) | 94,5% | 67,0% |
| C1 stil | 161/112/180/140 | 82,7% (0,0%) | 49,4% (0,3%) | 93,9% | 64,1% |
| C2 hand | 128/142/182/139 | 80,9% (2,1%) | 57,0% (0,4%) | 94,4% | 71,4% |

**Vervolg D, vastgelegd vóór de uitkomst: dezelfde eerlijke keuze over alle versies rond die twee**

- **768 versies**, naam = `a/b@u>T@v`. Eerste challenge: vast risico a in fase 1 (1 of 1,25 keer) en b in fase 2 (0,5, 0,75, 1 of 1,25), uit vorm keer u (0, 0,25, 0,5 of 1). Tweede challenge: T = P (rem van 1.3 Plus), R1 (mildere rem), V (0,75 met een rem vanaf −6%), of vast 0,75, 1 of 1,25; uit vorm keer v (0, 0,25, 0,5 of 1). Geen stopregel, geen afbouw bij het doel, geen klok. Verder alles zoals deel A.
- **Kiezen met dezelfde kruiscontrole** (per testjaar op de andere jaren zonder het jaar ervoor en erna, gemiddeld met de buren: telkens één stap in a, b, u, v of T), allebei kwijt hoogstens 2 punten meer dan 1.3 Plus met één challenge.
- **Eisen:** alle eisen van deel A, en over negen jaar minstens 3 punten beter dan de kruiscontrole van deel A (65,9%), met 2023–2026 niet lager dan daar (79,9%). Het doel is alleen gehaald als elk jaar 2023–2026 bij FTMO-kosten minstens 85% haalt.
- **Eenvoud gaat voor:** a = b, u = v en T = P worden genomen als dat over negen jaar samen hoogstens 1 punt kost tegenover de vaste keuze op alle jaren.
- **Daarna meten:** na een jaar, aantal challenges, hoe vaak de eerste kwijt is, hele lots op 10.000 dollar op de momenten van het kantoor, geloot per half jaar, en de regel van 30 dagen.

**Vervolg E, vastgelegd vóór de uitkomst: klopt "uit vorm niet handelen" ook op jaren die er nooit voor gebruikt zijn?** Het filter van 60 dagen is gekozen op 2023 en later en gecontroleerd op 2018–2022. Op 2007–2017 is er nog nooit mee gekeken. Bitcoinkoersen zijn er dan niet, dus alleen goud: goudtrend (gewicht 0,875) en Azië (0,90), trades met kosten zoals in ronde 129. Resultaatlijn per dag met open winst en verlies erbij, uit vorm = de stand van gisteren ligt onder het gemiddelde van de 60 dagen ervoor, precies zoals de motor. Maat: gemiddeld resultaat per trade (R keer gewicht) van trades die in vorm en uit vorm geopend zijn. Toeval: de vormreeks 5.000 keer willekeurig verschoven in de tijd (minstens 60 dagen). Eis: 2007–2017 in vorm beter, met een kans op toeval van hoogstens 5%. Ook 2018–2022 en 2023–2026 met dezelfde maat, ter vergelijking. Haalt het de eis niet, dan staat "uit vorm niet handelen" alleen op 2018–2026 en zeg ik dat erbij.

**Uitkomst E: niet bevestigd.** Alleen goud, gemiddeld per trade (R keer gewicht):

| Jaren | In vorm | Uit vorm | Verschil | Kans op toeval |
|---|---|---|---|---|
| **2007–2017** | +0,015 (2.045 trades) | −0,006 (2.350) | +0,021 | **33%** (eis 5%) |
| 2018–2022 | +0,024 (762) | −0,056 (1.240) | +0,080 | 21% |
| 2023–2026 | +0,152 (1.068) | +0,303 (480) | −0,151 | 83% |

Voor goud alleen zegt de vorm dus niets aantoonbaars. Dat "uit vorm" in het hele pakket wel telt, komt van bitcoin en van goud en bitcoin samen, en rust alleen op 2018–2026.

**Vervolg E2, vastgelegd vóór de uitkomst:** dezelfde vraag op markten die niets met 1.3 te maken hebben. Dagresultaten van de BTC-regel van 1.3 (96 uur in, 24 uit) uit ronde 112 op alle markten behalve goud en bitcoin, koop en verkoop samen, hoge kosten, 2007–2026. Per markt een eigen resultaatlijn met hetzelfde filter. Maat: gemiddeld dagresultaat in vorm min uit vorm, per markt gedeeld door de eigen spreiding, daarna per dag gemiddeld over de markten. Toeval met blokken van een maand. Eis: in vorm beter met een kans op toeval van hoogstens 5%. Slaagt dit, dan is het beeld gemengd en niet bevestigd, want E is gezakt.

**Uitkomst E2: ook niet bevestigd.** 32 andere markten, 240 maanden: in vorm −49,0 en uit vorm −44,4 duizendste spreiding per dag, verschil −4,6 (95% tussen −18,9 en +9,0), kans dat het niet beter is **75%** (eis 5%). In 10 van de 32 markten was in vorm beter. Ter vergelijking, niet in de eis: de rustige regel op dezelfde markten juist andersom (uit vorm beter, 99,9%), BTC alleen 2017–2026 ook andersom (92%), goud alleen 29%.

**Waar het verschil in het pakket vandaan komt** (losse trades naar de vorm van het hele pakket, som van R keer gewicht):

| Onderdeel | 2018–2022 in vorm | uit vorm | 2023–2026 in vorm | uit vorm |
|---|---|---|---|---|
| Goudtrend | +19% | +8% | +157% | +80% |
| Azië | +37% | **−115%** | +56% | +25% |
| BTC-trend | +49% | +91% | +142% | **−10%** |

In 2018–2022 komt het hele verschil van Azië (vooral 2022), in 2023–2026 van bitcoin. Telkens een ander onderdeel, dus geen vaste oorzaak. **"Uit vorm niet handelen" is daarmee niet betrouwbaar genoeg om op te bouwen.** Het helpt op 2018–2026, maar de twee controles daarbuiten (goud 2007–2017 en 32 andere markten) vinden niets. Hetzelfde geldt voor het berekende plan, dat er zwaar op leunt. De winst van een tweede challenge zelf (deel A) hangt er niet van af.

**Vervolg F, vastgelegd vóór de uitkomst: hele lots en de grootte van de rekening.** Bij de goudprijs van 2026 is het kleinste lot (1 ounce) op 10.000 dollar al ongeveer 0,6 tot 0,9% risico. De rem kan dan niet meer kleiner handelen. Al gezien: 1.3 Plus met één challenge haalt met hele lots op 10.000 dollar 64,8% (2026 maar 72/59/67 van 183) tegen 69,6% zonder afronden. Voor 90 dagen maakte de rekeninggrootte niet uit (zie `onderzoek-vanaf-122.md`), voor een half jaar dus misschien wel. Meten bij FTMO-kosten, 2023–2026, 183 starts: 1.3 Plus met één challenge, P>60d>P, S>geen>P en de keuze van D, op 10.000, 25.000, 50.000 en 100.000 dollar, met orders op de momenten van het kantoor. Op 10.000 ook de oude jaren. Dit kiest niets, het zegt alleen welke rekening past en hoeveel er in de praktijk overblijft.

**Vervolg G, vastgelegd vóór de uitkomst van D: dezelfde kruiscontrole zonder de vormregel.** Omdat E en E2 de vormregel niet bevestigen, telt voor een voorstel aan Cas alleen een versie die er niet op leunt. Uit de 768 versies van D dus alleen die met u = 1 en v = 1 (48 stuks), plus 1.3 Plus zoals hij nu is (filter keer 0,5) als tweede challenge (8 stuks): `1/…@1` en `1.25/…@1` met T = P@0.5, P, R1, V, v0.75, v1 of v1.25. Buren zoals bij D, P@0.5 naast P@1. Eisen zoals deel A, en minstens 2 punten beter dan S>geen>P over negen jaar (64,7%), anders blijft het S>geen>P: daar hoeft niets voor gebouwd te worden.

**Hoeveel tijd is er nodig voor 85% in elk jaar?** (paden van deel A, FTMO-kosten, 183 starts per jaar; 2026 alleen starts die zoveel dagen koersen hebben, bij 300 dagen dus tot begin februari)

| Versie | 180 dagen | 240 | 270 | 300 | 330 | 365 (2023–2025) |
|---|---|---|---|---|---|---|
| 1.3 Plus, één challenge | 53/58/83/69% | 65/62/90/59 | 71/62/95/46 | 79/71/98/84 | 85/79/98/100 | 95/83/99 |
| P>60d>P | 66/73/90/71% | 72/81/97/100 | 78/81/100/100 | 84/84/100/100 | 90/89/100/100 | 98/93/100 |
| S>geen>P | 67/70/99/72% | 77/70/99/98 | 81/70/99/97 | 85/75/100/100 | 94/83/100/100 | 100/86/100 |

Met een tweede challenge achter de hand duurt het dus ongeveer tien tot elf maanden voor elk jaar 2023–2026 rond de 85% zit; met één challenge ongeveer een jaar. In 2018–2022 komt het er ook na een jaar niet (P>60d>P 51/84/81/22/13%).

**Vervolg F2, vastgelegd vóór de uitkomst: een andere afrondregel op 10.000 dollar.** Nu rondt het kantoor (en de robot) af op het dichtstbijzijnde lot en neemt het kleinste lot al als de tactiek er een kwart van wilde. Dan is een trade tot vier keer zo groot als bedoeld, juist als de rem hem klein wil hebben. Bij 1.0 is om die reden al een half gekozen (ronde 106). Versies, alleen 1.3 Plus met één challenge en P>60d>P, vijf metingen, 183 starts, 180 dagen: het kleinste lot vanaf een half; naar beneden afronden met het kleinste lot vanaf een kwart of een half; en altijd naar beneden (kleiner dan één lot = geen trade). Voorstel aan Cas alleen als het met één challenge op 2023–2026 minstens 3 punten beter is dan nu, op 2018–2022 niet slechter, geen jaar per meting meer dan 5 punten lager, en niet vaker kwijt. Buur ter controle: de versie ernaast moet ook beter zijn dan nu.

**Uitkomst D: veel hoger, maar het leunt op de vormregel** (kruiscontrole over 768 versies, geslaagd binnen 180 dagen van 183; FTMO/eigen/glijden)

| Testjaar | Keuze op de andere jaren | Uitkomst | 1.3 Plus, één challenge |
|---|---|---|---|
| 2018 / 2019 | 1.25/1@0>v0.75@0.25 | 105/104 en 147/147 | 48/49 en 71/91 |
| 2020 / 2021 | 1.25/1.25@0>V@0.5 | 167/168 en 95/143 | 99/120 en 22/27 |
| 2022 | 1.25/1.25@0>V@0.25 | 46/43 | 15/18 |
| 2023 | 1.25/1@0>V@0 | 169/161/167 | 97/123/96 |
| 2024 / 2025 / 2026 | 1.25/1@0>V@0.25 | 142/145/143, 182/183/182 en 146/140/150 | 107/118/105, 152/179/175 en 127/125/125 |

- Som 2023–2026 **1.910 van 2.196 (87%)** tegen 1.755 in deel A en 1.529 met één challenge; FTMO **92/78/99/80%**. Som 2018–2022 1.165 (64%) tegen 899 en 560. Allebei kwijt 0,4% en 4,3%. Dat laatste is net als in deel A meer dan 2 punten boven 1.3 Plus in de oude jaren (over alles samen +1,8). **85% in elk jaar is niet gehaald**: 2024 78%, 2026 80%. Geen van de 768 versies haalt het; de beste komt op 81% in het zwakste jaar.
- Elke keuze heeft uit vorm keer 0 in de eerste challenge. Gemiddeld over alle versies: uit vorm 0 / 0,25 / 0,5 / 1 geeft 81,4 / 81,3 / 77,7 / 74,5% (nieuw) en 61,7 / 59,6 / 56,7 / 53,0% (oud). De rest (grootte per fase, soort tweede challenge) scheelt veel minder.
- Eenvoudigste volgens de regel van tevoren: `1.25/1.25@0>V@0.5`, 87,5% en 63,7%, FTMO 166/149/182/150, allebei kwijt 0,2% en 2,6%. Nog eenvoudiger, 1 tot 2 punten lager en nooit allebei kwijt: **`1.25/1.25@0>P@0.5`, dus S>geen>P waarbij alleen de eerste challenge niet handelt als de tactiek uit vorm is.** 84,8% en 63,7%, FTMO 167/147/183/140, allebei kwijt 0,0% en 0,0%, haalt alle eisen van deel A.

**Uitkomst G: zonder de vormregel wordt het niet beter dan S>geen>P.** Kruiscontrole 74,4% en 44,5%, 2026 zakt 22 starts, dus afgewezen. S>geen>P (80,5% en 45,7%) blijft de beste zonder vormregel. V, R1 of vast risico in de tweede challenge verliest zonder vormregel te vaak allebei (tot 34% in 2018–2022).

**Alles hangt dus aan één vraag: is de vormregel echt?** Op het pakket zelf is het verschil per dag in vorm min uit vorm +0,26 punt in 2018–2022 (kans op toeval bij willekeurig verschuiven 0,4%; het filter is op 2023 en later gekozen, dus dit is een echte controle) en +0,18 punt in 2023–2026 (6%). Maar goud alleen op 2007–2017 en 32 andere markten bevestigen het niet (E en E2). Twee toetsen erbij, **vastgelegd vóór de uitkomst:**

- **E3, pakketten van andere markten.** Misschien werkt de vorm pas bij een pakket. 1.000 willekeurige pakketten van drie verschillende markten uit de 32 van E2, zelfde regel (koop en verkoop samen, hoge kosten), elk deel gedeeld door zijn eigen spreiding. Zelfde maat, blokken van een maand. Eis: in vorm beter, kans op toeval hoogstens 5%.
- **E4, nepvorm op de rekening zelf.** `1.25/1.25@0>P@0.5` met een vormreeks die in de tijd verschoven is, 19 verschuivingen, FTMO-kosten, 183 starts, 180 dagen; alleen de eerste challenge krijgt de nepvorm. Eis: de echte reeks haalt op 2018–2022 meer dan alle 19 en op 2023–2026 meer dan minstens 17. Het gemiddelde van de 19 is wat het kost als de vormregel niets waard is.
- **Oordeel:** slagen E3 en E4 allebei, dan is de vormregel een voorstel waard (alleen demo). Slaagt alleen E4, dan is het een aanwijzing op dit pakket zonder bewijs daarbuiten, en zeg ik dat zo. Zakt E4, dan valt de vormregel af.
