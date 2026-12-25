# Onderzoekslog Team van Wijk, vanaf ronde 131

Vervolg op `onderzoek-vanaf-128.md`. Lees eerst `OVERDRACHT.md`. Koersen en kosten zoals daar beschreven, tijden in UTC tenzij anders vermeld.

## Robot TVW-Plus 1.01: bericht "tijd voor een nieuwe challenge" (Claude, 24 december 2026)

Cas zei ja op de vraag of de robot op de telefoon kan zeggen wanneer het tijd is voor een nieuwe challenge (de regel van ronde 130). Alleen het bericht, geen automatische herstart en geen andere handel.

- **Wat hij doet:** loopt fase 1 `NieuweNa` dagen (standaard 60) sinds de eerste trade en staat het vermogen onder de start, dan staat dat in het bericht van 8 uur 's ochtends en in de grafiek, tot het vermogen er weer boven staat. Met `NieuweNa` 0 is het uit, voor de tweede challenge. Alles komt uit de handelsgeschiedenis van de rekening, dus een herstart maakt niet uit.
- **Handel precies gelijk aan 1.00:** alle 281.656 trades van 1.647 starts (183 per jaar, 2018–2026, 180 dagen, met koop- en verkooptijd, prijs, stop, lots en resultaat) zijn regel voor regel hetzelfde.
- **Het bericht klopt:** de proef rekent het advies elke ochtend zelf uit de trades en het saldo van MT5 na, ook met herstarts, storingen en 30 dagen na een verloren rekening: 0 fouten. Zeven robots met een expres ingebouwde fout (dag 59 of 61, ook in fase 2, saldo in plaats van vermogen, ook boven de start, niet uit te zetten, ook na verlies) worden allemaal betrapt.
- **Wie het bericht volgt** (de dag erna een nieuwe challenge, optie `volg=1`): 139/143/183/136 van 183 in 2023–2026, samen 601 van 732 (82%), zelfde als de regel in ronde 130 (599). 2018–2022: 74/119/139/65/2 (44%).
- MetaEditor: 0 fouten, 0 waarschuwingen. Proefbank `alles`: 26 goed, 0 fout; `oud`: 4 goed, 0 fout. Langste bericht 172 tekens (MT5 staat er 255 toe). Nieuw in `losse-robot/sim.cpp`: `volg`, `nieuwena` en `door`.
- Niet na te kijken: of berichten vanaf de VPS van MetaTrader echt op de telefoon aankomen, en de robot bij een echte broker.

## Ronde 131: komt een half jaar nog dichter bij 85% in elk jaar? (Claude, 24 december 2026)

**Waarom.** De beste regel (1.3 Plus, na 60 dagen onder de start één keer een nieuwe challenge) haalt met de robotcode op 10.000 dollar 75/79/100/73%. Risico verdelen, wachten op vorm en signalen van buiten zijn uitgezocht (rondes 112 tot 130). Over blijven drie dingen die nog nooit zijn gemeten: hoeveel meer challenges nog toevoegen, wat de rente per nacht kost, en of de robot binnen het uur sneller mag bijkopen. Dat laatste kon de testmotor nooit, want die werkt per uur.

**Plan, vastgelegd vóór de uitkomst**

- **A. Meer challenges.** Dagpaden van 1.3 Plus met hele lots op 10.000 dollar uit ronde 130, 183 starts per jaar, 180 dagen, drie metingen (FTMO, eigen broker, extra glijden).
  - *A1 plafond:* geslaagd als een nieuwe challenge op een willekeurige dag binnen het half jaar op tijd beide fases haalt. Dat is onbeperkt veel challenges, achteraf altijd op de beste dag. Komt dat in een jaar niet boven 85%, dan kan geen enkele herstartregel het doel halen.
  - *A2 hoogstens drie:* dezelfde regel van 60 dagen twee keer. Buren 45, 75 en 90 dagen. Op te nemen als mogelijkheid voor Cas alleen als het tegenover hoogstens twee minstens 3 punten beter is op 2023–2026 en op 2018–2022 niet slechter, bij alle buren ook beter. Er is nu geen ja op meer dan twee.
  - *A3 twee tegelijk* (1.3 Plus en de snelle versie naast elkaar vanaf dag 0), alleen ter vergelijking.
- **B. Rente per nacht.** Dezelfde rekening zonder rente op goud en bitcoin, verder FTMO-kosten. Eén vergelijkingssite zegt dat FTMO op verzoek een renteloze rekening geeft, een andere van niet; op de eigen pagina's van FTMO staat er niets over. Scheelt het minstens 3 punten, dan is het een vraag voor de klantenservice waard.
- **C. Sneller bijkopen.** Nu koopt de trend hoogstens één eenheid per uur. Versie C1: de volgende eenheid mag zodra de koers één ATR48 boven de hoogste instap staat, ook in hetzelfde uur; hoogste aantal, stop, risico per trade en grens per idee blijven gelijk. Echte robotcode met `tweede=60`, goud op 5-minutencandles in vier stapjes, beide volgordes van top en bodem. Eerst 2018–2022: minstens 3 punten beter in beide volgordes samen en in geen jaar meer dan 5 punten slechter. Haalt het dat, dan één controle op 2023–2026 met dezelfde eis, zwakste jaar niet lager en niet vaker kwijt.
- **Geen van de drie wordt gebouwd** zonder een ja van Cas.
- Narekenen: `python3 -B mini/opnieuw.py <meer|naast|moment|grens|fase2|over|tussen|eenstap|los> <map met paden>`; paden als in ronde 130 F, voor D met `"goldOnly":"M15"` (G) en `"tw":0,"aw":0,"bw":0.72` (B), voor B met `0 0` als rente in `mini/firma.cjs`, voor H met `"one":true` (rem vanaf de start: ook `"trail":0`). C1 = `../kantoor/TVW-Plus.mq5` zonder `gedaan[deel]>=K[m].uur` en zonder `if(T[i].van>=K[m].uur)return;` in `Trend()`, met `sim starten … fijn=4 tweede=60`.

**Vervolg D, vastgelegd vóór de uitkomst: goud en bitcoin elk op een eigen rekening.** Goud en bitcoin bewegen bijna los van elkaar. In één rekening dempt dat de schommelingen, maar wie twee losse kansen heeft, hoeft er maar één te halen. Rekening G = goudtrend en Azië van 1.3 Plus, rekening B = alleen de bitcointrend met 0,90% per trade in plaats van 0,625%; verder alles gelijk (rem, filter, hele lots op 10.000 dollar). Geteld: G en B naast elkaar, en hetzelfde met de regel van 60 dagen op allebei. Vergelijken bij evenveel gekochte challenges: tegenover 1.3 Plus met hoogstens twee (gemiddeld 1,5) en hoogstens drie (1,7). Alleen interessant als het op 2023–2026 en op 2018–2022 minstens 3 punten beter is dan de versie met hoogstens drie, zonder meer te kopen.

**Vervolg E, vastgelegd vóór de uitkomst: kan het moment van opnieuw beginnen slimmer?** De regel kijkt nu alleen naar de dag en naar boven of onder de start. Paden met hele lots op 10.000 dollar, hoogstens twee challenges, FTMO, eigen broker en extra glijden.
- *E1 wachten op vorm:* vanaf dag N onder de start pas een nieuwe challenge op de eerste dag dat de tactiek in vorm is (resultaatlijn van gisteren boven haar gemiddelde van 60 dagen, die stand kent de robot al), en uiterlijk op dag M toch. N/M = 60/90 (de versie), buren 45/75, 45/90, 60/75, 60/120, 75/105. De oude challenge loopt zo lang door.
- *E2 de draai:* vanaf dag 30 onder de start een nieuwe zodra de vorm van uit naar in draait, uiterlijk op dag 75; buren 20/75, 30/60, 30/90.
- *Eis:* minstens 3 punten beter dan de regel van 60 dagen op 2023–2026 én op 2018–2022, zwakste FTMO-jaar niet lager, en alle buren niet slechter dan die regel.
- *E3 bovengrens:* de grens waaronder je stopt mag per dag anders zijn (knopen op dag 20, 40, 60, 90 en 120, elk tussen 90 en 108, met rechte lijnen ertussen), achteraf gekozen op alle negen jaren samen. Levert zelfs dat hoogstens 3 punten op, dan valt er met het moment niets meer te winnen en is dit punt afgesloten.

