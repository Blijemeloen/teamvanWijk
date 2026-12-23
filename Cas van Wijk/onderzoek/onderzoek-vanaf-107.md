# Onderzoek vanaf ronde 107

Vervolg op `onderzoek-vanaf-100.md` (ronde 100–106). Doel blijft: beide fases van de FTMO 2-Step samen binnen 90 dagen, in elk startjaar 2023–2026 minstens 85% van de starts, hoogstens 0,90% gepland risico per trade. Uitgangspunt is tactiek 1.3. De demo van Cas blijft zoals hij is.

## Ronde 107: FTMO-regels van nu, nieuwe informatie en een tweede poging (Claude)

**Vraag van Cas:** "Ga door met verbeteren tot elk jaar 85% in 90 dagen."

**Opzet, vastgelegd vóór de uitkomst (22 december 2026)**

Vooraf bekend, want al gemeten in ronde 106: 1.3 zonder BTC-longs deed het in 2026 beter (50% tegen 37% met het risicoplan). Regel H hieronder is dus niet blind voor 2026. Hij wordt daarom eerst op de oude jaren gekozen.

- **A. Wat FTMO nu vraagt (meten, niets kiezen).** De regels zijn in oktober, november en december 2026 aangepast. Vijf metingen op 1.3, MT5 hoog, 183 starts per jaar:
  1. *Risico per idee.* FTMO telt alle posities in één markt en één richting als één idee, ook bij opnieuw instappen binnen een uur, en kijkt naar het echte verlies, open of gesloten. Hoe groot wordt dat bij 1.3, en wat blijft er over met een grens van 1, 1,5, 2 of 3% per idee?
  2. *Controle tussen fase 1 en 2* (1 tot 2 werkdagen): fase 2 begint 2 of 4 dagen later dan nu in de test.
  3. *Swing-rekening gekocht vanaf 17 december 2026* (in sommige landen): doel fase 2 is 6% en dagverlies 3%.
  4. *Marge:* hoogste gebruik bij Standard (goud 1:50, BTC 1:3,33) en Swing (1:15 en 1:1).
  5. *Dagverlies precies volgens de tekst:* saldo om middernacht min 5%. De motor rekent nu strenger (het hoogste van saldo en vermogen).
- **B. Wanneer is BTC in een dalende fase?** In die fase alleen BTC-short (zelfde regel gespiegeld: uitbraak 96 uur, uitstap 24 uur, 3 eenheden, zelfde gewicht), anders alleen long zoals nu. Vier bronnen, elk ook met "niets doen" in plaats van short (…0), dus acht regels:
  - *H, halveringscyclus:* maand 18 tot en met 30 na een halvering (28-11-2012, 9-7-2016, 11-5-2020, 20-4-2024).
  - *M, on-chain:* MVRV van gisteren onder het gemiddelde van 180 dagen.
  - *F, sentiment:* Fear & Greed, gemiddelde van 30 dagen, onder 50.
  - *S, stablecoins:* voorraad USDT plus USDC lager dan 30 dagen geleden.
  - **Kiezen op de oude jaren:** meeste geslaagde starts samen op 2018–2022 (hoog en x3), en de regel moet de Sharpe van het losse BTC-deel ook op dagkoersen 2012–2017 verbeteren. Alleen de beste gaat één keer naar 2023–2026.
  - **Overnemen in het pakket als** het totaal op alle vijf metingen minstens gelijk is, geen jaar op MT5 meer dan 9 van 183 starts verliest, en 2026 minstens 9 van 183 starts beter is. Alleen daar kan H iets doen; 2023 verandert er niet door.
- **C. Tweede poging binnen dezelfde 90 dagen.** Zonder rem beweegt 1.3 ongeveer 2,3% per dag. Eén poging duurt dan gemiddeld 3 tot 4 weken, dus er past een nieuwe in. Zelfde tactiek en zelfde signalen, nooit twee rekeningen tegelijk, dus geen tegengestelde posities.
  - *Plan met herstart:* het dynamisch programmeren van ronde 103, uitgebreid met het aantal pogingen (1, 2 of 3). Na een verloren rekening start de volgende dag een nieuwe. Het plan mag een rekening ook zelf opgeven. Elke extra rekening kost λ in de berekening.
  - *Leren en toetsen nooit op dezelfde jaren:* tabel uit 2018–2022 voor 2023–2026 en andersom. λ (0,05 / 0,15 / 0,3) wordt gekozen binnen 2018–2022, steeds met het testjaar en het jaar erna weggelaten.
  - *Laatste poging (aangevuld vóór de eerste uitkomst van C):* een verloren laatste rekening telt als −2, zoals in ronde 103, of als −λ, dan kost hij niet meer dan het inschrijfgeld. Ook deze keuze valt op 2018–2022. Bij het risicoplan is het basisrisico in fase 2 gelijk aan fase 1, zoals in ronde 103.
  - *Echte wachttijd:* de gekozen versie ook met 2 dagen controle door FTMO tussen fase 1 en 2.
  - *Eenvoudige versie:* vast risico b (0,75 / 1 / 1,25 keer), geen rem, na verlies opnieuw. b gekozen op 2018–2022.
  - **Doel gehaald als** elk jaar 2023–2026 op MT5 hoog minstens 85% haalt. **Zinvol als** het zwakste jaar minstens 10 procentpunt beter is dan één poging met hetzelfde plan en alle vijf metingen beter zijn. Altijd erbij: gemiddeld aantal rekeningen, inschrijfgeld, en hoeveel starts met niets eindigen.
  - Ook met een grens per idee van 2 en 3%, omdat FTMO daarop controleert na het slagen.
- **D. Indexen met cijfers uit de optiemarkt**, als mogelijk derde onderdeel. Eerst een goedkope toets op dagkoersen US500 2011–2022, kosten 1,5 basispunt per kant en 2 basispunt per nacht:
  - *D1:* DIX (aandeel aankopen in dark pools) minstens 45%, dan 20 handelsdagen long. *D2:* VIX onder VIX3M, dan de volgende dag long. *D3:* GEX in de laagste 20% van een jaar, dan 5 dagen long. *D4:* minstens twee van de drie.
  - **Door naar de motor als** de Sharpe na kosten over 2011–2022 minstens 1 is en in beide helften minstens 0,7. Anders afgewezen.
- **Metingen B en C:** de vijf vaste metingen (MT5 2023–2026 hoog en x3, OANDA/Binance 2023–2026 hoog, OANDA/Binance 2018–2022 hoog en x3), 183 starts per jaar.

**Tussenstand en vervolg (vastgelegd vóór de uitkomst van E, F en G)**

Drie pogingen met het gekozen plan halen op MT5 77/89/100/60% van de starts (2023–2026). De missers zitten in twee aaneengesloten periodes: starts van half april tot begin juli 2023 en van half januari tot eind april 2026. In die maanden verliest 1.3 zelf, omdat het pakket alleen koopt terwijl goud en BTC dalen of stilstaan. Extra pogingen helpen daar niet. E is dus bedacht met kennis van die periodes, daarom valt elke keuze alleen op 2018–2022.

- **E. De andere kant op als 1.3 uit vorm is.** Uit vorm = de resultaatlijn van 1.3 (alleen long, zoals nu) ligt onder zijn gemiddelde van 60 dagen. Alleen op die dagen mogen er bij komen:
  - *E1:* goudtrend short, precies gespiegeld (48 uur in, 24 uur uit, 4 eenheden, gewicht 0,7). *E2:* BTC-trend short, gespiegeld (96/24 uur, 3 eenheden, gewicht 0,5). *E3:* allebei.
  - *E4:* trend in beide richtingen op zeven andere markten (US100, US500, EURUSD, USDJPY, GBPJPY, zilver, olie; 96/24 uur, 3 eenheden, gewicht 0,4), zoals CTAG in ronde 106.
  - Elke versie *erbij* of als *wissel* (dan openen de longtrends op goud en BTC niet zolang 1.3 uit vorm is). Samen acht versies.
  - Per versie een eigen plan met drie pogingen (λ 0,05, laatste poging 0,05), geleerd zonder het testjaar en het jaar erna.
  - **Kiezen:** meeste geslaagde starts op 2018–2022, hoog en x3 samen. Alleen als dat beter is dan zonder (1.017) gaat de beste één keer naar 2023–2026.
  - **Overnemen als** alle drie metingen van 2023–2026 minstens gelijk zijn en het zwakste jaar op MT5 minstens 9 van 183 starts beter is.
- **F. Vier of vijf pogingen**, zelfde plan. Oude jaren eerst, dan 2023–2026.
- **G. Eenvoudig plan:** op de oude jaren was vast risico 1,25 keer zonder rem even goed als het berekende plan (533 en 498 tegen 528 en 489). Zelfde controle op 2023–2026, met de nadelen erbij.

**Vervolg H en I (vastgelegd vóór de uitkomst)**

Stand: E en D zijn afgewezen, de eenvoudige versie (vast risico 1,25 keer 1.3, geen rem, na verlies de volgende dag opnieuw) haalt met hoogstens vijf pogingen 90/89/100/70% op MT5. In de zwakke periode van 2026 verdient niets in 1.3, dus daar helpt alleen iets dat los staat van goud en BTC.

