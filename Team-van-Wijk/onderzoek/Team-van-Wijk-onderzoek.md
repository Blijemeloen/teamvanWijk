# Team van Wijk — aanvullende onderzoeksproeven

[Overdracht](../../Cas%20van%20Wijk/onderzoek/OVERDRACHT.md) · [eerste log](../../Cas%20van%20Wijk/onderzoek/Team-van-Wijk-onderzoek.md) · [vervolg t/m 75](../../Cas%20van%20Wijk/onderzoek/onderzoek-vanaf-33.md)

De branch is tussentijds opnieuw ingedeeld. Deze concepten blijven in de aangewezen onderzoeksmap, apart van de EA. De bestaande mappen en tactieken zijn ongemoeid gelaten. Cijfers steeds per startjaar 2023 / 2024 / 2025 / 2026 t/m 18 december. Gelijke 61 verspreide starts per jaar, beide fases samen in 90 dagen en minimaal vier feitelijke instapdagen per fase. De vensters overlappen sterk.

## Ronde 76 — Herinstap op goud met half risico

Vervolg op ronde 69–70. De resultaten van p90 zijn bytegelijk aan de inmiddels opgeslagen ronde 71. Na een vroege groepssluiting mag de eerste uitgevoerde T-herinstap op dezelfde serverdatum de helft van het gebruikelijke risicobudget krijgen. Na daadwerkelijke instap of dagwisseling vervalt de beperking. Gewone bijkopen, A en V blijven intact. Dezelfde selectie voor de schaduw. P91 toetst ook de halve positie bij gewijzigd saldo.

Reproductie in een losse werkmap van commit f18ace64dcb56e94ad9c99e314f1248d0ac279d1. Kopieer de bestanden uit concept-76/o2 naar Team-van-Wijk/onderzoek/o2 in die kopie. Draai vanuit de onderzoeksmap achtereenvolgens `bash o2/p92.sh M15`, `bash o2/p92.sh M5` en `node o2/p93.cjs`. De bronbestanden zijn onderzoeksversies van vóór de herindeling. Niet over de nieuwe motor heen schrijven.

High M15 12/15/44/16 en x3 9/6/42/16. High M5 12/14/45/17 en x3 10/11/42/16. Zwakste jaar bij elk van de vier vergelijkingen slechter dan twee zonder aanpassing. Afgewezen. Zie [controles](concept-76/o2/p93-resultaat.txt). Alle 16 jaarrekeningen uit p89 sluiten aan bij twee. De oorspronkelijke ordervolgorde, datagaten en het ontbreken van ticks blijven beperkingen. Geen nieuwe prijzen, brokerverbinding of demo.

## Ronde 77 — Vergelijking met fasegebonden risico

`bash concept-76/vergelijk.sh` vanuit deze map met de onderzoeksbron van a90789e, zie [uitvoer](concept-76/vergelijk.txt). Dezelfde einddatum en dageneis, bestaande high- en x3-profielen. Tactiek 1.3 gebruikt goud plus BTC, fasegebonden risico en andere portefeuillelimieten. High 24/26/50/23 (123 van 244), x3 17/25/47/21. Bij high één dagverliesoverschrijding in de 2025-challenges. Alle vier aparte doorlopende jaarproeven raken de gesimuleerde daggrens bij beide kostenprofielen. Deze motor rekent vanaf het hoogste van saldo en rekeningwaarde bij de dagwissel. Geen officiële FTMO-validatie.

Goud M5 met twee uit ronde 65 high 14/18/46/17 (95 van 244) en x3 12/12/41/16. Vorige goudbasis ronde 52 high 15/14/46/17 (92 van 244). De 2023-jaarproef verslechtert van −5,74% naar −5,79%. Geen van de drie voldoet. Geen bewijs dat alleen de marktkeuze het verschil verklaart. Volgende proef kan de vaste risicobegrenzing van ronde 52 met de faseverdeling van 1.3 combineren.

## Ronde 78 — Vast risicobudget bij 1.3 (concept)

`bash concept-78/basis.sh` met uitvoer in concept-78/basis.txt. Behoud r 1 en r2 0,8, trendgewicht 0,7, ochtend 0,8, BTC 0,5 en schaduwplafond 6,42857 uit 1.3. NetRisk reserveert commissie en begrote stopafwijking. Pas omvang toe op hoogstens het beginsaldo. Na iedere uitvoeringsbalk de gezamenlijke stopafstand terugbrengen tot 3% van de laagste van beginwaarde en actuele rekeningwaarde. Geen harde limiet binnen de balk. De afzonderlijke jaarrekeningen blijven op fase 1 risico.

High 22/27/48/22, aparte jaarproeven +32,70/+38,53/+97,85/+17,31%. X3 12/25/42/22 en −5,20/+25,23/+76,22/−3,90%. Geen gesimuleerde verliesgrensoverschrijding, wel twee negatieve stressjaren. Minder slagingen dan 1.3. Geen live-inbouw.

## Ronde 79 — Vóór de order ruimte tot verliesgrenzen reserveren

Concept in [concept-78](concept-78/). Reproduceer vanaf deze map met `bash concept-78/proef.sh high` en `bash concept-78/proef.sh x3`, bewaar de uitvoer als high.jsonl en x3.jsonl in concept-78. `node concept-78/controle.cjs` verifieert de tellingen. De bron voor markten en signalen is dezelfde als in ronde 77. Geen vervangende kosten. Nieuwe motor alleen voor onderzoek.

De filter berekent wat bij alle bestaande stops overblijft inclusief verwachte stopafwijking. Per nieuwe order reserveert hij één procentpunt marge tot 5% dagverlies en 10% totaalverlies. Hij verkleint of weigert de order als die niet past. Het budget groeit niet mee met gerealiseerde winst. De schaduw blijft die van ronde 78. Getest met gezamenlijke stopruimte 3/3,5/4% na elke balk. In alle gevallen maximaal 0,80% gepland per positie en vier echte instapdagen per fase. Synthetische tests voor dag-, totaal- en gecombineerde risico's geslaagd.

| Stopruimte | High | X3 | Minimum high / x3 |
|---|---|---|---|
| 3% | 22/27/48/22 | 12/25/42/22 | 22 / 12 |
| 3,5% | 22/26/49/23 | 13/22/42/22 | 22 / 13 |
| 4% | 22/24/49/24 | 6/23/42/23 | 22 / 6 |

Geen uitval door de gemodelleerde verliesgrenzen. 3,5% gekozen voor controle op dezelfde prijzen. Bij high 120 van 244 tegen 123 voor 1.3. X3 99 tegen 110. Afzonderlijke jaarrekeningen 3,5% high +25,83/+44,32/+96,16/+31,86% en x3 +5,22/+34,18/+85,93/+12,35%. Maximaal gemodelleerd dagverlies 4% en maximaal verlies vanaf beginwaarde 7,80% over beide scenario's voor deze instelling. Geen garantie bij koerssprongen. De simulator kent de instapkoers al bij bepaling van de omvang. De naburige instellingen en het hergebruik van overlappende vensters geven onvoldoende zekerheid voor inzet. Geen EA-wijziging.

## Ronde 80 — Dagverlies bij een opening voorbij de stop

`bash concept-78/gaps.sh > concept-78/gaps.jsonl` en `node concept-78/gaptest.cjs`. De verliesgrenstoets telt nu bij geraakte stops ook een ongunstigere openingsprijs en de bestaande stopafwijking mee. Dit zat al in de geboekte sluitingsprijs van de simulator. De controle bij 3,5% reproduceert alle acht jaaruitkomsten en alle uitvalcategorieën. Jaarrekeningen samen 27 posities met een opening voorbij de stop bij high en 31 bij x3. Beide richtingen herkennen in een synthetische test een grote sprong als dagverliesoverschrijding. De veiligheidsmarge is dus geen garantie.

High 22/26/49/23, x3 13/22/42/22. Geen overschrijding in deze historische meting. Resultaten in 2026 t/m 18 december. Bekende beperkingen van de data blijven gelden, waaronder onvolledige uren, BTC deels op M30, geen tickvolgorde en geen afzonderlijke validering met ongebruikte prijzen. De M5-goudreeks zit niet in deze combinatie. Alleen onderzoek, geen demo, brokerverbinding of liveorder. Volgende stap: meet per fase en markt waar winsttempo verloren gaat door de kleinere orderruimte. Laat de verliesbuffers intact.

## Ronde 81 — Nieuw doel en behoud na slagen (concept)

Doel vanaf nu 85% over alle 244 starts samen bij hogere kosten, dus minimaal 208. Jaarcijfers blijven zichtbaar zonder jaarlijkse slagingsdrempel. Beperk verliesuitval tijdens en na beide fases. 5% per maand is een wens. De termijn van 90 dagen voor de challenge, de risicogrens van 0,90% en positieve jaarproeven bij hogere kosten blijven staan.

In concept-78 uitvoeren met `for cost in high x3; do node funded.cjs "$cost" 3.5 gaps > "funded-$cost.jsonl"; done`. Controles met `node gaptest.cjs` en `node bescherming.cjs` geslaagd. Jaarcijfers gelijk aan ronde 80. High 120/244 en x3 99/244, alle mislukkingen door tijd. Zwakste startjaar 2023 met 22 en 13. Geen nieuwe prijzen.

Hypothese is dat minder risico na slagen het ergste verlies beperkt. Start de dag na fase 2 opnieuw met 100. Eén te late start per profiel vervalt wegens minder dan 90 dagen vervolgdata. Gelijke vervolgdatums samengevoegd. High 40 en x3 34 unieke starts, nul gemodelleerde grensoverschrijdingen in 90 dagen bij alle drie de risico's met en zonder opname. Opname volgens bestaand model bij een geboekt saldo boven 100 na minimaal 14 dagen sinds de vorige opname, ook met open posities. Geen exacte uitbetalingsregels. Netto inclusief opgenomen bedragen vóór winstdeling, in procenten van de beginrekening. Drie blokken van 30 dagen per start, geen kalendermaanden. De motor berekent ieder cumulatief eindpunt opnieuw. Daardoor tellen technische gebeurtenistellers in s sommige transacties herhaald. Maxima en blokresultaten blijven vergelijkbaar.

| Kosten met opnames | Max risico | Mediaan | Slechtste blok | Negatief | Vanaf 5% |
|---|---:|---:|---:|---:|---:|
| high | 0,80% | +0,29% | −7,67% | 57/120 | 40/120 |
| high | 0,56% | +0,50% | −5,85% | 53/120 | 41/120 |
| high | 0,40% | +0,48% | −4,82% | 51/120 | 36/120 |
| x3 | 0,80% | +0,06% | −7,21% | 49/102 | 30/102 |
| x3 | 0,56% | +0,08% | −5,81% | 49/102 | 30/102 |
| x3 | 0,40% | +0,19% | −4,41% | 46/102 | 26/102 |

0,40% beperkt de zwaarste terugval in beide profielen. Geen aantoonbaar verschil in uitval. Selectie na slagen, sterk overlappende perioden, hergebruik van data en ontbrekende tickvolgorde beperken de conclusie. Geen demo of live-inzet. Volgende stap blijft het onderzoeken van tijdverlies per fase en markt zonder de buffers te verlagen.

## Ronde 82 — Aparte risicorem per markt (concept)

