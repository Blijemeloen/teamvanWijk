# Onderzoek vanaf ronde 116

Vervolg op `onderzoek-vanaf-111.md` (ronde 111–115). Doel blijft: beide fases van de FTMO 2-Step samen binnen 90 dagen, in elk startjaar 2023–2026 minstens 85% van de starts, hoogstens 0,90% gepland risico per trade. De demo van Cas (1.3) blijft zoals hij is.

## De snelle versie in het kantoor (V27.49, alleen demo)

Cas zei op 23 december 2026: "Ja, bouw de snelle versie in en ga dan weer door." Dat is de herstart van ronde 107 met hoogstens 2 challenges (ronde 115), als aparte tactiek en alleen voor een demo. 1.0 t/m 1.3, de rustige trend, de EA (2.23) en de lopende demo van 1.3 zijn niet veranderd.

- **Wat hij doet.** De signalen van 1.3 op vast risico: goudtrend 0,875%, Azië 0,90%, BTC-trend 0,625%. Geen rem en geen filter, plafond open risico 4,5% van het vermogen, hoogstens 2% van het startsaldo verlies per idee (alles in één markt en één richting samen). Doel gehaald: alles dicht en na 2 hele dagen vanzelf fase 2. Rekening kwijt: alles dicht en de volgende dag challenge 2, weer vanaf fase 1. De regels staan in `../kantoor/Programma/snel.js`.
- **Regels gelijk aan de test.** `checks/snel-ronde.cjs` legt elke stap van de ronde (doel, grens, vier handelsdagen, wachtdagen, tweede challenge, ruimte per idee) naast de motor: 0 verschillen op 1.647 starts en 149.407 instappen in 2018–2026.
- **Signalen gelijk aan de test.** 23.468 uren goud en 33.913 uren BTC: hetzelfde niveau, dezelfde stop, dezelfde eenheden en 7.265 keer dezelfde opschuifstop. Azië is gelijk aan 1.3, met 0,90%.
- **Alleen demo.** De pagina en de brug weigeren hem op een rekening met echt geld en naast een andere tactiek. MT5 noemt een FTMO-challenge ook een demo; dat staat erbij als waarschuwing.

**Naspelen: echte koersen door de hele kantoorpagina** (`checks/naspelen.cjs`). De pagina draait met een nagebootst MT5: FTMO-kosten, hele lots op 100.000 dollar, elke 5 minuten kijken, nieuwsvenster. Daarna ligt elke trade naast die van de test, tot de eerste fasewissel.

| Tactiek | Starts | Zelfde uitkomst | Gehaald in de test | Gehaald in het kantoor | Trades in de test | Zelfde trade |
|---|---|---|---|---|---|---|
| Snelle versie | 23 | 21 | 19 | 18 | 795 | 718 (90%) |
| 1.3 | 11 | 10 | 4 | 5 | 837 | 818 (98%) |
| Rustige trend | 11 | 11 | 2 | 2 | 449 | 404 (90%) |

- **De twee andere uitkomsten van de snelle versie.** Start 26 mei 2024: de test verliest allebei de challenges, in het kantoor is na 90 dagen de tijd op. Start 2 september 2026: tijdens de banencijfers van 4 september raakt één Azië-trade in het kantoor zijn stop en in de test net niet. Die ene trade levert de test ruim 7% op; in het kantoor is na 90 dagen de tijd op.
- **Waar het verschil vandaan komt.** (a) De test liet een order voor een extra eenheid een uur staan, ook als de eerdere eenheden al dicht waren. Het kantoor niet. (b) Past een instap niet in de ruimte per idee, dan kijkt het kantoor een minuut later opnieuw en de test pas het volgende uur. (c) De Azië-stop schuift in het kantoor bij elke blik, in de test per kwartier. (a) en (b) zitten nu als optie `kijk` in de motor.
- **Zoals het kantoor kijkt** (`kijk`, FTMO-kosten, van 183): snelle versie 143/119/167/91 in plaats van 143/119/180/91, dus 71% in plaats van 73%. 1.3 60/72/139/66 in plaats van 49/72/139/66.
- **Filter van 1.2 en 1.3.** Het kantoor rekent de resultaatlijn met de kosten van een gewone broker en met Europese zomertijd (de server volgt Amerikaanse, vier weken per jaar een uur verschil). Daardoor staat het filter op 72 van 1.011 dagen anders dan in de test met FTMO-kosten. Met de stand van het kantoor haalt 1.3 in 2024–2026 73/138/60 in plaats van 72/139/66. Dat is ruis, dus er is niets veranderd.

**Nabootsing op 10.000 dollar** (`prak`, hele lots nooit boven de ruimte per idee, nieuwsvenster, daggrens 3%), starts van 183:

| Koersen en kijken | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| MT5, meteen | 139 | 124 | 177 | 100 | 74% |
| MT5, meteen, met `kijk` | 140 | 123 | 175 | 101 | 74% |
| MT5, elke 5 minuten | 137 | 98 | 176 | 94 | 69% |
| MT5, elke 5 minuten, met `kijk` | 135 | 95 | 168 | 92 | 67% |
| OANDA, meteen, met `kijk` | 101 | 118 | 174 | 75 | 64% |
| OANDA, elke 5 minuten, met `kijk` | 100 | 103 | 176 | 83 | 63% |
| MT5, meteen, 50.000 dollar | 143 | 130 | 181 | 90 | 74% |

- **Bekende kleine verschillen.** Het kantoor ziet de commissie van open trades niet (wel de rente). Het kijkt elke minuut, dus een korte dip ertussen kan het missen; FTMO ziet die wel. De dag wisselt op Nederlandse middernacht in plaats van servertijd.
- **Demo-meter.** Lijnen `s10` en `s5` in `../kantoor/Programma/meterlijn.json`: van 244 starts hebben er op dag 90 160 fase 1 gehaald en 84 verloren, en 184 fase 2 gehaald en 60 verloren.
- **1.0 t/m 1.3 en de rustige trend in V27.48 en V27.49:** precies gelijk. Elke tactiek is in beide versies nagespeeld op dezelfde echte koersen, twee perioden van 90 dagen (startjaar 2025 en 2026). Alle 2.174 trades en stops, het vermogen, de fases en de laatste 150 logregels zijn hetzelfde.
- **Eindcontrole:** 25 controles op de eindversie, allemaal goed. `snel-e2e.cjs` faalde eerst soms bij `handel` en `verlies`: de test zette de klok vooruit terwijl het kantoor nog met een ronde bezig was. De test wacht nu tot een ronde klaar is; aan het kantoor is niets veranderd.

## Ronde 116: de tweede challenge slimmer gebruiken, en informatie die nog nooit getest is (Claude)

**Vraag van Cas (23 december 2026):** "... en ga dan weer door." Doel: elk jaar 85% van de starts binnen 90 dagen, hoogstens 0,90% per trade.

**Waarom dit.** De snelle versie haalt 73% met hoogstens 2 challenges, maar in 23% van de starts gaan ze allebei verloren (2018–2022: 49%). De tweede challenge draait precies zoals de eerste: vol risico en op dezelfde markten, ook als goud en BTC net een slechte tijd hebben. FTMO kent geen tijdslimiet. Een tweede rekening die na 90 dagen nog leeft kan dus alsnog slagen, een verloren rekening niet. In ronde 107 verloor het berekende plan met hoogstens 2 challenges maar 1,5% van de starts allebei, tegen 23% bij vast risico, met evenveel geslaagde starts. Dat is toen niet verder uitgezocht en nooit gemeten met de kosten en regels van FTMO.

**Plan, vastgelegd vóór de uitkomst (23 december 2026)**

