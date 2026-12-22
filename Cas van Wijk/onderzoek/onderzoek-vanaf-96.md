# Onderzoekslog Team van Wijk, vervolg vanaf ronde 96

Eerdere rondes: `Team-van-Wijk-onderzoek.md` (1–32) en `onderzoek-vanaf-33.md` (33–95).

## Ronde 96 — Informatie die handelaren gebruiken: posities, geldstromen, wereldrisico (Claude)

**Opzet vooraf**

- Vraag van de gebruiker: welke informatie online kunnen wij ook gebruiken? 1.3 gaat naar de demo (vanaf 22 december 2026).
- **BTC, openbare Binance-data** (bekend tot 21:00 UTC de dag ervoor): financieringsrente 3 dagen, open posities 5 dagen, long/short van toptraders, long/short van de massa, verschil tussen die twee, koopdruk 1 en 5 dagen (aandeel marktkopers), premie future op spot.
- **Goud:** goudvoorraad van het GLD-fonds 5 en 20 dagen, GLD-volume, GLD-premie (alle met 2 dagen vertraging), wereldrisico-index GPR 7 dagen en dreiging min daden (alleen de stand van de laatste maandag), beleidsonzekerheid EPU 7 dagen, 2-jaarsrente en rentecurve 20 dagen (2 dagen vertraging).
- **Eén vaste vorm:** stand hoog of laag tegenover de mediaan van de eigen laatste 60 dagen. Geen afstelling per bron.
- **Toets:** rendement over 1 en 5 dagen, hoog min laag. Richting gekozen op 2023–2024, gecontroleerd op 2025–2026. Toeval: alle reeksen 2.000 keer verschoven, sterkste t van alle proeven samen.
- **In 1.3:** goud- of BTC-trend × 0,5 bij een ongunstige stand (richting uit 2023–2024). Slagen: 90 dagen in elk jaar minstens gelijk aan 1.3 bij high en x3 en in minstens twee jaren meer dan 5 starts beter.
- **Los:** weekendkoers van goud-token PAXG tegen de maandagopening, en de goudtrendregel uit arXiv 2511.08571 (opgegeven Sharpe 2,88) op onze koersen.
- Niet gebruikt: kredietopslag (gratis reeks begint pas eind 2023), AI-GPR (te laat gepubliceerd), COT (CFTC weigert).

**Uitkomst ronde 96: geen bron verbetert 1.3 in elk jaar**

- **Voorspelt het iets?** 34 proeven (17 bronnen, 1 en 5 dagen). Sterkste t 2,66; bij verschoven reeksen is de 95%-grens 3,12 (p 0,17). 20 van 34 houden dezelfde richting in 2025–2026; toeval geeft 17. Zie `info/ronde96-toets.txt`.
- **Volglijst, niet inbouwen:** rentecurve steiler over 20 dagen is gunstig voor goud (+24/0/+28/+28 bp per dag, gevonden in 2026-data); toptraders meer long dan de massa is gunstig voor BTC (+27/+34/−17/+53 bp). Stijgende open posities zijn ongunstig voor BTC, vooral in 2024.
- **In 1.3, 90 dagen, high** (`o2/p38-ronde96-invoer.txt`, `info/ronde96-uitslag.txt`; basis 25/27/51/26):

| Bron | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| Rentecurve op goud-trend | 31 | 27 | 50 | 23 |
| 2-jaarsrente op goud-trend | 32 | 27 | 45 | 23 |
| GLD-voorraad 5 dagen op goud-trend | 29 | 26 | 49 | 26 |
| Toptraders min massa op BTC-trend | 20 | 27 | 50 | 27 |
| Koopdruk 5 dagen op BTC-trend | 27 | 26 | 51 | 25 |
| Overige 12 bronnen, zwakste jaar | | | | 19 tot 26 |
| Eigen koopsignaal goud (curve) 0,5 (achteraf toegevoegd) | 16 | 27 | 49 | 28 |
| Eigen koopsignaal BTC (toptraders) 0,5 (achteraf toegevoegd) | 25 | 28 | 43 | 26 |

- Geen variant voldoet bij high, dus x3 is niet gedraaid. De winst in 2023 komt niet terug in 2025 en 2026.
- **Weekendkoers PAXG:** hangt samen met het gat op maandag (corr 0,46), maar zegt niets over het verloop erna (0,09). Het gat zelf is niet te handelen omdat goud dan dicht is.
- **arXiv 2511.08571 (opgegeven Sharpe 2,88):** nagebouwd zonder de Kelly-stap. Op onze koersen vanaf 2023 1,1 tot 1,3 en rond 0 in 2023; goud gewoon vasthouden gaf 0,95. Niet bevestigd (`info/arxiv.py`).

**Wat is normaal op de demo met 1.3?** Terugrekening fase 1, hoge kosten, 61 starts per jaar (optie `na`, `info/ronde96-demo-verwachting.txt`). 100 = startsaldo, 110 = doel gehaald.

| Startjaar | Na 30 dagen: slechtste 10% / midden | Onder start na 30 dagen | Na 60 dagen: slechtste 10% / midden | Onder start na 60 dagen |
|---|---|---|---|---|
| 2023 | 95,2 / 98,6 | 56% | 94,3 / 110 | 48% |
| 2024 | 95,4 / 99,1 | 54% | 95,0 / 110 | 41% |
| 2025 | 95,7 / 110 | 30% | 99,1 / 110 | 13% |
| 2026 | 94,9 / 98,2 | 59% | 93,6 / 97,0 | 59% |

- **Dag voor dag (kantoor V27.45, demo-meter):** `p38.cjs` met `"lijn":[3,6,…,90]` en `"doel":10` of `5` geeft alle 244 starts per dag. De samenvatting staat in `../kantoor/Programma/meterlijn.json` (dag, laagste 2%, laagste 10%, midden, hoogste 10%, % onder start, weinig en midden aantal instappen). 14% van de starts zakt ergens in 90 dagen onder de 2%-lijn. Ketentest: `checks/hulp-e2e.cjs`.
- Circa 35 tot 40 instappen per 30 dagen. Onder 94 na 30 dagen is ongewoon slecht en reden om kosten en uitvoering na te kijken.