**Vervolg F, vastgelegd vóór de uitkomst: ook in fase 2 opnieuw beginnen.** Waar zitten de missers die overblijven bij hoogstens drie challenges na 60 dagen (FTMO-kosten)? In 2023 29 van de 41 en in 2024 33 van de 45 in fase 2, meestal van de eerste of tweede challenge, met een stand rond 93 tot 95. De eerste fase was dan snel gehaald, daarna zakte de rekening en staat het risico door de rem bijna op nul. De regel keek tot nu toe alleen naar fase 1; in fase 2 stoppen is nooit gemeten (rondes 107, 115 en 130 alleen fase 1).
- *Versies:* staat fase 2 vanaf dag N2 (geteld vanaf de eerste dag van fase 2) onder stand G2, dan een nieuwe challenge vanaf fase 1. N2 = 30, 45, 60, 75, 90 en G2 = 100, 98, 97, 96, 95, 94. Fase 1 blijft 60 dagen onder 100. Apart voor hoogstens twee en hoogstens drie challenges, 180 dagen, hele lots op 10.000 dollar, drie en twee metingen.
- *Eerst de eenvoudigste:* precies dezelfde regel als in fase 1 (60 dagen, onder 100). Pas als die de eis niet haalt telt de eerlijke keuze: per testjaar de beste op de andere jaren zonder het jaar ervoor en erna, gemiddeld met de buren in N2 en G2.
- *Eis:* tegenover dezelfde regel zonder fase 2 en met evenveel challenges minstens 3 punten beter op 2023–2026 én op 2018–2022, geen jaar per meting meer dan 5 punten lager, zwakste FTMO-jaar niet lager, niet vaker alles kwijt. Alle directe buren ook beter.
- *Haalt het de eis:* dan narekenen met de echte robotcode, beide volgordes van top en bodem, en het aantal gekochte challenges erbij melden.

**Uitkomst A: een derde challenge helpt een beetje, 85% in elk jaar komt er niet van** (hele lots op 10.000 dollar, geslaagd binnen 180 dagen)

| Regel | FTMO 2023/24/25/26 | 2023–2026, drie metingen | 2018–2022 | Gekocht |
|---|---|---|---|---|
| Eén challenge | 60/59/98/39% | 64,8% | 34,5% | 1,00 |
| Hoogstens twee, na 60 dagen (nu) | 73/74/100/72% | 79,7% | 48,0% | 1,51 |
| **Hoogstens drie, na 60 dagen** | **78/75/100/82%** | **83,7%** | **52,6%** | 1,73 |
| Buur 45 dagen, twee → drie | 70/72/100/68 → 72/75/100/74 | 77,2 → 81,2% | 46,6 → 52,3% | 1,55 → 1,86 |
| Buur 75 dagen, twee → drie | 72/74/100/80 → 78/75/100/84 | 81,8 → 84,4% | 48,2 → 51,1% | 1,45 → 1,59 |
| Buur 90 dagen, twee → drie | 70/75/100/74, gelijk | 80,6 → 80,6% | 46,9 → 47,0% | 1,40 |
| A1 plafond: onbeperkt, achteraf de beste dag | 96/86/100/91% | 94,3% | 84,6% | – |

- Drie is op alle metingen +4,0 (nieuw) en +4,6 punten (oud), nooit alles kwijt. Ook op 25.000 (79,8 → 83,5%), 50.000 (76,9 → 81,7%) en 100.000 dollar (80,6 → 84,3%). Eén eis is op de letter niet gehaald: bij de buur van 90 dagen is drie gelijk aan twee, omdat er dan in een half jaar geen tijd meer is voor een derde. Te noemen aan Cas als mogelijkheid, met die kanttekening. Meer dan drie kan met 60 dagen niet binnen een half jaar.
- Het plafond ligt in elk jaar van 2023–2026 op 86% of hoger. Het doel is met opnieuw beginnen dus niet onmogelijk, maar vraagt achteraf de beste dag kennen.
- A3, twee rekeningen tegelijk vanaf dag 0: 1.3 Plus naast de snelle versie 67,9% (2,0 gekocht); 1.3 Plus met 60 dagen naast snel-en-na-verlies-weer-snel 86,4% (FTMO 92/81/100/72%), maar daar zijn 3,05 challenges voor nodig en 2026 blijft 72%.
- **FTMO:** het aantal rekeningen is vrij, samen hoogstens $400.000. De blog over gokken noemt "account rolling" (veel challenges kopen om er roekeloos op te kunnen handelen) en iemand die steeds rekeningen na elkaar koopt. Een nieuwe challenge met gewoon risico staat er niet als verboden, maar een harde grens in aantal staat er ook niet.

**A nagerekend met de echte robotcode** (1.01, op 10.000 dollar, FTMO-kosten, 183 starts per jaar, regel van 60 dagen, ongunstige volgorde van top en bodem; `sim starten … tweede=60 hoogstens=3`):

| Jaar | Hoogstens twee | Hoogstens drie | Percentage | Gekocht |
|---|---|---|---|---|
| 2023 | 137 | 145 | 75% → 79% | 1,64 |
| 2024 | 145 | 145 | 79% → 79% | 1,67 |
| 2025 | 183 | 183 | 100% | 1,21 |
| 2026 | 134 | 153 | 73% → 84% | 2,27 |
| **Samen** | **599 van 732** | **626 van 732** | **82% → 86%** | **1,70** |
| 2018–2022 | 75/117/140/63/2 = 397 | 96/127/142/81/2 = 448 van 915 | 43% → 49% | 2,03 |

Alles kwijt: 0 van 732 en 0 van 915. Wie slaagt, is daar in het midden 73 dagen mee bezig; binnen 90 / 120 / 150 / 180 dagen is 52 / 64 / 77 / 86% klaar. In 2023 en 2024 zitten 26 van de 38 missers na een half jaar nog in fase 2. Het is ongeveer dezelfde winst als met de paden (+3,7 en +5,6 punten), en ook hier halen 2023 en 2024 de 85% niet. Precies volgens het eigen bericht van de robot, met de nieuwe challenge een dag later (`volg=1 hoogstens=3`): 145/144/183/153 = 625 van 732, tegen 601 met hoogstens twee. De proefbank na de kleine aanpassing in `sim.cpp`: 26 goed, 0 fout.

**Uitkomst B: zonder rente per nacht scheelt 3 tot 7 punten.** Hoogstens twee challenges na 60 dagen: FTMO 133/135/183/132 → 147/148/183/131 (79,6 → 83,2%), extra glijden 79,4 → 82,4%, 2018–2022 46,8 → 53,7%. Eén challenge 64,1 → 69,0%. Alleen goud zonder rente +2,6 punten, alleen bitcoin +1,3. Het zwakste jaar 2026 verandert niet. Boven de eis van 3 punten, dus een vraag aan de klantenservice van FTMO waard: *kan ik een challenge zonder swap krijgen, en wat kost dat?* Op hun eigen pagina's staat er niets over, dus reken er niet op.

**Uitkomst D: goud en bitcoin op aparte rekeningen is slechter. Afgewezen.** G naast B haalt 61,2% met twee challenges, en 76,0% met 3,27 (elk hoogstens twee), tegen 79,7% met 1,51 voor 1.3 Plus. Alleen goud 53,4%, alleen bitcoin met 0,90% 15,7% (2025 en 2026 allebei 0%). Samen op één rekening werken ze dus beter dan los. Ook na 60 dagen overstappen op alleen goud (75,0%) of alleen bitcoin (49,3%) is slechter.

**Uitkomst E: het moment slimmer kiezen helpt niet. Afgewezen en afgesloten.** E1 60/90: 81,0% en 49,8% (+1,3 en +1,8 punten), de buren +0,4 tot +2,2 en +1,2 tot +4,3; E2 30/75: 81,5% en 50,5%, buren −0,5 tot +1,0. De eis was +3 op allebei. E3: zelfs de stopgrens die achteraf op alle jaren het beste is, haalt 80,6% en 49,0%; alleen op 2023–2026 gekozen 81,9%. Er valt met het moment hoogstens een of twee punten te winnen.

