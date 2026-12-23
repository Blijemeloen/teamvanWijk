# Onderzoek vanaf ronde 111

Vervolg op `onderzoek-vanaf-107.md` (ronde 107–110). Doel blijft: beide fases van de FTMO 2-Step samen binnen 90 dagen, in elk startjaar 2023–2026 minstens 85% van de starts, hoogstens 0,90% gepland risico per trade. De demo van Cas (1.3) blijft zoals hij is.

## Ronde 111: de rustige trend (pakket R) verder nagekeken (Claude)

**Wat R is.** Goudtrend: koop als de koers boven het hoogste punt van 48 uur komt, hoogstens 4 eenheden met 1 ATR ertussen. BTC-trend: hetzelfde met 144 uur en 3 eenheden. Verschil met nu: de stop staat meteen op de uitstapgrens (goud laagste punt van 24 uur, BTC van 36 uur, minstens 2 ATR ver) in plaats van op 3 ATR, en er is geen Azië-deel. Risico 0,90% per goudtrade en 0,64% per BTC-trade, rem en filter zoals 1.2. Optie in `o2/p38.cjs`: `"r":1.28,"shCap":8.23,"aw":0,"ruim":{"T":[{"N":48,"X":24,"U":4,"w":0.7}],"B":[{"N":144,"X":36,"U":3,"w":0.5}]}`.

**Al gezien:** de tabel aan het eind van ronde 110. R is dus gekozen op 2018–2022 en één keer gecontroleerd op 2023–2026.

**Plan, vastgelegd vóór de uitkomst**

- **A. Is R echt beter dan 1.2 als er geen haast is?** Alleen meten, niets kiezen: eigen broker, FTMO met extra glijden, buren (goud 36 en 60 uur, uitstap 36 uur, 3 eenheden, BTC 96 en 240 uur, uitstap 48 uur, factor 1,0), en goud alleen op 2007–2016. Ik stel R alleen voor als vervanger van 1.2 als hij op elke meting minstens gelijk is aan 1.2 (hoogstens 2 procentpunt lager), geen rekeningen verliest, en alle buren op 2018–2022 ook beter zijn dan 1.2.
- **B. R in de herstart-versie van ronde 107** (vast risico, geen rem, hoogstens vijf rekeningen, 2% per idee, 2 dagen controle): met en zonder Azië. Kiezen op 2018–2022, FTMO en eigen broker samen: minstens 30 van 1.830 beter dan nu (996). Daarna één keer 2023–2026 op vier metingen (nu 583 / 567 / 584 / 619 van 732); overnemen als de som minstens 40 beter is, geen meting meer dan 9 slechter en het zwakste jaar niet lager.
- **C. 1.3, 1.2 en R naast elkaar** na 90, 180 en 365 dagen, FTMO-kosten, twee koersbronnen.
- **D. Eerst 1.3, daarna R** (toegevoegd na A en C, vóór de uitkomst): 90 dagen 1.3; is het dan nog niet gehaald, dan openen alleen nog de trends van R (goud 0,90%, BTC 0,64%, in fase 2 keer 0,8 zoals 1.3). De eerste 90 dagen zijn dus precies gelijk aan 1.3. Zinvol als binnen 365 dagen zowel op 2018–2022 als op beide koersbronnen van 2023–2026 minstens 5 procentpunt meer slaagt dan met 1.3 alleen, zonder verloren rekeningen.
- **E. De korte kant met ruimte** (toegevoegd na A t/m D, vóór de uitkomst): R koopt alleen, dus in jaren waarin goud en BTC dalen haalt hij niets. Shorts zijn eerder alleen met de krappe stop getest. Zelfde regel gespiegeld met de stop op de uitstapgrens, goud (48–240 uur in, 24–96 uur uit) en BTC (72–240 in, 24–72 uit), 1, 2 of 4 eenheden, FTMO-kosten. Door als de Sharpe in beide oude helften minstens 0,5 is en de buren ook positief zijn; dan als aanvulling op R getest op 2018–2022.

**Tussenstand E.** Goud short: 0 van 45 (2007–2014 0,0 tot 0,9, 2015–2022 −0,3 tot 0,1). BTC short: 48 versies, 2018–2020 allemaal positief (0,4 tot 1,3), 2021–2022 −0,4 tot 0,6. Aan de eis voldoet BTC 240 uur in en 48 uur uit (0,90 / 0,56). *Vastgelegd vóór de uitkomst:* die versie met 3 eenheden en 0,64% per trade, dus het spiegelbeeld van de BTC-koopkant van R, als aanvulling (1) op R, binnen een jaar, minstens 5 procentpunt beter op 2018–2022, en (2) op 1.3, 90 dagen, minstens 386 op 2018–2022 (FTMO + eigen broker, nu 356). Rente op een BTC-short nul en ter controle 8,3 bp per nacht. Wat door gaat krijgt één controle op 2023–2026.

**Uitkomst A: R is rustiger, maar geen volledige vervanger van 1.2.** Geslaagd binnen een jaar, 61 starts per jaar, 0% rekeningen kwijt bij beide:

| Meting (2023/24/25/26) | 1.2 | Samen | R | Samen |
|---|---|---|---|---|
| FTMO, MT5-koersen | 56/44/61/34 | 80% | 56/57/61/27 | 82% |
| FTMO, OANDA-koersen | 19/44/61/13 | 56% | 57/57/61/27 | 83% |
| FTMO, extra glijden | 55/45/61/20 | 74% | 55/58/61/26 | 82% |
| Eigen broker, MT5 | 56/61/61/61 | **98%** | 58/57/61/27 | 83% |
| Eigen broker, OANDA | 28/57/61/15 | 66% | 56/57/61/27 | 82% |
| FTMO, MT5, hele lots op 10.000 | 52/58/61/23 | 80% | 58/61/61/23 | 83% |
| FTMO, OANDA, hele lots op 10.000 | 37/54/61/23 | 72% | 54/56/61/23 | 80% |
| *Oude jaren, hierop gekozen:* FTMO, 2018/19/20/21/22 | 3/39/29/3/1 | 25% | 32/61/29/0/5 | 42% |

- De eis is niet gehaald: bij de eigen broker op MT5-koersen is R 15 procentpunt lager. **R wordt dus niet voorgesteld als vervanger van 1.2.** Wel is R op alle zes FTMO- en OANDA-metingen beter, en geeft hij overal 80–83% waar 1.2 tussen 56% en 98% schommelt.
- Zwakste jaar van R: 2026, 23 tot 27 van 61 (38–44%). R koopt alleen, dus zonder stijging haalt hij niets: op 2021–2022 5 van 122 (1.2: 4), en goud alleen in 2012–2016 0% (1.2: 9%).
- Alle tien buren zijn op 2018–2022 beter dan 1.2 (25%): goud 36 / 60 uur 42% / 43%, uitstap 36 uur 46%, 3 eenheden 42%, BTC 96 / 240 uur 44% / 41%, uitstap 48 uur 39%, 4 eenheden 43%, factor 1,0 39%, factor 0,7 36%. De eerste acht geven op 2023–2026 (FTMO, MT5) 76–85%.
- **Binnen 90 dagen blijft 1.3 beter:** R haalt van 183 starts 27/70/131/56 = 39% (OANDA 37%, eigen broker 44%), 1.3 49% (42%, 53%).
- **Correctie op ronde 109:** "1.2 binnen een jaar 88% bij FTMO" gold voor 2023–2025 op één koersbron. Met 2026 erbij is het 80%, en op OANDA 56%.

**Uitkomst B: afgewezen.** Herstart-versie op 2018–2022, FTMO + eigen broker (nu 996 van 1.830): R zonder Azië 502, met Azië 789.

**Uitkomst C.** FTMO-kosten, 61 starts per jaar, geslaagd binnen 90 / 180 / 365 dagen:

| Tactiek | 2023 | 2024 | 2025 | 2026 | Samen | OANDA samen |
|---|---|---|---|---|---|---|
| 1.3 | 23/32/52 | 25/36/43 | 47/61/61 | 10/10/29 | 43% / 57% / 76% | 36% / 51% / 56% |
| 1.2 | 18/32/56 | 25/37/44 | 35/53/61 | 13/13/34 | 37% / 55% / 80% | 36% / 52% / 56% |
| R | 9/32/56 | 22/43/57 | 40/61/61 | 26/26/27 | 40% / 66% / 82% | 41% / 66% / 83% |

(1.3 staat hier op 43% en niet op 49%, omdat bij de meting over een jaar de starts in 2026 alleen in januari en februari vallen.)

**Uitkomst D: afgewezen.** Eerst 1.3 en na 90 dagen R, binnen een jaar: 2018–2022 40% (1.3: 30%), MT5 65% (76%), OANDA 60% (56%). Wisselen kost op MT5 meer dan het op OANDA oplevert.