In concept-78 voor high en x3 met `for cost in high x3; do node markt82.cjs "$cost" 3.5 gaps > "markt82-$cost.jsonl"; done`. Toets of een zwakke markt de andere onnodig afremt. Vergelijk per markt de vorige dagreferentie met het gemiddelde van de voorgaande 60 waargenomen dagreferenties inclusief die vorige dag, in plaats van de gezamenlijke schaduwrekening. Zelfde halvering, portefeuillegrenzen en starts. Counts telt beslismomenten over ordergrootte vóór de buffercontrole, geen uitgevoerde trades. De controle reproduceert alle acht jaartotalen, uitvalcategorieën en jaarresultaten.

High van 120 naar 119/244 (22/26/49/22). Tijd fase 1 van 84 naar 87, fase 2 van 40 naar 38. Vier nieuwe successen tegenover vijf verloren successen. X3 van 99 naar 103 (17/22/44/20) met acht nieuwe en vier verloren successen. Geen verliesuitval, maximaal 0,80% gepland. High jaarproeven +37,31/+44,20/+84,00/+6,42%. X3 in 2026 −1,94%. Afwijzen, geen vervolg als funded variant. Alle nieuw geslaagde starts liepen eerder vast in fase 2. Vervolgonderzoek op dezelfde overlappende data is verkennend.

## Ronde 83 — Alleen fase 2 afzonderlijk afremmen (concept)

In concept-78 met de referentieregels uit ronde 82 uitvoeren via `for cost in high x3; do node markt82.cjs "$cost" 3.5 gaps fase2 > "markt83-$cost.jsonl"; done`. Toets of de vier herstelde starts bij high het gevolg waren van het gewijzigde risicobeleid in fase 2. Houd fase 1 en de afzonderlijke jaarproef gelijk. Geverifieerd op aantallen fase 1 en jaarresultaten. De risicofactoren weken bij orders in fase 2 af, maar de eindcategorie van iedere start bleef gelijk aan de referentie in beide kostenprofielen. High 120/244 (84 en 40 te laat), x3 99/244 (96 en 49 te laat), geen verliesuitval. Hoogste geplande risico 0,80%. Geen verbetering. De verschuivingen van ronde 82 hangen dus mede af van fase 1. Geen wijziging in funded beleid, geen onafhankelijke data of demo. Onderzoek vervolgens hoeveel tijd fase 1 overlaat bij dezelfde starts.

## Ronde 84 — Tijd na fase 1 en afstand tussen bijkopen (concept)

Vanuit concept-78 met `for cost in high x3; do node tempo84.cjs "$cost" 3.5 gaps > "tempo84-$cost.jsonl"; done` en `python3 tijd84.py`. Alle referentiestarts komen per uitkomst overeen met ronde 82. Na de overstap op de volgende kalenderdag resteerden bij high voor geslaagde starts mediaan 67 dagen en bij uitval in fase 2 nog 57,5. Slechts 10 van die 40 starts hadden minder dan 30 dagen over. Bij x3 waren dat 11/49. Bij high bleven 55 van 84 in fase 1 gestrande starts zelfs op hun hoogste gemeten rekeningwaarde onder +5% (mediaan piek +2,78%, inclusief open resultaat). Bij x3 63/96. Dit meet geen uitvoerbare intrabarwinst. Meer resterende tijd alleen verklaart de uitslag onvoldoende.

Hypothese voor fase 1 is dat later bijkopen bij afnemende trendsterkte verlies op valse versnellingen voorkomt. Deel de netto verandering over de laatste 24 H1-sluitingen ten opzichte van 24 uurstaven terug door de som van de absolute stappen. Bij een lagere waarde dan in het voorgaande blok schuift alleen een volgende goudtrendorder met zijn stop één ATR verder omhoog. De gezamenlijke schaduw en fase 2 blijven gelijk.

High 115/244 (22/25/47/21), drie hersteld en acht verloren tegenover de referentie. Tijd verstreken bij 87 en 42. X3 99/244 (11/22/44/22), twee hersteld en twee verloren. Tijd verstreken bij 95 en 50. Geen gemodelleerde verliesuitval, maximaal 0,80% gepland. Afwijzen. Geen gewijzigde jaarrekening of funded regel. Reeds gebruikte, overlappende vensters en dezelfde onvolledige uren, geen tickcontrole of demo. Onderzoek vervolgens of de lage pieken samenhangen met ontbrekende signalen of verlies per signaal.

## Ronde 85 — Netto per type instap bij gelijke looptijd (concept)

Vanuit concept-78 met `for cost in high x3; do node bijdrage85.cjs "$cost" 3.5 gaps > "bijdrage85-$cost.jsonl"; done` en `python3 samenvatting85.py`. Per groep gemiddelde aantallen, netto procentpunten per start en per instap. Groepen achteraf uit ronde 84. Voor de vergelijking loopt fase 1 steeds 14 of 90 dagen door inclusief open resultaat, zonder overstap. Een eerste controle met kunstmatig hoog doel week af doordat stratG het doel gebruikt bij de orderlogica. Hersteld door alleen de doelstop uit te zetten en doel 10 te behouden. Alle 976 sommen sluiten aan op de rekeningwaarden en alle 90-daagse mislukkingen in fase 1 op de eerdere resultaten.

High, eerste 14 dagen, 55 starts met piek onder 5% tegenover 120 geslaagde starts. Ochtendsignaal A 9,09 versus 8,45 instappen en −1,39 versus +1,23 procentpunt per start. BTC 6,45 versus 6,38 en −0,66 versus +1,22. Eerste goudtrend −0,29 versus +0,52 en vervolginstappen −0,46 versus +1,26. X3 eveneens verlies bij alle vier in de lage groep. Na 90 dagen high A −2,09 bij 59,75 instappen in de lage groep. Geen algemeen gebrek aan instappen. Achteraf groeperen op resultaat geeft selectiebias en geen voorspellend bewijs. Toets alleen met reeds gesloten trades of tijdelijke risicoreductie na verlies bij A helpt.

## Ronde 86 — Na twee verliestrades tijdelijk kleiner (concept)

In concept-78 met `for cost in high x3; do node reeks86.cjs "$cost" 3.5 gaps > "reeks86-$cost.jsonl"; done`. Alleen in fase 1 de volgende A-order halveren zolang de twee meest recente A-posities van dezelfde poging beide na kosten negatief sloten. Voor iedere beslissing gecontroleerd dat eerdere A-posities gesloten waren. Andere signalen, verliesbuffers en fase 2 ongewijzigd.

High 112/244 (21/24/45/22). Vier hersteld, twaalf verloren. 88 en 44 kwamen tijd tekort. X3 94/244 (12/23/39/20), twee hersteld en zeven verloren. 98 en 52 kwamen tijd tekort. Geen gemodelleerde verliesuitval, maximaal 0,80% gepland. Afwijzen. De lage groep uit ronde 85 is achteraf geselecteerd en verliesreeksen blijken geen bruikbare vervanging voor die selectie. Geen nieuwe jaar- of funded regel. Geen ongebruikte prijzen, demo of live-uitvoering. Vervolg onderzoek naar de verhouding tussen transactiekosten en de afstand tot de stop vóór de order.

## Ronde 87 — Vaste kostengrens voor het ochtendsignaal (concept)

In concept-78 met `for cost in high x3; do node kosten87.cjs "$cost" 3.5 gaps > "kosten87-$cost.jsonl"; done`. Fase 1 slaat A over als geschatte kosten meer dan 20% van de geplande stopafstand bedragen. Gebruik het laatste M15-interval van het signaaluur, de commissie en stopafwijking uit high bij beide tests. Geen koers van het volgende interval. Zonder laatste kwartier geen order. Proxy voor kosten tot stop, exclusief swap. De openbare export van CM maakt de bestaande kosteninstellingen beschikbaar aan de proef.

Bij high geen van 8113 beoordelingen boven de grens, bij x3 geen van 8678. Geen ontbrekend laatste kwartier bij deze beoordelingen. Het zijn herhaalde signalen in overlappende starts. Per start identieke uitslag aan de referentie, high 120 en x3 99. De grens heeft geen werking en toetst de hypothese onvoldoende. Vervolg met relatieve kosten tegenover uitsluitend eerdere signalen.

## Ronde 88 — Kosten tegenover de vorige 60 signalen (concept)

In concept-78 met `for cost in high x3; do node kosten88.cjs "$cost" 3.5 gaps > "kosten88-$cost.jsonl"; done`. In fase 1 geen A-order als de verhouding van ronde 87 hoger is dan de 45e kleinste van de laatste 60 geldige A-signalen zonder positiebeperking. Huidig signaal pas daarna toevoegen. Tijdens aanloop doorhandelen. High 3133 van 8739 beslissingen overgeslagen, 480 in aanloop en nul ontbrekende slotkwartieren bij die beslissingen. Door overlap en schuivende grenzen is dit geen vast aandeel.

High 110/244 (19/24/43/24), één hersteld en elf verloren. Tijd verstreken bij 97 en 37. X3 98/244 (12/23/41/22), drie hersteld en vier verloren. Tijd verstreken bij 109 en 37. Geen overschrijding van de gemodelleerde verliesgrenzen, maximaal 0,80% gepland. Afwijzen. Geen gewijzigd jaar- of funded beleid. De schatting kent de volgende uitvoeringsspread niet en de bestaande simulatie kent geen tickvolgorde. Geen ongebruikte prijzen of demo. Onderzoek vervolgens het effect van het vastzetten van de orderomvang op het signaalmoment in plaats van bij uitvoering.

## Ronde 89 — Omvang vóór uitvoering en reservering (concept)

In concept-78 met `for cost in high x3; do node toets89.cjs "$cost" 3.5 gaps > "toets89-$cost.jsonl"; done`. Controles `node test89.cjs` en `node gaptest.cjs` geslaagd. Bij signaal de omvang vastzetten met laatste slot, spread, eventuele stoporderprijs, bestaande afwijkingen en commissie. Openstaande plannen reserveren ook ruimte. De risicofactor en verliesruimte gelden bij planning. Daardoor verandert meer dan de instapprijs alleen. Schaduw blijft dezelfde referentie. MaxFill is risico vanaf de gesimuleerde uitvoering tot de oorspronkelijke stop inclusief commissie en begrote stopafwijking als percentage van het saldo bij planning. Geen gerealiseerd verlies en geen bovengrens bij een sprong door de stop.

High 119/244 (22/25/49/23), tijd 86 en 39. X3 97/244 (11/22/42/22), tijd 96 en 51. Geen gemodelleerde verliesuitval. Jaarproeven high +44,40/+48,78/+101,54/+25,18%, x3 +2,41/+35,74/+89,09/+11,61%. Maximaal 0,80% gepland. High 4 van 26145 uitvoeringen boven 0,90% tot maximaal 1,3626%, x3 2 tot 1,35114%, alle bij goudtrend in 2026. Per profiel ook één in de aparte jaarproef. Overlappende starts kunnen dezelfde gebeurtenis tellen. Onderzoek vervaltijd van orders. Nog geen exacte lotstappen, tickvolgorde of demo. De resultaten van ronde 81 gelden niet automatisch voor dit model.

## Ronde 90 — Goudstoporders vervallen aan het einde van het volgende klokuur (concept)