**Uitkomst F: ook in fase 2 opnieuw beginnen helpt te weinig. Afgewezen.** Dezelfde regel in fase 2 (60 dagen onder 100): hoogstens twee 80,4% en 47,5% (+0,7 en −0,5), hoogstens drie 84,4% en 53,7% (+0,7 en +1,1). Van alle 60 versies is de beste +2,1 en die verliest 2,0 op de oude jaren; geen enkele haalt +3 op allebei, dus een kruiscontrole heeft geen zin. Waarom zo weinig: het gaat maar om 10% van de starts (oud 25%), en daarvan haalt 37% (33%) het ook door gewoon door te gaan, tegen 52% (39%) met een nieuwe challenge. Er zijn dan in het midden nog 104 (75) dagen over.

**Alles bij elkaar, alleen om te zien hoever het komt:** hoogstens drie challenges, na 75 dagen, ook in fase 2 en zonder rente: FTMO 87/84/100/83% (88%), 2018–2022 57%. Met rente 83/77/100/84% (86%). Zelfs dan net geen 85% in elk jaar, en het is op dezelfde jaren samengesteld.

**Uitkomst C: sneller bijkopen binnen het uur is te weinig beter. Afgewezen.** Echte robotcode met en zonder C1, regel van 60 dagen, goud op 5-minutencandles in vier stapjes, 183 starts, 180 dagen, 2018–2022:

| Volgorde van top en bodem | Robot nu 2018/19/20/21/22 | C1 | Percentage |
|---|---|---|---|
| Ongunstig | 76/115/140/65/2 = 398 | 68/143/149/55/4 = 419 | 43,5% → 45,8% |
| Andersom | 57/146/146/65/2 = 416 | 74/143/151/52/4 = 424 | 45,5% → 46,3% |
| Samen | 814 van 1.830 | 843 van 1.830 | 44,5% → 46,1% |

Nodig was +3 punten; het is +1,6, en 2021 zakt 5 tot 7 punten (grens 5). De controle op 2023–2026 is dus niet gedaan. Kwijt 6 → 4 van 1.830, eigen controles 0 fouten.

**Vervolg G, vastgelegd vóór de uitkomst: langer wachten tussen fase 1 en fase 2.** Fase 1 wordt vaak gehaald aan het eind van een sterke trend, en fase 2 begint nu 2 dagen later. FTMO geeft geen tijdslimiet, dus je mag wachten. *G1:* 5, 9, 16, 23 of 30 dagen in plaats van 2. *G2:* pas beginnen als de tactiek in vorm is, hoogstens 14 of 30 dagen later. Hoogstens twee en hoogstens drie challenges, zelfde paden, zelfde eis (+3 punten op 2023–2026 én op 2018–2022, zwakste FTMO-jaar niet lager).

**Uitkomst G: wachten tussen de fases maakt het slechter. Afgewezen.** Hoogstens twee challenges, 2 / 5 / 9 / 16 / 23 / 30 dagen ertussen: 79,7 / 79,9 / 73,9 / 65,3 / 62,7 / 49,3% (2023–2026) en 48,0 / 44,2 / 46,2 / 44,6 / 38,3 / 40,4% (2018–2022). G2 verandert niets: na het halen van fase 1 is de tactiek altijd al in vorm. Praktisch: begin fase 2 zodra FTMO hem opent.

**Vervolg H, vastgelegd vóór de uitkomst: de FTMO 1-Step over een half jaar, met opnieuw beginnen.** Ronde 119 wees de 1-Step af voor 90 dagen (evenveel geslaagd als de 2-Step bij een gelijke kans op verlies). Over een half jaar met een tweede of derde poging is hij nooit gemeten, en één fase van 10% kost minder tijd dan 10% en daarna 5%. Regels als in ronde 119: 3% per dag, 10% vanaf het hoogste saldo om middernacht, beste dag hoogstens 50% van de winst.
- *Versies:* signalen en filter van 1.3 Plus, risico 1 of 1,25 keer, plafond 2,5 of 4,5%, rem vanaf de start of vanaf het hoogste saldo: 8. Hele lots op 10.000 dollar, na 60 dagen onder de start een nieuwe, hoogstens twee en hoogstens drie.
- *Kiezen op 2018–2022* (FTMO en eigen broker): de beste met hoogstens 2 punten vaker alles kwijt dan de 2-Step met evenveel challenges, en minstens 3 punten beter. Haalt er geen een dat, dan is het klaar.
- *Controle, één keer, op 2023–2026* (drie metingen): minstens 3 punten beter dan de 2-Step met evenveel challenges, zwakste FTMO-jaar niet lager.
- *Slaagt dat,* dan ook meten hoe lang het account daarna leeft onder de strengere regels (die gelden daar ook). Pas daarna noemen aan Cas; de opdracht zelf gaat over de 2-Step.

**Uitkomst H: de 1-Step valt ook over een half jaar af.** 2018–2022, FTMO en eigen broker samen, geslaagd (tussen haakjes: alles kwijt):

| Versie | Eén challenge | Hoogstens twee | Hoogstens drie |
|---|---|---|---|
| **2-Step, 1.3 Plus (nu)** | 34,5% (6,1%) | 48,0% (0,1%) | 52,6% (0,0%) |
| 1-Step, rem vanaf het hoogste saldo, vier versies | 24,5–28,0% (0,4–12,3%) | 35,9–42,0% (0,2–1,8%) | 39,8–46,6% (0,0–0,3%) |
| 1-Step, rem vanaf de start, vier versies | 24,0–35,8% (25,9–49,1%) | 39,8–50,4% (15,2–28,9%) | 48,2–58,1% (4,8–12,5%) |

Met een veilige rem is hij slechter, met een ruime rem is hij bij twee of drie challenges hoogstens 5,5 punten beter, maar dan ben je 5 tot 15 keer op de 100 alles kwijt in plaats van bijna nooit (eis: hoogstens 2 punten vaker). Geen versie haalt de eisen, dus geen controle op 2023–2026.

**Besluit van ronde 131.** 1.3 Plus en de robot blijven zoals ze zijn. Eén mogelijkheid om aan Cas voor te leggen: hoogstens twee keer opnieuw beginnen in plaats van één keer (82% → 86%, gemiddeld 1,7 in plaats van 1,5 challenges, zwakste jaren 79%). In de robot hoeft daarvoor niets te veranderen: `NieuweNa` ook bij de tweede op 60 laten en pas bij de derde op 0 zetten. Eén vraag voor de klantenservice van FTMO: een challenge zonder rente per nacht (+3 tot 7 punten). 85% in élk jaar binnen een half jaar is niet gehaald.

## Ronde 132: gaat de robot bij een echte challenge net zo als in de test? (Claude, 24 december 2026)

**Waarom.** Cas wil precies weten hoe de robot moet staan voor de challenge, en daarna weer verder. Bij het nalopen bleken twee dingen anders te zijn dan in de test. (1) FTMO geeft voor fase 2 een nieuwe rekening van weer 10.000 dollar. De robot is altijd op één rekening nagespeeld, dus met ongeveer 11.000 in fase 2. Met hele lots kan dat uitmaken. (2) De regels van 30 dagen (voorwaarden 13.2.3) zijn nooit gemeten.

**Plan, vastgelegd vóór de uitkomst** (echte robotcode 1.01, FTMO-kosten, 10.000 dollar, 180 dagen, 183 starts, na 60 dagen onder de start opnieuw, hoogstens twee en hoogstens drie; 2023–2026 en apart 2018–2022)
- **A. Fase 2 op een eigen rekening:** `apart=1` begint na fase 1 een nieuwe rekening van 10.000 met `BeginFase=2`. Scheelt het samen meer dan 2 punten, dan worden dit de cijfers die ik voortaan noem, ook als ze lager zijn.
- **B. Regels van 30 dagen:** per challenge de langste tijd tussen twee geopende trades (ook van start tot eerste en van laatste tot eind) en het langste aantal dagen achter elkaar dat het vermogen om middernacht 8% of meer onder de start staat. Daarna streng geteld met `dertig=1`: gaat een van de twee over de 30 dagen, dan is de challenge kwijt en begint de volgende.
- **C. Alleen als B meer dan 1 punt kost:** een oplossing ontwerpen, met een eigen plan vooraf. Aan de robot zelf verandert niets zonder ja van Cas.

**Uitkomst A en B: de test klopt ook voor een echte challenge.** Fase 2 op een eigen rekening van 10.000 dollar:

| Jaar | Eén rekening, hoogstens drie | Fase 2 apart, hoogstens twee | Fase 2 apart, hoogstens drie |
|---|---|---|---|
| 2023 | 145 | 143 | 153 (84%) |
| 2024 | 145 | 149 | 149 (81%) |
| 2025 | 183 | 183 | 183 (100%) |
| 2026 | 153 | 135 | 153 (84%) |
| **Samen van 732** | **626 (86%)** | **610 (83%)** | **638 (87%)** |
| 2018–2022 van 915 | 448 (49%) | 409 (45%) | 465 (51%) |

