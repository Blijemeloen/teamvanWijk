# Onderzoek vanaf ronde 122

Vervolg op `onderzoek-vanaf-116.md` (ronde 116–121). Doel blijft: beide fases van de FTMO 2-Step samen binnen 90 dagen, in elk startjaar 2023–2026 minstens 85% van de starts, hoogstens 0,90% gepland risico per trade. De demo is gestopt (ronde 121). 1.3 en 1.3 Plus blijven zoals ze zijn.

## Ronde 122 — "Verbeter de 1.3 strategie": veel kleine voordelen samen (24 december 2026)

**Waarom anders dan eerst.** Tot nu toe moest elk nieuw onderdeel in zijn eentje sterk genoeg zijn. Fondsen werken anders: veel zwakke regels op veel markten naast elkaar. Tien regels met een Sharpe van 0,3 die weinig op elkaar lijken, geven samen ongeveer 0,9. Dat is hier nog nooit getest. Ook nieuw: vijftien markten zonder eerdere toets, dollar-rente, kracht en rente over vijftien munten, seizoenen en de Fed-cyclus.

**Plan, vastgelegd vóór de uitkomsten.** Kiezen op oude jaren in twee helften, 2023–2026 blijft dicht. Kosten "hoog" uit `breed/markt.py` (twee keer de spread van FTMO plus glijden) en rente per nacht.

- **A. Trendjacht als derde onderdeel.** In ronde 112 haalde "elke maand de sterkste 2 van 68 trendlijnen op 12 maanden kracht" 0,82 / 0,55 (snelle regel) en 0,76 / 0,60 (ruime regel). Afgewezen omdat t 2,6 onder de 3 bleef, en nooit op 2023–2026 bekeken. Nu zonder goud en BTC, want die zitten al in 1.3: 32 markten, koop en verkoop apart. *Hoofdversie:* de beste 2, gemiddelde van de snelle en de ruime regel. *Buren:* beste 1, 3 en 4; 6, 9 en 15 maanden; alleen snel; alleen ruim.
- **B. Nieuwe markten.** USDMXN, USDZAR, USDSEK, USDNOK, USDPLN, USDHUF, USDCZK, USDSGD, USDCNH, EURNOK, EURPLN, EURHUF, EURCZK, Nederland 25 en Spanje 35, met de vaste dagtrend van ronde 99 (richting over 1, 3 en 12 maanden). Renteverschil van de centrale banken met 2% per jaar opslag per kant. De spreads bij FTMO zijn niet bekend; geschat op 2,5 tot 8 bp naar andere brokers, en "hoog" is weer het dubbele. *Buren:* alleen 3 maanden, alleen 12 maanden, alleen paren met de dollar, alleen paren met de euro. Haalt B de eis, dan komen deze markten ook in de trendjacht.
- **C. Valuta op rente en kracht**, elke maand opnieuw.
  - *C1 dollar-rente* (Lustig, Roussanov en Verdelhan, 2014): is de gemiddelde rente van zeven landen hoger dan die van Amerika, dan alle zeven munten kopen tegen de dollar, anders verkopen. *Buren:* vijftien munten, mediaan, gemiddelde van 3 maanden, alleen bij minstens 0,25% verschil.
  - *C2 kracht* (Menkhoff e.a., 2012): de drie munten die 12 maanden het meest stegen kopen, de drie zwakste verkopen, uit vijftien munten. *Buren:* 3 en 6 maanden, twee tegen twee, vijf tegen vijf, alleen de acht grote.
  - *C3 rente over vijftien munten:* de vier hoogste rentes kopen, de vier laagste verkopen. Met acht munten viel dit in ronde 120 af; de peso, rand, forint en zloty waren er toen niet bij. *Buren:* drie, vijf, alleen met de trend van 3 maanden mee.
- **D. Seizoenen** (Keloharju, Linnainmaa en Nyberg, 2016): elke maand de vijf markten kopen die in deze kalendermaand in eerdere jaren gemiddeld het best waren, de vijf slechtste verkopen. Dertig markten (zeven dollarparen, elf indexen, energie, metalen, granen), minstens vijf jaar geschiedenis, dus vanaf 2011. *Buren:* drie, acht, alleen grondstoffen, zonder deling door de beweeglijkheid.
- **E. Fed-cyclus** (Cieslak, Morse en Vissing-Jorgensen, 2019): Amerikaanse indexen stijgen vooral in de even weken na een rentebesluit. Kopen op handelsdag −1 t/m 3, 9 t/m 13, 19 t/m 23 en 29 t/m 33 na het laatste geplande besluit. *Buren:* alleen week 0, alleen week 2, 4 en 6, alleen US500. *Tegendeel:* de oneven weken moeten in beide helften slechter zijn.
- **F. Alles samen zonder te kiezen:** A t/m E (zeven hoofdversies) met evenveel risico, wat er ook uitkomt. *Buren:* telkens één van de zeven weg.
- **G. Regels kiezen op lange historie.** Bibliotheek: alle groepstoetsen van ronde 99, de trendlijnen van ronde 112 per groep, A1–A4, B1–B4 en C1–C3 van ronde 120, en A t/m E hierboven; ook het spiegelbeeld van regels zonder nachtrente. Elke januari elke regel met t minstens 2 over alle jaren daarvoor (minstens vijf), allemaal met evenveel risico, dus vanaf 2012. *Buren:* t 1,5, 2,5 en 3; alleen de laatste acht jaar.
  - **Niet blind:** van vier regels die hier zeker gekozen worden is 2023–2026 al bekend, en die vielen tegen (openingsgat −0,66, betaaldagen yen −0,02, valuta na de maandfixing −0,95, indexen eind van de maand +0,24). Ze blijven er toch in, want achteraf weglaten zou vals spelen zijn.
- **Eis per onderdeel:** Sharpe na hoge kosten minstens 0,5 in béide oude helften (A, B, C, E: 2007–2014 en 2015–2022; A vanaf 2008; D en F: 2011–2016 en 2017–2022; G: 2012–2016 en 2017–2022), en minstens de helft van de buren positief in beide helften.
- **Daarna op de rekening** van 2018–2022, naast 1.3 Plus: dagwinst van het onderdeel om middernacht bijgeboekt, met de rem van 1.3, zo groot dat het gemiddeld 0,5% per dag beweegt (buren 0,35% en 0,7%). Minstens 402 van 1.830 geslaagd (1.3 Plus: 372), hoogstens 2 procentpunt meer rekeningen kwijt, buren ook boven 372.
- **Eén controle op 2023–2026:** som van de vier metingen minstens 40 hoger dan 1.383 van 2.928, geen jaar per meting meer dan 9 lager, zwakste jaar bij FTMO niet lager.
- **Toeval:** negen hoofdversies. Een regel zonder voordeel haalt met ongeveer 0,6% kans in beide helften 0,5; bij negen samen ongeveer 5%.

**Uitkomst per onderdeel op de oude jaren** (Sharpe na hoge kosten, eerste / tweede oude helft, eis 0,5 / 0,5)

| Onderdeel | Hoofdversie | Buren |
|---|---|---|
| A trendjacht zonder goud en BTC | +0,64 / **+0,49** | beste 1 +0,70 / +0,81; beste 3 +0,34 / +0,32; beste 4 +0,10 / +0,22; 6, 9 en 15 maanden +0,30 / +0,73, +0,08 / +0,54, +0,40 / +0,68; snel +0,62 / +0,47; ruim +0,61 / +0,45 |
| B nieuwe markten | −0,65 / −1,25 | alle vier negatief in beide helften |
| C1 dollar-rente | −0,65 / −0,13 | geen enkele positief in beide helften |
| C2 kracht, vijftien munten | −0,36 / −0,64 | alle vijf negatief |
| C3 rente, vijftien munten | −0,15 / −0,12 | geen enkele positief in beide helften |
| D seizoenen | −1,00 / −0,55 | alle vier negatief |
| E Fed-cyclus | +0,29 / −0,16 | week 2, 4 en 6 +0,13 / +0,04; het effect is na 2015 weg |
| F alles samen zonder te kiezen | −1,11 / −0,73 | alle zeven negatief |
| **G regels gekozen op lange historie** | **+0,97 / +1,21** | t 1,5 +1,04 / +0,85; t 2,5 +1,06 / +1,15; t 3 +1,09 / +1,11; laatste acht jaar +0,90 / +0,99 |