- **H. Tweede rekening met andere markten, ook met herstart.** Alleen meten: Cas heeft geen ja gezegd op rekeningen naast elkaar. Er staat nooit een tegengestelde positie open, omdat de markten verschillen. Regel zonder afstelling gelijk aan het BTC-deel van 1.3 (96 uur in, 24 uur uit, stop 3 ATR, 3 eenheden), risico 0,90% per trade, open risico hoogstens 4,5%, hoogstens drie pogingen, geen rem.
  - *H1:* US100 en US500, alleen koop. *H2:* zelfde, beide kanten. *H3:* EURUSD, USDJPY en GBPJPY, beide kanten. *H4:* alle vijf plus olie, beide kanten.
  - Geslaagd = minstens één van de twee rekeningen haalt beide fases binnen 90 dagen na dezelfde start. Rekening 1 is de eenvoudige versie met drie pogingen.
  - **Kiezen:** meeste geslaagde starts samen met rekening 1 op 2018–2022, hoog en x3 samen. Alleen de beste gaat één keer naar 2023–2026.
  - **Doel gehaald als** elk jaar op MT5 hoog minstens 85% haalt. Erbij: x3, OANDA, aantal rekeningen en kosten, en dezelfde uitgave aan extra pogingen op rekening 1.
- **I. Grens per idee en echte wachttijd** op de eenvoudige versie: hoogstens 2% per idee, en 2 dagen controle tussen de fases. FTMO kijkt daar na het slagen naar.

**Vervolg J (vastgelegd vóór de uitkomst): beter binnen één rekening**

Uitgangspunt is de eenvoudige versie met hoogstens vijf pogingen (oude jaren 590 en 557, samen 1.147).

- *J1, meer markten in dezelfde rekening:* US100 en US500, of EURUSD, USDJPY en GBPJPY, of alle vijf plus olie. Beide kanten, 96/24 uur, 3 eenheden, gewicht 0,3 of 0,6. Zes versies.
- *J2, lager risico in fase 2:* 0,4, 0,6 of 0,8 keer het risico van fase 1 (nu gelijk).
- **Kiezen** op 2018–2022, hoog en x3 samen, per groep de beste. Alleen als die minstens 30 starts (van 1.830) beter is dan 1.147 gaat hij één keer naar 2023–2026. **Overnemen als** alle drie metingen minstens gelijk zijn en het zwakste jaar op MT5 minstens 9 starts beter is.

**Vervolg K (vastgelegd vóór de uitkomst): wat kost 85% in elk jaar?**

Twee rekeningen (rekening 1 met hoogstens vijf pogingen, indexen met hoogstens drie, 2% per idee, 2 dagen controle) halen op MT5 88/88/100/87%, maar bij kleine verschuivingen zakt het zwakste jaar tot 74%, en op x3 en OANDA blijft 2026 onder 85%. *K:* een derde rekening op valuta (H3, de enige kandidaat zonder overlap met de andere twee), zelfde regels. Vraag: haalt elk jaar dan op alle drie metingen 85%, en hoeveel challenges koop je daarvoor? Alleen meten.

### Uitkomsten ronde 107

Alle cijfers, commando's en afgevallen versies staan in `info/ronde107-herstart.txt`. Tabellen: geslaagde starts binnen 90 dagen van 183 per jaar, MT5, hoge kosten.

**Kern: na een verloren rekening meteen een nieuwe challenge kopen**

| Jaar | Voorheen (1.3, één challenge) | Nieuw (herstart, hoogstens 5) | Nieuw, met FTMO-regels van nu | Percentage (met FTMO-regels) |
|---|---|---|---|---|
| 2023 | 75 (41%) | 164 (90%) | 153 | 84% |
| 2024 | 81 (44%) | 163 (89%) | 155 | 85% |
| 2025 | 151 (83%) | 183 (100%) | 183 | 100% |
| 2026 | 78 (43%) | 129 (70%) | 128 | 70% |

- *Regel:* signalen en markten van 1.3, vast risico 1,25 keer 1.3 (goudtrend 0,875%, Azië 0,90%, BTC 0,625% per trade), plafond open risico 4,5%, geen rem en geen filter. Rekening kwijt: de volgende dag een nieuwe, nooit twee tegelijk. "FTMO-regels van nu" = hoogstens 2% verlies per idee en 2 dagen controle tussen fase 1 en 2.
- **Het doel is niet gehaald:** 2026 blijft op 70%. Streng geteld (vierde handelsdag ook binnen dag 90) is het 83/84/100/70%.
- **Prijs:** 46% van de eerste rekeningen gaat verloren, gemiddeld 1,8 challenges per start (ongeveer €160 bij €89 per stuk, hoogstens €445). Kans naar het maximum aantal challenges (met FTMO-regels): 1 → 53%, 2 → 76%, 3 → 81%, 4 → 83%, 5 → 85%. Bij één challenge is dit dus niet beter dan 1.3, dat bijna nooit een rekening verliest en binnen een jaar op 81% komt.
- **Andere metingen (met FTMO-regels, tegen 1.3 op dezelfde voorwaarden):** x3 77% tegen 40%, OANDA 77% tegen 38%, oude jaren 2018–2022 55% tegen 13% (40/80/76/59/19%). Zwakste oude jaar is 2022.
- **Praktijk (V27.46 nagebootst, 10.000 dollar):** 73% als het kantoor elke 5 minuten kijkt (79/57/96/59%), 83% als het meteen kijkt (89/82/100/60%). 1.3 zelf: 50% en 49%.
- **FTMO:** herhaald kopen met te groot risico keurt FTMO af ("account rolling", "one-sided bets") en het beoordeelt elke rekening apart. Zonder grens per idee zakt een idee bij deze versie in 61–81% van de starts onder −2%. Met 2% per idee kost dat bijna niets, met 1% per idee zakt de uitkomst naar 73%.

**A. FTMO-regels van nu op 1.3**

| Meting | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| 1.3 zoals hij is | 75 | 81 | 151 | 78 | 53% |
| 2 dagen controle tussen de fases | 62 | 73 | 148 | 66 | 48% |
| Hoogstens 2% per idee | 76 | 81 | 147 | 80 | 52% |
| Hoogstens 1% per idee | 78 | 77 | 112 | 67 | 46% |
| Swing van na 17 december (6% en 3%) | 50 | 57 | 90 | 77 | 37%, 30% kwijt |
| Marge van Swing (1:15, BTC 1:1) | 60 | 80 | 152 | 80 | 51% |
| Alles dicht voor het weekend | 68 | 83 | 140 | 68 | 49% |

- *Risico per idee bij 1.3:* het slechtste idee per start is meestal −1,3 tot −1,8%, op zijn diepst −3,4%. Een grens van 2% kost niets.
- **Rekeningtype: Standard, niet Swing.** De marge van Standard past (hoogste gebruik 78%); op Swing komt 1.3 in 38–81% van de starts boven 100%. De nieuwe Swing-voorwaarden (sinds 17 december 2026, in sommige landen) kosten 15 procentpunt. Eenmaal funded moet op Standard alles dicht voor het weekend: 1.0 gaat dan van gemiddeld 2,97% naar 2,79% per maand, 0% kwijt.

**B, D, E, J: afgewezen**

- *B, BTC in een dalende fase:* op de oude jaren verslaat alleen "niets doen in de halveringsfase" (H0) 1.3, 304 tegen 295 starts. Op 2023–2026 slechter: 378/346/317 tegen 385/352/317, en 2026 gaat van 78 naar 68. Short in die fase, on-chain, sentiment en stablecoins zijn op de oude jaren al slechter.
- *D, indexen met cijfers uit de optiemarkt:* beste Sharpe 0,36 (DIX), nodig was 1.
- *E, de andere kant op als 1.3 uit vorm is:* beste op de oude jaren is BTC-short erbij (1.099 tegen 1.017). Op 2023–2026 596/575/545 tegen 595/559/550: OANDA lager en het zwakste jaar maar 5 starts beter. Goud-short verliest ook als 1.3 uit vorm is. E4 is gedraaid zonder zilver, want daarvan zijn er geen 5-minutenkoersen vóór 2023.
- *J, meer markten in dezelfde rekening:* valuta erbij (gewicht 0,3) was op de oude jaren veel beter (1.381 tegen 1.147) en op 2023–2026 slechter op alle drie metingen (581/526/588 tegen 639/608/592). Lager risico in fase 2 is op de oude jaren al slechter.

**C, F, G: berekend plan tegen vast risico**

- Gekozen op de oude jaren: λ 0,05 en laatste poging 0,05. Drie pogingen met dat plan: 140/162/183/110 (77/89/100/60%), x3 559, OANDA 550. Zinvol volgens de eis vooraf: het zwakste jaar is 15 procentpunt beter dan de beste versie met één poging (60% tegen 45%), en alle vijf metingen zijn beter. Vier en vijf pogingen: 609 en 621.
- Vast risico zonder rem is even goed en veel eenvoudiger: drie, vier en vijf pogingen 609, 629 en 639. Daarom is dat de gekozen versie. Meer dan vijf is niet gemeten.
- Andersom geleerd (plan uit 2023–2026 op 2018–2022): 508 en 483 van 915 tegen 163 en 132 voor 1.3.

**H, K. Wat kost 85% in elk jaar?** (alleen gemeten; Cas heeft geen ja gezegd op rekeningen naast elkaar)

| Rekeningen (met FTMO-regels) | 2023 | 2024 | 2025 | 2026 | Samen | Challenges per start |
|---|---|---|---|---|---|---|
| 1: herstart, hoogstens 5 | 84% | 85% | 100% | 70% | 85% | 1,8 |
| 1 en 2: indexen erbij, hoogstens 3 | 88% | 88% | 100% | 87% | 91% | 4,2 |
| 1, 2 en 3: valuta erbij, hoogstens 3 | 89% | 90% | 100% | 90% | 92% | 6,7 |