In concept-78 met `for cost in high x3; do node toets89.cjs "$cost" 3.5 gaps expire > "verval90-$cost.jsonl"; done` en `node test89.cjs`. Zelfde vooraf geplande omvang als ronde 89. Verwijder nog niet uitgevoerde stoporders voor goud vóór verwerking van de eerste balk vanaf de tweede uurgrens na de signaalbalk. Dit betreft instaporders, nooit de beschermende stop van een open positie. Bij een onderbreking is het oude plan dan niet meer actief. Vereist in de praktijk correcte vervaltijd bij de broker. Het model verwijdert ook reserveringen als er alleen BTC-balken zijn.

High 114/244 (20/25/47/22), tijd 87 en 43. X3 91/244 (9/22/41/19), tijd 100 en 53. Geen verliesuitval. Hoogste risico na uitvoering tot de begrote stop high 0,83453%, x3 0,83979%, geen overschrijding in de jaarproeven. Jaarproeven high +45,31/+47,69/+94,29/+25,21%, x3 +29,05/+34,11/+82,31/+3,19%. De veiligheidswinst gaat samen met vijf respectievelijk zes minder geslaagde starts. Geen bewijs voor bescherming tegen toekomstige koerssprongen. Dit is een uitvoeringscontrole op overlappende historische perioden. Geen nieuwe demo of validatie op ongebruikte prijzen. Vervolg de toets op behoud met opnames onder de gewijzigde uitvoering. Laat de EA ongemoeid.

## Ronde 91 — Behoud na slagen met vervaltijd (concept)

In concept-78 met `for cost in high x3; do node behoud91.cjs "$cost" 3.5 gaps > "behoud91-$cost.jsonl"; done`. Controles met `node test89.cjs` en `node gaptest.cjs`. Reproduceert per jaar de aantallen geslaagden van ronde 90. Na beide fases de volgende dag opnieuw vanaf 100. Eén te late start per profiel. Identieke vervolgdatums samengevoegd. Elke rekening loopt 90 dagen door. Blokken van 30 dagen sluiten samen aan op de eindwaarde inclusief opnames. Kalendermaanden apart gemeten tussen maandgrenzen. Resultaat als percentage van beginsaldo na kosten inclusief open posities en opnames vóór winstdeling. Bestaand opnamemodel van ronde 81, geen exacte brokerregels.

Geen gemodelleerde verliesuitval met of zonder opnames bij elk van drie risiconiveaus. High 37 unieke starts, 74 volledige rekeningmaanden uit 26 verschillende maanden. Met opnames bij 0,80/0,56/0,40% risico mediaan −0,04/+0,15/+0,45%, negatief 37/36/33 en minstens 5% bij 24/23/18. Slechtste maand −7,64/−5,65/−4,36%. X3 30 starts, 60 rekeningmaanden uit 23 maanden. Met opnames mediaan −0,59/−0,27/+0,01%, negatief 34/32/30, minstens 5% bij 14/12/11. Bij 0,40% daadwerkelijk gesimuleerde opname bij 32/37 en 26/30. Sterke overlap en selectie na slagen. Geen bewijs voor 100% behoud. Kies 0,40% voor een doorlopende controle zonder selectie. Geen demo of nieuwe data.

## Ronde 92 — Doorlopende rekening en winstbuffer (concept)

In concept-78 met `for cost in high x3; do node door92.cjs "$cost" 3.5 gaps > "door92-$cost.jsonl"; done`. Eén doorlopende simulatie per scenario van januari 2023 tot en met november 2026, zonder selectie na slagen of jaarlijkse herstart. December 2026 onvolledig en weggelaten. Maximaal 0,40% gepland. Vergelijk bij de bestaande gesimuleerde opnames de grens van 100 met 102 om 2% winst op de rekening te laten staan. Controle zonder opnames. Het achterlaten van winst beïnvloedt de risicoregel bij een laag saldo. Alle 47 maandverschillen inclusief opnames sluiten op het eindresultaat aan. In procenten van het oorspronkelijke saldo, inclusief open resultaat, vóór winstdeling. Geen samengestelde maandrendementen of daadwerkelijke uitbetalingen.

| Kosten | Buffer | Gemiddeld | Mediaan | Verliesmaanden | Vanaf 5% | Slechtste maand | Langste verliesreeks in maanden |
|---|---|---:|---:|---:|---:|---:|---:|
| high | 0% | 1,92 | 0,02 | 23 | 9 | −3,84 | 5 |
| high | 2% | 2,44 | 0,35 | 20 | 12 | −5,20 | 5 |
| high | geen opname | 3,68 | 0,75 | 19 | 16 | −6,68 | 5 |
| x3 | 0% | 1,44 | −0,13 | 24 | 7 | −3,69 | 5 |
| x3 | 2% | 1,50 | 0,16 | 22 | 9 | −6,38 | 6 |
| x3 | geen opname | 2,98 | 0,45 | 19 | 14 | −6,91 | 5 |

Geen verliesgrens geraakt. Met 2% buffer ligt de rekening op het diepste punt bij high 5,38% onder start tegen 6,70% zonder buffer. De slechtste maand verslechtert in beide kostenprofielen. Geen overtuigend bewijs voor een vaste buffer. Bij high met buffer eindigt de rekening op 97,31 na 117,33 aan cumulatieve modelopnames per 100 startkapitaal. Eén historisch pad, hergebruikte prijzen, geen onafhankelijke bevestiging of demo. Vervolg toets opnames uitsluitend als alle posities gesloten zijn.

## Ronde 93 — Winst opnemen zonder open posities (concept)

In concept-78 met `for cost in high x3; do node opname93.cjs "$cost" 3.5 gaps > "opname93-$cost.jsonl"; done`. Alle 47 maanden van de vier controles gelijk aan ronde 92. Nieuwe regel controleert bij dagwisseling op open posities en annuleert resterende orders bij opname. Geen gedwongen sluiting. De teller deferred meet dagen waarop posities een beschikbare opname blokkeren. Interval omvat ook de initiële wachttijd vanaf de eerste dagwisseling. Tijd tussen opnames hangt ook van winst af. Gesimuleerd vóór winstdeling, zonder afhandelingstijd, geen bevestiging van daadwerkelijke FTMO-regels.

High met 2% buffer lagen in de controle 13 van 30 opnames op momenten met open posities. Met nieuwe regel 21 opnames, 29 uitgestelde dagcontroles en maximaal 333 dagen tussen opnames. Maandgemiddelde +1,97%, mediaan +0,20%, 21/47 negatief en 12/47 vanaf 5%. Zonder buffer 22 opnames, maximaal 326 dagen ertussen, +2,12% gemiddeld, +0,20% mediaan, 21 negatief en 9 vanaf 5%. X3 met buffer 18 opnames, maximaal 348 dagen, +1,45% gemiddeld, +0,16% mediaan, 22 negatief en 9 vanaf 5%. Zonder buffer 22 opnames, +1,40% gemiddeld, +0,004% mediaan, 23 negatief en 6 vanaf 5%. Geen grens geraakt. Geen stabiel voordeel van 2% buffer. Eén historisch pad en onregelmatige opnames. Geen betrouwbare maandinkomsten aangetoond.

## Ronde 94 — Gelijktijdige orders naar verhouding verkleinen (concept)

In concept-78 met `node test89.cjs` en `for cost in high x3; do node toets89.cjs "$cost" 3.5 gaps expire share > "deel94-$cost.jsonl"; done`. Als gelijktijdige nieuwe plannen samen te groot zijn voor de verliesbuffer na bestaande reserveringen, vermenigvuldig ieder gewenst risico met dezelfde factor. Bewaar geplande omvang van eerdere orders. De bestaande ondergrens voor kleine orders blijft geldig. Test op budgetbehoud en standaardvolgorde geslaagd.

High 114/244 (20/25/47/22), tijd 87 en 43. X3 91/244 (9/22/41/19), tijd 99 en 54. Zelfde jaartotalen voor slagen als ronde 90 ondanks 1147 en 1091 gedeelde beslismomenten met ruimte boven de ondergrens in overlappende starts. Geen gemodelleerde verliesuitval, maximaal 0,80% gepland en 0,84% na uitvoering tot stop. Jaarproeven high +41,62/+39,18/+97,35/+25,68%. X3 +3,16/+30,23/+79,26/+3,93%. Geen verbetering, geen funded wijziging. Volgende stap controleer de afhankelijkheid van de grootste winstgevende trends met vooraf vastgelegde vertraging van instappen. Geen nieuwe prijzen, tickvalidatie of demo.

## Ronde 95 — Goudtrend een kwartier later activeren (concept)

In concept-78 met `for cost in high x3; do node toets89.cjs "$cost" 3.5 gaps expire delay > "traag95-$cost.jsonl" && node trends95.cjs "$cost" 3.5 gaps > "trends95-$cost.jsonl"; done`. Alleen T-orders activeren vanaf minuut 15 van het volgende uur met oorspronkelijke omvang, stop en vervaltijd. Kan een uitvoering boven het oude koopniveau veroorzaken. High 116/244 (25/23/47/21), tijd 87 en 41. X3 98/244 (14/22/41/21), tijd 94 en 52. Geen gemodelleerde verliesuitval. Maximaal 0,80% gepland, maar na instap tot stop boven 0,90% bij high 26 keer tot 1,48% en x3 33 keer tot 1,47% in overlappende starts. Verwerpen wegens uitvoeringsrisico.

Elke aaneengesloten reeks T-posities vanaf de eerste instap tot geen enkele meer open is telt als één trend. Alle nettobijdragen inclusief andere signalen sluiten aan op de zestien jaarmetingen. Trek de drie beste T-reeksen per jaar boekhoudkundig af, zonder nieuwe orders of aangepaste saldi te simuleren. Bij ronde 90 high resteert +25,02/+17,46/+72,79/+6,84%. X3 2026 resteert −12,27%. Bij vertraging 2026 high −10,99%, x3 −12,31%. Alle andere jaren blijven positief bij deze controle. Dit is concentratie achteraf en geen handelsregel. De 2026-reeks stopt 18 december. Geen onafhankelijke data of demo.

## Ronde 96 — Geen vertraagde goudorder na eerdere aanraking (concept)

In concept-78 met `for cost in high x3; do node toets89.cjs "$cost" 3.5 gaps expire fresh > "vers96-$cost.jsonl"; done`. Alleen na een waargenomen eerste M15-balk waarvan de high plus spread de koopstop nog niet bereikte, mag de in ronde 95 uitgestelde order actief worden. De order blijft in het eerste kwartier gereserveerd. Ontbrekend eerste kwartier blokkeerde in beide profielen 30 herhaalde beoordelingen in 2023. Dit zijn geen 30 unieke ontbrekende balken.

High 109/244 (25/25/37/22), tijd 93 en 42. X3 81/244 (11/21/28/21), tijd 104 en 59. Geen verliesuitval, maximaal 0,80% gepland, tot stop na uitvoering maximaal 0,88028% bij high en 0,87682% bij x3. Jaarproeven high +36,94/+42,28/+61,34/+27,47% en x3 +12,23/+39,16/+54,19/+12,67%. De bescherming werkt in de steekproef maar verlaagt het aantal geslaagde starts tegenover ronde 90. Geen invoering. Houd ronde 90 aan voor onderzoek. Vervolg meet het effect van het sluiten van open posities bij doelbereik op de eerstvolgende beschikbare uitvoeringsprijs in plaats van de gemeten rekeningwaarde. Geen onafhankelijke data, demo of aanpassing van de EA.

