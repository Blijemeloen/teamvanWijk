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