- Minstens één rekening geslaagd. Op MT5 met hoge kosten haalt dit als eerste elk jaar 85%, maar op x3 blijft 2026 op 78 en 84%, en op OANDA op 63 en 73%. Bij kleine verschuivingen (grens per idee, wachttijd, risico) ligt het zwakste jaar van twee rekeningen op 74–87%.
- Rekening 2 en 3 slagen los maar in 39% en 33% van de starts en gaan in 32% en 60% helemaal verloren. Dat is vooral vaker loten kopen (samen ongeveer €370 en €595 per start), geen betere tactiek. **Niet aanbevolen.**

**Controle**

- Zonder nieuwe opties geeft de motor exact de oude uitkomsten: 25/27/51/26 en x3 18/25/49/25, funded 1.0 gelijk, en acht verschillende instellingen gelijk aan commit `31a42c6`.
- Het plan met één poging is cel voor cel gelijk aan ronde 103. De herstart is los nagerekend (`info/ronde107-keten.cjs`): 639, 614, 398 en 608, precies gelijk.
- Dagresultaten in blokken door elkaar geven 73% bij vijf pogingen (2023–2026) en 52% (2018–2022). Die benadering is te streng (op dezelfde startdagen 70% waar de motor 87% geeft), maar laat zien dat 85% ook geluk met de volgorde bevat.
- Kantoor en EA zijn niet gewijzigd; alle 16 ketentests en 76/76 pariteit zijn goed.

**Besluit:** niets ingebouwd en 1.3 op de demo blijft zoals hij is. De herstart is alleen zinnig voor wie vooraf geld opzijzet voor meerdere challenges; bouwen kan alleen na een duidelijk ja van Cas, als aparte tactiek met een grens van 2% per idee.

## Ronde 108: TVW-ORB, opening range breakout op M15 (Claude)

**Vraag van Cas:** bouw, test en integreer "Team van Wijk – Opening Range Breakout M15" (TVW-ORB, naar Tom Hougaard) op XAUUSD: eerste twee M15-kaarsen van een sessie vormen de range, instap na een M15-slot buiten de range, stop aan de andere kant.

**Opzet, vastgelegd vóór de uitkomst (23 december 2026)**

*Vooraf bekend, dus niet blind:* ronde 104 vond voor ORB op goud 0 van 480 varianten die de eisen haalden (reeksen van 5–60 minuten, winstdoel 1,5R, 3R of dagslot). De beste (Londen, 30 minuten, veel volume, vasthouden tot dagslot) gaf op 2023–2026 +0,058R, met verlies in 2023 en 2024. Kleine vaste winstdoelen, ATR- en rangedoelen, tweede instap, retest, break-even, trailing en deelwinst zijn nog nooit gemeten.

*Koersen (gecontroleerd vóór deze opzet)*

| Bron | Periode | Gebruik |
|---|---|---|
| OANDA M5 (middenkoers, 1.476.729 balken) | 2006 – 11 dec 2026 | training en validatie 2007–2022, controle 2023–2026 |
| Echte ticks bied en laat (286,8 miljoen; Hugging Face `CarlosSilva1/xauusd-ticks`, CC-BY 4.0) | 24 mei 2021 – 22 mei 2026 | vijf jaar tickproef, uitvoering, sluitvolgorde |
| MT5-export van Cas, M5 met spread (281.338 balken) | 3 jan 2023 – 18 dec 2026 | testperiode, echte brokerspread |
| Nieuws: Forex Factory (MIT) en de officiële Amerikaanse publicatietijden (XOOMAR, publiek domein) | 2007 – 7 apr 2025, en 2026 | nieuwsfilter |

- Klok: tickkaarsen en MT5-kaarsen vallen in alle seizoenen samen (correlatie 0,99, verschuiving 0). Per sessie heeft 98–99% van de werkdagen beide openingskaarsen; de rest zijn feestdagen.
- **Ontbreekt:** echte spread vóór mei 2021 (dan 0,004% van de prijs, zoals de broker nu rekent), nieuws van 8 april tot en met december 2025 (alleen de Fed-besluiten zijn er), echte ordervertraging van de broker, en ticks na 22 mei 2026.

*Regels*

- **Sessies** in plaatselijke tijd met eigen zomertijd: Azië 09:00–17:00 Tokio, Londen 08:00–16:30, New York 08:00–17:00, beurs 09:30–16:00 New York. Start ook 60 en 30 minuten eerder en later. Samen 20 sessies.
- **Range:** hoogste en laagste bied van de kaarsen op opening en opening + 15 minuten. Ontbreekt er één, dan geen sessie. Daarna ligt hij vast.
- **Instap:** eerste latere M15-kaars die vóór het sessie-einde buiten de range sluit. Uitvoering op de eerste tick daarna (tickproef: minstens 200 ms na die tick; stresstest 1 seconde). BUY op laat, SELL op bied. Stop op de andere kant van de range. Eén trade per sessie en één positie tegelijk per sessie; een open positie loopt anders gewoon door, ook 's nachts en in het weekend, met nachtrente.
- **Winstdoel, 19 versies:** $1, 2, 3, 5, 7,50, 10 (A), 15 (B), 20 (C); 0,5, 1 (D), 1,5, 2 en 3 keer het risico; 1, 2 en 3 keer ATR(14, M15); 0,5, 1 en 2 keer de range. Prijsafstand in dollars per ounce, los van brokerpunten en ticks.
- **Kosten:** echt = spread van de broker, commissie 0,003%, slip 0,002% bij instap en stop, nachtrente 0,02% (BUY) en 0,005% (SELL), woensdag drie keer. Hoog = 1,6 keer en slip 0,006%. x3 = 2,5 keer en slip 0,01%. Bij de tickproef ook met de volledige spread uit het tickbestand ($0,31–1,12).
- **Raken stop en doel dezelfde balk, dan telt de stop.**
- **Inzet:** 0,10, 0,25, 0,50, 0,75 en 1,00% van het vermogen van dat moment, op 10.000 dollar, commissie meegeteld in het risico, hele stappen van 0,01 lot naar beneden. Past 0,01 lot niet, dan geen trade. Boven 0,90% is alleen onderzoek.

*Perioden:* training 2007–2018, validatie 2019–2022, test 2023–2026. Kiezen mag alleen op training, en validatie beslist over doorgaan. Alle jaren worden getoond, maar 2023–2026 mag geen keuze veranderen.

*Stappen*

1. **Basis:** 20 sessies × 19 winstdoelen = 380 varianten, zonder filter. Daarna dezelfde 380 met een tweede instap: alleen na een trade die op de stop eindigde, in dezelfde sessie, na een nieuw M15-slot buiten de range.
2. **Filters, elk apart** op de vier sessies met de gewone starttijd en alle 19 doelen (76 combinaties per filter): EMA50/EMA200 op M15; ATR boven of onder zijn gemiddelde van 20 dagen; volume minstens 1 of 1,5 keer het gemiddelde van 20 kaarsen; range minstens 0,75 keer of hoogstens 1,5 keer de mediaan van 20 sessies; spread hoogstens 1,5 keer de mediaan; geen instap van 30 minuten voor tot 30 minuten na belangrijk Amerikaans nieuws; minstens 25% of 50% van de uitbraakkaars buiten de range; retest (limiet op de rand); H1- of H4-slot aan de goede kant van EMA50; break-even op 0,5R of 1R; trailing 1R (vanaf 1R) of 2 keer ATR; helft dicht op 1R; alles dicht op het sessie-einde.
   - **Een filter helpt als** het gemiddelde resultaat per trade (R, hoge kosten) over de 76 combinaties beter wordt in training én validatie, in minstens 3 van de 4 sessies in beide perioden, en de ondergrens van 99% (blokken van maanden) in training boven nul ligt. Alleen die filters komen in de verbeterde variant.
   - Spread kan pas vanaf 2021 gemeten worden. Dat filter kan dus niet slagen en blijft hoogstens een veiligheid.
3. **Verbeterde variant:** per sessie de hoogste t-waarde op training (hoge kosten, minstens 300 trades) over starttijden en doelen, met en zonder de geslaagde filters.
4. **Toeval:** de beste van alle varianten moet de beste van evenveel varianten zonder voorspellende waarde verslaan (maanden opnieuw getrokken, 95%).
5. **Walk-forward** 2010–2026: elk jaar de beste variant van de drie jaar ervoor, daarna een jaar handelen.
6. **Monte Carlo:** 10.000 jaren uit blokken trades, kans op 5, 10 en 20% terugval per risico.
7. **Ticks:** alle basisvarianten op vijf jaar ticks, naast dezelfde jaren op M5.
8. **Doelen:** 5% per maand, terugval onder 5 en 20%, regel van 15% per dag, FTMO 2-Step binnen 90 dagen, alleen en naast 1.3.

*Eisen*

- **Goed genoeg voor eigen geld of een challenge** alleen als: training t ≥ 3 bij hoge kosten, beter dan toeval, validatie positief bij hoge kosten met winstfactor ≥ 1,10, test in elk jaar positief bij echte kosten en samen positief bij hoge kosten, en op ticks hoogstens 0,03R per trade slechter dan op M5.
- **Naast 1.3** alleen als alle vier de jaren minstens evenveel geslaagde starts houden en het totaal beter wordt.
- Haalt niets de eisen, dan wordt de strategie toch gebouwd zoals gevraagd (EA, dashboard, brein), standaard uit en alleen voor een demorekening, en staat de uitkomst er eerlijk bij.
- **Onafhankelijke controle:** een tweede, los geschreven motor moet dezelfde trades geven.