**Uitkomst E: afgewezen.** BTC-verkoop met ruime stop, rente nul: (1) naast R 36/61/29/0/0 = 41% (R alleen 42%, nodig 47%), (2) naast 1.3 157 + 175 = 332 (nu 356, nodig 386). Goud-verkoop: 0 van 45.

**Nog nagekeken (alleen meten, niets gekozen)**

- *De ruime stop met grotere posities.* Schatting op dagresultaten van 2018–2022 (goud 48/24, 4 eenheden, BTC 144/36, 3 eenheden): schaal 1 / 1,25 / 1,5 / 2 / 3 geeft 74 / 70 / 66 / 70 / 62 van 305 geslaagd en 7 / 34 / 61 / 86 / 140 rekeningen kwijt. Groter handelen levert dus geen extra geslaagde starts op, alleen meer verlies.
- *Zonder rente per nacht:* 1.3 op MT5 55% (nu 49%), OANDA 45% (42%), 2018–2022 176 (182). FTMO biedt volgens propvator.com geen renteloze rekening. Geen hefboom.
- *Het echte kantoor nagebootst bij FTMO-kosten* (V27.46, 10.000 dollar, hele lots; "elke 5 minuten" en "meteen", het kantoor kijkt elke minuut en zit daartussen): 1.3 op MT5 45–48%, OANDA 39–44%; herstart-versie 74–78% en 71–72%. De grens in de EA (spread hoogstens 15% van de stopafstand) houdt bij de FTMO-spread niets tegen.
- *FTMO Instant Account* (sinds 12 oktober 2026, geen fases, dagverlies 3%, meeschuivende grens 10%, beste dag hoogstens 30% van de winst, alles dicht voor het weekend). Benadering met factor 0,45, bruto per maand over een jaar, 0% rekeningen kwijt: pakket 1.0 op 10.000 dollar met hele lots 0,94/1,04/0,98/−0,23% (MT5) en 0,12/1,20/0,72/−0,05% (OANDA); R 0,97/0,77/0,50/0,39% en 0,92/0,77/0,33/0,38%. Een gewone funded 2-Step met 1.0 geeft op dezelfde manier 1,01/2,26/3,82/−0,15% en −0,05/2,22/2,70/−0,39%. Instant kost eenmalig €339 voor 10.000 en geeft dat niet terug. Ver onder het doel van 3–4% per maand, dus geen betere weg.

**Reproduceren** (vanuit deze map, `TVW_OUD` = map met de oude koersen van ronde 97): `node mini/firma.cjs '<json>' 1.45 .14 .5 6.5 hoog 1.7 8.3` rekent met de FTMO-kosten en de goede nachten; de eigen broker is `node o2/p38.cjs` met `"sw7":true`. 1.3 geeft dan 68/76/137/80. Binnen een jaar: `"D":365,"hz":[90,180,365],"y26":true`. Eerst 1.3 dan R: `later`. Korte kant: `kort`. Instant: `"one":true,"bd":0.3,"over":6,"cap":2.5,"D":365,"maand":true,"wknd":true`. Losse onderdelen: `o2/p110k.cjs`. De wijzigingen in de motor staan standaard uit; acht vaste proeven geven vóór en na de wijziging letterlijk dezelfde uitvoer.

**Eindstand ronde 110 en 111**

- **1.3 blijft de beste tactiek voor 90 dagen en is niet verbeterd**, na ongeveer 900 versies van het eigen signaal, de stops, de lengtes, de verkoopkant, het risicoplafond en de start. Bij FTMO-kosten 49% (MT5) en 42% (OANDA), zwakste jaar 37% en 26%.
- 85% in 90 dagen met één rekening vraagt een Sharpe van ongeveer 5; 1.3 heeft er per jaar 1,3 tot 3,1 (eigen broker, hoge kosten). Alleen de herstart-versie komt in de buurt (77–80%, 2026 59%), maar die leunt op nieuwe challenges na een verlies en dat kan FTMO als "account rolling" zien.
- **Enige bruikbare vondst:** R voor wie geen haast heeft. Toen niet ingebouwd; Cas zei daarna ja, zie hieronder.
- **Grenzen:** 2026 loopt tot 19 december, de FTMO-kosten zijn van december 2026 en gelden ook voor de oude jaren, en R is gekozen op 2018–2022, waar hij 42% haalt.

## De rustige trend in het kantoor (V27.48, alleen demo)

Cas zei op 23 december 2026 ja op R als aparte tactiek, alleen voor een demo. 1.0 t/m 1.3, de EA en de lopende demo van 1.3 zijn niet veranderd.

- **Gelijk aan de test.** De pagina geeft op alle 23.468 uren goud en 33.913 uren BTC hetzelfde instapniveau, dezelfde stop en hetzelfde aantal eenheden als de motor, en 3.956 en 2.558 keer dezelfde opschuifstop. Voor de trends van 1.0 t/m 1.3 klopt dat ook (3.859 en 3.001 opschuifstops). Het filter is op 76 van de 76 dagen gelijk, voor 1.2 en voor R.
- **1.2 en 1.3 in V27.47 en V27.48:** zelfde signalen, risico, orders en logregels.
- **Alleen demo.** De pagina en de brug weigeren R op een rekening met echt geld, en naast een andere tactiek. MT5 noemt een FTMO-challenge ook een demo; dat staat erbij als waarschuwing, want het kantoor kan dat verschil niet zien.
- **BTC kijkt 144 uur terug**, de EA stuurt 125 uurcandles. De oudere komen uit de lange BTC-historie, alleen als die doorloopt tot in de verse candles. Anders komt er geen instap.
- **Kleine rekening.** De ruime stop maakt 0,01 lot duur. Goudtrades van R die niet passen binnen 0,90%:

| Rekening | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| 10.000 | 0% | 0% | 11% | **64%** |
| 25.000 | 0% | 0% | 0% | 4% |
| 50.000 en meer | 0% | 0% | 0% | 0% |

- **Demo-meter.** Lijnen `r10` en `r5` in `../kantoor/Programma/meterlijn.json`, gemaakt zoals die van 1.3 (`"lijn"` en `"doel"` in `p38.cjs`) met pakket R, `"D":180` en 244 starts. Fase 1 was gehaald in 125 starts op dag 90 en in 205 op dag 180, fase 2 in 168 en 226. Geen rekening verloren. 14% van de starts zakt een keer onder de laagste 2%-lijn.

## Ronde 112: markten die nu trenden, en zes andere nieuwe ideeën (Claude)

**Vraag van Cas (23 december 2026):** "bouw de rustige trend in en ga dan weer door." Dus weer 1.3 en de 90 dagen.

**Keuze.** Alle logboeken doorzocht; deze zeven zijn nog nooit getest. "FTMO" = de kosten van ronde 110 (goud 1,45 + 0,14 bp en 1,7 bp per nacht, BTC 0,5 + 6,5 bp en 8,3 bp per nacht, veel glijden, optie `sw7`). bp = 0,01%.

**Plan, vastgelegd vóór de uitkomst (23 december 2026)**

- **A. Trendjacht.** Niet vast goud en BTC, maar elke maand de markten waar trend volgen nu werkt.
  - *A1:* 34 markten van FTMO: 10 valuta, 11 indexen, olie, gas, goud, zilver, platina, palladium, koper, mais, soja, suiker, tarwe, BTC (vanaf 2018). Koop en verkoop apart, dus 68 lijnen. Twee regels: het BTC-deel van 1.3 (96 uur in, 24 uur uit, stop 3 ATR, 3 eenheden) en dat van R (144 in, 36 uit, stop op de uitstapgrens). Op de eerste dag van de maand de beste 2, 4 of 8 lijnen met een score boven nul, elk even veel risico. Score: eigen resultaat van de lijn, of koersverandering gedeeld door de schommeling, over 3, 6 of 12 maanden. 2 × 3 × 2 × 3 = 36 versies.
  - *A2:* crypto's die FTMO aanbiedt, Kraken-slotkoersen. Elke week op de winst van 1, 2 of 4 weken: beste 3 kopen, of beste 3 kopen en slechtste 3 verkopen. 6 versies.
