# Onderzoek vanaf ronde 160

Vervolg op `onderzoek-vanaf-155.md`. Zelfde afspraken: plan en eisen vóór de uitkomst, kiezen op oude jaren, één controle, niets inbouwen zonder een ja van Cas.

## Ronde 160: de bitcointrend verbeteren op jaren waar hij nooit op gemaakt is (Claude, 31 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken."

### Plan (vastgelegd vóór elke uitkomst)

**Waarom dit nieuw is.** De bitcointrend (instap boven het hoogste punt van 96 uur, drie eenheden met 1 uurbeweging ertussen, stop 3 uurbewegingen, daarna het laagste punt van 24 uur) is gekozen op 2018 en later. Zijn eigen instellingen zijn nooit apart getoetst; bij goud wel (ronde 110, 41 details). Sinds ronde 159 zijn er bitcoinkoersen per uur vanaf augustus 2011. Daarmee kan er gekozen worden op jaren die nog nergens voor gebruikt zijn.

**Versies, telkens één ding anders dan nu (43):**
- *Instap:* 24, 48, 72, 144, 192, 240 uur. *Uitstap:* laagste punt van 12, 36, 48, 72, 96 uur. *Stop:* 2, 4, 5, 6 uurbewegingen. *Eenheden:* 1, 2, 4, 6. *Afstand tussen eenheden:* 0,5, 1,5, 2 uurbewegingen. *Uurbeweging gemeten over:* 24, 96, 168 uur.
- *Tijd:* na 24, 48 of 72 uur dicht als de trade dan niet op winst staat. *Nacht:* elke dag voor de rente dicht wat niet op winst staat.
- *Stop naar de instapprijs* bij 1 of 2 keer de inzet winst. *Meeschuivende stop* op 3, 5 of 8 uurbewegingen onder de top, naast de uitstap van 24 uur.
- *Alleen instappen* als de markt rustig is, of juist druk (uurbeweging van 2 dagen onder of boven die van 20 dagen), of als de koers boven het gemiddelde van 20, 50 of 100 dagen staat.
- *Naar beneden:* gespiegeld, los en samen met omhoog. Eerder afgewezen in rondes 99 en 107, maar op koersen vanaf 2018 en voor 90 dagen; hier op nieuwe jaren.

**Meten.** Per dag in R (1 R = de inzet van één eenheid), open trades elke dag meegeteld, hoogstens 2% per idee zoals de robot. Kosten van FTMO, twee keer: (1) als deel van de prijs zoals nu, (2) meegegroeid met de beweging, zodat een trade toen in verhouding even duur is als nu (bitcoin bewoog toen veel meer, dus anders tellen kosten te weinig).

**Trap 1, kiezen op 2011–2013, 2014–2015 en 2016–2017.** Door mag een versie die, met allebei de kosten: over alle jaren samen een Sharpe heeft die minstens 0,10 hoger is, in minstens twee van de drie blokken beter is, en waarvan de buren (de waarden ernaast) samen ook beter zijn dan nu. Slagen er twee of meer uit verschillende groepen, dan mag de beste combinatie van twee mee.
**Trap 2, bevestigen op 2018–2020 en 2021–2022.** Sharpe over alles beter, en in geen van beide meer dan 0,10 lager.
**Trap 3, als hele rekening op 2018–2022** (echte robotcode, vier klokken): Challenge halen minstens 2 punten meer geslaagd of Funded houden minstens 10% meer per maand; de andere hoogstens 1 punt of 5% minder; geen extra verloren funded rekening. Hoogstens drie versies.
**Trap 4, één controle op 2023–2026** (vier klokken): Challenge halen en Funded houden allebei minstens gelijk, zwakste jaar hoogstens 1 punt lager, geen verloren funded rekening.

**Aanpassing na de controle van de koersen, vóór de eerste uitkomst van een versie.**
- Bitstamp heeft in 2011 in 96% en in 2012 in 33 tot 87% van de uren geen beweging. De uurbeweging is dan bijna nul en de trades worden onzin. Ik gebruik alleen kwartalen met hoogstens 5% stille uren: vanaf april 2013.
- Onze eigen reeks is in 2016 ook te dun (10 tot 21% stille uren, van Gemini) en geeft daar +418R tegen +89R op Bitstamp. Trap 1 loopt daarom helemaal op Bitstamp (2017 erbij gehaald, zelfde openbare bron).
- De drie blokken worden even lang: april 2013–oktober 2014, november 2014–mei 2016 en juni 2016–december 2017. De eisen blijven gelijk.

### Trap 1: zes versies halen de eis op 2013–2017

Programma: `prive/btctrend.cpp` (nagespeeld naast de trend van `prive/blokken.py`: elk jaar 2016–2022 precies gelijk), uitdraai `prive/btctrend.py`. Sharpe per blok en samen, met de kosten van nu (tussen haakjes het verschil met nu, ook met meegegroeide kosten).

| Versie | Blok 1 | Blok 2 | Blok 3 | Samen | R per jaar |
|---|---|---|---|---|---|
| **Nu** | 2,02 | 1,75 | 2,73 | 2,16 | 98 |
| Uitstap op het laagste punt van 12 uur | 2,75 | 1,79 | 3,19 | 2,61 (+0,45 / +0,48) | 102 |
| Stop 6 uurbewegingen | 2,24 | 1,98 | 2,75 | 2,33 (+0,16 / +0,13) | 58 |
| Stop 5 uurbewegingen | 2,16 | 1,97 | 2,75 | 2,28 (+0,12 / +0,12) | 67 |
| Eén eenheid | 2,14 | 1,95 | 3,03 | 2,39 (+0,22 / +0,22) | 46 |
| Twee eenheden | 2,15 | 1,88 | 2,89 | 2,32 (+0,16 / +0,15) | 85 |
| Stop schuift mee, 8 uurbewegingen onder de top | 2,23 | 1,72 | 2,90 | 2,31 (+0,14 / +0,15) | 107 |

Beste combinatie van twee: uitstap 12 uur met één eenheid (+0,63 / +0,65). De andere 37 versies halen de eis niet: andere trendlengtes, latere uitstap, krappere stop, meer eenheden, andere afstand, tijdregels, 's nachts dicht, stop naar de instapprijs, rustig of druk, boven een daggemiddelde, en naar beneden.

### Trap 2: op 2018–2022 vallen de mooiste af

| Versie | 2018–2020 | 2021–2022 | Samen (verschil, ook met meegegroeide kosten) | Oordeel |
|---|---|---|---|---|
| **Nu** | 1,39 | −0,62 | 0,88 | |
| Uitstap 12 uur | 1,16 | −0,58 | 0,75 (−0,13 / −0,09) | **afgewezen** |
| Eén eenheid | 1,34 | −0,53 | 0,82 (−0,06 / −0,06) | afgewezen |
| Twee eenheden | 1,39 | −0,54 | 0,88 (−0,00 / +0,01) | afgewezen |
| Uitstap 12 uur met één eenheid | 1,07 | −0,52 | 0,63 (−0,24 / −0,23) | **afgewezen** |
| Stop 6 | 1,44 | −0,42 | 0,94 (+0,07 / +0,08) | door |
| Stop 5 (zelfde groep, buur van 6) | 1,41 | −0,37 | 0,93 (+0,05 / +0,06) | door via stop 6 |
| Meeschuivend 8 | 1,59 | −0,68 | 0,96 (+0,08 / +0,08) | door |