**Tussenstand en vervolg (vastgelegd vóór de uitkomst van de combinaties)**

Stand: twee los geschreven motoren geven op 1,2 miljoen trades dezelfde uitkomst (5 afrondingen op precies de stop). Zonder kosten staat de basis gemiddeld op +0,017R (training), −0,004R (validatie) en −0,001R (test); met echte kosten op −0,027, −0,051 en −0,039R. Geen enkel filter haalt de eis van stap 2. H4-trend haalt training wel, maar in de validatie maar 2 van de 4 sessies. EMA50/200 en H1-trend zijn in alle perioden iets beter (+0,02 tot +0,03R), maar de ondergrens van 99% ligt onder nul.

- **Stap 3b, combinaties zoals het brein ze ook zoekt:** elke deelverzameling van {EMA50/200, H1-trend, H4-trend} samen met elke deelverzameling van {minstens 25% buiten, volume minstens 1,5 keer, ATR hoog}, dus 64 combinaties, met en zonder sluiten op het sessie-einde, op alle 380 basisvarianten. Samen 48.640 varianten.
- **Kiezen** alleen op training bij hoge kosten: t ≥ 3 en minstens 300 trades. Daarna validatie bij hoge kosten positief met winstfactor ≥ 1,10. Wat overblijft gaat één keer naar 2023–2026.
- **Toeval:** dezelfde toets als stap 4, nu over alle 48.640 varianten samen. Omdat dit een vervolg is op wat de filters lieten zien, telt een goede uitkomst alleen als hij ook deze toets haalt.

### Uitkomst ronde 108: gebouwd zoals gevraagd, afgewezen voor eigen geld en challenge

Volledig rapport met alle tabellen: [`orb/RAPPORT.md`](orb/RAPPORT.md). Cijfers per instelling: `orb/uitkomst/*.csv`.

| Stap | Uitkomst | Haalt de eis |
|---|---|---|
| Basis, 380 varianten | echte kosten −0,027 / −0,051 / −0,039R (training / validatie / test); hoogste t op training 2,5; toeval geeft in 52% zo'n beste | nee |
| Tweede instap | −0,006 / −0,005 / −0,003R erbij | nee |
| 20 filters | geen enkele haalt de eis; EMA50/200, H1 en H4 schelen +0,002 tot +0,033R | nee |
| 48.640 combinaties | 22 met t ≥ 3, geen daarvan haalt de validatie; beste t 3,82, toeval 18% | nee |
| Walk-forward 2010–2026 | alle sessies −0,065R (hoog −0,106R), 7 van 17 jaren in de plus | nee |
| Echte ticks, vijf jaar | −0,044R tegen −0,041R op M5 | ja |
| Naast 1.3, 90 dagen | 47–49% in plaats van 53%; 2023 zakt van 75 naar 49–60 van de 183 | nee |

- **Beste instelling:** Azië een uur later, doel $20. De enige van 380 die bij echte kosten in alle drie de perioden boven nul blijft, maar bij hoge kosten verlies in de validatie, verlies in 2023 en op ticks −4% in vijf jaar bij 0,50% risico.
- **Gebouwd (V27.47):** losse EA `../kantoor/TVW-ORB.mq5` (alleen demo, standaard meekijken), kopje ORB, register van 25.286 uitbraken en een brein dat eigen regels toetst. Tien regels lopen in proef op nieuwe uitbraken, nul gevalideerd.
- **Controle:** twee motoren gelijk op 1,2 miljoen trades; de echte EA-code gelijk aan het onderzoek op vijf jaar ticks, ook in de stand van de Strategietester van MT5; EA en kantoor gelijk op 17.916 momenten; het brein vindt een ingebouwd nep-voordeel en keurt op puur toeval niets goed (24 regels, vier proeven van vijf jaar).
- **Niet herhalen:** ORB op goud met M15-slot, stop op de andere kant en vaste, RR-, ATR- of rangedoelen, met of zonder deze filters. Nieuwe uitbraken beoordeelt het brein zelf.

## Ronde 109: mini-scalps met een dagdoel en vier nieuwe informatiebronnen (Claude)

**Vraag van Cas:** "Ga door met verbeteren tot elk jaar 85% in 90 dagen. Al zijn het mini scalps trades bijvoorbeeld 0.5% per dag. Of wat anders kijk echt overal naar."

**Wat er nodig is:** 1.3 heeft per jaar een Sharpe (winst gedeeld door schommeling) van 1,3 tot 3,1. Voor 85% binnen 90 dagen is ongeveer 3,5 nodig met het best mogelijke risicoplan, en 5 met vast risico. Dat vraagt een nieuwe winstbron die los staat van goud en BTC.

**Nieuw, nooit eerder getoetst**

| Bron | Wat | Kiezen | Controle |
|---|---|---|---|
| Echte goudtikken (`CarlosSilva1/xauusd-ticks`), 287 miljoen | mini-scalps van minuten, nieuws in de eerste seconden | mei 2021 – 2022 | 2023 – mei 2026 |
| Nasdaq- en S&P-future per minuut (`syncster-data`) | mini-scalps op US100 | mei 2016 – 2022 | 2023 – okt 2026 |
| Minuutkoersen van losse Amerikaanse aandelen (`syncster-data`) | marktbreedte voor de indexen; 45 aandelen die FTMO aanbiedt | 2016 – 2022 | 2023 – okt 2026 |
| Optiestromen per 5 minuten, koop- en verkoopkant (`syncster-data`) | SPY, QQQ, IWM vanaf 2014, GLD en aandelen vanaf okt 2021 | t/m 2022 | 2023 – okt 2026 |
| Stand van de optiehandelaren (GEX, SqueezeMetrics) samen met dagregels | alleen handelen op dagen dat zij beweging versterken of dempen | 2011 – 2022 | 2023 – 2026 |

Voorwaarden van `syncster-data`: vrij voor onderzoek, geen garantie op juistheid. Ruwe koersen komen niet in de repo.

**Kosten bij FTMO, nagezocht op 23 december 2026:** goud spread 47–54 cent plus 0,0014% commissie, US100 1,8–1,95 punt zonder commissie, valuta $5 per lot, crypto 0,065%, aandelen 0,004% met hefboom 1:3,33 en handel van 09:35 tot 16:00 New York. De spread op aandelen is niet openbaar; andere CFD-aanbieders rekenen 4 tot 6 basispunt (bp = 0,01%) op grote namen.

| Heen en terug, in bp | echt | hoog | x3 |
|---|---|---|---|
| Goud | 1,5 | 2,5 | 4,0 |
| US100 | 1,1 | 2,2 | 3,3 |
| US500 | 1,3 | 2,6 | 3,9 |
| Aandelen (spread geschat op 3 bp) | 3,8 | 7,6 | 11,4 |

**Onderdelen, vastgelegd vóór de uitkomst**

- **A. Mini-scalps met een klein dagdoel**, goud op tikken en US100 per minuut. Elke minuut een beslissing, instap op de eerstvolgende tik (goud 250 ms later) of de volgende minuut. Maat = gemiddelde kwartierbeweging van de laatste 24 uur. Acht soorten: meegaan met een stoot, ertegenin, terugval in de trend, uitbraak uit het laatste uur, mislukte uitbraak, terug naar het daggemiddelde (VWAP), tikdruk mee en tikdruk tegen. Per soort: hele dag, Azië, Londen en New York; doel en stop 0,5/0,5, 0,5/1, 0,5/2, 1/0,5, 1/1, 2/1 keer de maat; hoogstens een uur vasthouden.
  - *Leermodel:* beslisbomen die uit alle kenmerken samen de opbrengst na kosten voorspellen en alleen handelen als die boven nul ligt. Geleerd op eerdere jaren.
  - *Dagdoel:* stoppen bij +0,5% op de dag of bij −0,5%. Altijd ook zonder dagdoel, zodat te zien is wat het dagdoel zelf doet.
- **B. Nieuws in de eerste seconden:** op 08:30, 10:00 en 14:00 New York kijken of goud in 5, 15 of 60 seconden meer dan 0,5 of 1 keer de maat beweegt; dan mee of tegen, stop op de koers van vóór het nieuws, 5, 15 of 60 minuten vasthouden. Extra kosten 2 bp, want het tickbestand laat geen bredere spread bij nieuws zien.
- **C. Eén leermodel over 24 markten** (5 minuten, vanaf 2005): elke markt krijgt ook de koersen van de andere markten als kenmerk. Voorspelt het komende uur, vier uur en de rest van de dag; handelt alleen als de verwachting groter is dan de kosten. Elk jaar geleerd op eerdere jaren, toetsjaren 2010–2022 om te kiezen.
- **D. Marktbreedte:** hoeveel van de aandelen in S&P 500 en Nasdaq-100 stijgen, gewone tegenover gewogen gemiddelde, nieuwe dagtoppen en -bodems, volume omhoog tegenover omlaag. Voorspelt US100 en US500 het komende halfuur, uur en tot het slot.
- **E. Optiestromen:** netto agressief gekochte calls min puts, gemeten over 30 minuten, de dag en vijf dagen, en het deel dat niet door de koers zelf verklaard wordt. SPY/QQQ voor de indexen, GLD voor goud, eigen opties voor losse aandelen. Horizon: een uur, tot het slot, een en vijf dagen.
- **F. Losse aandelen bij FTMO.**
  - *F1:* uitbraak uit de eerste 5 minuten op dagen met uitzonderlijk volume (Zarattini, Barbon en Aziz, 2024): richting van de eerste kaars, stop 10% van de gemiddelde dagbeweging, dicht op het slot, alleen de aandelen met het hoogste volume van die ochtend ten opzichte van 14 dagen. Buren: 15 en 30 minuten, stop 5 en 20%, volume 1, 2 en 3 keer.
  - *F2:* ruiszone (ronde 99) per aandeel. *F3:* opening ver van het slot van gisteren, mee en tegen. *F4:* tegen de sterkste en zwakste aandelen van de dag in (terugkeer), marktneutraal, binnen de dag en één nacht.
  - De lijst is van nu en bevat dus winnaars van de laatste jaren. Daarom telt een regel alleen als koop én verkoop apart verdienen.