- **B, C, D en F vallen af.** Zonder spread blijft er ook niets over: posities die weken blijven staan betalen bij FTMO 2 tot 7% nachtrente per jaar over de hele inzet, en dat is meer dan deze effecten opleveren. E is na publicatie verdwenen.
- **A mist de eis op 0,014** (precies +0,645 / +0,486), maar alle acht buren zijn positief in beide helften. Bij gewone FTMO-kosten (één keer de spread) +0,95 / +0,63.
- **G haalt de eis ruim.** Bibliotheek van 197 regels, 8 tot 12 gekozen per jaar. Vaste klanten: openingsgat op indexen, betaaldagen van de yen, IBS-koop op Amerikaanse indexen, kopen vóór het rentebesluit, indexen eind van de maand, valuta na de maandfixing, olie op woensdag. Weggelaten uit het plan: B1–B3 en C1–C3 van ronde 120 (B1, B2 en C1–C3 verloren in minstens één helft en komen nooit aan t 2; B3 is dezelfde trade als B4).
- **Let op bij G:** de bibliotheek is in 2026 gemaakt uit artikelen die de oude jaren kennen. De keuze per januari is eerlijk, de lijst waaruit gekozen wordt niet helemaal.

**Vervolg, vastgelegd vóór de rekening.** G gaat door volgens plan. A gaat als afwijking ook door, met dezelfde eisen. Op 2018–2022 naast 1.3 Plus: A en G elk op 0,35, 0,5 en 0,7% beweging per dag, en samen op 0,35 + 0,35%. **Controle op 2023–2026:** A en G krijgen elk één controle als hun hoofdversie (0,5%) de rekening-eis haalt. Dat zijn er dus hoogstens twee in plaats van één. A is de zuivere: die heeft nog niemand op 2023–2026 gezien. Van G weet ik al dat vier regels tegenvielen.

**Uitkomst rekening op 2018–2022** (van 1.830, FTMO + eigen broker, eis 402)

| Naast 1.3 Plus | 0,35% per dag | 0,5% (hoofdversie) | 0,7% | Kwijt |
|---|---|---|---|---|
| niets | | 372 | | 0,3% |
| A trendjacht | 409 | **413** | 443 | 0,3% |
| G regels op lange historie | 405 | **435** | 508 | 0,2% |
| A en G samen, elk 0,35% | | 448 | | 0,2% |

Allebei halen ze de eis en geen buur zakt onder 372. Dus nu voor A en G elk één controle op 2023–2026.

**Uitkomst van de twee controles op 2023–2026** (van 183 per jaar, 2023/2024/2025/2026, eis samen 1.423)

| Meting | 1.3 Plus | met A trendjacht | met G lange historie |
|---|---|---|---|
| MT5, FTMO-kosten | 65/84/120/72 | 76/85/125/73 | 80/83/122/68 |
| MT5, eigen broker | 72/86/145/74 | 83/94/136/73 | 83/90/152/68 |
| MT5, extra glijden | 62/79/133/72 | 62/79/107/37 | 73/81/113/36 |
| OANDA, FTMO-kosten | 44/71/131/73 | 41/74/118/72 | 50/75/127/63 |
| Samen (van 2.928) | **1.383** | **1.335** | **1.364** |

**Allebei afgewezen.** De losse stromen hadden na 2022 geen voordeel meer: A Sharpe −0,10 (per jaar −1,18 / +0,29 / +0,34 / −0,40), G −0,20 (−0,21 / +1,12 / +0,48 / −1,95). Dit is de vijfde keer dat iets buiten goud en BTC op 2007–2022 goed was en daarna wegviel (openingsgat, betaaldagen, valuta na de maandfixing, trendjacht, en nu de verzameling regels zelf). Eén zo'n uitkomst kan pech zijn, want over vier jaar is een Sharpe maar op ±0,5 nauwkeurig. Vijf samen niet: gemiddeld −0,39 (−0,66, −0,02, −0,95, −0,10, −0,20) waar rond +0,5 werd verwacht. **Zoeken in oude koersen van andere markten levert dus niets op dat blijft werken; niet nog eens doen zonder nieuwe informatie.**

**Hoeveel is toeval? Acht nepstromen zonder enig voordeel** (de dagen van A met per week een gelot teken, gemiddelde precies 0, 0,5% beweging per dag), naast 1.3 Plus bij FTMO-kosten:

| | 2018–2022 (van 915) | 2023–2026 (van 732) |
|---|---|---|
| 1.3 Plus alleen | 182 | 341 |
| Acht nepstromen: gemiddeld (laagste – hoogste) | 183 (125 – 219) | 343 (314 – 357) |
| A trendjacht / G lange historie | 196 / 210 | 359 / 353 |

- Een extra stroom zonder voordeel verandert gemiddeld niets, maar schuift de oude jaren al snel 32 op en de nieuwe jaren 15. **De eis van +30 op de oude rekening is voor een extra stroom dus te makkelijk:** omgerekend naar deze ene meting (+15) halen vier van de acht nepstromen hem ook. Voortaan telt daar de losse Sharpe, en moet de rekening minstens 65 van 915 (twee keer het toeval) beter zijn.
- De winst van A en G in 2023 (76 en 80 tegen 65) valt bijna helemaal binnen het toeval: de nepstromen geven dat jaar tussen 49 en 78.

## Vervolg op ronde 122: het filter alleen als de rekening in de min staat

**Waarom.** Het 60-dagenfilter halveert elke inzet zolang de tactiek uit vorm is, ook als de rekening zelf ruim in de plus staat. Zonder filter (versie D, ronde 117) slagen er meer binnen 90 dagen (oud 407 tegen 372, nieuw 1.477 tegen 1.383), maar op de oude jaren is na een jaar 44% kwijt in plaats van 9%, en in 2026 verliest D 28 van de 183 binnen 90 dagen. Een filter dat pas ingrijpt als er iets te beschermen valt, is nog nooit gemeten.

**Plan, vastgelegd vóór de uitkomst.** Alles blijft 1.3 Plus (1,25 keer risico, rem 0,7/0,4/0,25/0,1, hoogstens 2% per idee, 0,90% per trade), alleen telt het filter pas als het gesloten saldo onder een grens staat. *H1 (hoofdversie):* onder 100% van het startsaldo. *H2:* onder 99,5% (waar de rem begint). *H3:* onder 98%. Nieuw veld `efOnder` in `o2/p38.cjs`; leeg = precies het oude gedrag.
- **Eis op 2018–2022** (FTMO + eigen broker, 1.3 Plus = 372 van 1.830): H1 minstens 402; hoogstens 2 procentpunt meer kwijt binnen 90 dagen; na een jaar niet minder geslaagd dan 1.3 Plus (39%) en hoogstens 2 procentpunt meer kwijt (9%, dus hoogstens 11%); H2 en H3 ook boven 372.
- **Daarna één keer 2023–2026**, met de vaste eisen (som van de vier metingen minstens 1.423 van 2.928, geen jaar per meting meer dan 9 lager, zwakste jaar bij FTMO niet onder 65) en na een jaar hoogstens 2 procentpunt meer kwijt. **Dit is een tweede blik**, geen onafhankelijke controle: H1 ligt tussen 1.3 Plus en D in, en die ken ik allebei al op deze jaren.
- Ook gelden dan de kwartalen: verschil met 1.3 Plus per kwartaal geloot, 5.000 keer.

**Uitkomst op 2018–2022: afgewezen** (FTMO + eigen broker, van 1.830; H1 moest minstens 402 halen)

| Filter telt | Geslaagd in 90 dagen | Kwijt in 90 dagen | Geslaagd in een jaar | Kwijt in een jaar |
|---|---|---|---|---|
| altijd (1.3 Plus) | 372 | 0,3% | 39% | 9% |
| H1 alleen onder 100% | **363** | 0,3% | 38% | 10% |
| H2 alleen onder 99,5% | 361 | 0,4% | 38% | 10% |
| H3 alleen onder 98% | 356 | 0,4% | 38% | 10% |
| nooit (D) | 407 | 1,6% | 42% | 44% |

- Precies andersom dan gedacht. In de plus houdt het filter slechte weken tegen en kost het niets. De winst van D komt helemaal uit rekeningen die al in de min staan en sneller terugkomen, en juist die gaan later ook vaker verloren. Met deze knop is meer geslaagd dus altijd ook meer verloren: het filter van 1.3 Plus staat goed.
- Geen blik op 2023–2026 (eis op de oude jaren niet gehaald). Zonder `efOnder` geeft de motor byte voor byte dezelfde paden als in ronde 117.