## Ronde 97 — Eerst sluiten, dan saldo toetsen (concept)

In concept-78 met `for cost in high x3; do node toets89.cjs "$cost" 3.5 gaps expire settle > "sluit97-$cost.jsonl"; done` en `node test97.cjs`. Koop, verkoop, einde termijn, kleine terugval en grote terugval door daggrens getest. Bij vier instapdagen en doel op rekeningwaarde vervallen instaporders. Sluit per markt op de eerstvolgende beschikbare opening met bestaande spread voor terugkoop en ongunstige prijsafwijking. Geen nieuwe instappen tijdens afwikkeling. Na sluiting onder doel doorgaan binnen dezelfde termijn en verliesgrenzen. Zonder resterende posities direct saldo toetsen. Zolang bitcoin M30 gebruikt alleen doelcontrole op de tweede en vierde M15-balk van het uur. Dit herstelt niet alle mogelijke timingverschillen in andere signalen of onvolledige uren.

High bij 16 van 281 sluitpogingen onder doel, x3 24 van 257. Dit zijn geen afzonderlijke mislukkingen, herhaalde pogingen en overlappende vensters tellen mee. High 114/244 (20/25/47/22), tijd 89 en 41. X3 91/244 (9/22/41/19), tijd 101 en 52. Geen verliesuitval, jaarproeven gelijk aan ronde 90. Gebruik de strengere saldocontrole voortaan. De optie reserve is een concept voor de volgende proef met vooraf ingeschatte sluitafwijking.

## Ronde 98 — Marge voor sluitafwijking (concept)

In concept-78 met `for cost in high x3; do node toets89.cjs "$cost" 3.5 gaps expire reserve > "sluit98-$cost.jsonl"; done`. Vóór opdracht tot sluiten verlangt de strategie bovenop het doel een marge van de som van omvang maal laatst bekende slotkoers maal bestaande prijsafwijking per positie. Geen extra kostenpost. Daadwerkelijk modelsaldo na sluiting blijft bepalend.

High 1 van 266 sluitpogingen onder doel tegen 16 van 281, x3 3 van 236 tegen 24 van 257. Geen toename in geslaagde challenges. Jaarverdeling, verliesuitval, tijdcategorieën en afzonderlijke jaarrekeningen gelijk aan ronde 97. Maximaal 0,80% gepland, tot stop na instap maximaal 0,83453% bij high en 0,83979% bij x3. Bruikbaar als uitvoeringsregel voor verder onderzoek. Geen onafhankelijk bewijs, nog steeds intervallen in plaats van ticks en geen demo. Herbereken vervolgstarts bij een volgende funded toets omdat het moment van slagen kan veranderen. Volgende stap controleer de bijdrage van BTC en goud afzonderlijk onder de nieuwe uitvoeringsregels met gelijke starts en schaduw.

## Ronde 99 — Bijdrage van de twee markten (concept)

In concept-78 met `for cost in high x3; do node apart99.cjs "$cost" 3.5 gaps > "apart99-$cost.jsonl"; done` en `python3 vergelijk99.py`. Blokkeer orders van één markt zonder gewicht naar de andere over te hevelen. Beide prijsreeksen blijven actief voor de gezamenlijke risicofactor en tijdstippen. Dit is een bijdragecontrole bij bestaande gewichten. Alle datums, jaartellingen, uitvalcategorieën en afzonderlijke jaarresultaten van de combinatie gecontroleerd tegen ronde 98.

High samen 114/244, goud 90 (7/21/44/18), BTC 11 (7/4/0/0). Bij 25 starts slaagde uitsluitend de combinatie. Bij 122 starts faalden alle drie. Goud alleen in 2023 −6,02%, BTC alleen in 2025 en 2026 −2,77% en −5,72%. X3 samen 91, goud 83, BTC 5. Geen gemodelleerde verliesuitval, maximaal 0,80% gepland. Behoud beide markten voor onderzoek. Zelfs achteraf kiezen uit deze drie kan bij high maar 122 starts redden. Geen bewijs voor een voorspelbare keuze. Geen nieuwe prijzen, demo of liveorders.

## Ronde 100 — Minder risico in fase 2 op de verliesmarkt uit fase 1 (concept)

In concept-78 met `for cost in high x3; do node fase100.cjs "$cost" 3.5 gaps > "fase100-$cost.jsonl"; done`. Toets bij dezelfde starts of een negatieve bijdrage na commissie en swap in fase 1 aanleiding is om het gewicht van die markt in fase 2 te halveren. Gesloten saldo sluit aan op beide bijdragen samen. Per start datum en duur van fase 1 gecontroleerd, de aparte jaarresultaten zijn gelijk aan ronde 98. De gegevens uit de eerste fase worden uitsluitend binnen dezelfde poging gebruikt.

High bij 41 starts BTC en bij 15 goud verminderd. Geen herstelde en vier verloren starts, 110/244 (18/24/47/21). Tijd 89 en 45. X3 bij 32 BTC en bij 14 goud verminderd. Geen herstelde en één verloren start, 90/244 (9/22/41/18). Tijd 101 en 53. Geen verliesuitval, maximaal 0,80% gepland. Afwijzen. Geen aangepaste funded regel. Zonder verbetering van fase 1 kunnen maximaal 155 van 244 starts slagen bij high. Volgende stap concentreer onderzoek op aanvullende signalen in de eerste fase die niet afhankelijk zijn van gelijktijdige stijging van beide markten. Geen onafhankelijke data, demo of liveorders.

## Ronde 101 — Terugkeer in het bereik en mislukte opleving (concept)

In concept-78 met `for cost in high x3; do node proef101.cjs "$cost" 3.5 gaps > "proef101-$cost.jsonl"; done`, `node test101.cjs` en `python3 -B analyse101.py`. Vergelijk twee blokken van twaalf H1-balken vóór het signaal. Rand zoekt een terugkeer na overschrijding bij weinig verschoven middens. Daling verkoopt bij lagere toppen en bodems na afwijzing van het midden. Beide alleen in fase 1 zonder goudpositie en zonder gelijktijdige A-order. Nieuwe order vervangt dan de T-order. Geen andere nieuwe goudorders zolang R openstaat. Stop buiten de signaalbalk met een tiende van de bereikbreedte extra en doel minstens één geplande stopafstand. Maximaal 0,40% gepland op R.

Technische controle op richting en gaten geslaagd maar geen enkele R-instap onder de eis van 25 opeenvolgende klokuren. Beide varianten high 114/244 en x3 91/244 gelijk aan referentie. Dit zegt niets over de waarde van de signalen. Onderzoek het effect van de dagelijkse handelspauze zonder ontbrekende koersen aan te vullen.

## Ronde 102 — Eén normale handelspauze in het prijsvenster (concept)

In concept-78 met `node test101.cjs`, `for cost in high x3; do node proef101.cjs "$cost" 3.5 gaps pause > "proef102-$cost.jsonl"; done` en `python3 -B analyse101.py proef102`. Goud H1 heeft in 2023–2026 tot 18 december geen venster met 25 opeenvolgende klokuren. Bij 788 van 789 tussenpozen van twee uur begon de volgende balk om 01 uur servertijd. Laat alleen een dergelijke enkele 23–01 overgang toe in de voorgeschiedenis, nooit direct vóór de signaalbalk. Geen opvulling. Vereis vier M15-balken voor het signaaluur. Synthetische tests voor richting, gebruikelijke onderbreking en ander gat geslaagd. Test van de regel inclusief tijdelijk vervangen van reguliere goudorders, geen zuivere bijdrage per trade.

Rand high 117/244 (22/25/48/22), tijd 88 en 39, 844 extra instappen inclusief herhalingen. Drie herstelde en nul verloren successen. X3 95/244 (11/22/43/19), tijd 99 en 50, zes hersteld en twee verloren. Daling high 112 (21/24/45/22), tijd 88 en 44. X3 91 (10/22/39/20), tijd 101 en 52. Geen verliesuitval, maximaal 0,80% gepland bij beide strategieën en maximaal 0,8444% na uitvoering tot stop. Fase 2 en afzonderlijke jaarregels onveranderd, jaarproeven gelijk aan ronde 98. Geen nieuwe funded proef.

Verwerp daling. Onderzoek rand verder zonder als bewezen verbetering te behandelen. Alle drie extra high-successen waren voorheen tijdverlies in fase 2. Geen eerdere fase 1-mislukking werd een volledig succes. Vervolg met gepaarde controle of het tijdelijk onderdrukken van reguliere orders of de R-transactie zelf bijdraagt. Overlap, hergebruik, intrabarvolgorde en ontbrekende demobevestiging blijven beperkingen.

## Ronde 103 — Pauzeren of de terugkeer verhandelen (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause > "stil103-$cost.jsonl"; done` en `python3 -B vergelijk103.py`. Alle starts van rand komen overeen met ronde 102 inclusief duur en aantallen. De variant stil volgt een denkbeeldige R-order op reeds verstreken M15-balken en blokkeert gedurende die tijd reguliere goudorders. Geen extra kosten, posities, reservering, handelsdagen of winst op de denkbeeldige order. De duur kan afwijken door andere portefeuillegrenzen en stopaanpassingen. Dit is een afzonderlijke strategie en geen exacte opsplitsing van oorzaken.

High referentie 114, stil 118 (24/25/47/22), rand 117. Van de drie extra successen van rand slaagden twee ook met stil. Bij het derde was de netto R-bijdrage −0,41 procentpunt. Bij stil vier hersteld, geen verloren. Tijd 86 en 40. X3 stil 95 (12/23/41/19), vijf hersteld en één verloren, tijd 100 en 49. Geen verliesuitval, maximaal 0,80% gepland. Netto R per instap bij high −0,059/−0,034/−0,081/−0,036 procentpunt, ook x3 alle vier negatief. Herhaalde instappen door overlap tellen mee. Geen reden voor extra R-posities. Toets een eenvoudige pauze zonder denkbeeldige uitstap. Geen nieuwe prijzen of demo.

## Ronde 104 — Eén ordercyclus pauze (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause uur > "uur104-$cost.jsonl"; done` en `python3 -B analyse101.py uur104`. Blokkeer alleen de goudorders van het signaaluur voor de volgende cyclus, hervat op de volgende H1-beslissing. De uitkomstcategorie van iedere start is gelijk aan ronde 98. High 114/244 (20/25/47/22), tijd 89 en 41. X3 91/244 (9/22/41/19), tijd 101 en 52. Geen verliesuitval, jaarproeven onveranderd. De eenvoudige regel verklaart de extra successen niet. Volgende stap controleer de langere pauze op verschoven startdatums en groepeer overlappende successen. Geen geïsoleerde nieuwe prijzen of demo, geen wijziging aan EA of funded beleid.

## Ronde 105 — Andere datums en overlap bij de pauzeregel (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause shift > "schuif105-$cost.jsonl"; done` en `python3 -B overlap105.py`. Verplaats de eerste zestig starts per jaar twee dagen naar voren in de kalender en de laatste één dag terug om binnen hetzelfde jaar en de beschikbare data te blijven. Alle 244 datums verschillen van het hoofdrooster. Zelfde prijzen. Vergelijk per start met en zonder langere pauze. Groepeer gewijzigde uitkomsten via overlappende 90-dagenvensters, inclusief ketens van overlap. Geen aanname van statistische onafhankelijkheid.

