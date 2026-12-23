# TVW-ORB: rapport

Team van Wijk – Opening Range Breakout M15 op XAU/USD · 23 december 2026 · ronde 108

**Kort**

- De strategie is gebouwd zoals gevraagd: een eigen EA voor MT5, een kopje ORB in het kantoor (V27.47) en een deel voor het brein. Alles is getest.
- **Op goud verdient hij na kosten niets.** Zonder kosten komt hij op ongeveer nul uit. Met echte kosten kost elke trade gemiddeld 0,03 tot 0,05 keer het risico.
- Geen van de 380 instellingen, 20 filters en 48.640 combinaties haalde de eisen die vooraf vaststonden. Van 2007 tot en met 2026 was de basisvorm (1:1, vier sessies) in 3 van de 20 jaren positief.
- Naast 1.3 maakt hij de kans op beide fases binnen 90 dagen kleiner. Voor de challenge blijft 1.3 de keuze.
- **Advies:** laat de EA alleen meekijken. Het brein legt elke uitbraak vast en volgt tien eigen regels op nieuwe koersen. Geen echt geld en geen challenge.

R is het risico van een trade: +1R is een winst zo groot als de stop, −1R is de hele stop kwijt.

## Uitkomst

Gekozen is alleen op 2007–2018 (training). Daarna mocht 2019–2022 (validatie) een keuze nog afwijzen. 2023–2026 (test) mocht geen keuze veranderen. Helemaal blind was die testperiode niet: in ronde 104 hadden we een andere ORB op goud al op die jaren gezien.

| Eis, vooraf vastgelegd | Uitkomst | Gehaald |
|---|---|---|
| Training: t minstens 3 bij hoge kosten (t zegt hoe zeker een voordeel is) | hoogste t van de 380 is 2,5 | nee |
| Beter dan toeval | 52% kans dat zoveel instellingen zonder voorspellende waarde ook zo'n beste geven | nee |
| Validatie: positief bij hoge kosten, winstfactor minstens 1,10 | de beste (Azië een uur later, $20) geeft −0,039R | nee |
| Test: elk jaar positief bij echte kosten | dezelfde instelling verliest in 2023 | nee |
| Ticks hoogstens 0,03R slechter dan M5 | verschil gemiddeld 0,003R | ja |

Gemiddelde per trade over alle 380 instellingen (20 sessies en starttijden, 19 winstdoelen). Tussen haakjes: hoeveel instellingen in de plus stonden.

| Kosten | 2007–2018 | 2019–2022 | 2023–2026 |
|---|---|---|---|
| geen | +0,017R (211) | −0,004R (181) | −0,001R (173) |
| echt | −0,027R (84) | −0,051R (46) | −0,039R (60) |
| hoog (1,6 keer) | −0,069R (12) | −0,094R (12) | −0,076R (15) |
| 2,5 keer | −0,116R (3) | −0,142R (5) | −0,117R (3) |

### De vier varianten uit de video, 2023–2026

Start $10.000, risico 0,50% per trade, echte kosten, lots in stappen van 0,01. Terugval is gemeten op het vermogen, met open verlies erbij.

| Sessie | Doel | Trades | Winrate | Netto | Per maand | Terugval | Winstfactor | Sharpe | Per trade |
|---|---|---|---|---|---|---|---|---|---|
| Azië | $10 (A) | 973 | 37,6% | −31,5% | −0,75% | 37,1% | 0,85 | −0,81 | −0,078R |
| Azië | $15 (B) | 944 | 30,5% | −35,6% | −0,86% | 43,7% | 0,83 | −0,82 | −0,089R |
| Azië | $20 (C) | 931 | 26,5% | −23,4% | −0,47% | 37,3% | 0,90 | −0,37 | −0,051R |
| Azië | 1:1 (D) | 976 | 49,5% | −17,1% | −0,37% | 18,2% | 0,92 | −0,63 | −0,033R |
| Londen | $10 (A) | 997 | 42,6% | −20,9% | −0,44% | 24,0% | 0,91 | −0,59 | −0,045R |
| Londen | $15 (B) | 965 | 34,5% | −18,7% | −0,38% | 23,4% | 0,93 | −0,41 | −0,041R |
| Londen | $20 (C) | 930 | 30,5% | +8,2% | +0,25% | 21,3% | 1,03 | 0,21 | +0,021R |
| Londen | 1:1 (D) | 998 | 48,8% | −19,2% | −0,43% | 22,3% | 0,91 | −0,71 | −0,041R |
| New York | $10 (A) | 950 | 48,9% | −18,9% | −0,42% | 25,1% | 0,90 | −0,65 | −0,043R |
| New York | $15 (B) | 927 | 41,2% | −10,3% | −0,20% | 24,4% | 0,95 | −0,24 | −0,025R |
| New York | $20 (C) | 870 | 34,8% | −16,4% | −0,34% | 24,3% | 0,93 | −0,38 | −0,043R |
| New York | 1:1 (D) | 939 | 49,3% | −12,5% | −0,27% | 18,7% | 0,94 | −0,45 | −0,033R |
| Beurs 09:30 | $10 (A) | 900 | 57,2% | −3,4% | −0,05% | 17,5% | 0,98 | −0,10 | −0,011R |
| Beurs 09:30 | $15 (B) | 818 | 46,1% | −21,1% | −0,47% | 29,6% | 0,88 | −0,77 | −0,064R |
| Beurs 09:30 | $20 (C) | 773 | 41,3% | −19,3% | −0,42% | 24,7% | 0,90 | −0,64 | −0,062R |
| Beurs 09:30 | 1:1 (D) | 862 | 51,5% | −1,9% | −0,02% | 15,3% | 0,99 | −0,04 | −0,001R |

