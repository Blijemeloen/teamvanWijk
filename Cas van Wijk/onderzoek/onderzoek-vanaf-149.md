# Onderzoekslog, vervolg vanaf ronde 149

Eerdere rondes: `onderzoek-vanaf-144.md` en ouder. Regels: plan en eisen vóór de uitkomst, niets achteraf versoepelen, nooit koersen of uitkomsten verzinnen.

## Ronde 149: privéaccount naar 5% per maand, 2016 tot en met 2026, geen verliesjaar (Claude, 26 december 2026)

**Vraag van Cas.** "Verbeter prive account. Ik wil echt 5%. Doe van 2016-2026. Geen 1 jaar in de min dus echt een goeie tactiek. Kijk bijvoorbeeld naar liquity sweep of welke tactiek dan ook met een break even systeem als voorbeeld. Ik wil echt 5% per maand. Kijk met de verlies in totaal maar zolang het niet gek veel is."

**Wat er verandert ten opzichte van ronde 144–148.** De harde grens van 10% verlies vervalt. Ik lees "niet gek veel" als: hoogstens 30% onder de hoogste stand (per dag gemeten, met open trades erbij). 20 en 40% laat ik ook zien. Het doel wordt per *kalenderjaar* gemeten, 2016 tot en met 2026.

**Vooraf: wat vraagt dit?** 5% per maand is 80% per jaar. Met een doorlopende inzet vraagt dat bij een Sharpe van 1,5 een schommeling van 46% per jaar en een val van rond 50%; bij Sharpe 2 een val van rond 34%; bij Sharpe 2,5 rond 24%. De kans op elf winstjaren op rij is dan ongeveer 31, 69 en 90%. Nodig is dus Sharpe 2 of meer. Eigen account (1.41) heeft er ongeveer 1.

**Eerlijk meten.** Kiezen op 2016–2021 (daarin zit het dalende cryptojaar 2018), daarna één controle op 2022–2026 (met de dalende jaren 2022 en 2026). *Niet blind:* de snelle trend van goud en bitcoin op 2018–2026 ken ik uit eerdere rondes. Kosten: spread van OANDA/MT5 plus 0,3 bp glijden per kant op valuta en grote indexen, rente per nacht van een gewone broker; alles ook met dubbele kosten.

**A. Liquidity sweep met break-even** (idee van Cas), kwartierkoersen van 34 markten.
- *Niveau:* top en bodem van gisteren; van Azië (01–09 uur servertijd, daarna tot 19 uur); van vorige week; het laatste draaipunt op H1 (5 kaarsen aan elke kant, hoogstens 5 dagen oud) en op H4 (3 kaarsen, hoogstens 20 dagen); twee gelijke toppen of bodems op H1.
- *Bevestiging:* C1 dezelfde kaars sluit terug binnen het niveau; C2 binnen een uur terug; C3 als C2 en daarna een slot voorbij de vorige kleine bodem of top (omslag van structuur) binnen twee uur.
- *Instap* op het slot, *stop* achter de uiterste prikker plus een kwart ATR van M15 (minstens een halve ATR). *Doel:* 1, 2, 3 of 5 keer het risico, of geen doel (sluiten na 24 uur). *Break-even:* geen, bij +0,5 of bij +1 keer het risico.
- *Filters:* geen, met de dagtrend mee (slot van gisteren tegen het gemiddelde van 50 dagen), of er tegenin; hele dag, of alleen Londen (10–13 uur servertijd) en New York (15.30–18 uur).
- Samen 6 × 3 × 15 × 3 × 2 = 1.620 versies per markt, geteld per groep (valuta, metalen, indexen, energie, crypto) en alles samen.
- *Eis op 2016–2021:* gemiddeld minstens +0,05 keer het risico per trade na kosten, t minstens 3, minstens vijf van de zes jaren winst. Daarna de controle: gemiddelde boven nul met t minstens 1,5 en minstens vier van de vijf jaren winst.

**B. Trend, ook naar beneden, en meer munten.** Regels uit de literatuur, zonder afstellen:
- *B1 munten:* elke dag een mand van Donchian-kanalen (5 tot en met 360 dagen; Zarattini, Pagani en Barbon 2025) op de tien meest verhandelde munten van dat moment, uit de volledige lijst van Binance, ook munten die later verdwenen. Alleen kopen, en beide kanten. Ook alleen bitcoin en ether.
- *B2 goud:* de uurtrend van de robot, en dezelfde dagmand (kopen, en beide kanten).
- *B3 bitcoin:* de uurtrend van de robot, en zijn spiegelbeeld (verkopen).
- *B4 indexen:* dezelfde dagmand op US100, US500, GER40 en JP225, en de dip van Connors (RSI2 onder 10 boven het 200-daags gemiddelde).
- *Eis op 2016–2021 per onderdeel:* Sharpe minstens 0,5 na kosten en minstens vier van de zes jaren winst.

**C. Samen op één rekening.** Alles uit A en B dat slaagt, met evenveel risico per onderdeel (geen gewichten zoeken). De inzet is op 2016–2021 zo groot dat de diepste val 25% is. *Controle op 2022–2026 met precies die inzet:* elk kalenderjaar winst, val hoogstens 35%, en minstens de helft van de maandwinst van 2016–2021. Daarna pas: welke inzet geeft 5% per maand over 2016–2026, en wat is dan de diepste val en het slechtste jaar.

**Niet doen:** martingale, grid, bijkopen in verlies (verboden door Cas), valuta-, grondstof- en indexregels die al zijn afgewezen opnieuw afstellen, of een jaar weglaten omdat het tegenzit.

### Uitkomst A: liquidity sweep met break-even op kwartierkaarsen — afgewezen

35 markten (bitcoin en ether van Binance, de rest als eerder), 1.620 versies per markt, 2016–2021. Programma: `prive/sweep.cpp`, uitdraai: `prive/sweep.py`.

| Groep | Gemiddeld per trade na kosten | Zonder kosten | Versies die slagen |
|---|---|---|---|
| Valuta (10) | −0,28 keer het risico | +0,00 | 0 van 1.605 |
| Metalen (5) | −0,98 | +0,03 | 0 van 1.560 |
| Indexen (11) | −0,20 | +0,02 | 0 van 1.590 |
| Energie en granen (7) | rond −0,57 (middelste versie) | +0,01 (middelste versie) | 0 van 1.560 |
| Crypto (2) | −0,19 | −0,02 | 0 van 1.260 |
| Alles samen | −0,41 | +0,01 tot +0,02 | 0 van 1.620 |

- **Er zit vóór kosten een klein voordeel in sweeps** (+0,02 keer het risico per trade), maar de stop is zo klein dat de kosten twintig keer zo groot zijn.
- **Break-even helpt niet:** alles samen −0,408 zonder, −0,420 bij +0,5 en −0,415 bij +1 keer het risico. Er gaan minder trades naar de volle stop, maar er gaan evenveel winnaars verloren (raak 30, 18 en 24%).
- **Wachten op een omslag van structuur (C3) is het minst slecht** (−0,13 tegen −0,50 voor meteen instappen), en nog steeds verlies.
- *Alleen goud* (niet vooraf als groep genoemd): vijf versies slaagden, de beste (draaipunt H4, C3, doel 1 keer het risico, tegen de dagtrend) met +0,30 per trade, t 4,1, zes van zes jaren winst, 109 trades. *Extra controle op 2007–2015:* **−0,16 per trade, t −2,4, twee van negen jaren winst.** Dat was dus toeval: wie 1.620 versies probeert, vindt er altijd een paar.