High verschoven van 113 naar 117 (25/24/47/21), tijd 87 en 40. Vier hersteld, nul verloren. Alle vier extra successen uit 2023, net als op het hoofdrooster. Samen vallen de acht in slechts drie groepen die in januari, augustus en december 2023 beginnen. X3 verschoven van 98 naar 99 (13/22/44/20), twee hersteld en één verloren, tijd 101 en 44. Geen gemodelleerde verliesuitval, maximaal 0,80% gepland en 0,841% tot stop bij instap. Geen onafhankelijke validatie. De verbetering op het hoofdrooster van 114 naar 118 blijft geconcentreerd in één startjaar. Geen wijziging in funded beleid of EA.

## Ronde 106 — Geen trendpositie uitbreiden na gezamenlijke zwakte (concept)

In concept-78 met `node zwakte106.cjs` en `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause cross > "zwakte106-$cost.jsonl"; done`. Bovenop stil uit ronde 103. In fase 1 geen T- of B-vervolgorder op de kalenderdag nadat beide markten lager sloten dan hun laatste geldige handelsdag én de mediaan van hun vijf voorgaande geldige dagstanden. Minimaal 18 waargenomen uurbalken per dag. Geen toekomstige dagstand gebruikt. Synthetische controle op dagverschuiving en ontbrekende uren. Vergelijk status op datum met stil103.

High 116/244 (22/25/47/22), twee verloren en nul hersteld. Tijd 88 en 40. X3 95/244 (12/23/41/19), tijd 102 en 47. Geen verliesuitval. High 1755 en 668 tegengehouden orderbeslissingen voor goud en BTC, inclusief herhaling van niet geraakte stoporders. Maximaal 0,80% gepland en 0,84% na uitvoering tot stop. Jaarproeven en funded beleid onveranderd. Afwijzen. Volgende stap controleer de langere pauze na slagen met de aangepaste startdatums en gesloten saldo uit ronde 98. Geen nieuwe prijzen, broker of demo.

## Ronde 107 — Vervolg na de langere pauzeregel, ook 365 dagen (concept)

In concept-78 met `for cost in high x3; do node behoud107.cjs "$cost" 3.5 gaps > "behoud107-$cost.jsonl"; done` en `python3 -B controle107.py`. Controleer startrooster en duur uit stil103, start dag na slagen opnieuw met 100. Maximaal 0,40% gepland, uitvoering ronde 90, buiten de challenge geen signaalpauze. Neem winst alleen op zonder open posities volgens ronde 93. Vergelijk 0% en 2% buffer en geen opname. Bij 365 dagen beslaat full alle dagen, blocks de eerste twaalf blokken van 30 dagen. Kalendermaanden alleen volledig. Maandresultaten inclusief open posities en opnames na kosten vóór winstdeling als percentage van de beginrekening.

High 118 geslaagd, één start te laat voor 90 dagen en 34 te laat voor 365 dagen. Identieke vervolgdatums samengevoegd. Geen gesimuleerde verliesuitval bij 39 starts van 90 dagen en 30 van 365 dagen. X3 95 geslaagd, één en 30 te laat, geen uitval bij 33 respectievelijk 25 unieke starts. Na 90 dagen high zonder buffer bij 33/39 opname en 11/39 netto negatief, met buffer 29/39 en 14/39. Na 365 dagen high alle 30 positief met beide opnamevarianten, bij x3 met buffer één van 25 negatief. Maximaal slechts 9 en 2 disjuncte vensters high, 8 en 3 x3. Dus geen betrouwbare uitvalkans.

Om overlap te beperken eerst per kalendermaand middelen over de rekeningen uit de 365-dagenproef. In 42 verschillende maanden high zonder buffer mediaan +0,150%, 20 negatief en 9 vanaf 5%. Met buffer +0,151%, 20 negatief en 10 vanaf 5%. X3 zonder buffer −0,116%, 22 negatief en 6 vanaf 5%. Met buffer −0,044%, 21 negatief en 9 vanaf 5%. Geen bewijs voor stabiele maandwinst of voorkeur voor de buffer. Selectie na slagen, gedeelde prijzen, geen onafhankelijke data of demo.

## Ronde 108 — BTC breekt omlaag terwijl goud stijgt (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause divergence > "verschil108-$cost.jsonl"; done` en `python3 -B analyse108.py`. Controles met `node test89.cjs`, `node test97.cjs`, `node test101.cjs` en `node test108.cjs` geslaagd. Bovenop de pauzeregel in fase 1, zonder open BTC-positie. BTC sluit onder het laagste niveau van de vorige 24 uur, goud hoger dan 24 uur geleden. Bevestig het signaaluur met onderliggende intervallen op beide markten en het vergeleken uur bij goud. Vervang de gewone BTC-order door verkoop (door) of koop (terug) met twee gemiddelde werkelijke uurbereiken afstand tot stop en driemaal die afstand tot doel. Omvang vooraf met maximaal 0,35% gepland. Geen andere BTC-order terwijl deze positie openstaat. Beide regels inclusief dit verdringingseffect vergelijken met stil op identieke datums.

High door 111/244 (20/25/46/20), tijd 92 en 41. Eén hersteld en acht verloren. Terug 111/244 (22/25/45/19), tijd 86 en 47. Drie hersteld en tien verloren. X3 door 91 (9/22/40/20), terug 87 (7/21/40/19), referentie 95. De nieuwe shortinstappen verloren gemiddeld in alle vier startjaren, de koopinstappen verloren in 2025 en 2026. Netto per instap telt overlappende starts herhaald. Geen verliesuitval, maximaal 0,80% gepland over alle regels en 0,8467% na instap tot stop. Jaarproeven en funded regels ongewijzigd.

Beide afwijzen. De jaaropbrengst en de kans op twee tijdige doelfases zijn verschillende maten. Vervolg onderzoek naar de afhankelijkheid van openstaande trendorders tijdens onvolledige handelsuren van goud en BTC. Controleer of een onvolledig uur tot te vroege plaatsing leidt voordat nieuwe signalen worden geselecteerd. Geen ongebruikte prijzen of demo, geen live-inzet.

## Ronde 109 — Uurslot en verval bij ontbrekende deelbalken (concept)

In concept-78 met `node uren109.cjs`, `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause clock > "uren109-$cost.jsonl"; done` en `python3 -B controle109.py`. Verwerk H1-beheer en nieuwe uurorders alleen als de waargenomen laatste deelbalk precies bij de uurgrens eindigt. Laat oude uurorders uiterlijk bij de daaropvolgende uurgrens vervallen bij beide markten. Dit geldt ook voor de gezamenlijke schaduw. Cijfers mogen door beide wijzigingen veranderen. Intrabarstops blijven actief.

Van 2023 t/m 18 december 2026 goud 39 onvolledige uren, waarvan 33 zonder slotinterval. BTC 28 met afwijkende som van intervallengtes waarvan 13 zonder slotinterval, daarnaast 24 H1-balken zonder uitvoeringsdata. Eén overlap bij overgang van M30 naar M15. Geen afwijkende slotprijs bij de vergeleken laatste balken. Geen invulling van gaten. Tests van rondes 89, 97, 101 en 108 slagen.

High 118 (24/25/47/22), tijd 87 en 39, alle 118 eerdere successen behouden. Jaarproeven +45,04/+42,83/+93,89/+25,19%. X3 95 (13/23/41/18), tijd 98 en 51. Eén hersteld en één verloren. Jaarproeven +2,94/+32,00/+82,31/+3,23%. Vooral 2023 is bij x3 erg gevoelig tegenover +29,05% eerder. Geen verliesuitval, maximaal 0,80% gepland. Behoud strengere tijdscontrole. Vervolg op de overgang M30 en M15 en de gemengde tijdstippen, ook in de schaduw. Ronde 107 geldt voor het eerdere model. Geen onafhankelijke gegevens of demo.

## Ronde 110 — Dubbel BTC-kwartier en tijdstippen gelijkzetten (concept)

In concept-78 met `for mode in dedup align; do for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause "$mode" > "${mode}110-$cost.jsonl"; done; done` en `python3 -B controle110.py`. Controles met node op test89.cjs, test97.cjs, test101.cjs, test108.cjs, uren109.cjs en gelijk110.cjs geslaagd. De M30-balk 23 januari 2024 om 06:00 servertijd omvat het eerste BTC-kwartier van 06:15. Gebruik M15 pas vanaf 06:30. Eén overlappende balk weggelaten in de simulatie. Geen verandering in succes, faseduur in dagen of jaarproeven van ronde 109.

Align groepeert daarnaast de goudprijzen voor uitvoering vóór de overgang in 12470 volledige halve uren met eerste spread, eerste opening, uitersten en laatste slot. Vijf ongepaarde kwartieren uitgesloten van uitvoering. De oorspronkelijke goudkwartieren blijven beschikbaar voor de historische ochtendregel en de signaalpauze. Twee H1-balken goud missen nu hun uitvoeringsdata volledig, bij twee wijkt het laatste beschikbare slot af. Geen vulling van gaten. Dit is een gevoeligheidstoets. De grovere uitvoering verandert ook de stopvolgorde en spreadbenadering.

High 117/244 (23/25/47/22), tijd 86 en 41, één hersteld en twee verloren. Bij 13 starts verandert ten minste één faseduur of de beschikbaarheid daarvan. X3 95 (13/23/41/18), tijd 98 en 51, twee hersteld en twee verloren. Geen verliesuitval. Maximaal 0,80% gepland, tot stop na instap maximaal 0,84%. Jaarproeven high +19,05/+42,83/+93,89/+25,19% en x3 +7,37/+32,01/+82,31/+3,23%. Vooral 2023 blijkt tijdgevoelig. Gebruik de gezamenlijke klok als strengere vergelijking naast dedup. Controleer vervolgens een gezamenlijke halfuurklok die intern alle beschikbare goudkwartieren voor stopuitvoering bewaart. Geen onafhankelijke data, nieuwe funded bevestiging of demo.

## Ronde 111 — Goudkwartieren behouden onder de gezamenlijke klok (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine > "fijn111-$cost.jsonl"; done`, `node test111.cjs` en `python3 -B controle111.py`. Tot de overgang op 23 januari 2024 om 06:30 per halfuur beslissen, inclusief de gezamenlijke schaduw. Goudorders, stop en koersdoel blijven per beschikbaar kwartier met eigen spread verwerkt. Alle vijf losse goudkwartieren behouden. Een tijdstip zonder goudprijs maakt geen goudtransactie. De BTC-balk heeft geen bekende beweging binnen het halfuur. Voor de verliescontrole mag de ongunstigste BTC-stand daarom samenvallen met elk goudkwartier. Ondersteund voor de bestaande lange BTC-trend zonder koersdoel. Synthetische tests voor beide kwartieren, volgorde en ontbrekende balken geslaagd. Test89, test97, uren109 en gelijk110 ook geslaagd.