- **B. Regels kiezen op hun eigen vorm.** De bibliotheek van ronde 99 (10 regels op alle markten waar ze gelden, plus het spiegelbeeld). Elke maand de beste 5, 10 of 20 op hun resultaat na hoge kosten over 6, 12 of 24 maanden. 9 versies.
- **C. Geen drie nachten rente op woensdag.** Goud dicht vóór middernacht en daarna weer open. Eerst de bovengrens: woensdag kost dan 1,59 bp plus twee keer glijden in plaats van 5,1 bp. Zonder de hogere spread rond middernacht mee te rekenen, dus te gunstig.
- **D. Dollarpremie van BTC.** Kraken in echte dollars tegen Binance, gecorrigeerd voor de koers van USDT. Is het gemiddelde van 24, 72 of 168 uur hoger dan dat van 30 dagen, dan kopen Amerikanen en Europeanen. Als voorwaarde voor het BTC-deel (hoger, of juist lager) en als eigen signaal. 9 versies.
- **E. Een andere tactiek per fase.** Tot nu toe is alleen het risico per fase getest. Acht tactieken (1.3; 1.3 × 0,8; 1.2; R; 1.3 zonder Azië met goud 0,85 en BTC 0,6; alleen goud, alleen Azië, alleen BTC op 0,90%) voor fase 1 en voor fase 2: 64 paren. En bij elke start de tactiek waarvan de resultaatlijn over 20, 60 of 120 dagen het hoogst staat, uit {1.3, R} of {1.3, R, zonder Azië}: 6 versies.
- **F. Volume bij de uitbraak.** Alleen instappen als het volume van het laatste uur, 4 of 24 uur hoger (of lager) is dan op dezelfde uren in de laatste 20 handelsdagen. Goud en BTC apart. 12 versies.
- **G. Bedrijfscijfers.** Nieuw: cijfermomenten op de seconde (ZipLime, uit SEC-stukken) met minuutkoersen van 517 aandelen uit de S&P 500 (2016 – okt 2026). Altijd met US500 ertegenover.
  - *G1 na de cijfers:* reactie bij de opening van minstens 1, 2 of 4 keer de eigen dagbeweging, meegaan vanaf 10:00 New York of vanaf het slot, tot het slot na 1, 3, 10 of 20 dagen. 24 versies.
  - *G2 vóór de cijfers:* kopen 1, 3, 5 of 10 dagen ervoor; uit op het laatste slot ervoor, of op het eerste slot erna. 8 versies.
  - *G3 sterk tegen zwak:* 45 FTMO-aandelen, beste 5 kopen en slechtste 5 verkopen op 1, 3, 6 of 12 maanden, een week of een maand vasthouden. 8 versies.
- **Eisen voor een nieuwe bron (A, B, D eigen signaal, G):** kiezen alleen op t/m 2022: t ≥ 3 bij hoge kosten, beide helften positief, x3 positief, buren positief. G ook positief op alleen de FTMO-aandelen.
- **Eisen voor een voorwaarde (D, F):** Sharpe bij FTMO-kosten in beide oude helften minstens 0,15 hoger, buren ook hoger.
- **Daarna als rekening:** op 2018–2022, FTMO en eigen broker samen, minstens 386 van 1.830 (1.3: 356) en hoogstens 2% rekeningen kwijt. E en C gaan meteen hierheen.
- **Controle, één keer op 2023–2026:** MT5 FTMO (361 van 732), eigen broker (387), OANDA FTMO (308), extra glijden (350). Overnemen als de som minstens 40 hoger is, geen meting meer dan 9 lager en het zwakste jaar bij FTMO niet onder 68. **Doel gehaald** pas als elk jaar 85% haalt.
- **Aantal versies:** 170. Door toeval haalt er dan ongeveer 0,2 een t van 3.
- **Eerlijk vooraf:** dat goud en BTC na 2023 het best trendden weet ik al; A meet juist of een regel dat zelf had gevonden. De 517 aandelen zijn de S&P 500 van nu, dus winnaars van toen; daarom altijd kopen én verkopen of US500 ertegenover. Bij A2 idem: munten die nu nog bestaan.

**Tussenstand A, B, D (eigen signaal) en E, alleen oude jaren (23 december 2026)**

- **A1 trendjacht: geen van de 36 versies haalt t 3.** Hoogste t bij hoge kosten 2,6 (score op trendsterkte over 6 of 12 maanden, beste 2 lijnen), gemiddeld 0,9. Alle 68 lijnen samen: t −6,2 (snelle regel) en −3,0 (ruime regel). Wel leerzaam: de beste twee op 12 maanden trendsterkte halen op 2008–2014 en 2015–2022 een Sharpe van 0,82 / 0,55 (snel) en 0,76 / 0,60 (ruim), vast goud 0,10 / 0,30 en 0,54 / 0,34. Kiezen helpt dus, maar een Sharpe van 0,7 is voor 90 dagen veel te weinig. Afgewezen.
- **A2 crypto op kracht:** 26 munten, hoogste t 0,4. Met verkopen erbij −1,4 tot −2,3. Afgewezen.
- **B regels op hun eigen vorm:** 325 lijnen, 9 versies, t bij hoge kosten −0,8 tot −4,1, ook bij echte kosten hoogstens 0,5. Afgewezen.
- **D dollarpremie als eigen signaal:** t −1,4 / −0,5 / −0,6 (24, 72, 168 uur). Afgewezen. De premie is sinds 2020 ook klein: midden 0 tot 1 bp.
- **E tactiek per fase** (FTMO + eigen broker, 1.3 = 356, nodig 386): beste paar *fase 1 zonder Azië, fase 2 alleen BTC op 0,90%* **424**; R / BTC 406; zonder Azië in beide fases 403; 1.3 / BTC 391. Dat leunt op BTC in 2019 en 2020. Kiezen op vorm over 20 dagen uit {1.3, R, zonder Azië} 421, over 60 en 120 dagen 351 en 373.
- **E, buren van de vormkeuze** (niet in het plan, wel alleen oude jaren): uit {1.3 met vol risico, zonder Azië} geven 7/10/15/20/25/30/40/60/90/120 dagen 420/455/468/460/457/455/401/403/429/436. Een vlak gebied, maar elke dag opnieuw kiezen in plaats van alleen bij de start van een fase geeft bij FTMO-kosten 187 / 208 / 221 / 189 (10, 20, 30, 60 dagen) in plaats van 235 (1.3 met vol risico: 199). Elk onderdeel los aan- en uitzetten op zijn eigen vorm: 110 tot 152. Als vorm echt iets voorspelde, zou vaker kiezen juist beter moeten zijn. Waarschijnlijk dus toeval.
- **F volume bij de uitbraak: afgewezen.** Goudtrend (Sharpe nu 0,43 in 2007–2014 en 0,16 in 2015–2022): alle 6 versies slechter in de eerste helft (−0,08 tot −0,35). BTC-trend (nu 1,52 in 2018–2020 en −0,43 in 2021–2022): hoger volume over 1 en 4 uur geeft +0,05 / +0,28 en +0,02 / +0,52, over 24 uur −0,40 / +0,59. Geen enkele versie +0,15 in beide helften.
- **D dollarpremie als voorwaarde voor het BTC-deel: afgewezen, wel opvallend.** Kopen terwijl de premie juist *lager* is dan normaal: +0,22 / +0,91 (24 uur), −0,13 / +0,99 (72 uur), −0,17 / +1,10 (168 uur). Hoger is in alle zes metingen slechter. Alleen 24 uur haalt de eis en de buren niet. De premie staat ook niet in MetaTrader, en de koersen stoppen op 31 maart 2026.
- **C geen drie nachten rente op woensdag: afgewezen.** Zelfs de te gunstige bovengrens geeft op 2018–2022 bij FTMO 7/64/64/31/9 en bij de eigen broker 18/63/54/32/10, samen 352 tegen 356.
- **G bedrijfscijfers en sterk tegen zwak: geen van de 40 versies haalt t 3** (2016 – 2022, 21.205 cijfermomenten van 509 aandelen). *Na de cijfers:* hoogste t bij hoge kosten 1,4 (reactie minstens 4 keer de dagbeweging, 1 dag), 20 dagen vasthouden −2,2 tot −6,0; op alleen de FTMO-aandelen hoogstens 2,2. *Vóór de cijfers kopen:* −1,6 tot −5,0. *Sterk tegen zwak:* −0,1 tot 1,7, met een Sharpe van 0,2 tot 0,5 in 2016–2019 en 0,8 tot 1,0 in 2020–2022; die aandelen zijn bovendien gekozen omdat ze nu groot zijn.

**Voor de controle vastgelegd (23 december 2026, vóór het bekijken van 2023–2026).** Alleen E haalde op de oude jaren de 386. Naar de controle gaan: zonder Azië / alleen BTC (424), vorm 20 dagen uit {1.3, R, zonder Azië} (421), R / alleen BTC (406), zonder Azië / zonder Azië (403), 1.3 / alleen BTC (391), en buiten het plan om vorm 20 dagen uit {1.3, zonder Azië} (460). Eisen zoals hierboven.

### Uitkomst ronde 112: niets beter dan 1.3, en nu ook een plafond

**Controle van E, één keer op 2023–2026** (van 732 per meting; 1.3 = 361 / 387 / 308 / 350, samen 1.406):