- **Vaste regels voor A en B:** FTMO-kosten, 2 dagen controle tussen de fases, hoogstens 2% verlies per idee, plafond 4,5%, hoogstens 2 challenges, nooit twee tegelijk. Challenge 1 is altijd de snelle versie. 183 starts per jaar. Metingen: oud = FTMO + eigen broker 2018–2022 (van 1.830; nu 768 geslaagd); nieuw = MT5 FTMO, eigen broker, OANDA FTMO en extra glijden 2023–2026 (van 2.928; nu 2.095).
- **A. Challenge 2 voorzichtiger, zodat je hem houdt.** Versies voor challenge 2:
  - *A1:* 1.3 zoals hij is (rem, filter, 0,8 keer in fase 2).
  - *A2:* vast risico 1 of 0,75 keer, zonder rem.
  - *A3:* 1,25 keer met een rem die pas later begint. Vier remmen (onder −0,5 / −2 / −4 / −6%): 1/1/1/0,25, 1/1/0,5/0,25, 1/0,7/0,4/0,2 en de rem van 1.3 (0,7/0,4/0,25/0,1). Zonder filter, beide fases gelijk.
  - *A4:* het berekende plan van ronde 107 voor allebei de challenges (λ 0,05, laatste verloren rekening kost 2 of 0,05), opnieuw geleerd met de FTMO-kosten, de grens per idee en 2 dagen controle. Oude jaren steeds zonder het testjaar en het jaar erna. Dit is vooral een bovengrens: komt een eenvoudige rem in de buurt, dan gaat die voor.
  - *Ook meten:* hoeveel starts na 365 dagen zijn geslaagd en bij hoeveel allebei de challenges dan kwijt zijn (starts tot en met begin december 2025). A4 stopt bij 90 dagen.
  - **Kiezen op de oude jaren:** van de versies die hoogstens half zo vaak allebei verliezen (binnen 90 dagen) degene met de meeste geslaagde starts. Naar de controle als dat hoogstens 40 van 1.830 lager is dan nu.
  - **Eis bij de ene controle:** som hoogstens 40 van 2.928 lager dan nu, op MT5 FTMO geen jaar meer dan 9 van 183 lager, allebei kwijt minstens gehalveerd, en na 365 dagen minstens 5 procentpunt meer geslaagd. **Een echte verbetering voor de 90 dagen** is het alleen als de som ook minstens 40 hoger is.
- **B. Challenge 2 op andere markten.** Als goud en BTC de eerste challenge hebben verloren, staat hun trend vaak nog verkeerd. Pakketten precies zoals in ronde 107, zonder afstelling (trend 96/24 uur, 3 eenheden, 0,90%, geen rem): *H1* US100 en US500 alleen koop, *H2* zelfde in beide richtingen, *H3* EURUSD, USDJPY en GBPJPY, *H4* alle vijf plus olie; en de snelle versie met valuta of met indexen erbij op gewicht 0,3. Zes versies. In ronde 107 zijn deze alleen náást rekening 1 gemeten, met 3 pogingen.
  - **Kiezen op de oude jaren:** hoogste som, minstens 40 hoger dan nu. **Controle, één keer:** som minstens 40 hoger, geen meting meer dan 9 lager, zwakste jaar op MT5 FTMO niet lager.
  - Halen A en B allebei hun eis, dan pas samen meten.
- **C. 1.3 zonder het 60-dagenfilter.** Bij het naspelen viel op dat 1.3 met FTMO-kosten zonder filter 62/77/144/72 haalt en met filter 49/72/139/66. Dat is op 2023–2026 gezien, dus alleen de oude jaren kunnen het bevestigen. Versies: filter uit, en filter op 0,75 in plaats van 0,5. **Eis:** oude jaren minstens 30 van 1.830 hoger, en op de vier nieuwe metingen samen minstens 40 van 2.928 hoger zonder meting die meer dan 9 lager is. 1.3 op de demo blijft hoe dan ook zoals hij is.
- **D. Nieuwe informatie als voorwaarde voor de goudtrend en de BTC-trend** (in geen enkel logboek te vinden):
  - *D1, dollars in omloop:* bezit van de Fed (weekcijfer) min de kas van het Amerikaanse ministerie van Financiën min het geld dat bij de Fed geparkeerd staat (reverse repo). Stijgend of dalend over 4 en over 13 weken. Elk cijfer telt pas twee werkdagen na de datum mee, het weekcijfer pas na drie.
  - *D2, aandacht:* hoe vaak de Wikipedia-pagina "Bitcoin" (bij BTC) of "Gold" (bij goud) is bekeken: 7 dagen tegen 28 en tegen 90 dagen. Vanaf juli 2015. Telt pas na twee dagen mee.
  - *D3, rekenkracht van het bitcoinnetwerk:* gemiddelde van 30 dagen boven of onder dat van 60 dagen. Telt pas na één dag mee.
  - **Eis per voorwaarde** (zelfde als ronde 115): Sharpe bij FTMO-kosten minstens 0,15 hoger dan nu in beide oude helften, en het tegendeel in beide helften slechter dan nu. Helften: goud 2007–2014 en 2015–2022 (D2: 2016–2019 en 2020–2022), BTC 2018–2020 en 2021–2022. Daarna dezelfde stevigheidstoets (minstens 3 van 4 buren +0,10 in beide helften), dan als rekening op 2018–2022, dan pas één controle op 2023–2026.
  - Bij ongeveer 20 voorwaarden is er ongeveer één te verwachten die stap 1 door toeval haalt.

**Tussenstand op de oude jaren, en de keuze vóór de controle**

| Challenge 2 | Geslaagd binnen 90 dagen (van 1.830) | Allebei kwijt | Geslaagd na een jaar | Allebei kwijt na een jaar |
|---|---|---|---|---|
| Nu: snelle versie | 768 | 46% | 44% | 56% |
| A1: 1.3 | 623 | 0% | 47% | 0% |
| A2: vast 1 / 0,75 keer | 744 / 736 | 41% / 30% | 45% / 51% | 55% / 49% |
| A3: rem 1/1/1/0,25 | 771 | 25% | 50% | 50% |
| **A3: rem 1/1/0,5/0,25** | **745** | **21%** | 50% | 50% |
| A3: rem 1/0,7/0,4/0,2 | 707 | 11% | 55% | 45% |
| A3: rem van 1.3 | 679 | 1% | 57% | 27% |
| A4: plan voor beide challenges, laatste verlies kost 2 | circa 811 | 2% | – | – |
| **A4: idem, laatste verlies kost 0,05** | **circa 863** | **4%** | – | – |

- **Keuze A:** A4 met 0,05 is duidelijk de beste en gaat naar de controle. Geen eenvoudige rem komt in de buurt. Omdat A4 lastig uit te leggen is en na 90 dagen stopt, gaat ook de beste eenvoudige versie mee: de rem 1/1/0,5/0,25. Dat zijn dus twee controles in plaats van één; een afwijking van het plan, hier opgeschreven vóór de uitkomst.
- **Plan voor 2023–2026:** één tabel, geleerd op alleen 2018–2022 bij FTMO-kosten, dezelfde voor alle vier de metingen. De grens per idee zit niet in de dagresultaten waarop het plan leert, wel in de uitvoering.
- **C afgewezen:** 1.3 zonder filter 310, met filter 0,75 340, nu 322; nodig was 352.

**Uitkomst B op de oude jaren** (eerste meting ongeldig: zonder de oude koersen van de andere markten; overgedaan). Nu 768. H1 742, **H2 825**, H3 775, H4 806, Sv 756, Si 678; nodig 808. H2 gaat naar de controle. Allebei kwijt blijft bij H2 47%. Eén van zes boven de eis kan toeval zijn.

**Uitkomst D op de oude jaren: afgewezen.** 18 voorwaarden, eis +0,15 Sharpe in beide helften. Het dichtst bij: goud alleen als weinig mensen de Wikipedia-pagina over goud lezen (7 tegen 90 dagen), +0,147 en +0,656. Net onder de eis, dus niet verder getest; op zijn best iets voor de volglijst met koersen van na 19 december 2026.

**Controle op 2023–2026 (één keer, van 2.928)**

| Challenge 2 | MT5, FTMO | MT5, eigen kosten | OANDA, FTMO | MT5, extra glijden | Samen | Allebei kwijt binnen 90 dagen |
|---|---|---|---|---|---|---|
| Nu | 143/119/180/91 | 133/147/178/100 | 119/111/170/74 | 142/121/177/90 | 2.095 | 25% |
| A4: berekend plan | 139/106/179/95 | 135/125/181/93 | 118/102/167/80 | 132/103/176/96 | 2.027 | circa 1% |
| A3: rem 1/1/0,5/0,25 | 133/116/179/91 | 118/132/182/100 | 105/106/180/82 | 122/119/168/90 | 2.023 | 11% |
| B: H2, indexen beide kanten op | 91/119/125/115 | 96/127/127/121 | 71/105/123/82 | 88/117/124/112 | 1.743 | 34% |