**Eindoordeel ronde 122: niets overgenomen. 1.3 en 1.3 Plus blijven precies zoals ze zijn.**

**Maken en narekenen:** `breed/samen.py` (A–F), `breed/lang.py` (G), veld `efOnder` in `o2/p38.cjs`. Paden over een jaar met `"D":365,"duur":"<bestand>"`, daarna `mini/tweede.py`. Bronnen van de gegevens: beleidsrentes van de BIS (`WS_CBPOL_csv_flat.zip`), besluitdagen van federalreserve.gov, dagkoersen `bunqi/OANDA_*` op Hugging Face. Korter dan de rest: NL25 vanaf 2008, USDCNH vanaf 2011, SPN35 vanaf december 2016. De ruwe koersen staan niet in GitHub.

## Ronde 123: nieuwe informatie over goud en BTC zelf

**Waarom.** Ronde 122 liet zien dat voordelen uit andere markten niet blijven. Wat overblijft is informatie die de koers van goud of BTC zelf niet laat zien, en die in dit onderzoek nog nooit is gebruikt. Vier bronnen, allemaal met koersen of tellingen van vóór 2023:

- **A. China-premie op goud.** Hoeveel duurder goud in Shanghai is dan in Londen: slot van het hoofdcontract om 15.00 uur Peking (07.00 UTC), omgerekend met de dollar-yuan van dat moment, tegenover XAUUSD op dezelfde minuut. Signaal = afwijking van het gemiddelde over 60 handelsdagen, gedeeld door de spreiding (zo vallen looptijd en contractwissel grotendeels weg). Positief = Chinezen betalen meer dan normaal. Vanaf 2014. *Buren:* 20 en 120 dagen, en de verandering over 5 dagen.
- **B. Goudmijnen.** Newmont tegen goud over 20 dagen: lopen mijnen voorop, dan is de trend gezond. Vanaf 2016. *Buren:* 10 en 60 dagen.
- **C. Breedte van de cryptomarkt.** Deel van ruim twintig munten dat boven zijn gemiddelde van 20 dagen staat; signaal aan bij minstens de helft. *Buren:* 10 en 50 dagen, en ETH sterker dan BTC over 20 dagen.
- **D. Bitcoins van en naar beurzen** (CoinMetrics, open deel). Netto eruit over 7 dagen = mensen bewaren in plaats van verkopen. *Buren:* 14 en 30 dagen. Let op: de beurs-adressen worden achteraf bijgewerkt, dus de oude waarden weten iets meer dan je toen kon weten.

**Toets, vastgelegd vóór de uitkomst.** Op alle eigen trades van 1.3 bij FTMO-kosten: goudtrend en Azië voor A en B, BTC-trend voor C en D. Het signaal is altijd van de dag ervoor (A: van 07.00 UTC, bruikbaar vanaf 08.00 UTC). Gemeten wordt het verschil in winst per trade (in R) tussen signaal aan en signaal uit. Bij Azië telt het signaal in de richting van de trade (verkopen als de premie onder normaal staat of mijnen achterblijven). Nog vóór de uitkomst verfijnd: de prijs in Shanghai wordt met de contracten onderling teruggerekend naar contant, zodat looptijd en contractwissel er echt uit zijn; D is pas bruikbaar twee dagen na de dag zelf.
- **Eis:** hoofdversie minstens +0,10R verschil in béíde helften (goud 2014–2018 en 2019–2022, mijnen 2016–2018 en 2019–2022, BTC 2018–2020 en 2021–2022), kans op toeval hoogstens 2,5% over de hele oude periode (2.000 keer hetzelfde signaal op een andere plek in de tijd geschoven, minstens 60 dagen), en minstens de helft van de buren positief in beide helften.
- **A ook los:** goud kopen zolang de premie boven normaal is (1% beweging per dag, FTMO-kosten en nachtrente). Eis: Sharpe minstens 0,5 in beide helften.
- **Daarna als rekening** op 2018–2022: trades zonder signaal overslaan, minstens 402 van 1.830 en hoogstens 2 procentpunt meer kwijt, buren boven 372. Dan één keer 2023–2026 met de vaste eisen (som minstens 1.423, geen jaar per meting meer dan 9 lager, zwakste jaar bij FTMO niet onder 65).
- Zes hoofdtoetsen (A en B elk op twee onderdelen), dus ongeveer 15% kans dat er toevallig één door de eerste stap komt; daarom de twee stappen erna.

**Uitkomst losse toets op de oude jaren** (verschil per trade tussen signaal aan en uit, eerste / tweede helft; eis +0,10R / +0,10R en kans op toeval hoogstens 2,5%)

| Bron | Onderdeel | Hoofdversie | Kans op toeval | Buren |
|---|---|---|---|---|
| A China-premie | goudtrend | +0,10 / −0,38R | 81% | alle drie positief tot en met 2018 en −0,41 tot −0,63 erna |
| A China-premie | Azië | +0,16 / +0,02R | 10% | 20 dagen +0,21 / +0,18 (0,7%); 120 dagen +0,07 / −0,15; 5 dagen erbij +0,02 / +0,28 |
| A los goud kopen | | Sharpe +0,05 / −0,19 | | geen buur boven 0,11; altijd kopen −0,52 / +0,30 |
| B goudmijnen | goudtrend | +0,19 / +0,35R | 6,3% | 10 dagen +0,26 / +0,11; 60 dagen −0,29 / +0,11 |
| B goudmijnen | Azië | −0,01 / +0,05R | 39% | rond nul |
| C breedte crypto | BTC-trend | +0,55 / −0,02R | 20% | 10 dagen −0,26 / +0,30; 50 dagen +0,78 / −0,12; ETH sterker −0,40 / +0,03 |
| **D bitcoins van beurzen af** | BTC-trend | **+0,85 / +0,28R** | **1,0%** | 14 dagen +0,47 / −0,25; 30 dagen +0,45 / +0,21 |

- Alleen **D** haalt de eis (ook de helft van de buren). Met uitstroom verdient een BTC-trade ongeveer 0,7R, zonder uitstroom bijna niets. De uitstroom hangt nauwelijks samen met de koers van de week ervoor (0,04), dus het is echt andere informatie.
- A op Azië en B op de goudtrend komen in de buurt maar halen hem niet. De 20-daagse premie bij Azië ziet er het best uit, maar dat was een buur en niet de hoofdversie: volglijst, niet gebruiken.

**Rekening, vastgelegd vóór de uitkomst.** Op 2018–2022 naast 1.3 Plus: *D1* BTC-trades zonder uitstroom overslaan (het plan). *D2* hetzelfde, en met uitstroom 0,90% per trade in plaats van 0,625%, zodat BTC gemiddeld ongeveer evenveel risico houdt. Buren met 14 en 30 dagen voor allebei. Eis: minstens 402 van 1.830, hoogstens 2 procentpunt meer kwijt, buren boven 372. Halen ze het allebei, dan gaat alleen de beste naar de ene controle.

**Uitkomst rekening op 2018–2022** (van 1.830, FTMO + eigen broker, eis 402 en buren boven 372)

| BTC alleen bij uitstroom over | 7 dagen (hoofdversie) | 14 dagen | 30 dagen |
|---|---|---|---|
| D1 anders overslaan | **411** (0,2% kwijt) | 353 | 339 |
| D2 en dan 0,90% per trade | **433** (1,8% kwijt) | 335 | 317 |

- De hoofdversie haalt de eis, **maar de buren niet: volgens het plan valt D dus af.** Per jaar verdient een BTC-trade met / zonder uitstroom over 7 dagen: 2018 +0,66 / −0,15R, 2019 +1,68 / +0,40, 2020 +0,83 / +0,55, 2021 +0,27 / −0,29, 2022 −0,13 / −0,13.
- **Afwijking van het plan, vastgelegd vóór de uitkomst:** ik kijk toch één keer op 2023–2026, met alleen de beste (D2, 7 dagen). De 7 dagen lagen vooraf vast en zijn niet uit de buren gekozen, en deze bron is op die jaren nog nooit bekeken. Omdat de buren-eis niet gehaald is, kan hij hierna hoogstens op de volglijst komen. Haalt hij de vaste eisen niet, dan is hij definitief van tafel.

