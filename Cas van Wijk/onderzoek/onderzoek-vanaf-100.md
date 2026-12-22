# Onderzoek vanaf ronde 100: forex

Vervolg op `onderzoek-vanaf-96.md`. Nieuwe opdracht van Cas (22 december 2026): meer focus op euro, dollar en yen, zo ver mogelijk terug in de geschiedenis, en een programma dat het merkt als de prijs op een niveau komt waar hij heel vaak is geweest (sterk orderblok en dat soort dingen).

## Ronde 100: werken vaak bezochte niveaus en orderblocks?

### Koersen

| Bron | Periode | Soort |
|---|---|---|
| Amerikaanse centrale bank (H.10) | 1971–1998 | 1 koers per dag |
| Europese centrale bank | 1999–nu | 1 koers per dag |
| OANDA via Hugging Face | 2005–11 december 2026 | 5 minuten, 10 paren |

Mark omgerekend naar euro met de vaste koers 1,95583. Scripts: `niveau/oud.py`, `niveau/klaar.py`.

### Wat er al bekend was

- Osler (New York Fed, 2000): bij niveaus van zes banken stopte de beweging binnen 15 minuten in 60,8% van de gevallen, bij willekeurige niveaus 56,2%. Yen +5,6 punt. Niveaus die de banken zelf "sterk" noemden deden het niet beter.
- Garzarelli e.a. (2014) en Chung en Bellotti (2021): hoe vaker een niveau hield, hoe groter de kans dat het weer houdt; dat effect slijt met de tijd.
- Geen van drieën rekent handelskosten mee. Dat doen we hier wel.

### Vastgelegd vóór de uitkomsten

- **Dag en ATR:** dag van 17.00 tot 17.00 uur New York. ATR = gemiddeld dagbereik van de laatste 20 afgesloten dagen.
- **Draaipunt:** een top of bodem waarna de prijs minstens 1 ATR terugliep. Telt pas mee vanaf het moment dat die terugloop er is (geen kennis vooraf).
- **Sterkte:** aantal draaipunten in het geheugen binnen 0,1 ATR van het niveau.
- **Bezoek:** de prijs raakt een niveau (raster van 5 pips) nadat hij er minstens 1 ATR vanaf is geweest.
- **Uitkomst:** draait de prijs eerst een half ATR terug (gedraaid) of loopt hij eerst een half ATR door (gebroken)? Kansloos toeval is 50%. Ook met 0,25 en 1 ATR.
- **Kenmerken (15):** draaipunten ooit, laatste jaar, ten opzichte van de omgeving, aan dezelfde kant; dagen bezocht; aantal keer achter elkaar gehouden; ronde getallen (00/50); top en bodem van vorige dag, week, maand en jaar; orderblok op H1, H4 en D1; tijd op prijs (60 dagen); tijd sinds het laatste draaipunt.
- **Kiezen:** EURUSD, USDJPY, EURJPY, GBPUSD, GBPJPY, 2005–2022. **Controle:** (a) dezelfde paren 2023–2026, (b) AUDUSD, NZDUSD, USDCAD, USDCHF, EURGBP.
- **Eis om er iets op te laten handelen:** t ≥ 3 bij hoge kosten (2×), beide helften positief (2005–2013 en 2014–2022), positief bij 3×, daarna positief in beide controles.
- **Eis om het als kans te tonen:** verschil met gewone niveaus t ≥ 3 en dezelfde richting in beide controles. Anders toont het programma het niveau zonder voorspelling.
- **Controle op de rekenmethode:** dezelfde toets op kunstmatige koersen (richting van elke balk willekeurig omgedraaid) moet overal ongeveer 50% geven.
- t-waarden met weken als groep, omdat bezoeken binnen één week samenhangen. 2023–2026 is eerder drie keer als controle gebruikt voor andere regels.

**Controles vooraf**

- Tijd: de minuutkoers ligt het dichtst bij de officiële Europese koers op precies 14.15 uur (0,004–0,006% verschil). Datum en tijd kloppen dus.
- Kunstmatige koersen (2 reeksen, 10 paren, 1,2 miljoen bezoeken): overal 49–50%. Een halve punt onder 50 komt doordat een balk die beide grenzen raakt als gebroken telt.
- Losse narekening (`niveau/steekproef.py`, 1.200 bezoeken en 72 volledige niveaus): 0 afwijkingen, behalve 5 van 1.200 orderblocks op H1 en 1 op H4 bij twee gelijke bodems.

**Uitkomst stap 1: 240.629 bezoeken op 2005–2022, vijf paren** (`niveau/ronde100-stap1-kans.txt`)

| Soort niveau | Kans op draaien (0,5 ATR) | Gewone niveaus | Verschil |
|---|---|---|---|
| 10 of meer draaipunten in het geheugen | 50,7% | 48,9% | +1,8 (t 1,3) |
| Piek in draaipunten ten opzichte van de omgeving | 47,1% | 49,4% | −2,3 (t −1,8) |
| 3 keer of vaker achter elkaar gehouden | 46,6% | 50,2% (laatst gebroken) | −3,6 |
| Rond getal (00) | 48,2% | 48,8% | −0,7 (t −2,1) |
| Orderblock H4 vers en sterk | 50,3% | 49,2% | +1,1 (t 0,4) |
| Orderblock D1 vers en sterk | 50,1% | 49,3% | +0,8 (t 0,4) |
| Veel tijd op deze prijs in 60 dagen | 51,0% | 47,7% (weinig tijd) | +3,3 (t 3,4) |

- **Geen enkel soort niveau verdient geld na kosten** als je er tegenin handelt (78 groepen, bij hoge kosten 77 negatief en 1 kleine groep van 562 bezoeken licht positief).
- Het geheugen werkt eerder andersom: vaak achter elkaar gehouden, een nieuwe top of bodem en ronde getallen worden iets vaker gebroken dan gewone niveaus.

**Stap 2, vastgelegd vóór de uitkomsten: zoals handelaren het gebruiken**

Zelfde paren en jaren om te kiezen, zelfde eisen (t ≥ 3 bij hoog, beide helften, x3 positief) en dezelfde twee controles. Stop eerst als één balk beide raakt. Nachtrente 1% per jaar.

- **2a Orderblock:** limietorder op de voorste rand bij de eerste terugkeer, stop 0,05 ATR achter de achterste rand, doel 1, 2 en 3 keer de inzet. H1, H4 en D1. Alle blokken, alleen sterke (uitbraak ≥ 1 ATR), en sterk met de trend van 20 dagen mee. 27 toetsen.
- **2b Bevestiging:** sterk niveau (10+ draaipunten, of piek) geraakt, daarna slot van een H1-kaars minstens 0,1 ATR terug. Stop voorbij het uiterste, doel 1 en 2 keer de inzet. 4 toetsen.
- **2c Doorbraak:** niveau dat minstens 3 keer achter elkaar hield. Meegaan bij aanraken, en na een H1-slot 0,1 ATR erdoorheen. Stop en doel 0,5 en 1 ATR. 4 toetsen.
- **2d Alles samen:** één rekenmodel (logistisch) dat uit alle kenmerken samen de kans leert op 2005–2022, en alleen handelt als de kans de hoge kosten dekt. 2 toetsen (0,5 en 1 ATR).

**Uitkomst stap 2: geen van de 37 toetsen haalt de eis** (`niveau/ronde100-stap2-trades.txt`, `niveau/ronde100-stap2-model.txt`)