**A2 en A3 (vooraf vastgelegd, na het zien van A):** omdat de kosten het probleem zijn, precies dezelfde 1.620 versies op *uurkaarsen* (hoogstens 5 dagen vast, C2 binnen 4 kaarsen, C3 binnen 8) en op *4-uurskaarsen* (hoogstens 20 dagen). Weekend blijft open, met een sprong op de openingskoers. Zelfde eis op 2016–2021, en wat slaagt moet ook op 2005–2015 boven nul zijn met t minstens 1,5, vóór de controle op 2022–2026.

### Uitkomst A2 en A3 op 2016–2021: alleen crypto slaagt

| Groep | Uurkaarsen, gemiddeld per trade | Geslaagd | 4-uurskaarsen, gemiddeld per trade | Geslaagd |
|---|---|---|---|---|
| Valuta | −0,16 | 0 | −0,10 | 0 |
| Metalen | −0,56 | 0 | −0,32 | 0 |
| Indexen | −0,13 | 0 | −0,12 | 0 |
| Energie en granen (middelste versie) | −0,36 | 0 | −0,23 | 0 |
| **Crypto (bitcoin en ether)** | −0,10 | **14** | −0,02 | **44** |
| Alles samen | −0,24 | 0 | −0,16 | 0 |

Break-even maakt ook hier bijna niets uit (alles samen op uurkaarsen −0,247 zonder, −0,241 met). Bij crypto slagen vooral versies met C3, mét de dagtrend mee en zonder doel (laten lopen): dat is eigenlijk instappen in een trend na een sweep. De trades overlappen, dus de t-waarden zijn te mooi.

**Vastgelegd vóór het openen van 2022–2026** (oude jaren van crypto met echte toppen en bodems heb ik niet, dus die stap vervalt): per kaarslengte de versie met de hoogste t, plus alle geslaagde versies samen.
- Uurkaarsen: 1070 = draaipunt H1, C3, hoogstens 5 dagen, break-even bij +0,5, trend mee (+0,41 per trade, t 3,7, 559 trades).
- 4-uurskaarsen: 524 = Azië, C3, hoogstens 20 dagen, geen break-even, trend mee (+0,83 per trade, t 4,4, 438 trades).

### Controle van de sweeps op bitcoin en ether, 2022–2026

| Versie | Gemiddeld per trade 2016–2021 | 2022–2026 | t | 2022 / 2023 / 2024 / 2025 / 2026 | Oordeel (t ≥ 1,5 en 4 van 5 jaren) |
|---|---|---|---|---|---|
| 1070, uurkaarsen, draaipunt, 5 dagen, break-even +0,5 | +0,41 | +0,14 | 1,7 | −0,23 / +0,82 / +0,05 / −0,15 / +0,14 | niet gehaald (3 van 5) |
| **524, 4-uurskaarsen, Azië-sweep, 20 dagen, geen break-even** | +0,83 | **+0,29** | 2,0 | +0,04 / +1,19 / +0,04 / −0,21 / +0,21 | **gehaald** |
| 536, dezelfde met break-even bij +1 (niet vooraf gekozen) | +0,74 | +0,40 | 2,9 | +0,15 / +1,31 / +0,16 / −0,01 / +0,22 | gehaald |

Van de 44 geslaagde 4-uursversies blijven er 36 boven nul in 2022–2026 (gemiddeld +0,14 per trade tegen +0,4 tot +1,2 ervoor). De sweep-instap mét de trend mee op bitcoin en ether gaat dus door naar C; de rest van A is afgewezen. Voor goud, valuta, indexen en olie levert liquidity sweep, met of zonder break-even, niets op na kosten.

### Uitkomst B op 2016–2021 (dagrendementen na kosten, 1% risico per trade of 1% schommeling per dag per markt)

Munten: 742 munten uit het openbare archief van Binance, ook de 203 die later stopten, dagkoersen vanaf 17 augustus 2017. Stabiele munten, goudmunten en dubbelgangers eruit. "MT5" = 0,25% per kant en 20% rente per jaar op alles wat openstaat; "beurs" = 0,15% per kant zonder rente. Programma's: `prive/munten.py`, `prive/blokken.py`, `prive/toon.py`.

| Onderdeel | Sharpe | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | Eis (Sharpe 0,5 en één verliesjaar) |
|---|---|---|---|---|---|---|---|---|
| Goud uurtrend (robot) | 0,35 | +15 | +4 | −17 | +16 | +68 | −26 | nee |
| Goud dagmand kopen / beide | 0,20 / −0,16 | +2 / 0 | −1 / −5 | −5 / −4 | +11 / +5 | +9 / +2 | −6 / −9 | nee |
| Bitcoin uurtrend (robot) | 1,28 | – | +50 | +7 | +118 | +163 | −14 | ja |
| Bitcoin uurtrend verkopen | −0,36 | – | −13 | +44 | −23 | −17 | −24 | nee |
| Ether uurtrend | 1,35 | – | +16 | +23 | −3 | +243 | +44 | ja |
| Ether uurtrend verkopen | 0,30 | – | −20 | +153 | +13 | −30 | −25 | nee |
| Sweep 4 uur (bitcoin en ether) | 1,27 | – | +17 | +34 | +50 | +287 | +55 | ja |
| Dagmand indexen kopen / beide | 0,28 / −0,10 | −1 / −6 | +12 / +7 | −6 / −3 | +3 / −4 | +3 / +7 | +1 / −7 | nee |
| Index-dip (RSI2) | 0,10 | −1 | +7 | −8 | +2 | −2 | +6 | nee |
| Dagmand top 10 kopen (MT5) | 1,24 | – | +2 | −2 | +5 | +15 | +15 | ja |
| Dagmand top 20 kopen (MT5) | 1,07 | – | +1 | −2 | +2 | +11 | +12 | ja |
| Dagmand bitcoin en ether kopen (MT5) | 1,61 | – | +11 | −1 | +14 | +37 | +16 | ja |
| **Dagmand top 10 beide kanten (MT5)** | 0,79 | – | +2 | +9 | +2 | +3 | +10 | ja, elk jaar winst |
| Dagmand top 20 beide kanten (MT5) | 0,58 | – | +1 | +7 | 0 | 0 | +9 | ja |
| **Dagmand bitcoin en ether beide kanten (MT5)** | 1,22 | – | +9 | +14 | +5 | +24 | +12 | ja, elk jaar winst |

Goud haalt op 2016–2021 de eis niet; het zit alleen in de robot omdat het in 2019–2020 en vanaf 2023 zo goed was. Index en goud laat ik ter informatie wel zien, maar ze doen niet mee in C.

**C, vastgelegd vóór het openen van 2022–2026** (alles met MT5-kosten, evenveel schommeling per onderdeel, gemeten op 2016–2021):
- **C1 = alles wat slaagt:** bitcoin- en etheruurtrend, sweep 4 uur, en de zes dagmanden (top 10, top 20 en bitcoin met ether; kopen en beide kanten).
- **C2 = eenvoudig, alleen bitcoin en ether:** de twee uurtrends, de sweep en de dagmand van bitcoin en ether met beide kanten.
- Inzet zo dat de diepste val op 2016–2021 25% is. Controle zoals in het plan: elk jaar 2022–2026 winst, val hoogstens 35%, minstens de helft van de maandwinst.