## Ronde 97 — Oudere jaren als onafhankelijke controle (Claude)

**Toestemming:** de gebruiker heeft op 22 december 2026 gezegd dat koersen van vóór 2023 gebruikt mogen worden als extra controle en als informatiebron. De doelen blijven gelden voor 2023 en later; oudere jaren staan altijd apart in de tabel.

**Opzet vooraf**

- **Koersen:** goud 1 minuut vanaf maart 2006 (OANDA, `bunqi/OANDA_XAUUSD_Gold`), BTC 15 minuten vanaf augustus 2017 (Binance). Omgezet naar servertijd met `oud/omzetten.py`. Niet in de repo (circa 300 MB).
- **Kosten:** die van nu, als deel van de prijs: goud spread 0,4 bp, BTC 3 bp, daarna high (×1,6) en x3. Vroeger waren spreads ruimer. De vraag is of de regel werkt, niet wat iemand toen verdiende.
- **A. Bronvergelijking:** 1.3 op deze koersen over 2023–2026 tegen de MT5-uitkomst 25/27/51/26. Verschil hoogstens 5 per jaar, anders is de bron ongeschikt.
- **B. 1.2 en 1.3 ongewijzigd** op 2018–2022 (goud en BTC) en 2007–2022 (alleen goud), 90 dagen en 1 jaar.
- **C. Volglijst op 2007–2022:** goudtrend M15, Aziatische uren, Londen-uitbraak, rentecurve. Bevestigd alleen bij winst na hoge kosten, t minstens 2 en winst in minstens 60% van de jaren.
- **D. Raster van ronde 94 voor goud opnieuw kiezen op 2007–2022** en daarna pas beoordelen op 2023–2026.
- Alleen wat C of D doorstaat, gaat bij 1.3.

**Tussenstand en vervolgopzet (vóór de volgende proeven vastgelegd)**

- Bronvergelijking A gaf 17/25/44/22 tegen 25/27/51/26. Buiten de grens van 5. Oorzaak: het Azië-onderdeel (Sharpe 1,14 op MT5, 0,56 op OANDA). Goudtrend (1,52 en 1,48) en BTC-trend (1,08 en 1,05) zijn vrijwel gelijk.
- **E.** Goudtrend met dagfilter EMA 50/100/200 op 2007–2022, daarna 2023–2026.
- **F.** Londen-uitbraak (bereik 03–08 uur, uitbraak na 08 uur, stop andere kant van het bereik, break-even bij 1,5R, sluiten 21 uur, bereik 0,3–1,6% van de prijs) als los onderdeel `L` in de motor, in plaats van of naast Azië.
- **G.** Klein raster van gewichten: Azië 0/0,8, Londen 0/0,8, BTC 0,5/0,9, goudtrend 0,35/0,7. Kiezen op 2018–2022 (OANDA, 1 jaar en 90 dagen), beoordelen op 2023–2026 (MT5). Slagen: beter dan 1.2/1.3 op de oude jaren en niet slechter dan 3 starts in een nieuw jaar.

**Uitkomst ronde 97: 1.2 en 1.3 zijn te veel op 2023–2026 afgestemd**

**B. Ongewijzigde tactieken op oude jaren** (goud en BTC, high, van 61 starts)

| Jaar | 1.3 binnen 90 dagen | 1.2 binnen 1 jaar |
|---|---|---|
| 2018 | 1 | 0 |
| 2019 | 20 | 34 |
| 2020 | 17 | 39 |
| 2021 | 13 | 6 |
| 2022 | 3 | 0 |
| Samen | 54/305 (18%) | 79/305 (26%) |

- Bij x3: 1.3 14%, 1.2 18%. Verloren accounts: 1.3 1,0%, 1.2 0%. De missers zijn tijd op; de rem doet wat hij moet doen.
- Op OANDA-koersen over 2023–2026 haalt 1.2 binnen 1 jaar 27/55/61/15 (MT5: 56/61/61/61). De uitkomst hangt dus ook van de koersbron af.

**Per onderdeel, Sharpe na hoge kosten** (`oud/delen.cjs`)

| Onderdeel | 2007–2014 | 2015–2022 | 2023–2026 OANDA | 2023–2026 MT5 |
|---|---|---|---|---|
| T goudtrend | 0,36 | 0,04 | 1,48 | 1,52 |
| A Azië | −0,22 | −0,33 | 0,56 | 1,14 |
| B BTC-trend | – | 1,06 (vanaf 2018) | 1,05 | 1,08 |
| L Londen-uitbraak | 0,55 | 0,33 | 0,97 | 1,16 |

- **Azië is geen bewezen voordeel.** De keuze mee of tegen verschilt per bron: in 2023 op 149 van de 238 dagen gelijk.
- **Goudtrend** is vooral meeliften op een stijgende goudprijs. Een dagfilter (EMA 50/100/200) of beide kanten verandert dat niet (oud 0,10–0,35).
- **BTC-trend** is het enige onderdeel dat in beide periodes hetzelfde presteert. Zwak in 2021, 2022 en 2026.

**C. Volglijst op 2007–2022:** goudtrend M15 +0,062R, t 1,4, 9 van 16 jaren; Aziatische uren 0,000R; rentecurve −3,8 bp per dag, 4 van 16 jaren. Alle drie afgewezen. De rentecurve had op 2023–2026 t 2,8: vier jaren zijn te weinig om op te kiezen.

**D. Raster goud op 2007–2022:** 190 varianten, 31 met winst, geen met t boven 2. Beste per soort daarna op 2023–2026: alleen Donchian-M15 en de Londen-uitbraak blijven duidelijk positief.

**F. Londen-uitbraak (`o2/p101.cjs`):** +0,054R, t 1,9, 13 van 16 oude jaren; nieuw +0,074R, t 1,5, 4 van 4 jaren. Alle 12 varianten met een bereik tot 08 uur zijn in beide periodes positief. Net onder de vooraf gestelde t van 2. Bij x3 over 2015–2022 blijft er niets over (Sharpe 0,02): kosten zijn het zwakke punt.

**G. Gewichten** (`oud/ronde97-gewichten.txt`)