| Regel, 2005–2022 | Trades | Doel 1R geraakt | Bruto per trade | Na hoge kosten |
|---|---|---|---|---|
| Orderblock H1, alle | 51.023 | 50,1% | 0,0% van de inzet | −15,7% |
| Orderblock H4, alle | 12.767 | 49,3% | −1,6% | −10,3% |
| Orderblock D1, alle | 2.009 | 49,3% | −1,0% | −5,4% |
| Orderblock D1, sterk en met de trend mee | 427 | 53,9% | +7,5% (t 1,6) | +2,7% (t 0,6) |
| Sterk niveau + bevestigingskaars H1 | 4.114 | 45,9% | −8,6% (t −5,1) | −19,0% |
| Doorbraak na 3 keer gehouden (1 ATR) | 3.994 | 52,8% | +5,3% (t 2,9) | +1,0% (t 0,5) |
| Model met alle kenmerken (0,5 ATR) | 99.204 bezoeken | – | +5,8% (t 4,5) | +0,5% (t 0,4), 2e helft −2,8% |

- Een orderblock is op valuta een muntworp: 240.629 bezoeken en 65.799 orderblocktrades op 2005–2022 geven 49–50%.
- Wachten op een bevestigingskaars maakt het slechter, niet beter.
- Het model voelt wel iets (zwakste 5% draait in 44,7%, sterkste 5% in 55,4%), maar te weinig voor de kosten.

**Stap 3, na het zien van stap 2 (alleen 2005–2022):** de draaiquote (draaipunten per bezochte dag) leek bij 1 ATR 55–57% te geven. Dat bleek vooral een onrustige markt te meten. Vergeleken met de eigen omgeving is het 49–50%. Een model met de onrust erbij en een model met beslisbomen halen bij hoge kosten t 0,5 of lager (`niveau/ronde100-stap3-model2.txt`).

**Controle, eenmalig bekeken: welke feiten blijven staan?** (`niveau/ronde100-controle.txt`). Kans op draaien, verschil met gewone niveaus in procentpunten.

| Feit | Barrière | 2005–2022 | 2023–2026 | Andere paren 2005–2022 | Andere paren 2023–2026 |
|---|---|---|---|---|---|
| Rond getal (00/50) | 0,25 ATR | −1,5 (t −6,0) | −1,9 (t −3,4) | −1,6 (t −4,6) | −2,2 (t −2,3) |
| Opvallend veel draaipunten (piek) | 0,25 ATR | −3,9 (t −3,4) | −5,5 (t −2,3) | −2,9 (t −2,2) | −1,2 (t −0,5) |
| Rustige markt | 0,5 ATR | −4,3 (t −3,2) | −1,1 | −2,6 (t −2,1) | −1,3 |
| 10+ draaipunten | 0,5 ATR | +1,9 (t 1,4) | −0,7 | +0,7 | +2,5 |
| Orderblock H4/D1 vers en sterk | 0,5 ATR | +1,9 (t 1,4) | +5,3 (t 2,1) | −2,1 | +0,6 |
| 3 keer of vaker gehouden | 0,5 ATR | −3,6 (t −4,2) | +2,2 | −2,7 (t −3,4) | −2,5 |

- **Blijft staan:** bij ronde getallen en bij pieken in draaipunten gaat de prijs iets vaker dóór dan bij gewone niveaus. Het derde feit (rustige markt) is pas na het zien van de uitkomsten gezocht en telt daarom minder zwaar.
- **Blijft niet staan:** orderblocks, "vaker gehouden is sterker" en top of bodem van vorige week.
- Als doorbraakhandel levert het na kosten niets op: piek 0,5 ATR echte kosten +1,3% (t 0,7) en −0,8% in 2023–2026; hoge kosten −2,2% en −5,6%.
- Niveaus uit 1971–2004 (zes paren) maken in 2023–2026 geen verschil (t −0,4 en −0,2).

### Conclusie ronde 100

Geen regel op forexniveaus of orderblocks verdient na kosten. Het programma mag sterke niveaus dus **tonen en melden**, maar er niet zelf op handelen, en moet de echte kansen erbij zetten.

### Forex-geheugen (programma)

Map `../forex-geheugen/`. Start op de pc met `START.cmd`, naast MT5 met de EA TeamVanWijk (`AlleenMeekijken` op false). Alleen lezen, nooit orders. Het geheugen bevat alle draaipunten en aankomsten van tien paren sinds 2005, dagkoersen sinds 1971 voor zes paren, en groeit door met koersen uit MT5.

- **Koers:** leest elke seconde of de EA `status.txt` vernieuwde (dat doet hij elke 3 seconden) en geeft daaruit alleen de koersregels door, nooit rekeninggegevens. De lopende kaars volgt die koers, de EA zet elke minuut de echte kaarsen klaar.
- **In het kantoor (V27.44):** kopje Koers toont dezelfde pagina. Het kantoor start het programma als apart proces met lagere voorrang en opent het via `localhost`, zodat de browser er een eigen proces voor maakt. Negen keten-tests geven in V27.43 en V27.44 dezelfde orders; met Koers open staat de handelspagina hooguit 19 ms stil, ook op een vijf keer tragere processor.
- **Telefoon:** staat uit tot je hem op de pc aanzet (knop "Op je telefoon"). Dan luistert poort 18772 op het thuisadres en, als Tailscale draait, op dat adres. Gegevens alleen met de sleutel uit de QR-code; uitzetten maakt de sleutel ongeldig.
- **Sterk niveau in het programma:** minstens 5 draaipunten binnen 0,1 ATR (minimaal 2,5 pips) en z ≥ 2,5 ten opzichte van de omgeving (1,5 ATR). **Orderblock:** H4 of D1, nog niet teruggeraakt, uitbraak minstens 1 ATR.
- **Kansen die het programma toont** (`niveau/kansen.py`, tien paren, halve ATR, resultaat van een trade tegen de beweging in na gewone kosten):

| Soort | 2005–2022 draait | Resultaat | 2023–2026 draait | Resultaat |
|---|---|---|---|---|
| Gewoon niveau | 49,8% | −4,1% van de inzet | 50,8% | −3,1% |
| Sterk niveau | 47,9% | −7,7% | 47,1% | −10,5% |
| Rond getal | 49,0% | −5,7% | 50,0% | −4,8% |
| Vers, sterk orderblock | 50,8% | −2,1% | 55,2% (t 2,4) | +5,8% |

- Het orderblock is alleen beter in 2023–2026 en vooral in de vijf euro-, yen- en pondparen. In de achttien jaar ervoor niet. Geen regel dus.
- **Controles:** de rekenkern geeft op tien paren dezelfde 472.686 bezoeken en 38.437 orderblocks als de onderzoeksmotor (0 afwijkingen, `niveau/ronde100-geheugen.txt`). Doorgroeien met echte koersen van september tot en met 11 december 2026 (`niveau/groei.cjs`):

| Hoe vaak het programma bijwerkt | Zelfde draaipunten | Aantal aankomsten | Zelfde verse orderblocks |
|---|---|---|---|
| Elk uur | 100% | 100% | 207 van 207 |
| Elke dag | 100% | 98–100% | 206 van 207 |
| Elke week | 91–100% | 91–97% | 207 van 207 |
| Eén keer na ruim drie maanden | 56–83% | 70–84% | 194 van 207 |

- **Later te toetsen:** het logboek van het programma (`%LOCALAPPDATA%\ForexGeheugen\logboek.json`) is een echte test vooraf. Vergelijk na circa drie maanden de verse orderblocks met de 55,2% hierboven.

## Ronde 101: 1:3 met Fibonacci, los en samen met het geheugen

Vraag van Cas (22 december 2026): de koers live volgen met het geheugen en dan handelen met ongeveer 1:3 en Fibonacci-regels. Kan dat goed gaan?

### Wat er al bekend was