### Uitkomst C: beide combinaties halen de controle niet

Voor 2016 en begin 2017 zijn echte uurkaarsen van bitcoin (vanaf oktober 2015) en ether (vanaf mei 2016) van de beurs Gemini toegevoegd (cryptodatadownload.com; na de start van Binance 1 bp middelste verschil), en slotkoersen van Kraken voor de andere munten. Toen was crypto veel duurder: voor 2018 rekent alles met 6 keer de spread en 5 keer het glijden, de dagmand met dubbele kosten, en een trade gaat niet door als de spread groter is dan 15% van de stopafstand (zoals in de robot).

| Combinatie (inzet: 25% val op 2016–2021) | 2016–2021 per maand | 2022–2026 per maand | Val nieuw | 2022 | 2023 | 2024 | 2025 | 2026 (11 mnd) |
|---|---|---|---|---|---|---|---|---|
| C1 alles | +4,3% | **+0,3%** | −41% | −14 | +29 | +25 | −15 | −1 |
| C2 eenvoudig | +4,6% | **+0,8%** | −37% | −5 | +39 | +21 | +4 | −2 |

In 2016–2021 was elk jaar winst; daarna houden de trends op munten het niet vol. Eis (elk jaar winst, val ≤ 35%, minstens de helft van de maandwinst): niet gehaald. **C1 en C2 zijn afgewezen.**

Los bekeken (zelfde schaal, dus achteraf): bijna elke trend op munten verliest in 2022 en 2025. Beter in 2022–2026: goud uurtrend (Sharpe 0,92), goud dagmand kopen (1,08), index-dip (0,81), bitcoin uurtrend (0,60) en **de sweep op 4 uur mét break-even bij +1 (0,86, en als enige elk jaar 2016–2026 winst: +20 +90 +13 +24 +58 +20 +7 +82 +7 +0 +5%)**. Zonder break-even was 2025 −6%.

### D (vooraf vastgelegd): dezelfde sweep met break-even op munten die nog niet bekeken zijn

De sweep met break-even (versie 536) was niet vooraf gekozen, dus dat elk jaar winst is kan toeval zijn. Een eerlijke nieuwe toets is er wel: andere munten.
- *Munten:* op elk moment de tien meest verhandelde munten (middelste dagvolume van 30 dagen) behalve bitcoin en ether, ook verdwenen munten, echte 4-uurskaarsen van Binance, 2018 tot en met november 2026. Een munt mag pas meedoen op dagen dat hij in die tien zit.
- *Regels, exact zoals ze zijn:* 536 (Azië-niveau, omslag van structuur, 50-dagentrend mee, geen doel, break-even bij +1, hoogstens 20 dagen) en 524 (zonder break-even). Daarnaast het gemiddelde van alle zes niveaus met dezelfde andere instellingen, met en zonder break-even.
- *Kosten:* spread 0,2%, glijden 0,05% per kant, rente 20% per jaar.
- *Eis:* gemiddeld per trade boven nul in 2018–2021 én in 2022–2026, t minstens 2 over alles samen (per week samengeteld, want munten bewegen samen), en minstens zes van de negen jaren winst.

### Uitkomst D: op andere munten niet meer sinds 2022, op bitcoin en ether wel stevig

| Toets | 2018–2021 per trade | 2022–2026 per trade | t (per week) | Jaren winst | Oordeel |
|---|---|---|---|---|---|
| 536 op 130 andere munten, 4.342 trades | +0,36 | **−0,01** | 1,7 | 7 van 9 | niet gehaald |
| 524 zonder break-even | +0,40 | +0,04 | 1,9 | 7 van 9 | niet gehaald |
| alle zes niveaus, break-even bij +1, 10.650 trades | +0,42 | −0,02 | 2,1 | 7 van 9 | niet gehaald |
| dezelfde zonder kosten | +0,52 | +0,09 | 3,5 | 7 van 9 | er is iets, maar de kosten eten het op |

Andere munten komen er dus niet bij, en break-even is daar niet beter dan zonder. (Aandelen in muntvorm zoals NVDAB tellen niet mee.)

**Bitcoin en ether, dezelfde regel, alle zes niveaus samen, break-even bij +1** (som van keer het risico per jaar; de jaren 2022–2026 waren al open, dus dit is een stevigheidsproef en geen blinde toets):

| Versie | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | Sharpe oud / nieuw |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zonder break-even | +123 | +473 | +112 | +313 | +246 | +130 | +8 | +185 | +70 | +107 | +108 | 1,48 / 0,63 |
| **break-even bij +1** | +149 | +369 | +119 | +190 | +183 | +147 | +50 | +243 | +84 | +148 | +117 | 1,47 / **0,95** |
| kaarsen 1 / 2 / 3 uur verschoven, break-even bij +1 | | | | | | | +23 / +7 / +46 | | | | +82 / +28 / +64 | 1,68 / 0,96 · 1,53 / 0,69 · 1,52 / 0,94 |
| hoogstens 10 of 40 dagen, break-even bij +1 | | | | | | | +15 / +11 | | | | +74 / +97 | 1,47 / 0,88 · 1,28 / 0,68 |

**Elke versie met break-even bij +1 heeft elk jaar 2016–2026 winst**, bij alle vier de indelingen van de kaarsen en bij 10, 20 en 40 dagen. Alleen bitcoin: 11 van 11 jaren; alleen ether: 10 van 11 (2016 −18). Raak 22%, volle stop 45%, rond nul 31%; de beste 5% van de trades levert alle winst. Middelste stop 4,8% van de koers, 2.818 trades in elf jaar.

*Op alle andere markten* (33, zelfde regel, trend mee) is het gemiddelde op 2016–2021 en 2022–2026 rond nul of negatief; alleen goud +0,01 / +0,25. Het is dus geen "sweep-voordeel" dat overal werkt, maar een goedkope instap in de trends van bitcoin en ether.

**Samen met de rest** (evenveel schommeling per onderdeel, verkenning achteraf): sweep, goudtrend, bitcointrend en index-dip samen geven Sharpe 1,35 (oud) en 1,49 (nieuw). Bij een val van 25% is dat 2,2% per maand. **5% per maand kost een val van 55%.** De sweep alleen: 2,2% bij 25% val, 5% kost 59%.

### E (vooraf vastgelegd): dezelfde sweep met een kleinere val

Het signaal blijft gelijk; alleen sluiten en omvang veranderen. Kiezen op 2016–2021 op winst per maand bij 25% val, beter in béíde helften (2016–2018 en 2019–2021), daarna één controle op 2022–2026 met dezelfde maat.
- *E1 plafond op de schommeling per munt:* alle open trades van een munt samen mogen per dag hoogstens 1, 2 of 3 keer het risico per trade schommelen (dagkoers, 20 dagen); daarboven alles naar verhouding kleiner.
- *E2 stop schuift mee:* na break-even naar het laagste (hoogste) punt van de laatste 30, 60 of 90 kaarsen (5, 10, 15 dagen).
- *E3 winst vastzetten:* vanaf +2, +3 of +5 keer het risico altijd de helft van de beste winst vast.
- *E4 geen dubbele trades:* meer niveaus op dezelfde kaars telt als één trade.
- *E5 hoogstens 2, 3 of 5 trades tegelijk per munt met nog risico* (trades op break-even tellen niet).