- **A4 afgewezen:** 68 lager (hoogstens 40 mocht) en 2024 op MT5 FTMO 13 lager (hoogstens 9). Het plan verkleint wel de kans dat beide challenges binnen 90 dagen kwijt zijn; wie dan niet geslaagd is, zit nog in een lopende challenge. Na een jaar is niet gemeten.
- **A3 afgewezen:** 72 lager en 2023 op MT5 FTMO 10 lager. Na een jaar 85% geslaagd en 15% allebei kwijt, nu 80% en 20%.
- **B afgewezen:** 352 lager. De indexkoersen van de MT5-metingen eindigen op 21 oktober 2026; de OANDA-meting loopt door en is ook lager.
- **Les:** een voorzichtige tweede challenge is veiliger maar niet sneller. Voor meer starts binnen 90 dagen helpt geen van de geteste wegen.

**Vraag van Cas: één challenge met de snelle versie, en daarna funded** (FTMO-kosten)

- Eén challenge, 183 starts per jaar: MT5 91/85/120/71 = 50% binnen 90 dagen, 49% kwijt; OANDA 69/71/119/54 = 43%; 2018–2022 51/69/81/51/3 = 28%.
- Funded een jaar door met de snelle versie (61 starts per jaar, elke 14 dagen uitbetalen boven 3%): 100% kwijt op beide koersbronnen. Gemiddeld per maand 1,84/1,66/1,86/0,69% (MT5) en 0,60/1,43/1,88/0,70% (OANDA).
- Funded met 1.0: 8/0/0/0% kwijt en 1,93/2,30/5,83/−0,10% per maand (MT5); 10/0/2/0% kwijt en 0,22/2,13/4,54/−0,15% (OANDA). In 2026 is de meetperiode korter dan een jaar.

## Ronde 117: vier dingen aan 1.3 die nog nooit getest zijn (Claude)

**Vraag van Cas (23 december 2026):** "Probeer 1.3 te verbeteren." Doel: elk jaar 85% van de starts binnen 90 dagen, hoogstens 0,90% per trade. 1.3 op de demo blijft zoals hij is.

**Plan, vastgelegd vóór de uitkomst**

- **A. Kanaal op marktdrukte in plaats van op de klok.** 1.3 kijkt altijd 48 uur (goud) of 96 uur (BTC) terug, ook als de markt stilligt of juist heel druk is. Hier telt het kanaal terug tot er evenveel drukte in zit als in 48 of 96 gewone uren (gemiddelde van de laatste 1.200 uur; het venster is minstens een kwart en hoogstens vier keer zo lang). Drukte = aantal tikken of volume (*tik*), of de afgelegde weg van de koers (*weg*). Op de instap, of op instap en uitstap. Lengtes goud 36/48/72, BTC 72/96/144. 24 versies.
- **B. Bijkopen en uitstappen.** *B1:* latere eenheden groter in plaats van alle vier gelijk (goud 0,6/0,8/1,2/1,28 en 0,3/0,7/1,28/1,28; BTC 0,5/1/1,5 en 0,3/0,9/1,8; dus nooit boven 0,90%), met het spiegelbeeld als tegenproef. Dit is geen verliesverdubbeling: er wordt alleen bijgekocht als de koers in de goede richting loopt. *B2:* pas eruit als een heel uur onder de uitstapgrens sluit in plaats van bij de eerste tik; de harde stop van 3 ATR blijft. Uitstap 12/24/36 uur, op dieptepunten of op slotkoersen. 8 + 12 versies.
- **C. Leren van zestien jaar eigen trades.** In ronde 90 leerde het model alleen van 2023 en later (te weinig trades). Nu van alle trades van de goudtrend vanaf 2007 en van de BTC-trend vanaf 2018, elk jaar opnieuw en alleen op trades die toen al gesloten waren. Kenmerken alleen uit de eigen koers, tijd, het nummer van de eenheid en de laatste tien trades. Risico 0,5 tot 1,28 keer naar de rang van de voorspelling. Twee modellen (ridge met straf 300, kleine boosting), plus 20 keer met geschudde uitkomsten. Goud moet beter zijn in 2010–2014 en in 2015–2022, BTC in 2020 en 2021–2022, en beter dan 19 van de 20 geschudde.
- **D. Wanneer BTC een trend begint.** Geen nieuwe BTC-trend in het weekend, in de nacht (0–8), in Europa (8–15) of in Amerika (15–23, servertijd), of juist alleen dan. 8 versies.
- **Eis per onderdeel** (zelfde als ronde 110, 115 en 116): FTMO-kosten, Sharpe minstens 0,15 hoger dan nu in beide oude helften (goud 2007–2014 en 2015–2022, BTC 2018–2020 en 2021–2022). Bij A en B2 ook minstens de helft van de buurversies beter in beide helften; bij B1 en D het tegendeel slechter dan nu.
- **Daarna als hele rekening** op 2018–2022: 1.3 met de verandering, twee dagen controle tussen de fases, 183 starts per jaar, FTMO en eigen broker samen. Nu 322 van 1.830 (ronde 116), nodig 352, en niet meer dan 2% rekeningen kwijt.
- **Eén controle op 2023–2026** met vier metingen (MT5 FTMO, eigen broker, OANDA FTMO, extra glijden; van 2.928). Overnemen als voorstel als de som minstens 40 hoger is, geen meting meer dan 9 lager en het zwakste jaar bij FTMO niet lager.
- Bij bijna 60 versies haalt er door toeval ongeveer één de eerste stap. Daarom de buren, het tegendeel en de ene controle.

**Uitkomst A t/m D op de oude jaren: 0 van 56 versies haalt de eis** (verschil in Sharpe met 1.3, eerste / tweede oude helft)

| Onderdeel | Goudtrend | BTC-trend |
|---|---|---|
| A kanaal op drukte, beste | *weg* N72 X36 +0,10 / −0,02 | *tik* N96 X24 −0,19 / +0,43 |
| B1 latere eenheden groter | −0,10 / −0,01 en −0,18 / −0,01 | −0,01 / −0,09 en −0,02 / −0,14 |
| B1 tegendeel: eerste eenheden groter | +0,09 / +0,02 en +0,13 / +0,03 | 0,00 / +0,09 en 0,00 / +0,13 |
| B2 uitstap op uurslot, beste | *laag* X24 −0,23 / +0,13 | *slot* X36 +0,04 / +0,45 |
| C leren, ridge | −0,06 / +0,15 | −0,03 / +0,12 |
| C leren, boosting | −0,08 / +0,16 | +0,01 / −0,02 |
| D BTC niet in het weekend beginnen, beste | – | +0,19 / +0,03 |

- **C:** 3.637 goudtrades en 1.319 BTC-trades. De voorspelling hangt niet samen met de uitkomst (rangcorrelatie −0,08 tot +0,05). In de eerste periode doen 15 en 16 van de 20 geschudde modellen het beter dan het echte ridge-model. Uit de eigen koers is dus niet te leren welke instap van 1.3 goed wordt.

**Vervolg E, vastgelegd vóór de uitkomst.** Twee kleine effecten halen de eis niet, maar wijzen in beide helften dezelfde kant op: de eerste eenheden groter (goud én BTC) en geen BTC-start in het weekend. Meer risico aan het begin maakt 1.3 ook sneller, en bijna alle missers zijn "tijd op". Daarom toch één keer als hele rekening op 2018–2022, vier versies: *E1* goud 1,28/1,28/0,7/0,3 en BTC 1,8/0,9/0,3; *E2* goud 1,28/1,2/0,8/0,6 en BTC 1,5/1/0,5; *E3* geen BTC-start in het weekend; *E4* = E1 en E3. Zelfde eis: minstens 352 van 1.830 en hoogstens 2% kwijt. Dan pas de ene controle. De filterlijn van 1.3 rekent dezelfde verandering mee.

**Uitkomst E op 2018–2022: afgewezen** (FTMO + eigen broker, nu 322 van 1.830, nodig 352): E1 280, E2 315, E3 299, E4 287. Meer risico in de eerste eenheden loopt vaker in de rem.

**Vervolg F, vastgelegd vóór de uitkomst: één challenge, met een rem tussen 1.3 en de snelle versie in.** De remmen van ronde 116 zijn alleen als tweede challenge gemeten, nooit als enige challenge naast 1.3. Versies (de paden van 2018–2022 bestaan al): vast risico 1,25 keer met rem 1/1/1/0,25, 1/1/0,5/0,25, 1/0,7/0,4/0,2 of de rem van 1.3, zonder filter; vast risico 0,75 of 1 keer zonder rem; ter vergelijking de snelle versie met één challenge.
- **Eis op de oude jaren:** minstens 30 van 1.830 meer geslaagd binnen 90 dagen dan 1.3 (322), hoogstens 10% kwijt binnen 90 dagen, en na een jaar niet minder geslaagd dan 1.3. De beste gaat één keer naar 2023–2026, met de eisen van het plan (som +40, geen meting meer dan 9 lager, zwakste jaar niet lager) en dezelfde grens van 10% kwijt.