| Mix | Oud 2018–2022 | Nieuw 2023–2026 |
|---|---|---|
| 1.3, 90 dagen | 54/305 | 25/27/51/26 |
| 1.3 + Londen 0,8, 90 dagen | 75/305 | 28/29/40/29 |
| 1.2, 1 jaar | 79/305 | 56/61/61/61 |
| 1.2 + Londen 0,8 + BTC 0,9, 1 jaar | 148/305 | 58/56/61/60 |
| Londen 0,8 + BTC 0,9 + goudtrend 0,35, zonder Azië, 1 jaar (beste oud) | 177/305 | 55/61/44/0 |

- De mix van 1.2 is de slechtste van de 16 in de oude jaren en de beste in de nieuwe. Dat is het patroon van overoptimalisatie.
- Geen mix voldoet aan de vooraf gestelde eis (hoogstens 3 starts minder per nieuw jaar). 1.2 + Londen + BTC 0,9 komt het dichtst bij: 2024 −5. Bij x3 op MT5 56/45/58/24 tegen 46/57/61/20; op OANDA 2023–2026 36/55/56/19 tegen 27/55/61/15.
- **Oordeel:** nog niet inbouwen als vervanger. Wel de beste kandidaat (werknaam 1.4). Vanaf nu telt een verbetering alleen als hij op oude én nieuwe jaren en op beide koersbronnen beter is.
- **Beperking:** kosten van nu op oude koersen; Binance-BTC is geen FTMO-prijs; de Londen-regel is in 2026 gepubliceerd, dus de maker kan oude jaren hebben gebruikt.

**H. Winst per maand als funded account** (vraag van de gebruiker; optie `maand` in p38, `oud/ronde97-maandwinst.txt`)

Bruto, in % van het startsaldo, gemiddelde van 61 starts, 12 maanden handelen (starts 2026: tot 1 december), elke 14 dagen uitbetalen boven een buffer van 3%, high.

| Startjaar | 1.0 funded (0,60%) | 1.2 | 1.3 | Kandidaat 1.4 |
|---|---|---|---|---|
| 2018 | −0,03 | −0,08 | −0,06 | 0,67 |
| 2019 | 1,13 | 1,25 | 0,77 | 1,48 |
| 2020 | 1,21 | 1,46 | 1,68 | 1,09 |
| 2021 | −0,37 | −0,17 | −0,14 | −0,12 |
| 2022 | −0,28 | −0,39 | −0,47 | 0,04 |
| 2023 | 2,48 | 2,35 | 2,19 | 2,89 |
| 2024 | 3,14 | 2,52 | 1,47 | 2,81 |
| 2025 | 5,89 | 5,92 | 4,13 | 4,78 |
| 2026 | 0,38 | 1,16 | 0,70 | 1,60 |
| Gemiddeld 2018–2022 | 0,33 | 0,41 | 0,36 | 0,63 |
| Gemiddeld 2023–2026 | 2,97 | 2,99 | 2,12 | 3,02 |

- Kandidaat 1.4 bij x3: 0,19 (oud) en 2,29 (nieuw).
- **Account kwijt:** 1.3 in 18/66/41/0% van de starts 2023–2026 (vooral 7 mei 2025, dagverlies). 1.3 is dus alleen voor de challenge. Kandidaat 1.4 in 21% van de starts 2023 (12 april 2023, dagverlies). Met BTC-gewicht 0,5 in plaats van 0,9 is dat 0% in 2023–2026, met 2,83/2,24/4,88/3,02 per maand; oude jaren nog niet gerekend. 1.0 en 1.2 bij high: 0% vanaf 2023, 2% in 2019.
- De eerdere 3,6–3,9% per maand voor 1.0 gold alleen voor 2023–2026.

## Ronde 98 — Kandidaat 1.4 met het gewone BTC-deel (Claude)

**Opzet vooraf:** 1.4b = tactiek 1.2 (0,70%, filter 60 dagen × 0,5, plafond 4,5%) plus Londen-uitbraak 0,8, met BTC-gewicht 0,5. Geen verdere afstelling. Vergelijken met 1.2.

- **Funded:** geslaagd bij 0% verloren accounts bij high in elk jaar 2018–2026, en een gemiddelde maandwinst die in de oude én de nieuwe jaren niet lager is dan die van 1.2, bij high en x3.
- **Challenge binnen 1 jaar:** geslaagd als de oude jaren samen beter zijn dan 1.2 (79/305) en geen nieuw jaar meer dan 3 starts verliest. Uit ronde 97 G was al bekend: 107/305 en 56/54/61/61, dus 2024 is 7 slechter. Die eis is daarmee al niet gehaald.

**Uitkomst ronde 98: niet geslaagd als vervanger, wel gelijkmatiger in de challenge** (`oud/ronde98-uitslag.txt`)

Winst per maand als funded account, gemiddelde over de startjaren:

| Koersen | 1.2 | 1.4b |
|---|---|---|
| Oud 2018–2022, high | 0,41% | 0,36% |
| Oud 2018–2022, x3 | 0,02% | 0,09% |
| Nieuw 2023–2026 MT5, high | 2,99% | 3,24% |
| Nieuw 2023–2026 MT5, x3 | 2,41% | 2,36% |
| Nieuw 2023–2026 OANDA, high | 1,93% | 1,86% |

Challenge binnen 1 jaar, geslaagde starts:

| Koersen | 1.2 | 1.4b |
|---|---|---|
| Oud, high (2018–2022) | 0/34/39/6/0 = 26% | 4/41/37/11/14 = 35% |
| Oud, x3 | 6/33/15/1/0 = 18% | 0/34/25/11/4 = 24% |
| Nieuw MT5, high (2023–2026) | 56/61/61/61 = 98% | 56/54/61/61 = 95% |
| Nieuw MT5, x3 | 46/57/61/20 = 75% | 52/35/61/61 = 86% |
| Nieuw OANDA, high | 27/55/61/15 = 65% | 42/47/61/50 = 82% |