| Fase 1 / fase 2 | Oude jaren | FTMO (2023/24/25/26) | Eigen broker | OANDA | Extra glijden | Samen |
|---|---|---|---|---|---|---|
| **1.3 zoals nu** | 356 | 68/76/137/80 = **361** | 387 | 308 | 350 | **1.406** |
| Zonder Azië / alleen BTC | 424 | 65/27/65/61 = 218 | 237 | 217 | 212 | 884 |
| Vorm 20 dagen uit {1.3, R, zonder Azië} | 421 | 46/76/126/84 = 332 | 366 | 307 | 338 | 1.343 |
| R / alleen BTC | 406 | 32/39/56/52 = 179 | 209 | 191 | 188 | 767 |
| Zonder Azië / zonder Azië | 403 | 75/78/129/78 = 360 | 359 | 351 | 356 | 1.426 |
| 1.3 / alleen BTC | 391 | 48/13/56/60 = 177 | 202 | 118 | 169 | 666 |
| Vorm 20 dagen uit {1.3, zonder Azië} (buiten plan) | 460 | 63/76/124/86 = 349 | 371 | 314 | 344 | 1.378 |

- **E afgewezen.** De winst op de oude jaren kwam uit BTC in 2019 en 2020 en komt niet terug. Alleen "zonder Azië" is hoger (+20, nodig +40) en verliest 28 bij de eigen broker; dat klopt met ronde 110.
- **Plafond (alleen meten): achteraf altijd het beste paar van de acht tactieken.** Per start kijken of ook maar één van de 64 paren slaagt, dus met een glazen bol: FTMO **126/113/171/119 van 183 (69/62/93/65%, samen 72%)**, oude jaren 30/83/81/42/9%. Een regel die bij de start van een fase tussen deze acht kiest, kan 85% in 2023, 2024 en 2026 dus nooit halen, hoe slim hij ook is. (Binnen een fase wisselen valt hier niet onder; dat was op de oude jaren slechter dan kiezen bij de start.) Er moet winst bij uit iets dat los staat van goud en BTC.
- **G zonder kosten:** na cijfers loopt een aandeel echt door (t 3,1 tot 3,6 bij een reactie van minstens 4 keer de dagbeweging, 1 tot 10 dagen; FTMO-aandelen tot 3,6). Spread, commissie, US500 ertegenover en rente eten het op: hoogste t bij hoge kosten 1,4 op alle aandelen en 2,2 op de FTMO-aandelen, met 35 tot 75 trades per jaar.

## Ronde 113: wanneer koop je de challenge? Een startlicht (Claude)

**Waarom.** Het plafond van ronde 112 laat zien dat kiezen tussen tactieken niet genoeg is. Maar Cas kiest zelf op welke dag hij een challenge koopt, en wachten kost niets. Ronde 81 keek alleen naar de eigen vorm van 1.3 en vond niets. Nieuw: de markt zelf, want in ronde 112 A1 voorspelde de trendsterkte van een markt wel hoe de trendregel daarna liep, en de eigen vorm niet.

**Plan, vastgelegd vóór de uitkomst (23 december 2026)**

- **Meten:** elke kalenderdag als start van 1.3 (fase 1 en fase 2, FTMO-kosten, 90 dagen). *Groen* = het licht staat aan op de dag vóór de start, dus alleen verleden.
- **Oude jaren om te kiezen:** 2007–2012 en 2013–2017 met alleen het gouddeel van 1.3 (goudtrend en Azië, BTC bestond nog niet als CFD), en 2018–2022 met heel 1.3.
- **Sterkte** = koersverandering over 63, 126 of 252 handelsdagen, gedeeld door de eigen schommeling over die tijd.
- **28 lichten:**
  1. sterkte goud minstens 0, 1 of 1,5 (3 lengtes × 3 = 9);
  2. sterkte goud én BTC minstens 0 of 1 (6; vóór 2018 alleen goud);
  3. goud bij de beste 2, 4 of 8 van de 34 markten op sterkte over 126 of 252 dagen (6);
  4. dagbeweging van goud over 20 dagen minstens 1 of 1,25 keer het midden van drie jaar (2);
  5. sterkte goud minstens 1 én dagbeweging minstens 1 keer het midden (3);
  6. de resultaatlijn van 1.3 zelf hoger dan 120 of 250 dagen terug (2).
- **Kiezen:** groen op minstens 20% van de dagen in elk van de drie oude blokken, in alle drie een hogere slagingskans dan op alle dagen, en de buren ook hoger in minstens twee van de drie. Van wat overblijft de grootste gemiddelde winst in procentpunten.
- **Controle, één keer op 2023–2026** (FTMO, eigen broker, OANDA, extra glijden): bruikbaar als advies als groen in alle vier minstens 10 procentpunt hoger is dan alle dagen, en geen jaar met minstens 30 groene dagen meer dan 5 procentpunt lager. **Doel gehaald** als elk jaar minstens 85% haalt op minstens 30 groene dagen.
- **Eerlijk vooraf:** dat 2025 het beste jaar was en dat goud toen hard steeg, weet ik al. Er zijn per blok maar ongeveer 20 tot 24 losse periodes van 90 dagen, dus toeval is groot. En dit is niet het doel van Cas (85% van *verspreide* starts), wel een manier om zijn kans te verhogen.

**Uitkomst op de oude jaren** (kans op alle dagen: 15% in 2007–2012 en 10% in 2013–2017 met alleen goud, 20% in 2018–2022 met heel 1.3):

| Licht | 2007–2012: groen, kans | 2013–2017 | 2018–2022 | Gemiddeld |
|---|---|---|---|---|
| sterkte goud én BTC over 126 dagen ≥ 0 (gekozen volgens plan) | 82%, 17% | 40%, 12% | 37%, 23% | +2,4 |
| goud bij beste 2 van 34 over 126 dagen | 12%, 42% | 3%, 21% | 19%, 25% | +13,9 |
| goud bij beste 4 | 29%, 23% | 9%, 31% | 24%, 29% | +12,4 |
| goud bij beste 8 | 50%, 20% | 15%, 29% | 34%, 27% | +10,3 |
| lijn van 1.3 hoger dan 120 / 250 dagen terug | | | | −0,9 / −2,5 |
| drukke markt (dagbeweging ≥ 1 / 1,25 keer het midden) | | | | +0,5 / −2,6 |

- Drie van de 28 lichten halen de vaste eis, met hoogstens +2,4 punt. De rang van goud over 126 dagen is in alle drie blokken en bij alle drie de aantallen beter, maar haalt de 20% groene dagen niet in 2013–2017 (goud steeg toen niet, dus het licht hoort daar uit te staan).
- **Naar de controle, vastgelegd vóór het kijken:** het gekozen licht (goud én BTC, 126 dagen, ≥ 0) en, buiten het plan, *goud bij de beste 4 over 126 dagen* (het middelste van de drie).

### Uitkomst ronde 113: een startlicht helpt niet

Kans dat 1.3 beide fases in 90 dagen haalt bij FTMO-kosten, elke kalenderdag als start:

| Jaar | Alle dagen | Groen: goud én BTC 126 dagen ≥ 0 | Groen: goud bij beste 4 van 34 |
|---|---|---|---|
| 2023 | 39% | 27% (70% van de dagen groen) | 5% (18%) |
| 2024 | 42% | 33% (87%) | 45% (45%) |
| 2025 | 75% | 73% (85%) | 70% (67%) |
| 2026 | 43% | – (0%) | 13% (31%) |
| Samen | 50% | 46% | 47% |

- **Afgewezen.** Groen is in alle vier metingen gelijk of slechter dan alle dagen (eigen broker 50 en 53 tegen 54, OANDA 40 en 45 tegen 44, extra glijden 44 en 47 tegen 49). Op de oude jaren leek de rang van goud overal te helpen (+10 tot +14 punt); op 2023 en 2026 stond het licht juist op groen vlak vóór de stilstand.
- **Dus:** wachten op een "goed moment" heeft geen zin, ook niet op een sterke goudtrend. Beginnen kan elke dag.
- **Maken en narekenen:** `breed/jacht.cjs` (slotkoersen en trendlijnen per markt), p38 met `duur`, daarna `mini/licht.py kies` en `controle`. `duur` schrijft nu ook de hele resultaatlijn (`lijn`).


## Ronde 114: de goudrobot van iemand anders ontleed (Claude)

**Waarom.** Cas kreeg een orderlijst van een robot van iemand anders (goud bij Vantage, september 2024 tot augustus 2026) en vraagt of daar een tactiek in zit, want de resultaten zien er erg goed uit. De lijst, de naam en de bedragen staan **niet** in GitHub: het is andermans rekening en deze map is openbaar.

**Wat de lijst laat zien (gemeten vóór het plan)**