Dezelfde uitkomstcategorie voor iedere start als align110. High 117/244 (23/25/47/22), tijd 86 en 41. X3 95/244 (13/23/41/18), tijd 98 en 51. Geen verliesuitval, maximaal 0,80% gepland en 0,84% na uitvoering tot stop. Jaarproeven high +19,05/+42,83/+93,89/+25,19%, x3 +7,31/+32,01/+82,31/+3,23%. Geen overlap meer in de BTC-balken. Tegenover dedup110 met gemengde tijdstippen blijven de verschillen bestaan. Gebruik fine als referentie voor volgend onderzoek. Nog steeds geen tickvolgorde of onafhankelijke koersen. Geen nieuwe funded proef of demo.

## Ronde 112 — Extra trendpositie na beschermde winst (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine extend > "extra112-$cost.jsonl"; done`, `node test112.cjs`, `node test111.cjs` en `python3 -B controle112.py`. Alleen fase 1. Na vier gewone goudtrendposities of drie BTC-posities één extra koopstop per markt boven alle instapprijzen met één ATR48 afstand en ten minste de uurpiek. Stop op drie ATR. Gewicht 0,40% vóór de gemeenschappelijke risicorem. Gewone orders eerst plannen. Weiger als de begrote stopwaarde inclusief reserveringen dan onder de beginstand komt. Sprongen kunnen hiervan afwijken. Tests voor voorrang, dekking, positielimiet, fase en tijdstippen geslaagd.

High 113/244 (21/25/46/21), tijd 86 en 45. Tegenover fijn111 vier successen kwijt door de tijd in fase 2, geen gewonnen. X3 91/244 (9/22/42/18), tijd 98 en 55, vijf kwijt en één gewonnen. Geen verliesuitval of risico na instap boven 0,90%. Extra posities los gemiddeld positief bij high in beide markten per jaar, inclusief herhaling van dezelfde trend bij overlappende starts. Het totale resultaat verslechtert bij beide kostenprofielen. Verwerpen. De jaarproeven in het bestand gebruiken de gewone doorlopende modus zonder fases en testen deze uitbreiding dus niet. Geen demo of nieuwe koersen. Houd fijn111 aan als vergelijkingsbasis.

## Ronde 113 — Herstel van de sluitkoers uit fase 1 (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine restart > "door113-$cost.jsonl"; done`, `node test113.cjs` en `python3 -B controle113.py`. Tests 111 en 112 ook geslaagd. Start fase 2 opnieuw met 100 zonder posities. Alleen van een netto winstgevende trendgroep die op het definitieve afrekentijdstip van fase 1 is gesloten de uitvoeringsprijs onthouden. Na een uurslot eronder mag de eerste koopstop in die markt gedurende de eerste twee kalenderdagen naar de hoogste van die prijs en de uurpiek, als dat lager is dan de gewone instap. Gelijke stopafstand, risico en vervolg. Geen extra positie.

High 119/244 (23/25/49/22), tijd 86 en 39. In 67 van de 158 tweede fases een gewijzigde instap uitgevoerd. Nul eerdere successen kwijt, twee gewonnen. Beide successen door BTC met exact dezelfde faseovergang op 11 juli 2025 en einddag op 28 juli. Het gaat om starts 26 juni en 2 juli. X3 95/244 (13/23/41/18), tijd 98 en 51. Bij 62 van de 146 tweede fases eerder ingestapt zonder verandering in de uitkomstcategorie. Geen verliesuitval, maximaal 0,80% gepland en 0,84% na uitvoering tot stop. Fase 1 en de jaarproeven zonder overgang identiek aan fijn111. Eerste aanwijzing berust op één gedeelde periode. Nog geen reden de referentie te vervangen. Controleer verschoven starts en unieke overgangsdatums. Geen demo of onafhankelijke koersen.

## Ronde 114 — Andere startdagen en gedeelde faseovergangen (concept)

In concept-78 met `for mode in normal restart; do for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine "$mode" shift > "${mode}114-$cost.jsonl"; done; done` en `python3 -B controle114.py`. Rooster uit ronde 105. Alle 244 starts verschoven, laatste per jaar één dag eerder, overige twee dagen later. Vaste prijzen en regels. Controle op fase 1, uitkomsten zonder aangepaste instap, geplande en uitgevoerde risico's en gedeelde fase 2 startdatums.

High referentie 119/244 (27/24/47/21), doorstart 121/244 (27/24/49/21). Tijd 87 en 36 bij doorstart. X3 beide 100/244 (14/23/44/19), tijd 99 en 45. Geen verliesuitval, maximaal 0,80% gepland en 0,841% na instap tot stop. Dezelfde twee winsten zijn opnieuw uitsluitend gekoppeld aan fase 1 afgesloten op 11 juli 2025 en fase 2 begonnen op 12 juli. Het gewone en verschoven rooster delen bij high 52 verschillende startdagen van fase 2, waarvan 20 met aangepaste instap. Geen onafhankelijke bevestiging. Doorstart apart houden, fijn111 blijft referentie.

Fase 1 high gewoon 37/36/54/31 gehaald. Van 158 blijven er 157 over met vier of meer kalenderdagen voor fase 2. Bij verschuiving hoogstens 155. Zelfs een perfecte fase 2 kan zo geen 208 halen. Prioriteit na controle van accountbehoud is fase 1, vooral de periode zonder doorzettende opwaartse trend.

## Ronde 115 — Behoud na slagen met de gecorrigeerde klok (concept)

In concept-78 met `for cost in high x3; do node behoud107.cjs "$cost" 3.5 gaps fijn111 fine > "behoud115-$cost.jsonl"; done` en `python3 -B controle115.py`. Vervolg vanaf de dag na slagen uit fijn111 volgens ronde 107. Gecorrigeerde data en klok voor de hele periode, gelijke aanvangsdagen samengevoegd. Vaste risicoreductie na slagen, maximaal 0,40% gepland, tot stop na instap maximaal 0,417%. Winst opnemen pas na minimaal veertien dagen zonder open posities op het opnamemoment. Controle op unieke starts, overlap, volledige maanden en betaling. Na kosten inclusief open posities en opnames, vóór winstdeling, steeds in procenten van de beginrekening.

High van 117 geslaagden één te laat voor 90 dagen en 34 te laat voor 365 dagen. Geen verliesuitval onder alle drie de opnameregels bij 40 unieke starts van 90 en 31 van 365 dagen. Maximaal 9 en 2 vensters zonder overlap. Na 90 dagen bij opname zonder buffer 11 van 40 negatief en 34 met een opname. Met 2% buffer 14 negatief en 30 met opname. Na 365 dagen alle 31 positief bij beide opnameregels. X3 van 95 geslaagden één en 29 te laat. Geen verliesuitval bij 34 en 26 unieke starts, maximaal 8 en 3 zonder overlap. Met buffer één van 26 negatief na 365 dagen.

Per volledige kalendermaand eerst het gemiddelde van de lopende jaarproeven. Over 42 maanden high zonder buffer mediaan +0,150%, 20 negatief en 9 vanaf 5% (21,4%). Met buffer +0,151%, 20 negatief en 10 vanaf 5% (23,8%). Zonder opnames +0,552%, 19 negatief en 12 vanaf 5%. X3 zonder buffer −0,116%, 22 negatief en 6 vanaf 5%. Met buffer −0,020%, 21 negatief en 9 vanaf 5%. Geselecteerd na slagen, met sterk gedeelde prijzen. Geen betrouwbare kans op behoud of stabiele maandwinst, geen demobevestiging. Vervolg fase 1 op basis van fijn111. Onderzoek een aanpak voor zijwaartse markten zonder de bestaande trendposities uit te breiden. Gebruik marktcondities die vóór de order bekend zijn.

## Ronde 116 — Trendinstap overslaan bij zijwaarts goud (concept)

In concept-78 met `for mode in keep skip; do for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine "$mode" > "${mode}116-$cost.jsonl"; done; done`, `node test116.cjs`, `node test111.cjs` en `python3 -B controle116.py`. Alle starts bij keep gelijk aan fijn111 voor beide profielen. Jaarproef annualPhase gebruikt expliciet doel 10 met doorhandelen na het doel, inclusief pauze. Het oude veld rendement blijft de aparte gewone jaarproef. Netto rekeningwaarde inclusief open posities, laatste jaar tot en met 18 december. Goud en BTC blijven samen.

Veronderstelling dat uitbraken vaker mislukken bij een schommelende prijs. Laatste 48 afgesloten gouduren met alle kwartieren en alleen de vaste dagpauze toegestaan. Laatste versus eerste slot maximaal 15% van de som van absolute slotveranderingen en minstens vier wisselingen rond het gemiddelde slot. Dit treft 1038/1334/1526/1354 uren. In fase 1 de eerste T-order in deze uren overslaan, bestaande trends en ochtendsignaal ongemoeid. Geen toekomstige prijzen in de bepaling. Tests van gaten, tijdsvolgorde en fase geslaagd.

High 117/244 (25/25/47/20), vijf gewonnen en vijf verloren. Fase 1 gehaald 153 tegenover 158, tijd verstreken in 91 en 36. X3 94 (13/23/41/17) tegenover 95, tijd 97 en 53. Geen verliesuitval, maximaal 0,80% gepland en 0,87% tot stop na instap. Jaarproef fase 1 high +55,90/+58,59/+99,36/+7,50% tegenover keep +49,01/+47,77/+99,42/+23,48%. X3 +36,89/+38,15/+80,95/+6,28% tegenover +7,60/+41,93/+82,55/+2,73%. Verwerpen. Geen verbetering voor beide fases en 2026 zwakker bij high. Bestaande overlappende starts, geen nieuwe marktdata of demo.

## Ronde 117 — Dichterbij gelegen winstdoel bij zijwaarts goud (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine cap2 > "doel117-$cost.jsonl"; done`, `node test117.cjs`, `node test116.cjs` en `python3 -B controle116.py doel117`. Zelfde zijwaartse uren als 116, zonder trendfilter. Alleen bij een ochtendsignaal A in fase 1 het doel beperken tot tweemaal de stopafstand vanaf het signaalslot. Behoud dichterbij gelegen doelen. Uitvoering en kosten kunnen de werkelijke verhouding veranderen. Beide handelsrichtingen getest. In de jaarproeven 30/51/54/48 gewijzigde ordervoorstellen.

High 110/244 (18/24/47/21), twee gewonnen en negen verloren tegenover keep116. Fase 1 gehaald 148, tijd verstreken 96 en 38. X3 93/244 (11/22/43/17), twee gewonnen en vier verloren, tijd 107 en 44. Geen verliesuitval, maximaal 0,80% gepland en 0,847% tot stop na instap. Jaarproef fase 1 high +45,63/+38,35/+105,08/+9,92% en x3 −1,62/+32,28/+87,95/−5,67%. Kortere winstdoelen hier verwerpen. Geen nieuwe prijzen, onafhankelijke toets of demo.

## Ronde 118 — Draai vanuit het buitenste kwart naar het gemiddelde (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine middle > "midden118-$cost.jsonl"; done`, `node test118.cjs` en `python3 -B controle118.py`. Test89, test97, uren109, gelijk110, test111, test116 en test117 ook geslaagd. In de zijwaartse uren van 116 bij een stijgende goudbalk met slot in het onderste kwart een koopstop op de uurpiek. Spiegelbeeld bovenin. Alleen bij een vlakke goudpositie met uitsluitend een gewone T-order. Vervang die order één uur. Doel gemiddeld uurslot over 48 handelsuren, stop 10% van de breedte buiten het bereik. Vanaf de trigger minstens evenveel afstand naar doel als stop. Maximaal 0,40% gepland voor deze positie, zolang die open is geen andere goudorders. Fase 2 ongewijzigd.