- Tsinaslanidis, Guijarro en Voukelatos (2022): 160 aandelen, 1968–2019. De prijs draaide op Fibonacci-niveaus even vaak als op willekeurige niveaus, en een handelsregel erop verdiende niet meer.
- Forexop (2016): 9 dollarparen, 2003–2016, 40.243 terugbewegingen. Fibonacci-niveaus vielen niet op tussen de prijzen ernaast.
- Geen van beide test 1:3 samen met vaak bezochte niveaus of orderblocks. Dat doen we hier.

### Vastgelegd vóór de uitkomsten

- **Koersen, dag, ATR, kosten, sterk niveau en vers orderblock:** zoals in ronde 100 en in het programma forex-geheugen.
- **Beweging:** van A naar B. A is de laatste bodem (of top) waarna de prijs minstens 0,5, 1 of 2 ATR draaide. B is de hoogste (laagste) prijs sindsdien, tot en met de vorige balk.
- **Instap:** limietorder met de beweging mee als de prijs 38,2%, 50%, 61,8% of 78,6% is teruggelopen. Eén trade per A.
- **Stop:** *begin* = 0,05 ATR voorbij A. *Krap* = 0,05 ATR voorbij het volgende Fibonacci-niveau (38,2 → 50, 50 → 61,8, 61,8 → 78,6).
- **Doel:** 3 keer de inzet. Raakt één balk stop en doel, dan telt de stop. Na 30 handelsdagen dicht op de koers van dat moment.
- **Filters:** geen; met de trend van 20 dagen mee; instap op een sterk niveau; instap in een vers, sterk orderblock.
- **Zonder Fibonacci:** aankomst op een sterk niveau of vers, sterk orderblock, limiet op het niveau, stop 0,25, 0,5 of 1 ATR erachter, doel 3 keer de inzet.
- **Aantal toetsen:** 3 bewegingen × 7 × 4 filters + 6 = 90.
- **Hoofdregels, vooraf gekozen voor het verslag:**
  - H1: beweging van 1 ATR, instap 61,8%, stop voorbij A, doel 1:3.
  - H2: H1, maar alleen als de instap op een sterk niveau of in een vers orderblock ligt (Fibonacci + geheugen).
  - H3: sterk niveau zonder Fibonacci, stop 0,5 ATR, doel 1:3.
  - H4: vers orderblock zonder Fibonacci, stop 0,5 ATR, doel 1:3.
- **Nodig bij 1:3:** 25% winnaars plus de kosten, dus (1 + kosten als deel van de inzet) / 4.
- **Eis:** gelijk aan ronde 100. Kiezen op EURUSD, USDJPY, EURJPY, GBPUSD, GBPJPY in 2005–2022: t ≥ 3 bij hoge kosten, beide helften positief, x3 positief. Daarna positief in beide controles: dezelfde paren 2023–2026, en de vijf andere paren.
- **Controle A, is 61,8 bijzonder?** Dezelfde regel als H1 voor elke terugloop van 30% tot en met 90%, in stappen van 1%. Fibonacci is alleen bijzonder als 38,2, 50, 61,8 en 78,6 duidelijk boven hun buren uitsteken.
- **Controle B, rekenmethode:** kunstmatige koersen moeten ongeveer 25% winnaars geven.

**Controle vooraf** (`niveau/ronde101-uitkomst.txt`): willekeurige koersen geven 23,7–25,9% winnaars. Een los geschreven narekening van 2.400 trades geeft 1 afwijking (de prijs raakt het niveau precies op de punt).

### Uitkomst: geen van de 90 toetsen haalt de eis

Scripts: `niveau/fibo.cjs`, `niveau/fibo.py`, `niveau/fibo_steekproef.py`. Alle toetsen: `niveau/ronde101-toetsen.txt` (2 van de 90 hadden te weinig trades).

**Hoofdregels, tien paren, hoge kosten.** Winnaars = doel van 3 keer de inzet geraakt. Resultaat = gemiddeld per trade, als deel van de inzet.

| Periode | H1 Fibonacci 61,8%: winnaars / nodig | Resultaat | H2 met geheugen: winnaars / nodig | Resultaat |
|---|---|---|---|---|
| 2005–2022 | 24,9% / 27,2% | −7,3% | 24,2% / 27,0% | −9,1% |
| 2023 | 24,6% / 27,3% | −9,3% | 20,0% / 27,4% | −29,7% |
| 2024 | 23,3% / 27,8% | −16,3% | 14,6% / 27,6% | −38,0% |
| 2025 | 25,2% / 27,6% | −6,7% | 20,0% / 27,1% | −16,9% |
| 2026 | 23,5% / 28,2% | −15,2% | 18,9% / 27,8% | −35,4% |
| 2023–2026 | 24,1% / 27,7% (3.620 trades) | −12,0% | 18,4% / 27,5% (158 trades) | −29,6% |

| Zonder Fibonacci, 1:3 | 2005–2022 | 2023–2026 |
|---|---|---|
| H3 sterk niveau | 23,6% / 27,3%, −14,6% | 23,7% / 27,8%, −16,6% |
| H4 vers orderblock | 25,9% / 27,5%, −6,6% | 25,3% / 28,0%, −10,9% |

- Zwakste jaar H1: 2024. Met echte kosten blijft elke hoofdregel in 2023–2026 negatief (−5,7% tot −25,9%). Bij x3 nog slechter.
- **Is 61,8 bijzonder? Nee.** Verschil met de percentages ernaast, voor kosten: 38% −0,2, 50% −0,1, 62% +0,2, 79% −1,0 punt (t tussen −1,7 en +0,5).
- **Toeval van kleine groepen:** 26 van de 88 toetsen waren positief op de vijf hoofdparen in 2005–2022, maar in de controles nog 6 van 73, 3 van 84 en 0 van 73. De beste groep (kleine beweging met vers orderblock, +28% per trade) wordt −0,9%, −11,3% en −55,9%.
- Meegaan met de trend van 20 dagen maakt het in alle 21 varianten slechter. Een krappe stop maakt de kosten te groot: tot 15% van de inzet per trade, en 29% bij hoge kosten.

### Conclusie ronde 101

1:3 met Fibonacci verdient niet, ook niet samen met sterke niveaus of verse orderblocks. Van elke 100 trades halen er 24 tot 25 het doel, dat is gelijk aan toeval, en er zijn er 27 tot 28 nodig. Of het oog van een handelaar daar 3 tot 4 winnaars per 100 aan toevoegt, is met oude koersen niet te meten. Dat vraagt een oefenperiode zonder geld.

## Ronde 102: weekgrens op 1.3, 1.2 en 1.0 (Claude)

**Vraag van Cas:** helpt een weekgrens, dus na een bepaald weekverlies geen nieuwe orders meer tot maandag?

**Opzet, vastgelegd vóór de uitkomst**

- **Regel A:** het vermogen (gesloten en open) ligt W% of meer onder dat van maandag 00:00 servertijd. Dan geen nieuwe instap meer tot de volgende maandag. Open trades houden hun stop en beheer. W = 2, 3, 4 en 5.
- **Regel B:** zelfde, maar alles wordt dan ook gesloten.
- **Op:** 1.3 (beide fases binnen 90 dagen), 1.2 (binnen 1 jaar) en 1.0 (funded, winst per maand over 1 jaar). 61 starts per jaar.
- **Koersen:** MT5 2023–2026 en als aparte controle OANDA en Binance 2018–2022. Kosten hoog en x3.
- **Overnemen alleen als** in geen enkel jaar meer dan 1 start van de 61 verloren gaat tegenover zonder weekgrens, bij beide kostenniveaus, én er minder rekeningen sneuvelen of de diepste stand (slechtste 10%) minstens 0,5 punt beter wordt. Bij 1.0: hoogstens 0,1 punt winst per maand inleveren.
- Een uitbetaling telt niet als weekverlies.

### Uitkomst ronde 102: de weekgrens wordt niet ingebouwd