- Met hoogstens twee was het op één rekening 599 (82%). Het verschil is 1,5 tot 1,7 punt, onder de grens van 2: de oude cijfers blijven staan en zijn eerder iets te laag dan te hoog. Alles kwijt 0 van 732.
- **30 dagen zonder trade** komt niet voor: het langste gat was 9,9 dagen. **30 nachten 8% of meer onder de start** kwam bij 3 van de 732 starts voor (langst 65 nachten) en bij 10 van de 915 in 2018–2022. Streng geteld als kwijt verandert het aantal geslaagde starts niet (638 en 465). C is dus niet nodig.
- **Let op bij een echte challenge:** de robot gaat na fase 1 vanzelf door met fase 2 op dezelfde rekening. Op een demo is dat goed. Bij FTMO komt er een nieuwe rekening en hoort hij daar met `BeginFase=2` te staan, en moet hij van de oude rekening af.

**Vervolg D, vastgelegd vóór de uitkomst: fase 2 vast? Laten doorlopen en er een nieuwe naast.** In ronde 131 F stopte de oude rekening; van die rekeningen had 37% het alsnog gehaald. Nu loopt hij door en telt de start als een van de twee het haalt. Zelfde regel in fase 1 (60 dagen onder 100, oude stopt), hoogstens drie challenges samen. Fase 2: vanaf dag 45, 60 of 75 onder 100, 97 of 95 een nieuwe ernaast; hoofdversie 60 dagen onder 97. Paden, 180 dagen. *Eis:* tegenover hoogstens drie zonder deze regel minstens 3 punten beter op 2023–2026 én op 2018–2022, zwakste FTMO-jaar niet lager, alle negen beter. Zelfs dan alleen een voorstel: twee rekeningen tegelijk heeft nog geen ja van Cas.

**Uitkomst D: helpt een beetje, te weinig. Afgewezen.** Hoogstens drie challenges, 60 dagen onder 97: 83,7 → 85,3% en 52,6 → 54,2% (+1,6 en +1,6, eis 3), FTMO 142/138/183/150 → 150/142/183/150, 1,73 → 1,87 gekocht. Alle negen versies geven +1,4 tot +1,6 en +1,6 tot +2,5; met hoogstens twee +1,2 tot +1,5 en +0,1 tot +0,7. Narekenen: `python3 -B mini/opnieuw.py vast <map met paden>`; A en B met `sim starten … tweede=60 hoogstens=3 apart=1 dertig=1`.

**Besluit van ronde 132.** Aan 1.3 Plus en de robot verandert niets. De standaardinstellingen zijn precies de geteste; ze staan nu ook als lijst in `../kantoor/LEESMIJ.txt`.

## Robot TVW-Plus 1.10: stand voor een echte FTMO-challenge (Claude, 25 december 2026)

Ja van Cas op de vraag of er een aparte challenge-stand in mag die op een echte FTMO-challenge handelt en na elke fase vanzelf stopt.

- **Hoe het werkt:** `ChallengeRekening` = nummer van de challenge of de verificatie. Handelt alleen als firma of server FTMO heet, het nummer klopt en er losse trades naast elkaar mogen. `DemoRekening` en `TelVanaf` moeten dan leeg zijn. Start = eerste storting. Bij het doel alles dicht en klaar; het saldo moet echt boven het doel staan.
- **4 handelsdagen:** FTMO telt een dag (Praag) waarop een trade is geopend. In de demo-stand wacht de robot die dagen alleen af, bij een echte challenge moeten ze er komen: per werkdag tussen 8 en 16 uur UTC een kleinste trade in goud van een minuut, stop 0,02% van de start. Kost dat het doel, dan handelt hij gewoon door.
- **Opdrachten:** na meer dan 10 mislukte opdrachten op rij nog hoogstens een poging per minuut (FTMO kan bij te veel serververkeer ingrijpen).
- **Regels nagelezen bij FTMO (25 december 2026):** robots mogen; platformtijd volgt de Amerikaanse zomertijd (New York + 7); dagverlies vanaf het saldo om middernacht in Praag; doel telt met alles dicht; fase 2 krijgt een nieuwe login na 1 tot 2 werkdagen. Over heel kleine trades voor handelsdagen staat niets op de gelezen pagina's.

| Jaar | Demo-stand, fase 2 apart | Challenge-stand | Percentage |
|---|---|---|---|
| 2023 | 153 | 153 | 84% |
| 2024 | 149 | 151 | 81% → 83% |
| 2025 | 183 | 183 | 100% |
| 2026 | 153 | 153 | 84% |
| **Samen van 732** | **638** | **640** | **87%** |
| 2018–2022 van 915 | 465 | 463 | 51% |

(robotcode, 10.000 dollar, FTMO-kosten, 180 dagen, na 60 dagen onder de start opnieuw, hoogstens drie; `sim starten … apart=1 echt=5001 firma=FTMO`. Niets kwijt.)

Met hoogstens twee challenges, zoals LEESMIJ zegt: 143, 150, 183 en 135 = 611 van 732 (83%), zwakste jaar 2026 met 74%.

- **Controles:** demo-stand start voor start gelijk aan 1.01 (1.647 starts, 2018–2026). De proef kijkt zelf na of er bij "gehaald" 4 dagen met een nieuwe trade zijn, het saldo boven het doel staat en alles dicht is: 0 fouten. Drie robots met een expres ingebouwde fout (3 dagen, 20 dollar te vroeg, handelsdagen overslaan) worden betrapt. Ook met herstarts, geweigerde orders, late geschiedenis, en zes sloten: 0 trades. MetaEditor 0 fouten, 0 waarschuwingen.
- **Niet te testen hier:** een echte FTMO-rekening, hun precieze firmanaam in MT5 en de VPS. Herkent hij FTMO niet, dan handelt hij niet en staat de reden in de grafiek.

## Ronde 133: hangt 1.3 Plus af van het hele uur, en wat doet de spread om middernacht? (Claude, 25 december 2026)

**Waarom.** Cas vraagt verder te gaan met verbeteren. Signalen, risicoverdeling en het moment van opnieuw beginnen zijn uitgezocht (rondes 112 tot 132). Nooit gemeten: (1) de robot rekent zijn hoogste punt, uitstap en ATR op uurcandles van heel uur tot heel uur. Dat het hele uur goed uitkomt kan geluk zijn. (2) De test rekent de spread van FTMO dag en nacht gelijk, terwijl die rond middernacht servertijd breder is.

**Plan, vastgelegd vóór de uitkomst** (robotcode 1.10, FTMO-kosten, 10.000 dollar, 183 starts per jaar, 180 dagen, na 60 dagen onder de start opnieuw, fase 2 apart, ongunstige volgorde van top en bodem)
- **A. Andere klok:** alle koersen 15, 30 en 45 minuten verschoven en de uurcandles opnieuw gemaakt uit kwartiercandles; filter en Azië-keuze gaan mee. Hoogstens twee en hoogstens drie challenges, 2023–2026 en apart 2018–2022. Het gemiddelde van de vier klokken is een eerlijker verwachting dan het hele uur alleen; scheelt dat meer dan 2 punten, dan noem ik voortaan het gemiddelde.
- **B. Elk kwartier kijken:** hoogste punt, laagste punt en ATR over dezelfde 48, 96 en 24 uur, maar elk kwartier bijgewerkt in plaats van elk uur; nog steeds hoogstens één nieuwe eenheid per uur. Dat haalt het toeval van de klok eruit. *Eis:* eerst 2018–2022, minstens 3 punten beter dan het gemiddelde van de vier klokken én beter dan het hele uur, geen jaar meer dan 5 punten lager. Dan pas één keer 2023–2026 met dezelfde eis, zwakste jaar niet lager.
- **C. Spread om middernacht:** goud 5 en 10 keer de gewone spread van 23.55 tot 00.05 en in het eerste kwartier na de dagelijkse pauze en het weekend, bitcoin 3 keer rond middernacht. Kost het minstens 2 punten, dan een versie zonder nieuwe instap in die kwartieren, met een eigen eis vooraf.
- **D. Derde challenge sneller:** is er bij de derde minder dan 90 dagen over, dan met de snelle versie. Paden van ronde 130. *Eis:* +3 punten op 2023–2026 én op 2018–2022, zwakste FTMO-jaar niet lager, en hoogstens 1 op de 100 starts vaker alles kwijt.
- Er wordt niets gebouwd zonder een ja van Cas.