High 118/244 (24/25/47/22). Nieuw succes 13 december 2023, geen kwijt. Fase 1 gehaald 156 tegenover 158, tijd 88 en 38. X3 96 (14/23/41/18), alleen 25 december 2023 gewonnen, tijd 98 en 50. Geen verliesuitval, maximaal 0,80% gepland en 0,836% na instap tot stop. Bij high 303 uitgevoerde M-orders maar slechts 38 unieke kooptijdstippen en 4 verkooptijdstippen. Gemiddelde netto bijdrage na middeling per tijdstip respectievelijk +0,105 en −0,014 procentpunt. Bij x3 39 en 5 tijdstippen, +0,089 en −0,039. Jaarproef fase 1 high +57,10/+49,89/+102,47/+2,71%, x3 +35,54/+48,18/+82,74/+2,47%. De sterke achteruitgang van 2026 bij high en kleine aantallen zijn belangrijker dan één extra succes. Voer de verschoven controle uit. Geen onafhankelijke gegevens of demo.

## Ronde 119 — Verschoven controle van de draai naar het gemiddelde (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine middle shift > "schuif119-$cost.jsonl"; done`, `python3 -B controle118.py normal114 schuif119` en `python3 -B controle119.py`. Alle 244 starts volgens het vaste alternatieve rooster van 114. Controle van datums, risico en hergebruikte koersbewegingen. De jaarlijkse doorlopende proef is gelijk aan 118.

High 119/244 (27/24/47/21) bij beide. Dezelfde starts slagen, bij twee mislukkingen nu al in fase 1 tijd tekort. Tijd 89 en 36 tegenover 87 en 38. X3 100/244 (15/23/43/19), twee gewonnen en twee verloren, tijd 100 en 44. Geen verliesuitval, maximaal 0,80% gepland en 0,841% tot stop na instap. High 42 van 47 verschillende instaptijdstippen van M ook al op het gewone rooster. X3 44 van 49. Het extra succes bij beide kostenprofielen in 118 betrof telkens instappen op 11 en 24 januari 2024 en één kalenderdag eerder door fase 1. Geen onafhankelijk bewijs. Afwijzen als vervanger voor fijn111. De drie ingrepen van 116–118 verbeteren fase 1 bij high niet. Voor een volgende proef eerst het grote verschil in 2026 tussen keep en middle per ordertype en periode uitsplitsen, inclusief misgelopen trend- en ochtendorders. Geen extra prijzen of demobevestiging.

## Ronde 120 — Verschil per markt en instapmaand bij doorlopende fase 1 (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine analyse > "factor120-$cost.jsonl"; done` en `python3 -B controle120.py`. Herhaal keep116 en midden118 met doorlopende fase 1. Koppel op soort, uitvoeringstijdstip en richting. Commissie, financiering en eindwaardering inbegrepen. In alle zestien jaarproeven sluiten totaalsom en aantal gewijzigde ordervoorstellen aan op de opgeslagen proeven. Maand is die van instap, het gerapporteerde resultaat volgt de hele looptijd van de positie. Geen kalendermaandrendement.

In 2026 high daalt de totale jaarproef 20,76 procentpunt. Bijdrage van de nieuwe goudorders M zelf +1,033, verandering goudtrend T −1,094, ochtend A −1,446 en BTC B −19,254. Alle 146 BTC-instaptijdstippen gekoppeld. Vooral de 13 instappen van augustus verschillen sterk, samen +26,189 bij keep en +6,579 bij middle. Zes ontbrekende A-instappen en negen ontbrekende T-instappen hadden bij keep samen juist een negatief resultaat. Bij x3 verandert BTC in 2026 slechts −0,490 punt. Er is gevoeligheid voor het gezamenlijke rekeningverloop. Nog niet vastgesteld welk deel komt door orderomvang of stopbeheer. Geen bewijs voor het uitschakelen van een markt, geen zelfstandige nieuwe challenge of demo. Behoud fijn111. Volgende stap is orderomvang en uitstap afzonderlijk verklaren bij alle gedeelde BTC-instappen, zonder specifieke kalendermaanden als filter te kiezen.

## Ronde 121 — Positiegrootte en uitstap per gekoppelde instap (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine analyse split > "deel121-$cost.jsonl"; done`, `node splits121.cjs`, `python3 -B controle121.py`. Test89, test97 en test111 ook geslaagd. Herhaling van alle 16 doorlopende fase 1-proeven van ronde 120. Koppel unieke instappen op tijdstip, soort en richting. Omvangsbijdrage is verschil in eenheden maal gemiddeld nettoresultaat per eenheid. Voor instap, uitstap en kosten per eenheid het verschil maal gemiddeld aantal eenheden. Dit verdeelt de wisselwerking symmetrisch. Nieuwe en verdwenen posities apart. Som gecontroleerd tegen 120 per maand en soort. Stopbron is de laatste aanscherping bij de uitstap. Geen onafhankelijk causaal bewijs.

High 2026 alle 146 BTC-instappen gepaard. Bij 70 verschilt de omvang, bij 39 de saldotrede en bij 7 de uitstapprijs. Alle zeven hadden in minstens één van beide proeven de gezamenlijke stopbegrenzing als laatste aanscherping. Verschil −19,2545 procentpunt, waarvan omvang −17,2814, instap 0, uitstap −1,8224, kosten per eenheid −0,1506. Goud −1,5075 met omvang −3,0829, instap +0,1544, uitstap −0,9390, kosten −0,1072 en ongepaard +2,4672. X3 2026 BTC slechts −0,4903. In 2024 high goud juist −5,8859 door de uitstap en +3,4731 door omvang. Vermijd conclusies uit één marktjaar. Test eerst een geleidelijke saldorem en daarna de verdeling van de gezamenlijke stopruimte tegen fijn111 zonder de nieuwe M-orders. Geen challenge- of demobevestiging.

## Ronde 122 — Geleidelijk afbouwen van het risico onder het beginsaldo (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine smooth > "rem122-$cost.jsonl"; done`, `node rem122.cjs` en `python3 -B controle122.py rem122`. Alleen in fase 1 de vaste saldotreden voor beide markten door rechte lijnen vervangen. Saldo 94/96/98/99,5/100 geeft factor 0,10/0,25/0,40/0,70/1. Daarbuiten constant. Bij gelijk saldo nooit hoger dan voorheen. Overige risicofactoren, stopregels, fase 2 en signalen gelijk aan keep116. Geen M-orders. Controle over alle starts op gelijke uitkomst van fase 2 bij dezelfde overgangsdag.

High 113/244 (21/25/46/21), één gewonnen en vijf verloren. Fase 1 gehaald 155, tijd verstreken 89 en 42. X3 93/244 (12/23/40/18), zes gewonnen en acht verloren, tijd 105 en 46. Geen verliesuitval, maximaal 0,80% gepland en 0,827% na instap tot stop. Grootste daling vanaf beginsaldo high 6,96% tegenover 7,57%. X3 7,02% tegenover 7,65%, maar grootste dagverlies x3 3,95% tegenover 3,64%. Jaarproef fase 1 high +23,11/+48,14/+90,23/+11,93%, x3 +4,53/+37,52/+70,39/+2,78%. Uitval was al nul. De kleinere daling gaat samen met minder geslaagde starts. Afwijzen als vervanger. Geen nieuwe prijzen, funded toets of demo.

## Ronde 123 — Stopruimte per markt met herverdeling van het restant (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine equal > "ruimte123-$cost.jsonl"; done`, `node ruimte123.cjs` en `python3 -B controle122.py ruimte123`. Tests 89, 97 en 111 ook geslaagd. Alleen fase 1. Bij overschrijding van de oorspronkelijke gezamenlijke grens van 3,5% van de laagste van beginwaarde en actuele rekeningwaarde krijgt iedere markt eerst de helft. Restant mag naar de andere markt. Binnen de markt evenredig aanscherpen zonder een bestaande stop te verruimen. Saldotreden en reservering gelijk aan keep116.

High fase 1 162 tegenover 158. Beide fases 118/244 (25/25/46/22), drie gewonnen en twee verloren. Tijd 82 en 44. X3 fase 1 148 tegenover 146. Beide 95/244 (12/23/42/18), drie gewonnen en drie verloren. Tijd 96 en 53. Geen verliesuitval, maximaal 0,80% gepland en 0,84% na instap tot stop. Grootste daling vanaf beginsaldo ongewijzigd. Grootste dagverlies high 3,74% tegenover 4,00%, x3 3,65% tegenover 3,64%. Jaarproef fase 1 high +53,06/+39,96/+109,05/+4,12%, x3 +41,51/+32,86/+94,77/+3,76%. Meer starts door de eerste fase maar weinig winst na beide. Jaarproef 2026 high fors zwakker. Herhaal op verschoven datums. Geen demo of onafhankelijke koersen.

## Ronde 124 — Verschoven controle van de stopruimte per markt (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine equal shift > "shiftruimte123-$cost.jsonl"; done` en `python3 -B overlap124.py ruimte123`. Vergelijk met normal114. Controleer per rooster ook vanaf de eerste start telkens de eerste beschikbare start minstens 90 kalenderdagen verder. Vijftien vensters zonder overlap per rooster. Roosters delen wel dezelfde geschiedenis.

High 161 tegenover 157 door fase 1. Beide fases 119/244 (27/24/47/21) bij beide, één succes erbij en één eraf. Tijd 83 en 42. X3 145 door fase 1 bij beide. Beide fases 97/244 (11/23/44/19) tegenover 100, één gewonnen en vier verloren. Tijd 99 en 48. Geen verliesuitval, maximaal 0,80% gepland en 0,841% na instap tot stop. Jaarproeven gelijk aan ronde 123. Bij beide profielen op beide deelroosters zonder overlap telkens 7/15 voor beide varianten. Gelijke stopruimte helpt de eerste fase bij high op beide roosters, maar geeft geen overtuigend voordeel op het einddoel. Niet overnemen. Geen onafhankelijke data of demo.

## Ronde 125 — Positiegrootte op basis van geboekt resultaat per markt (concept)

In concept-78 met `for cost in high x3; do node stil103.cjs "$cost" 3.5 gaps pause fine local > "deel125-$cost.jsonl"; done`, `node deel125.cjs` en `python3 -B controle122.py deel125`. Tests 89, 111 en 112 ook geslaagd. Voor de saldotreden in fase 1 per markt alle al geboekte resultaten inclusief commissies en financiering bij elkaar optellen vanaf de start. Controle bij iedere planning op aansluiting bij het werkelijke simulatiesaldo. Bij een gezamenlijk saldo onder 96 de laagste factor van de rekening en eigen markt gebruiken. Gezamenlijke schaduw van 60 dagen, dag- en totaalgrenzen, stopverdeling en fase 2 van keep116 behouden. Ronde 82 wijzigde de schaduw. Hier wijzigt uitsluitend de saldotrede van de huidige poging.