Alle cijfers: `info/ronde102-weekgrens.txt`. Invoer voor `o2/p38.cjs`: `wk` (procent), `wkDicht` (regel B), `wkStat` (telling).

**1.3, beide fases binnen 90 dagen, geslaagd van 61, regel A**

| Jaar | Zonder | 2% | 3% | 4% | 5% |
|---|---|---|---|---|---|
| 2023 | 25 | 18 | 19 | 22 | 25 |
| 2024 | 27 | 26 | 25 | 27 | 27 |
| 2025 | 51 | 48 | 51 | 49 | 51 |
| 2026 | 26 | 27 | 26 | 26 | 26 |
| 2023–2026, x3 | 117 | 112 | 116 | 112 | 118 |
| 2018–2022 apart | 54 | 54 | 55 | 55 | 54 |

- **Rekeningen kwijt:** 0 in 2023–2026, met en zonder weekgrens. In 2019 3 van 61 zonder, 2 met 2%, 3 met 3% of meer.
- **Diepste stand (slechtste 10%):** met regel A hoogstens 0,4 punt beter (eis 0,5). Alleen 2% met alles sluiten haalt in 2025 0,6 punt, maar kost daar 7 geslaagde starts.
- **Regel B (ook alles sluiten)** is meestal gelijk aan of slechter dan A.
- **1.2 binnen 1 jaar:** vanaf 3% vrijwel gelijk op 2023–2026. 2% kost bij x3 in 2023 15 starts (46 naar 31), al helpt het op 2018–2022 bij hoge kosten (79 naar 96). Bij 4% stijgt 2020 van 39 naar 53, maar met x3 kosten maar van 15 naar 16, en in geen ander jaar. Eén marktperiode, dus geen bewijs.
- **1.0 funded:** 4% en 5% veranderen niets. 2% en 3% kosten in 2023 en 2025 bij hoge kosten 0,1 tot 0,5 punt per maand.
- **Waarschijnlijke reden:** 1.3 heeft al een rem die het risico verlaagt vanaf 0,5% onder de start, een plafond op het open risico en een dagfilter. Na een slechte week moet hij juist mee kunnen doen aan het herstel.
- **Controle:** de weekgrens greep in één proef 446 keer in, zonder instap daarna in dezelfde week. Zonder weekgrens blijft 1.3 25/27/51/26.

**Toegevoegd na de opzet, alleen verkennend: nieuws.** Het kantoor plaatst van 30 minuten voor tot 15 minuten na groot dollarnieuws geen order en halveert in de 4 uur ervoor het risico. Dat zat niet in de test van 1.3. Zwaarste geval, alsof er elke werkdag zulk nieuws is (servertijd, `nieuws` in `p38.cjs`):

| Jaar | 1.3 zonder nieuwsregel | Elke dag om 15.30 | Elke dag om 15.30, 17.00 en 21.00 |
|---|---|---|---|
| 2023 | 25 | 23 | 26 |
| 2024 | 27 | 26 | 25 |
| 2025 | 51 | 48 | 46 |
| 2026 | 26 | 23 | 25 |
| 2018–2022 apart | 54 | 57 | 38 |

De echte agenda heeft minder nieuwsdagen, dus het echte effect is waarschijnlijk kleiner. De nieuwsregel maakt 1.3 in deze test niet beter; hij beschermt tegen uitschieters en ruime spreads rond nieuws, en die zitten niet in de koersen van deze test.

## Ronde 103: 1.3 binnen 90 dagen, risico per moment, meer snelheden en Londen (Claude)

**Opzet, vastgelegd vóór de uitkomst**

- **A. Risicostuur.** 1.3 haalt 47% van de starts niet, steeds door tijd en nooit door verlies. De vaste rem kijkt niet naar de resterende dagen. Bereken daarom met dynamisch programmeren het beste risico per fase, stand (stap 0,5%), resterende dagen en resultaatlijn (aan of uit). Keuze per instap: 0, 0,1, 0,25, 0,5, 0,75, 1 of 1,25 keer het risico van fase 1, nooit boven 0,90% per trade. Een verloren rekening telt als −L geslaagde start, L = 0,5, 1 of 2.
  - Leren op dagresultaten van 2018–2022, toetsen op 2023–2026. Daarna andersom. Leren en toetsen dus nooit op dezelfde jaren.
- **B. Meer snelheden.** In plaats van bijkopen op één kanaal krijgt elke eenheid een eigen kanaallengte. BTC: 48, 96 en 192 uur. Goud: 24, 48, 96 en 192 uur. Zelfde risico per eenheid, zelfde uitstap. Los en samen.
- **C. Londen-uitbraak** (ronde 97) op gewicht 0,4 naast 1.3. Gewicht 0,8 is al bekend: 28/29/40/29 en 75 van 305 op de oude jaren.
- **D. Samen:** wat in A, B of C beter is, in één pakket.
- **Vijf metingen:** MT5 2023–2026 hoog en x3, OANDA/Binance 2023–2026 hoog, OANDA/Binance 2018–2022 hoog en x3.
- **Overnemen alleen als** het totaal in alle vijf metingen minstens gelijk is aan 1.3, het zwakste jaar op MT5 (hoog) minstens 3 starts beter is, geen jaar op MT5 meer dan 3 starts verliest, en hoogstens 1% van de rekeningen verloren gaat.

**Tussenstand ronde 103 (vastgelegd vóór het vervolg).** De stuurtabel van A is op alle vijf metingen beter binnen 90 dagen. Maar de laagste stand is in de helft van de starts ongeveer 91, vlak boven de verliesgrens, en binnen 1 jaar slagen er minder dan bij 1.3 (179 tegen 197 van 244). "0% verloren" verbergt dus rekeningen die vastzitten op −9%.

- **A2. Ook later slagen telt.** Zelfde berekening, maar wie na 90 dagen nog leeft krijgt a keer de kans om binnen 1 jaar alsnog te slagen (a = 0,5, 0,75 of 0,9). Straf L = 1. Na dag 90 geldt het plan voor de rest van het jaar.
- **Eis A2:** binnen 90 dagen in alle vijf metingen minstens gelijk aan 1.3 en samen op MT5 (hoog) minstens 5 procentpunt beter; binnen 1 jaar niet minder dan 1.3 op MT5 en op de oude jaren; hoogstens 1% verloren op MT5. De laagste stand wordt apart gemeld.

### Uitkomst ronde 103: sneller kan, maar het kost veiligheid

Alle cijfers: `info/ronde103-risicostuur.txt`. Code: `o2/p103.cjs`, opties `leer`, `stuur`, `regel`, `snT`, `snB` en `starts` in `o2/p38.cjs`.

**Stuurtabel voor alleen 90 dagen (L = 2), per testjaar geleerd zonder dat jaar en het jaar erna.** 183 starts per jaar.

| Jaar | 1.3 | Stuurtabel |
|---|---|---|
| 2023 | 75 (41%) | 108 (59%) |
| 2024 | 81 (44%) | 81 (44%) |
| 2025 | 151 (83%) | 163 (89%) |
| 2026 | 78 (43%) | 89 (49%) |
| Samen MT5 hoog | 53% | 60% |
| Samen MT5 x3 | 48% | 58% |
| OANDA/Binance 2023–2026 | 43% | 52% |
| Oud 2018–2022 hoog / x3 | 18% / 14% | 32% / 30% |

