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