- **Funded:** eis niet gehaald. In 2019 gaat 1 van de 61 starts verloren (4 april 2019, net als bij 1.2) en de maandwinst is op de oude jaren iets lager. Alle verschillen zijn klein: 1.4b is als funded tactiek gelijkwaardig aan 1.2.
- **Het BTC-gewicht verklaart de verliezen:** van 0,9 naar 0,5 daalt het aantal verloren accounts van 21% (2023) en 7% (2022) naar 0%. De maandwinst op de oude jaren zakt mee van 0,63% naar 0,36%.
- **Challenge:** eis niet gehaald door 2024 (−7 bij high, −22 bij x3). Wel hoger in totaal bij vier van de vijf vergelijkingen, en minder afhankelijk van de koersbron.
- **Oordeel:** niet inbouwen als vervanger. Geen van beide verdient in 2018, 2021 en 2022. Het ontbreekt aan een onderdeel dat dan wel wint; verder schuiven met deze gewichten lost dat niet op.

## Ronde 99 — Een onderdeel dat verdient als goud en bitcoin niet stijgen (Claude)

**Vraag van de gebruiker:** zoek gericht in valuta, indexen, olie en obligaties.

**Wat kan bij FTMO?** De handelsurentabel van FTMO (10 december 2026) noemt valuta, 14 indexen, olie, gas, metalen, landbouw, aandelen en crypto. **Geen obligaties.** Die tellen hier alleen als signaal.

**Koersen:** OANDA via Hugging Face (`bunqi`), dag voor 47 markten en 5 minuten voor 24 markten, vanaf 2002–2005 (`breed/haal.py`). Eerder onderzoek naar deze markten ging alleen over 2023 en later (rondes 40, 75, 77–79, 94).

**Opzet, vastgelegd vóór de uitkomsten**

Elke regel komt uit een publicatie en krijgt de instelling van de bron. Dezelfde instelling geldt voor alle markten in een groep. De groep telt als geheel (elke markt even veel risico), niet de beste markt eruit.

| Nr | Regel | Bron | Groepen |
|---|---|---|---|
| 1 | Ruiszone: meegaan als de koers buiten de normale dagbeweging komt, elk halfuur kijken, uit bij grens/VWAP of slot. 1a: 14 dagen × 1; 1b: 90 dagen × 1,5 | Zarattini, Aziz, Barbon 2024 | VS, Europa, Azië, olie, valuta |
| 2 | Laatste halfuur volgt 2a het eerste halfuur, 2b de hele dag tot dan toe | Gao e.a. 2018; Baltussen e.a. 2021 | VS, Europa, Azië, olie |
| 3 | Eerste 5-minutenkaars geeft de richting, stop aan de andere kant, doel 10R of slot | Zarattini, Aziz 2023 | VS, Europa, Azië, olie |
| 4 | Nacht kopen (18:00 New York tot de beursopening): 4a altijd, 4b alleen na een dalende dag | Boyarchenko e.a. 2023 | VS, Europa |
| 5 | Index-dip: RSI(2) onder 10 boven het 200-daags gemiddelde, uit boven het 5-daags | Connors 2009 | VS, Europa, Azië |
| 6 | Dagtrend: gemiddelde richting van 1, 3 en 12 maanden, beide kanten | Moskowitz e.a. 2012 | VS, Europa, Azië, energie, 28 valutaparen |
| 7 | De BTC-trendregel uit 1.2/1.3 exact (N96, X24, 3 ATR, 3 eenheden), beide kanten | eigen onderdeel B | VS, Europa, Azië, energie, 10 valutaparen |
| 8 | Dollar rond de fixings: 8a kopen tot Tokio-fix, 8b verkopen erna, 8c kopen tot ECB-fix, 8d verkopen na Londen-fix | Krohn, Mueller, Whelan 2024 | 7 dollarparen |
| 9 | Obligaties als signaal: 9a index kopen als index én obligatie 12 maanden stijgen, verkopen als beide dalen; 9b valuta volgt het renteverschil (3 maanden); 9c goud- en BTC-trend alleen bij stijgende obligaties (3 maanden) | Pitkäjärvi e.a. 2020; 9b en 9c eigen | VS, Europa, Azië, 3 valutaparen, goud, BTC |

- **Aantal toetsen:** 50. Puur door toeval haalt ongeveer één op de 160 toetsen t 2,5.
- **Kosten:** echt = spread van FTMO (fxverify, 14 november 2026, en een losse meting) plus commissie plus 0,4 bp slippage heen en terug. **Hoog = 2×, x3 = 3×.** Als deel van de prijs van nu, ook op oude koersen. Nachtrente erbij.
- **Kiezen op 2007–2022:** t ≥ 2,5 bij hoge kosten, positief in 2007–2014 én 2015–2022, positief bij x3, en 2018 + 2021 + 2022 samen positief.
- **Controle op 2023–2026, één keer:** positief bij hoog en x3, en minstens 3 van de 4 jaren positief bij hoog.
- **Daarna in het pakket:** gewicht 0,3/0,5/0,8 kiezen op 2018–2022, en alleen goed als de oude jaren duidelijk beter zijn en geen nieuw jaar meer dan 3 starts verliest (1.2 binnen 1 jaar, 1.3 binnen 90 dagen).

**Uitkomst stap 1: geen van de 50 toetsen haalt de eis**

- Vóór kosten zijn de ruiszone (VS t 5,0, olie t 5,0, Azië t 5,7) en de dollar rond de fixings (t 6,6 en 6,0) echt en in beide helften positief. Bij hoge kosten blijft er t 0,8 of minder van over.
- De trendregel van goud en BTC verliest op indexen (t −4,1) en valuta (t −2,6). Dagtrend, index-dip en obligaties als signaal: t onder 1.
- Obligaties als filter op goud: t van 0,7 naar 0,9. Op BTC: slechter (2,4 naar 1,1).

**Stap 2, vastgelegd vóór verder kijken:** het effect is er, de kosten zijn het probleem. Dus minder en grotere trades op de goedkoopste markten.

- **Markten op kosten gekozen, niet op winst:** hoge kosten onder 3% van een dagbeweging. Dat zijn GER40 (1,8%), US100 (1,9%), US30 (2,0%) en US500 (2,7%). De volgende zit op 3,5%.
- **Knoppen van de ruiszone:** aantal dagen 14/90, multiplicator 1/1,5/2/2,5, laatste instap (hele dag of alleen eerste helft), uitstap (grens/VWAP of vasthouden), één of meer trades per dag, en twee filters: alleen na een smalle dag (NR4, uit het artikel) en alleen bij bovengemiddelde beweeglijkheid.
- **Kiezen op 2007–2022:** het midden van een gebied waar ook de buren goed zijn, niet de beste losse uitkomst. Dezelfde eisen als in stap 1.
- **Controle op 2023–2026:** één keer, met één gekozen instelling.