**Uitkomst controle 2023–2026** (van 183 starts per jaar, D2 = BTC alleen bij 7 dagen uitstroom en dan 0,90% per trade)

| Meting | 1.3 Plus | D2 |
|---|---|---|
| **MT5, FTMO-kosten** | 65/84/120/72 | **84/87/149/69** |
| MT5, eigen broker | 72/86/145/74 | 82/89/151/73 |
| MT5, extra glijden | 62/79/133/72 | 77/84/138/68 |
| OANDA, FTMO-kosten | 44/71/131/73 | 52/74/144/55 |
| Samen (van 2.928) | 1.383 | 1.476 |

- Samen boven de eis (1.423) en zwakste FTMO-jaar 69 (eis 65), maar OANDA zakt in 2026 met 18 (eis hoogstens 9).
- **Vraag van Cas: wat heeft OANDA met de challenge te maken?** Niets: er wordt bij FTMO via MT5 gehandeld, OANDA is alleen een tweede koersbestand. Vanaf nu beslist OANDA niet meer mee; het blijft hoogstens een extra blik. Zonder OANDA: 1.151 tegen 1.064 van 2.196, grootste daling in een jaar 4. Dan haalt D2 de vaste eisen van de controle wel.
- Per trade is het beeld minder mooi: 2023–2026 op MT5 met / zonder uitstroom +0,21 / +0,57R (2023 +0,34 / +1,21, waarvan januari 2023 bijna alles; 2024 +1,13 / −0,09; 2025 +0,35 / −0,44; 2026 −0,56 / +1,55).

**Twijfeltest, vastgelegd vóór de uitkomst.** Een echt signaal verandert nauwelijks als je het net iets anders meet. Zelfde voorwaarde met 5, 6, 8, 9 en 10 dagen, en met 7 dagen maar één dag eerder of één, twee of drie dagen later bekend: negen versies, MT5-koersen met FTMO-kosten. Stevig genoeg om verder te gaan als minstens zeven van de negen in de oude jaren boven 182 van 915 én in de nieuwe jaren boven 341 van 732 komen. Anders is D van tafel.

**Uitkomst twijfeltest: gehaald, 8 van de 9.** (oud van 915, nieuw van 732, FTMO-kosten)

| Versie | Oud | Nieuw |
|---|---|---|
| 1.3 Plus | 182 | 341 |
| **D2: 7 dagen, 2 dagen later bekend** | **214** | **389** |
| 5 / 6 / 8 / 9 / 10 dagen | 189 / 198 / 218 / 210 / 207 | 360 / 381 / 367 / 358 / 375 |
| 7 dagen, 1 / 3 / 4 / 5 dagen later bekend | 211 / 183 / 192 / 159 | 382 / 358 / 351 / 369 |
| Gemiddelde van die negen | 196 | 367 |
| Twaalf keer hetzelfde signaal op een willekeurig ander moment | 163 (134–214) | 338 (307–369) |

- De winst zit dus in het signaal en niet in de vorm (minder BTC-trades met meer risico), want op willekeurige momenten komt er niets uit. D2 zelf ligt bovenaan zijn buren: **reken op ongeveer de helft van de winst**, dus rond 50% in plaats van 53%. In 2026 komen de negen buren gemiddeld op 60 (nu 72): het zwakste jaar wordt er niet beter van.
- **Een jaar doorgerekend** (FTMO + eigen broker): 2023–2026 geslaagd 92% (1.3 Plus 94%), kwijt 0,6% (0,1%); 2018–2022 geslaagd 43% (39%), kwijt 11,3% (9,2%).
- **Per kwartaal geloot tegen 1.3 Plus, 90 dagen:** 2023–2026 +4,5 punt (−1,0 tot +11,3; 7% kans dat het niet beter is), 2018–2022 +3,3 punt (−2,1 tot +9,9; 13%). Waarschijnlijk iets beter, niet bewezen.
- **Open punt: de bron past het verleden aan.** Coin Metrics rekent een adres dat later als beursadres wordt herkend ook in oude dagen mee ("Past values can change when new entity addresses are discovered later"). De reeks zoals hij op de dag zelf bekend was (met "Pit" in de naam) zit niet in het gratis deel (nagekeken in de lijst van de bron). De test gebruikt dus nettere cijfers dan je live had gehad. Een kopie van vroeger was niet op te halen.
- Zonder OANDA als beslisser is verder geen eerder afgewezen versie alsnog goed: in de logboeken viel er geen alleen op OANDA af.

**Zelfde regel in de snelle versie, vastgelegd vóór de uitkomst.** Niets nieuws gekozen: 1.3 Plus met hoogstens 2 challenges (vast risico) en D2 erbij. Zinvol als de som op 2018–2022 én op 2023–2026 hoger is (FTMO + eigen broker) en het zwakste FTMO-jaar niet meer dan 9 zakt.

**Uitkomst snelle versie:** nieuw 1.050 tegen 1.053 van 1.464 (zwakste FTMO-jaar 93 tegen 90, allebei kwijt 23% tegen 24%), oud 846 tegen 803 van 1.830 (41% tegen 47% kwijt). In de nieuwe jaren dus geen winst: **niet zinvol, de snelle versie blijft zoals hij is.**

### Eindoordeel ronde 123

- **China-premie, goudmijnen en breedte van de cryptomarkt: afgewezen.**
- **Bitcoins van beurzen af (D2): kandidaat, niet overgenomen.** Bij FTMO 47% → 53% gemeten, met buren rond 50%. Per jaar 36/46/66/39% → 46/48/81/38%. Het zwakste jaar (2026) wordt niet beter en 85% blijft ver weg. Niet bewezen, en de bron past oude dagen aan. Niet in het kantoor zonder een ja van Cas, en dan alleen voor een demo.
- **De regel precies:** 1.3 Plus, maar een BTC-trade mag alleen als er over zeven dagen netto bitcoins van beurzen af zijn gegaan. Het laatste cijfer is dat van eergisteren. Risico dan 0,90% in plaats van 0,625% per trade. Goud verandert niet.
- **Namaken:** `FlowInExNtv`, `FlowOutExNtv` en `SplyExNtv` van BTC per dag uit de gratis Coin Metrics-API (CC BY-NC 4.0, niet in de repo) als `dag,in,uit,voorraad`; `mini/eigen.py … poort <uit.json>`; daarna met `TVW_PREMIE=<uit.json>` in `mini/firma.cjs` de opties van 1.3 Plus met `"poort":{"B":{"premie":1,"doe":"hoger"}},"bw":0.72`.
- **Later nakijken of de bron het verleden verandert.** Stand per dag van 24 december 2025 tot en met 23 december 2026, opgehaald op 24 december 2026 (+ is uitstroom over zeven dagen). Haal over ongeveer drie maanden dezelfde dagen opnieuw op. Verschilt meer dan 5% van de dagen, dan is de test te mooi en valt D2 af.

```
-+-+-++++++++++++++-++++++++-- -----------------+++++++--+--+ --+-++++++++++++++++++++++++++ +++++------+++++++++++++++++++
+++++------++++++++++++++----- -----------------+++++++++++++ +++++++++++++-++++++++--++++++ +++++++++++----+++++-------+++
+++++++++++++-++++++++++++++++ +++++++++++++++++++++++---+++- -+++++-+++++++++++++++++++++++ +++++++++------------+++++++++
+++++
```

### Nagekomen op ronde 123: het beurssignaal valt af (24 december 2026)

Cas zei ja tegen een aparte tactiek in het kantoor. Bij de laatste controle vóór het bouwen bleek de bron live niet te gebruiken. **Er is niets gebouwd.**

- **Wanneer is elk cijfer berekend?** De bron geeft dat per dag mee (velden `…-status-time`). Alles van vóór 10 april 2026 is in april 2026 opnieuw berekend. Pas vanaf 10 april staan er de cijfers zoals ze toen bekend waren, op 11 tot en met 18 december na (herrekend op 21 december).
- **De live cijfers bevatten sprongen die geen echte stroom zijn.** Op 10 en 11 december 2026 "vertrok" 8,0% en 6,7% van alle bitcoins op beurzen, en op 16, 17, 18 en 23 december nog eens 2,2 tot 3,8% per dag. De voorraad verschoof op 11 december 294.000 BTC anders dan de stroom. Dat zijn adressen die anders worden ingedeeld. In de herrekende jaren 2023–2025 kwam een dag met meer dan 1% maar twee keer voor, sinds 10 april 2026 zeven keer. Zo'n sprong zet het signaal een week lang vast.
- **Met de cijfers zoals ze toen bekend waren** (vanaf 19 april 2026, als de zeven dagen vol zijn):