### Uitkomst E: het plafond op de schommeling helpt, de rest niet

Winst per maand bij een inzet die precies 25% val geeft (`prive/omvang.py`). "Echt" = zoals een robot het doet: aan het eind van de dag alle open trades van die munt evenveel kleiner, nooit weer groter, met kosten.

| Versie | 2016–2021 alles / 1e helft / 2e helft | Sharpe | 2022–2026 | Sharpe |
|---|---|---|---|---|
| basis (break-even +1) | 2,64 / 2,96 / 3,76 | 1,47 | 1,71 | 0,95 |
| zonder break-even | 3,04 / 3,16 / 3,83 | 1,48 | 0,91 | 0,63 |
| **E1 echt, plafond 2R (gekozen, midden van het plateau)** | **5,58 / 6,31 / 4,99** | **1,94** | **1,80** | **0,98** |
| E1 echt, plafond 1 / 1,5 / 3 / 4R | 4,69 / 5,21 / 5,58 / 5,69 | 1,92 / 1,97 / 1,87 / 1,86 | 1,90 / 1,87 / 1,60 / 1,53 | 0,98 / 0,99 / 0,90 / 0,87 |
| E1 2R zonder break-even | 5,51 / 6,43 / 5,17 | 1,96 | 1,22 | 0,74 |
| E2 stop op 30 / 60 / 90 kaarsen | 2,64 / 2,22 / 2,22 | 1,30–1,43 | 0,81 / 1,68 / 1,72 | 0,67 / 0,95 / 0,96 |
| E3 helft vast vanaf +2 / +3 / +5 | 2,92 / 2,80 / 2,98 | 1,31–1,42 | 1,28 / 1,17 / 1,11 | 0,73–0,88 |
| E4 geen dubbele | 2,48 | 1,53 | — | — |
| E5 hoogstens 2 / 3 / 5 met risico | 3,47 / 3,04 / 2,45 | 1,51–1,72 | 1,66 / — / — | 0,96 |

E1 met plafond 2R is gekozen op de oude jaren en is op de nieuwe jaren iets beter dan de basis (1,80 tegen 1,71): **gehaald, maar het grote voordeel zat vooral in 2016–2021.** Bij 0,67% risico per trade: +60 +278 +44 +108 +86 +50 | +18 +128 +12 +33 +25%, elk jaar winst, 4,3% per maand over alles, 2,8% in 2022–2026, val −39%.

**Controle op de kaarsen:** de test zet break-even pas aan het eind van een 4-uurskaars. Alle sluitingen opnieuw op uur- en kwartierkaarsen (`sweep.cpp fijn=`): +0,636R / +0,635R / +0,635R per trade, elk jaar 2016–2026 gelijk op 0 tot 5R na. Break-even is dus geen gevolg van grove kaarsen.

### E6 en E7 (vooraf vastgelegd): spreiding over instellingen, en de hele rekening met goud

- *E6a:* dezelfde sweep (E1, plafond 2R), het risico verdeeld over de vier indelingen van de 4-uurskaarsen. *E6b:* verdeeld over vier indelingen × 10, 20 en 40 dagen × trend van 25, 50 en 100 dagen. Geen keuze uit losse instellingen. Alleen overnemen als Sharpe én winst per maand bij 25% val in béide perioden beter zijn dan E1; bij klein verschil wint de eenvoudigste.
- *E7:* sweep en goud op één rekening, 2 : 1 in schommeling. Goud = de twee goudregels die er al waren, elk de helft: de uurtrend van de robot en de rustige dagtrend (alleen kopen). Op 2016–2021 haalde goud de eis los niet; daarom eerst een toets op jaren die in deze ronde niet gebruikt zijn: **2005–2015, eis Sharpe boven 0,4 voor de twee samen**. Haalt goud dat niet, dan blijft de rekening zonder goud.
- Van de hele rekening: elk kalenderjaar 2016–2026, inzet en val bij 3, 4 en 5% per maand, dubbele kosten, 12-maandsperioden vanaf elke maand, kans op een verliesjaar, hefboom en kleinste lots.

### Uitkomst E6: afgewezen. Uitkomst E7: elk jaar winst, maar de val is groot

| Versie van de sweep | 2016–2021 (bij 25% val) | Sharpe | 2022–2026 | Sharpe |
|---|---|---|---|---|
| E1 (één instelling) | 5,58% | 1,94 | 1,80% | 0,98 |
| E6a vier indelingen van de kaarsen | 6,55% | 1,99 | 1,64% | 0,95 |
| E6b 36 instellingen | 7,02% | 2,19 | **0,91%** | 0,65 |

E6a en E6b zijn in 2022–2026 slechter: afgewezen. **Waarschuwing die eruit komt:** de trendlengte van 50 dagen (vooraf vastgelegd, nooit gekozen) is in 2022–2026 de beste van vier. Sharpe van de sweep met 25 / 50 / 100 / 200 dagen: 0,60 / 0,95 / 0,21 / 0,39. Reken voor de toekomst dus op minder dan de test.

**Goud op 2005–2015** (niet eerder gebruikt in deze ronde): uurtrend Sharpe 0,29, rustige dagtrend 0,50, samen **0,45 (eis 0,4): gehaald.** Wel vier verliesjaren op rij, 2012–2015.

**Klopt het rekenmodel?** De goud- en bitcointrades per jaar naast de echte robotcode (`losse-robot`, 2018–2026): samenhang 0,93 (goud) en 0,95 (bitcoin), som 181 tegen 229R en 314 tegen 371R. Het model is dus iets voorzichtiger dan de robot.

**E7, hele rekening, sweep 2 : goud 1** (`prive/rekening.py`; kolom nu = robotcode van Eigen account, start op 1 januari):

| Jaar | Nu (tussenvorm) | Nieuw, 5% per maand | Nieuw, vier trendlijnen |
|---|---|---|---|
| 2016 | – | +67 | +85 |
| 2017 | – | +253 | +271 |
| 2018 | −9 | +28 | +33 |
| 2019 | +187 | +130 | +103 |
| 2020 | +151 | +128 | +123 |
| 2021 | −10 | +29 | +18 |
| 2022 | −10 | +2 | +4 |
| 2023 | +48 | +134 | +24 |
| 2024 | +80 | +58 | +63 |
| 2025 | +145 | +122 | +105 |
| 2026 (11 mnd) | +28 | +41 | +13 |
| Per maand / diepste val | – / −35% | 5,0% / −39% | 4,3% / −39% |

*Harde proeven, zelfde inzet (0,63% risico per sweep-trade):* dubbele kosten 3,4% per maand, val −43%, 2022 −11%. Trend van 25 / 100 / 200 dagen: 4,0 / 4,0 / 3,8% per maand, val −38 / −58 / −53%. Zonder de 5 / 10 / 20 beste dagen: 4,3 / 3,7 / 2,9%. Winst in 57% van de maanden, middelste maand +1,8%, slechtste −16%, beste +83% (januari 2023). Langste tijd zonder nieuw hoogste punt 335 dagen. Elke week een start: na 12 maanden 1% in de min, slechtste −3%. Opnieuw geloot in blokken van 60 dagen: kans op verlies per jaar 10% (uit alle jaren), 15% (uit 2022–2026), 23% (uit 2022–2026 met vier trendlijnen); diepste val in elf jaar meestal 41 tot 48%.