**Aanvulling op A, vastgelegd na de eerste uitkomst van A en vóór deze meting.** Met een andere klok schuift ook het Azië-deel (instap 2.00 uur UTC, bij de opening in China) een kwartier of meer op, en dat hoort echt bij een vaste tijd. Daarom *A2*: alleen de twee trends op klok 15, 30 of 45, Azië op het hele uur, filter gelijk. En *B* zo gebouwd dat Azië op het hele uur blijft. De eis van B geldt tegenover het gemiddelde van A2 en het hele uur.

**Aanvulling A3, vastgelegd vóór de meting: komt het van het filter of van Azië?** De trends op een andere klok geven bijna hetzelfde (A2), dus het verschil in A zit in het filter of in Azië. *Filter:* gewone koersen met de filterstand van klok 15, 30 en 45. *Azië:* verschoven koersen met de filterstand van het hele uur. Komt meer dan de helft van het verschil van één van de twee, dan volgt daarvoor een eigen plan.

**Uitkomst A3: het is Azië.** Met de filterstand van een andere klok 642, 643 en 639 van 732 (hele uur 640), op 2018–2022 lager (413, 387, 395 tegen 463). Met Azië 15, 30 of 45 minuten later 584, 525 en 642. Het Azië-deel los, gemiddelde winst per trade na FTMO-kosten in R (keer het risico), `gptA` op verschoven koersen:

| Klok | −60 | −45 | −30 | −15 | **0** | +15 | +30 | +45 | +60 |
|---|---|---|---|---|---|---|---|---|---|
| 2023–2026 | +0,06 | +0,06 | +0,05 | +0,10 | **+0,17** | +0,12 | +0,01 | +0,11 | +0,03 |
| 2018–2022 | −0,08 | −0,14 | −0,12 | −0,10 | **−0,17** | −0,11 | −0,05 | −0,17 | −0,03 |

Het hele uur is in 2023–2026 de beste van de negen en in 2018–2022 een van de twee slechtste. Op de oude jaren verliest Azië op alle negen klokken. Een eerlijke verwachting is dus ongeveer nul, niet +0,17.

**Vervolg E, vastgelegd vóór de uitkomst: minder of geen Azië, voor een half jaar met opnieuw beginnen.** Voor 90 dagen en met één challenge is dit eerder gemeten (rondes 107, 110 en 129), niet met de regel van 60 dagen en niet met de robotcode. Rest van de robot en het filter gelijk.
- *E1* Azië 0 (nu 1,0), *E2* Azië 0,5, *E3* Azië 0 en bitcoin 0,75 in plaats van 0,625. Hoogstens twee en hoogstens drie challenges.
- *Vergelijken met* het gemiddelde van 1.3 Plus met Azië op de vier klokken (0, 15, 30, 45 minuten), want het hele uur is achteraf de beste. Het hele uur zelf staat er altijd naast.
- *Eis:* minstens 3 punten beter dan dat gemiddelde op 2018–2022 én op 2023–2026, bij twee en bij drie challenges samen; op 2018–2022 ook niet slechter dan het hele uur; zwakste jaar van 2023–2026 niet lager dan bij dat gemiddelde; niet vaker alles kwijt.