| Vanaf 19 april 2026 | 1.3 Plus | Beurssignaal (D2) |
|---|---|---|
| Geslaagd binnen 90 dagen (108 starts, FTMO-kosten) | 56 (52%) | 53 (49%) |
| BTC-trades met uitstroom | | 65 trades, −0,63R per trade |
| BTC-trades zonder uitstroom (overgeslagen) | | 26 trades, +2,29R per trade |

- Eerlijk erbij: dat zijn maar 27 weken, en één uitbraak (17 augustus, drie eenheden, samen +77R) bepaalt het verschil. Los daarvan is het signaal er niet beter dan toeval. Dagen met een sprong weglaten verandert niets.
- **De helft van de winst was gewoon meer risico.** BTC op 0,90% zónder signaal haalt 81/80/133/72 (366 van 732), 1.3 Plus 341 en D2 389. Op de oude jaren doet meer risico alleen niets (177 tegen 182).
- **Oordeel:** de test van ronde 123 gebruikte cijfers die je toen niet had. D2 valt af, de controle van eind maart 2027 vervalt. Niet opnieuw proberen met cijfers die op beurs-adressen berusten (`FlowInEx…`, `FlowOutEx…`, `SplyEx…`), tenzij er een reeks is zoals die op de dag zelf bekend was.

## Ronde 124: informatie die achteraf niet verandert

**Waarom.** Ronde 123 liep stuk op cijfers die later worden aangepast. Deze ronde gebruikt alleen bronnen waarvan de waarde van een dag vastligt: wat er in het bitcoin-netwerk zelf staat, wat handelaren met hefboom aan elkaar betalen, en rentebesluiten van centrale banken. Geen daarvan is hier eerder gebruikt (wel MVRV, rekenkracht, long/short-verhouding en de rente op obligaties).

- **G. Nieuw geld in bitcoin.** Marktwaarde gedeeld door MVRV = wat alle bezitters samen voor hun munten betaald hebben. Groeit dat over 7 dagen sneller dan gemiddeld over 90 dagen, dan komt er nieuw geld bij. *Buren:* 3 en 14 dagen, en gewoon groter dan nul.
- **H. Nieuwe houders.** Aantal adressen met een saldo, zelfde maat. *Buren:* 14 dagen tegen 90, en 7 dagen tegen 30.
- **N. Drukte op het netwerk.** Actieve adressen, 7 dagen tegen 90 dagen. *Buren:* 14 dagen, aantal overboekingen, en betaalde kosten.
- **F. Hefboom.** Wat kopers van bitcoin-futures (Binance) elke acht uur aan verkopers betalen. Veel = iedereen zit al met geleend geld in de markt. Signaal aan als het gemiddelde van 3 dagen onder de middelste waarde van 90 dagen ligt (Schmeling, Schrimpf en Todorov, 2023: na hoge hefboomkosten volgen vaker dalingen). *Buren:* 1 en 7 dagen, en gewoon onder 0,01%.
- **R. Rente wereldwijd, voor goud.** Zeventien centrale banken (BIS): meer verlagingen dan verhogingen in 90 dagen. *Buren:* 180 dagen, en alleen Amerika, eurozone, Japan en Engeland.

**Toets, vastgelegd vóór de uitkomst.** Zelfde toets als in ronde 123: verschil in R per trade tussen signaal aan en uit, 2.000 keer verschoven in de tijd voor de kans op toeval. Netwerkcijfers tellen pas twee dagen na de dag zelf, de futures een uur na de betaling, rentebesluiten de volgende dag.
- **Meer jaren voor G, H en N.** Voor 2014 tot en met 2017 dezelfde BTC-regel op uurslotkoersen van Kraken (binnen het uur in vier gelijke stappen, want hoog en laag ontbreken). Die benadering telt alleen als hij op 2018–2022 ongeveer hetzelfde doet als de echte koersen.
- **Eis:** hoofdversie minstens +0,10R in elk deel (G, H, N: 2014–2017, 2018–2020 en 2021–2022; F: 2020 tot en met juni 2021 en daarna tot en met 2022; R: 2007–2014 en 2015–2022), kans op toeval hoogstens 2,5%, en minstens de helft van de buren positief in elk deel.
- **Daarna als rekening** op 2018–2022, zoals ronde 123: overslaan zonder signaal, en hetzelfde met 0,90% per BTC-trade. Minstens 402 van 1.830 (1.3 Plus 372), hoogstens 2 procentpunt meer kwijt, buren gemiddeld boven 372.
- **Dan één keer 2023–2026**, alleen op MT5 (FTMO, eigen broker, extra glijden): som minstens 1.104 van 2.196 (1.3 Plus 1.064), geen jaar per meting meer dan 9 lager, zwakste FTMO-jaar minstens 65, en beter dan alleen maar meer BTC-risico.
- Vijf hoofdtoetsen, dus ongeveer 12% kans dat er toevallig één door de eerste stap komt.

### Uitkomst stap 1 en 2 (oude jaren)

De Kraken-benadering is bruikbaar: op 2018–2022 evenveel trades per jaar als met de echte koersen, en 400 toevalssignalen geven op beide lijsten hetzelfde beeld (samenhang 0,87). Tot en met 2015 is het europaar gebruikt (keer EURUSD), want het dollarpaar was toen te stil. De stop en de stap zijn 2,2 keer zo wijd gezet, omdat uurslotkoersen de echte beweging binnen het uur missen.

| Hoofdversie | Verschil per trade, signaal aan min uit, per deel | Kans op toeval | Door stap 1? |
|---|---|---|---|
| G nieuw geld | +0,58 / +0,07 / −0,01R | 9,3% | nee |
| H nieuwe houders | −0,38 / −0,10 / −0,12R | 78,9% | nee |
| **N drukte op het netwerk** | **+0,53 / +0,59 / +0,15R** | **0,1%** | **ja** (buren 3 van 3, 2 van 3 en 3 van 3 positief) |
| F lage hefboom | −0,12 / +0,18R | 60,4% | nee |
| R verlagingen (goud) | −0,17 / +0,25R | 44,2% | nee |

"G groter dan nul" is als buur sterk (+0,58 / +0,53 / +0,30R, 0,7%), maar was niet de hoofdversie en telt dus niet. In 2020 werkte N verkeerd om (−0,63R), in 2022 niet (0,00R).

N als hele rekening, 2018–2022, FTMO-kosten en eigen broker samen (1.830 starts, 1.3 Plus 372 en 0,3% kwijt):

| Versie | Drukte 7 dagen | Buren: 14 dagen / overboekingen / kosten | Kwijt |
|---|---|---|---|
| BTC overslaan zonder signaal | 448 | 394 / 392 / 312, gemiddeld 366 → **valt af** | 0,1% |
| Hetzelfde met 0,90% per BTC-trade | **445** | 416 / 395 / 372, gemiddeld 394 → **door** | 1,5% |

**Bronproef, vastgelegd vóór de uitkomst (les van ronde 123).** Zelfde signaal met een tweede, onafhankelijke telling: Maketo telt op een eigen bitcoin-knooppunt (CC BY 4.0, vanaf 20 maart 2018 volledig). Eis: beide tellingen geven op minstens 90% van de dagen sinds juli 2018 dezelfde stand, en met de telling van Maketo is het verschil per trade in 2018–2020 en in 2021–2022 ook minstens +0,10R. Pas daarna één keer 2023–2026.

**Uitkomst bronproef: N valt af op de eigen eis.** De tellingen zelf zijn gelijk (verhouding 1,00, op 99,1% van 3.075 dagen dezelfde stand), dus de bron is goed. Maar met de telling van Maketo is het verschil per trade +0,53R in 2018–2020 en maar **+0,05R in 2021–2022** (Coin Metrics +0,15R). Vier trades staan precies op de grens, drie ervan uit één uitbraak (1 oktober 2021). Een voordeel dat daaraan hangt is te wankel. 2023–2026 is niet bekeken.

## Ronde 125: één netwerkmeter in plaats van één telling

**Waarom.** N had van alle nieuwe informatie het sterkste beeld over negen oude jaren (0,1% kans op toeval), maar één telling met een harde grens is gevoelig. Zes tellingen samen zijn dat minder. Er wordt niet gekozen: alles wat in ronde 124 al op tafel lag telt even zwaar mee, ook wat daar zwak was, plus één nieuwe telling.