3% per maand kost in de test een val van 24%, 4% kost 32%, 5% kost 39%. Andere mengsels (goud even groot, bitcoinuurtrend of index-dip erbij) komen bij 5% per maand op 37 tot 54% uit: geen enkel mengsel haalt 5% met minder dan 30% val.

### E8 (vooraf vastgelegd): rem op de inzet na verlies

Doel: de val begrenzen, juist als de tactiek slechter wordt dan in de test. Inzet = volle inzet × (stand / hoogste stand − v) / c, tussen 0 en 1. Vier versies: v = 0,60 of 0,65, c = 0,20 of 0,30. Vergelijken met een vaste inzet op dezelfde gelote paden (uit 2016–2026 en uit 2022–2026 met vier trendlijnen): alleen overnemen als bij gelijke middelste winst per maand de slechtste 10% van de vallen kleiner is.

### Uitkomst E8: rem afgewezen

In het dagmodel leek de rem goed (bij 4,5% per maand een slechtste val van 33% in plaats van 48%, geloot). Maar in de rekening zoals een robot hem draait (`rekening.py echt`: bedrag op het spel vast bij de instap, dagelijks plafond) valt het tegen: 4,9 → 3,9% per maand bij val −29%, 2022 wordt −9% en 2023 zakt van +117 naar +18%, omdat de inzet net klein stond toen de grote trend van januari 2023 begon. Geen verliesjaar is een harde eis van Cas. **Geen rem.** Zonder rem in de echte rekening (0,63% risico): 4,9% per maand, val −39%, +66 +243 +25 +126 +125 +28 | +1 +117 +57 +124 +40%. Met vier stemmende trendlijnen: 4,6% per maand, val −39%, 2022 −3%.

### F (vooraf vastgelegd): dips kopen in bitcoin en ether

Trends geven in rommelige maanden winst terug (februari tot augustus 2023: −39%). Een tegenhanger is nog niet getest op munten: precies de regel van de index-dip (dagslot, RSI over 2 dagen onder 10, koers boven het gemiddelde van 200 dagen, eruit boven het gemiddelde van 5 dagen), alle dagen van de week, kosten en rente zoals bij de sweep. Daarnaast dezelfde regel op goud. Eis: Sharpe op 2016–2021 minstens 0,5 na kosten; dan één controle op 2022–2026 boven 0,3. Alleen dan op de rekening, met de helft van het gewicht van goud.

### Uitkomst F: dips kopen afgewezen

| Dip-regel (RSI2 onder 10, boven het 200-daags gemiddelde) | Sharpe 2016–2021 (eis 0,5) | 2022–2026 |
|---|---|---|
| bitcoin en ether samen, 186 trades | 0,33 | 0,60 |
| alleen bitcoin / alleen ether | 0,15 / 0,39 | 0,69 / 0,32 |
| goud | 0,11 | 0,26 |

De samenhang met de sweep is wel laag (−0,07), maar de eis op de oude jaren is niet gehaald. **Afgewezen.** De cijfers van 2022–2026 tellen daarom niet mee.

### G. Past het op een gewone rekening? Hefboom, hele lots en waar je begint

`rekening.py`, deel C. Het bedrag op het spel staat vast bij de instap, dagelijks plafond van 2 keer het risico per munt, geen rem. Hefboom 1:2 op munten (Vantage, Europa): hoogstens 1,9 keer het vermogen aan munten open; zonder grens was het hoogste 2,9 keer en op 99 van de 100 dagen onder 1,5 keer.

| Risico per trade | Per maand 2016–2026 / 2016–2021 / 2022–2026 | Diepste val van de hoogste stand | Een jaar na elke weekstart: middelste / slechtste | Laagst onder de inleg: middelste / 1 op 10 / slechtste start |
|---|---|---|---|---|
| 0,36% | 2,9 / 3,3 / 2,5% | −24% | +43 / −1% | −4 / −13 / −23% |
| 0,49% | 3,8 / 4,3 / 3,1% | −30% | +59 / −7% | −5 / −17 / −30% |
| 0,63% | 4,6 / 5,4 / 3,6% | −39% | +73 / −19% | −7 / −22 / −38% |
| 0,77% | 5,2 / 6,3 / 3,9% | −46% | +88 / −30% | −8 / −27 / −45% |

Goud is het kleinste lot 1 ounce (3.658 dollar op 18 december 2026), bitcoin 0,01 en ether 0,1 (aangenomen; controleren bij de broker). Start op 1 januari met 10.000 dollar, alles op hele lots bij de prijs van nu, goudtrades los nagespeeld:

| Jaar | Nu: Eigen account (robot) | Nieuw 0,49% | Nieuw 0,63% | Nieuw 0,77% |
|---|---|---|---|---|
| 2016 | niet gemeten | +44 | +53 | +57 |
| 2017 | niet gemeten | +153 | +234 | +337 |
| 2018 | −9 | +12 | +21 | +30 |
| 2019 | +187 | +83 | +113 | +147 |
| 2020 | +151 | +69 | +114 | +144 |
| 2021 | −10 | +16 | +22 | +25 |
| 2022 | −10 | +2 | +5 | +1 |
| 2023 | +48 | +75 | +77 | +68 |
| 2024 | +80 | +41 | +45 | +61 |
| 2025 | +145 | +83 | +121 | +138 |
| 2026 (11 mnd) | +28 | +39 | +36 | +53 |
| Per maand 2016–2026 | – | 3,5% | 4,4% | 5,1% |
| Per maand 2018–2026 | 3,6% | 3,1% | 3,8% | 4,4% |
| Diepste val binnen een jaar | −35% | −28% | −37% | −44% |
| Laagste stand onder de inleg | −10% | −19% | −21% | −24% |

- **Minstens 10.000 dollar.** Met 5.000 dollar wordt 2022 −3 tot −15% omdat 561 tot 813 goudtrades kleiner zijn dan het kleinste lot; met 10.000 dollar is 2022 −5 tot +5%, met 25.000 dollar +1 tot +3%. **2022 is dus rond nul, geen duidelijke winst.**
- Zonder break-even: 4,5% per maand, val −44%, 2022 −7%. Break-even bij +0,5: 4,0%, val −33%, 2022 −11%. **Break-even bij +1 is de beste van de drie.**
- Dubbele kosten: 3,1% per maand, 2022 −12%. Rente op munten 5% in plaats van 20% per jaar: 5,0% per maand, 2022 +6%. Een broker met lage nachtrente op bitcoin en ether is dus veel waard.
- Winst in 55% van de maanden, 42% van de maanden minstens 5%, slechtste maand −16% (juli 2026), langste tijd zonder nieuw hoogste punt 332 dagen (0,63%).

**Kijkt de test in de toekomst?** De koersen zijn op 80 willekeurige momenten afgeknipt en de sweeps opnieuw berekend: 52.897 trades vergeleken, geen enkele andere instap, richting, stop of uitkomst. Alleen de 250 trades die op het knippunt nog openstonden ontbreken, zoals het hoort.

### Conclusie ronde 149