| Sessie | Doel | Gem. winst | Gem. verlies | Verwacht per trade | Langste verliesreeks | Beste maand | Slechtste maand |
|---|---|---|---|---|---|---|---|
| Azië | $10 (A) | $50,65 | −$35,73 | −$3,23 | 17 | +7,5% | −7,3% |
| Azië | $15 (B) | $61,64 | −$32,49 | −$3,77 | 30 | +7,8% | −8,9% |
| Azië | $20 (C) | $88,53 | −$35,39 | −$2,51 | 66 | +9,0% | −9,4% |
| Azië | 1:1 (D) | $39,40 | −$42,08 | −$1,75 | 8 | +3,8% | −4,1% |
| Londen | $10 (A) | $47,89 | −$39,24 | −$2,10 | 21 | +8,2% | −6,4% |
| Londen | $15 (B) | $70,74 | −$40,23 | −$1,94 | 21 | +9,2% | −6,1% |
| Londen | $20 (C) | $113,64 | −$48,70 | $0,88 | 21 | +12,0% | −6,2% |
| Londen | 1:1 (D) | $40,09 | −$41,96 | −$1,92 | 8 | +3,5% | −4,2% |
| New York | $10 (A) | $35,22 | −$37,67 | −$1,99 | 15 | +2,6% | −3,7% |
| New York | $15 (B) | $52,05 | −$38,38 | −$1,12 | 14 | +5,4% | −5,9% |
| New York | $20 (C) | $68,12 | −$39,30 | −$1,88 | 16 | +4,9% | −5,6% |
| New York | 1:1 (D) | $40,20 | −$41,73 | −$1,33 | 8 | +3,1% | −3,2% |
| Beurs 09:30 | $10 (A) | $34,30 | −$46,77 | −$0,38 | 8 | +4,7% | −3,2% |
| Beurs 09:30 | $15 (B) | $42,53 | −$41,14 | −$2,57 | 19 | +4,2% | −4,8% |
| Beurs 09:30 | $20 (C) | $51,75 | −$40,61 | −$2,50 | 19 | +5,6% | −4,8% |
| Beurs 09:30 | 1:1 (D) | $39,83 | −$42,76 | −$0,22 | 7 | +4,6% | −4,1% |

Alle 380 instellingen, met en zonder tweede instap en per periode, staan met dezelfde cijfers in [`uitkomst/varianten.csv`](uitkomst/varianten.csv) en in het kopje ORB.

### Per jaar

Vier sessies samen op de gewone starttijd, som van de trades bij 0,50% risico, echte kosten.

| Jaar | $10 (A) | $15 (B) | $20 (C) | 1:1 (D) |
|---|---|---|---|---|
| 2007 | +63,6% | −2,3% | +12,2% | −12,6% |
| 2008 | −21,1% | −2,6% | +18,2% | −21,9% |
| 2009 | +7,4% | +44,9% | +23,4% | −23,6% |
| 2010 | +0,6% | −5,4% | −12,3% | −8,8% |
| 2011 | −33,0% | +10,8% | +13,5% | −9,0% |
| 2012 | −26,7% | −32,6% | −53,5% | +4,4% |
| 2013 | −19,4% | −3,8% | −0,4% | −47,6% |
| 2014 | +35,6% | +65,8% | +22,9% | +16,7% |
| 2015 | +34,5% | +17,4% | +10,5% | +13,4% |
| 2016 | −15,2% | −35,0% | −8,1% | −15,0% |
| 2017 | −12,3% | −6,0% | +13,1% | −23,8% |
| 2018 | −26,9% | −42,0% | −70,7% | −31,1% |
| 2019 | +13,3% | +19,7% | −12,0% | −20,1% |
| 2020 | −25,4% | −12,4% | +4,8% | −8,9% |
| 2021 | −9,2% | −29,4% | −30,1% | −9,2% |
| 2022 | −24,8% | −40,9% | −67,7% | −13,6% |
| 2023 | −36,1% | −38,2% | −14,2% | −9,3% |
| 2024 | −32,6% | −53,4% | −22,8% | −13,9% |
| 2025 | +6,0% | +14,6% | +9,9% | −4,6% |
| 2026 | −20,8% | −15,5% | −23,1% | −18,9% |

1:1 staat in 3 van de 20 jaren in de plus, $10 in 7, $15 in 6 en $20 in 9. Per sessie voor 1:1:

| Jaar | Azië | Londen | New York | Beurs 09:30 |
|---|---|---|---|---|
| 2007 | −0,1% | −1,5% | +2,1% | −13,1% |
| 2008 | −7,0% | −3,3% | −10,1% | −1,5% |
| 2009 | −11,7% | −5,9% | −8,1% | +2,1% |
| 2010 | −1,3% | +0,5% | −0,4% | −7,6% |
| 2011 | +4,4% | −5,3% | −3,4% | −4,7% |
| 2012 | +0,7% | +13,0% | −5,2% | −4,1% |
| 2013 | −24,3% | +4,3% | −17,3% | −10,3% |
| 2014 | 0,0% | +3,8% | +3,9% | +9,0% |
| 2015 | −6,8% | +0,4% | +15,4% | +4,4% |
| 2016 | +4,6% | −3,4% | −14,9% | −1,3% |
| 2017 | −4,2% | −2,3% | −11,4% | −5,9% |
| 2018 | −6,5% | +10,3% | −18,1% | −16,8% |
| 2019 | −3,6% | +4,0% | −19,0% | −1,5% |
| 2020 | −1,0% | −7,5% | −4,6% | +4,2% |
| 2021 | +0,5% | −7,9% | +1,7% | −3,5% |
| 2022 | −7,2% | −4,1% | −6,6% | +4,3% |
| 2023 | −4,0% | −3,2% | −0,8% | −1,3% |
| 2024 | −3,3% | −3,6% | −7,6% | +0,6% |
| 2025 | −6,7% | −0,5% | +0,5% | +2,1% |
| 2026 | −0,2% | −9,0% | −6,8% | −2,9% |

Alle winstdoelen per sessie en jaar: [`uitkomst/jaren.csv`](uitkomst/jaren.csv).

### De beste instelling van dichtbij

Azië een uur later (10:00 in Tokio) met doel $20 is de enige van de 380 die bij echte kosten in alle drie de perioden per trade boven nul uitkomt. Toch is hij niet goed genoeg:

| Periode | Trades | Winrate | Netto | Per maand | Terugval | Winstfactor |
|---|---|---|---|---|---|---|
| 2007–2018 | 2316 | 16,0% | +1188,0% | +2,01% | 41,6% | 1,20 |
| 2019–2022 | 835 | 18,4% | −3,7% | +0,01% | 33,3% | 0,99 |
| 2023–2026 | 915 | 37,2% | +37,4% | +0,72% | 26,5% | 1,13 |
| alles, hoge kosten | 4072 | 21,3% | +412,3% | +0,85% | 53,9% | 1,06 |
| echte ticks 2021–2026 | 1122 | 26,6% | −4,0% | +0,01% | 37,3% | 0,99 |
| ticks, brede spread | 1075 | 24,3% | −44,5% | −0,90% | 55,0% | 0,81 |

Bijna alle winst komt uit 2007–2018, toen goud $650 tot $1.900 kostte en $20 een veel groter doel was dan nu. Op echte ticks blijft er de laatste vijf jaar niets over.

## Winstdoel

Gemiddeld per trade over de 20 sessies en starttijden, echte kosten.

| Winstdoel | 2007–2018 | 2019–2022 | 2023–2026 |
|---|---|---|---|
| $1 | −0,041R | −0,056R | −0,048R |
| $2 | −0,033R | −0,050R | −0,042R |
| $3 | −0,027R | −0,045R | −0,044R |
| $5 | −0,023R | −0,054R | −0,047R |
| $7,50 | −0,017R | −0,057R | −0,043R |
| $10 (A) | −0,003R | −0,054R | −0,049R |
| $15 (B) | +0,002R | −0,049R | −0,035R |
| $20 (C) | +0,016R | −0,053R | −0,019R |
| 1:0,5 | −0,040R | −0,052R | −0,045R |
| 1:1 (D) | −0,035R | −0,043R | −0,043R |
| 1:1,5 | −0,030R | −0,035R | −0,036R |
| 1:2 | −0,034R | −0,048R | −0,032R |
| 1:3 | −0,028R | −0,069R | −0,032R |
| 1x ATR | −0,039R | −0,055R | −0,044R |
| 2x ATR | −0,035R | −0,056R | −0,041R |
| 3x ATR | −0,035R | −0,048R | −0,040R |
| 0,5x range | −0,044R | −0,049R | −0,043R |
| 1x range | −0,034R | −0,045R | −0,039R |
| 2x range | −0,030R | −0,046R | −0,036R |

- Geen enkel doel is in alle drie de perioden positief. Kleine doelen ($1 tot $3) hebben een hoge winrate, maar één stop wist vele winsten uit.
- **Rangegrootte** (1:1, vier sessies): het minst slecht is een range van meer dan 1,5 keer normaal: −0,004R, +0,060R en −0,012R in de drie perioden. Een heel kleine range (tot 0,5 keer normaal) gaf −0,024R, −0,072R en −0,102R.
- **Omstandigheden die verlies geven:** alleen tegen de H4-trend in was in alle drie de perioden slechter dan gemiddeld (−0,046R, −0,041R, −0,068R). Met de trend mee was steeds iets beter, maar ook niet winstgevend.
- Een vast doel in dollars wordt vanzelf kleiner als goud duurder wordt: $10 was in 2007 ongeveer 1,5% van de prijs en nu 0,2%.

## Sessies

Gemiddeld per trade over de 19 winstdoelen, echte kosten. Gewone tijd is 09:00 Tokio, 08:00 Londen, 08:00 New York en 09:30 New York, met de eigen zomertijd van elke plaats.