- **De meter:** actieve adressen, overboekingen, betaalde kosten en nieuwe adressen (Maketo) als 7 dagen tegen 90 dagen; nieuw geld en adressen met een saldo als groei over 7 dagen tegen die over 90 dagen. Elk gedeeld door zijn eigen spreiding van de 365 dagen ervoor, daarna het gemiddelde. BTC-instap alleen als de meter boven nul staat, dan 0,90% per trade (de vorm die in ronde 124 overbleef).
- **Buren:** 5, 10 en 14 dagen in plaats van 7, en zes keer één telling weglaten.

**Eisen, vastgelegd vóór de uitkomst.**
1. *Per trade:* hoofdversie minstens +0,10R in 2014–2017, 2018–2020 én 2021–2022, kans op toeval hoogstens 2,5%, en minstens zeven van de negen buren positief in elk deel.
2. *Tweede bron:* actieve adressen van Maketo in plaats van Coin Metrics: ook minstens +0,10R in elk deel vanaf 2018.
3. *Als rekening op 2018–2022:* minstens 402 van 1.830 (1.3 Plus 372), hoogstens 2 procentpunt meer kwijt, buren gemiddeld boven 372.
4. *Dan één keer 2023–2026* op MT5: som minstens 1.104 van 2.196 (1.3 Plus 1.064), geen jaar per meting meer dan 9 lager, zwakste FTMO-jaar minstens 65, en beter dan alleen meer BTC-risico zonder signaal.

*Eerlijk vooraf:* de oude jaren zijn hier geen blinde toets meer, want N en G zijn er al op bekeken. Alleen stap 4 is dat nog.

**Uitkomst ronde 125: net niet.** Verschil per trade, meter aan min uit, in 2014–2017 / 2018–2020 / 2021–2022:

| Versie | Verschil | Kans op toeval |
|---|---|---|
| **Netwerkmeter, 7 dagen** | +0,21 / +0,25 / +0,24R | **3,1%** (eis 2,5%) |
| Buren 5, 10 en 14 dagen | −0,05 / +0,59 / +0,12R, +0,17 / +0,46 / +0,22R en +0,03 / +0,42 / +0,02R | 2,4%, 1,9% en 5,8% |
| Eén telling weglaten (zes keer) | altijd positief, +0,12 tot +0,53R | 1,6 tot 3,4% |
| Actieve adressen van Maketo | +0,21 / +0,24 / +0,24R | 3,1% |

Gelijkmatig positief, buren en tweede bron goed, maar de kans op toeval is te hoog. **Stap 1 niet gehaald**, dus geen rekening-toets en geen blik op 2023–2026. Per jaar wisselt het sterk (2014 −1,20R, 2016 +1,11R, 2018 −0,35R, 2019 +1,08R, 2020 −0,36R). Nog een versie op dezelfde BTC-trades maken is geluk zoeken.

## Ronde 126: is het netwerkeffect echt? Dezelfde regel op elf andere munten

**Waarom.** BTC alleen heeft te weinig trades om dit te beslissen. Als meer drukte op een netwerk een trend echt beter maakt, moet dat ook gelden voor andere munten met een eigen netwerk. Dat is nieuw bewijs en raakt 2023–2026 van BTC niet aan.

- **Munten, vooraf gekozen op gegevens en niet op uitkomst:** eigen netwerk, alle zes metingen gratis bij Coin Metrics en uurkoersen van Kraken van vóór 2020: ADA, BCH, DASH, DOGE, ETC, ETH, LTC, XLM, XRP, XTZ en ZEC. Geen munten op het netwerk van een ander, geen dollar- of goudmunten.
- **Regel:** precies de BTC-trend van 1.3 (96 uur in, 24 uur uit, drie eenheden) op dezelfde benadering uit uurslotkoersen. Per jaar het volledigste paar (dollar, of euro keer EURUSD), alleen jaren met minstens 90% van de uren. Zelfde meter, zonder "nieuwe adressen" (die telt Maketo alleen voor bitcoin). Alleen trades tot en met 2022.
- **A. Elke munt met zichzelf vergeleken:** meter boven nul tegen eronder, samengevoegd over de munten.
- **B. Munten onderling, in dezelfde maand:** meter boven het gemiddelde van de andere munten tegen eronder. Dat meet het netwerk zelf en niet of heel crypto in trek is.
- **Kans op toeval:** alle meters samen 2.000 keer evenveel in de tijd verschoven (minstens 60 dagen).

**Eis, vastgelegd vóór de uitkomst.** A: minstens +0,10R in 2016–2019 én 2020–2022, kans op toeval hoogstens 2,5%, minstens 7 van de 11 munten positief. B: positief, kans op toeval hoogstens 10%. Haalt hij beide, dan gaat de netwerkmeter van ronde 125 alsnog door naar stap 3 en 4 (zelfde eisen). Haalt hij het niet, dan is het bitcoin-netwerk als signaal definitief klaar.

**Uitkomst ronde 126: afgewezen, het bitcoin-netwerk is als signaal klaar.** 6.690 trades op elf munten, 2016–2022. Verschil per trade, meter aan min uit:

| Toets | 2016–2019 | 2020–2022 | Kans op toeval | Eis gehaald? |
|---|---|---|---|---|
| A. Elke munt met zichzelf | +0,48R | +0,17R | 5,6% (eis 2,5%) | nee, wel 7 van 11 munten positief |
| B. Munten onderling, zelfde maand | +0,11R | −0,07R | 51,6% (eis 10%) | **nee** |

- Buren (5, 10, 14 dagen) geven bij A 5,0 tot 5,2% en bij B 38 tot 65%. Alleen actieve adressen: A 10%, B 92%.
- **Wat het betekent:** als heel crypto in trek is, zijn alle netwerken drukker en lopen trends iets beter door. Maar de munt met het drukste netwerk doet het niet beter dan de rest. Het netwerk zelf voorspelt dus niets, en het effect van de markt als geheel is te zwak om op te handelen. 2023–2026 is in ronde 124, 125 en 126 niet bekeken.
- *Meetfout hersteld vóór de uitkomst:* Kraken lag van 11 tot 13 januari 2018 stil. Bij DASH gaf dat een onmogelijke trade van −211R. Gaten van 6 uur of langer zijn bij alle munten vloeiend gevuld en trades in of binnen 48 uur na zo'n gat vervallen (22 trades).
- Opnieuw maken: `mini/vast.py` (ronde 124 en 125) en `mini/netwerk.py` (ronde 126), gebruik staat bovenaan. Cijfers van Coin Metrics (CC BY-NC 4.0), Maketo (CC BY 4.0), Binance en BIS staan niet in de repo.

**Rekeninggrootte maakt niet uit.** 1.3 Plus bij FTMO-kosten met hele lots en orders zoals het kantoor ze plaatst (`"prak":{"lot":10000,"rond":0.5,"min":0.25},"kijk":1`), geslaagd binnen 90 dagen van 183 per jaar:

| Rekening | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---|---|---|---|---|
| zonder afronding | 65 | 84 | 120 | 72 | 47% |
| 10.000 | 76 | 73 | 137 | 75 | 49% |
| 25.000 | 71 | 78 | 128 | 72 | 48% |
| 50.000 | 73 | 78 | 125 | 72 | 48% |
| 100.000 | 71 | 80 | 133 | 72 | 49% |

## TVW-Plus 1.00: 1.3 Plus als losse robot in MetaTrader (gebouwd)

**Waarom.** Nieuwe signalen leveren in vijf rondes niets zekers op, dag en nacht draaien levert 22 procentpunt op (ronde 121: 47% altijd aan, 25% bij 7.30–23.00 uur, 12% bij 17.00–23.00 uur). Cas heeft geen pc die altijd aan staat. De robot draait op de VPS van MetaTrader zelf: geen Windows-server, geen Node.js, geen kantoor dat open moet blijven. Ja van Cas op 24 december 2026, **alleen voor een demo**.