- 731 orders in 299 mandjes, waarvan 267 op goud. 97% van de mandjes sluit met winst. De groei los van stortingen is ongeveer 6,7% per maand, geen enkele maand in de min.
- Er staat op geen enkele goudorder een stop. Op echte tikken stond een mandje op 16 april 2026 ongeveer 68% van het saldo onder water (16 orders tegelijk) en op 7 mei 2026 ongeveer 57% (10 orders). Van de 267 mandjes stonden er 12 dieper dan 5%.

**De teruggevonden regel**

1. *Instap:* verkopen als het slot van de minuut het hoogste is van ongeveer de laatste 130 minuten, kopen als het het laagste is (98% van de robotinstappen). Er is nog een extra voorwaarde: maar een klein deel van die minuten wordt genomen. Sterk doorgeschoten koersen (M3 RSI14 boven 70 of onder 30) lijken er het meest op, maar één vaste grens verklaart hooguit 14% van de instappen. Maandag tot en met donderdag, vooral 02:00 tot 13:00 servertijd.
2. *Bijkopen:* elke nieuwe minuut dezelfde inzet erbij als de koers minstens ongeveer $0,20 slechter staat dan de vorige order. Tot 16 orders.
3. *Sluiten:* zodra het gemiddelde ongeveer $1,10 per ounce winst staat, schuift er een grens $0,60 achter de koers aan (dus minstens ongeveer $0,50 winst). Alles gaat tegelijk dicht. Nooit met een stop.

**Plan, vastgelegd vóór de uitkomst (23 december 2026)**

- **Koersen:** echte bied- en laatkoersen van juni 2021 tot en met 22 mei 2026. De regel is afgekeken van september 2024 tot nu; **juni 2021 tot en met augustus 2024 heeft hij nooit gezien** en is dus de eerlijke proef.
- **Signalen**, instap op de eerste tik van de volgende minuut, één mandje tegelijk, maandag tot en met donderdag 02:00–13:00: *R* de echte instapminuten van de robot; *S1* elk nieuw hoogste of laagste slot van 130 minuten; *S2*, *S3*, *S4* dat plus M3 RSI14 minstens 70, 75 of 80 (of hooguit 30, 25, 20).
- **A. Zoals de robot, zonder stop:** eerste order 1,2, 12 of 21 keer het saldo (zijn inzet in 2024, 2025 en 2026), hooguit 16 orders. Aanname: hefboom 1:1000 en gedwongen sluiting bij 50% marge, want dat staat niet in de lijst. Elke maand een nieuwe rekening als start. Gemeten: hoe lang leeft de rekening?
- **B. Eén order met een echte stop, zonder bijkopen:** 5 signalen × 4 manieren van sluiten (zoals de robot in dollars, hetzelfde geschaald naar de balkgrootte, na 15 minuten, na 60 minuten) × 4 stops (2, 4, 8 of 16 keer de gemiddelde minuutbalk van 100 minuten) = 80 versies, FTMO-kosten.
- **C. Bijkopen met een harde stop op het hele mandje:** alleen ter informatie, want Cas wil geen grid of martingale.
- **Eis voor B om naast 1.3 te mogen:** na FTMO-kosten positief in beide periodes, minstens 5 van de 6 jaren positief en een t-waarde van minstens 2 op dagresultaten over de hele tijd.
- **Eerlijk vooraf:** van juni 2024 tot mei 2026 zag ik al dat goud na zo'n nieuw uiterste gemiddeld maar 0,1 tot 0,2 basispunt terugkomt in vijf minuten, en na de echte instappen van de robot ongeveer 1,3 basispunt in twintig minuten (t = 1,6). De kosten bij FTMO zijn ongeveer 1,6 basispunt. Mijn verwachting is dus dat er zonder bijkopen niets overblijft.
- **IJken (vóór A, B en C, op gelijkenis en niet op winst):** nagebootst op de 230 echte instapminuten komt deze regel uit op 2,50 orders per mandje (echt 2,53), 80% van de mandjes precies evenveel orders, midden van de winst $0,94 (echt $0,95), duur 3,2 minuten (echt 3,2), 99% winst en het diepste moment −$157 per ounce (echt −$151). De som is 11% hoger dan echt, dus de nabootsing is iets te gunstig.
- **Toegevoegd vóór de uitkomst:** *D3* en *D4*, alleen het eerste S3- of S4-signaal van de dag. Dat is ongeveer even vaak als de robot (130 keer per jaar). B wordt daarmee 7 × 4 × 4 = 112 versies.

### Uitkomst ronde 114: de winst komt van bijkopen zonder stop, niet van een goede instap

**De echte robot, wat je op de lijst niet ziet** (open stand op echte tikken, vanaf 22 mei 2026 geschat op 5 minuten):

| Jaar | Groei saldo, los van stortingen | Diepste open stand | Hoogste hefboom |
|---|---|---|---|
| 2024 (sep–dec) | 14% | −4% | 23x |
| 2025 | 187% | −13% | 122x |
| 2026 (t/m 5 aug) | 44% | −68% | 348x |

- 16 april 2026: 16 verkooporders tegelijk, 68% van het saldo onder water. Met nog ongeveer $4,50 stijging van goud (0,1%) was de rekening leeg. 7 mei: −57%. 22 juni: ongeveer −25 tot −31% (geschat).
- De groei komt vooral van grotere inzet: de eerste order was in 2024 ongeveer 1,2 keer het saldo, in 2025 11 tot 15 keer en in 2026 ongeveer 20 keer. De winst per order bleef ongeveer $1 per ounce.

**A. Zoals de robot, zonder stop:** % rekeningen dat binnen 12 maanden leeg is, 48 startmaanden (2021–2025). Even vaak handelen als de robot, eerste order als veelvoud van het saldo:

| Startjaar | 1,2x (inzet 2024), D3 / D4 | 12x (2025), D3 / D4 | 21x (2026), D3 / D4 |
|---|---|---|---|
| 2021 | 71 / 0 | 100 / 100 | 100 / 100 |
| 2022 | 83 / 0 | 100 / 100 | 100 / 100 |
| 2023 | 92 / 42 | 100 / 100 | 100 / 100 |
| 2024 | 0 / 50 | 100 / 100 | 100 / 100 |
| 2025 | 80 / 0 | 100 / 100 | 100 / 100 |
| Samen | 62 / 23 | 100 / 100 | 100 / 100 |

- Bij 12x is de rekening in het midden na 2 tot 3 maanden leeg, bij 21x na 1 tot 2 maanden. S1 tot en met S4 zijn gelijk of slechter. Een andere hefboom of geen gedwongen sluiting verandert dit niet (D3 bij 12x dan 92%).
- **De winstkans zegt niets:** elk signaal wint 97 tot 99% van de mandjes, ook op 2021–2024. De ene die niet terugkomt kost alles.

**B. Eén order met een stop, FTMO-kosten:** 112 versies, 1 positief (+0,5 basispunt, t = 0,0), **0 halen de eis**. Zonder kosten levert S1 tot S3 en D3 niets op (−0,4 tot +0,1 basispunt per trade); D4, S4 en de echte instappen 0,6 tot 0,8. De kosten zijn 1,6.

- De echte instappen met de eigen lage kosten van de robot ($0,12 spread en $5 per lot): beste van 16 versies +0,2% per maand bij 0,90% risico per trade (t = 0,8), gemiddeld −0,2%.

**C. Bijkopen met een harde stop op het mandje:** geen van de 28 versies verdient iets na FTMO-kosten, gemeten per eenheid risico.

**Beide fases binnen 90 dagen bij FTMO-kosten**, met de echte trades van de robot en achteraf de beste inzet (8x) tegen 1.3:

| Jaar | 1.3 gehaald | Robot gehaald | Robot rekening kwijt |
|---|---|---|---|
| 2023 | 37% | – | – |
| 2024 | 42% | 50% (alleen starts sep–dec) | 50% |
| 2025 | 75% | 11% | 69% |
| 2026 | 44% | 0% | 87% |
| Samen | 49% | 17% | 69% |

- Kleinere inzet redt het niet: bij 1x gaat er niets kapot, maar haalt ook niemand het doel (ongeveer 0,6% per maand). De nabootsing op 2021–2026 haalt met de beste inzet hooguit 5%, en dan gaat ongeveer 95% van de rekeningen verloren.
- **Eerlijk:** de echte robot heeft minder diepe uitschieters dan de nabootsing (dieper dan $50 per ounce: 1,3% tegen 4,7 tot 6,7% van de mandjes in dezelfde tijd). Zijn onbekende extra voorwaarde helpt dus misschien, of iemand zet hem op tijd uit. Maar het kan ook dat alleen lijsten van rekeningen die nog leven gedeeld worden. Voor het oordeel maakt het niet uit: ook met zijn eigen instappen blijft er met een stop niets over.
- **Oordeel: niet overnemen.** Het is een grid (steeds dezelfde inzet erbij tegen de beweging in) zonder stop. Dat botst met de regels van Cas (geen grid of verliesverdubbeling, hooguit 0,90% per trade) en met het dagverlies van 5% bij FTMO.
- **Beperkingen:** tikken tot en met 22 mei 2026; de tweede instapvoorwaarde is niet gevonden; de 29 mandjes op EURUSD (alle met winst, ook zonder stop) en 3 op BTC zijn te weinig om te toetsen.
- **Maken en narekenen:** `robot/lijst.py` (mandjes en open stand), `robot/motor.cpp` en `robot/toets.py` met de stappen `balken`, `signalen`, `ijk`, `a`, `b`, `kies` en `ftmo`. Nodig: de orderlijst van Cas en de goudtikken van ronde 108 (staan beide niet in de repo).

