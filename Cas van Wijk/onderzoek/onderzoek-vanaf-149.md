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