- **Bestand:** `../kantoor/TVW-Plus.mq5`, uitleg bovenaan `../kantoor/LEESMIJ.txt`. Het kantoor (V27.52) en EA 2.23 zijn niet veranderd.
- **De VPS van MetaTrader** (gelezen op 24 december 2026): $15 per maand, $39 per 3 maanden, $120 per jaar; huren kan alleen vanuit MT5 op een pc; geen DLL's; onderhoud op werkdagen tot 15 minuten en in het weekend tot 4 uur per dag; het abonnement mag naar een andere rekening verhuizen en de serverplek is te wijzigen. FTMO: VPS mag, met één uitzondering: geen locatie in de Verenigde Staten.
- **Zelfde regels als 1.3 Plus:** goudtrend, Azië en BTC-trend, 1,25 keer de gewichten, hoogstens 0,90% per trade, rem, 60-dagenfilter, plafond 4,5% en 2% per idee (de strenge telling: een idee loopt door tot het een uur dicht is). Bij het fasedoel alles dicht, twee hele dagen wachten, dan fase 2.
- **Geen geheugen nodig:** fase, startsaldo, handelsdagen, open eenheden en filter komen na elke herstart uit de rekeninggeschiedenis en de koersen.
- **Sloten:** alleen een demo met precies het ingevulde nummer, alleen losse trades naast elkaar (hedging), alleen servertijd New York + 7, niets openen als er iets van een ander op de rekening staat, één robot per MT5, niet handelen zonder saldo of met een koers ouder dan twee minuten.
- **Bij het doel** sluit hij pas op 0,1% boven het doel, zodat de kosten van het sluiten eraf kunnen: 12 starts extra gehaald, 0 verloren, gemiddeld 0,22 dag later (met 0,05%: 9 en 0).

**Nagekeken.** `losse-robot/proef.cjs` vertaalt de echte robotcode naar C++ en laat hem handelen in een nagebootste MT5, met de kosten van FTMO, hele lots op 10.000, de 5-minutencandles van de gebruiker en 1 bp extra bij het sluiten.

| Controle | Uitkomst |
|---|---|
| Vertalen in de echte MetaEditor | 0 fouten, 0 waarschuwingen |
| Keuze Azië-deel naast de motor | 756 van 756 dagen gelijk (2018–2022: 1.207 van 1.207) |
| Stand van het filter naast de motor | 1.129 van 1.129 dagen gelijk (2018–2022: 1.813 gelijk, 12 anders door ontbrekende spreads) |
| Herstart elke 6 uur, elk uur, twee grafieken tegelijk, trades die later zichtbaar worden, telefoonberichten aan | 99,6 tot 100% van de trades precies gelijk |
| 1 op 5 of 1 op 2 orders geweigerd, geschiedenis of saldo later binnen, geld bijgestort, alleen fase 2 | geen fouten: elke trade een stop, hoogstens 0,90%, stops alleen strakker |
| Echt geld, wedstrijd, ander nummer, geen nummer, Algo uit, geen hedging, servertijd een uur anders, order van iets anders | 0 trades |
| Tegenproef: slot voor twee grafieken eruit, of de wachttijd op het saldo eruit | de proef slaat alarm, zoals het hoort |
| 40 starts op echte goudtikken naast de candles uit dezelfde tikken | in alle 40 dezelfde uitslag |
| Geheugenfouten (sanitizer en valgrind) | geen |

**Hoeveel haalt de robot zelf?** Geslaagd binnen 90 dagen van 183 starts per jaar:

| Jaar | Testmotor, zelfde regels | Robot | Robot, top en bodem van elke candle andersom | Robot, 2 bp glijden per kant |
|---|---|---|---|---|
| 2023 | 76 | 87 | 79 | 72 |
| 2024 | 81 | 82 | 82 | 77 |
| 2025 | 138 | 146 | 146 | 130 |
| 2026 | 73 | 84 | 75 | 80 |
| Samen | 368 (50%) | 399 (55%) | **382 (52%)** | 359 (49%) |
| Rekening kwijt | 2 | 0 | 0 | 13 |

- Reken met 52%. Het verschil met de motor is klein en past bij geluk. Zwakste jaar 41%, het doel van 85% is niet gehaald.
- **Oude jaren:** 2018–2022 32 / 65 / 69 / 33 / 2 van 183 (22%), 0 kwijt; andersom 21%, met 2 bp glijden 18%.
- **Een heel jaar de tijd** (61 starts per jaar): 2023–2025 60 / 47 / 61, samen 92%, 1 kwijt. 2018–2021 27 / 32 / 58 / 13, samen 53%, en 1 / 8 / 3 / 46 kwijt, samen 24%. De starts van 2021 lopen door in 2022, het slechtste jaar voor deze tactiek.
- **Niet nagekeken:** de Strategietester en de VPS (die weigeren zonder rekening), een echte broker, en of telefoonberichten vanaf de VPS aankomen.
- **Vóór gebruik op een challenge nog nodig, en eerst een ja van Cas:** nakijken of FTMO een challenge-rekening als demo of als echt aanmeldt, en kleine trades om aan vier handelsdagen te komen als het doel eerder gehaald is (nu wacht de robot alleen).
- Opnieuw maken: `node losse-robot/proef.cjs <werkmap> alles` (3 minuten), `TVW_OUD=<map> … oud` (5 minuten), `… tikken <map>` (3 minuten).

## Ronde 127: alle zwakke signalen samen laten stemmen

**Waarom.** Sinds ronde 84 zijn zo'n 25 informatiebronnen los getest. Geen enkele was alleen sterk genoeg. Wat nooit is gedaan: ze samen laten stemmen. Bij aandelen werkt het gemiddelde van veel zwakke voorspellers vaak beter dan de beste losse, omdat hun fouten tegen elkaar wegvallen (Rapach, Strauss en Zhou, 2010).

**Rechtgezet.** Het goudfonds GLD leek een nieuwe bron, maar staat al in ronde 96: op 2023–2026 geen winst. Alleen de jaren ervoor zijn nieuw. Los testen zou dus herhaling zijn; het fonds telt mee als één stem.

**Geen keuze achteraf.** Mee doet elke bron van buiten de eigen koers die eerder op tafel lag en waarvan de goede kant logisch vaststaat (geld naar goud, lagere rente, zwakkere dollar en onrust zijn goed voor goud), ook als hij los tegenviel. Eén bron is één stem, allemaal even zwaar, in de hoofdversie van toen. *Niet mee:* aandacht op Wikipedia, VIX, GVZ en verwachte beweeglijkheid van bitcoin (DVOL, pas vanaf maart 2021), want daarvan staat de goede kant niet vast; beursstromen van bitcoin (oude waarden veranderen later); dollarpremie van BTC (stopt op 31 maart 2026); put/call van GLD (gratis alleen per dag op te vragen).

- **Goudmeter, 14 stemmen.** (1) dollar daalt over 20 dagen, gemiddelde van zeven munten; (2) echte tienjaarsrente daalt over 20 dagen; (3) verwachte inflatie stijgt over 20 dagen; (4) Amerikaanse tweejaarsrente daalt over 20 dagen; (5) in 90 dagen meer renteverlagingen dan verhogingen bij 17 centrale banken; (6) dollars in omloop stijgen over 4 weken; (7) goudfonds GLD heeft meer goud dan 20 dagen geleden; (8) speculanten hebben over 4 weken bijgekocht (COT); (9) onrust in de wereld (GPR, 7 dagen) boven de middelste waarde van 60 dagen; (10) China betaalt meer dan normaal (60 dagen, vanaf 2014); (11) koopdruk in Shanghai over 5 dagen boven normaal (vanaf 2014); (12) goudmijn Newmont doet het over 20 dagen beter dan goud (vanaf 2016); (13) zilver stond in de laatste 24 uur ook op zijn hoogste punt van 48 uur; (14) goud staat ook tegen de mand van zes munten op zijn hoogste punt van 48 uur.
- **Bitcoinmeter, 12 stemmen.** (1) US100 boven zijn gemiddelde van 20 dagen; (2) dollars in omloop stijgen over 4 weken; (3) rekenkracht 30 dagen boven 60 dagen; (4) minstens de helft van de munten boven zijn gemiddelde van 20 dagen; (5, 6, 7) nieuw geld, nieuwe houders en drukte op het netwerk, 7 tegen 90 dagen; (8) lage hefboom (vanaf april 2020); (9) niet in maand 18 tot en met 30 na een halvering; (10) MVRV boven zijn gemiddelde van 180 dagen; (11) Fear & Greed, 30 dagen, minstens 50 (vanaf maart 2018); (12) meer stablecoins dan 30 dagen geleden.
- **Tellen.** Voor +1, tegen −1, onbekend telt niet mee; de meter is het gemiddelde. *Aan* = meer stemmen voor dan tegen. Elk cijfer telt pas mee als het toen echt bekend was: rente en GLD twee Amerikaanse werkdagen later, COT de dinsdag erna, GPR alleen de stand van de laatste zondag vanaf dinsdag, de rest zoals in de eigen ronde.