| Sessie | Start | 2007–2018 | 2019–2022 | 2023–2026 |
|---|---|---|---|---|
| Azië | 60 min eerder | −0,083R | −0,130R | −0,085R |
| Azië | 30 min eerder | −0,057R | −0,070R | −0,071R |
| Azië | gewone tijd | −0,019R | −0,037R | −0,050R |
| Azië | 30 min later | +0,001R | −0,026R | −0,073R |
| Azië | 60 min later | +0,041R | −0,050R | +0,037R |
| Londen | 60 min eerder | +0,003R | −0,065R | +0,006R |
| Londen | 30 min eerder | +0,014R | −0,084R | −0,083R |
| Londen | gewone tijd | +0,007R | −0,040R | −0,029R |
| Londen | 30 min later | −0,015R | −0,021R | −0,056R |
| Londen | 60 min later | −0,013R | −0,057R | −0,079R |
| New York | 60 min eerder | −0,056R | −0,147R | −0,065R |
| New York | 30 min eerder | −0,071R | −0,054R | −0,081R |
| New York | gewone tijd | −0,050R | −0,076R | −0,031R |
| New York | 30 min later | −0,002R | −0,046R | +0,005R |
| New York | 60 min later | −0,034R | +0,005R | −0,035R |
| Beurs 09:30 | 60 min eerder | −0,002R | −0,046R | +0,003R |
| Beurs 09:30 | 30 min eerder | −0,033R | +0,005R | −0,035R |
| Beurs 09:30 | gewone tijd | −0,042R | +0,005R | −0,021R |
| Beurs 09:30 | 30 min later | −0,061R | −0,020R | −0,020R |
| Beurs 09:30 | 60 min later | −0,065R | −0,061R | −0,035R |

Uit het register van het brein (1:1, echte kosten, vier sessies samen):

| | 2007–2018 | 2019–2022 | 2023–2026 |
|---|---|---|---|
| maandag | −0,019R | −0,035R | +0,010R |
| dinsdag | +0,008R | −0,001R | −0,006R |
| woensdag | −0,071R | −0,041R | −0,047R |
| donderdag | −0,028R | −0,008R | −0,064R |
| vrijdag | −0,030R | −0,090R | −0,040R |
| BUY | −0,033R | −0,016R | −0,023R |
| SELL | −0,023R | −0,055R | −0,036R |

Geen dag en geen richting is in alle drie de perioden positief. Dinsdag en BUY zijn het minst slecht.

## Valse uitbraken

- 52% van de uitbraken sluit binnen een uur weer in de range. 48% raakt daarna zelfs de andere kant voor het einde van de sessie.
- Gemiddeld loopt de prijs 1,21 keer de stopafstand door. 39% haalt 1 keer de stopafstand, 18% haalt 2 keer en 9% haalt 3 keer.
- Uitbraken die later 1 keer de stopafstand halen, gaan eerst gemiddeld 0,37 keer de stopafstand tegen de positie in. Een kortere stop raakt dus ook veel winnaars.
- Een tweede instap na een valse uitbraak helpt niet: −0,006R, −0,005R en −0,003R per trade ten opzichte van alleen de eerste.
- Uitzetten na een slechte reeks helpt ook niet. Of de laatste 20, 60 of 120 trades samen nu winst of verlies gaven, het vervolg is in geen van beide gevallen in alle perioden positief.

## Filters

Verschil in R per trade met de basis, over vier sessies en 19 doelen, hoge kosten. Een filter hielp alleen als hij in training en validatie beter was, in minstens 3 van de 4 sessies, en in training met 99% zekerheid.

| Filter | 2007–2018 | 2019–2022 | 2023–2026 | Trades over | Haalt de eis |
|---|---|---|---|---|---|
| tweede instap | −0,006 | −0,005 | −0,003 | 134% | nee |
| EMA50/200 | +0,024 | +0,019 | +0,030 | 50% | nee |
| ATR hoog | 0,000 | +0,053 | +0,032 | 50% | nee |
| ATR laag | +0,003 | −0,042 | −0,023 | 52% | nee |
| volume ≥1x | +0,003 | +0,005 | +0,010 | 82% | nee |
| volume ≥1,5x | −0,006 | +0,018 | +0,032 | 56% | nee |
| range ≥0,75x | +0,002 | +0,022 | +0,009 | 72% | nee |
| range ≤1,5x | −0,002 | −0,020 | −0,008 | 85% | nee |
| spread ≤1,5x | 0,000 | 0,000 | 0,000 | 100% | nee |
| geen nieuws | +0,002 | −0,001 | −0,010 | 87% | nee |
| ≥25% buiten | +0,018 | +0,007 | +0,022 | 58% | nee |
| ≥50% buiten | +0,022 | −0,008 | +0,029 | 24% | nee |
| retest | −0,005 | −0,012 | −0,014 | 89% | nee |
| H1-trend | +0,018 | +0,014 | +0,030 | 54% | nee |
| H4-trend | +0,029 | +0,002 | +0,033 | 53% | nee |
| break-even 0,5R | +0,002 | −0,006 | −0,003 | 106% | nee |
| break-even 1R | −0,002 | −0,001 | −0,001 | 103% | nee |
| trailing 1R | −0,007 | −0,003 | 0,000 | 105% | nee |
| trailing 2 ATR | −0,011 | −0,012 | −0,006 | 109% | nee |
| helft op 1R | −0,003 | +0,001 | +0,001 | 103% | nee |
| sessie-einde dicht | +0,003 | −0,002 | +0,004 | 109% | nee |