**Uitkomst F op 2018–2022** (één challenge, FTMO + eigen broker, van 1.830; kwijt = rekening verloren)

| Versie | Geslaagd in 90 dagen | Kwijt in 90 dagen | Geslaagd in een jaar | Kwijt in een jaar |
|---|---|---|---|---|
| 1.3 | 322 | 1% | 28% | 1% |
| 1.3 zonder filter | 310 | 1% | 26% | 23% |
| **D: 1,25 keer risico in beide fases, rem van 1.3, zonder filter** | **407** | **2%** | **42%** | **44%** |
| C: 1,25 keer, rem 1/0,7/0,4/0,2 | 486 | 34% | 37% | 63% |
| B: 1,25 keer, rem 1/1/0,5/0,25 | 523 | 53% | 33% | 67% |
| A: 1,25 keer, rem 1/1/1/0,25 | 533 | 56% | 33% | 67% |
| Snelle versie, één challenge | 522 | 71% | 29% | 71% |

Alleen D haalt de eis (minstens 352, hoogstens 10% kwijt, na een jaar niet minder geslaagd dan 1.3). D gaat daarom als enige naar de ene controle op 2023–2026.

**Uitkomst controle op 2023–2026** (één challenge, van 183 per jaar)

| Meting | 1.3: 2023/2024/2025/2026 | D: 2023/2024/2025/2026 | Som |
|---|---|---|---|
| MT5, FTMO-kosten | 49/72/139/66 | 66/87/131/84 | 326 → 368 |
| MT5, eigen broker | 62/73/149/69 | 73/88/154/90 | 353 → 405 |
| OANDA, FTMO-kosten | 30/73/120/56 | 56/73/144/68 | 279 → 341 |
| MT5, extra glijden | 43/73/135/61 | 64/81/137/81 | 312 → 363 |
| Samen (van 2.928) | 1.270, kwijt 0% | **1.477, kwijt 3%** | +207 |

Alle eisen gehaald. Na een jaar 80% → 88% geslaagd en 0% → 6% kwijt. Narekening met p38 zonder de losse paden: 66/87/131/84, gelijk.

**Vervolg G, vastgelegd vóór de uitkomst: houdt D stand?** Alleen op 2018–2022, want de controle is op. Buurversies: risico 1,1 / 1,25 / 1,4 keer (altijd hoogstens 0,90% per trade), fase 2 op 0,8 of 1 keer, met het filter van 1.3, en zonder de grens van 2% per idee. D is te vertrouwen als minstens vier van deze zes ook boven 352 blijven. Verder het verschil met 1.3 per kwartaal geloot (blokken van een kwartaal, 5.000 keer), omdat starts die vlak na elkaar liggen bijna dezelfde trades hebben.

**Uitkomst G: D houdt stand** (2018–2022, van 1.830, 1.3 = 322): D 407; risico 1,1 keer 388; 1,4 keer 406; fase 2 op 1 keer 374; fase 2 op 0,8 keer **319**; met filter 372; zonder grens per idee 440. Vijf van de zes boven 352. Vooral het lage risico in fase 2 houdt 1.3 tegen. Per kwartaal geloot: oude jaren +4,6 procentpunt (95% tussen 0,0 en 10,1; kans dat D niet beter is 2,7%), 2023–2026 +7,1 (3,2 tot 10,8; minder dan 0,1%). Die laatste jaren hebben D niet gekozen, maar 1.3 zelf is wel op 2023 en later gemaakt.

**Vervolg H, vastgelegd vóór de uitkomst: D met het filter van 1.3 (Df).** Zwak punt van D: op de oude jaren is na een jaar 44% kwijt. Df verliest in 90 dagen maar 0,3%. Df heeft de voorkeur boven D als op 2018–2022 na een jaar hoogstens 10% kwijt is en minstens 28% geslaagd (1.3). Let op: 2023–2026 is dan een **tweede blik** en telt niet meer als onafhankelijke controle.

**Uitkomst H: Df haalt de eis op de oude jaren, en is even veilig als 1.3.** Tweede blik op 2023–2026 staat erbij, maar telt niet als onafhankelijke controle.

| Eén challenge | 1.3 | Df (met filter) | D (zonder filter) |
|---|---|---|---|
| 2018–2022, 90 dagen (van 1.830) | 322 (18%) | 372 (20%) | 407 (22%) |
| 2018–2022, na een jaar geslaagd / kwijt | 28% / 1% | 39% / 9% | 42% / 44% |
| 2023–2026, 90 dagen (van 2.928) | 1.270 (43%) | 1.383 (47%) | 1.477 (50%) |
| 2023–2026, na een jaar geslaagd / kwijt | 80% / 0% | 88% / 0% | 88% / 6% |
| MT5 met FTMO-kosten 2023/2024/2025/2026 (van 183) | 49/72/139/66 | 65/84/120/72 | 66/87/131/84 |
| Zelfde, binnen 30 / 60 / 90 dagen | 14 / 30 / 45% | 20 / 35 / 47% | 22 / 38 / 50% |
| Kwijt binnen 90 dagen in 2026 (van 183) | 0 | 0 | 28 |
| Geloot per kwartaal, kans dat het niet beter is dan 1.3 (oud / nieuw) | | 12,7% / 4,4% | 2,7% / <0,1% |

- **Wat Df is:** 1.3 met 1,25 keer het risico (goudtrend 0,875%, Azië 0,90%, BTC-trend 0,625% per trade), in fase 2 evenveel als in fase 1, en hoogstens 2% van het startsaldo verlies per idee. Rem, filter en plafond blijven die van 1.3. D is hetzelfde zonder filter.
- **Oordeel:** D haalt alle vooraf gestelde eisen. Maar het is een kleine stap, van ongeveer 45% naar 47–50%, en niet de sprong naar 85%. 2025 wordt iets slechter. Het is een voorstel aan Cas; er is niets in het kantoor of de EA gebouwd en 1.3 is ongewijzigd.
- **Beperkingen:** de "jaar"-cijfers gaan over starts in 2023–2025 (voor 2026 zijn er nog geen 365 dagen koersen). D is gekozen uit 8 versies van risico en rem, nadat 60 andere versies waren afgevallen. Alles is een test op oude koersen, niet op een echte demo.
- **Maken en narekenen:** `o2/p117.cjs` (A, B, D en de leerfactoren; zelftest met `node o2/p117.cjs`), veld `nieuw` in `o2/p110k.cjs` en `o2/p38.cjs`, `leer/oud.cjs` en `leer/lang.py` (C). D: `node mini/firma.cjs '{"r":1.25,"r2":1.25,"b1":[0.7,0.4,0.25,0.1],"b2":[0.7,0.4,0.25,0.1],"cap":4.5,"ef":60,"eg":1,"shCap":6.428571428571429,"D":90,"starts":183,"wacht":2,"idee":{"max":2}}' 1.45 .14 .5 6.5 hoog 1.7 8.3` geeft 66/87/131/84; Df met `"eg":0.5`. Met een heel jaar: paden met `"D":365,"duur":"<bestand>"` en dan `python3 mini/tweede.py <map> <oud|nieuw> 1:<naam>`. 1.3 geeft nog steeds 68/76/137/80 (zonder controledagen).

## 1.3 Plus in kantoor V27.51 (23 december 2026)

Cas: "Ja, bouw de versie met filter in". Df heet in het kantoor **1.3 Plus** en werkt alleen op een demo. Hij heeft een eigen ronde in `../kantoor/Programma/snel.js` (soort `plus`): één challenge, geen tijdslimiet, 2 hele dagen tussen de fases. Ook nieuw: **Opnieuw beginnen** (`../kantoor/Programma/opnieuw.js`), zie LEESMIJ.

- **Regels gelijk aan de test.** `checks/snel-ronde.cjs plus` legt doel, grens, wachtdagen en ruimte per idee naast de motor: 0 verschillen op 1.281 starts en 138.300 instappen (2018–2020 en 2023–2026).
- **Signalen gelijk aan 1.3.** `checks/plus-e2e.cjs` (`DEEL=gelijk`): 6.596 momenten zelfde signaal, stop en doel; 3.358 keer het risico 1,25 × gewicht × rem × filter, hoogstens 0,90%.
- **Naspelen door de hele pagina** (`checks/naspelen.cjs plus`): 13 starts in 2024–2026, 13 keer dezelfde uitkomst (6 gehaald, 7 tijd op), 953 van de 985 trades gelijk (97%). De grootte wijkt vaker af, op dezelfde dagen als bij 1.3, door het verschil in filterstand dat hierboven staat.
- **Andere tactieken ongewijzigd.** 1.3 (2 starts), rustige trend en snelle versie geven in V27.50 en V27.51 precies dezelfde trades. Alle 25 bestaande ketentests goed.