### Ronde 114, vervolg: dezelfde instappen met 1:1 (vraag van Cas)

**Plan, vastgelegd vóór de uitkomst (23 december 2026)**

- **Regel:** doel even ver weg als de stop, gerekend vanaf de instapprijs, geen bijkopen in een mandje. Het doel krijgt precies zijn prijs, de stop de eerste tik erna.
- **Afstanden (10):** $1, $2, $3, $5, $10 en $15 (de robot zet zelf een doel van $15), en 2, 4, 8 en 16 keer de gemiddelde minuutbalk van 100 minuten.
- **Instappen:** (1) *elke* echte goudorder van de robot apart, ook de bijgekochte, op zijn echte prijs en seconde; (2) alleen de eerste order van elk mandje; (3) de nagebootste signalen S1 tot en met S4, D3 en D4 van juni 2021 tot en met 22 mei 2026, één trade tegelijk.
- **Kosten:** de lage kosten van de robot ($0,12 spread en $5 per lot) en FTMO (1,45 bp spread, 0,14 bp commissie, 1,7 bp rente per nacht voor een koop).
- **Eis (zelfde als B):** na FTMO-kosten positief vóór en na september 2024, minstens 5 van de 6 jaren positief en een t-waarde van minstens 2. Voor de echte orders (alleen 2024–2026) alle drie de jaren positief en t minstens 2.
- **Ook gemeten:** beide FTMO-fases binnen 90 dagen bij 0,90% risico per trade.

**Uitkomst stap 1 (1:1 op de echte orders en op de signalen).** 80 versies met FTMO-kosten, 14 positief, 1 haalt de eis: *elke* echte order apart op 16 minuutbalken (60% winst, t = 2,4, 621 orders). Bij 80 versies is één zo'n uitschieter te verwachten. De eerste order alleen is kop of munt (49 tot 52% bij $5 en verder). Op de echte lijst wint een latere order vaker: 1e 51%, 2e en 3e 60%, 4e tot 6e 64%, 7e en verder 62% (bij $10). Maar gelijk gewogen per mandje is t maar 1,0 tot 1,7, en de lijst bestaat alleen omdat alle mandjes terugkwamen.

**Plan stap 2, vastgelegd vóór de uitkomst:** klopt *"wacht tot de robot al een paar keer had bijgekocht en neem dan één trade op 1:1"* ook op jaren die niemand gezien heeft?

- Nagebootste mandjes van S3, S4, D3 en D4 vanaf juni 2021 (bijkopen en sluiten zoals de robot, hooguit een dag). Neem alleen de order met nummer 1, 2, 3, 5 of 8: één trade per mandje, één tegelijk, geen grid. Afstand $5, $10, 8 en 16 minuutbalken, FTMO-kosten: 4 × 5 × 4 = 80 versies.
- **Eis:** juni 2021 tot en met augustus 2024 positief met t minstens 2 en minstens 3 van de 4 jaren positief, daarna 2024 (vanaf september), 2025 en 2026 elk positief. Ook de buren (nummer of afstand ernaast) positief op de oude jaren.
- Haalt iets de eis: 90 dagen bij 0,90% per trade, naast 1.3, en OANDA 2006–2021 als extra controle.

**Plan stap 3, vastgelegd vóór de uitkomst:** dezelfde instappen (S1 tot en met S4, D3, D4 en de echte eerste orders) met doel 0,5, 2 of 3 keer de stop, stop $2, $5, $10, 8 of 16 minuutbalken, FTMO-kosten: 7 × 3 × 5 = 105 versies, zelfde eis.

### Uitkomst vervolg: met 1:1 is het kop of munt

Stop en doel allebei $10 (de gunstigste gewone afstand), FTMO-kosten, 0,90% risico per trade. Nodig om de kosten te betalen: 51% winst.

| Jaar | Nagebootst (S4): winst, resultaat | Echte eerste orders: winst, resultaat |
|---|---|---|
| 2021 (vanaf juni) | 53%, +2% | – |
| 2022 | 54%, +8% | – |
| 2023 | 53%, +5% | – |
| 2024 | 57%, +17% | 57%, +8% (vanaf september) |
| 2025 | 48%, −14% | 48%, −8% |
| 2026 (t/m 22 mei) | 45%, −13% | 52%, +1% |
| Samen | 51%, +5% in 5 jaar | 51%, +1% in 21 maanden |

- Dichterbij is slechter, want dan wegen de kosten zwaarder: bij $1 wint 32 tot 38% en is 54% nodig, bij $5 44 tot 49% tegen 51%.
- **Beide FTMO-fases binnen 90 dagen:** 0% bij S4 en D4 vanaf $5, hooguit 0,8% over alle versies (ook met de echte eerste orders).
- **Elke echte order apart op 1:1** won 57% bij $10, maar elk jaar minder: 68% in 2024, 55% in 2025, 35% in 2026.
- **Stap 2, wachten tot er al is bijgekocht:** 80 versies, geen enkele met t van minstens 2 op juni 2021 tot en met augustus 2024 (hoogste 1,2). Afgewezen: het patroon op de echte lijst komt niet terug op jaren die niemand gezien had.
- **Stap 3, andere verhouding (2:1, 1:2, 1:3):** 105 versies, 18 positief, geen met t van minstens 2 (hoogste 1,4). Afgewezen.
- **Dus:** met een vaste stop is de robot niet meer gevaarlijk per trade, maar er blijft ook geen winst over. De 98% winst kwam van bijkopen zonder stop.
- **Narekenen:** `robot/toets.py` met de stappen `een`, `later` en `verhouding`.

## Ronde 115: op tijd opnieuw beginnen, en markten die nog nooit getest zijn (Claude)

**Vraag van Cas (23 december 2026):** "Ga door met verbeteren van 1.3 voor de 90 dagen."

**Waarom dit.** Bijna alle missers van 1.3 zijn "tijd op": de rekening zakt een paar procent, de rem zet het risico laag en de rest van de 90 dagen gaat op aan terugkruipen. Ronde 107 wachtte met opnieuw beginnen tot een rekening kwijt was (met 1,25 keer het risico en zonder rem). Nog nooit gemeten: 1.3 precies zoals hij is, en een challenge die achterloopt **op tijd stoppen**. Een nieuwe rekening op 0% staat bij dezelfde trades altijd beter dan een rekening in de min, en de rem staat weer uit. Dit kan Cas met de hand doen, er hoeft niets voor gebouwd te worden.

**Plan A en B, vastgelegd vóór de uitkomst (23 december 2026)**

- **Rekenwijze:** voor elke kalenderdag als startdag het pad van fase 1 en van fase 2 uit de motor (stand aan het begin van elke dag). Daarna de challenges aan elkaar rijgen. Dezelfde 183 starts per jaar als altijd. Controle: zonder stopregel moet er precies 1.3 uitkomen (68/76/137/80 bij FTMO), en met wachten tot verlies precies de herstart van ronde 107.
- **A1. Stoppen op verlies** (alleen in fase 1): staat de rekening aan het begin van een dag X procent of meer onder de start, dan stoppen en dezelfde dag een nieuwe. X = 1, 2, 3, 4, 5, 6, 8.
- **A2. Stoppen op tijd:** na N dagen in fase 1 nog geen G procent winst: opnieuw beginnen. N = 15, 20, 30, 40; G = 0, 2, 4.
- **A3. Samen:** X uit A1 en (N, G) uit A2 tegelijk, alleen de beste twee van elk.
- **Basis:** 1.3 zoals hij is, en 1.3 met vast risico zonder rem (1 en 1,25 keer). Hoogstens 2, 3 of 5 challenges per start van 90 dagen. De laatste challenge wordt nooit vrijwillig gestopt.
- **Kiezen:** oude jaren 2018–2022, FTMO en eigen broker samen (van 1.830), per aantal challenges de beste. Een regel telt alleen als zijn buren (X of N ernaast) ook beter zijn dan wachten tot verlies.
- **Controle, één keer op 2023–2026:** MT5 FTMO, eigen broker, OANDA FTMO, extra glijden. **Beter dan de herstart van ronde 107** als bij evenveel challenges de som minstens 40 van 2.928 hoger is, geen meting meer dan 9 lager en het zwakste jaar niet lager; of als hij even goed is met duidelijk minder verloren rekeningen.
- **B. Plafond:** achteraf per start de allerbeste dag kiezen om opnieuw te beginnen. Haalt zelfs dat geen 85% in elk jaar, dan kan geen enkele herstartregel op 1.3 dat.
- **Meten zoals FTMO werkt:** overal 2 dagen controle tussen fase 1 en 2 (ook bij de vergelijking), en bij vast risico hoogstens 2% verlies per idee, zoals in ronde 107.
- **Altijd erbij:** hoeveel challenges gemiddeld, hoeveel rekeningen echt kwijt, en dat Cas hier nog geen ja op heeft gezegd.