**Vondst op 2007–2022: alleen met het openingsgat mee**

- Ruiszone-trades in de richting van het gat (opening tegen het slot van gisteren) verdienen, trades ertegenin niet. Gevonden op de vier goedkope markten (bruto t 6,2 tegen −0,1). Bevestigd op negen andere indexen en oliesoorten die niet meededen (t 7,5 tegen 0,0). Niet bij valuta, die geen echt openingsgat heeft.
- De eerste trade van de dag draagt vrijwel de hele winst.
- **Buren (`breed/gat.py`):** alle 20 combinaties van 14–120 dagen en multiplicator 1–1,75 hebben bij hoge kosten een Sharpe van 0,85–1,50 (2007–2014) en 0,59–0,95 (2015–2022). Stop 0,25 tot 1,5 dagbeweging: geen verschil. Elk kwartier of uur kijken, of 5–15 minuten later instappen: Sharpe 0,7–1,2, blijft positief in beide helften.
- Per jaar bij hoge kosten positief in 15 van de 16 jaren; 2021 nul.

**Definitieve regel G ("openingsgat"), vastgezet vóór de controle op 2023–2026**

1. Markten GER40, US100, US30, US500, elk even veel risico. Beursuren: Frankfurt 09:00–17:30, New York 09:30–16:00.
2. Richting = opening tegen het slot van de vorige beursdag. Alleen in die richting handelen.
3. Grens = opening (bij koop hoogstens, bij verkoop minstens) ± 1,5 × de gemiddelde beweging vanaf de opening op dat tijdstip over 90 dagen.
4. Elk halfuur kijken. Eerste slot buiten de grens = instap op de volgende balk. Eén trade per dag per markt.
5. Uit: slot op een halfuur terug binnen de grens of over de VWAP van de dag, de stop op 0,5 dagbeweging (14 dagen), of het slot van de beurs.

**Eis bij de controle:** Sharpe positief bij hoog en x3, en minstens 3 van de 4 jaren positief bij hoog. Daarnaast ter vergelijking US500 en US100 op de futures-koersen (tweede bron). **Voorbehoud:** in ronde 94 bleek de gewone ruiszone op US500 en US100 in 2023–2026 al verliesgevend; het gat en de eerste trade zijn nieuw.

**Controle van regel G op 2023–2026: mislukt, regel afgewezen** (`breed/ronde99-controle-G.txt`)

| Sharpe | bruto | echt | hoog | x3 | hoog per jaar 2023/24/25/26 |
|---|---|---|---|---|---|
| Vier markten samen | 0,11 | −0,27 | −0,66 | −1,04 | −1,23 / 0,01 / −0,97 / −0,73 |
| US100 | 0,75 | 0,59 | 0,42 | 0,26 | −0,38 / 2,42 / −1,24 / −0,12 |
| US100 futures (tweede bron) | 0,88 | 0,71 | 0,53 | 0,36 | 0,16 / 2,38 / −1,05 / −0,78 |
| US500 futures (tweede bron) | −0,01 | −0,26 | −0,50 | −0,75 | −1,17 / 0,57 / −1,69 / −1,20 |

- Vijftien van de zestien jaren winst was dus geen garantie. Beide koersbronnen geven hetzelfde beeld.
- **Waar het effect bleef** (ter informatie, na de controle bekeken, bruto Sharpe van regel G per vier jaar vanaf 2007): VS 1,73/1,85/1,21/0,78/0,09; Europa 0,30/0,44/1,29/1,29/−0,30; Azië 0,45/1,59/1,00/1,38/0,28; **olie 0,78/1,32/1,62/0,96/0,90**. Bij olie blijft er bij geschatte echte kosten 0,26/0,69/1,20/0,65/0,50 over, bij hoge kosten te weinig (WTI 0,19 en Brent 0,29 op 2007–2022).

**Stap 3, vastgelegd vóór de uitkomsten:** effecten die nog niet getest waren. Strengere eis omdat het aantal toetsen oploopt: **t ≥ 3** bij hoge kosten op 2007–2022, verder dezelfde eisen, daarna één controle op 2023–2026.

| Nr | Regel | Bron | Markten |
|---|---|---|---|
| 10 | Gotobi: dollar-yen kopen tot de Tokio-fix op betaaldagen (5, 10, 15, 20, 25, 30; valt die in het weekend, dan de werkdag ervoor), daarna verkopen tot 02:00 New York | Ito, Yamada 2017 | USDJPY |
| 11 | IBS: kopen als het slot in de onderste 20% van de dagrange ligt, verkopen in de bovenste 20%, één dag vasthouden | Pagonidis 2013 | VS, Europa, Azië |
| 12 | Maandwissel: kopen van het slot vóór de laatste beursdag tot het slot van de derde beursdag | McConnell, Xu 2008 | VS, Europa, Azië |
| 13 | Andere markten als signaal voor goud: richting van de afgelopen 1, 5 en 20 dagen van US10Y, EURUSD, USDJPY, US500, olie en koper, mee of tegen | eigen | goud |
| 14 | De Londen-uitbraak van goud (ronde 97 F) exact, grenzen geschaald naar de beweeglijkheid | mql5 777540 | 10 valutaparen, 4 goedkope indexen, olie |
| 15 | Ruiszone op olie zuiniger maken: regel G, langere dag (Londen-opening tot 14:30 New York), alleen op de dag van de voorraadcijfers (woensdag) | eigen | WTI, Brent |

**Uitkomst stap 3 op 2007–2022: 65 toetsen, twee halen de eis, allebei gotobi** (`breed/ronde99-stap3-keuze.txt`)