1. **De sweep met break-even werkt alleen op bitcoin en ether, op 4-uurskaarsen, met de trend van 50 dagen mee.** Op valuta, metalen, indexen, energie en 130 andere munten verliest hij na kosten.
2. **Samen met de goudtrend was er in de test geen verliesjaar in 2016–2026**, met 2022 op ongeveer nul. Dat is de echte verbetering: Eigen account van nu heeft drie verliesjaren (2018, 2021, 2022). Per maand is het over 2018–2026 bij een gelijke val ongeveer even goed, niet beter.
3. **5% per maand over 2016–2026 lukt in de test alleen met 0,77% risico en een val van −46%.** De eis uit het plan (5% per maand, elk jaar winst én hoogstens 30% val) is dus niet gehaald. Bij hoogstens 30% val is het 3,5 tot 3,8% per maand.
4. **Verwachting voor de toekomst: 2,5 tot 4% per maand en een kans van 15 tot 25% op een verliesjaar.** De trend van 50 dagen was achteraf de beste van vier, 2017 telt zwaar mee (zonder 2017 4,0% in plaats van 4,6%), de laatste vijf jaar waren zwakker dan de eerste zes, en zonder de 20 beste dagen van elf jaar blijft er 2,9% in plaats van 5,0% per maand over.
5. **Voorstel: 0,49% risico, minstens 10.000 dollar, eerst op een demo.** Niet gebouwd; dat gebeurt pas na een ja van Cas, en alleen voor een demo.

**Narekenen** (Python met numpy en pandas, g++):

```
g++ -O2 -o sweep prive/sweep.cpp
python3 prive/data.py kern <map>                                          # bitcoin en ether; goud (m15, h1) uit de eerdere rondes in dezelfde vorm als GOUD.bin erbij zetten
python3 prive/rekening.py <map>/h4 <map>/h1 ./sweep <map>/m15             # alle eindcijfers van E7, E8 en G (45 seconden)
python3 prive/omvang.py <map>/h4 <map>/h1 ./sweep 2016 2021               # uitkomst E
python3 prive/data.py andere <map2> && python3 prive/anders.py <map2> ./sweep   # uitkomst D
```

## Ronde 150: verder met het privéaccount, kosten omlaag, betere sweeps en een derde winstbron (Claude, 27 december 2026)

**Vraag van Cas.** Op de vraag of ik de tactiek van ronde 149 als robot zal bouwen: "Nee ga door met verbeteren". Er wordt dus niets gebouwd. Doel blijft: echt 5% per maand, 2016 tot en met 2026, geen verliesjaar, val hoogstens 30%. Nu (0,49% risico): 3,5 tot 3,8% per maand bij −30%.

**Vooraf: wat is er nodig?** De rekening heeft Sharpe 1,64. Voor 5% per maand bij 30% val is 2,0 tot 2,2 nodig. Dat kan op drie manieren: lagere kosten, betere sweeps, of een derde winstbron die los beweegt (Sharpe 1,2, of een paar van 0,6). Al afgevallen en niet opnieuw: een mandje van veel kleine effecten en elke januari kiezen uit 197 bewezen regels (ronde 122, op 2023–2026 rond −0,1).

**A. Kosten.** De test rekent 20% rente per jaar op elke open munttrade, ook bij verkopen. Brokers rekenen koop en verkoop apart. Uitrekenen wat dat scheelt: 25% betalen bij koop en 5% krijgen bij verkoop (staat zo bij IG), 16% en 4% (ander voorbeeld van IG), en geen rente (rekening zonder swap). Ook goud zonder rente. *Ter informatie:* eeuwige futures op een cryptobeurs, met de echte rente uit het archief van Binance sinds 2019.

**B. Betere sweeps** (bitcoin en ether, 4 uur, break-even bij +1, plafond 2R; alleen dit verandert):
- *B1 instap op een teruglopende prijs:* na de omslag van structuur een limietorder, 6 kaarsen geldig, stop op dezelfde plek. Drie plekken: het doorbroken niveau, halverwege de beweging, of het geveegde niveau zelf. Raakt de kaars van instap ook de stop, dan telt hij als verlies; break-even kan pas vanaf de volgende kaars.
- *B2 volume:* alleen sweeps op een kaars met meer volume dan het gemiddelde van 30 dagen; of alleen als er van sweep tot omslag meer agressief gekocht dan verkocht is (bij verkoop andersom). Echte beurscijfers, vanaf augustus 2017.
- *B3 bitcoin en ether eens:* alleen als hun 50-dagentrend dezelfde kant op wijst.
- *B4 één plafond voor beide munten samen:* 2,5 / 3 / 3,5R per dag in plaats van 2R per munt.
- *B5 trend of rommel:* alleen als de weg van 50 dagen rechter is dan zijn eigen middelste waarde van het afgelopen jaar (nettobeweging gedeeld door alle dagbewegingen opgeteld). Buren: 30 en 100 dagen.
- *B6 eigen vormlijn:* half risico zolang het resultaat van de tactiek (altijd doorgerekend op vol risico) onder zijn gemiddelde van 50 dagen staat. Buren: 25 en 100.
- *B7 drie kaarslengtes:* 1 uur, 4 uur en 1 dag, elk een derde van het risico (hoogstens 5, 20 en 60 dagen vast).
- *Eis op 2016–2021:* Sharpe en maandwinst bij 25% val allebei beter dan nu in 2016–2018 én in 2019–2021, Sharpe over alle zes jaren minstens 0,10 hoger, de buren (B4, B5, B6) ook beter dan nu, en een filter moet beter zijn dan 95% van 200 willekeurige filters die evenveel tijd overslaan (in blokken van 30 dagen).
- *Daarna één controle op 2022–2026:* Sharpe minstens 0,10 beter dan nu (0,98) en maandwinst bij 25% val beter dan nu (1,80).

**C. Derde winstbron.**
- *C1 ether tegen bitcoin:* de verhouding van die twee, dus los van stijgen of dalen van de hele markt. Drie bestaande regels zonder afstellen: de sweep van ronde 149, de uurtrend van de robot (kopen en verkopen) en de dagmand (beide kanten). Kosten van twee trades en rente op allebei. Eis: Sharpe minstens 0,5 op de jaren tot en met 2021, daarna één controle op 2022–2026 van minstens 0,3.
- *C2 zwak slot op Amerikaanse indexen (IBS):* koop vlak voor het slot als de koers in de onderste 20% van de dag staat, verkoop vlak voor een slot in de bovenste 20%. Vier indexen even zwaar, kosten en rente van MT5. In ronde 99 sterk op 2007–2022, toen afgevallen omdat 2018, 2021 en 2022 samen niets opleverden. *Niet blind:* de regel zat in het mandje van ronde 122 dat op 2023–2026 verloor. Eis: Sharpe minstens 0,5 op 2007–2015 én op 2016–2021, daarna één controle op 2022–2026 van minstens 0,3.
- Wat slaagt komt met hetzelfde gewicht als goud op de rekening (2 : 1 : 1). Geen gewichten zoeken.

**D. Nieuwe blinde proef voor de tactiek van ronde 149 zelf:** bitcoin in 2015 (uurkoersen van Poloniex vanaf 19 februari 2015, daarna Gemini). Die maanden heb ik voor deze tactiek nog nooit bekeken. Het is kort en de handel was dun, dus dit is geen eis; de uitkomst komt er hoe dan ook in te staan.