- **G. Dagregels met de stand van de optiehandelaren:** ruiszone, openingsgat en laatste halfuur op US500, US100, US30 en US2000, apart voor dagen met lage en hoge GEX van gisteren (laagste en hoogste derde van het afgelopen jaar). Theorie: bij lage GEX lopen bewegingen door, bij hoge GEX veren ze terug (Baltussen e.a., 2021). Dus mee bij laag, tegen bij hoog.

**Eisen (gelijk voor alle onderdelen)**

1. *Kiezen:* t minstens 3 bij hoge kosten op de kiesjaren, beide helften positief, positief bij x3, en de buren ook positief. Het beste vakje telt alleen als het gebied eromheen goed is.
2. *Controle, één keer:* 2023–2026 positief bij hoog en x3, t minstens 1,65, en minstens drie van de vier jaren positief.
3. *Naast 1.3* (183 starts per jaar, 90 dagen, beide fases): het zwakste jaar minstens 9 starts beter, geen jaar meer dan 9 starts slechter, en x3 in totaal niet lager. **Doel gehaald** als elk jaar 85% haalt.
4. Wat de kiesjaren niet haalt, wordt niet alsnog op de controlejaren uitgekozen. Bij elk onderdeel staat hoeveel er getoetst is.

### Tussenstand ronde 109 op de kiesjaren, en vervolg vastgelegd vóór de uitkomst

| Onderdeel | Getoetst | Beste op de kiesjaren | Haalt de eis |
|---|---|---|---|
| A. Mini-scalps goud, 82,5 miljoen tikken | 367 varianten | bruto +0,2 bp (t 3,0) tegen 1,5 bp kosten; 0 van 367 positief na echte kosten | nee |
| A. Mini-scalps US100, per minuut | 336 varianten | bruto +0,2 bp (t 4,8) tegen 1,1 bp; 0 van 336 positief na echte kosten | nee |
| A. Leermodel scalps | 3 horizonnen per markt | goud niets; US100 15 minuten bruto +0,74 bp (t 4,7), na kosten −0,36 | nee |
| A. Dagdoel +0,5% | 6 regels, 3 dagstops | haalt het dagdoel op hooguit 39% van de dagen en verliest gemiddeld elke dag; het dagdoel zelf voegt niets toe | nee |
| B. Nieuws in de eerste seconden | 144 varianten | t bruto 1,7 | nee |
| D. Marktbreedte | 120 metingen | koopvolume laatste uur → US100 tot slot +7,4 bp (t 3,5), na hoge kosten t 2,5 | nee, wel bruikbaar als kenmerk |
| E. Optiestromen SPY/QQQ/IWM/DIA | 320 metingen | gekochte calls min puts laatste halfuur → US100 een uur: +2,9 bp (t 4,8), na echte kosten +1,8, na hoge +0,7 | nee, wel bruikbaar als kenmerk |
| F1–F3. Aandelen: volume-uitbraak, ruiszone, gat | 21 regels | bruto hooguit 5 bp tegen 3,8 tot 7,6 bp kosten | nee |
| F4. Sterkste tegen zwakste aandelen | 337 combinaties | sterkste blijft 's nachts sterk: +10 bp per been (t 6,4); zonder GME, MSTR, TSLA, AMD en NVDA +5,5 bp | nee |
| G. Dagregels bij lage/hoge GEX | 132 metingen | hoogste t 2,8, niet volgens de theorie | nee |

**Rode draad:** op de Nasdaq zit wel informatie (koopvolume, optiestromen, korte beweging), maar per trade 1 tot 7 bp. De spread van FTMO op CFD's eet dat op.

**Nieuw gevonden: FTMO Futures** (sinds augustus 2026, nagezocht op 23 december 2026). Eén fase, geen tijdslimiet, bots toegestaan. Pro 50K: doel $3.000 (6%), verlies hooguit $3.000 onder de hoogste dagstand (schuift mee tot de beginstand), dagverlies $1.000 (2%), beste dag hooguit 50% van de winst, $139 per maand. Growth 50K: doel 6%, verlies 4%, geen dagverlies, beste dag 40%. Alles dicht vóór 16:10 New York. Commissie per kant $0,50 (mini) of $0,20 (micro) plus beurskosten. Niet via MT5.

| Heen en terug, in bp | echt | hoog | x3 |
|---|---|---|---|
| MNQ (micro Nasdaq, $50.000 per contract) | 0,33 | 0,66 | 1,0 |
| MES (micro S&P, $34.000 per contract) | 0,7 | 1,2 | 2,0 |

**C2. Alles samen in één model voor Nasdaq en S&P 500**
- Beslissen elk kwartier van 09:45 tot 15:45 New York, alles dicht om 16:00. Kenmerken: koers van beide indexen, tien andere markten, marktbreedte, optiestromen van SPY, QQQ en IWM, GEX, VIX en tijd.
- Voorspelt de beweging over 30 minuten, 60 minuten en tot het slot. Twee leermethodes (lineair met rem, beslisbomen) en hun gemiddelde. Positie naar verhouding van de voorspelling, hoogstens 1 keer; kosten alleen over de verandering.
- Elk jaar geleerd op alleen eerdere jaren. Kiezen op 2018–2022, controle op 2023–2026 met dezelfde instellingen. Drie horizonnen × drie modellen × twee markten = 18 varianten, en hun gemiddelde.
- Eis voor de 2-Step gelijk aan hierboven, met CFD-kosten. Eis voor futures: dezelfde, met futures-kosten.

**H. De andere weg: haalt een vaste regel FTMO Futures in elk jaar in 85% van de starts binnen 90 dagen?**
- H1: het model van C2 op MNQ en MES, met hele contracten.
- H2: goud en BTC van 1.3, elke dag dicht om 16:00 en weer open om 18:00 New York, met kosten van MGC en MBT.
- Meten: 183 starts per jaar, regels van Pro 50K en Growth 50K. Risico gekozen op de jaren t/m 2022 (H2: op 2007–2022), daarna één controle op 2023–2026.

### Tweede tussenstand ronde 109, en uitwerking van C en H (vastgelegd vóór de uitkomst)

- **C2 afgewezen.** Beste van 18 varianten: Nasdaq, 30 minuten, lineair en bomen samen. Sharpe bruto 1,60, met futures-kosten 1,31 (echt) en 1,03 (hoog, t 2,3), met CFD-kosten 0,65 (echt) en −0,28 (hoog). S&P 500 niets. Nodig was t 3, dus geen controle op 2023–2026 en H1 vervalt.
- **E, rest: GLD-opties op goud** (80 metingen, okt 2021 – 2022). Zelfde richting als bij de Nasdaq: gekochte calls min puts laatste halfuur → goud een uur +1,2 bp (t 2,5), onder de kosten van 1,5 bp. Afgewezen.
- **C, uitwerking.** 24 markten en goud op een vast rooster, elk heel uur een beslissing als de markt open is. Kenmerken: eigen beweging van 5 minuten tot 91 dagen, plaats in de bandbreedte, drukte, zelfde uur in de laatste 20 en 60 dagen, de beweging van negen leidende markten, de eigen groep en het verschil daarmee. Doel: beweging over 1 uur, 4 uur en tot 17:00 New York, gedeeld door de eigen schommeling.
  - Drie modellen: lineair met sterke rem per groep, beslisbomen over alle markten samen, en hun gemiddelde. Telkens geleerd op alle eerdere jaren (blokken 2010–11, 2012–13, … 2022).
  - Instappen als de verwachting groter is dan 1 of 2 keer de hoge kosten; vasthouden tot de termijn na het laatste signaal voorbij is of het signaal omdraait; gelijk risico per markt. 3 termijnen × 3 modellen × 2 drempels = 18 varianten. Kosten per markt uit `breed/markt.py`. Eisen zoals bovenaan ronde 109.