- **Geen enkel filter haalt de eis, dus er zit er geen in de EA.** De trendfilters (EMA50/200, H1 en H4) schelen in alle perioden iets, maar het resultaat blijft negatief.
- Combinaties: 48.640 geprobeerd, 35.780 met minstens 300 trades. De beste heeft t 3,82. Toeval geeft in 18% van de gevallen ook zo'n beste. Van de 22 met t boven 3 haalde er geen een de validatie.
- De maximale spread kon pas vanaf 2021 gemeten worden en maakt geen verschil. Hij zit wel als veiligheid in de EA.

## Walk-forward en Monte Carlo

Elk jaar van 2010 tot en met 2026 de beste instelling van de drie jaar ervoor, daarna een jaar handelen:

| Keuze uit | Trades | Echte kosten | Hoge kosten | Jaren met winst | Som bij 0,50% |
|---|---|---|---|---|---|
| alle sessies | 3344 | −0,065R | −0,106R | 7 van 17 | −109,8% |
| Azië | 3699 | +0,080R | +0,024R | 11 van 17 | +148,2% |
| Londen | 3847 | −0,052R | −0,102R | 7 van 17 | −100,4% |
| New York | 2969 | −0,021R | −0,048R | 10 van 17 | −30,8% |
| Beurs 09:30 | 3081 | −0,037R | −0,063R | 8 van 17 | −56,9% |

Azië lijkt goed, maar dat komt vooral uit 2011–2019. 2020 tot en met 2023 gaven samen verlies (−25%), 2024 tot en met 2026 winst (+18%, +8% en +13%). Die laatste jaren zijn te weinig om op te bouwen: dezelfde instelling haalde de validatie niet.

Monte Carlo: 10.000 jaren uit blokken van 20 trades op echte ticks, echte kosten.

| Sessie en doel | Risico | Midden | Slechtste 5% | Beste 5% | Winstjaar | 5% per maand | Terugval >5% | >10% | >20% |
|---|---|---|---|---|---|---|---|---|---|
| Azië 1:1 (D) | 0,25% | −2,1% | −7,6% | +3,9% | 28% | 0,00% | 51% | 2% | 0% |
| Azië 1:1 (D) | 0,50% | −4,3% | −14,7% | +7,7% | 27% | 0,00% | 96% | 49% | 2% |
| Azië 1:1 (D) | 1,00% | −9,0% | −27,7% | +15,3% | 26% | 0,00% | 100% | 96% | 46% |
| Londen 1:1 (D) | 0,25% | −1,9% | −7,9% | +4,5% | 31% | 0,00% | 54% | 4% | 0% |
| Londen 1:1 (D) | 0,50% | −4,0% | −15,4% | +9,0% | 30% | 0,00% | 97% | 52% | 3% |
| Londen 1:1 (D) | 1,00% | −8,4% | −28,9% | +18,0% | 29% | 0,00% | 100% | 96% | 48% |
| New York 1:1 (D) | 0,25% | −2,1% | −7,5% | +3,5% | 27% | 0,00% | 49% | 3% | 0% |
| New York 1:1 (D) | 0,50% | −4,3% | −14,6% | +7,1% | 27% | 0,00% | 95% | 48% | 2% |
| New York 1:1 (D) | 1,00% | −9,0% | −27,5% | +13,9% | 26% | 0,00% | 100% | 95% | 44% |
| Beurs 09:30 1:1 (D) | 0,25% | +0,4% | −5,6% | +7,4% | 55% | 0,00% | 28% | 1% | 0% |
| Beurs 09:30 1:1 (D) | 0,50% | +0,7% | −11,0% | +15,3% | 54% | 0,00% | 85% | 27% | 0% |
| Beurs 09:30 1:1 (D) | 1,00% | +0,9% | −21,3% | +32,2% | 53% | 0,02% | 100% | 84% | 24% |
| Azië +60m $20 (C) | 0,25% | +0,1% | −12,6% | +14,0% | 50% | 0,00% | 88% | 33% | 1% |
| Azië +60m $20 (C) | 0,50% | −0,5% | −23,9% | +29,1% | 49% | 0,01% | 100% | 87% | 29% |
| Azië +60m $20 (C) | 1,00% | −3,3% | −43,1% | +61,7% | 46% | 2,26% | 100% | 100% | 85% |

## Risico per trade

Gemiddeld over de vier sessies en 19 doelen, 2023–2026, echte kosten, start $10.000.

| Risico | Netto | Per maand | Terugval | Slechtste terugval | Instellingen met winst |
|---|---|---|---|---|---|
| 0,10% | −1,7% | −0,04% | 3,2% | 9,4% | 9 van 76 |
| 0,25% | −6,2% | −0,13% | 10,0% | 25,1% | 6 van 76 |
| 0,50% | −13,5% | −0,29% | 20,5% | 43,7% | 4 van 76 |
| 0,75% | −19,7% | −0,43% | 29,4% | 58,6% | 3 van 76 |
| 1,00% | −26,0% | −0,59% | 37,8% | 70,3% | 4 van 76 |