**Nabootsing op 10.000 dollar** (`prak`, `kijk`, FTMO-kosten, nieuwsvenster), starts van 183 die beide fases binnen 90 dagen halen:

| Koersen | Tactiek | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|---|
| MT5 | 1.3 | 63 | 73 | 146 | 65 | 47% |
| MT5 | 1.3 Plus | 74 | 74 | 142 | 70 | **49%** |
| OANDA | 1.3 | 34 | 69 | 146 | 51 | 41% |
| OANDA | 1.3 Plus | 49 | 72 | 132 | 66 | **44%** |

Oude jaren op dezelfde manier (2018/2019/2020/2021/2022): 1.3 11/52/82/23/1 (18%), 1.3 Plus 38/66/66/23/1 (21%). Zwakste jaar is 2022: 1 van de 183.

**Demo-meter:** lijnen `p10` en `p5` in `meterlijn.json` (244 starts, plain `p38` met hoge kosten). Op dag 90 hebben 164 fase 1 gehaald en 191 fase 2, geen enkele verloren.

## Ronde 118: drie wegen die nog nooit getest zijn (Claude)

**Vraag van Cas (23 december 2026):** "... en ga dan weer door." Doel blijft: elk jaar 85% van de starts binnen 90 dagen, hoogstens 0,90% per trade. Uitgangspunt is nu 1.3 Plus. 1.3 op de demo blijft zoals hij is.

**Plan, vastgelegd vóór de uitkomst**

- **A. De 2% ruimte per idee beter gebruiken.** Nieuw bij 1.3 Plus: een goudtrend van vier eenheden vraagt 3,5% als elke stop blijft staan, dus de derde en vierde eenheid passen vaak niet. Schuiven de stops van de eerdere eenheden mee omhoog, dan komt er ruimte vrij zonder dat het idee meer kan verliezen. Dit is bijkopen in de winst, geen verliesverdubbeling. Versies:
  - *A1:* bij elke bijkoop gaan de eerdere stops naar de stop van de nieuwe eenheid. *A2:* bij elke bijkoop gaan ze naar hun eigen instapprijs.
  - *A3 en A4:* A1 en A2 met hoogstens 6 eenheden goud en 5 BTC (nu 4 en 3).
  - *A5:* het Azië-deel mag hoogstens de helft van de ruimte (1%) gebruiken. *A6:* geen Azië-trade zolang de goudtrend open staat. *A7:* zonder Azië-deel.
  - De filterlijn blijft die van 1.3. **Eis op 2018–2022** (FTMO + eigen broker, 1.3 Plus = 372 van 1.830): minstens 402, en hoogstens 2% meer rekeningen kwijt binnen 90 dagen. Halen meer versies het, dan gaat alleen de beste door; stops (A1–A4) en Azië (A5–A7) mogen samen als beide groepen het halen.
  - **Controle, één keer, op 2023–2026** (vier metingen, 1.3 Plus = 1.383 van 2.928): som minstens 40 hoger, geen meting per jaar meer dan 9 lager, zwakste jaar bij FTMO niet lager.
- **B. Twee verwante markten tegen elkaar.** Koop de achterblijver en verkoop de koploper. Dat hangt niet af van een stijgende goudprijs en is nog nooit gemeten (alleen koersniveaus en trends per markt). Dagkoersen, 14 vaste paren: US500–US100, US500–US30, US500–US2000, GER40–FRA40, GER40–EU50, EU50–UK100, goud–zilver, platina–palladium, WTI–Brent, maïs–tarwe, maïs–soja, en de kruisparen EURGBP, AUDNZD en EURCHF.
  - Maat: hoeveel keer de spreiding staat de verhouding van haar gemiddelde over N dagen (20, 60, 120). Instap bij 1,5, 2 of 2,5; uit bij het gemiddelde, na N/2 dagen, of bij 2 keer de spreiding verder tegen. 9 versies. Tegenproef: juist met de koploper mee (3 versies).
  - Alle paren samen met gelijk risico, na spread, commissie en rente van FTMO op allebei de kanten. **Eis:** Sharpe minstens 0,5 in 2007–2014 én in 2015–2022, en minstens de helft van de buurversies ook positief in beide helften. Dan pas 2023–2026 en naast 1.3 Plus op de rekening.
- **C. Vaste kalenderdagen voor goud en BTC**, met de richting vooraf uit de literatuur: rond de maandwissel (laatste dag tot en met de derde), vrijdag, september en november, de dag voor het rentebesluit van de Fed, de week na het aflopen van de goudopties, de tien handelsdagen voor Chinees Nieuwjaar en voor Diwali, en de dag na de veiling van tien- en dertigjarige Amerikaanse leningen. Voor BTC alleen maandwissel, maandag en weekend.
  - **Eis:** na FTMO-kosten t minstens 2 in beide oude helften (goud 2007–2014 en 2015–2022, BTC 2018–2020 en 2021–2022) in de vooraf gekozen richting. Haalt er één de eis, dan als eigen onderdeel naast 1.3 Plus op 2018–2022, met dezelfde eis als bij A.
- Bij ongeveer 30 versies is er een kleine kans dat er één door toeval de eerste eis haalt. Daarom twee helften, buren en de ene controle.

**Uitkomst A op 2018–2022** (nu 372 van 1.830, nodig 402, kwijt nu 0,3%): **A1 421 (0,3% kwijt)**, A2 315, A3 416 (0,8%), A4 326, A5 372 (de grens van 1% raakt nooit), A6 224, A7 355 (0% in 2021 en 2022). A1 en A3 halen de eis; A1 is de beste en gaat door. Azië-versies vallen af.

**Extra toets vóór de controle, vastgelegd vóór de uitkomst.** Houdt A1 stand bij kleine veranderingen? Alleen 2018–2022, steeds met en zonder meeschuiven: risico 1,1 en 1,4 keer; grens per idee 1,5 en 2,5%; zonder filter; en de stops maar half zo ver mee omhoog. A1 gaat alleen naar de controle als meeschuiven in minstens vier van deze zes beter is.

**Uitkomst extra toets** (2018–2022, zonder → met meeschuiven): risico 1,1 keer 368 → 405; 1,4 keer 415 → 405; grens 1,5% 390 → 427; grens 2,5% 401 → 402; zonder filter 407 → 414; half zo ver mee 372 → 390. Vijf van de zes beter, dus A1 gaat naar de controle. Gemiddeld is de winst wel klein (ongeveer 20 van 1.830).

**Controle A op 2023–2026 (één keer, van 183 per jaar): A1 afgewezen**

| Meting | 1.3 Plus: 2023/2024/2025/2026 | A1: 2023/2024/2025/2026 | Som |
|---|---|---|---|
| MT5, FTMO-kosten | 65/84/120/72 | 48/69/136/70 | 341 → 323 |
| MT5, eigen broker | 72/86/145/74 | 47/78/148/66 | 377 → 339 |
| OANDA, FTMO-kosten | 44/71/131/73 | 48/71/141/66 | 319 → 326 |
| MT5, extra glijden | 62/79/133/72 | 48/71/123/66 | 346 → 308 |
| Samen (van 2.928) | **1.383**, kwijt 0,4% | 1.296, kwijt 0,6% | −87 |

87 lager in plaats van 40 hoger, en het zwakste jaar bij FTMO gaat van 65 naar 48. Een strakkere stop op de eerste eenheden kost in 2023 en 2024 meer dan de vrije ruimte oplevert.

**Uitkomst B: afgewezen, geen voordeel.** Alle paren samen, Sharpe na kosten (zonder kosten):

| Regel | 2007–2014 | 2015–2022 |
|---|---|---|
| Terug naar het gemiddelde, beste van 9 | −0,91 (+0,41) | −1,51 (−0,04) |
| Terug naar het gemiddelde, slechtste van 9 | −2,50 (−0,47) | −2,91 (−0,24) |
| Met de koploper mee, 3 versies | −3,10 tot −3,43 (rond 0) | −1,27 tot −1,59 (+0,3) |

Ook zonder kosten is er niets te halen; spread en rente op twee kanten maken het fors negatief. Van de 14 paren verdient er geen enkel in beide helften bij de middelste versie.