De snelle uitstap leek op 2013–2017 de grote winst: een vlak plateau (8 tot en met 20 uur allemaal beter), in elk blok. Toch is hij op 2018–2020 slechter. Zonder deze tweede stap was hij ingebouwd.

### Trap 3: op de hele rekening scheelt het niets

Echte robotcode in de proefbank, alleen de bitcointrend anders (`bstop=6` en `btrail=8` in `losse-robot/sim.cpp`; met beide uit zijn 15 oude uitkomsten tot op de regel gelijk). 2018–2022, vier klokken, zelfde starts.

| Versie | Challenge halen, geslaagd 2018 / 2019 / 2020 / 2021 / 2022 | Samen | Alles kwijt | Funded houden per maand | Oordeel |
|---|---|---|---|---|---|
| **Nu** | 39 / 81 / 95 / 31 / 1% | 49,2% | 2,0% | 0,68% | |
| Meeschuivend 8 | 39 / 81 / 93 / 31 / 1% | 48,9% | 1,9% | 0,68% | **afgewezen** (−0,3 punt, funded gelijk) |
| Stop 6 (17 van de 20 klok-jaren) | 26 / 74 / 95 / 43 / 1% | 47,7% (nu 50,7%) | 1,5% (nu 2,2%) | gestopt | **afgewezen** (−3,0 punt) |

Eis was 2 punten meer of 10% meer per maand. Stop 6 is na 17 klok-jaren gestopt: hoogstens 1 punt minder was niet meer haalbaar. **Trap 4 (2023–2026) is niet geopend.**

*Waarom het verdampt:* bitcoin is een derde van het risico, en een Sharpe van 0,08 meer op dat deel is op de hele rekening minder dan het afronden op lots. Een ruimere stop maakt de winst per trade kleiner, terwijl de inzet per trade vastligt; daardoor duurt het doel van 10% langer.

*Let op bij oude tabellen:* Challenge halen op 2018–2022 is over vier klokken 49%, niet 53 of 54% (dat was gemeten op een of twee klokken).

### Bijvangst: het privéaccount stond in 2016 en 2017 te hoog

De dunne koersen van Gemini (2016 tot augustus 2017: bitcoin 15%, ether 40% stille uren in 2016) zitten ook in de cijfers van het privéaccount. Opnieuw gedraaid met Bitstamp (bitcoin) en Bitfinex (ether) voor die tijd (`prive/dun.py`); vanaf augustus 2017 is alles gelijk. De sweep op bitcoin alleen: 2016 van +125 naar −2R en 2017 van +234 naar +171R (met de duurdere kosten van toen).

| Jaar (0,58% risico, 10.000 dollar, hele lots) | Voorheen | Verbeterd | Verschil |
|---|---|---|---|
| 2016 | +64% | +34% | −30 |
| 2017 | +286% | +214% | −72 |
| 2018 (zwakste) | +3% | +3% | 0 |
| 2019 / 2020 / 2021 / 2022 | +129 / +167 / +30 / +12% | +130 / +164 / +30 / +12% | klein (afronden op lots) |
| 2023 / 2024 / 2025 / 2026 | +97 / +48 / +145 / +52% | +95 / +48 / +145 / +52% | klein |
| **Per maand** | 5,0% | **4,7%** | −0,3 |
| Grootste val binnen een jaar | −28% | −28% | 0 |

Met 0,30% risico 2,5 in plaats van 2,7% per maand. De keuzes blijven staan: bij 30% val geeft trend 50 dagen met break-even bij +1 nu 4,8% per maand, tegen 4,2 / 2,5 / 3,1% voor 25, 100 en 200 dagen, 3,8% voor vier lijnen samen, 4,3% zonder break-even en 4,6% met break-even bij +0,5. De regels veranderen niet; `TACTIEK.md` is aangepast. "Elk jaar winst voor de sweep op alleen bitcoin" (ronde 149) klopt niet meer voor 2016 (rond nul).

**Ook bij ronde 159:** de uitkomsten van 2011 en 2012 (trend −29 / −18R, sweep +16 / +75R) zeggen bijna niets, omdat Bitstamp toen in 33 tot 97% van de uren stilstond. 2013, 2014 en 2015 zijn wel goed gemeten en in alle drie wint zowel de trend als de sweep. De conclusie van die ronde blijft dus staan, met één jaar minder bewijs.

### Conclusie van ronde 160

**De bitcointrend blijft zoals hij is.** 43 andere instellingen en één combinatie: zes slagen op 2013–2017, drie daarvan (stop 5, stop 6, meeschuivend 8) ook op 2018–2022, en geen enkele helpt de hele rekening. **Niet opnieuw proberen**, vooral de snelle uitstap (12 uur) niet: die lijkt op 2013–2017 prachtig en faalt daarna.

**Narekenen** (Bitstamp-uren maken met `blind12.py`, zelfde openbare bron, 2016 en 2017 erbij; werkmap van de proefbank met `TVW_KLOK` en `candles`):

```
g++ -O3 -march=native -std=c++20 -o btctrend prive/btctrend.cpp
python3 prive/btctrend.py ./btctrend <Bitstamp BTC.bin> kies                          # trap 1
python3 prive/btctrend.py ./btctrend <eigen BTC.bin tot eind 2022> bevestig K=6 tr=8  # trap 2
sim starten <werkmap> <jaar> ... btrail=8   (of bstop=6)                              # trap 3, opdracht als in rondes 154 en 157
python3 prive/dun.py haal eth.csv && python3 prive/dun.py maak <TVW_DATA> <nieuw> <BTC.bin> eth.csv && TVW_DATA=<nieuw> python3 prive/drie.py lots
```

## Ronde 161: Standard of Swing, de hele weg gemeten (Claude, 31 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken."

### Plan (vastgelegd vóór elke uitkomst van deze ronde)