Meer risico maakt het verlies alleen groter. Bij 0,10% op $10.000 past het kleinste lot bij bijna de helft van de uitbraken niet, dan opent de EA geen trade. Alles per instelling: [`uitkomst/risico.csv`](uitkomst/risico.csv).

## Uitvoering op echte ticks

Vijf jaar echte ticks (286,8 miljoen, mei 2021 tot mei 2026) naast dezelfde jaren op M5, gemiddeld over de vier sessies en de doelen $10, $15, $20 en 1:1:

| | R per trade |
|---|---|
| M5, echte kosten | −0,041 |
| echte ticks, echte kosten | −0,044 |
| echte ticks, een seconde later uitgevoerd | −0,046 |
| echte ticks, hoge kosten | −0,088 |
| echte ticks, brede spread uit het tickbestand | −0,106 |

De M5-test is dus geen rooskleuriger beeld dan de ticks. De spread bepaalt het meeste.

## Vergelijking

Zelfde koersen, hoge kosten en startdagen als bij onze andere strategieën. Kans dat beide challenge-fases binnen 90 dagen lukken, 183 starts per jaar:

| Strategie | Risico | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|---|
| 1.0 funded | 0,60% | 31% | 40% | 78% | 34% | 46% |
| 1.2 geen haast | 0,70% | 36% | 40% | 74% | 42% | 48% |
| 1.3 snel challenge | 0,80% | 41% | 44% | 83% | 43% | 53% |
| TVW-ORB 1:1 (D), vier sessies | 0,25% | 0% | 0% | 0% | 0% | 0% |
| TVW-ORB 1:1 (D), vier sessies | 0,50% | 0% | 4% | 1% | 0% | 1% |
| TVW-ORB $10 (A), vier sessies | 0,50% | 1% | 7% | 0% | 0% | 2% |
| TVW-ORB $20 (C), Azië een uur later | 0,50% | 3% | 7% | 0% | 0% | 2% |

Geld per maand als je funded bent (61 starts van een jaar) en de kans dat je de rekening binnen een jaar verliest:

| Strategie | Risico | 2023 | 2024 | 2025 | 2026 | Rekening kwijt 2023 / 2024 / 2025 / 2026 |
|---|---|---|---|---|---|---|
| 1.0 funded | 0,60% | +2,48% | +3,14% | +5,89% | +0,38% | 0% / 0% / 0% / 0% |
| 1.2 geen haast | 0,70% | +2,35% | +2,52% | +5,92% | +1,16% | 0% / 0% / 0% / 0% |
| 1.3 snel challenge | 0,80% | +2,19% | +1,47% | +4,13% | +0,70% | 18% / 66% / 41% / 0% |
| TVW-ORB 1:1 (D), vier sessies | 0,25% | −0,54% | −0,35% | −0,32% | −0,61% | 0% / 0% / 0% / 0% |
| TVW-ORB 1:1 (D), vier sessies | 0,50% | −0,69% | −0,45% | −0,45% | −0,78% | 0% / 0% / 0% / 0% |
| TVW-ORB $10 (A), vier sessies | 0,50% | −0,04% | −0,36% | −0,58% | −0,84% | 90% / 8% / 0% / 0% |
| TVW-ORB $20 (C), Azië een uur later | 0,50% | −0,02% | +0,57% | +0,52% | +1,15% | 0% / 0% / 0% / 0% |

ORB naast 1.3 in dezelfde challenge:

| Pakket | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| **1.3 alleen** | **41%** | **44%** | **83%** | **43%** | **53%** |
| met ORB $10, vier sessies, 0,25% | 33% | 40% | 78% | 39% | 47% |
| met ORB 1:1, vier sessies, 0,25% | 27% | 44% | 80% | 44% | 49% |
| met ORB Azië een uur later $20, 0,50% | 27% | 46% | 70% | 45% | 47% |

De eis was dat geen enkel jaar slechter wordt. In 2023 zakt elk pakket flink, dus ORB komt niet naast 1.3. Cijfers: [`uitkomst/naast-1.3.csv`](uitkomst/naast-1.3.csv).

**Oordeel van het team:** voor de challenge blijft 1.3 de keuze en voor funded 1.2. ORB alleen om van te leren. In het kopje ORB staat het oordeel per medewerker en kun je het team er met AI verder over laten praten.

## Jullie doelen

| Doel | Uitkomst |
|---|---|
| 5% per maand | Nee. De beste van 95 instellingen haalde in 2023–2026 0,99% per maand bij 0,50% risico (Azië een uur later, 1:2). In 2019–2022 verloor die 19,6%. |
| Terugval onder 5% | Nee. Bij 0,50% risico liep hij van 7% tot 44%. Alleen met 0,10% risico blijft hij gemiddeld op 3%, maar dan nog steeds met verlies. |
| Nooit boven 20% terugval | Bij 0,50% risico bleven 56 van de 95 instellingen in 2023–2026 onder 20%. |
| Stabiel op lange termijn | Nee. 1:1 was in 3 van de 20 jaren positief. |
| Behoud van kapitaal | Nee. Gemiddeld −13,5% in vier jaar bij 0,50% risico. |
| Propfirm | Nee. Bij 0,50% risico haalt hooguit 2% van de starts beide fases binnen 90 dagen, bij 0,90% risico 6%. |
| 15% consistency rule | Van alle kwartalen in 2023–2026 eindigde 42% in de plus en voldeed 5% aan de regel. De EA kan hem afdwingen met ConsistentiePct = 15. |