**Uitkomst C: 0 van 11 halen de eis** (basispunten per keer na FTMO-kosten, t tussen haakjes; eis t ≥ 2 in beide helften)

| Venster, altijd kopen | Eerste helft | Tweede helft |
|---|---|---|
| Goud, vrijdag | +15,1 (2,4) | +4,8 (1,1) |
| Goud, maandwissel | +2,8 (0,1) | +24,9 (1,5) |
| Goud, september en november | +137 (0,8) | −261 (−2,8) |
| Goud, 24 uur voor het rentebesluit | −2,4 (−0,2) | +5,6 (0,7) |
| Goud, week na aflopen van de opties | −14,3 (−0,6) | +6,9 (0,4) |
| Goud, 10 dagen voor Chinees Nieuwjaar | +125 (1,5) | +12 (0,1) |
| Goud, 10 dagen voor Diwali | +119 (0,6) | −97 (−1,0) |
| Goud, dag na de veiling | −0,1 (0,0) | +4,4 (0,8) |
| BTC, maandwissel | +193 (1,5) | +71 (0,6) |
| BTC, maandag | +9,9 (0,3) | −17,7 (−0,4) |
| BTC, weekend | +28,4 (0,9) | −18,5 (−0,6) |

De jaren 2023–2026 zijn bij B en C niet bekeken.

- **Conclusie ronde 118:** niets overgenomen. 1.3 Plus blijft de beste versie met één challenge (47%, zwakste jaar 36%). Goud op vrijdag komt het dichtst bij, maar haalt de eis niet.
- **Les:** A1 leek op vijf oude jaren en in vijf van de zes buurversies goed, en viel toch weg op nieuwe jaren. Een verschil van ongeveer 50 op 1.830 zegt dus nog weinig.
- **Narekenen:** velden `vol` in `o2/p38.cjs` en `schuif`, `azMax`, `azVrij` in `o2/engP.cjs` (standaard uit; met `"vol":{}` precies dezelfde uitkomst als zonder). A1: `node mini/firma.cjs '{"r":1.25,"r2":1.25,"cap":4.5,"ef":60,"eg":0.5,"shCap":6.428571428571429,"D":90,"starts":183,"wacht":2,"idee":{"max":2},"vol":{"schuif":"stop"}}' 1.45 .14 .5 6.5 hoog 1.7 8.3`. B: `python3 mini/paren.py <map npz ronde 99>`. C: `python3 mini/kalender.py <map oud> <nieuws.csv> <veilingen.json>`; veilingdata van het Amerikaanse ministerie van Financiën (openbaar, fiscaldata.treasury.gov).

## Ronde 119 — één fase in plaats van twee: FTMO 1-Step met 1.3 Plus en de snelle versie (23 december 2026, vraag van Cas: "ga dan weer door")

**Waarom dit.** Nieuwe signalen op dezelfde koersen leverden in de rondes 109–118 niets op. De regels van de challenge zelf zijn nog een open plek: bij de 1-Step van FTMO hoef je maar één keer 10% te halen, zonder tweede fase en zonder wachtdagen. In ronde 80 is dat alleen met 1.3 gemeten (61 starts, oude kosten, geen grens per idee), en nog nooit als tweede challenge binnen de 90 dagen.

**Regels 1-Step (ftmo.com/en/trading-objectives, gelezen 23 december 2026):** doel 10%, dagverlies 3% vanaf het saldo om middernacht, totaal verlies 10% vanaf het hoogste saldo om middernacht (schuift mee omhoog), beste dag hoogstens 50% van de totale winst (anders doorhandelen), geen minimum aantal dagen, geen tijdslimiet. Dezelfde grenzen gelden daarna op het FTMO-account. Dit zijn precies de regels van optie `one` in de motor.

**Opzet, vastgelegd vóór de uitkomsten.** Signalen, filter en wachtdagen van 1.3 Plus; kosten van FTMO en eigen broker; hoogstens 2% per idee; 183 starts per jaar.
- **A. Eén challenge, 1-Step.** Risico 0,7 / 1 / 1,25 keer × plafond op open risico 2,5 of 4,5% × rem vanaf het startsaldo of vanaf het hoogste saldo: 12 versies. Vergelijken met 1.3 Plus op de 2-Step (372 van 1.830 op 2018–2022).
- **B. Hoogstens twee challenges binnen 90 dagen.** Nu: 2-Step en daarna 2-Step (de snelle versie). Nieuw: 2-Step en daarna 1-Step, 1-Step en daarna 2-Step, en twee keer 1-Step; telkens risico 1 en 1,25 en plafond 2,5 en 4,5%: 12 versies.
- **Eis op 2018–2022** (FTMO + eigen broker): minstens 30 van 1.830 meer dan de huidige versie, en hoogstens 2 procentpunt meer starts waarin alle rekeningen kwijt zijn. Per groep gaat alleen de beste door.
- **Controle, één keer, op 2023–2026** (vier metingen, 2.928 starts): som minstens 40 hoger, geen meting per jaar meer dan 9 lager, zwakste jaar bij FTMO niet lager.
- Haalt een versie dat, dan ook uitrekenen hoe lang het account daarna onder de strengere 1-Step-regels blijft leven. Pas daarna een voorstel aan Cas; de opdracht zelf gaat over de 2-Step.

**Uitkomst A op 2018–2022: afgewezen** (geslaagd van 1.830 binnen 90 dagen, tussen haakjes rekeningen kwijt; nu 372, 0,3% kwijt; nodig minstens 402 en hoogstens 2,3% kwijt)

| Risico | Plafond | Rem vanaf startsaldo | Rem vanaf hoogste saldo |
|---|---|---|---|
| 0,7 | 2,5% | 409 (4,4%) | 242 (0,0%) |
| 0,7 | 4,5% | 450 (7,5%) | 351 (0,0%) |
| 1 | 2,5% | 464 (14,3%) | 307 (0,8%) |
| 1 | 4,5% | 462 (17,6%) | 365 (0,4%) |
| 1,25 | 2,5% | 379 (26,7%) | 314 (1,1%) |
| 1,25 | 4,5% | 368 (28,7%) | 369 (1,1%) |

Wie meer haalt dan de 2-Step, verliest 15 tot 60 keer zo vaak de rekening; wie veilig blijft, haalt minder. Na een heel jaar (beste versie: risico 1, plafond 2,5%) is 35% geslaagd en 40% kwijt, tegen 39% en 9% voor 1.3 Plus op de 2-Step. De meeschuivende grens en de 3% per dag passen slecht bij een trendtactiek die grote schommelingen maakt.

**Uitkomst B op 2018–2022: afgewezen** (nu 803 van 1.830, in 47,3% van de starts beide rekeningen kwijt; nodig minstens 833)

| Volgorde | risico 1, plafond 2,5% | risico 1, 4,5% | risico 1,25, 2,5% | risico 1,25, 4,5% |
|---|---|---|---|---|
| 2-Step, daarna 1-Step | 757 (45,8%) | 593 (59,6%) | 742 (50,3%) | 594 (59,3%) |
| 1-Step, daarna 2-Step | 744 (45,2%) | 674 (53,7%) | 760 (43,7%) | 616 (56,3%) |
| Twee keer 1-Step | 657 (53,4%) | 483 (66,9%) | 606 (58,2%) | 413 (72,2%) |

Geen van de 12 komt boven de snelle versie zoals hij nu is.

- De controle op 2023–2026 is niet gedaan, want niets haalde de eis. Ronde 80 gaf daar met 1.3 al 26/27/50/14 van 61 (2-Step toen 25/27/51/26). De motor geeft die vier getallen nog precies zo, en `een:[0,0]` geeft dezelfde uitkomst als zonder die optie.
- **Conclusie ronde 119:** blijf bij de 2-Step. De 1-Step lijkt korter, maar is voor onze tactieken moeilijker.
- **Narekenen:** `"one":true` (één challenge) en `"poging":{"K":2,"b":1.25,"een":[0,1]}` (welke poging een 1-Step is) in `o2/p38.cjs`; `trail` 0 = rem vanaf het startsaldo.

## Ronde 120 — "Verbeter 1.3 strategie": geldstromen die moeten handelen (23 december 2026)

**Waarom dit.** Filters op de eigen trades van 1.3 voegen niets toe (ronde 117). Wat 1.3 echt beter kan maken, is een tweede bron van winst die niet van een stijgende goudprijs of bitcoin afhangt. Deze ronde kijkt naar partijen die op vaste momenten moeten handelen, plus het renteverschil tussen landen. Alle vier zijn nieuw in dit onderzoek.