**Uitkomst op de oude jaren** (FTMO + eigen broker, van 1.830; ijking klopt: zonder stopregel 7/67/63/36/9 en 18/61/54/32/9, opnieuw na verlies samen 996 zoals in ronde 110)

| Basis | Hoogstens | Wachten tot verlies | Beste regel | Som |
|---|---|---|---|---|
| 1.3 zoals hij is | 2 | 322 (gelijk aan één challenge) | na 40 dagen nog onder de start | **421** |
| 1.3 zoals hij is | 3 | 322 | na 30 dagen nog onder de start | **451** |
| 1.3 zoals hij is | 5 | 322 | −3%, of na 15 dagen onder de start | **481** |
| Vast risico 1,25 keer, zonder rem | 2 | 768 | na 40 dagen nog onder de start | 775 |
| Vast risico 1,25 keer, zonder rem | 3 | 972 | na 40 dagen nog onder de start | 979 |
| Vast risico 1,25 keer, zonder rem | 5 | 996 | −4%, of na 15 dagen onder de start | **1.058** |

Vast risico 1 keer is bij elk aantal slechter dan 1,25 keer. De buren van alle zes regels zijn ook beter dan of gelijk aan wachten. **Naar de controle, vastgelegd vóór het kijken:** deze zes regels, precies zo.

**B. Plafond** (achteraf altijd op de beste dag opnieuw begonnen, 2 dagen controle): 1.3 zoals hij is 129/103/178/86 (FTMO, 68%, zwakste jaar 47%), oude jaren 44%. Vast risico zonder rem 179/157/183/157 (FTMO, 92%, zwakste 86%), OANDA 90% (zwakste 80%), oude jaren 74% (zwakste 54%). Met 1.3 zoals hij is kan dus geen enkele herstartregel 85% halen, met vast risico alleen als hij bijna perfect timet.

**Controle A, één keer op 2023–2026** (geslaagd per meting van 732: FTMO, eigen broker, OANDA, extra glijden; overal 2 dagen controle)

| Basis en regel | Som van 2.928 | FTMO 2023/24/25/26 | Challenges per start | Echt kwijt per start |
|---|---|---|---|---|
| 1.3, één challenge | 1.270 (43%) | 49/72/139/66 | 1,0 | 0,00 |
| 1.3, hoogstens 2, na 40 dagen onder de start | **1.401 (48%)** | 62/73/151/69 | 1,5 | 0,00 |
| 1.3, hoogstens 3, na 30 dagen onder de start | 1.461 (50%) | 67/74/157/72 | 1,9 | 0,00 |
| 1.3, hoogstens 5, −3% of 15 dagen | 1.512 (52%) | 57/76/168/74 | 2,9 | 0,00 |
| Vast risico, één challenge | 1.433 (49%) | 91/85/120/71 | 1,0 | 0,5 |
| Vast risico, hoogstens 2, wachten tot verlies | **2.095 (72%)** | 143/119/180/91 | 1,5 | 0,7 |
| … hoogstens 2, na 40 dagen onder de start | 2.028 (69%) | 135/115/174/91 | 1,55 | 0,7 |
| Vast risico, hoogstens 3, wachten tot verlies | 2.308 (79%) | 157/134/182/103 | 1,7 | 0,8 |
| … hoogstens 3, na 40 dagen onder de start | 2.256 (77%) | 148/129/181/103 | 1,85 | 0,8 |
| Vast risico, hoogstens 5, wachten tot verlies | 2.353 (80%) | 159/134/182/108 | 1,9 | 0,9 |
| … hoogstens 5, −4% of 15 dagen | 2.407 (82%) | 168/151/182/99 | 2,9 | 0,3 |

- **1.3 zoals hij is wordt een beetje beter van op tijd opnieuw beginnen** (+131, elke meting hoger, ook op de oude jaren +99), zonder verloren rekeningen en zonder iets te bouwen. Maar voor hetzelfde geld (1,5 challenge) haalt de versie zonder rem 72%.
- **Bij vast risico helpt op tijd stoppen niet:** bij 2 en 3 challenges is het slechter, bij 5 is de som +54 maar het zwakste jaar zakt van 108 naar 99 en het kost een challenge meer. Eis niet gehaald.
- 85% in elk jaar wordt met geen enkele regel gehaald. 2026 blijft het probleem.

**Vervolg A4, vastgelegd vóór de uitkomst: kan de snelle versie zelf nog sneller of zuiniger?** Zelfde signalen, geen rem, na verlies een nieuwe, hoogstens 2, 3 of 5 challenges. Nog niet gemeten: risico 1,5 en 1,8 keer (goud en Azië staan dan op het maximum van 0,90%, BTC op 0,75 en 0,90%), plafond open risico 6 en 7,5% bij 2 en 3 challenges, en 3% in plaats van 2% per idee. 3 × 3 × 2 = 18 versies. Kiezen op de oude jaren (FTMO + eigen broker) bij hoogstens 2 challenges, want daar telt elke rekening het meest; de buren moeten ook beter zijn dan nu (768). Controle één keer op de vier metingen: som minstens 40 hoger, geen meting meer dan 9 lager, zwakste jaar niet lager.

**Uitkomst A4: afgewezen.** Op de oude jaren was 3% per idee de beste bij hoogstens 2 challenges (880 tegen 768, buren 844 en 851). Bij de controle zakt de som van 2.095 naar 1.973 (OANDA 474 naar 416). Hoger risico (1,5 en 1,8 keer) en een ruimer plafond (6 en 7,5%) geven bij 2 challenges niets (762–834). De snelle versie blijft dus zoals in ronde 107.

**A5, vastgelegd vóór de uitkomst: rustiger in fase 2 bij de snelle versie.** In fase 2 is het doel maar 5% en de verliesgrens gelijk. 1.3 handelt daar daarom op 0,8 keer, maar de snelle versie heeft dat nooit gehad. Risico in fase 2 keer 0,5 / 0,65 / 0,8 (nu 1,0), de rest gelijk. Kiezen op de oude jaren bij hoogstens 2 challenges (nu 768), de buren ook beter; dan één controle met dezelfde eis als bij A4.

**C. Nieuwe markten en nieuwe informatie**

- **Markten die nooit getest zijn (cacao, koffie, katoen, stookolie):** geen bruikbare koersen gevonden. Hugging Face heeft ze niet, Nasdaq Data Link en de EIA weigeren (403), Alpha Vantage geeft alleen maandkoersen, en de cacaobond ICCO zet zijn cijfers achter een abonnement. **Wat ontbreekt:** een MT5-export van COCOA.c, COFFEE.c, COTTON.c en HEATOIL.c (H1, vanaf 2018 of zo ver mogelijk).
- **Wel nieuw: posities van grote handelaren (COT).** De CFTC weigerde ons in ronde 33 en 96, maar dezelfde openbare weekcijfers (1986 tot en met 27 oktober 2026) staan nu op Hugging Face (`dragonlimited/Dragon-Finance-Commodities`, Amerikaans overheidswerk). Goudfutures vanaf 2006, bitcoinfutures vanaf april 2018. Nooit getest op 1.3.

**Plan C, vastgelegd vóór de uitkomst**

- **Wanneer bekend:** cijfer van dinsdag, pas gebruikt vanaf de dinsdag erna (officieel vrijdagavond, met feestdag maandag). Tijdens een stilstand van de CFTC alles pas op één late datum: oktober 2013 (1 november 2013), dec 2018 – maart 2019 (12 maart 2019), feb – maart 2023 (21 maart 2023), oktober 2025 – januari 2026 (27 januari 2026).
- **Zes standen:** netto positie van speculanten als deel van alle open contracten: (1) hoger of lager dan het midden van de laatste 52 weken, (2) niet bij de hoogste 20% van 52 weken, (3) stijgend of dalend over 4 weken, (4) over 13 weken; (5) kleine handelaren stijgend of dalend over 4 weken; (6) open contracten stijgend of dalend over 4 weken. Samen 11 voorwaarden, op de goudtrend en op de BTC-trend: 22 versies. Voorwaarde niet waar = geen nieuwe instap, open trades lopen gewoon door.
- **Kiezen, elk onderdeel los bij FTMO-kosten:** Sharpe minstens 0,15 hoger dan nu in beide oude helften (goud 2007–2014 en 2015–2022; BTC 2018–2020 en 2021–2022), en bij (1), (3) en (4) moet het tegendeel in beide helften slechter zijn dan nu. **Daarna als rekening** in 1.3 op 2018–2022: minstens 386 van 1.830 (nu 356). **Daarna één controle** op 2023–2026: som van vier metingen minstens 40 hoger, geen meting meer dan 9 lager, zwakste jaar niet lager.
- **Alleen ter informatie:** zegt een stand iets over de koers van de week erna (goud, zilver, dollarindex, BTC)?