## Het brein

- Het register bevat 25.286 uitbraken uit 2007–2026, elk met 13 kenmerken en de uitkomst van alle 19 winstdoelen. Elke nieuwe uitbraak op jouw MT5 komt erbij en wordt bewaard.
- Het brein bedenkt zelf regels en toetst ze. Bij het bouwen zijn er 100.000 getest: 10.858 goed in training, 442 ook in validatie, 96 ook in de test. De sterkste regel gaf +0,72R per trade in training, −0,15R in validatie en −0,07R in de test.
- Daarom telt geen regel mee op oude koersen alleen. Tien regels lopen nu in proef op nieuwe uitbraken, met een oordeel na 60, 120 en 240 stuks. Het eerste oordeel komt per regel na 9 maanden tot ruim 2 jaar, het laatste na 3 tot 9 jaar. Een sterk voordeel valt eerder op, een klein voordeel duurt lang.
- Alleen een gevalideerde regel gaat naar de EA, en die gebruikt hem pas als jij KennisVanBrein aanzet. Nu zijn er nul.
- Controle of het echt leert: met een nep-voordeel van 0,45R in de nieuwe uitbraken bevestigde het brein een regel na 70 uitbraken. Met nieuwe uitbraken op puur toeval keurde het in vier proeven van vijf jaar geen enkele van de 24 beoordeelde regels goed.

## De werkende code

| Bestand | Wat het doet |
|---|---|
| [`kantoor/TVW-ORB.mq5`](../../kantoor/TVW-ORB.mq5) | De EA: range, blauwe lijnen, uitbraak op M15-slot, lots uit de contractgegevens van MT5, alle grenzen, status en logboek |
| [`kantoor/Programma/orb-motor.cjs`](../../kantoor/Programma/orb-motor.cjs) | De regels: sessies met zomertijd, range, winstdoelen, kenmerken, lots |
| [`orb-live.cjs`](../../kantoor/Programma/orb-live.cjs), [`orb.cjs`](../../kantoor/Programma/orb.cjs) | Live stand uit MT5, logboek van de EA, starten van het brein |
| [`orb-boek.cjs`](../../kantoor/Programma/orb-boek.cjs), [`orb-brein.cjs`](../../kantoor/Programma/orb-brein.cjs), [`orb-proces.cjs`](../../kantoor/Programma/orb-proces.cjs) | Register, tien vragen, eigen regels, proeven op nieuwe uitbraken |
| [`orb.js`](../../kantoor/Programma/orb.js), [`orb-onderzoek.js`](../../kantoor/Programma/orb-onderzoek.js) | Het kopje ORB |
| [`motor.cpp`](motor.cpp) en de scripts hiernaast | De backtests |
| [`ea/`](ea/) | Draait de echte code van de EA op echte ticks |

De EA kan alleen op een demo handelen. Dat zit vast in de code. Standaard kijkt hij mee, met 0,25% risico, een daglimiet van 3% en een stop na 5% terugval. Geen martingale, geen grid, geen verdubbeling.

## Proeven

| Proef | Uitkomst |
|---|---|
| Twee los geschreven backtestmotoren | 1.219.339 trades vergeleken, 5 verschillen (afronding precies op de stop) |
| Echte EA-code tegen de backtest, vijf jaar ticks, 1:1 | 4.795 trades met dezelfde instap, richting en afloop. 4.784 sluiten binnen 2 seconden van elkaar, 11 schelen meer door afronding van de prijs. 5 ontbreken: 3 stonden nog open op de knip van de test, 2 weigerde de EA omdat de koers te laat kwam |
| Idem met tweede instap en doel $10 | 6.798 trades, 6.778 binnen 2 seconden, 8 ontbreken om dezelfde redenen |
| 28 situaties met de EA: herstart, noodstop, verkeerde rekening, daglimiet, nieuws, weekend, netting en meer | 28 goed |
| De EA in de stand van de Strategietester, vijf jaar ticks, beide instellingen | 4.795 en 6.798 trades, precies dezelfde als gewoon |
| MetaEditor van MetaQuotes | 0 fouten, 0 waarschuwingen |
| Stand van de EA tegen het kantoor | 17.916 momenten, alle ranges en statussen gelijk |
| Kantoor minuut voor minuut nagespeeld, met beide zomertijdwissels en kerst | 158.400 minuten, 320 uitbraken gelijk aan los geschreven regels, hooguit 37 seconden later gezien |
| Kopje ORB in een echte browser | 23 controles goed, op breed scherm, laptop en telefoon |
| Bestaande kantoorproeven | alle 16 goed; ordertests regel voor regel gelijk aan V27.46 |

Een alleen-prikkende lont gaf nooit een uitbraak, en een range is na het vastzetten nooit veranderd.

## Gevonden problemen