**Opzet, vastgelegd vóór de uitkomsten.** Koersen: OANDA (ronde 99), kosten en nachtrente van FTMO uit `breed/markt.py`. Kiezen op 2007–2014 en 2015–2022; 2023–2026 blijft dicht tot een versie de eis haalt.
- **A. Pensioenfondsen zetten hun mix van 60% aandelen en 40% obligaties terug** (Harvey, Mazzoleni en Melone, 2025: na een aandelenrally verkopen ze, en de volgende dag daalt de beurs gemiddeld 0,17%). Het artikel zelf was niet leesbaar; dit is een eigen nabouw uit de openbare samenvatting. Mix uit US500 en de tienjarige Amerikaanse lening. Positie tegengesteld aan de afwijking van 60%, in keren de spreiding van het laatste jaar, hoogstens 2, een dag vasthouden, gelijk over US500, US100, US30 en US2000.
  - *A1:* afwijking sinds de laatste terugzet, gemiddeld over grenzen van 0,5, 1, 1,5, 2 en 2,5 procentpunt. *A2:* afwijking sinds de vorige maandwissel, alleen in de laatste 5 handelsdagen. *A3:* de tegenbeweging in de eerste 5 dagen van de nieuwe maand. *A4:* A1 en A2 samen.
  - Buren: grenzen half zo groot en twee keer zo groot; 3 en 7 dagen.
- **B. Valuta-afdekking op de laatste handelsdag van de maand** (Melvin en Prins, 2015): is de beurs van een land die maand meer gestegen dan die van Amerika, dan verkopen beleggers die munt vóór de fixing van 16.00 uur in Londen. EURUSD, GBPUSD, USDJPY en AUDUSD. *B1:* van het slot op de voorlaatste dag tot 16.00 uur Londen, alleen de richting. *B2:* idem, met de grootte van het verschil. *B3 en B4:* de tegenbeweging in de 24 uur daarna. Buren: vanaf 8.00 uur Londen, en een dag eerder.
- **C. Renteverschil** (kopen wat veel rente geeft, verkopen wat weinig geeft), met de officiële rentes van centrale banken (BIS) en 1% per jaar opslag per kant bij FTMO. Acht munten. *C1:* de drie hoogste tegen de drie laagste, elke maand opnieuw. *C2:* de vijf paren met het meeste renteverschil per beweeglijkheid. *C3:* C1, maar alleen munten die de laatste 3 maanden dezelfde kant op gaan. Buren: twee tegen twee, en elke week.
- **D. Een andere markt als bevestiging van de eigen trades van 1.3.** *D1:* BTC-trend alleen als de US100 boven zijn gemiddelde van 20 dagen staat. *D2:* alleen als de US100 over 5 dagen steeg. *D3:* goudtrend alleen als zilver in de laatste 24 uur ook op zijn hoogste punt van 48 uur stond. Buren: 10 en 50 dagen, 3 en 10 dagen, 12 en 48 uur.
- **Eis A–C:** Sharpe na kosten minstens 0,5 in béide oude helften, en minstens de helft van de buren positief in beide helften. **Eis D:** het onderdeel per trade minstens 0,15 Sharpe beter in beide helften (BTC: 2018–2020 en 2021–2022), en de buren ook beter.
- **Daarna** naast 1.3 en 1.3 Plus op de rekening van 2018–2022: minstens 30 van 1.830 meer geslaagd en hoogstens 2 procentpunt meer rekeningen kwijt. Dan één controle op 2023–2026: som van de vier metingen minstens 40 hoger, geen meting per jaar meer dan 9 lager, zwakste jaar bij FTMO niet lager.
- Elf hoofdversies in A–C: de kans dat er één door toeval in beide helften 0,5 haalt is ongeveer 1 op 15. Daarom de buren en de controle erbij.

**Uitkomst A–C op de oude jaren** (Sharpe na kosten, 2007–2014 / 2015–2022, eis 0,5 / 0,5)

| Regel | Hoofdversie | Buren |
|---|---|---|
| A1 pensioenfondsen, grens | +0,56 / +0,24 | half +0,44 / −0,03; dubbel −0,03 / −0,02 |
| A2 laatste 5 dagen van de maand | +0,59 / +0,45 | 3 dagen +0,55 / +0,45; 7 dagen +0,55 / +0,18 |
| A3 eerste 5 dagen, tegenbeweging | +0,56 / −0,51 | +0,85 / −0,68; +0,56 / −0,57 |
| A4 A1 en A2 samen | +0,70 / +0,37 | |
| B1, B2 vóór de fixing | −0,46 / −0,35; −0,22 / −0,36 | rond 0 of negatief |
| B3 24 uur erna, richting | +0,71 / +0,27 | |
| **B4 24 uur erna, grootte** | **+0,81 / +0,70** | |
| C1, C2, C3 renteverschil | −0,20 / −0,40; −0,04 / −0,51; +0,16 / −0,42 | geen enkele positief in beide helften |

A en C vallen af (A2 komt met 0,45 net tekort). Alleen B4 haalt de eis. Twijfel: het deel vóór de fixing doet het omgekeerde van wat het artikel zegt, dus B4 is misschien geen tegenbeweging maar toeval. Voor B4 waren nog geen eigen buren vastgelegd.

**Extra toets voor B4, vastgelegd vóór de uitkomst, alleen op de oude jaren.** B4 gaat door als minstens vier van deze vijf kloppen: (1) vasthouden 12, 48 en 72 uur: minstens twee van de drie met Sharpe 0,3 of meer in beide helften; (2) een uur later instappen: 0,5 of meer in beide helften; (3) andere paren (EURJPY, GBPJPY, EURGBP met het verschil tussen hun eigen beurzen): positief in beide helften; (4) met telkens één van de vier paren weg: altijd positief in beide helften; (5) dezelfde regel op vier gewone momenten in de maand (na handelsdag 5, 10, 15 en 20 om 16.00 uur Londen): gemiddeld hoogstens half zo goed.

**Uitkomst extra toets B4** (2007–2014 / 2015–2022): (1) 12, 48 en 72 uur +0,78 / +0,57, +0,58 / +0,78, +0,88 / +1,00: goed. (2) een uur later +0,29 / +0,66: **niet goed**. (3) andere paren −0,11 / +0,53: **niet goed**. (4) zonder één paar altijd positief: goed. (5) gewone momenten gemiddeld +0,09 / −0,34: goed. Drie van de vijf, vier waren nodig: **B4 afgewezen.**

**Uitkomst D** (verschil in Sharpe met nu; goud nu 0,43 / 0,16, BTC nu 1,52 / −0,43; eis +0,15 / +0,15)

| Voorwaarde | Verschil | Buren |
|---|---|---|
| D1 BTC als US100 boven 20 dagen staat | +0,09 / +0,05 | 10 dagen +0,04 / +0,49; 50 dagen −0,01 / −0,12 |
| D2 BTC als US100 over 5 dagen steeg | −0,14 / +0,13 | 3 dagen −0,22 / +0,06; 10 dagen +0,10 / +0,48 |
| D3 goud als zilver in 24 uur meedeed | −0,39 / −0,15 | 12 uur −0,37 / −0,04; 48 uur −0,18 / −0,07 |
| tegendeel van D3: zilver deed juist niet mee | +0,08 / +0,09 | |

**D afgewezen.** Opvallend: een gouduitbraak waar zilver ook meedoet is juist slechter.

**Stap E: twee bijna-treffers toch op de rekening** (afwijking van het plan, vastgelegd vóór de uitkomst). Los haalden ze de eis niet, dus de kans op toeval is groter. Daarom blijven de eisen voor rekening en controle precies gelijk, en telt alleen 2023–2026 als bewijs: dat heeft voor deze onderdelen nog niemand gezien.
- *E1:* BTC-trend alleen als de US100 hoger staat dan 10 handelsdagen terug (buur: boven zijn gemiddelde van 10 dagen).
- *E2:* geldstromen rond de maandwissel naast 1.3 Plus: A2 (indexen, laatste 5 dagen, 0,5% beweging per dag bij een gewone afwijking) plus B4 (valuta, 24 uur na de fixing, vier paren van 0,25%). Buren: half en anderhalf keer zo groot, alleen A2, alleen B4. Met de rem van 1.3. De dagwinst wordt om middernacht bijgeboekt; verlies binnen de dag telt dus nog niet mee en dat is te gunstig. Haalt E2 de eis, dan eerst echte trades met stop namaken.
- *E3:* E1 en E2 samen.
- **Eis:** 2018–2022 minstens 402 van 1.830 (1.3 Plus: 372) en hoogstens 2 procentpunt meer kwijt, en de buren ook boven 372. Dan één controle op 2023–2026 met de eisen van hierboven.