**Uitkomst E: zonder Azië valt 2026 om. Afgewezen.** Hoogstens drie challenges, 2023/24/25/26: E1 138/155/183/**23**, E2 136/150/183/78, E3 142/156/183/23, tegen 138/161/175/124 gemiddeld over de vier Azië-klokken en 153/151/183/153 op het hele uur. 2018–2022 358, 390 en 366 tegen gemiddeld 397. 2026 leunt dus bijna helemaal op Azië, en Azië op het moment van instappen.

**Vervolg F, vastgelegd vóór de uitkomst: Azië verdelen over vier instappen.** Een kwart van de gewone grootte om 2.00, 2.15, 2.30 en 2.45 uur UTC. Elk kwart kiest zijn eigen richting uit zijn eigen 120 dagen en stapt uit volgens zijn eigen uren, precies zoals Azië op die klok in A3. Trends, rem, filter en grenzen gelijk. Zo middelt het geluk van één moment weg.
- *Vergelijken met* het gemiddelde van de vier losse klokken (Z): 597,75 en 550 van 732 (hoogstens drie en twee) en 396,75 en 367,75 van 915.
- *Eis:* minstens 3 punten beter dan dat gemiddelde op 2018–2022 én op 2023–2026, twee en drie challenges samen; zwakste jaar van 2023–2026 niet lager dan bij dat gemiddelde (hoogstens drie 124, hoogstens twee 87); niet vaker alles kwijt. Dat het hele uur alleen achteraf hoger uitkomt telt niet als bezwaar, maar staat er wel bij.
- *Buren:* alleen 2.00 en 2.30 (elk de helft), en 2.15 en 2.45 (elk de helft): allebei ook beter dan hun eigen gemiddelde.
- *Controle van de rekenweg:* met alleen het kwart van 2.00 uur op volle grootte moet elke trade gelijk zijn aan de robot.

**Uitkomst F: beter op 2023–2026, slechter op 2018–2022. Afgewezen.** Eén kwart op volle grootte is trade voor trade gelijk aan de robot (hoogstens 1 cent afronding in de stop).

| | Vier klokken gemiddeld | Verdeeld over vier | Punten |
|---|---|---|---|
| 2023–2026, hoogstens twee | 550 van 732 | 140/161/183/99 = 583 | +4,5 |
| 2023–2026, hoogstens drie | 597,75 van 732 | 148/164/183/138 = 633 | +4,8 |
| 2018–2022, hoogstens twee | 367,75 van 915 | 19/130/171/4/0 = 324 | −4,8 |
| 2018–2022, hoogstens drie | 396,75 van 915 | 19/136/171/4/0 = 330 | −7,3 |

De buurversies zijn daarom niet afgemaakt.

**Uitkomst A en A2: de trends zijn stevig, het hele pakket niet.** Alleen de trends op klok 15 / 30 / 45: 636 / 634 / 636 met hoogstens drie en 604 / 607 / 599 met hoogstens twee (hele uur 640 en 611); 2018–2022 478 / 488 / 474 en 433 / 445 / 430 (463 en 407). Alles verschoven: 595 / 522 / 648 en 537 / 479 / 588; 2018–2022 385 / 414 / 317 en 361 / 387 / 297.

**Uitkomst B: elk kwartier kijken is te weinig beter. Afgewezen.** 2018–2022 102/145/157/83/3 = 490 en 77/139/154/66/3 = 439, tegen gemiddeld 475,75 en 428,75 over de vier trendklokken: +1,6 en +1,1 punt, eis 3. Geen controle op 2023–2026.

**Uitkomst C: de brede spread om middernacht kost bijna niets.** Goud 5 en 10 keer, bitcoin 3 keer: 636 en 607 van 732 bij allebei (nu 640 en 611). 2018–2022 469 en 424 bij 5 keer, 449 en 393 bij 10 keer (463 en 407). Minder dan 2 punten, dus geen aparte regel nodig.

**Uitkomst D: een snellere derde challenge. Afgewezen.** Paden: 83,7 → 84,7% en 52,6 → 56,3%, maar alles kwijt gaat van 0,0 naar 6,1% en naar 24,7% (`mini/opnieuw.py snel`).

**Besluit van ronde 133. Aan 1.3 Plus verandert niets, wel aan het cijfer dat we noemen.** Welk kwartier Azië instapt bepaalt veel, en 2.00 uur is in 2023–2026 achteraf de beste van negen. Een eerlijke verwachting is het gemiddelde van de vier klokken (robotcode, fase 2 apart, 180 dagen):

| Jaar | Hoogstens twee: genoemd → eerlijk | Hoogstens drie: genoemd → eerlijk |
|---|---|---|
| 2023 | 78% → 70% | 84% → 76% |
| 2024 | 82% → 87% | 83% → 88% |
| 2025 | 100% → 95% | 100% → 95% |
| 2026 | 74% → **48%** | 84% → **68%** |
| **Samen** | **83% → 75%** | **87% → 82%** |
| 2018–2022 | 44% → 40% | 51% → 43% |

Alles kwijt gemiddeld 1,2% met hoogstens twee en 0% met hoogstens drie. Met hoogstens drie challenges scheelt het in 2026 20 punten, dus een derde achter de hand is nu belangrijker dan we dachten. Nieuwe versies moeten voortaan ook op de vier Azië-klokken beter zijn, niet alleen op 2.00 uur.

**Narekenen:** `TVW_KLOK=15 node losse-robot/proef.cjs <werkmap> candles` (met `TVW_OUD` en `TVW_ALLEEN=1` en `oud` voor 2018–2022) maakt verschoven koersen en het filter; daarna `sim starten <werkmap> <jaar> filter=<werkmap van klok 0>/filter.txt saldo=10000 fijn=1 sluitslip=0.0001 comuit=0.5 omkeer=1 dagen=180 apart=1 echt=5001 firma=FTMO tweede=60 hoogstens=3`. C met `breed=5` of `breed=10`. E is `GEWICHT` in de robot. Azië los: `node mini/azie.cjs`.

## Ronde 134: kan Azië minder van geluk afhangen? (Claude, 25 december 2026)

Ja van Cas op hoogstens twee keer opnieuw beginnen (maximaal drie challenges); LEESMIJ en de uitleg bij `NieuweNa` zijn aangepast, de handel niet. Daarna weer verder.

**Waarom.** Ronde 133: het kwartier waarin Azië instapt bepaalt veel, vooral in 2026. Azië kiest elke dag mee of tegen op grond van zijn eigen laatste 120 dagen. Dat is een schatting uit weinig, ruizige trades. Dezelfde 120 dagen op vier klokken geven vier metingen van hetzelfde, dus een rustiger schatting.

**Plan, vastgelegd vóór de uitkomst**
- **A. Gedeelde keuze.** De robot blijft op één tijd instappen met hetzelfde signaal, dezelfde stop en hetzelfde beheer. Alleen de keuze mee, tegen of niets komt uit het gemiddelde van de vier klokken (hele uur, 15, 30, 45 minuten) over de laatste 120 dagen, zelfde drempel van 2R. Alleen trades die dan al dicht zijn tellen mee. *Buren:* 60, 180 en 240 dagen, drempel 0 en 4R.
- *Eerst het Azië-deel los,* zonder rekening: gemiddelde R na FTMO-kosten (1,59 bp), gemiddeld over de vier klokken, apart voor de jaren vóór 2018, 2018–2022 en 2023–2026. Door naar de hele rekening als A in minstens twee van de drie perioden beter is dan de eigen keuze en in geen ervan meer dan 0,03R slechter, en de meeste buren ook beter zijn.
- *Dan de hele rekening:* robotcode, vier klokken, hoogstens twee en drie challenges, 180 dagen. Eis zoals in ronde 133: gemiddeld over de vier klokken minstens 3 punten beter op 2018–2022 én 2023–2026, zwakste jaar niet lager, niet vaker alles kwijt.
- *Ter informatie:* altijd mee en altijd tegen, om te zien of de keuze zelf iets waard is.

**Uitkomst A: een gedeelde keuze helpt niet. Afgewezen.** Azië los, gemiddelde R na kosten over de vier klokken (`node mini/keus.cjs <van> <tot>`):

| Keuze | 2008–2017 | 2018–2022 | 2023–2026 |
|---|---|---|---|
| Eigen 120 dagen (nu) | −0,029 | −0,125 | **+0,100** |
| Gedeeld over vier klokken, 120 dagen | −0,020 | −0,132 | +0,041 |
| Buren (60, 180, 240 dagen; 0R, 4R) | −0,035 tot +0,003 | −0,146 tot −0,113 | +0,017 tot +0,074 |
| Altijd mee | +0,031 | −0,097 | +0,056 |
| Altijd tegen | −0,157 | −0,113 | −0,015 |

Niet doorgerekend als hele rekening. Wel een feit om te onthouden: over 19 jaar en vier klokken heeft Azië geen voordeel, met geen enkele keuze. Het verdient alleen in 2024–2026.

**Vervolg B, vastgelegd vóór de uitkomst: iets beters op die plek, goud kopen op vaste uren.** Bekend uit de literatuur: goud stijgt vooral buiten de Amerikaanse handelsuren. Kaart van alle instap- en uitstapuren (New York-tijd, werkdagen, 3 tot 20 uur vasthouden, kopen en verkopen), beweging in basispunten min FTMO-kosten (1,59 heen en terug, 1,2 glijden, 1,7 rente over 17.00 New York bij kopen, 3 keer op woensdag).
- *Kiezen* op 2008–2017: beste venster, waarbij alle vensters met een uur eerder of later instappen of uitstappen ook positief zijn, t minstens 3.
- *Controle* op 2018–2022: t minstens 1,65 en minstens 3 van de 5 jaren positief. Daarna pas 2023–2026 bekijken, alle jaren positief.
- *Alleen dan* als vervanger van Azië in de hele rekening, op vier klokken.

**Uitkomst B: vaste uren leveren niets op na kosten. Afgewezen.** Beste van 864 vensters op 2008–2017: kopen om 20 uur, verkopen om 4 uur New York, +1,3 bp per nacht, t 1,42 (nodig 3). Het patroon is er wel (avond en Aziatische uren +0,5 tot +1,0 bp per uur, 7 en 11 uur −1,5), maar het is kleiner dan spread, glijden en rente. Niet verder gecontroleerd (`mini/uren.py`).

**Vervolg C, vastgelegd vóór de uitkomst: Azië altijd mee met het signaal, zonder keuze.** Dit was in A alleen ter informatie; los was het beter dan de eigen keuze in 2008–2017 en 2018–2022 en slechter in 2023–2026. Het is eenvoudiger en heeft niets om op af te stemmen. Zelfde signaal, stop en beheer; zelfde eis voor de hele rekening als in A (vier klokken, +3 punten op 2018–2022 én op 2023–2026, zwakste jaar niet lager, niet vaker alles kwijt). Eerst hoogstens drie challenges; alleen als dat slaagt ook hoogstens twee. *Controle van de rekenweg:* met de eigen keuze uit een bestand moeten alle starts gelijk zijn.

**Vervolg D, vastgelegd vóór de uitkomst: Azië alleen als de kosten klein zijn tegenover de stop.** De stop is 0,15 keer de gewone dagbeweging. Op een rustige markt is dat zo krap dat spread, commissie en glijden (2,8 bp heen en terug) een groot deel van het risico opeten; in 2025 en 2026 bewoog goud veel meer. Dat kan verklaren waarom Azië alleen in 2024–2026 verdient, en het is vooraf bekend op elke dag. Regel: alleen handelen als de kosten hoogstens 15% van de stopafstand zijn (stop minstens 18,7 bp). *Buren:* 10, 12,5, 17,5 en 20%. *Eerst los* (drie perioden, vier klokken, keuze zoals nu): per vijfde deel van de stopafstand moet het resultaat vóór kosten gelijk en ná kosten oplopend zijn, en de overgebleven trades moeten in alle drie de perioden beter zijn dan nu. Pas dan de hele rekening met de eis van A.

**Uitkomst D: de kosten verklaren het niet. Afgewezen.** Alleen handelen bij kosten tot 15% van de stop: 2008–2017 −0,029 → −0,027, 2018–2022 −0,125 → **−0,212**, 2023–2026 +0,100 → +0,146. Vóór kosten zou elke groep van de stopafstand gelijk moeten zijn; dat is niet zo (2023–2026 +0,06 / +0,25 / +0,20, 2018–2022 −0,01 / −0,03 / −0,08 bij 11–15 / 15–20 / boven 20 bp). In 2018–2022 verliest Azië dus al zonder kosten.

**Uitkomst C: altijd mee met het signaal is niet beter. Afgewezen.** Robotcode, gemiddeld over vier klokken, hoogstens drie challenges (met de eigen keuze uit een bestand waren alle starts van 2019 en 2026 gelijk aan de gewone robot):

| Jaar | Nu | Altijd mee | Percentage |
|---|---|---|---|
| 2023 | 138 | 114 | 76% → 62% |
| 2024 | 161 | 166 | 88% → 91% |
| 2025 | 175 | 183 | 95% → 100% |
| 2026 | 124 | 125 | 68% → 68% |
| **Samen van 732** | **598** | **587** | **82% → 80%** |
| 2018–2022 van 915 | 397 | 390 | 43% → 43% |

**Besluit van ronde 134.** Aan 1.3 Plus verandert niets. Azië heeft over 2008–2022 geen voordeel, met geen enkele keuze, filter op kosten of verdeling over tijden, maar weglaten of halveren maakt de kans op slagen kleiner (ronde 133 E). Verder zoeken aan het Azië-deel op dezelfde koersen heeft geen zin; pas bij een nieuwe export opnieuw beoordelen. Gemiddeld gekocht bij hoogstens drie challenges over de vier klokken: 1,7 (2023–2026) en 2,1 (2018–2022).

**Narekenen:** `sim keus <map> <van> <tot> > keus.txt`, daarna `sim starten … keus=keus.txt mee=1`.

## Ronde 135: past 1.3 Plus in de hefboom van FTMO? (Claude, 25 december 2026)

**Waarom.** "Ga door met verbeteren van 1.3 Plus." Signalen, risicoverdeling, opnieuw beginnen en het Azië-deel zijn uitgezocht. Nooit gemeten: de marge. In ronde 107 gebruikte 1.3 op een Standard-rekening op zijn drukst 78% (goud 1:50, bitcoin 1:3,33). 1.3 Plus handelt 1,25 keer zo groot, en de proefbank van de robot kent geen marge: elke order gaat door. Bij te weinig marge weigert MT5 de order, en onder een grens sluit de broker zelf trades.

**Nagelezen bij FTMO (25 december 2026):** Standard "up to 1:100", Swing "up to 1:30"; van Standard naar Swing wisselen kan later niet. Per markt staat het niet op de gelezen pagina's; 1:50 en 1:3,33 komen uit ronde 107. Eenmaal funded moet op Standard alles dicht bij een marktpauze langer dan 2 uur.

**Plan, vastgelegd vóór de uitkomst** (robotcode 1.10, hoogstens drie challenges, 180 dagen, FTMO-kosten)
- **A. Meten.** Marge = lots × koers / hefboom, alle trades opgeteld (streng: tegengestelde goudtrades niet weggestreept). Past een order niet in de vrije marge, dan weigert de nagebootste broker hem. Gemeten: hoogste gebruik, hoeveel starts een weigering zien, en geslaagde starts. Hoofdversie goud 1:50, bitcoin 1:3,33. *Buren:* bitcoin 1:2 en 1:1, goud 1:20, en Swing (1:15 en 1:1).
- **B. Alleen als A in een jaar meer dan 2 punten kost of weigeringen geeft bij meer dan 2% van de starts:** een oplossing ontwerpen (kleinere order die nog past, of een andere volgorde), met de eis dat hij minstens de helft van het verlies terugwint en zonder margetekort niets verandert. Bouwen pas na een ja van Cas.

**Nagezocht:** andere sites noemen voor Standard goud 1:50 en crypto 1:3,3 (LuxAlgo, Propfirmmatch), maar ook 1:40 / 1:5 en 1:30 / 1:3. FTMO's eigen tabel is niet gevonden. Daarom een buur erbij: goud 1:30, bitcoin 1:3.

**Vervolg C, vastgelegd vóór de uitkomst: wat gebeurt er na het slagen?** De robot stopt na fase 2, en de bestaande funded-tactiek 1.0 zit alleen in het kantoor, dat een Windows-computer nodig heeft die dag en nacht aan staat. Cas heeft die niet. Wie slaagt, heeft dus nog niets om funded mee te handelen. Daarom: 1.3 Plus als robotcode op een funded Standard-rekening van 10.000 dollar, een jaar lang, zonder winstdoel, FTMO-kosten.
- *Regels:* verlies 10% vast en 5% per dag; goud dicht op vrijdag 23.30 uur servertijd en niets nieuws tot maandag; bitcoin loopt door in het weekend (buur: ook dicht). Elke 14 dagen uitbetalen wat boven de start plus een buffer van 3% staat (buur: geen buffer). Rond nieuws mag Standard 2 minuten niet openen of sluiten: niet nagebootst.
- *Grootte:* 1,0 / 0,8 / 0,6 / 0,48 keer 1.3 Plus (0,48 is ongeveer tactiek 1.0). Rem, filter, plafond en grens per idee gelijk.
- *Meten:* 61 starts per jaar, 2018–2026; rekening kwijt binnen een jaar, bruto uitbetaald per maand (Cas krijgt daar 80% van). 2026 is korter dan een jaar.
- *Kiezen* op 2018–2022: de grootste met hoogstens 2% kwijt. Daarna 2023–2026 ernaast. Doel van Cas: 3 tot 4% per maand met een heel kleine kans op verlies. Bouwen alleen na een ja.

**Uitkomst A en B: 1.3 Plus past in de hefboom van FTMO.** Hoogstens drie challenges, 180 dagen, klok 0:

| Hefboom goud / bitcoin | Hoogste gebruik 2023/24/25/26 | Starts met een geweigerde order (van 732) | Geslaagd |
|---|---|---|---|
| Geen marge (tot nu toe) | – | – | 640 |
| **1:50 / 1:3,33 (Standard)** | 95/84/78/89% | 0 | 640 |
| 1:30 / 1:3 | 96/93/94/99% | 39 | 640 |
| 1:20 / 1:3,33 | 93/92/97/96% | 39 | 640 |
| 1:50 / 1:2 | 100% | 170 | 640 |
| 1:50 / 1:1 | 100% | 533 | 617 |
| 1:15 / 1:1 (Swing) | 100% | 606 | 613 |

2018–2022 op Standard hoogstens 49% en 463 geslaagd, gelijk. Er is dus niets op te lossen. Vooral bitcoin gebruikt de marge. De nagebootste broker weigert alleen orders; gedwongen sluiten door de broker komt pas ver boven dit gebruik en is niet nagebootst.

**Uitkomst C: op volle grootte is 1.3 Plus gevaarlijk op een funded rekening, op ongeveer de helft niet.** Robotcode, 10.000 dollar, een jaar, 31 starts per jaar (2018–2026, 279 per versie; van de 61 om en om vanwege de rekentijd). Uitbetaald is bruto per maand.

| Grootte | Kwijt 2018–2022 | Kwijt 2023–2026 | Per maand 2018–2022 | Per maand 2023–2026 |
|---|---|---|---|---|
| 1,0 (zoals in de challenge) | **45,8%** | 16,9% | 0,78% | 2,98% |
| 0,8 | 14,2% | 0% | 0,69% | 3,17% |
| 0,7 (later erbij) | 1,9% | 4,0% | 0,83% | 3,16% |
| **0,6** | 0% | 0% | 0,71% | 3,05% |
| 0,48 | 0% | 0% | 0,62% | 2,81% |
| 0,6 zonder buffer | 0% | 0% | 0,74% | 2,99% |
| 0,6, bitcoin ook dicht in het weekend | 0% | 0% | 0,65% | 3,31% |

Volgens de regel vooraf wordt dat 0,6. Op de vier Azië-klokken blijkt die net te krap: klok 45 raakt in 2021 19% kwijt. Daarom ook 0,48 op vier klokken gemeten:

| Gemiddeld over vier klokken | 0,6 | 0,48 |
|---|---|---|
| Kwijt binnen een jaar 2018–2022 / 2023–2026 | 1,0% / 0% | **0% / 0%** (1.116 starts) |
| Diepste stand | −10,1% | −9,4% |
| Per maand 2023 / 24 / 25 / 26 | 3,0 / 3,1 / 4,0 / 1,4% | 2,6 / 2,8 / 4,0 / 0,9% |
| Per maand samen 2023–2026 | 3,0% | 2,7% |
| Per maand 2018–2022 (2022: 0) | 1,1% | 0,9% |

**Besluit van ronde 135.** Aan de robot verandert niets. Wel een voorstel voor Cas: een aparte funded-stand met 0,48 keer de grootte (hoogstens 0,48% per trade), goud dicht voor het weekend, geen winstdoel. 3 tot 4% per maand wordt niet gehaald. Beperkingen: 0% in de test is geen garantie (diepste stand −9,4%, grens −10%; starts overlappen), nieuwsregel van Standard niet nagebootst, en de regels van FTMO voor uitbetalen moeten eerst worden nagelezen. **Zonder ja niet bouwen.**

**Narekenen:** marge met `hefg=50 hefb=3.33` in `sim starten`; funded met `python3 -B losse-robot/funded.py <map>` (uitleg bovenaan).

## Ronde 136: tactiek 1.0 in de losse robot (25 december 2026)

**Vraag van Cas:** "Ja, zet 1.0 in de losse robot." Na het slagen gaat hij van 1.3 Plus naar 1.0, en dat kon alleen in het kantoor.

**1.0 volgens het kantoor:** 0,42 / 0,48 / 0,30% per trade (precies 0,48 keer 1.3 Plus), dezelfde rem, plafond 4,5% **keer de rem**, en het kleinste lot pas vanaf de **helft** (1.3 Plus: een kwart). Geen filter.

**Nagelezen bij FTMO, funded 2-Step Standard:** (1) alles dicht voor elke pauze langer dan 2 uur; (2) van 2 minuten voor tot 2 minuten na groot dollarnieuws mag goud niet openen of sluiten, en **een geraakte stop telt ook**: rentebesluit, banen, bbp (eerste raming), Fed-notulen, inflatie. Bitcoin staat niet in die lijst; (3) uitbetalen kan vanaf 14 dagen na de eerste trade, met alles dicht; (4) verliesgrens vast op 10% onder het beginbedrag, dag 5%; geen regel over de beste dag.
Pauzes in de goudkoersen 2018–2026: elk weekend, Goede Vrijdag, kerst en nieuwjaar, en elf Amerikaanse feestdagen waarop goud tussen 19.50 en 21.45 uur servertijd stopt. Allemaal uit te rekenen.

**Plan, vastgelegd vóór de uitkomst.** Goud gaat dicht om 23.30 uur voor een dichte dag en om 19.00 uur op een korte dag. Een jaar per start, 61 starts per jaar om en om, vier Azië-klokken, kosten en hefboom van FTMO, uitbetalen zoals in ronde 135 C.
- *Nieuws:* A niets doen (telt alleen de overtredingen); B goud dicht van 5 minuten voor tot 3 minuten na; C als B, maar op vaste tijden (elke werkdag 8.30 en 14.00 uur New York), voor als de nieuwsagenda van MT5 er niet is. De regel van FTMO gaat voor winst: het wordt B, met C als terugval, tenzij A nul overtredingen heeft.
- *Bitcoin in het weekend:* door laten lopen of ook dicht. FTMO zegt er niets over. Scheelt dicht minder dan 0,3% per maand over alle jaren, dan dicht: dan is het hele weekend alles dicht en kan Cas uitbetalen.
- *Filter:* geen, of half zo groot als uit vorm. Gekozen op 2018–2022: minst rekeningen kwijt, bij gelijk (verschil onder 0,5 punt) de kleinste kans op 8% onder de start, daarna de hoogste uitbetaling.
- *Buffer:* 3% laten staan of alles opnemen, alleen als advies.

**Vervolg D, vastgelegd toen alleen klok 0 van A, B, filter en weekend binnen was.** Op 10.000 dollar valt met het filter een deel van de trades weg, omdat het kleinste lot dan te groot is. Daarom ook: filter met het kleinste lot vanaf een kwart (zoals 1.3 Plus), en daarbij het plafond zonder rem. Overnemen alleen als er op vier klokken 2018–2022 geen rekening kwijt raakt, de kans op 8% onder de start hoogstens 1 punt hoger is dan met alleen het filter, en de uitbetaling in beide perioden hoger is.

**Uitkomst.** Geen enkele rekening kwijt, bij A, B, C, F en G. Per maand bruto, vier klokken, 576 dezelfde starts per versie:

| Versie | 8% of meer onder de start, 2018–2022 / 2023–2026 | Diepste stand | Per maand 2018–2022 | Per maand 2023–2026 (23/24/25/26) |
|---|---|---|---|---|
| B: 1.0, goud dicht rond nieuws, alles dicht in het weekend | 17,8% / 2,3% | −9,5% | 0,70% | 1,95% (1,77/2,38/2,77/0,43) |
| B, bitcoin door in het weekend | 20,9% / 2,3% | −9,8% | 0,67% | 1,98% |
| **F: B met het filter** | **0% / 1,2%** | −8,4% | 0,71% | 1,92% (2,13/1,68/2,67/0,88) |
| G: F, kleinste lot vanaf een kwart | 11,9% / 5,1% | −9,5% | 0,70% | 2,20% |
| H: G, plafond zonder rem | 13,1% / 5,1%, **1,2% kwijt** | −10,0% | 0,74% | 2,23% |

- *Nieuws (klok 0, 144 starts):* niets doen geeft 1.248 openingen of sluitingen in goud binnen 2 minuten van groot nieuws, 8 à 9 per jaar. Mijden kost 2,34 → 2,20% (2023–2026) en 0,46 → 0,43% (2018–2022).
- *Terugval zonder agenda:* elke werkdag twee keer dicht kost te veel (2,20 → 0,83%). Daarom na de eerste uitkomst veranderd: alleen de dagen waarop zulk nieuws kan vallen. Mist 6 van 444 tijden (spoedbesluit van maart 2020, data na de sluiting van de overheid in 2025, 5 juli 2018).
- *Bitcoin in het weekend* scheelt 0,03%: alles dicht.
- G en H vallen af volgens vervolg D.

**De robot zoals hij nu is** (F met de nieuwe terugval, vier klokken, 31 starts per jaar, 1.116 starts): 0 kwijt, diepste stand −8,6%, slechtste dag −3,0%, 1,91% per maand (2,08/1,64/2,72/**0,88**), 2018–2022 0,70% (0,36/1,49/1,59/0,07/0,00). Nul keer goud rond nieuws, nul keer iets open in het weekend. Goud stond alleen open in de storing van de beurs op 28 november 2025, die niemand kon voorzien.
Agenda werkt nooit (klok 0 en 30): 1,79 → 1,33%. Alles opnemen in plaats van 3% laten staan: 1,79 → 1,45% (2023–2026), 0,80 → 0,86% (2018–2022), ook 0 kwijt. Advies: 3% laten staan als FTMO dat toelaat.

**Lager dan de 2,7% van ronde 135.** Daar telden nog niet mee: het kleinste lot en het plafond van 1.0, feestdagen, nieuws, bitcoin dicht in het weekend, en het filter. 1,9% is het eerlijke getal.

**Gebouwd: TVW-Plus 1.20.** Nieuwe instelling `FundedRekening`. Demo en challenge handelen gelijk aan 1.10: 12 vergelijkingen (en 6 met storingen) zonder verschil in een trade. Feestdagen nagerekend tegen de koersen: alle dichte en korte dagen van 2018–2026 goed, alleen Juneteenth voor 2022 onnodig streng.
**Fout gevonden en hersteld door de proefbank:** staat een uitbetaling al in het saldo maar nog niet in de geschiedenis van MT5, dan rekende de robot terug vanaf een te laag bedrag en noemde hij de rekening verloren (17 van 28 starts, allemaal vlak na een uitbetaling). Op funded telt dat terugrekenen nu alleen als saldo en geschiedenis kloppen; de grens blijft bewaakt op het echte saldo en vermogen. Daarna 0 kwijt, ook met negen boekingen achterstand, en zonder achterstand is de handel gelijk gebleven.
**Tijdstappen:** in stappen van 9 in plaats van 40 seconden blijft de uitbetaling gelijk (1,97/1,13/2,90/0,88 tegen 1,93/1,13/2,95/0,88%, 22 starts per jaar, twee klokken). Met een op vijf orders geweigerd geeft de grove stap 47 keer goud rond nieuws, omdat de robot dan maar 3 keer mag proberen; met fijne stappen 0.
**Niet getest:** een echte broker, een FTMO-rekening, en of de nieuwsagenda op de VPS van MetaTrader werkt (een artikel op mql5.com zegt van wel, de handleiding zwijgt). Nieuwstijden: `nieuws.csv` van ronde 108, met 21 + 17 tijden die een uur verkeerd stonden hersteld, en de gaten van 2020–2022 en 2025 met de hand aangevuld; goud beweegt op die momenten 3 keer zo veel als op dezelfde tijd op andere dagen.

**Narekenen:** `sim starten <map> <jaar> … funded=5001 firma=FTMO modus=2 dagen=365 starts=61 elke=2 nieuws=<bestand> agenda=1 buffer=3` (uitleg boven in `sim.cpp`). `losse-robot/funded.py` van ronde 135 is hierdoor vervangen en staat nog in commit 4357ca5.

*Verder in `onderzoek-vanaf-137.md`.*