High 162 door fase 1 tegenover 158, beide fases 111/244 (22/25/44/20) tegenover 117. Vijf gewonnen en elf verloren. Tijd 82 en 51. Van de elf verloren successen eindigen tien alsnog in fase 2. X3 146 door fase 1, beide fases 92/244 (13/22/38/19) tegenover 95. Vijf gewonnen en acht verloren. Tijd 98 en 54. Geen verliesuitval, maximaal 0,80% gepland en 0,847% na uitvoering tot stop. Grootste daling vanaf beginsaldo 7,70% high en 7,87% x3. Jaarproef fase 1 high +35,71/+48,83/+100,99/+22,34%, x3 +29,59/+41,13/+86,13/+9,35%. Geen verbetering voor het einddoel. Verwerpen. Fijn111 blijft vergelijkingsbasis, geen wijzigingen aan de EA, geen onafhankelijke data of demo. Onderzoek vervolgens hoeveel van het verschil in fase 2 komt door later starten versus missen van specifieke trends, met dezelfde einddatum per start en zonder achteraf een instapdag te selecteren.

## Ronde 126 — Beschikbare tijd bij een andere startdag van fase 2 (concept)

In concept-78 met `python3 -B overgang126.py`. Diagnose van alle gewijzigde succesuitkomsten in ronden 122–125, beide kostenprofielen. Per gekoppelde poging is de einddatum gelijk. Classificeer de mislukte variant op eerdere of latere start van fase 2 en controleer bij een latere start of de werkelijke duur van de geslaagde tweede fase nog binnen de 90 dagen zou passen. Geen keuze van handelsdag achteraf, geen simulatie van een verschoven rendement.

Van elf verloren successen in 125 high strandt één in fase 1 en beginnen tien later aan fase 2. Bij zeven van die tien past de eerdere duur nog binnen de termijn, bij drie niet. Bij 122 high beginnen alle vijf verloren successen later aan fase 2, viermaal past de duur nog. Bij 123 high beide later, eenmaal past de duur nog. Op verschoven datums bij 124 high eenmaal later en duur past nog. Bij x3 125 is er ook een verloren succes ondanks eerder starten. Het aantal resterende dagen alleen verklaart de verschillen onvoldoende. Geen bewijs voor een specifieke gemiste trend of de beste startdag. Volgende proef kan de invloed van de eerste handelsdagen van fase 2 meten met vaste startregels en gelijkblijvende deadline. Geen nieuwe koersdata, EA of demo.

## Ronde 127 — Eerste vier instapdagen van fase 2 bij gelijke tijd (concept)

In concept-78 met `for cost in high x3; do node begin127.cjs "$cost" 3.5 gaps base fine > "begin127-$cost.jsonl"; done` en `python3 -B controle127.py`. Neem de vaste startdatums en einddagen van fase 1 uit fijn111. Herbereken uitsluitend fase 2, op de volgende dag vanaf 100 met dezelfde totale termijn van 90 dagen. De uitkomstcategorie en einddag bij slagen kloppen voor alle 244 starts per profiel. Fase 2 high hoogste geplande risico 0,64%, tot stop bij instap 0,668%. X3 0,64% en 0,655%. Controle van koerstellingen, klok, vier instapdagen, afgesloten saldo en aansluiting van kosten plus open en gesloten resultaat op de gemeten rekeningwaarde.

Per instapdag de laatste waarneming op die dag vóór beëindiging. Een instapdag is een kalenderdag met minstens één nieuwe positie. Groepeer op precies evenveel kalenderdagen resterend, behoud groepen met beide uitkomsten en weeg iedere groep gelijk. High 78 starts in 24 groepen. Eind tweede instapdag geslaagd gemiddeld +1,355% en mislukt −0,812%. Verschil bij goud ochtend A +1,137 punt, goudtrend T +0,688 en BTC B +0,343. Vierde dag totaal +1,822% versus −1,387% met grootste verschil bij T. X3 66 starts in 19 groepen, tweede dag +0,202% en −0,601%, vierde +0,729% en −1,116%. Ook daar is A op dag twee en T op dag vier het grootste verschil.

Gevoeligheid bij precies 30 beschikbare dagen. Neem alleen starts met minimaal die resterende tijd, tel identieke begindagen van fase 2 eenmaal en meet succes binnen 30 dagen. High 45 van 67, van deze 45 stonden 27 op de eerste instapdag en 25 op de tweede nog negatief. X3 38 van 59, daarvan 21 en 20 negatief. Onderlinge overlap blijft bestaan. Dit is een beschrijving achteraf. Een verliesstart is geen zelfstandig afwijssignaal. Toets een specifieke reactie op een al afgesloten verlies bij A en afzonderlijk een voorwaarde voor bijkopen bij T, beide alleen tijdens de eerste vier instapdagen. Geen demo of nieuwe data.

## Ronde 128 — Ochtendrisico en bijkopen in de eerste vier instapdagen (concept)

In concept-78 met `for cost in high x3; do node begin127.cjs "$cost" 3.5 gaps morning,trend fine > "start128-$cost.jsonl"; done`, `node start128.cjs` en `python3 -B controle128.py`. Test89 en test111 ook geslaagd. Twee afzonderlijke regels, elk vanaf de oorspronkelijke fase 2-start tot en met de vierde kalenderdag met een nieuwe positie in één van beide markten. Bepaal bij het uurslot voor het komende orderuur of de vierde instapdag al voorbij is. Test van daggrenzen, stille dagen, nog open posities, korte positie, kosten en stopprijs. Controle op ongewijzigde starts, fase 1 en einddatum.

Morning halveert het risico van de volgende A-order als de laatst afgesloten A netto verloor. High 116/244 (23/24/47/22), twee gewonnen en drie verloren. Tijd 86 en 42. X3 94 (13/23/40/18), één verloren. Tijd 98 en 52. Niet overnemen. Trend stelt bijkopen T uit zolang de oudste open T een stop onder de instapprijs heeft. Dit garandeert geen kostendekking. High 117 (24/24/47/22), één gewonnen en één verloren, tijd 86 en 41. X3 99 (16/23/41/19), vier gewonnen en geen verloren, tijd 98 en 47. De vier delen twee startdagen van fase 2, 18 maart 2023 en 22 augustus 2026. Grootste dagverlies fase 2 trend high van 3,34% naar 2,84% en x3 van 3,26% naar 3,58%. Geen verliesuitval, fase 2 maximaal 0,64% gepland en 0,678% na uitvoering tot stop. Fase 1 en jaarproeven buiten de challenge ongewijzigd. Controleer verschoven starts. Geen nieuwe prijzen of demo.

## Ronde 129 — Gevoeligheid van de eerste instapdagen voor verschoven starts (concept)

In concept-78 met `for cost in high x3; do node begin127.cjs "$cost" 3.5 gaps base,morning,trend fine shift | awk -v cost="$cost" 'NR<=4{print > ("basis129-"cost".jsonl"); next} {print > ("schuif129-"cost".jsonl")} END{if(NR!=12)exit 1}'; done` en `python3 -B overlap129.py`. Alle starts verschoven volgens ronde 114. Controle van de fase 2-begindag, gelijke deadline en de ongewijzigde referentie. Na hervatting in een nieuwe werkomgeving de nog niet gepubliceerde proef opnieuw gedraaid met dezelfde uitslagen.

High basis 119/244, morning 120 (26/24/48/22), trend 120 (28/24/47/21). Bij trend tijd 87 en 37. X3 basis 100, morning 99 (14/23/43/19), trend 106 (19/23/44/20) met tijd 99 en 39. Geen verliesuitval, fase 2 hoogstens 0,64% gepland en 0,690% tot stop na instap. De zes gewonnen starts bij x3 trend delen drie overgangsdagen. Twee daarvan leverden al winst op het gewone rooster. De vijftien vensters zonder overlap per rooster geven bij high op beide roosters 7 basis en 8 voor beide varianten. X3 telkens 7 bij alle drie. De roosters overlappen onderling. De oorspronkelijke high blijft met trend op 117. Geen overtuigende winst voor de hoofdtoets. Fijn111 behouden. Geen demo of nieuwe prijzen.

## Ronde 130 — Bijdrage van orders voor de latere faseovergang (concept)

In concept-78 met `for cost in high x3; do node gemist130.cjs "$cost" 3.5 gaps compare fine > "gemist130-$cost.jsonl"; done` en `python3 -B controle130.py`. Alle paren met twee verschillende fase 2-startdagen uit fijn111 en deel125 bij dezelfde einddatum opnieuw gedraaid. Controle op slagen, kalenderdag, saldo en aansluiting per signaal. atCut meet de eerdere rekeningwaarde vlak voor de latere start. before groepeert op instap vóór die start en volgt de positie tot werkelijke simulatie-uitstap of einde. Die bijdrage kan dus nog veranderen na de latere start.

High 66 paren waarvan 43 verschillende datumparen. 44 beide geslaagd, 8 beide tijd tekort, 12 alleen de vroegere en 2 alleen de latere geslaagd. Bij de tien uit ronde 126 waar de referentie eerder begon en als enige slaagde gaat het om acht verschillende paren. Mediaan drie dagen verschil. Alle tien stonden al positief, vijf op of boven de doelwaarde inclusief open winst. Eerdere orders netto gemiddeld A −0,071, T +3,361 en B +1,186 procentpunt. Bij x3 56 paren, 33 beide geslaagd, 11 beide tekort, 10 alleen de vroegere en 2 alleen de latere geslaagd. Bij de zes eerdere referentiewinsten T gemiddeld +3,314 punt. Selectie achteraf op veranderde uitkomst en overlap. Geen bewijs voor versnelde goedkeuring of kiezen van startdag. Toets een actuele goudtrend na korte terugval in fase 2 met alleen reeds gesloten uren.

## Ronde 131 — Aansluiten na terugval in een lopende goudtrend (concept)

In concept-78 met `for cost in high x3; do node begin127.cjs "$cost" 3.5 gaps catchup fine > "herstel131-$cost.jsonl"; node begin127.cjs "$cost" 3.5 gaps catchup fine shift > "schuif131-$cost.jsonl"; done`, `node herstel131.cjs`, `node start128.cjs`, `node test111.cjs` en `python3 -B controle131.py`. Alleen vóór de eerste goudtrendpositie tijdens de eerste vier instapdagen van fase 2. Minstens een slot in de eerste 18 van de laatste 24 handelsuren boven de hoogste prijs van de voorafgaande 48 uren. De laatste zes uur komen niet meer tot die uitbraakpiek maar het laatste slot ligt boven het oude bereik. Verlaag de gewone koopstop naar de piek van die zes uren met behoud van stopafstand. Volledige kwartieren en tijdsvolgorde gecontroleerd, vaste dagpauze toegestaan en een weekendgat alleen buiten het recente venster.

High 117/244 (23/25/47/22), tijd 86 en 41. Verschoven 119 (27/24/47/21). Alle succesuitkomsten gelijk aan de respectieve basis. Wel 42 en 45 gewijzigde instappen op 15 en 19 verschillende tijdstippen. X3 gewoon 95 (13/23/41/18), verschoven 101 (15/23/44/19) met één extra succes bij de overgang van 26 oktober 2023 die ook in 129 hielp. Geen verliesuitval, fase 2 maximaal 0,64% gepland en 0,678% bij instap tot stop. Niet overnemen. In de eerste drie instapdagen van de gewone basis was bij minstens één dagslot al 5% winst zichtbaar bij 1 van 41 high en 2 van 51 x3 tijdoverschrijdingen in fase 2. Controleer ook de tussenliggende rekeningwaardes en test bescherming vóór dag vier.