**Waarom dit.** Betere trades zijn na zestig rondes bijna niet meer te vinden. Eén ding was in ronde 154 wel duidelijk beter: Funded houden op een Swing-rekening van FTMO, waar alles open mag blijven in het weekend, op feestdagen en rond nieuws: +23% op 2018–2022 en +29% op 2023–2026. Dat was op twee klokken met 16 starts per jaar en alleen het funded deel. Nog nooit gemeten: de hele weg in geld, op vier klokken, en de strenge Swing (sinds 17 december 2026 voor kopers uit "bepaalde landen": 3% dagverlies en 6% in fase 2; welke landen dat zijn staat alleen in het bestelformulier). FTMO schrijft dat Standard later nooit Swing kan worden en Swing wel Standard, bij elke nieuwe rekening ([FTMO](https://ftmo.com/en/faq/can-i-modify-my-platform-or-account-type), gelezen op 31 december 2026). Cas moet dit dus weten vóór hij koopt.

**Eerlijk vooraf.** Van het funded deel is de uitkomst op twee klokken al bekend. Dit is een meting voor een keuze, geen blinde proef.

**Versies** (echte robotcode, vier klokken, 10.000 dollar, kosten en lots van nu):
- *N, nu:* Standard, Challenge halen met de instapregel (E2) en daarna Funded houden.
- *S5, gewone Swing:* 5% dagverlies en 5% in fase 2, hefboom goud 1:15 en bitcoin 1:1. Challenge halen hetzelfde. Funded laat alles open, maar opent geen goudtrade in de laatste twee uur voor een pauze of rond groot nieuws.
- *S3, strenge Swing:* zoals S5 met 3% dagverlies en 6% in fase 2. Open risico plus het verlies van vandaag is dan hoogstens 2,5% van de start, in de challenge en op funded.

**Meten**
1. *Challenge halen:* 61 starts per jaar en klok, 180 dagen, hoogstens drie challenges, 2018–2026.
2. *Funded houden:* 16 starts per jaar en klok, een jaar lang, 2018–2026.
3. *De hele weg in geld:* kopen, slagen, funded met groeiplan, samen twee jaar, na inschrijfgeld en VPS. Starts in 2018–2020 en 2023–2024, 23 per jaar en klok.
4. *Hetzelfde met dubbel glijden,* klok 0 en 30.
5. *Weekendsprong:* op Swing staat goud open terwijl de markt dicht is. Voor elke pauze waarin goud open stond: hoe vaak gaat de rekening over de dag- of 10%-grens als goud opent met elk van de sprongen die sinds 2008 echt zijn voorgekomen? Opgeteld is dat de kans per jaar.
6. *Buur, alleen om te zien:* goud 1:9 in plaats van 1:15 (klok 0), want FTMO noemt de hefboom per markt niet op de gelezen pagina's.

**Het advies wordt "koop Swing" alleen als S5 in allebei de perioden aan alles voldoet:**
- netto na twee jaar minstens 10% hoger dan N, op minstens drie van de vier klokken hoger, en ook met dubbel glijden hoger;
- hoogstens 2 punten vaker een eindstand met verlies;
- beide fases binnen een half jaar hoogstens 3 punten minder vaak, en het zwakste jaar hoogstens 4 punten lager;
- niet meer verloren funded rekeningen dan N;
- weekendsprong hoogstens 1% kans per jaar op een verloren rekening.

Voor S3 gelden dezelfde eisen. Haalt S5 ze wel en S3 niet, dan is het advies: staat er 5% in het bestelformulier, koop Swing; staat er 3%, koop Standard.

**B. Alleen als S5 in de challenge in een van de perioden 2 punten of meer verliest.** De oorzaak is dan de hefboom van 1:1 op bitcoin: MT5 weigert orders die niet passen. *M:* is er te weinig vrije marge, koop dan zoveel lots als wel past, nooit meer dan gepland. Eis: in allebei de perioden minstens de helft van het verlies terug en geen jaar meer dan 2 punten lager dan S5. Anders blijft het zoals het is.

**Fout in de testbank gevonden en hersteld, vóór elke uitkomst.** FTMO betaalt pas uit als alle trades dicht zijn, ook op Swing ([FTMO](https://ftmo.com/en/faq/how-do-i-withdraw-my-profits)), en daarna krijg je een nieuwe rekening. De testbank liet de trades op Swing bij een uitbetaling gewoon doorlopen. **De Swing-cijfers van ronde 154 (+23% en +29%) waren dus te mooi.** Hersteld: is er genoeg om uit te betalen, dan gaat op Swing vrijdag om 22 uur (servertijd) alles dicht, zaterdag is de uitbetaling en woensdag begint de nieuwe rekening, net als bij Standard. Is goud die vrijdag eerder dicht, dan schuift de uitbetaling een week op. Meting 2 loopt daarom voor alle versies met een nieuwe rekening na elke uitbetaling.

**Versie U4, vooraf erbij gezet.** Sluiten voor een uitbetaling kost op Swing meer dan op Standard, dus misschien loont het om minder vaak uit te betalen: *U4* = S5 met pas een uitbetaling als die ronde minstens 4% winst gaf. Kiezen op 2018–2020 (hoogste netto van S5 en U4), daarna geldt alleen de gekozen versie op 2023–2024.

**Hefboom nagezocht.** FTMO geeft op Swing zelf goud 1:15 sinds 1 februari 2026, daarvoor 1:9 ([FTMO](https://ftmo.com/en/blog/trading-updates/trading-update-2-feb-2026)). Bitcoin 1:1 en dezelfde prijs voor Standard en Swing staan bij [propfirmcorner](https://propfirmcorner.com/guides/ftmo-swing-account).

Aan het kantoor en de robot verandert niets zonder een ja van Cas.

### Uitkomst: koop Standard

**1. Challenge halen** (2.196 starts per versie, hoogstens drie challenges, een half jaar):

| Versie | 2018 / 19 / 20 / 21 / 22 | Samen | 2023 / 24 / 25 / 26 | Samen | Alles kwijt (oud / nieuw) |
|---|---|---|---|---|---|
| **N Standard** | 39 / 81 / 95 / 31 / 1 | 49,2% | 86 / 91 / 98 / 79 | **88,5%** | 2,0 / 0,3% |
| S5 Swing | 34 / 85 / 97 / 30 / 1 | 49,3% | 81 / 90 / 98 / 70 | 84,6% | 1,6 / 0,4% |
| S3 strenge Swing | 39 / 75 / 91 / 29 / 0 | 46,8% | 81 / 82 / 97 / 60 | 80,0% | 2,3 / 0,1% |
| M5, Swing met kleinere order (B) | 32 / 82 / 97 / 30 / 0 | 48,2% | 84 / 91 / 98 / 76 | 87,2% | 2,0 / 0,3% |

De oorzaak is de hefboom: op Swing weigerde MT5 orders in 854 van de 976 starts op 2023–2026, op Standard in 2.

**2. Funded houden** (576 starts per versie, een jaar, nieuwe rekening na elke uitbetaling, 0 rekeningen kwijt), procent per maand:

| Versie | 2018 / 19 / 20 / 21 / 22 | Samen | 2023 / 24 / 25 / 26 | Samen |
|---|---|---|---|---|
| **N Standard** | 0,33 / 1,36 / 1,60 / 0,10 / 0,01 | 0,68% | 2,33 / 1,60 / 2,56 / 0,91 | 1,93% |
| S5 Swing | 0,39 / 1,77 / 1,70 / 0,17 / 0,01 | 0,81% (+19%) | 2,79 / 1,46 / 3,37 / 1,01 | 2,25% (+17%) |
| S3 strenge Swing | 0,40 / 1,79 / 1,70 / 0,16 / 0,01 | 0,81% (+19%) | 2,54 / 1,51 / 2,39 / 1,04 | 1,94% (+1%) |

Dit vervangt de tabel van ronde 154. Op funded is Swing dus wel iets beter, maar minder dan toen gemeld (+23% en +29%).

**3. De hele weg in geld,** netto dollar na twee jaar op 10.000, tussen haakjes het deel dat met verlies eindigt:

| Versie | 2018 / 2019 / 2020 | Samen | 2023 / 2024 | Samen | Klok beter dan N (oud / nieuw) |
|---|---|---|---|---|---|
| **N Standard** | 306 / 934 / 262 | 501 (50%) | 1.924 / 846 | 1.385 (26%) | |
| S5 Swing | 69 / 1.153 / 315 | 512 (44%) | 2.651 / 2.207 | 2.429 (23%) | 2 van 4 / 4 van 4 |
| S3 strenge Swing | 399 / 1.195 / 299 | 631 (43%) | 2.332 / 1.406 | 1.869 (20%) | 2 van 4 / 3 van 4 |
| U4, pas uitbetalen bij 4% winst | −11 / 987 / 260 | 412 (47%) | niet geopend | | |

0 funded rekeningen kwijt bij alle versies. U4 is op de oude jaren minder dan S5 en valt dus af.

**5. Weekendsprong:** goud stond op Swing 20 tot 34 pauzes per jaar open. De kans dat een echte sprong van sinds 2008 de rekening over een grens duwt is 0,2% (2018–2022) en 0,5% per jaar (2023–2026) bij S5, en 1,0 en 0,9% bij S3. Dat haalt de eis.

| Eis voor "koop Swing" (in allebei de perioden) | S5 | S3 |
|---|---|---|
| Netto minstens 10% hoger | **nee** (+2 en +75%) | ja (+26 en +35%) |
| Hoger op minstens drie van de vier klokken | **nee** (2 en 4) | **nee** (2 en 3) |
| Hoogstens 2 punten vaker verlies | ja | ja |
| Beide fases hoogstens 3 punten minder vaak | **nee** (+0,1 en −3,9) | **nee** (−2,4 en −8,5) |
| Zwakste jaar hoogstens 4 punten lager | **nee** (2026: −8,6) | **nee** (2026: −18,5) |
| Funded kwijt, weekendsprong | ja | ja |

**B, de kleinere order: afgewezen.** M5 haalt op 2023–2026 twee derde van het verlies terug (84,6 → 87,2%), maar 2019 is 2,8 punten lager dan S5 en de grens was 2. Op Standard verandert hij niets, want daar past elke order.

Dubbel glijden (4) en de buur met goud 1:9 (6) zijn niet meer gedraaid: S5 en S3 vielen al op drie of vier eisen af.

**Geldt het ook op 50.000? (vastgelegd vóór de uitkomst)** Cas kiest pas na de demo tussen een start met 10.000 en 50.000. De oorzaak, de hefboom, hangt niet van de grootte af, maar het kleinste goudlot wel. Meten: Challenge halen op 50.000, N en S5, 2023–2026, vier klokken. Slaagt S5 daar ook meer dan 3 punten minder vaak, of is het zwakste jaar meer dan 4 punten lager, dan geldt "koop Standard" ook op 50.000. Anders volgt daar de rest van de meting.

| Challenge halen op 50.000 (976 starts per versie) | 2023 / 24 / 25 / 26 | Samen | Alles kwijt |
|---|---|---|---|
| N Standard | 83 / 91 / 95 / 75 | 85,8% | 0,6% |
| S5 Swing | 78 / 91 / 93 / 64 | 81,8% | 0,8% |

S5 is 4,0 punten lager en in 2026 10,3 punten. **"Koop Standard" geldt dus ook op 50.000.**

**Open trades aan het eind van de twee jaar** (dezelfde starts, `dagstand=2`): het geld in tabel 3 telt het saldo. Tellen de trades mee die dan nog open staan, na kosten, dan verandert er bijna niets: N 501 → 499 en 1.385 → 1.387 dollar, S5 512 → 512 en 2.429 → 2.451, S3 631 → 629 en 1.869 → 1.872. Het deel met verlies blijft gelijk.

### Conclusie van ronde 161

**Koop Standard. Aan de tactieken, het kantoor en de robot verandert niets.** Swing geeft na het slagen iets meer winst per maand en voor starts in 2023 en 2024 duidelijk meer geld, maar je slaagt minder vaak (2026: 70 in plaats van 79%) en op de oude jaren levert de hele weg niets extra op. Bij de strenge Swing zakt 2026 naar 60%. Op 50.000 is het verschil even groot. **Niet opnieuw proberen** zolang FTMO de hefboom op bitcoin niet verandert.

**Narekenen** (proefbank zoals in rondes 154 tot en met 158, `sim starten <werkmap> <jaar>` op vier klokken; nieuws en filter per klok zoals toen). Vaste test na de wijzigingen (`proef.cjs`): 79 goed, 0 fout. Zonder de nieuwe opties zijn de uitkomsten byte voor byte gelijk aan ronde 158.

```
alles         saldo=10000 fijn=1 sluitslip=0.0001 comuit=0.5 omkeer=1 firma=FTMO goudnu=3658 btcnu=47158 hefg=50 hefb=3.33
challenge     dagen=180 elke=3 apart=1 echt=5001 tweede=60 hoogstens=3 rem2=1/1/1/1/1 gap=2
funded        dagen=365 starts=61 elke=4 funded=5001 modus=2 nieuws=<bestand> dagstand=1 wissel=4 startsaldo=10000
hele weg      challenge met dagen=730 starts=183 elke=8, plus nieuws=<bestand> daarna=7 dagstand=1 wissel=4 startsaldo=10000
S5            hefg=15 hefb=1, funded ook openlaten=4 gap=2 sprong=<bestand>, hele weg ook swing=1
S3            S5 plus daggrens=3 dagruim=2.5, challenge en hele weg ook dagch=1 doel2=6
U4, M5        S5 plus winstmin=4, S5 plus margepas=1
op 50.000     challenge met saldo=50000
```

## Ronde 162: bitcoin ook verkopen als hij daalt, en het hele pakket blind op 2013–2017 (Claude, 31 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken."

### Plan (vastgelegd vóór elke uitkomst van deze ronde)

**Waarom dit opnieuw mag.** Bitcoin verkopen is afgewezen in rondes 19, 74, 99, 107, 111 en 160. Telkens voor 90 dagen met één challenge, of als vervanger van de trend omhoog. Nieuw is nu:
- In ronde 160 verdiende het spiegelbeeld van de trend (verkoop op het laagste punt van 96 uur, stop op het hoogste van 24 uur) op 2013–2017 in alle drie de blokken iets: Sharpe 1,13 / 0,80 / 0,11. Die jaren zijn nooit gebruikt om hem te kiezen.
- De opzet van nu (half jaar, hoogstens drie challenges, geen rem in fase 2) is er nooit mee gemeten, en Funded houden helemaal niet.
- De rente voor verkopen was nooit nagezocht. Volgens een [review van oktober 2026](https://cryptopropfirms.io/reviews/ftmo) rekent FTMO 30% per jaar voor kopen én verkopen, dus 8,3 bp per nacht. Daar rekent deze ronde mee.
- Nu verdienen beide trends alleen bij een stijging. De zwakste jaren (2018, 2022, 2026) zijn jaren waarin bitcoin daalt.

**Eerlijk vooraf: dit is geen blinde proef.** Uit ronde 99 is bekend dat een regel die hierop lijkt vooral in 2018 (+14%) en 2026 (+13%) verdiende en in de andere jaren rond nul zat. Daarom geldt elke eis ook zonder die twee jaren.

**Versies (8), een vierde onderdeel naast de drie van nu:** drie eenheden met 1 uurbeweging ertussen, eerste stop 3 uurbewegingen, alles precies het spiegelbeeld van de trend omhoog.
- *Wanneer:* altijd (K), of alleen als bitcoin gisteren onder zijn gemiddelde van 50 dagen sloot (B, zoals in ronde 99).
- *Risico:* hetzelfde als de trend omhoog (1) of de helft (2).
- *Filter:* halveert ook dit onderdeel als het pakket uit vorm is (f), of niet (v).
Alle grenzen blijven: hoogstens 0,90% per trade, 2% per idee, 4,5% open, en de rem.

**Stap 1, los.** Spiegelbeeld per dag in R, 2013–2022. Eis: t-waarde minstens 1,5 en 2018–2022 boven nul.
**Stap 2, kiezen op 2018–2022** (echte robotcode, zelfde starts als ronde 161). Eerst alle acht op klok 0 en 30, dan de beste voor Challenge halen en de beste voor Funded houden op vier klokken. Eis: Challenge halen minstens 2 punten meer of Funded houden minstens 10% meer per maand; de andere hoogstens 1 punt of 5% minder; geen extra verloren funded rekening, alles kwijt hoogstens 0,5 punt meer; zonder 2018 hoogstens 1 punt of 5% minder.
**Stap 3, de hele rekening op 2013–2017** (goud en bitcoin van toen, kosten van nu). De gekozen versie minstens gelijk aan nu.
**Stap 4, één controle op 2023–2026** (vier klokken). Challenge halen minstens 1 punt of Funded houden minstens 5% beter, de andere hoogstens 1 punt of 5% minder, zwakste jaar niet lager, geen jaar meer dan 2 punten lager, geen extra verloren rekening, zonder 2026 hoogstens 1 punt of 5% minder.
**Stap 5, dubbele kosten op bitcoin** (spread, commissie en rente, klok 0 en 30): in beide perioden nog steeds beter dan nu.

**Los daarvan: het pakket van nu blind op 2013–2017.** Goudtrend, Azië en bitcointrend samen zijn nooit op die jaren gemeten. Zo'n derde periode laat zien wat je eerlijk kunt verwachten, en kan later twijfelgevallen beslissen. Goud: eigen oude koersen. Bitcoin: kwartieren van Bitstamp (openbaar). Starts vanaf juli 2013, want eerder stond bitcoin daar te vaak stil. Geen eis, alleen melden.

Aan het kantoor en de robot verandert niets zonder een ja van Cas.

### Uitkomst

**Stap 1, los** (R per jaar bij de kosten van FTMO; tussen haakjes als de kosten meegroeien met de beweging van bitcoin):

| Jaar | K altijd | B alleen onder gemiddelde 50 dagen | Trend omhoog (nu) |
|---|---|---|---|
| 2013 (vanaf april) | +4 (−1) | −2 (−4) | +134 |
| 2014 | +50 (+40) | +33 (+24) | +34 |
| 2015 | +41 (+37) | +38 (+35) | +57 |
| 2016 | −6 (−4) | +12 (+12) | +89 |
| 2017 | +5 (−2) | +2 (+1) | +149 |
| 2018 | +40 (+30) | +38 (+30) | +8 |
| 2019 | −24 (−27) | −2 (−4) | +91 |
| 2020 | −17 (−22) | −0 (−2) | +107 |
| 2021 | −27 (−34) | +5 (+1) | −13 |
| 2022 | +18 (+10) | +13 (+5) | −14 |

- **K valt af** (vier versies): t 0,96 en 2018–2022 onder nul. Altijd verkopen op een nieuw laagste punt kost geld in 2019, 2020 en 2021.
- **B gaat door:** t 1,81 (1,27 met groeiende kosten), 14 R per jaar, op 2018–2022 +11 R per jaar. De eis stond per "wanneer", omdat risico en filter de los gemeten R niet veranderen.
- Hij vult de trend omhoog aan: samenhang per maand −0,20. In de 53 maanden dat de trend omhoog verloor verdiende B gemiddeld +2,1 R, in de andere maanden −0,4 R.

**De robotcode voor verkopen** (`omlaag=`, `omlaagv=1`, `omlaagdag=1` in `sim.cpp`) is los nagerekend met de candles: 129 trades in 2018, 2020 en 2022, niveau, stop, dag en aantal eenheden 0 keer fout. Zonder de optie is alles byte voor byte gelijk aan ronde 161.

**Stap 2, kiezen op 2018–2022.** Klok 0 en 30:

| Versie | Challenge halen 2018 / 19 / 20 / 21 / 22 | Samen | Alles kwijt | Funded houden per maand | Samen |
|---|---|---|---|---|---|
| **N nu** | 48 / 78 / 93 / 46 / 2 | 53,3% | 1,1% | 0,57 / 1,43 / 1,81 / 0,13 / 0,01 | 0,79% |
| B1f | 41 / 82 / 98 / 48 / 2 | 54,3% | 1,8% | 0,81 / 1,63 / 1,71 / 0,13 / 0,00 | 0,86% |
| **B1v** | 43 / 80 / 98 / 49 / 9 | 55,9% | 2,6% | 1,03 / 1,51 / 1,69 / 0,12 / 0,02 | 0,87% |
| B2f | 43 / 84 / 98 / 45 / 1 | 54,3% | 0,8% | 0,73 / 1,45 / 1,79 / 0,12 / 0,01 | 0,82% |
| B2v | 45 / 84 / 98 / 45 / 2 | 54,8% | 0,8% | 0,74 / 1,49 / 1,72 / 0,13 / 0,00 | 0,82% |

B1v is bij allebei de beste en gaat naar vier klokken:

| Vier klokken | 2018 / 19 / 20 / 21 / 22 | Samen | Alles kwijt | Zonder 2018 |
|---|---|---|---|---|
| Challenge halen, nu | 39 / 81 / 95 / 31 / 1 | 49,2% | 2,0% | 51,8% |
| Challenge halen, B1v | 38 / 78 / 99 / 40 / 5 | 52,0% (+2,8) | **3,8%** | 55,4% |
| Funded houden, nu | 0,33 / 1,36 / 1,60 / 0,10 / 0,01 | 0,68% | 0 rekeningen | 0,77% |
| Funded houden, B1v | 0,79 / 1,41 / 1,58 / 0,11 / 0,02 | 0,78% (+15%) | 0 rekeningen | 0,78% |

- **Challenge halen: afgewezen.** Hij slaagt vaker, maar raakt bijna twee keer zo vaak alle drie de challenges kwijt (+1,8 punt, de grens was 0,5).
- **Funded houden: haalt stap 2 op de letter**, maar de winst komt helemaal uit 2018, het jaar dat vooraf bekend was. Zonder 2018 is het +1%.
- *Keuze, gemaakt vóór stap 3:* de twee tactieken zijn los van elkaar in te stellen. B1v gaat daarom alleen voor Funded houden verder. Challenge halen blijft precies zoals nu.

**Stap 3 en de blinde proef, 2013–2017** (vier klokken; 2013 alleen starts vanaf juli):

| | 2013 / 14 / 15 / 16 / 17 | Samen | Kwijt |
|---|---|---|---|
| Challenge halen, nu (1.100 starts) | 83 / 60 / 88 / 81 / 98 | **81,9%** | 0,9% alles kwijt |
| Funded houden per maand, nu (288 starts) | 0,69 / 0,17 / 1,76 / 1,66 / 0,90 | **1,08%** | 0 rekeningen |
| Funded houden per maand, B1v | 0,77 / 0,62 / 1,71 / 1,67 / 1,03 | 1,20% (+11%) | 0 rekeningen |

- **Het pakket van nu haalt op jaren die nooit zijn gebruikt om het als geheel te kiezen 82%,** tegen 49% op 2018–2022 en 88% op 2023–2026. Kanttekening: de trend van bitcoin zelf is in ronde 160 al op 2011–2017 nagekeken, en bitcoin steeg toen in vier van de vijf jaar hard.
- **B1v haalt stap 3** (minstens gelijk): klok 0 / 15 / 30 / 45 0,96 / 1,58 / 0,81 / 1,28 tegen 1,00 / 1,30 / 0,79 / 1,07. De winst zit in 2014, weer een jaar waarin bitcoin daalde.

**Stap 4, de ene controle op 2023–2026** (Funded houden, vier klokken, 256 starts per versie, 0 rekeningen kwijt):

| | 2023 / 24 / 25 / 26 | Samen | Zonder 2026 |
|---|---|---|---|
| Nu | 2,33 / 1,60 / 2,56 / 0,91 | 1,93% | 2,16% |
| B1v | 1,91 / 1,49 / 2,28 / 1,63 | **1,84%** (−5%) | 1,89% (−12%) |

Eis: minstens 5% meer, en zonder 2026 hoogstens 5% minder. **Allebei gemist. Afgewezen.** Stap 5 (dubbele kosten) is daarom niet gedraaid.

**Wat we ervan leren.** Verkopen maakt de jaren gelijker: 2014 0,17 → 0,62, 2018 0,33 → 0,79 en 2026 0,91 → 1,63% per maand, maar 2023, 2024 en 2025 leveren samen meer in dan 2026 erbij krijgt. Over alle veertien jaren is het gemiddelde 1,14 → 1,21% en de spreiding 0,79 → 0,65. Dat is een verzekering tegen een dalende bitcoin die in de nieuwste jaren net niet gratis is.

### Conclusie van ronde 162

**Bitcoin verkopen komt er niet in, ook niet half, ook niet alleen onder het gemiddelde van 50 dagen.** Aan de tactieken, het kantoor en de robot verandert niets. *Niet opnieuw proberen,* ook niet alleen op Funded houden.

**Wel nieuw en goed nieuws: de derde periode.** Het pakket van nu over veertien jaren (vier klokken):

| | 2013 / 14 / 15 / 16 / 17 | 2018 / 19 / 20 / 21 / 22 | 2023 / 24 / 25 / 26 |
|---|---|---|---|
| Challenge halen | 83 / 60 / 88 / 81 / 98 = **82%** | 39 / 81 / 95 / 31 / 1 = **49%** | 87 / 91 / 98 / 79 = **88%** |
| Funded houden, per maand | 0,69 / 0,17 / 1,76 / 1,66 / 0,90 = **1,08%** | 0,33 / 1,36 / 1,60 / 0,10 / 0,01 = **0,68%** | 2,33 / 1,60 / 2,56 / 0,91 = **1,93%** |

2018–2022 was dus de slechtste van de drie perioden, niet de normale. De zwakke jaren (2014, 2018, 2021, 2022) zijn jaren waarin goud geen richting had en bitcoin daalde of heen en weer ging.

**Narekenen.** `oud/blind13.py` maakt de werkmappen voor 2013–2018, daarna `sim starten` met de opties van ronde 161 (N). Versies: `omlaag=0.625` (1) of `omlaag=0.3125` (2), `omlaagdag=1` (B), `omlaagv=1` (v). In 2013 `eerste=91` voor de challenge en `eerste=31` voor funded; op funded vóór 2018 `agenda=0`, want de nieuwsagenda begint pas later. Vaste test na de wijzigingen (`proef.cjs`): 79 goed, 0 fout.

## Ronde 163: Funded houden over het weekend, met de nieuwe regel van FTMO (Claude, 31 december 2026)

### Plan (vastgelegd vóór elke uitkomst van deze ronde)

**Waarom dit opnieuw mag.** In ronde 154 viel "na het weekend terugkopen" nét af: goud terugkopen met bitcoin open gaf op 2018–2022 31% meer per maand, maar 300 in plaats van 298 van de 620 starts hadden een jaar zonder uitbetaling. Afspraak was: alleen opnieuw met een antwoord van FTMO over bitcoin in het weekend, en de twee missers tellen mee. Nieuw is nu:
- **De regel zelf.** De [pagina van FTMO](https://ftmo.com/en/faq/can-i-hold-positions-overnight-or-over-the-weekend/) is op 11 oktober 2026 herschreven. Verboden is alleen nog een trade openhouden over een pauze van **meer dan twee uur**. "Sluit voor het weekend" staat er niet meer. Bitcoin pauzeert in een gewoon weekend 10 en 70 minuten en mag dus open blijven, goud niet.
- **Onderhoud.** Tijdens onderhoud ligt MT5 stil, en FTMO kondigt dat elke week aan ([voorbeeld](https://ftmo.com/en/blog/trading-updates/trading-update-30-dec-2026/)). Nageteld voor de weekenden van 8 augustus 2026 tot en met 2 januari 2027: MT5 lag in 12 van de 20 bekende weekenden langer dan twee uur stil (twee weekenden niet kunnen lezen). Bitcoin mag dus ruwweg **één op de twee weekenden** open blijven. "Altijd open", zoals in ronde 154, bestaat niet.
- **Een nieuwe periode.** 2013–2017 is hier nooit voor gebruikt.

**Fout in ronde 154 hersteld.** De test liet FTMO uitbetalen terwijl bitcoin nog open stond, en die trade liep daarna door op de nieuwe rekening. Dat kan niet. Vanaf nu gaat ook met bitcoin open op vrijdag om 22 uur alles dicht als er genoeg is om uit te betalen, zoals ronde 161 dat voor Swing deed. De +31% van toen was dus te mooi. Zonder deze opties verandert er niets.

**Versies (alleen Funded houden):**
- *T1:* alles dicht voor het weekend zoals nu, daarna goud én bitcoin terugkopen zolang de koers boven de stop staat die er anders had gestaan. Heeft geen berichten van FTMO nodig.
- *T2:* zoals T1, maar bitcoin blijft open in de helft van de weekenden (die zonder lang onderhoud).
- *T3:* alleen bitcoin open in de helft van de weekenden. Verder alles zoals nu, niets terugkopen.
Zelfde lots als ervoor, ieder als losse trade met een stop, hoogstens 0,90% per trade en 2% per idee. Geen groter risico en geen extra inzet na verlies.

**Stap 1, kiezen op 2013–2022** (vier klokken, 608 starts per versie). Eisen, bijna gelijk aan ronde 154:
1. Over de tien jaren samen minstens 10% meer per maand, en in elk van de twee perioden minstens 5% meer.
2. Geen extra verloren rekening, slechtste dag niet onder −4%, zwakste jaar niet lager.
3. Niet vaker een jaar zonder uitbetaling (tien jaren samen).
4. Beter op minstens drie van de vier klokken.
Halen er meer: T1 omdat die het eenvoudigst is, tenzij een andere nog 10% meer geeft dan T1.

**Toegevoegd na de eerste meting, vóór de tweede.** De eerste meting van T2 en T3 gebruikte per ongeluk nog de oude uitbetaling met bitcoin open; de reparatie stond wel in de uitleg maar niet in het programma. Die meting telt niet en wordt overgedaan. Welke helft van de weekenden dicht gaat, was bovendien willekeurig gekozen. Daarom wordt ook de andere helft gemeten (`onderhoudv=1`) en **telt het gemiddelde van de twee helften**. De eisen blijven gelijk.

**Toegevoegd na stap 1, vóór de uitkomst van stap 2.** T2 haalt stap 1 (gemiddelde van de twee helften), T1 en T3 niet. Er komt één strengere eis bij. Bitcoin kan in het weekend ineens hard vallen (in het weekend van 8 mei 2020 13% in een kwartier), en ook in een gewoon weekend ligt MT5 een keer 10 en een keer 70 minuten stil. Daarom *stap 2b, harde val*: elke stop sluit op de slechtste koers van dat kwartier in plaats van op de stop zelf (`slecht=1`, 2013–2022, klok 0 en 30). T2 mag dan niet meer rekeningen kwijtraken dan nu met dezelfde instelling, en moet nog steeds meer opleveren.

**Stap 2, dubbele kosten** (spread en commissie van goud en bitcoin, klok 0 en 30): nog steeds beter dan nu met dubbele kosten, in allebei de perioden.
**Stap 3, één controle op 2023–2026** (vier klokken): minstens 5% meer, zwakste jaar niet lager, zonder het beste jaar niet slechter dan nu, en eis 2, 3 en 4. *Niet helemaal blind:* uit ronde 154 is bekend dat alles openlaten daar 10 tot 23% meer gaf.
**Stap 4, geld:** de hele weg over twee jaar (challenge en funded) moet in allebei de perioden minstens gelijk zijn aan nu.

Aan het kantoor en de robot verandert niets zonder een ja van Cas.

### Uitkomst stap 1 (2013–2022, vier klokken, 608 starts per versie, 0 kwijt)

| Versie | 2013–2017 | 2018–2022 | Tien jaar | Jaar zonder uitbetaling | Klokken beter |
|---|---|---|---|---|---|
| Nu | 0,69 / 0,17 / 1,76 / 1,66 / 0,90 = 1,08% | 0,33 / 1,36 / 1,60 / 0,10 / 0,01 = 0,68% | 0,87% | 216 | – |
| T1 alles terugkopen | 1,10% (+2%) | 0,70% (+3%) | 0,89% (+2%) | 218 | 4 |
| T2 eerste helft | 1,12% (+4%) | 0,68% (0%) | 0,89% (+2%) | 205 | 3 |
| T2 andere helft | 1,24% (+16%) | 0,85% (+25%) | 1,04% (+19%) | 209 | 4 |
| **T2 gemiddeld** | 0,94 / 0,18 / 1,88 / 1,71 / 1,08 = **1,18% (+10%)** | 0,55 / 1,52 / 1,62 / 0,12 / 0,02 = **0,77% (+12%)** | **0,96% (+11%)** | 207 | 4 |
| T3 gemiddeld | 1,15% (+7%) | 0,74% (+9%) | 0,94% (+8%) | 206 | 4 |

Diepste stand −8,2% en slechtste dag −3,1% bij alle versies, net als nu. T1 en T3 halen de 10% niet. **T2 haalt alle eisen en gaat door.**
- *Het hangt aan weinig weekenden.* De ene helft geeft +2%, de andere +19%. Los van de robot nagemeten: staat de bitcointrend op vrijdag om 23.30 uur open, dan stijgt bitcoin tot maandag gemiddeld 0,60% (201 weekenden, t 2,1), maar vijf weekenden maken twee derde van die winst.
- *Hoe het nu gaat, wist ik al half:* in diezelfde meting staan ook 2023–2026, en daar is het nog maar 0,08% per weekend (t 0,3), minder dan drie nachten rente. De controle in stap 3 is dus niet blind.
- *De fout uit ronde 154 telde echt mee:* "bitcoin altijd open" gaf op 2018–2022 met de oude uitbetaling +35% en met de goede +23%.

### Uitkomst stap 2 (dubbele kosten, 2013–2022, klok 0 en 30, 304 starts per versie)

| | 2013–2017 | 2018–2022 | Tien jaar | Jaar zonder uitbetaling | Diepste stand |
|---|---|---|---|---|---|
| Nu | 0,54% | 0,63% | 0,59% | 145 | −7,9% |
| T2 eerste helft | 0,60% | 0,70% | 0,65% | 135 | −9,2% |
| T2 andere helft | 0,75% | 0,79% | 0,77% | 142 | −7,8% |
| **T2 gemiddeld** | **0,68% (+26%)** | **0,74% (+17%)** | **0,71% (+21%)** | 139 | |

0 rekeningen kwijt. **Gehaald.** Wel kwam één rekening met dubbele kosten tot −9,2%, dicht bij de grens van 10%.

### Uitkomst stap 2b, harde val: T2 valt af

Elke stop sluit op de slechtste koers van dat kwartier (2013–2022, klok 0 en 30):

| | Rekeningen kwijt | Slechtste dag | Per maand, tien jaar |
|---|---|---|---|
| **Nu** | **0 van 304** | −4,4% | 0,15% |
| T2 eerste helft | 16 van 304 | −7,5% | 0,15% |
| T2 andere helft | 12 van 304 | −7,5% | 0,28% |
| **T2 samen** | **28 van 608 (4,6%)** | −7,5% | 0,21% |

De eis was: niet meer rekeningen kwijt dan nu. **Niet gehaald, T2 is afgewezen.** De controle op 2023–2026 en stap 4 zijn niet geopend.
- *Waar het misgaat:* 27 van de 28 verliezen vallen op één dag, maandag 26 juni 2017. Goud zakte toen om 11 uur in een kwartier van 1.254 naar 1.236 dollar, een bekende flitscrash. T2 had het goud van vrijdag op maandagochtend teruggekocht. De tactiek van nu was dicht.
- *Bevestigd met een mildere proef.* Sluiten alleen de stops tijdens een flitscrash slecht (`flits=5`, hieronder), dan raakt T2 in de starts van 2016 en 2017 73 van de 256 rekeningen kwijt, en de tactiek van nu 0 van 128.
- *Dit is geen toeval van één dag.* De drie hardste kwartieren in goud van de afgelopen 14 jaar vielen alle drie op een maandagochtend: 20 juli 2015 (−5,4%), 9 augustus 2021 (−4,3%) en 26 juni 2017 (−1,4%), 12 tot 28 keer de gewone beweging van een uur. Van de 9 hardste klappen (minstens 7 keer de uurbeweging) vielen er 3 op maandagochtend, 4 bij groot dollarnieuws (banencijfers en rentebesluit) en 2 op een gewoon moment (6 januari 2014 en 25 augustus 2017). Dicht voor het weekend, op maandag niet meteen terugkopen en dicht rond nieuws beschermt dus bij 7 van de 9.

### Alleen gemeten: een flitscrash bij de tactieken van nu

Stap 2b riep een vraag op: hoe kwetsbaar zijn Challenge halen en Funded houden zelf? Zo'n proef was alleen op Eigen account gedaan (ronde 147). Nieuw in de proefbank is `flits=5`: beweegt de koers in één stuk van een candle minstens vijf keer de gemiddelde uurbeweging, dan sluit elke stop op het slechtste punt van dat stuk. Vier klokken, 2013–2026.

| | | Gewoon | Met flitscrash |
|---|---|---|---|
| Challenge halen, half jaar | 2013–2017 | 81,9% (alles kwijt 0,9%) | 78,3% (2,6%) |
| | 2018–2022 | 49,2% (2,0%) | 44,8% (3,8%) |
| | 2023–2026 | 88,5% (0,3%) | 87,7% (0,5%) |
| Funded houden, per maand | 2013–2017 | 1,08%, 0 kwijt | 0,85%, 0 kwijt |
| | 2018–2022 | 0,68%, 0 kwijt | 0,60%, 0 kwijt |
| | 2023–2026 | 1,93%, 0 kwijt | 1,80%, 5 van 256 kwijt |

- *Challenge:* in 110 van de 3.296 starts (3,3%) kost een flitscrash de kans om te slagen; 9 starts slagen er juist door.
- *Funded:* alle vijf verloren rekeningen gaan op hetzelfde moment stuk. In de nacht van 6 december 2024 viel bitcoin 7,6% in een kwartier, en de dag kwam op −5,09% bij een grens van −5%. Samen is dat 5 van 864 (0,6%).
- **Dit is een bovengrens, geen verwachting.** Op echte goudtikken (mei 2021 tot en met mei 2026) zijn er 35 kwartieren met een val van minstens vier uurbewegingen. Een stop sloot daar gemiddeld 4,9 bp slechter dan ingesteld, in 95% hoogstens 27 bp en in het ergste geval 73 bp. Met een seconde vertraging was dat 7,7, 43 en 132 bp. Ook op 9 augustus 2021, toen goud 4,3% viel in een kwartier, was het gemiddeld maar 7,6 bp. Van bitcoin hebben we geen tikken, dus daar is dit niet nagegaan.
- *Geen plafond op de totale positie getest.* Zo'n plafond kost winst in rustige markten, en bij goud is het gevaar in het echt klein. Bij Eigen account viel zo'n grens in ronde 147 ook af.

### Kosten en regels nagekeken bij FTMO zelf (31 december 2026)

| | FTMO nu | Onze test |
|---|---|---|
| Goud, spread | 0,51 dollar (1,44 bp) | 1,45 bp |
| Goud, commissie heen en terug | 0,0014% | 0,0014% |
| Goud, rente per nacht kopen / verkopen | 75 / 42 dollar per lot (2,11 / 1,18 bp) | 1,7 / 0,5 bp |
| Bitcoin, spread | 1 dollar (0,2 bp) | 0,5 bp |
| Bitcoin, commissie heen en terug | 0,065% | 0,065% |
| Bitcoin, rente per nacht | 30% per jaar, kopen en verkopen (8,3 bp) | 8,3 bp |

Bron: [symbolenpagina](https://ftmo.com/en/symbols/) en [uitleg met rekenvoorbeelden](https://ftmo.com/en/blog/trading-crypto-and-indices-examples-explained/) (bijgewerkt 21 december 2026: 0,0325% bij openen en 0,0325% bij sluiten). Alleen de nachtrente op goud is hoger dan waar wij mee rekenden.

Wat dat scheelt (klok 0 en 30, alleen gemeten):

| | | Nu in de test | Nachtrente goud van nu | Rekening in euro's |
|---|---|---|---|---|
| Challenge halen, half jaar | 2018–2022 | 53,3% | 52,1% | |
| | 2023–2026 | 88,7% | 88,1% | 87,7% |
| Funded houden, per maand | 2018–2022 | 0,79% | 0,75% | |
| | 2023–2026 | 1,58% | 1,58% | 1,53% |

- *Rekening in euro's:* FTMO rekent 0,7% van elke winst en elk verlies als de trade in een andere munt loopt dan de rekening ([bericht van 28 juli 2026](https://ftmo.com/en/blog/trading-updates/trading-update-28-jul-2026/)). Goud en bitcoin lopen in dollars. **Kies dus een rekening in dollars.**
- Geen extra rekeningen kwijt op funded. De tactieken veranderen hier niet door.

### Conclusie van ronde 163

**Funded houden blijft zoals het is: alles dicht voor het weekend en op maandag niet meteen terugkopen.** Terugkopen en bitcoin half open geeft op 2013–2022 11% meer per maand, ook met dubbele kosten, maar de rekening kan dan stuk op een flitscrash waar de tactiek van nu niets van merkt. Cas wil 0 tot 1% kans om de rekening te verliezen, en dat gaat voor.
- *Niet opnieuw proberen:* goud of bitcoin terugkopen na het weekend, bitcoin (deels) open in het weekend. Ook niet na een antwoord van FTMO over onderhoud. Dit telt samen met de twee missers van ronde 154.
- *Weekenden met onderhoud:* 12 van de 22 (8 augustus 2026 tot en met 2 januari 2027); de twee die in het plan nog onbekend waren (15 augustus en 14 november) hadden geen storing.
- *Eerlijk over de extra eis:* stap 2b stond niet in het eerste plan. Hij is erbij gezet na stap 1 en vóór de uitkomst van stap 2 en 2b (vastgelegd in GitHub). Zonder die eis was T2 door naar de controle op 2023–2026 gegaan.
- *De harde val is strenger dan het echte leven* (zie de tikken hierboven). Toch blijft het oordeel staan: de eis lag vooraf vast, en in 2023–2026 levert een weekend bitcoin open houden bijna niets meer op (0,08%, t 0,3).

**Regels nagelezen.** De voorwaarden van FTMO van 1 november 2026 zijn zin voor zin naast die van 12 oktober gelegd: voor het handelen is niets veranderd, alleen de bedrijfsnaam.

**Narekenen.** `sim starten` met de opties van ronde 161 (N), en: T1 `heropen=3`; T2 `heropen=3 openlaten=2 onderhoud=2` (andere helft `onderhoudv=1`); T3 zonder `heropen`; dubbele kosten `spreadg=2.9 comg=0.28 spreadb=1.0 comb=13`; harde val `slecht=1`; flitscrash `flits=5`; nachtrente van nu `renteg=1.2414 rentegs=1.9040`; euro-rekening `toeslag=0.007`. Zonder opties geeft het programma byte voor byte dezelfde uitkomst als ronde 161 en 162. Vaste test van de proefbank: 79 goed, 0 fout. `oud/blind13.py signaal` geeft voor 2013–2017 byte voor byte dezelfde Azië-keuze en hetzelfde filter als in ronde 162.