**Uitkomst E op 2018–2022** (van 1.830; FTMO + eigen broker)

| Versie | Geslaagd | Kwijt | Buren |
|---|---|---|---|
| 1.3 Plus | 372 | 0,3% | |
| E1 BTC alleen als US100 over 10 dagen steeg | 413 | 0,8% | boven gemiddelde van 10 dagen: **356** |
| E2 geldstromen maandwissel erbij | 421 | 0,1% | half 405, anderhalf 416, alleen B4 426, alleen A2 **367** |
| E3 E1 en E2 samen | 460 | 0,7% | |

**Volgens het plan afgewezen:** bij E1 en bij E2 ligt één buur onder 372. De winst van E2 komt van B4, en die viel hierboven al af.

**Kijkje op 2023–2026, vastgelegd vóór het bekijken.** E kan niet meer slagen. Toch één keer meten, puur om te weten of deze weg dicht kan: de losse reeksen A2 en B4, en de rekening met E1, E2, E3 en alleen B4. Zijn ze slecht, dan is de weg dicht. Zijn ze goed, dan gaan ze hoogstens op de volglijst voor koersen van na 19 december 2026, want de keuze is dan niet zuiver meer.

### Uitkomst ronde 120: niets beter dan 1.3 en 1.3 Plus

**Losse reeksen** (Sharpe na kosten)

| Regel | 2007–2014 | 2015–2022 | 2023–2026 |
|---|---|---|---|
| B4 valuta, 24 uur na de fixing | +0,81 | +0,70 | **−0,95** |
| A2 indexen, laatste 5 dagen van de maand | +0,59 | +0,45 | +0,24 |

**Rekening op 2023–2026** (van 183 starts per jaar, FTMO-kosten)

| Versie | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| 1.3 Plus | 65 | 84 | 120 | 72 | 341 |
| E1 BTC alleen als US100 over 10 dagen steeg | 69 | **62** | 148 | 82 | 361 |
| E2 geldstromen erbij | 59 | 84 | 131 | 67 | 341 |
| alleen B4 erbij | 68 | 85 | 123 | 68 | 344 |
| E3 E1 en E2 samen | 60 | 60 | 148 | 70 | 338 |

- **Geldstromen: weg dicht.** B4 zakt van +0,81 / +0,70 naar −0,95. De extra toets met vijf punten hield hem vooraf al tegen.
- **E1:** 20 hoger samen, maar 22 lager in 2024 en een buur die op de oude jaren zakt. Afgewezen; hoogstens op de volglijst voor koersen van na 19 december 2026.
- **Renteverschil:** in 2023–2026 +0,28 tot +0,57 (drie hoofdversies: +0,28, +0,57, +0,07), maar in de oude jaren negatief. Eén goede periode is geen bewijs. Bij dit kijkje zijn per ongeluk alle regels A–C afgedrukt en niet alleen A2 en B4. Voor A, B en C is 2023–2026 daarna dus niet meer ongezien.
- **Goud zonder zilver:** een gouduitbraak waar zilver ook meedoet is slechter in beide oude helften. Het verschil (+0,08 / +0,09) is te klein om iets mee te doen.
- **Niet volledig:** het artikel van Harvey was niet leesbaar, dus A is een eigen nabouw. De andere drie metingen (eigen broker, OANDA, extra glijden) zijn niet gedraaid, want niets haalde de eis.

**Opnieuw maken:** `python3 -B mini/stromen.py <npz ronde 99> <rente.csv> [nieuw]`, `python3 -B mini/fixing.py <npz> [nieuw]`, `python3 -B mini/bevestig.py <npz> <map zilver per uur> <uit>`. Rekening: opties `poort` en `stroom` in `o2/p38.cjs`. Zonder die opties geeft 1.3 nog steeds 68/76/137/80 en 1.3 Plus 65/84/120/72. Rentes: BIS, bestand WS_CBPOL. Ruwe koersen en rentes staan niet in GitHub.

## Ronde 121 — De pc staat niet dag en nacht aan (23 december 2026)

**Bericht van Cas:** "Ik doe niet meer via demo. Ik heb geen vps nog en op mijn pc 24/7 runnen geen goede optie." De demo telt dus niet meer mee. Ronde 106 mat al dat elke nacht uit een derde van de kans kost. Nieuw: hoeveel komt terug als de instap en de stop vóór het afsluiten als wachtende order bij de broker staan?

**Opzet, vastgelegd vóór de uitkomsten** (alleen meten, niets kiezen of afstellen)
- *Pc aan (Nederlandse tijd):* altijd; 7.30–23.00 uur; 17.00–23.00 uur; twee keer per dag een uur (8.00–9.00 en 21.00–22.00 uur). Elke dag, ook in het weekend.
- *Als de pc uit staat:* (0) niets: geen nieuwe instap, stops blijven staan waar ze staan. (1) de laatst berekende instap van de goudtrend en de BTC-trend staat klaar bij de broker, met zijn eigen stop. (2) ook de bijkopen erboven staan klaar, elk met een eigen stop.
- De Azië-trade (rond 3 à 4 uur 's nachts) kan niet klaarstaan, want die hangt af van koersen op dat moment. Stops schuiven niet op, en een gehaald doel wordt pas gezien als de pc weer aan staat.
- 1.3 en 1.3 Plus, FTMO-kosten, 183 starts per jaar, 2023–2026 en 2018–2022.
- *Te gunstig:* de grootte van een klaargezette order wordt in de test pas bij de instap bepaald.

**Uitkomst** (beide fases binnen 90 dagen, FTMO-kosten, van 183 per jaar; tussen haakjes: rekening kwijt binnen die 90 dagen)

| 1.3 Plus | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| **altijd aan** | 65 | 84 | 120 | 72 | **47%** (0,6%) |
| 7.30–23.00 uur | 35 | 49 | 84 | 12 | 25% (0,3%) |
| 7.30–23.00 uur, instap klaargezet | 43 | 77 | 100 | 14 | 32% (0,1%) |
| 7.30–23.00 uur, ook bijkopen klaargezet | 44 | 77 | 102 | 13 | 32% (1,1%) |
| 17.00–23.00 uur | 18 | 25 | 32 | 14 | 12% (4,9%) |
| 17.00–23.00 uur, instap klaargezet | 38 | 63 | 52 | 6 | 22% (6,2%) |
| 17.00–23.00 uur, ook bijkopen klaargezet | 38 | 68 | 64 | 0 | 23% (8,9%) |
| twee keer per dag een uur | 0 | 23 | 17 | 0 | 5% (0%) |
| twee keer per dag een uur, instap klaargezet | 24 | 54 | 77 | 11 | 23% (2,6%) |
| twee keer per dag een uur, ook bijkopen klaargezet | 14 | 66 | 73 | 38 | 26% (6,8%) |

1.3: altijd 49/72/139/66 (45%), 7.30–23.00 uur 31/46/62/0 (19%) en met klaargezette orders 34/81/109/14 (33%), 17.00–23.00 uur 1/9/36/15 (8%) en 38/67/71/2 (24%), twee uur per dag 0/17/6/0 (3%) en 14/66/69/39 (26%).

2018–2022 (van 915, 1.3 Plus): altijd 38/54/65/22/3 = 182; 7.30–23.00 uur 2/72/123/0/0 = 197, met klaargezette orders 189 en 178; 17.00–23.00 uur met alles klaargezet 0/70/78/0/0 = 148. In 2019 en 2020 beter dan altijd aan, in de andere drie jaren bijna nul.

- **Altijd aan blijft veel beter en gelijkmatiger.** Klaargezette orders halen ongeveer een derde van het verschil terug (25% naar 32%, tegen 47%). Het zwakste jaar blijft dan 13 of 14 van 183.
- **Conclusie:** een Windows-VPS is de oplossing, niet een andere tactiek. FTMO staat een VPS toe; niet inloggen vanuit of met een locatie in de Verenigde Staten (FTMO-pagina gelezen op 23 december 2026). Niet getest: het kantoor op een VPS.
- Opnieuw maken: `prak:{"aan":[[7.5,23]],"klaar":1}` in `o2/p38.cjs`. Controle: hetzelfde venster via de oude optie `uit:"nacht"` geeft in 2023 ook 35.