**Uitkomst A5: afgewezen.** Oude jaren, hoogstens 2 challenges: 0,8 keer 732, 0,65 keer 745, 0,5 keer 708, tegen 768 nu. Ook bij 3 en 5 challenges slechter. Rustiger in fase 2 kost bij de snelle versie te veel tijd. Geen controle nodig.

**Uitkomst C, stap 1 (los onderdeel, FTMO-kosten, alleen oude jaren): 2 van de 22 halen de eis.**

| Voorwaarde | Goud 2007–2014 | Goud 2015–2022 | Tegendeel |
|---|---|---|---|
| Nu, altijd instappen | 0,43 | 0,16 | |
| **Speculanten kopen bij (4 weken)** | **0,61** (+10,3% per jaar) | **0,55** (+10,6%) | 0,02 / −0,22 |
| Positie boven het midden van 52 weken | 0,53 | 0,58 | 0,05 / −0,19 |

| Voorwaarde | BTC 2018–2020 | BTC 2021–2022 | Tegendeel |
|---|---|---|---|
| Nu | 1,52 | −0,43 | |
| **Positie onder het midden van 52 weken** | **1,74** | **−0,03** | 0,20 / −0,56 |

Bij toeval verwacht je er ongeveer één. Daarom eerst een extra toets op dezelfde oude jaren.

**Stap 1b, vastgelegd vóór de uitkomst: is het stevig?** Goud: bijkopen over 2, 3, 5, 6 en 8 weken in plaats van 4, het cijfer een week later weten, en het midden van 26, 104 en 156 weken. BTC: midden van 26, 39 en 78 weken en een week later. Stevig = minstens 3 van de buren 3, 5, 6 weken en "een week later" geven in beide helften minstens +0,10. Bij BTC minstens 3 van de 4 buren. Wat niet stevig is, gaat niet verder.

**Stap 2, vastgelegd vóór de uitkomst: als rekening in 1.3.** (a) goudtrend alleen instappen als speculanten bijkopen, gewicht 0,70% zoals nu; (b) zelfde met 0,90%; (c) 0,90% als ze bijkopen en anders 0,35%; (d) BTC-trend alleen onder het midden, 0,50% zoals nu; (e) zelfde met 0,75%; (f) de beste van a–c samen met de beste van d–e. Kiezen op 2018–2022, FTMO + eigen broker: minstens 386 van 1.830 (nu 356). Ook in de snelle versie met hoogstens 2 challenges (nu 768, minstens 800) en 5 (nu 996). Daarna één controle op 2023–2026 met de eis uit plan C.

**Uitkomst stap 1b: niet stevig, C stopt hier.** Verschil met nu, 2007–2014 / 2015–2022: goud bijkopen over 3 weken −0,07 / +0,12, 5 weken −0,02 / +0,44, 6 weken −0,02 / +0,13, een week later weten 0,00 / +0,65. Geen van de vier haalt +0,10 in beide helften; over 2 weken is het zelfs omgekeerd (−0,41 / −0,14). BTC: 26 weken −0,01 / +0,15, 39 weken 0,00 / +0,54, 78 weken −0,54 / +0,66, een week later +0,15 / −0,26: ook 0 van 4. **Volglijst, niet inbouwen:** goudtrades in weken waarin speculanten juist afbouwen (3 tot 6 weken) waren in beide oude helften slechter dan gemiddeld (−0,19 tot −0,41 en −0,01 tot −0,41). 2023–2026 is hiervoor niet bekeken.

**A6, vastgelegd vóór de uitkomst: beginnen met 1.3, daarna pas de snelle versie.** De eerste challenge is 1.3 zoals hij nu draait (rem aan, bijna nooit een rekening kwijt). Loopt hij achter volgens een regel uit A1 of A2, dan is de tweede (en derde) challenge de snelle versie, want dan is er minder tijd. Kiezen op de oude jaren bij hoogstens 2 challenges (vergelijken met snel + snel: 768) en hoogstens 3 (972); de buren mogen hoogstens 30 lager zijn dan de beste. Naar de controle als hij minstens even goed is, of hoogstens 40 lager met minstens de helft minder verloren rekeningen. Eis bij de controle: som hoogstens 40 van 2.928 lager dan snel + snel, zwakste jaar niet meer dan 9 lager, en minstens de helft minder verloren rekeningen.

**Uitkomst A6: afgewezen.** Oude jaren, hoogstens 2 challenges: eerst 1.3 en daarna snel haalt 591 (beste regel: na 30 dagen onder +2%), snel + snel 768. Bij hoogstens 3: 770 tegen 972. Er gaan wel half zoveel rekeningen verloren, maar het verschil is veel groter dan de toegestane 40.

**Posities en de week erna (alleen informatie, t/m 2022):** goud 821 weken, geen enkele stand haalt t 0,7. BTC 198 weken, hoogste t 2,1 van twaalf toetsen (lage positie: +2,4% per week, hoge −0,7%). Dat past bij toeval.

**Wat er overblijft: de ladder bij FTMO-kosten** (183 starts per jaar, 2 dagen controle tussen de fases)

| Versie | 2023 | 2024 | 2025 | 2026 | Samen | 2018–2022 | Gekocht | Echt kwijt per start |
|---|---|---|---|---|---|---|---|---|
| 1.3, één challenge | 27% | 39% | 76% | 36% | 45% | 18% | 1,0 | 0,00 |
| 1.3, na 40 dagen in de min een nieuwe | 34% | 40% | 83% | 38% | 48% | 23% | 1,5 | 0,00 |
| Snelle versie, hoogstens 2 | 78% | 65% | 98% | 50% | **73%** | 41% | 1,5 | 0,73 |
| Snelle versie, hoogstens 3 | 86% | 73% | 99% | 56% | 79% | 50% | 1,7 | 0,84 |
| Snelle versie, hoogstens 5 | 87% | 73% | 99% | 59% | 80% | 51% | 1,9 | 0,89 |

- **Conclusie ronde 115:** ruim 60 regels om eerder te stoppen of te wisselen, 20 snellere of rustiger versies en 22 voorwaarden met een nieuwe bron leveren niets beters op dan "vast risico, geen rem, na verlies een nieuwe" uit ronde 107. Bij evenveel aankopen (1,5) scheelt dat 25 procentpunt met 1.3. De winst van ronde 107 zit voor het grootste deel in de tweede challenge (50% → 73%), de derde geeft nog 6 punten en de vierde en vijfde samen 1.
- **Prijs van de snelle versie met hoogstens 2:** in 23% van de starts zijn beide rekeningen kwijt (oude jaren 49%), 4% loopt nog als de 90 dagen om zijn. De helft van de geslaagde starts is binnen 34 dagen klaar.
- **Het echte kantoor nagebootst bij FTMO-kosten** (V27.46, 10.000 dollar, "elke 5 minuten" en "meteen"): MT5 70% en 71% (zwakste jaar 54%), OANDA 65% en 63% (zwakste jaar 49% en 41%). 1.3: 45–48% en 39–44%.
- **Kruiscontrole:** de losse ketting (`mini/optijd.py`) geeft bij 1, 2, 3 en 5 challenges per jaar precies dezelfde aantallen als de motor (`p38.cjs` met `poging`). Een dag later stoppen of opnieuw kopen verandert niets (1.3 met 40 dagen: 1.401 / 1.409 / 1.400 / 1.402 bij 0 tot 3 dagen uitstel).
- **Niet ingebouwd.** De snelle versie wacht op een duidelijk ja van Cas. FTMO keurt steeds opnieuw kopen met te groot risico af; met hoogstens 2 challenges en 2% per idee is dat risico kleiner, niet weg.

**Herhalen:** `mini/optijd.py` (invoer en stappen staan bovenaan), `mini/cot.py lees`, `standen` en `buren`, daarna `TVW_PREMIE=<map>/standen-goud.json TVW_OUD=<map> node o2/p110k.cjs T oud 0/1 <map>/standen-goud-lijst.json` (BTC: `B`). Weekcijfers en koersen staan niet in de repo.