- **Echt effect:** tabellen uit 2018–2022, 2018–2020 of 2020–2022 zijn op 2023–2026 ook beter (405 tot 444 van 732, 1.3: 385). Straf 2, 3 en 5 geven hetzelfde. Zonder straf gaat de helft van de rekeningen verloren.
- **Blok-bootstrap** (6.000 paden, dagresultaten 2023–2026): 1.3 38%, tabel uit oude jaren 53%, vuistregel 48–51%.
- **Wat de tabel doet:** ongeveer 0,75 keer risico tot 6% verlies in plaats van al afremmen bij 0,5%; gas terug vanaf 2,5% voor het doel; wachten als de resultaatlijn uit vorm is en er nog veel dagen over zijn.
- **De prijs:** na 90 dagen staat 25% van de rekeningen (182 van 732) onder 92, dus bijna op de verliesgrens. Bij 1.3 is dat 1 rekening. Doorgaan tot 1 jaar: 1.3 haalt 81%, de stuurtabel 70%. Op de oude jaren gaat 2,5% echt verloren (1.3: 1,0%).
- **Vier echte instapdagen per fase:** 433 tegen 372. **Echte kosten** (vuistregel): 435 tegen 405.
- **A2, later slagen telt mee:** a = 0,25 geeft 55% binnen 90 dagen en 73% binnen 1 jaar; a = 0,5 54% en 77%; a = 0,75 53% en 79%. Elke stap veiliger kost de winst binnen 90 dagen.
- **Hogere vloer** (`v` = 2): 55–56% binnen 90 dagen en 2% onder 92, maar bij x3 en op OANDA ongeveer gelijk aan 1.3 en binnen 1 jaar slechter.
- **B. Meer snelheden:** afgewezen (goud 128, BTC 128, samen 116; 1.3: 129).
- **C. Londen op 0,4:** totaal gelijk (129). Samen met de stuurtabel 446–450 bij hoog, maar niet beter bij OANDA en de oude jaren, en 2025 zakt. Niet toegevoegd.
- **Oordeel:** geen vervanger van 1.3. Van de vooraf gestelde eisen haalt de stuurtabel "beter in alle vijf metingen" en "geen jaar slechter", maar niet "hoogstens 1% verloren" op de oude jaren en niet "zwakste jaar 3 starts beter" (2024 blijft 44%). A2 haalt de eis op 1 jaar niet. Wel een eerlijke keuze voor wie snelheid boven veiligheid zet. Niet ingebouwd.
- **85% in elk jaar** blijft buiten bereik: ook met het beste risicoplan blijft het zwakste jaar 44%.

## Ronde 104: opening range breakout (Claude)

**Vraag van Cas:** is opening range breakout (ORB) iets voor 1.3? Dat is: het bereik van de eerste minuten na een beursopening afwachten en meegaan met de uitbraak.

**Al getest en afgevallen:** bereik van 30 minuten bij Londen, COMEX en New York op negen markten (ronde 94), eerste 5-minutenkaars op indexen en olie 2007–2022 (ronde 99), vier vormen op goud bij New York (rondes 149 en 168–171). De Londen-uitbraak uit het Aziatische bereik (ronde 97) was de enige die in oude en nieuwe jaren positief bleef.

**Opzet, vastgelegd vóór de uitkomst**

- **Nieuw:** filters en bevestiging. Alle combinaties van:
  - opening: Tokio, Londen, COMEX, New York (BTC: ook middernacht UTC);
  - bereik: 5, 15, 30 of 60 minuten (BTC vanaf 15);
  - doel: 1,5R, 3R of het einde van de dag;
  - filter: geen, met de dagtrend mee, bovengemiddelde handel in het bereik, smal bereik, of alleen in de richting van de eerste beweging;
  - instap: direct op de rand, of pas na een slot erbuiten.
- **Stop:** andere kant van het bereik. Eén trade per dag, instap binnen 3 uur, dicht aan het einde van de dag.
- **Kiezen op oude koersen:** goud 2007–2022, BTC 2018–2022, US100 2007–2022. Eis bij hoge kosten: t minstens 3, beide helften positief, en positief bij x3.
- **Controle op 2023–2026, één keer:** positief bij hoog en x3, en minstens 3 van de 4 jaren positief bij hoog.
- **Daarna pas** naast 1.3 in de challenge-toets.

### Uitkomst ronde 104: opening range breakout afgewezen

Alle cijfers: `info/ronde104-orb.txt`. Code: `scalp/orb.cjs`. De handel springt op de gebruikte openingsminuten omhoog, dus de tijden kloppen.

| Markt, oude jaren | Varianten | Winst bij echte kosten | Winst bij hoge kosten | Winst bij x3 | Haalt de eis |
|---|---|---|---|---|---|
| Goud 2007–2022 | 480 | 235 | 70 | 12 | 0 |
| BTC 2018–2022 | 270 | 101 | 48 | 19 | 0 |
| US100 2007–2022 | 240 | 66 | 10 | 0 | 0 |

- **Beste op goud:** Londen, bereik 30 minuten, meer handel dan normaal, vasthouden tot het einde van de dag: +0,157R, t 2,65. De eis was 3, en bij 480 pogingen is 2,65 niet bijzonder.
- **Ter informatie op 2023–2026** (niets haalde de eis, dus geen echte controle): die variant +0,058R, t 0,56, bij x3 nul, en 2023 en 2024 negatief. Van de tien beste oude varianten komt er geen boven t 0,6.
- **Online:** een vooraf vastgelegde studie met 225 varianten op futures (2010–2026) vindt na kosten niets (SSRN 7428398). Op goudfutures 2008–2026 verlies over 4.716 trades (thinridge.io). Een nabouw van het bekende QQQ-artikel houdt alleen winst op het fonds zelf en vrijwel niets op futures (tradeassay.com).
- **Oordeel:** niet naast 1.3 getest en niet inbouwen.

## Ronde 105: orderflow sniping met echte koop- en verkoopdruk (Claude)

**Vraag van Cas:** kijk naar orderflow sniping, voor 85% in elk jaar binnen 90 dagen. Sniping = heel precies instappen, met een krappe stop, op het moment dat de agressieve kant vastloopt of omslaat.

**Nieuw:** eerdere proeven hadden alleen dagcijfers (ronde 96), tikvolume (ronde 86, 174) of uurcijfers (ronde 175). Nu alle losse trades en quotes.

| Bron | Wat | Kiezen | Controle |
|---|---|---|---|
| Binance futures BTC en ETH, alle trades | koper of verkoper agressief, per 5 minuten en per prijsstap van 0,02% | 2020–2022 | 2023 – nov 2026 |
| XAU/USD-ticks (Hugging Face `CarlosSilva1/xauusd-ticks`, CC-BY 4.0) | orderflow uit de beste bied- en laatprijs met grootte (Cont, Kukanov, Stoikov 2014) en op-min-neer-ticks | mei 2021 – dec 2022 | 2023 – mei 2026 |
| Binance futures XAUUSDT, alle trades | echte agressieve kant op goud | – | dec 2025 – nov 2026 |
| Goudfutures Shanghai (Hugging Face `dwjoeikr/cn-futures-ticks`) | volume, quotes en open posities per halve seconde, opening 01:00 UTC | 2014–2022 | 2023 – dec 2026 |

**Regels, vast vóór de uitkomst.** Delta = agressief gekocht min verkocht per 5 minuten; z = tegenover de laatste 24 uur. ATR = 48 uur op H1. Instap op de volgende opening, stop 0,1 ATR voorbij het uiterste, doel 2 of 4 keer de inzet, dicht na 4 of 24 uur. Alles ook gespiegeld voor verkoop.

