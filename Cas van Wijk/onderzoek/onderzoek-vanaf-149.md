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