**E. Hele rekening.** Wat slaagt samen: elk jaar vanaf 1 januari, 10.000 dollar, hele lots. Alleen "beter" als bij dezelfde val van 30% de winst per maand hoger is in 2016–2021 én in 2022–2026, en geen enkel jaar onder nul komt.

### Uitkomst A: de rente per nacht is de grootste rem

Zelfde trades, alleen de rente anders. Inzet steeds zo dat de diepste val 30% is (sweep 2 : goud 1, hefboom 1:2 op munten, zonder afronden op lots).

| Rente per jaar | Per maand 2016–2026 | 2016–2021 | 2022–2026 | 2018 | 2021 | 2022 (zwakste) | 2026 (11 mnd) |
|---|---|---|---|---|---|---|---|
| Nu: munten 20% bij koop én verkoop, goud 6% | 3,7% | 4,3% | 3,1% | +20 | +22 | +2 | +23 |
| Koop 25% betalen, verkoop 5% krijgen (IG) | 4,0% | 4,5% | 3,3% | +24 | +24 | +7 | +27 |
| Koop 16%, verkoop 4% (ander voorbeeld van IG) | 4,0% | 4,5% | 3,4% | +23 | +25 | +5 | +28 |
| Echte funding van Binance vanaf 2020 (koop betaalt, verkoop krijgt) | 4,1% | 4,4% | 3,6% | +21 | +20 | +7 | +33 |
| Munten zonder rente | 4,3% | 4,9% | 3,7% | +25 | +28 | +7 | +33 |
| **Munten en goud zonder rente** | **4,8%** | 5,4% | 4,1% | +31 | +32 | +10 | +37 |

Een trade staat gemiddeld 8 nachten open. De echte funding was gemiddeld per jaar (bitcoin): 17, 31, 4, 8, 12, 5 en 3% in 2020 tot en met 2026. **Hier is geen geluk voor nodig: elke procent rente minder is winst.** Of zo'n rekening te krijgen is, staat bij de bronnen onderaan deze ronde.

### Uitkomst B op 2016–2021: geen enkele verbetering haalt de eis

Sharpe en maandwinst bij 25% val, tussen haakjes 2016–2018 en 2019–2021. Programma: `prive/verbeter.py`. De controlejaren zijn voor B niet geopend.

| Versie | Sharpe | Maandwinst bij 25% val |
|---|---|---|
| **nu (plafond 2R per munt)** | **1,94 (2,40 / 1,62)** | **5,58 (6,31 / 4,99)** |
| B1 limietorder op doorbroken niveau / halverwege / geveegd niveau | 1,56 / 0,89 / −0,01 | 2,67 / 1,08 / −0,05 |
| B2 veel volume / koopdruk mee | 1,86 / 1,84 | 4,63 / 4,00 |
| B3 bitcoin en ether eens | 1,66 (2,23 / 1,27) | 3,03 |
| B4 één plafond 2,5 / 3 / 3,5R | 2,00 / 1,99 / 1,98 (eerste helft 2,27 / 2,24 / 2,23) | 5,79 / 5,70 / 5,96 |
| B5 rechte weg 30 / 50 / 100 dagen | 1,75 / 1,40 / 1,70 | 4,73 / 2,02 / 3,94 |
| B6 vormlijn 25 / 50 / 100 dagen | 1,90 / 1,91 / 1,90 | 5,31 / 5,20 / 5,48 |
| B7 1 uur en 4 uur samen | 1,76 (2,00 / 1,55) | 5,45 |

- **Wachten op een teruglopende prijs is veel slechter.** De beste trades lopen meteen door en komen nooit terug; die mis je dan, en de verliezers krijg je wel allemaal.
- Volume, koopdruk, allebei de munten eens, een rechte trend of de eigen vormlijn: elk filter gooit meer winst weg dan verlies.
- Eén plafond voor beide munten (B4) komt het dichtst bij, maar is in 2016–2018 slechter en over alles maar +0,05. Afgewezen.
- B7 is zonder de dagkaarsen gemeten: de niveaus "gisteren" en "Azië" bestaan daar niet.
- Bij 2.800 trades waarvan 5% alle winst maakt, zijn kleine verschillen niet te onderscheiden van geluk. Verder sleutelen aan de sweep heeft dus geen zin.

### Uitkomst C op de oude jaren: beide bronnen halen de eis

| Bron | Sharpe op de oude jaren | Eis |
|---|---|---|
| C1 ether tegen bitcoin, sweep 4 uur met break-even (2018–2021) | 0,94 | 0,5 |
| C1 uurtrend, beide kanten | 1,12 | 0,5 |
| C1 dagmand, beide kanten | 0,87 | 0,5 |
| C2 zwak slot, koop onder 0,2 en verkoop boven 0,8 (2007–2015 / 2016–2021) | 0,85 / 1,35 | 0,5 en 0,5 |

C1 met 20% rente per jaar op allebei de kanten; zonder rente 1,36 / 1,58 / 1,44. Vanaf half juli 2017 gerekend 0,88 / 1,04 / 0,77. Samenhang per week met de sweep +0,12 tot +0,25, met goud +0,21 tot +0,24. C2 bij dubbele kosten 0,78 / 1,27.

**Vastgelegd vóór het openen van 2022–2026:** C1 telt als één bron, de drie regels even zwaar (schommeling gemeten op 2018–2021; samen Sharpe 1,19). C2 = precies de regel uit het plan, vier indexen even zwaar. Eis voor elk: Sharpe minstens 0,3 op 2022–2026 na echte kosten.

### Controle van C op 2022–2026, één keer geopend

| Bron | 2022 | 2023 | 2024 | 2025 | 2026 | Sharpe (eis 0,3) |
|---|---|---|---|---|---|---|
| C1 ether tegen bitcoin, drie regels samen | −54 | −60 | −66 | +31 | −86 | **−1,16, afgewezen** (zonder rente −0,25) |
| C2 zwak slot op vier Amerikaanse indexen | +3 | +6 | +2 | +9 | +7 | **0,70, geslaagd** (dubbele kosten 0,64) |

- C1 is opnieuw een voordeel van de oude jaren dat na 2022 weg is, net als de vijf van ronde 122.
- C2 was elk jaar van 2022 tot en met 2026 positief. Blind was het niet: de regel zat in het mandje van ronde 122.
- C2 is zo gemeten dat winst telt op de dag van sluiten; dan lijkt de weg rustiger dan hij is. Met open trades elke dag erbij (`prive/zwakslot.py`) is de Sharpe 0,63 (2007–2015), 0,91 (2016–2021) en 0,52 (2022–2026). Hieronder alleen nog die strengere telling. Verliesjaren over 2007–2026: alleen 2015 en 2018.
- Een gewone stop maakt de regel kapot (ronde 99). Een noodstop op 5 / 8 / 12% onder de instap: 0,65 / 0,75 / 0,86 op 2016–2021 en 0,41 / 0,30 / 0,48 op 2022–2026. **Een noodstop op 12% kost dus bijna niets** en hoort erbij, want zonder stop is een crash in één nacht het grote risico.

### Uitkomst D: bitcoin in 2015 was verlies