**Vier toetsen, vastgelegd vóór de uitkomst.** *A:* goudtrend, trades met de meter aan tegen uit. *B:* Azië, trades in de richting van de meter tegen de rest (stem 1 tot en met 12). *C:* BTC-trend met de bitcoinmeter. *D:* goud los, kopen zolang de meter (stem 1 tot en met 12) boven nul staat en verkopen eronder, 1% beweging per dag, FTMO-kosten en 1,7 bp rente per nacht bij kopen.
- **Eis A, B en C:** minstens +0,10R verschil in elk deel (goud 2007–2014 en 2015–2022; BTC 2014–2017 op de benadering van ronde 124, 2018–2020 en 2021–2022), kans op toeval hoogstens 2,5% (2.000 keer verschoven in de tijd, minstens 60 dagen). **Eis D:** Sharpe minstens 0,5 in beide delen.
- **Buren:** alle vensters half, dubbel en driedubbel; de gemiddelde sterkte in plaats van stemmen (elk gedeeld door de eigen spreiding van het jaar ervoor); één stem per soort bron. Minstens vier van de vijf positief in elk deel. En met telkens één bron weg: minstens 12 van de 14 (bij twaalf stemmen 10 van de 12) positief in elk deel.
- **Daarna als rekening** op 2018–2022: overslaan als de meter uit staat. Minstens 402 van 1.830 (1.3 Plus 372), hoogstens 2 procentpunt meer kwijt, buren gemiddeld boven 372 (half risico in plaats van overslaan is ook een buur).
- **Dan één keer 2023–2026** op MT5 (FTMO, eigen broker, extra glijden): som minstens 1.104 van 2.196 (1.3 Plus 1.064), geen jaar per meting meer dan 9 lager, zwakste FTMO-jaar minstens 65.
- **Eerlijk vooraf:** vier hoofdtoetsen, dus ongeveer 8% kans dat er één toevallig door de eerste stap komt. De losse uitkomsten op de oude jaren heb ik bijna allemaal al gezien, en van dollar, rente, GLD en onrust ook die op 2023–2026; daarom is er niets weggelaten. In 2023 en 2024 steeg goud terwijl het fonds leegliep en de rente steeg, dus de controle op de nieuwe jaren wordt lastig.

**IJking vóór de toets.** Met één stem tegelijk geeft `mini/meter.py` acht bekende uitkomsten van ronde 123 en 124 precies terug. Een meter die de toekomst kent wordt herkend, en 60 gelote meters geven gewoon toeval (12% onder de 10%-grens).

**Uitkomst stap 1 (oude jaren): geen van de vier haalt de eis.** Verschil per trade, meter aan min uit:

| Toets | Verschil per deel | Kans op toeval | Vijf buren positief | Eén bron weg | Eis gehaald? |
|---|---|---|---|---|---|
| A goudtrend | +0,15 / +0,18R | 5,3% (eis 2,5%) | 4 van 5 (vensters half −0,11 / +0,05R) | 14 van 14 | nee, toeval te groot |
| B Azië | −0,05 / +0,04R | 53,6% | 1 van 5 | 1 van 12 | nee |
| C BTC-trend | +0,75 / +0,98 / +0,02R | onder 0,1% | 1 van 5 | 9 van 12 | nee, 2021–2022 te laag |
| D goud los (Sharpe) | −0,15 / −0,37 | | 0 van 5 | 0 van 12 | nee |

- **De goudmeter voorspelt goud zelf niet** (D en B), maar goudtrades met de meter uit verdienden in beide helften niets (−0,01 en −0,04R) en met de meter aan +0,14R.
- **De bitcoinmeter** was heel sterk tot en met 2020 en deed in 2021–2022 niets, net als veel losse signalen eerder.

**Stap E: twee bijna-treffers toch op de rekening** (afwijking van het plan, zoals in ronde 120, vastgelegd vóór de uitkomst). Los haalden ze de eis niet, dus de kans op toeval is groter. Daarom blijven de eisen voor rekening en controle precies gelijk en telt alleen 2023–2026 als bewijs.
- *E1:* BTC-instap overslaan als de bitcoinmeter uit staat. *E2:* goudtrend-instap overslaan als de goudmeter uit staat. *E3:* allebei. *Buren:* vensters half, dubbel en driedubbel, sterkte, per soort, en half risico in plaats van overslaan.
- **Eis op 2018–2022:** minstens 402 van 1.830 (1.3 Plus 372), hoogstens 2 procentpunt meer kwijt, buren gemiddeld boven 372. **Dan één keer 2023–2026** op MT5 met de eisen van hierboven. Halen er meer de eerste eis, dan gaat alleen de beste door.
- Halen ze het, dan is het een kandidaat met een aantekening (eerste eis gemist) en beslist Cas. Halen ze het niet, dan is het zoeken naar informatie van buiten klaar.

**Uitkomst E op 2018–2022** (van 1.830; FTMO + eigen broker; eis 402 en buren gemiddeld boven 372)

| Versie | Geslaagd | Kwijt | Buren: half / dubbel / driedubbel / sterkte / per soort / half risico | Gemiddeld | Door? |
|---|---|---|---|---|---|
| 1.3 Plus | 372 | 0,3% | | | |
| E1 bitcoinmeter | 372 | 0,1% | 410 / 317 / 292 / 364 / 377 / 365 | 354 | nee |
| E2 goudmeter | 415 | 0,1% | 399 / 395 / 349 / 415 / 388 / 388 | 389 | ja |
| **E3 allebei** | **425** | 0,1% | 467 / 382 / 313 / 435 / 408 / 380 | 398 | ja, de beste |

E3 gaat volgens de regel naar de ene controle op 2023–2026.

**De ene controle op 2023–2026 (MT5, van 183 starts per jaar): afgewezen.**

| Meting | 1.3 Plus 2023 / 24 / 25 / 26 | Met beide meters | Verschil |
|---|---|---|---|
| FTMO-kosten | 65 / 84 / 120 / 72 | 56 / 75 / 130 / 63 | −17 |
| Eigen broker | 72 / 86 / 145 / 74 | 76 / 79 / 136 / 74 | −12 |
| Extra glijden | 62 / 79 / 133 / 72 | 43 / 75 / 129 / 58 | −41 |
| **Samen van 2.196** | **1.064** | **994** (eis 1.104) | −70 |

- **Uitleg achteraf, geen keuze meer.** Op de nieuwe jaren stonden de meters verkeerd om: goudtrades met de meter aan +0,35R en uit +0,42R, BTC-trades aan +0,26R en uit +0,46R. In 2023, 2024 en 2025 verdienden de goudtrades met de meter uit steeds het meest.
- **Per stem wisselt het.** Op goud waren dollar (−0,31R) en speculanten (−0,52R) nu verkeerd om en verlagingen (+0,54R) goed. Samen stemmen middelt dat niet weg.
- **Alleen de bitcoinmeter (E1)** gaf bij FTMO-kosten 66 / 85 / 131 / 74 = 356 tegen 341. Geen kandidaat: op de oude jaren deed hij niets (372 tegen 372, buren gemiddeld 354) en per trade wijst hij de andere kant op.
- **Slot:** zoals vooraf afgesproken is het zoeken naar informatie van buiten hiermee klaar. 26 bronnen los en samen maken 1.3 Plus niet beter. 1.3 Plus blijft de beste vaste regel.
- **Controle van de testmotor:** de nieuwe optie `anders` in de poort (`o2/p112.cjs`) verandert niets aan oude uitkomsten; met `anders:1` is de uitkomst gelijk aan 1.3 Plus.

Zelf nadraaien vanuit `onderzoek`: `python -B mini/meter.py <bronnen.json> dekking | toets [nieuw] | poort <uit.json>`; daarna `TVW_PREMIE=<uit.json> node mini/firma.cjs '{…,"poort":{"B":{"premie":1,"doe":"hoger"},"T":{"premie":7,"doe":"hoger"}}}' 1.45 .14 .5 6.5 hoog 1.7 8.3`. `bronnen.json` is een lijst met paden naar de zelf opgehaalde bestanden; de koersen en cijfers zelf staan niet in GitHub.