| Probleem | Hersteld door |
|---|---|
| Noodstop aan, maar de EA kon nog een positie sluiten terwijl hij alleen meekeek | Sluiten mag alleen als de EA zelf mag handelen |
| Sluiten op het einde van New York viel samen met de dagpauze van goud: 13 van de 58 keer een uur later of na het weekend | Sluit nu 5 minuten voor het einde |
| Daglimiet telde open stops niet mee: slechtste dag −2,26% bij een limiet van 1,5% | Open risico telt nu mee, slechtste dag −1,50% |
| Een trade van gisteren verborg de status van de nieuwe sessie | Status per sessiedag |
| Na een tweede trade stonden richting en prijzen van twee uitbraken door elkaar | Beide volgen dezelfde trade; oude prijzen verdwijnen |
| Dag zonder koersen (feestdag) bleef op RANGE OPBOUWEN staan | Wordt SESSIE AFGEROND met de reden erbij |
| Een lopende candle kon als gesloten tellen als het koersbestand oud was | Telt pas mee als het bestand na het einde van de candle is geschreven |
| Register knipte trades af na 7 dagen: 3 van 602 regels anders dan de backtest | Wacht nu 28 dagen |
| ORB-trades konden de lessen van 1.3 uit het geheugen duwen | Eigen plek voor ORB in Leren van trades |
| In de Strategietester geeft MT5 servertijd in plaats van UTC. Elke sessie zou daar 2 of 3 uur verkeerd beginnen | De EA rekent daar zelf terug naar UTC, ook bij zomertijd. Hij blijft er ook van de bestanden van het kantoor af |

## Onderbouwde verbeteringen

1. **Kosten eerst.** Zonder kosten staat de strategie op ongeveer nul. De kosten zijn 0,04 tot 0,05R per trade, meer dan het beste filter oplevert. Voor een vervolg is dus een markt nodig met lagere kosten ten opzichte van de range. In [ronde 104](../onderzoek-vanaf-100.md) zijn ook BTC en US100 getest, zonder succes.
2. **Alleen met de trend mee** scheelt in alle perioden 0,02 tot 0,03R. Niet genoeg, wel de beste richting voor nieuwe regels. Het brein zoekt daar al in.
3. **Niet doen:** kleine doelen van $1 tot $3, een tweede instap, retest, break-even, trailing of deelwinst. Geen daarvan maakte het in alle perioden beter.
4. **Azië volgen.** Azië een uur later met $20 is de enige van de 380 die bij echte kosten in alle drie de perioden boven nul bleef. Negen van de tien regels in proef gaan over Azië. Nieuwe uitbraken moeten uitwijzen of dat echt is.

## Wat ontbreekt

- Echte spread van vóór mei 2021. Daar is 0,004% van de prijs gebruikt, zoals jouw broker nu rekent.
- Nieuwstijden van 8 april tot en met december 2025, behalve de Fed-besluiten.
- De echte ordervertraging en nachtrente van jouw broker, en ticks na 22 mei 2026. Voor nachtrente is 0,02% per nacht (BUY) en 0,005% (SELL) gebruikt, op woensdag drie keer.
- Een test in de Strategietester van MT5 zelf. Die vraagt een ingelogde rekening en die heb ik hier niet. De EA is er klaar voor: Beeld > Strategietester, TVW-ORB, XAUUSD, M15, elke tick op basis van echte ticks. Hij handelt daar altijd. Zet `MaxTerugvalPct` op 20, anders stopt hij al bij 5% onder de top. De nieuwsrem werkt daar niet, want MT5 heeft in de tester geen agenda. Volgt je broker niet New York + 7 uur, vul dan `TesterUren` in.
- Een echte demoperiode. Die begint pas als jij de EA aanzet.

## Zelf narekenen

Koersen staan niet in de repo. Goud M5 komt van OANDA en uit jouw MT5-export, ticks van Hugging Face `CarlosSilva1/xauusd-ticks` (CC-BY 4.0), nieuws van Forex Factory (MIT) en het Amerikaanse publicatierooster.

```
# vanuit de map onderzoek; <uitkomsten> = map met de .bin-bestanden van de motor
node orb/balken.cjs <XAU_M5.csv> <uitmap> [tickmap]              koersen klaarzetten
g++ -O2 -std=c++17 -o motor orb/motor.cpp                        motor bouwen
./motor <M5.bar> echt <uit.bin> 0-19 2007 2026 <nieuws.csv> alles
node orb/filters.cjs <uitkomsten> M5_hoog                        filters
node orb/rapport.cjs <uitkomsten> orb/uitkomst                   tabellen
node orb/ea/proef.cjs ../kantoor/TVW-ORB.mq5 <M5.bar> <tickmap> <werkmap>
node orb/ea/stand.cjs <werkmap> <M5.bar> <tickmap>
node checks/orb-live.cjs 2026-03-02 2026-04-04
DEEL=kantoor KLOK=1797502020000 TVW_PROG=../kantoor/Programma bash checks/fund-run.sh checks/orb-e2e.cjs
```

Opzet vooraf en het verloop van de ronde staan in [`../onderzoek-vanaf-107.md`](../onderzoek-vanaf-107.md#ronde-108-tvw-orb-opening-range-breakout-op-m15-claude). Dit zijn uitkomsten van het verleden, geen belofte.