| Regel | t bruto | t echt | t hoog | t x3 | Sharpe hoog 07–14 / 15–22 | 2018 / 2021 / 2022 |
|---|---|---|---|---|---|---|
| Gotobi, verkopen na de fix | 6,6 | 5,4 | 4,1 | 2,8 | 1,35 / 0,67 | −0,3 / −1,2 / 1,9 |
| Gotobi heen en terug | 7,9 | 5,9 | 3,8 | 1,6 | 1,19 / 0,61 | −0,5 / −0,4 / 1,5 |
| Dezelfde verkoop op andere dagen (ter vergelijking) | 4,0 | 1,8 | −0,3 | −2,5 | 0,32 / −0,61 | −1,6 / −2,5 / −2,2 |

- Net niet: regel G op olie, alleen woensdag (t hoog 2,96; 2018/2021/2022 1,3/1,2/0,6) en IBS-koop op VS-indexen (t 3,2, maar 2018/2021/2022 samen negatief).
- Goud volgt andere markten niet bruikbaar: 36 toetsen, hoogste t bij hoge kosten 0,9. Maandwissel en Londen-uitbraak buiten goud: niets.

**Keuze voor de ene controle (vastgelegd vóór 2023–2026 bekeken is): "gotobi, verkopen na de fix".** Op een betaaldag (5, 10, 15, 20, 25, 30 of de laatste dag van februari; in het weekend de vrijdag ervoor) USDJPY verkopen om 09:55 Tokio en sluiten om 02:00 New York. De versie heen en terug loopt alleen ter vergelijking mee.

**Controle van gotobi op 2023–2026: mislukt, regel afgewezen** (`breed/ronde99-controle-gotobi.txt`)

| Sharpe | bruto | echt | hoog | x3 | hoog per jaar 2023/24/25/26 |
|---|---|---|---|---|---|
| Verkopen na de fix (de gekozen regel) | 0,66 | 0,32 | −0,02 | −0,36 | −1,18 / 1,21 / 1,66 / −3,08 |
| Heen en terug (ter vergelijking) | 0,69 | 0,12 | −0,45 | −1,02 | −0,97 / 1,05 / 0,33 / −2,98 |

Het effect bestaat waarschijnlijk nog (bruto 0,66, andere dagen −0,54), maar is de helft kleiner dan vroeger en past niet meer binnen de kosten. 2026 is slecht.

**Stap 4, vastgelegd vóór de uitkomsten: alleen dagen met vaste grote cijfers**

- **Waarom:** het effect bestaat vóór kosten, maar is per trade te klein. Op dagen met een groot cijfer is de beweging groter en weegt de spread minder. De data staan vooraf vast, dus dit kijkt niet vooruit. Aanleiding is ook de net-niet van olie op woensdag (voorraadcijfers).
- **Kalender:** Forex Factory (Hugging Face `Ehsanrs2/Forex_Factory_Calendar`, 2007 t/m april 2025, 68 MB, niet in de repo). Bijna alle data kloppen, maar veel tijden ontbreken. Daarom alleen de datum uit de kalender en de vaste publicatietijd erbij (New York: banen en inflatie 08:30, Fed 14:00 of 14:15, olievoorraad 10:30).
- **Dagen:** VS = banencijfer, inflatie, Fed. Valuta = rentebesluit, inflatie en banen van een van beide munten. Olie = voorraadcijfer.

| Nr | Regel | Markten | Toetsen |
|---|---|---|---|
| 16a | Ruiszone (90 dagen × 1,5) alleen op cijferdagen | 4 indexen, 10 valutaparen, olie | 3 |
| 16b | Regel G (openingsgat) alleen op cijferdagen | 4 indexen, olie | 2 |
| 17a | 30 minuten na het cijfer mee met de beweging als die minstens 0,25 dagbeweging is; stop 0,5 dagbeweging; uit 16:00 New York (olie 14:30) | 4 indexen, 7 dollarparen, olie, goud | 4 |
| 17b | Hetzelfde, maar ertegenin | idem | 4 |
| 18 | Kopen 24 uur vóór het cijfer, uit 5 minuten ervoor | 4 indexen en goud, elk met Fed, banen, inflatie | 6 |

Eisen gelijk aan stap 3 (t ≥ 3 bij hoge kosten op 2007–2022, beide helften, x3 en 2018+2021+2022 positief). Daarna één controle op 2023 en later.

**Uitkomst stap 4: 19 toetsen, geen enkele haalt de eis** (`breed/nieuws.py`, `breed/ronde99-stap4-keuze.txt`)

- Beste: indexen kopen 24 uur vóór het Fed-besluit, t 2,7 bij hoog en 2,6 bij x3 (Sharpe 0,86 en 0,45 per helft). Bekend effect, maar acht keer per jaar en het grootste deel van vóór 2011. Te klein voor de challenge.
- Olie op de exacte cijferdagen: t 1,2 tot 1,6. De net-niet van olie op woensdag komt dus niet door het voorraadcijfer: woensdagen zonder cijfer doen het even goed, en cijferdagen die niet op woensdag vallen verliezen (t −5,8 en −2,9). Dat wijst op toeval. Niet verder volgen.
- Valuta na het nieuws: mee en tegen allebei negatief na kosten. Goud na het cijfer: t 2,0, maar 2018, 2021 en 2022 negatief.

**Stap 5, vastgelegd vóór de uitkomsten: de verkoopkant van BTC (ter vergelijking)**

- BTC-verkoop is in ronde 19 afgewezen, maar toen alleen op 2023–2026 bekeken, waarin BTC vooral steeg (+4 starts, weg bij x3). In 2018 en 2022 daalde BTC 73% en 64%.
- De regel ligt al vast in `p38` (`bs`: N96 X24, 3 ATR, 2 eenheden, alleen onder de EMA50 op dagbasis). Niets afstellen. Gewicht 0,25 en 0,5 (koopkant is 0,5).
- **Eis los:** 2018, 2021 en 2022 samen positief bij high en x3. **Eis in het pakket:** oude jaren samen minstens 15 starts van de 305 beter bij 1.2 (1 jaar) én 1.3 (90 dagen), en geen nieuw jaar verliest meer dan 3 starts, bij high en x3, op MT5 én OANDA.

**Uitkomst stap 5: BTC-verkoop is een kleine plus, geen oplossing** (`breed/ronde99-stap5-btc-verkoop.txt`)