- **A. Sweep:** prijs door de top of bodem van gisteren, de laatste 24 uur of vorige week (hoogstens 1 ATR), en binnen 30 minuten terug. Drie versies: alleen prijs; met omslag van de delta; met eerst agressie de verkeerde kant op (z ≤ −2) en dan de omslag.
- **B. Absorptie:** veel agressie (z ≥ 2,5) maar de prijs beweegt nauwelijks mee. Handel tegen de agressie in.
- **C. Uitputting:** 2 of 3 ATR in een uur met drie keer normaal volume, daarna de eerste omslag. Bij BTC en ETH ook met daling van open posities (gedwongen sluiten).
- **D. Terugval in de trend:** 96-uurstrend zoals in 1.3, minstens 1 ATR terug, dan een duidelijke omslag van de delta (z ≥ 2) met de trend mee.
- **E. Uitbraak met agressie:** slot buiten het 24-uursbereik met z ≥ 2 tegenover zonder.
- **F. Gestapelde onbalans:** drie of meer prijsstappen op rij met drie keer zoveel kopers als verkopers (alleen echte trades).
- **G. Grote spelers:** nettokoop in trades vanaf 1 miljoen dollar, z ≥ 2,5, mee.
- **H. Rekenmodel:** alle orderflow-kenmerken samen voorspellen de komende 1, 4 en 24 uur, per jaar geleerd op eerdere jaren.
- **S. Shanghai:** koopdruk van het eerste uur (01:00–01:55 UTC) voor de goudkoers vanaf 02:00 UTC, los en als filter op het Azië-onderdeel; dagelijkse koopdruk en verandering van open posities (1 en 5 dagen) los en als halvering van de goudtrend.
- **T. Betere instap voor 1.3:** instappen van 1.3 op goud en BTC met de orderflow mee, tegen, of uitgesteld tot de omslag.

