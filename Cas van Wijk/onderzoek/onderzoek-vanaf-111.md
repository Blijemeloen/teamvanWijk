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