| Los, gewicht 0,5 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Sharpe oud / nieuw |
|---|---|---|---|---|---|---|---|---|---|---|
| high | +14% | −1% | +3% | 0% | +2% | +1% | −4% | +2% | +13% | 0,40 / 0,31 |
| x3 | +14% | −1% | +3% | 0% | −1% | +1% | −4% | +1% | +13% | 0,33 / 0,27 |

- Losse eis gehaald. Pakketeis niet: 1.2 binnen 1 jaar op de oude jaren 79 → 81 (gewicht 0,25) en 87 (0,5) van 305, 1.3 binnen 90 dagen 54 → 58 en 57. Nodig was +15.
- Nieuwe jaren bij 1.3: MT5 high 25/27/51/26 → 25/27/51/25 en 24/26/50/28; OANDA high 17/25/44/22 → 17/25/46/27 en 17/24/47/27. Binnen de ruis, niet schadelijk.
- Bij 1.2 springt 2026 van 61 naar 11 of 20: die starts lopen allemaal door dezelfde maanden en tellen als één waarneming (zie ronde 92).
- **Oordeel:** niet inbouwen. Op zichzelf wel het eerste deel dat in beide perioden licht positief is én in 2018 en 2026 verdient.

**Stap 6, vastgelegd vóór de uitkomsten: IBS-koop op VS-indexen**

- In stap 3 haalde IBS-koop VS alle statistische eisen (t 3,2 bij hoog, 2,8 bij x3, Sharpe 1,02 en 0,57 per helft), alleen niet de eis dat 2018, 2021 en 2022 samen winst geven. Voor het doel van deze ronde valt hij dus af. De bredere vraag blijft of hij het pakket in álle jaren steunt. Die vraag krijgt een eigen toets.
- **Uitvoerbare vorm:** om 15:55 New York de plek van de koers in de dagrange van de beurssessie. In de onderste 20%: kopen op US500, US100, US30 en US2000. De volgende beursdag om 15:55 opnieuw kijken: blijft hij onderin, dan aanhouden, anders sluiten.
- **Eerst op 2007–2022:** grens 0,1/0,2/0,3, stop geen/1/1,5/2/3 dagbewegingen, beurssessie tegenover hele dag. Alleen door als t ≥ 3 bij hoog en alle buren positief zijn in beide helften.
- **Daarna één controle op 2023–2026:** positief bij hoog en x3 en minstens 3 van 4 jaren positief bij hoog.

**Uitkomst stap 6: afgewezen vóór de controle** (`breed/ibs.py`, `breed/ronde99-stap6-ibs.txt`)

- In uitvoerbare vorm zakt t van 3,2 naar 2,7 bij hoog, met Sharpe 1,03 en 0,34 per helft. Met een stop, die FTMO en de 0,90% nodig maken, blijft weinig over: stop 1 dagbeweging t 0,3, 2 dagbewegingen t 1,6. Later uitstappen lijkt beter (t 3,3 tot 3,7), maar dat is achteraf gekozen. 2023–2026 niet bekeken.

**Stap 7, vastgelegd vóór de uitkomsten: een mix van alleen bewezen delen**

- **Waarom:** er is geen nieuw deel uit andere markten, maar wel een nieuw feit: BTC-verkoop is in beide perioden positief. Azië is dat niet (Sharpe −0,22 en −0,33 vóór 2023). Ronde 97 G liet zien dat de mix zonder Azië de oude jaren veel beter doorstaat.
- **Mix:** goudtrend 0,35, Londen-uitbraak 0,8, BTC-koop 0,5, BTC-verkoop 0/0,25/0,5, Azië 0. Risico r 0,7/0,9/1,1 (Londen blijft daarmee op of onder 0,90% per trade). Rem, filter en plafond van 1.2 ongewijzigd.
- **Kiezen:** alleen op 2018–2022, 1 jaar, high + x3 samen, met 0% verloren accounts. Bij verschil onder 10 starts de laagste r en het laagste gewicht.
- **Beoordelen op 2023–2026:** (1) elk jaar ≥ 52/61 bij high op MT5; (2) oude jaren minstens 15 van de 305 starts beter dan 1.2; (3) totaal bij x3 en op OANDA niet lager dan 1.2. Daarna 90 dagen en winst per maand als funded ter informatie.
- **Vooraf bekend:** zonder BTC-verkoop en met r 0,7 gaf ronde 97 oud 33/61/32/0/5 en nieuw 52/61/56/57. De nieuwe jaren zijn dus niet meer helemaal ongezien.

**Uitkomst stap 7** (`breed/ronde99-stap7-mix.txt`)

- **Keuze op 2018–2022:** BTC-verkoop en een hoger risico voegen niets toe (alle negen varianten 227 tot 260 van 610). Gekozen volgens de regel: goudtrend 0,35, Londen 0,8, BTC 0,5, zonder Azië en zonder BTC-verkoop, r 0,7. Hierna "de mix".

| Binnen 1 jaar | 1.2 | De mix |
|---|---|---|
| Oud high (2018–2022) | 0/34/39/6/0 = 26% | 33/61/32/0/5 = 43% |
| Oud x3 | 18% | 41% |
| Nieuw MT5 high (2023–2026) | 56/61/61/61 = 98% | 52/61/56/57 = 93% |
| Nieuw MT5 x3 | 46/57/61/20 = 75% | 51/59/38/11 = 65% |
| Nieuw OANDA high | 27/55/61/15 = 65% | 57/60/47/0 = 67% |
| Nieuw OANDA x3 | 15/41/60/1 = 48% | 53/55/40/0 = 61% |

- Eis 1 (elk nieuw jaar ≥ 52) en eis 2 (oude jaren beter) gehaald. Eis 3 op twee van de drie: bij x3 op MT5 is 1.2 beter. Volgens de afspraak dus **niet geslaagd** als vervanger op één jaar.
- **Onverwacht groot verschil met meer geduld** (oude jaren, starts 2018–2022): binnen 2 jaar 1.2 37% en de mix 65%, binnen 3 jaar 50% en 83%. Bij x3 verliest 1.2 dan 10% (2 jaar) en 24% (3 jaar) van de accounts, de mix 0%.