- **H2 en H3, uitwerking: 1.3 op FTMO Futures.** Nieuw nagezocht: Nederland mag meedoen, er is geen minimum aantal handelsdagen, en een verloren rekening mag je zonder maximum herstarten ("Account Reset", $129 bij Pro 50K; "There is no limit on the number of resets"). Bij de 2-Step keurt FTMO herhaald opnieuw kopen juist af (ronde 107). *(Klopt niet helemaal, zie de correctie bij de uitkomst.)*
  - Zelfde signalen, stops en plafond als 1.3. Alles dicht om 16:00 New York en, als de trade van 1.3 dan nog loopt, weer open om 18:00. Geen posities in het weekend. Hele contracten MGC (10 ounce) en MBT (0,1 BTC).
  - Kosten heen en terug: MGC 1,1 / 2,2 / 3,3 bp, MBT 8 / 12 / 20 bp (echt / hoog / x3), dus ook bij elke dagsluiting.
  - Regels: doel 6%, verlies hooguit 6% (Pro 50K), 4,5% (Pro 100K), 4% (Pro 150K, Growth 50K) onder de hoogste dagstand tot de beginstand, dagverlies 2 / 1,5 / 1,33% bij Pro, beste dag hooguit 50% (Pro) of 40% (Growth) van de winst.
  - *H2:* één rekening. *H3:* na een verloren rekening de volgende handelsdag een herstart, hoogstens 2, 3, 5 of 8 rekeningen in dezelfde 90 dagen.
  - **Kiezen op 2018–2022, hoge kosten:** rekeningsoort, risico (0,2 tot 1 keer 1.3) en wel of geen halvering als 1.3 uit vorm is. Meeste geslaagde starts. Daarna één keer naar 2023–2026 op MT5 hoog, MT5 x3 en OANDA hoog. **Doel gehaald** als elk jaar op MT5 hoog 85% haalt.
  - Eerlijk erbij: een grove schatting met dagresultaten van 2023–2026 is al gezien voor H2 (één rekening, zonder dagsluiting en contracten): zwakste jaar 40–44%, dus niet beter dan de 2-Step. H3 is nog niet bekeken.

### Uitkomst ronde 109: doel niet gehaald, niets ingebouwd

**Wat er nog bij kwam op de kiesjaren**

| Onderdeel | Getoetst | Beste op de kiesjaren | Haalt de eis |
|---|---|---|---|
| C. Eén leermodel, 24 markten en goud (2,86 miljoen uurmomenten, 66 kenmerken, 2010–2022) | 18 varianten | tot het slot, beide modellen samen, drempel 2: Sharpe bruto 0,83, echt 0,47, hoog 0,12 (t 0,4), x3 −0,23. Hoogste bruto 1,34, hoogste na echte kosten 0,60 | nee |
| C2b. Nasdaq-model van C2, alleen instappen als de verwachting groter is dan 1 of 2 keer de kosten | 72 varianten | CFD t 0,7 (Sharpe hoog 0,30); futures t 2,2 (Sharpe hoog 0,97) | nee |
| E. Opties van 30 losse aandelen op het aandeel zelf, marktneutraal | 492 metingen | hoogste t 2,6 (+14 bp per been, een nacht en een dag); geen enkele boven 3, bij toeval 1,3 verwacht | nee |
| H. 1.3 op FTMO Futures | 84 instellingen × 5 maxima | zie hieronder | nee |

Niets haalt eis 1. Er is dus geen kandidaat voor de toets naast 1.3.

**De vraag van Cas: elke dag 0,5% met mini-scalps**

- Geen van de 703 regels en geen leermodel verdient na echte kosten. Per trade blijft bruto 0,2 bp (regels) tot 0,7 bp (leermodel) over; de kosten zijn 1,1 tot 1,5 bp.
- Met een dagdoel van +0,5% en een dagstop is het doel hooguit op 39% van de dagen gehaald. De andere dagen kosten meer: −1,9 tot −12% per maand. Geen enkele start haalt beide fases.

**H. 1.3 op FTMO Futures** (gekozen op 2018–2022, daarna één keer 2023–2026; 183 starts per jaar, MT5 hoog)

| Hoogstens zoveel rekeningen | Gekozen instelling | 2023 | 2024 | 2025 | 2026 | Samen | Rekeningen per start |
|---|---|---|---|---|---|---|---|
| 1 | Pro 50K, 0,4 × 1.3, halveren uit vorm | 100 | 72 | 112 | 77 | 49% | 1,0 |
| 2 | Growth 50K, 0,5 ×, halveren uit vorm | 101 | 126 | 166 | 84 | 65% | 1,5 |
| 3 | Growth 50K, 1 × | 93 | 117 | 134 | 99 | 61% | 2,2 |
| 5 | Growth 50K, 1 × | 116 | 145 | 160 | 117 | 73% | 3,0 |
| 8 | Pro 50K, 1 × | 84 | 150 | 170 | 148 | 75% | 4,4 |
| *1.3 op de 2-Step, 1 rekening* | | 75 | 81 | 151 | 78 | 53% | 1,0 |

- Zwakste jaar bij x3: 64/77/85/102/49, bij OANDA hoog: 56/68/51/76/91. Geen instelling komt in elk jaar in de buurt van 156 (85%).
- De dagsluiting om 16:00 kost ongeveer een kwart van de winst van 1.3 (2018–2022, vast saldo: 208 wordt 155 punten), nog vóór de kosten. Alleen hele contracten mogen kopen kost op 2023–2026 niets (361 tegen 336 met gedeelde contracten) en op 2018–2022 wel iets (263 tegen 348 van de 915).
- Losse narekening in Python van één rekening: 100/72/112/77, precies gelijk (`mini/h_na.py`).
- **Correctie op het plan hierboven:** losse herstarts mogen bij FTMO Futures, maar de pagina met verboden handel noemt ook "account rolling", "overleveraging" en een ander risico in de evaluatie dan daarna. Een plan dat op steeds nieuwe rekeningen leunt, mag dus ook daar niet.

**Kosten van FTMO van nu: hoger dan ons "hoog" (belangrijk, nieuw)**

De goudspread van FTMO was op 21–23 december 2026 47 tot 55 cent (1,3–1,5 bp, propspread.com), tegen 7 tot 10 cent in de MT5-export van Cas. BTC kost 0,065% commissie heen en terug bij bijna geen spread. "Hoog" dekt dat niet. Nagerekend met `mini/firma.cjs` (goud 1,45 + 0,14 bp, BTC 0,5 + 6,5 bp, zelfde kosten in alle jaren):

| | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| 1.3 in 90 dagen, hoog (onze maatstaf, van 183) | 75 | 81 | 151 | 78 | 53% |
| 1.3, FTMO nu, weinig glijden | 78 | 77 | 137 | 78 | 51% |
| 1.3, FTMO nu, veel glijden | 63 | 76 | 136 | 78 | 48% |
| 1.3 met half Azië / zonder Azië, FTMO nu | 57 / 47 | 73 / 80 | 127 / 125 | 72 / 76 | 45% / 45% |
| Herstart van ronde 107, hoog | 153 | 155 | 183 | 128 | 85% |
| Herstart van ronde 107, FTMO nu | 160 | 133 | 182 | 113 | 80% |
| 1.2 binnen 1 jaar, hoog (van 61) | 56 | 61 | 61 | – | 97% |
| 1.2 binnen 1 jaar, FTMO nu | 56 | 44 | 61 | – | 88% |
| 1.0 funded, % per maand, hoog | 2,48 | 3,14 | 5,89 | 0,38 | 2,97 |
| 1.0 funded, % per maand, FTMO nu | 1,67 | 1,89 | 5,19 | 0,10 | 2,21 |

- Het zit in goud, niet in BTC. 1.2 binnen 1 jaar in 2024 (van 122 starts) per goudspread: 0,4 bp 122, 0,7 bp 120, 1,0 bp 98, 1,25 bp 89. **Onder ongeveer 26 cent (0,7 bp) werken 1.2 en 1.3 zoals getest.**
- Na anderhalf jaar haalt 1.2 in 2024 bij FTMO-kosten 53 van de 61. Verloren rekeningen: 0%.
- Beperking: een meting van drie dagen eind 2026, toegepast op alle jaren. Op een andere koersbron is de goudspread van 2023 tot 2025 in bp wel vrijwel gelijk gebleven (chartlabs.io).
- **Vanaf nu:** naast "hoog" ook altijd deze FTMO-kosten rekenen.

**Een andere firma met een lager doel?** Gemeten op de regels van FundingPips 2 Step Standard (8% + 5%, dagverlies 5%, verlies 10% vast, goud 1:30, crypto 1:2, goudspread 28–34 cent, crypto 0,04%, gerekend per kant), 1.3 ongewijzigd en geen instap als de marge op is:

| | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| Weinig glijden / veel glijden / x3 | 95 / 84 / 61 | 83 / 78 / 77 | 157 / 155 / 141 | 85 / 87 / 82 | 57% / 55% / 49% |
| Met de herstart van ronde 107 | 165 | 153 | 182 | 106 | 83% |

- Ongeveer 6 procentpunt beter dan FTMO nu, zwakste jaar 43–45%. Niet de oplossing, en na het slagen past 1.3 er slecht: geen posities 's nachts zonder de Swing-optie (goud dan 1:5), waarschuwing vanaf 1% verlies per idee, geen VPS.

**Waarom 85% in elk jaar niet lukt met wat er is**

- Nodig is een Sharpe van ongeveer 3,5 per jaar, ook met het best mogelijke risicoplan. 1.3 heeft er 1,3 / 2,1 / 3,1 / 1,3.
- Alle nieuwe bronnen samen leveren bij echte CFD-kosten hooguit 0,6 (24 markten) of 0,65 (Nasdaq) op. Los van 1.3 gerekend brengt dat het zwakste jaar van 1,3 naar ongeveer 1,6 (eigen schatting). Bij hoge kosten voegen ze niets toe.
- Er zit wel informatie in koopvolume, optiestromen en korte bewegingen van de Nasdaq, maar per trade 1 tot 7 bp. Met kosten van futures (0,3 bp) blijft er iets over (Sharpe 1,0 bij hoge kosten, t 2,3), met CFD-kosten niet. Voor FTMO Futures alleen is dat te weinig.