120 trades, som **−20,4R** met de kosten van toen, −9,6R met de kosten van nu, +1,7R zonder kosten. 9% van de trades met winst. Ter vergelijking, bitcoin per jaar 2016–2026: +12, +347, +31, +120, +55, +115, +51, +194, +69, +68, −2R. De koersen zijn slecht (tot oktober staat de helft van de uren stil), maar de uitkomst telt gewoon mee: **2015 was met deze tactiek een verliesjaar.** Met goud (−5%) en zwak slot (−11%) erbij ongeveer −27%.

### Uitkomst E: de hele rekening haalt nu 5% per maand in de test

Sweep 2 : goud 1 : zwak slot 1, rente 20% per jaar op munten, hefboom 1:2 op munten. Zwak slot beweegt los: samenhang per week met de sweep +0,05 en −0,27, met goud −0,15 en +0,11. Sharpe van het geheel 1,64 → 1,83 (2016–2021 1,90 → 2,12, 2022–2026 1,37 → 1,51).

| Bij een diepste val van 30% | Per maand | 2016–2021 | 2022–2026 | Slechtste jaar |
|---|---|---|---|---|
| ronde 149 (sweep en goud) | 3,7% | 4,3% | 3,1% | +2% |
| **met zwak slot** | **5,2%** | **6,1%** | **4,1%** | **+7%** |
| met zwak slot en echte funding op munten | 5,4% | 6,0% | 4,6% | +9% |
| met zwak slot en munten zonder rente | 5,9% | 6,8% | 4,9% | +13% |

De eis van E is gehaald: in beide helften beter en geen jaar onder nul. Elk jaar los, start 1 januari met 10.000 dollar en hele lots (index: 0,1 lot van 1 dollar per punt, aangenomen):

| Jaar | Voorheen (ronde 149, 0,49%) | Nieuw 0,49% | Nieuw 0,58% | Verschil (0,58%) |
|---|---|---|---|---|
| 2016 | +44 | +59 | +64 | +20 |
| 2017 | +153 | +204 | +286 | +133 |
| 2018 (zwakste) | +12 | +2 | +3 | −9 |
| 2019 | +83 | +106 | +129 | +46 |
| 2020 | +69 | +118 | +167 | +98 |
| 2021 | +16 | +25 | +30 | +14 |
| 2022 | +2 | +2 | +12 | +10 |
| 2023 | +75 | +87 | +97 | +22 |
| 2024 | +41 | +44 | +48 | +7 |
| 2025 | +83 | +109 | +145 | +62 |
| 2026 (11 mnd) | +39 | +49 | +52 | +13 |
| Per maand | 3,5% | 4,3% | **5,0%** | +1,5 |
| Diepste val binnen een jaar / laagst onder de inleg | −28 / −19% | −26 / −24% | −28 / −26% | |

**Geprobeerd te breken** (val steeds 30%, per maand / slechtste jaar):
- Gewicht van zwak slot half / anderhalf / dubbel: 4,5 / 4,8 / 4,4%, slechtste jaar +5 / +3 / −2%. Grenzen anders (koop onder 0,10 of 0,30, verkoop boven 0,5 of 0,9): 5,0 / 4,2 / 5,7 / 5,1%, geen verliesjaar. Vijf minuten later 5,3%. Vier keer de indexkosten 4,8%. Zonder US100 of US500 4,6 / 5,0%.
- Index samen hoogstens 2 keer het vermogen (hoogste was 5,2 keer): 5,2%, slechtste jaar +8%. **Dat plafond hoort erbij:** het kost niets en maakt een crash minder erg.
- **Dubbele kosten en rente: 2,8% per maand, slechtste jaar −6%. Dan is het doel niet gehaald.**
- **Trend van 25 / 100 / 200 dagen in plaats van 50: 4,4 / 2,7 / 3,3% en verliesjaren van −5 / −8 / −7%.** Vier trendlijnen laten stemmen: 4,0%, slechtste jaar +5%. De 50 dagen zijn dus achteraf de beste.
- Zonder de 5 / 10 / 20 beste dagen van elf jaar (0,58%): 4,7 / 4,2 / 3,5%, met 2018 op −14% en 2022 op −6%. Zonder 2017: 4,5%.
- 2007–2015 zonder munten (goud en zwak slot, zelfde inzet): +40 +16 +33 +43 +23 −6 +9 −1 −15%.
- Elke week een start: na een jaar middelste +90%, slechtste −4%. Winst in 64% van de maanden, middelste maand +3,5%, slechtste −16%, slechtste dag −10% (4 april 2025). Geloot: kans op een verliesjaar 6 tot 10%, val over elf jaar meestal 35 tot 39%, 1 op 10 keer dieper dan 46 tot 51%.

### Conclusie ronde 150

1. **In de test over 2016–2026 is het doel gehaald: 5,0% per maand, geen verliesjaar, val rond 30%.** Dat kwam niet door betere sweeps maar door een derde bron die los beweegt.
2. **Zekerheid is dat niet.** 2015 (−27%) laat zien dat een verliesjaar gewoon kan. Reken op 3 tot 4% per maand, 10 tot 20% kans op een verliesjaar (de andere trendlengtes hadden er 1 of 2 in elf jaar) en af en toe een val van 35 tot 45%.
3. **De rente per nacht is de grootste knop.** Een rekening met echte funding of zonder rente op bitcoin en ether is 0,2 tot 0,7% per maand waard; "swapvrij" met een vaste vergoeding per nacht vaak niet.
4. Niet gebouwd: Cas wil eerst verder verbeteren. Voor een demo: 0,49 tot 0,58% risico, minstens 10.000 dollar, noodstop 12% en plafond 2 keer op de indexen.

**Bronnen over rente per nacht** (opgezocht 27 december 2026): [IG](https://www.ig.com/en/help-and-support/cfds/fees-and-charges/why-is-overnight-funding-charged-and-how-is-it-calculated-), [OANDA](https://www.oanda.com/au-en/trading/financing-fees), [ThinkMarkets swap-free](https://www.thinkmarkets.com/en/swap-free/), [Vantage Perpetual (rekening met funding in plaats van swap)](https://www.vantagemarkets.com/en-au/cfd-trading/accounts/perpetual/), [uitleg rekeningen Vantage door een ander](https://backcom.io/en/vantage-account-types), [ESMA over eeuwige futures](https://www.financemagnates.com/forex/regulation/esma-tells-firms-perpetual-futures-fall-under-eu-cfd-rules/). De pagina's van Vantage weigeren automatisch lezen; of Cas die rekening kan krijgen en wat de hefboom is, moet hij zelf in zijn klantomgeving bekijken.

**Narekenen** (`TVW_DATA` = map met `h4/`, `h1/`, `m15/` uit ronde 149, het programma `sweep`, `npz/` uit ronde 99 en lege mappen `fund/`, `vol/`, `paar/h1`, `paar/h4`, `cache/`):

```
python3 prive/rente.py haal && python3 prive/rente.py                                  # A
python3 prive/volume.py <vol> && python3 prive/verbeter.py <h4> <h1> <sweep> <vol> toeval    # B
python3 prive/derde.py <h4> <h1> <sweep> <m15> <vol> <paar> controle                   # C1
python3 prive/zwakslot.py <npz> <TVW_DATA>/slot.npz                                    # C2
python3 prive/blind15.py <Poloniex_BTCUSDT_1h.csv>                                     # D
python3 prive/drie.py samen|toets|lots|hard|oud                                        # E
```