**Stap 8, vastgelegd vóór de uitkomsten: de mix grondig controleren**

- De mix ligt vast zoals gekozen. Niets meer afstellen. Vergelijken met 1.2.
- **(a) Nog nooit gebruikte jaren:** 2007–2016, alleen goud (BTC bestond nog niet bruikbaar), 1/2/3 jaar, high en x3. Eis: in totaal minstens evenveel geslaagde starts als 1.2 bij beide kosten en niet meer verloren accounts.
- **(b) Blok-bootstrap over alle negen jaren** 2018–2026 (blokken van 20 dagen, zelfde paden voor beide tactieken), 1/2/3 jaar, high en x3, met MT5 en met OANDA voor 2023–2026. Eis: minstens zo goed als 1.2 op elke termijn en hoogstens 1% verloren.
- **(c) Buren:** goudtrend 0,25/0,5, Londen 0,6/1,0, BTC 0,35/0,65, steeds één tegelijk. Eis: geen buur onder 1.2.
- Alleen als (a), (b) en (c) kloppen, is de mix een kandidaat voor "Geen haast altijd slagen". Bouwen alleen na een ja van de gebruiker.

**Uitkomst stap 8: (a) niet gehaald, dus gestopt** (`breed/ronde99-stap8-goud2007.txt`)

| 2007–2016, alleen goud, 610 starts | 1.2 | De mix |
|---|---|---|
| Geslaagd, high | 133 (22%) | 87 (14%) |
| Geslaagd, x3 | 87 (14%) | 78 (13%) |
| Account verloren, high / x3 | 4% / 16% | 0% / 0% |

- De mix slaagt niet vaker dan 1.2 op jaren waarop hij niet gekozen is. De winst op 2018–2022 kwam vooral van BTC. Niet overnemen; (b) en (c) niet meer gerekend.
- **Geduld helpt daar niet:** binnen 1, 2 en 3 jaar slagen evenveel starts. Een account dat onder de 94–96% zakt, handelt door de rem nog maar met 10–25% van het risico en komt niet meer terug.
- In 2010, 2012, 2013 en 2014 haalt 1.2 zonder BTC 0 of 1 van de 61 starts.

**Stap 9, vastgelegd vóór de uitkomsten: trend op granen, metalen en energie**

- **Waarom:** dit zijn de klassieke trendmarkten van 2021 en 2022 en FTMO biedt ze aan. Zelfde koersbron, dagkoersen.
- **Markten:** maïs, tarwe, soja, suiker; zilver, koper, platina, palladium; WTI, Brent, gas.
- **Drie openbare regels:** gemiddeld teken van 21/63/252 dagen (regel 6), Donchian 55/20 en Donchian 20/10 (Turtle), beide kanten, gelijke dagbeweging per markt.
- **Groepen:** alles, granen, metalen, energie. Samen 12 toetsen. Eisen als in stap 3 (t ≥ 3 bij hoog, beide helften, x3, 2018+2021+2022).
- **Kosten geschat:** spread 20 bp voor granen, koper en platina, 5 bp zilver, 60 bp palladium; nachtrente 7% per jaar per kant, ter controle ook 3%.

**Uitkomst stap 9: 12 toetsen, geen enkele haalt de eis** (`breed/grond.py`, `breed/ronde99-stap9-grondstoffen.txt`)

- Hoogste t bij hoge kosten 1,2 (energie, Donchian 55/20). Granen en metalen zijn na 2015 negatief, ook met 3% in plaats van 7% nachtrente.
- Energie 20/10 is in 2018, 2021 en 2022 licht positief (0,9/0,3/0,4), maar de Sharpe over 2015–2022 is 0,07.

### Conclusie ronde 99

| Stap | Wat | Toetsen | Door op 2007–2022 | Door op 2023–2026 |
|---|---|---|---|---|
| 1 | Negen openbare regels op valuta, indexen, olie en gas, met obligaties als signaal | 50 | 0 | – |
| 2 | Openingsgat (regel G) op GER40, US100, US30, US500 | raster met buren | 1 | 0 |
| 3 | Betaaldagen dollar-yen, IBS, maandwissel, signalen voor goud, Londen-uitbraak elders, olie zuiniger | 65 | 2 (zelfde effect) | 0 |
| 4 | Dagen met grote cijfers | 19 | 0 | – |
| 5 | BTC-verkoop | 2 | los wel, pakket niet | licht positief |
| 6 | IBS-koop uitvoerbaar | 12 varianten | 0 | – |
| 7–8 | Mix zonder Azië | 9 mixen | 1 | wisselend, en niet bevestigd op 2007–2016 |
| 9 | Trend op granen, metalen, energie | 12 | 0 | – |

- **Geen onderdeel gevonden** dat na kosten betrouwbaar verdient als goud en bitcoin niet stijgen. Tactiek 1.2 en 1.3 blijven ongewijzigd.
- **Waarom:** de effecten binnen de dag bestaan, maar zijn per trade ongeveer zo groot als de kosten, en na 2022 zijn ze op indexen vrijwel weg. Trage trend over weken heeft een Sharpe van hoogstens 0,3.
- **Hoeveel een klein deel zou helpen:** BTC-verkoop (Sharpe 0,3 tot 0,4) verandert de challenge met +2 tot +8 van de 305 starts. Er is dus een deel nodig met een Sharpe rond 1 of hoger in juist die jaren.
- **Correctie op ronde 82 en 91:** "met geduld slaagt 1.2 bijna altijd" geldt alleen voor starts vanaf 2023. Voor starts in 2018–2022 is het binnen 1/2/3 jaar 26/37/50% (high), en bij x3 gaat dan tot 24% van de accounts verloren. Op 2007–2016 (alleen goud) 22%, ook na drie jaar.
- **2023–2026 is nu drie keer als controle gebruikt** (G, gotobi, de mix). Verder zoeken op dezelfde koersen geeft vooral toevalstreffers. Nieuwe informatie komt van de demo en van koersen na 19 december 2026.
- **Beperkingen:** kosten zijn geschat uit openbare FTMO-spreads, niet uit een MT5-export. Koersen zijn van OANDA. Obligaties biedt FTMO niet aan. De kalender loopt tot april 2025.