**Besluit:** niets ingebouwd, 1.3 op de demo blijft zoals hij is. Niet herhalen: mini-scalps en dagdoelen op goud of US100, nieuws in de eerste seconden, marktbreedte, optiestromen en GEX als losse regel, aandelen bij FTMO (volume-uitbraak, ruiszone, gat, sterk tegen zwak), één leermodel over alle markten, 1.3 op FTMO Futures, een firma met doel 8% + 5%.

**Reproduceren:** code in `mini/`. Zet `WERKMAP` op een map met `r109/ruw` (gehaald met `haal.sh`), `r109/k`, `r109/uit`, `r99/npz` (ronde 99), `r108/k` (ronde 108) en `hf/fut_NQ.parquet`; draai Python met `-I`. Volgorde: `lijst.py`, `haal.sh`, `knip.py`, `dagen.py`, `breedte.py`, dan per onderdeel A `mini.cpp`, `a1.py`–`a3.py`; B `b1.py`; C `c_rooster.py`, `c_ken.py`, `c_leer.py`, `c_uit.py 2010 2022`; C2 `c2_ken.py`, `c2_leer.py`, `c2_uit.py`, `c2b.py`; D `d1.py`; E `klok.py`, `e1.py`, `e2.py`, `e3.py 20211004 20221231`; F `aandeel.cpp`, `fkies.py`, `f4.py`, `f4b.py`; G `g1.py`; H `boek13.cjs`, `h_klaar.py`, `fut.cpp`, `h_toets.py`, `h_na.py`; kosten per firma `firma.cjs`. Bronvermelding: goudtikken van CarlosSilva1 (Hugging Face, CC BY 4.0). Koersen staan niet in de repo.

## Ronde 110: 1.3 zelf verbeteren, gemeten met de echte kosten van FTMO (Claude)

**Vraag van Cas:** "doorgaan met verbeteren van de beste strategie." Dus niets nieuws ernaast, maar 1.3 zelf.

**Eerst de maatstaf hersteld (23 december 2026).** De motor rekende goud 9 nachten rente per week in plaats van 7 (weekend dubbel geteld) en BTC 6 bp per nacht in plaats van de 8,3 bp van FTMO. Nieuwe optie `sw7` in `p38.cjs` telt de nachten goed; zonder die optie blijven alle oude uitkomsten gelijk. "FTMO" hieronder = goud 1,45 + 0,14 bp en 1,7 bp per nacht, BTC 0,5 + 6,5 bp en 8,3 bp per nacht, veel glijden.

| 1.3, 90 dagen, van 183 | 2018–2022 | 2023 | 2024 | 2025 | 2026 | 2023–2026 samen |
|---|---|---|---|---|---|---|
| Eigen broker hoog, goede nachten | 18/61/54/32/9 | 77 | 81 | 150 | 79 | 53% (OANDA 44%) |
| FTMO | 7/67/63/36/9 | 68 | 76 | 137 | 80 | 49% (OANDA 42%) |

**Al gezien vóór dit plan, dus niet blind:** (1) kosten per onderdeel bij FTMO. Azië verdient bruto 17/44/83/30% per jaar en houdt −3/3/54/15% over; goudtrend 12/57/85/25%, BTC 56/36/7/−8%. (2) Op 2023–2026: Londen erbij 47%, Londen in plaats van Azië 44%, zonder Azië met goudtrend 0,85 en BTC 0,6 71/84/129/78 (49%). Zonder spread, commissie en rente komt 1.3 op 59%, dus goedkoper handelen alleen is nooit genoeg voor 85%.

**Plan, vastgelegd vóór de uitkomst**

- **A. Tijd en ruimte beter gebruiken** (bijna alle missers zijn "tijd op").
  - *A1 meeliften:* bij de start van elke fase de trendposities overnemen die de resultaatlijn van 1.3 dan al open heeft, tegen de koers van dat moment en met de stop van dat moment. Risico per positie zoals altijd, gerekend over de grootste van de afstand tot die stop en 3 ATR. Versies: goud en BTC, alleen goud, alleen BTC.
  - *A2 dagruimte:* het plafond op open risico (4,5% van nu) meet nu vanaf het vermogen van dit moment. FTMO meet vanaf het begin van de dag. Versies: plafond plus de winst van vandaag; plafond plus winst of min verlies van vandaag.
- **B. Azië:** alleen handelen als de laatste N keer (60, 120, 250) na FTMO-kosten verdiend is; nooit tegen een open goudtrend in, of alleen met een open goudtrend mee; stop 0,25, 0,35 of 0,5 keer de dagbeweging (nu 0,15) met hetzelfde winstdoel in dollars; weglaten met goudtrend 0,85 en BTC 0,6.
- **C. Goudtrend:** *C1* goud gemeten tegen een mand van dollar, euro, pond, yen, frank en Australische dollar: als voorwaarde (mand ook op zijn hoogste punt van 48 uur, of mand stijgt over 24, 48 of 120 uur) en als eigen signaal. *C2* kaart van kanaallengte, uitstap en stop voor goud (2007–2022) en BTC (2018–2022) bij FTMO-kosten.
- **D. Combinatie** van wat overblijft, hoogstens drie.
- **Kiezen** alleen op oude jaren: 2018–2022, FTMO en eigen broker samen (1.3: 182 + 174 = 356 van 1.830). Een versie gaat door als hij minstens 30 beter is en niet meer rekeningen kwijtraakt dan 2%. C1 en C2 kiezen op de Sharpe na FTMO-kosten: minstens 0,15 beter in 2007–2014 én in 2015–2022, en de buren ook beter.
- **Controle** één keer op 2023–2026: MT5 FTMO (361 van 732), MT5 eigen broker (387), OANDA FTMO (308) en FTMO met extra glijden (350). **Overnemen als** de som van de vier minstens 40 beter is, geen van de vier meer dan 9 slechter, en het zwakste jaar bij FTMO niet onder 68 komt. Verschillen onder ongeveer 9 van 183 per jaar zijn ruis.

**Tussenstand A, B, C1 en eerste kaart van C2** (oude jaren FTMO + eigen broker, 1.3 = 356 van 1.830, nodig 386)

| Versie | Som | Versie | Som |
|---|---|---|---|
| A1 meeliften goud+BTC / goud / BTC | 381 / 353 / 383 | B3 niet tegen / alleen met open goudtrend | 260 / 373 |
| A2 plafond + winst / vanaf begin van de dag | 363 / 362 | B4 stop 0,25 / 0,35 / 0,5 | 355 / 327 / 257 |
| B2 zelfuitschakelaar 60 / 120 / 250 | 337 / 322 / 321 | **B1 zonder Azië, goud 0,85, BTC 0,6** | **398** |

- Alleen B1 gaat door. Controle op 2023–2026: MT5 FTMO 362 (+1), eigen broker 371 (−16), OANDA 347 (+39), extra glijden 360 (+10), samen +34. **Niet overgenomen**, maar Azië brengt bij FTMO-kosten dus niets op.
- C1 mand van munten: geen van 18 versies is in beide oude helften 0,15 beter (nu 0,43 en 0,16; beste 0,41 en 0,32). Afgewezen.
- C2 eerste kaart (288 combinaties, `o2/p110k.cjs`): bij goud is een ruimere stop in alle drie de periodes beter (N48 X24: stop 2/3/4/6 ATR geeft Sharpe 0,17/0,43/0,54/0,61 in 2007–2014, −0,11/0,16/0,19/0,23 in 2015–2022 en 1,34/1,56/1,62/1,67 in 2023–2026), en één of twee eenheden zijn vóór 2023 veel beter dan vier. Bij BTC is een uitstap van 36–48 uur in plaats van 24 bijna overal beter.

**Vervolg E, vastgelegd na deze kaart en vóór de volgende uitkomst:** *trend met ruimte*. De stop komt meteen op de uitstapgrens (laagste van X uur) te staan, minstens 1,5, 2 of 3 ATR ver, en het risico wordt daarover gerekend. Goud N 24–72, X 24–36, 1–4 eenheden, stap 1–2 ATR; BTC N 72–240, X 36–72, 1–4 eenheden. Kiezen op oude jaren uit het midden van een vlak gebied (niet de hoogste losse waarde). Daarna twee of meer lengtes naast elkaar, en Londen, op dagresultaten combineren; ook dat alleen op oude jaren kiezen. Hoogstens drie combinaties gaan als rekening naar 2018–2022, de beste één keer naar 2023–2026 met de eisen van hierboven. Eerlijk erbij: de kolom 2023–2026 van de eerste kaart heb ik al gezien.

**Uitkomst E op onderdelen** (Sharpe na FTMO-kosten; oude helften / 2023–2026)

| | Nu | Stop meteen op de uitstapgrens, zelfde kanaal | Bereik van alle buren |
|---|---|---|---|
| Goud N48 X24, 4 eenheden (2007–2014 / 2015–2022 / 2023–2026) | 0,43 / 0,16 / 1,56 | 0,78 / 0,33 / 1,71 | 0,52–1,17 / 0,19–0,46 / 1,0–1,8 (210 versies) |
| BTC, 3 eenheden (2018–2020 / 2021–2022 / 2023–2026) | 1,52 / −0,43 / 0,94 (N96 X24) | 1,54 / 0,29 / 1,20 (N144 X36) | 1,3–1,8 / −0,5–0,5 / 0,9–1,3 (N96–240, X36–48) |

- Alle 210 goudversies zijn in 2007–2014 én 2015–2022 beter dan de regel van nu. Dat is een vlak gebied en geen losse uitschieter. De minimale afstand (1,5–3 ATR) maakt niets uit. BTC haalt de eis bij N96 X36–48 en is bij N144–240 gelijk in de eerste helft en veel beter in de tweede.
- Verschillende lengtes naast elkaar (goud 48/24, 96/24 en 240/96; BTC 144/36 en 240/48; elk 2 eenheden) geeft op de oude jaren goud 0,95 / 0,47 en BTC 1,50 / 0,44.