- **N. Nasdaq-future (op vraag van Cas, vastgelegd vóór de uitkomst):** echte trades van NQ over meerdere jaren zijn alleen betaald te krijgen. Wel gratis: minuutbalken met echt beursvolume, mei 2016 – okt 2026 (`syncster-data`). Delta geschat uit die minuten op twee manieren: volume keer de richting van de minuut, en het aandeel volgens de grootte van de beweging (Easley, López de Prado en O'Hara, 2012). Eerst meten welke het best lijkt op echte agressie, op één dag met alle orders (24 aug 2026, proefbestand ticksstart); alleen die gebruiken. Regels A t/m E en H, de hele dag en alleen in de New Yorkse sessie (instap 16:30–21:00 servertijd, dicht om 22:55). Kosten van de US100-CFD. Kiezen 2016–2022, controle 2023 – okt 2026.

**Eis los:** hoge kosten, t ≥ 3 op de kiesjaren, beide helften positief, x3 positief, en beter dan dezelfde regel zonder orderflow. Daarna op de controlejaren positief en t ≥ 1,65. **Eis in 1.3:** beter in alle vijf metingen, zwakste jaar minstens 3 starts erbij, hoogstens 1% verloren. Wat de kiesjaren niet haalt, wordt niet alsnog op de controlejaren uitgekozen.

**Verwachting vooraf uit andermans toetsen:** voetafdruk-, delta- en absorptieregels op Nasdaq, S&P, goudfutures, BTC en ETH houden na kosten niets over. Alleen herstel na een gedwongen verkoopgolf lijkt groter dan de kosten.

### Ronde 105: tussenstand op de kiesjaren en vastgelegde vervolgregel (vóór de controlejaren geschreven)

- **Sniping zelf (A t/m G):** BTC 2020–2022 met echte trades 0 van 136 varianten, Nasdaq 2016–2022 0 van 192, goudquotes 0 van 192. Vóór kosten zit er bij BTC vrijwel niets in; op Nasdaq alleen bij de uitbraak (+0,08R), en dat gaat op aan kosten.
- **H, rekenmodel op BTC:** koers alleen voorspelt niets, met alle kenmerken wel (samenhang met de komende 4 uur 0,086 in 2021 en 0,040 in 2022). Uitsplitsing: dat komt vrijwel volledig van **één** kenmerk, de long/short-verhouding van gewone Binance-accounts, niet van de orderflow.
- **Klok nagemeten:** de stempel is het einde van de 5 minuten; de koop/verkoop-verhouding uit dezelfde bestanden is gelijk aan die uit mijn losse trades (1,00). Geen vooruitkijken.
- **Richting:** tegen de massa in, in alle vijf halfjaren van 2020-2 t/m 2022-2 en bij alle vensters van 3 uur tot een week.
- **Handelsregel L (`flow/massa.cjs`), 24 varianten op 2020–2022:** alle 24 positief bij hoog en x3, 22 met t ≥ 3 en beide helften positief.

**Vastgelegd als enige regel L:** z = afwijking van het 72-uursgemiddelde, gedeeld door de spreiding over 30 dagen. Koop bij z ≤ −1,5, verkoop bij z ≥ 1,5, stop 3 ATR (48 uur, H1), dicht als z door 0 gaat of na 24 uur, één positie tegelijk. Op de kiesjaren +0,334R bij hoge kosten, t 5,2.

**Controle, eisen vooraf:** (1) BTC 2023 – dec 2026 positief bij hoog en x3, t ≥ 1,65, en geen enkel jaar onder −0,05R; (2) nog steeds goed als het signaal 5, 15, 30 of 60 minuten te laat komt; (3) dezelfde regel zonder aanpassing op ETH en de tien munten van ronde 95 (XRP, LTC, ADA, DOGE, DOT, SOL, AVAX, LINK, BNB, BCH): minstens 8 van de 11 positief vóór kosten; (4) pas dan in 1.3, met de vaste eisen (alle vijf metingen, zwakste jaar minstens +3, hoogstens 1% verloren).

**Uitkomst controle L, eis 1 en 2 (vóór de meting in 1.3 geschreven):** BTC 2023 – nov 2026 bij hoge kosten +0,101R, t 1,68, x3 +0,079R, per jaar +0,132 / +0,210 / **−0,080** / +0,154. Eén jaar zakt onder de grens van −0,05R, dus **eis 1 is net niet gehaald**. Met 5 tot 60 minuten vertraging blijft het positief (+0,086 tot +0,097R, t 1,5 tot 1,7). ETH: 2022 +0,336R (t 2,8), 2023–2026 +0,115R (t 2,1), elk jaar positief; met de spread van de eigen broker blijft daar +0,042R van over en bij x3 niets. De meting in 1.3 telt daarom **alleen als informatie**, niet als kandidaat, tenzij de tien andere munten iets anders laten zien.

**T, goud:** de hint van 2021–2022 (instappen met veel quoteflow in de 4 uur ervoor zijn beter) keert in 2023 – mei 2026 om (weinig +0,68R, veel +0,18R). Vervalt.

**T, BTC-trend, vastgelegd vóór de meting in 1.3 en vóór 2018–2019:** instappen van 1.3 op BTC in vijf groepen naar netto koopdruk (agressieve koop min verkoop) in de 4 uur ervoor, grenzen uit 2020–2022:

| Koopdruk 4 uur ervoor | 1 (laag) | 2 | 3 | 4 | 5 (hoog) |
|---|---|---|---|---|---|
| 2020–2022, hoge kosten | +0,02R | −0,23R | +0,43R | +0,14R | +0,73R |
| 2023–2026, zelfde grenzen | +0,06R | −0,10R | +0,82R | +0,61R | +0,56R |

- Met alleen de koersbeweging in die 4 uur is er geen vast patroon (−0,13/+0,39/+0,16/+0,01/+0,67R en −0,04/+0,68/+0,81/+0,23/+0,37R). Hier voegt orderflow dus wél iets toe. Ik zag de controlejaren al vóór deze regel, dus die tellen niet als schone toets.
- **Regel K:** een BTC-trendinstap (ook bijkopen) alleen als z over 4 uur ≥ 0,9 is (som van de delta gedeeld door de spreiding van de 24 uur ervoor × wortel van het aantal balken).
- **Schone toets:** 2018–2019 met de koop/verkoop-cijfers van Binance spot (nog niet bekeken). Eis: instappen onder de grens slechter dan erboven.
- **In 1.3:** vaste eisen (alle vijf metingen beter, zwakste jaar minstens +3 van 61, hoogstens 1% verloren). Buren 0,5 en 1,3, en 8 en 24 uur, moeten dezelfde kant op wijzen.
- **Uitkomst schone toets K op 2018–2019 (spot):** onder de grens +0,365R (49 instappen), erboven +0,655R (190). Juiste kant, in beide jaren, maar veel te weinig instappen om iets te bewijzen (t 0,6). Met spotcijfers verdwijnt het verschil bovendien in 2023–2026 (−0,14R); met futurescijfers is het +0,52R (t 2,7) in 2020–2022 en +0,69R (t 2,5) in 2023–2026.
- **Tweede schone toets, vastgelegd vóór het kijken:** dezelfde trendregel en dezelfde grens (4 uur, 0,9) op ETH en de tien munten van ronde 95 met hun eigen futurescijfers, 2020–2022 en 2023–2026 apart. Eis: boven min onder positief bij minstens 8 van de 11 munten over de hele tijd, en gemiddeld positief in beide perioden.

**Uitkomst L op de andere munten:** vóór kosten positief bij 9 van de 11 (eis 8), dus het effect is echt. Maar klein: gemiddeld +0,06R vóór kosten en +0,01R na hoge kosten in 2023–2026. Alleen BTC, ETH en SOL houden iets over.
**Uitkomst K op de andere munten:** boven min onder positief bij 6 van de 11 (eis 8), gemiddeld +0,08R in 2020–2022 en +0,01R in 2023–2026. **Niet gehaald.** Wat bij BTC te zien is, is dus waarschijnlijk toeval of iets van BTC alleen.

**Twee laatste delen, vastgelegd vóór het kijken**

- **M. Drukte-index BTC:** drie maten voor "te veel handelaren met hefboom aan één kant" samen, elk als z over 30 dagen en even zwaar: long/short-verhouding (afwijking van 72 uur), premie van de future op spot (gemiddelde 1 uur) en koopdruk op futures min spot (4 uur). Kiesjaren sept 2020 – 2022 (daar is de richting tegen de massa al gezien), controle 2023–2026. Handelsregel gelijk aan L. Alleen verder als hij op de kiesjaren beter is dan L alleen (t 5,2).
- **O. Het orderboek zelf, BTC:** openbaar vanaf 2023. Verschil tussen klaarstaande koop- en verkooporders binnen 1, 2 en 5% van de koers, gemiddeld over 5 minuten, 1 en 4 uur, als z over 30 dagen. Kiezen op 2023–2024, controleren op 2025 – nov 2026. Eis: t ≥ 3 bij hoge kosten op de kiesjaren en beide jaren positief, daarna controle met t ≥ 1,65 en beide jaren positief.


**S als filter, vastgelegd vóór de controlejaren:** op 2014–2022 (hoge kosten, 1.893 instappen) verdient het Azië-onderdeel alleen iets als de koopdruk in Shanghai (01:00–01:55 UTC) sterk dezelfde kant op wijst: laagste derde −0,08R, midden −0,12R, hoogste derde +0,09R (rang-t 3,0). Regel **SA**: Azië-instap tussen 02:00 en 08:00 UTC alleen bij z × richting boven de grens van dat hoogste derde; zonder Shanghai-dag gewoon door. Ook half risico in plaats van overslaan. Goudtrend met dagdruk of open posities: geen verband (rang-t 0,1 tot 1,7).
**Uitkomst SA:** draait om op 2023–2026 (hoogste derde +0,11R, laagste +0,20R, midden +0,29R). Vervalt. Bijvangst: op Chinese feestdagen (Shanghai dicht, ongeveer 18 werkdagen per jaar) verliest het Azië-onderdeel, −0,33R in 2014–2022 (118 instappen) en −0,12R in 2023–2026 (57). Achteraf gevonden; regel **SD** = die dagen geen Azië-instap.

### Uitkomst ronde 105: orderflow sniping brengt 85% niet dichterbij

Alle cijfers en de herkomst van de bestanden: `info/ronde105-orderflow.txt`. Code: map `flow/`, opties `massa` en `meta` in `o2/p38.cjs`.

| Deel | Kiesjaren | Getoetst | Haalt de eis |
|---|---|---|---|
| A–G op BTC, alle echte trades | 2020–2022 | 136 | 0 |
| A–G op ETH, alle echte trades | 2020–2022 | 136 | 0 |
| A–E op Nasdaq-future, geschatte delta | 2016–2022 | 192 | 0 |
| A–E op goud, orderflow uit quotes (twee manieren) | mei 2021 – 2022 | 192 | 0 |
| Ter informatie: goud, echte trades op Binance | dec 2025 – nov 2026 | 128 | 0 |
| Ter informatie: Nasdaq (QQQ), echte trades op Binance | apr – nov 2026 | 256 | 0 |
| O. Orderboek BTC | 2023–2024 | 216 | 0 |
| S. Goudfutures Shanghai, los en als filter | 2014–2022 | 29 | 0 |
| L. Tegen de massa, BTC | sept 2020 – 2022 | 24 | wel, maar controle net niet (2025 −0,08R) |
| K. Koopdruk vóór BTC-instap | 2020–2022 | 1 regel | wel op BTC, niet op 11 andere munten |

- **Nasdaq (vraag van Cas):** futures zijn de juiste plek, want alleen daar is de orderflow echt. Maar de beste regel (uitbraak met agressie) houdt op de Nasdaq +0,08R over vóór kosten en +0,02R erna (1.685 trades, 2016–2022). Met acht maanden echte Nasdaq-trades op Binance haalt ook niets de eis, en het Nasdaq-orderboek daar voorspelt niets.
- **Orderboek BTC:** voorspelt de komende 1 tot 4 uur echt (rangcorrelatie 0,08 en 0,07, in alle vier de halfjaren; klok nagemeten). Twee derde daarvan is gewoon terugveren van de koers. Na hoge kosten komt geen van de 216 varianten boven t 1,5. Goud (Binance, 1 jaar): zwak verband met de komende 4 uur (0,05), sterke standen leveren niets op.
- **M. Drukte-index:** op de kiesjaren t 4,6, onder de vooraf genoemde 5,2 (op precies dezelfde koersen haalt L 4,2 tot 4,5). Ter informatie op 2023–2026: +0,02R, t 1,1. **Het massa-effect is na 2022 grotendeels verdwenen:** samenhang met de komende 4 uur van −0,05 naar 0,00.

**In 1.3, geslaagde starts binnen 90 dagen (183 per jaar):**

| Variant | 2023 | 2024 | 2025 | 2026 | MT5 x3 | OANDA hoog | Oud hoog | Oud x3 |
|---|---|---|---|---|---|---|---|---|
| **1.3** | 75 | 81 | 151 | 78 | 352 | 317 | 163 | 132 |
| L op BTC, gewicht 0,5 | 84 | 80 | 156 | 83 | 358 | 321 | 149 | 119 |
| L op BTC en ETH, 0,5 | 54 | 81 | 141 | 70 | 271 | 312 | 149 | 118 |
| K, grens 0,5 | 90 | 80 | 151 | 74 | 359 | 324 | 206 | 147 |
| K, grens 0,9 | 88 | 77 | 144 | 76 | 344 | 307 | 197 | 122 |
| K 0,5 met L 0,3 | 78 | 83 | 149 | 75 | 358 | 337 | 213 | 145 |
| SD, geen Azië op Chinese feestdagen | 81 | 84 | 159 | 83 | 328 | 347 | 181 | 131 |

- **Geen enkele variant haalt de eis.** Het zwakste jaar gaat hoogstens van 41% naar 44% (nodig: 85%). L en SD zakken op de oude jaren of bij x3. K met grens 0,5 is in alle vijf totalen iets beter, maar het zwakste jaar wordt 74 in plaats van 75, en op andere munten werkt de regel niet.
- **Ruis:** SD slaat maar zo'n 14 instappen per jaar over en verschuift het totaal toch tussen −24 en +30 starts. Verschillen kleiner dan ongeveer 30 op 732 zeggen dus niets.
- **Hoe lang duurt 85% dan wel?** 1.3 met hoge kosten, 61 starts: binnen 90 / 180 / 270 / 365 dagen in 2023 25/30/41/56, 2024 27/45/50/51, 2025 51/61/61/61. Tactiek 1.2 haalt binnen 1 jaar 56/61/61 (zie `OVERDRACHT.md`).
- **Volglijst:** SD (logisch, vooraf bekend, maar te klein) en K op BTC.
- **Grens van deze ronde:** echte trades van de CME (goud en Nasdaq) zijn alleen betaald te krijgen; ik had er één proefdag van. Limietorders in de wachtrij zijn niet na te bootsen, en bij FTMO handel je een CFD en niet het boek zelf.
- **Los bevestigd door de andere sessie** (ronde 177, werkbranch, `Team-van-Wijk/onderzoek`): het volledige NQ-boek van 24 augustus 2026 nagebouwd en negen snipingregels getoetst met 10, 100 en 500 ms vertraging. Alle negen verliezen, ook zonder commissie. Eén dag, dus geen bewijs op zichzelf.

## Ronde 106: live handelen zoals de test, en meerdere challenges naast elkaar (Claude)

**Vraag van Cas:** "Verbeter alles." Drie sporen: (A) meten hoe het kantoor live afwijkt van de test en dat herstellen, (B) 2 tot 4 challenges tegelijk met elk een ander deel van 1.3, (C) indexen en valuta als eigen rekening.

**Werkwijze A.** Elke afwijking is apart nagebootst in de motor (`o2/praktijk.cjs`, optie `prak` in `o2/p38.cjs`). Het leerfilter komt rechtstreeks uit de kantoorpagina. Instellingen, omgeving en alle cijfers: `info/ronde106-praktijk.txt`.

**1.3 binnen 90 dagen, 183 starts per jaar, hoge kosten**

| Wat het kantoor anders deed | 2023 | 2024 | 2025 | 2026 | Samen | 2018–2022 |
|---|---|---|---|---|---|---|
| **De test zelf** | 75 | 81 | 151 | 78 | **53%** | 18% |
| Leren van trades grijpt in | 57 | 62 | 112 | 59 | 40% | 12% |
| Azië-instap van precies 02:00 UTC gemist (1 op de 5 dagen) | 49 | 84 | 133 | 81 | 47% | 19% |
| Eerste uur goud na dagpauze en weekend gemist | 52 | 80 | 150 | 75 | 49% | 18% |
| Half risico in de 4 uur voor dollarnieuws | 73 | 77 | 138 | 75 | 50% | 19% |
| Plafond maal remfactor in de challenge | 57 | 76 | 145 | 77 | 48% | 17% |
| Lots naar beneden afgerond, rekening 10.000 | 61 | 76 | 96 | 55 | 39% | 16% |
| Elke nacht uit / elk weekend uit / 1 week per vier uit | 40 / 64 / 26 | 52 / 82 / 70 | 96 / 125 / 108 | 67 / 77 / 20 | 35 / 48 / 31% | |
| **Kantoor V27.45 compleet, 10.000** | 6 | 52 | 51 | 42 | **21%** | 8% |
| **Kantoor V27.45 compleet, 100.000** | 8 | 50 | 63 | 53 | **24%** | 9% |
| **V27.46 compleet, 10.000** | 66–77 | 73–77 | 143–151 | 67–70 | **48–51%** | 17% |
| **V27.46 compleet, 100.000** | 67–76 | 74–80 | 144–154 | 75–80 | **49–53%** | 16–19% |

- De twee getallen bij V27.46 zijn "kijkt elke 5 minuten" en "kijkt meteen". Het kantoor kijkt nu elke minuut en zit daartussen.
- Zonder gevolg: geen order rond het nieuwsbericht zelf (53%), dagstop van 3% (53%), risico over vermogen (53%), de spreadgrens van de EA (52%). De lotgrens van de EA (MaxLots 1) knelt vanaf 100.000: 2023 van 76 naar 70, 2021 van 37 naar 7. Advies: 5.
- **Funded 1.0**, bruto per maand over 1 jaar op 10.000: test 2,99 / 3,05 / 5,90 / 0,24%, V27.45 0,80 / 0,34 / 0,90 / −0,29%, V27.46 1,3–2,6 / 1,8–3,3 / 5,1–5,6 / 0,5%. Het leerfilter helpt 1.0 alleen in 2018. Het kleinste lot al vanaf een kwart nemen gaf meer winst, maar in 2021 ging dan 33% van de rekeningen verloren. Daarom daar vanaf de helft.
- **Gebouwd in V27.46** (`../kantoor/`, EA 2.23 ongewijzigd): al het bovenstaande, plus een doorlopende sessie met levensteken en een venster tegelijk, een laatste goede nieuwsagenda, meting van stilstand en meer controles. Tests: `checks/sessie-e2e.cjs` (zeven delen), de bestaande ketentests en de pariteit 76/76.

**B. Kans dat minstens één rekening binnen 90 dagen beide fases haalt** (elke rekening 0,90% per trade en het risicoplan van ronde 103)

| Rekeningen | 2023 | 2024 | 2025 | 2026 | MT5 x3 | OANDA hoog | 2018–2022 |
|---|---|---|---|---|---|---|---|
| 1: tactiek 1.3 | 41% | 44% | 83% | 43% | 31/42/79/41 | 27/39/72/35 | 4/33/27/20/5 |
| 2: goud-trend, en Azië + BTC | 59% | 56% | 89% | 52% | 57/55/89/51 | 50/56/78/52 | 32/54/71/43/14 |
| 2: goud, en goud-trend + BTC | 57% | 53% | 91% | 53% | 44/48/84/53 | 58/51/84/51 | 19/56/68/37/1 |
| 3: goud, goud-trend + BTC, en Azië + BTC | 66% | 54% | 95% | 56% | 54/49/93/55 | 65/51/86/54 | 38/60/83/45/15 |
| 4: het beste viertal achteraf | 63% | 64% | 97% | 86% | | | |

- **Geen enkel stel haalt 85% in elk jaar**, ook niet met vier rekeningen en achteraf kiezen. Twee rekeningen brengen het zwakste jaar van 41% naar 52–53%, en alle vier de metingen gaan omhoog.
- **Maar alleen samen met het risicoplan van ronde 103** (sneller, meer risico; Cas koos daar niet voor). Zonder dat plan blijft het zwakste jaar bij twee rekeningen 39–40% en bij drie 45%. Eén rekening mét plan: 56/43/89/37, zwakste jaar 37%.
- Het kost ook twee of drie keer inschrijfgeld, en per rekening slaagt het minder vaak (46–55%). Vier keer dezelfde tactiek helpt niet: die slagen en falen samen.
- FTMO staat meerdere rekeningen toe tot samen 400.000 dollar per handelaar en per strategie. Tegengestelde posities tussen rekeningen mogen niet. Het kantoor stuurt nu één MT5-rekening aan. Niet gebouwd.

**C. Afgewezen.** Indexen (US100 en US500, 96-uurs uitbraak) leken in 2026 goed (70 van 183), maar halen op 2018–2022 maar 20/2/6/11/2. Valuta: 0/25/35/29/47, en met het risicoplan 11% kwijt. Startmaand of seizoen kiezen: geen vast verschil.

**Grenzen.** De nieuwslijst is echt tot april 2025. Het leergeheugen begint in de proef elke fase leeg. Verschillen van een paar starts zijn toeval. De echte toets blijft de demo.