**Drie pakketten als challenge-rekening, vastgelegd vóór de uitkomst.** Zonder Azië (oude jaren negatief), rem, filter en fase-risico zoals 1.3, elke trade hoogstens 0,90%, en ongeveer dezelfde schommeling als 1.3.

- *K1:* goud 48/24 + 96/24 + 240/96, elk 2 eenheden, 0,85% per trade; BTC 144/36 + 240/48, elk 2 eenheden, 0,75%.
- *K2:* goud 48/24 + 240/96, elk 3 eenheden, 0,90%; BTC als K1.
- *K3:* goud 48/24, 4 eenheden, 0,90%; BTC 144/36, 3 eenheden, 0,90%.
- Elk met twee manieren van begrenzen: (i) zoals nu, boven 4,5% open risico alle stops aanhalen; (ii) hetzelfde, maar een nieuwe trade gaat niet door als het open risico daarmee boven 4,5% komt.
- De beste van de zes op 2018–2022 (FTMO + eigen broker) gaat één keer naar 2023–2026.

**Uitkomst K1–K3: afgewezen.** Op 2018–2022 (FTMO + eigen broker, 1.3 = 356, nodig 386): K1 334 / 334, K2 333 / 329, K3 286 / 265 (zoals nu / nieuwe trade past niet). De beste, K1 (ii), één keer op 2023–2026: MT5 FTMO 46/80/71/25 = 222 (1.3: 361), eigen broker 231 (387), OANDA 236 (308), extra glijden 220 (350), en 6% van de rekeningen kwijt. **Les:** een ruimere stop geeft per eenheid risico een beter resultaat, maar met hoogstens 0,90% per trade wordt de positie zo klein dat 90 dagen te kort is. Voor een funded rekening zonder tijdslimiet kan hij wel nuttig zijn (niet gemeten). D vervalt: geen enkel onderdeel haalde de controle.

**Vervolg F en G, vastgelegd vóór de uitkomst**

- **F. De herstart-versie van ronde 107 bij FTMO-kosten** (vast risico, geen rem, hoogstens vijf rekeningen na elkaar, 2% per idee, 2 dagen controle tussen de fases). F0 = zoals ronde 107 (goud 0,875, Azië 0,90, BTC 0,625). F1 zonder Azië, goud 0,90, BTC 0,625. F2 zonder Azië, goud en BTC 0,90. F3 en F4 = F0 en F2 met plafond 6% in plaats van 4,5%. F5 en F6 = F0 en F2 met meeliften op goud en BTC bij elke nieuwe rekening en fase. Kiezen op 2018–2022, FTMO en eigen broker samen: de beste, als hij minstens 30 van 1.830 beter is dan F0. Dan één keer 2023–2026 met de vier metingen; overnemen als de som minstens 40 beter is, geen meting meer dan 9 slechter en het zwakste jaar bij FTMO niet lager.
- **G. De snelle goudtrend zelf** (stop 3 ATR en 4 eenheden blijven, dus dezelfde snelheid), elk los, gekozen op 2007–2014 en 2015–2022 bij FTMO-kosten, 2023–2026 pas tonen na de keuze: instap 0,1–0,75 ATR boven de top; stop naar de instapprijs na 1, 2 of 3 keer het risico; eruit als de trade na 12, 24, 48 of 72 uur nog niet op 0 of 0,5 keer het risico staat; meelopende stop op 4, 5, 6 of 8 ATR onder de hoogste koers; alleen na een smal of juist breed kanaal; geen instap in bepaalde uren; na een verlies eerst 12, 24 of 48 uur wachten; de helft van de eenheden met winstdoel 3, 5 of 8 keer het risico. Door als de Sharpe in beide oude helften minstens 0,15 hoger is, de buren ook beter zijn en de schommeling minstens 22% per jaar blijft. Daarna als rekening, zoals A en B.

**Uitkomst F** (oude jaren FTMO + eigen broker, van 1.830): F0 996, F1 652, F2 762, **F3 1.077**, F4 753, F5 972, F6 803. Zonder Azië is de herstart-versie op de oude jaren dus veel slechter, ook al verdient Azië na FTMO-kosten niets: het geeft extra kansen op een grote dag. F3 (plafond 6%) één keer op 2023–2026:

| Herstart-versie, 183 starts per jaar | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| FTMO, plafond 4,5% (F0) / 6% (F3) | 159 / 159 | 134 / 172 | 182 / 183 | 108 / 107 | 80% / 85% |
| Eigen broker, F0 / F3 | 153 / 166 | 155 / 174 | 183 / 183 | 128 / 103 | 85% / 86% |
| OANDA met FTMO-kosten, F0 / F3 | 150 / 150 | 127 / 164 | 182 / 183 | 108 / 94 | 77% / 81% |
| FTMO, extra glijden, F0 / F3 | 159 / 161 | 137 / 172 | 181 / 183 | 107 / 107 | 80% / 85% |

Som +108 en geen meting slechter, maar het zwakste jaar gaat bij FTMO van 108 naar 107, bij de eigen broker van 128 naar 103 en op OANDA van 108 naar 94. **Eis strikt niet gehaald, niet overgenomen:** de winst zit alleen in 2024, en 2026 is juist het probleem.

**Uitkomst G: 0 van 41.** Nu 0,43 / 0,16 (2007–2014 / 2015–2022). Beste verschil per groep: instap hoger −0,01 / −0,05, stop naar instapprijs +0,01 / +0,01, tijdgrens +0,01 / +0,09 (24 uur onder 0), meelopende stop −0,02 / +0,15 (4 ATR), smal kanaal −0,42 / +0,23, uren +0,02 / −0,02, rust −0,05 / +0,04, winstdoel +0,03 / −0,02. De regel van nu ligt op een vlak plateau; losse details voegen niets toe.

**D alsnog, vastgelegd vóór de uitkomst.** In de kaart van C2 haalt BTC met dezelfde stop en eenheden wél de eis als de uitstap 36 uur is in plaats van 24 (N96: 1,76 / −0,08 tegen 1,52 / −0,43 in 2018–2020 en 2021–2022; buren N72, N144 en X48 ook beter). Dat onderdeel is nog niet als rekening getest. *D1:* 1.3 met alleen die uitstap. *D2:* F0 met die uitstap. Zelfde eisen (D1 tegen 356, D2 tegen 996, minstens 30 beter), daarna één controle.

**Uitkomst D: afgewezen.** D1 321 (nodig 386), D2 987 (nodig 1.026).

**H, vastgelegd vóór de uitkomst: de rustige trend waar geen haast is.** Het enige dat in deze ronde overal beter was, is de stop op de uitstapgrens (210 van 210 goudversies in beide oude helften). Te traag voor 90 dagen, dus nu voor 1.2 (challenge zonder haast) en 1.0 (funded). Pakket R = goud 48/24 met 4 eenheden en BTC 144/36 met 3 eenheden, stop op de uitstapgrens, zonder Azië; pakket RA = zelfde met Azië. Verhouding goud 0,7, Azië 0,8, BTC 0,5 zoals nu; risicofactor 0,7 / 1,0 / 1,28 (dan staat goud op 0,90%), funded ook 0,6. FTMO-kosten. Kiezen op startjaren 2018–2022: *1.2:* geslaagd binnen een jaar minstens 5 procentpunt meer dan 1.2 en niet meer rekeningen kwijt; *1.0:* minstens 0,3% per maand meer dan 1.0 en niet meer rekeningen kwijt. De beste per doel één keer op 2023–2026 (MT5 en OANDA), zelfde eisen.

**Uitkomst H: voor 90 dagen niet, voor "geen haast" wel.** FTMO-kosten, 61 starts per jaar, 0% rekeningen kwijt bij 1.2 en R. Op 2018–2022 koos ik R met factor 1,28 (goud 0,90%, BTC 0,64%): binnen een jaar 42% tegen 25% voor 1.2 (RA hoogstens 29%). Eenmalige controle:

| Binnen 90 / 180 / 365 dagen | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| MT5, 1.2 nu | 18/32/56 | 25/37/44 | 35/53/61 | 13/13/34 | 37% / 55% / 80% |
| MT5, R | 9/32/56 | 22/43/57 | 40/61/61 | 26/26/27 | 40% / 66% / 82% |
| OANDA, 1.2 nu | 14/16/19 | 25/42/44 | 36/57/61 | 12/12/13 | 36% / 52% / 56% |
| OANDA, R | 10/32/57 | 23/42/57 | 41/61/61 | 26/26/27 | 41% / 66% / 83% |

- Op MT5 is de winst na een jaar maar 2 procentpunt (eis was 5), op OANDA 27. Belangrijkste verschil: R geeft op beide koersbronnen hetzelfde, 1.2 niet. Een krappe stop hangt af van kleine koersverschillen.
- *Funded 1.0:* R met factor 0,6 geeft op de oude jaren +0,81% per maand tegen +0,31% (1% kwijt), op 2023–2026 1,92% en 1,88% (MT5, OANDA) tegen 2,26% en 1,70%. Eis niet gehaald. Factor 0,7 en hoger verliest op 4 april 2019 rekeningen aan het dagverlies.
- **Eindstand ronde 110: 1.3 is voor 90 dagen niet verbeterd.** R gaat verder in ronde 111, `onderzoek-vanaf-111.md`.

