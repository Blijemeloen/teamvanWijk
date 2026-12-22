# Team van Wijk — vervolg vanaf ronde 33

[Hoofdlog en doelen](Team-van-Wijk-onderzoek.md). Alle cijfers hieronder per startjaar 2023 / 2024 / 2025 / 2026 in die volgorde. Zelfde vaste regel voor alle starts. Ronde 32 blijft de referentie, XAU en BTC, vast budget, cap 3, ef60 eg0,5, vier instapdagen per fase en samen 90 kalenderdagen. Gepland stoprisico maximaal 0,90% per positie exclusief kosten en koerssprongen. Geen aanpassing van 1.0–1.2. Geen broker, demo of liveorders.

## Ronde 33 — Waar komt fase 1 vast te zitten?

- Reproduceer met `bash o2/p52.sh`, lege retest. Zie o2/p52-resultaat.txt. De vier aantallen onder peaks verdelen de verlopen eerste fases naar de hoogste rekeningwaarde bij een uitvoeringsslot. De grenzen zijn minder dan +5%, +5 tot onder +8%, +8 tot onder +10%, en minstens +10%. De hoogste waarde binnen de balk is onbekend.
- High geeft bij 103 verlopen eerste fases respectievelijk 71, 20, 12 en 0. In 2026 bleven 28 van de 32 onder +5%. Alleen het laatste stuk van de winst eerder vastzetten zou veel starts dus ongemoeid laten. De jaarproef is een aparte simulatie met nieuw saldo per januari, zonder winstdoel, t/m 18 december voor 2026.

## Ronde 34 — Terugkeer naar een doorbroken niveau

- Zelfde commando. Na een H1-slot buiten het bereik van 24 vorige balken geldt de laatste uitbraak maximaal zes aaneengesloten volgende uren. Eerste aanraking van het niveau moet erbuiten sluiten met de juiste kaarsrichting. Bevestiging via stoporder voorbij de hertestbalk in het volgende handelsuur. Stopafstand balkbereik + 0,25 ATR48, doel 2R, gewicht 0,5. Hoogstens één RT-positie tegelijk. Gelijk in beide fases en schaduw. Ook tegengestelde goudposities zijn mogelijk in de motor.
- Synthetische tests op afkappen, richting, onderbreking en terugval geslaagd. High basis 18/24/39/20, kopen 16/24/42/20, verkopen 21/24/38/20, beide 19/24/37/20. De verkoopvariant gaat door naar de uitvoeringscontrole vanwege het hoogste minimum in deze proef. Selectie op bekende en overlappende starts.

## Ronde 35 — M5 tegenover M15

- `node o2/p53.cjs` vergelijkt de bestaande XAUUSD+ M5 met XAUUSD M15 op servertijd. Zie o2/p53-resultaat.txt. Van 93.792 kwartieren ontbreken bij 11/5/3/8 één of meer deelbalken. Bij alle 93.765 volledige kwartieren stemmen OHLC en de laagste van de drie gerapporteerde spreads overeen met M15. Geen losse M5 buiten de kwartieren. Uren die in beide ontbreken blijven onzichtbaar. Geen bewijs voor identieke contractspecificaties of werkelijke spreads op ordermoment.

## Ronde 36 — Alleen goud en gevoeligheid voor uitvoering

- `bash o2/p54.sh` met high. BTC helemaal weggelaten, ook uit de schaduw. Goudsignalen blijven op H1 en M15. Uitvoering, portefeuillecontrole en toets aan het winstdoel op M15 of M5. M15 basis 9/6/40/16 en verkoopvariant 8/10/42/16. M5 basis 11/14/43/16 en verkoopvariant 9/10/42/16. Alleen al de fijnere uitvoering verschuift 2024 bij de basis van 6 naar 14. Alle vier jaarproeven over 2023 negatief (−5,43%, −5,79%, −5,46%, −5,40%). Zie o2/p54-resultaat.txt. Geen tickvolgorde binnen de balk, geen onafhankelijke nieuwe koersen.
- Ook in de mix houdt de verbetering van ronde 34 bij zwaardere kosten geen stand. Bij x3 basis 14/24/39/20, kopen 10/24/39/20, verkopen 11/24/39/20, beide 7/24/37/20. Geen promotie.

## Ronde 37 — Regressie en telcontrole

- `node o2/p55.cjs` na ronde 33–36. Zie o2/p55-resultaat.txt in dezelfde volgorde als de scripts. De acht nulmetingen reproduceren ronde 32 inclusief jaarwaarden. Alle 48 jaarregels tellen op tot 61. De motor noemt het ook f1-tijd als fase 1 op de laatste dag slaagt en fase 2 geen dag over heeft. Deze starts staan apart in de controle en vallen buiten de piekgroepen. Geen van die gevallen in de nulmeting met high.
- Volgende stap is te bepalen welke instappen of stopaanpassingen de verschillen tussen M5 en M15 veroorzaken bij dezelfde starts, voordat nieuwe goudsignalen worden geselecteerd. Beide roosters zijn al voor onderzoek gebruikt.

## Ronde 38 — Gekoppelde starts en uitvoeringsmomenten

- `bash o2/p56.sh` met dezelfde 244 goudstarts als ronde 36. Zie o2/p56-resultaat.txt. In total en switches is de volgorde M15, M5, M5 met doeltoets alleen op kwartierslot, M5 met alleen de gezamenlijke stopaanpassing op kwartierslot, M5 met beide ingrepen. Een 1 bij een datum betekent geslaagd. De gewone stop en individuele koersdoelen blijven bij alle M5-proeven per vijf minuten werken. De gezamenlijke stopaanpassing geldt ook voor de schaduw. Als de afsluitende M5-balk ontbreekt, vervalt die kwartiercontrole.
- extra en lost tellen tegenover M15 de gewonnen en verloren starts op M5. tally beschrijft voor deze starts het eerste afwijkende gelogde evenement per kwartier (links M15, rechts M5). De registratie omvat instap, stop, koersdoel, gezamenlijke aanscherping en fasedoel. Verschil in omvang kan ook uit de schaduw komen. Het eerste zichtbare verschil bewijst geen oorzaak. De twee basisreeksen worden automatisch vergeleken met ronde 36.
- M15 9/6/40/16 en M5 11/14/43/16. Op M5 draaien 14 mislukkingen naar succes en één succes naar mislukking. Alleen het doel per kwartier geeft 10/14/43/16, alleen de gezamenlijke stop per kwartier 9/10/43/16, beide 9/10/42/16. In 2024 zijn vier van de acht extra geslaagde starts uit januari en vier uit september–november. Alleen die laatste vier verdwijnen bij de minder frequente gezamenlijke stopaanpassing.

## Ronde 39 — Minder winst teruggeven

- `bash o2/p57.sh`, zie o2/p57-resultaat.txt. Mix van ronde 32. Bij actuele rekeningwaarde boven of op de helft of driekwart van de benodigde fasewinst halveert de gezamenlijke stopruimte van 3 naar 1,5%. Eerder aangescherpte stops blijven staan. Geen aanpassing aan jaarproef of schaduw omdat daar geen haalbaar fasedoel geldt.
- Half high 11/25/40/20, x3 8/25/37/19. Driekwart high 12/24/39/20, x3 6/24/38/19. Beide slechter in 2023 dan de referentie 18 respectievelijk 14. Afgewezen.

## Ronde 40 — Schaduw op kwartierbasis

- `bash o2/p58.sh` (o2/p58-resultaat.txt). Vijf van de acht gewijzigde starts van 2024 tonen eerst een afwijkende omvang. Wissel alleen de schaduw voor de risicofactor naar M15 bij goud op M5. High 11/12/43/17. Bij gelijktijdige kwartiercontrole van fasedoel en gezamenlijke stop 9/10/42/16. De schaduw verklaart het verschil slechts gedeeltelijk. Overige verschillen kunnen onder meer ontstaan door spreads en door de volgorde binnen een kwartier. Geen reconstructie van ticks.

## Ronde 41 — Verdeling van de uursloten van de vorige handelsdag

- `bash o2/p59.sh`, o2/p59-resultaat.txt. Mix van ronde 32 plus goud met gewicht 0,5. Vorige handelsdag minimaal 18 uursloten, maximaal vier dagen geleden. Onder- en bovengrens zijn de kwantielen 20 en 80%. Terug naar binnen na een slot buiten de band, met mediaan als doel op minstens een halve stopafstand. Alternatief door bij een tweede verder gelegen slot buiten de band, doel twee stopafstanden. Stopafstand halve bandbreedte. Signaal vóór 21 uur servertijd, twee aaneengesloten uren, volgende opening, maximaal één signaal per dag en één V-positie. Synthetische tests voor richting, doel, te korte dag en afkapping geslaagd.
- Terug high 20/24/42/20 tegenover 18/24/39/20. X3 14/24/39/20, dezelfde jaaraantallen als de basis. Afzonderlijke jaarproeven high +30,72/+29,00/+73,52/+23,73%, x3 +16,69/+25,22/+61,53/+7,12%. Door high 15/23/41/20 en x3 6/21/35/18. Geen robuuste verbetering. Veel overlappende starts en hergebruikte koersen. Geen nieuwe tactiek voor inzet.

## Ronde 42 — Uitvoerbaarheid van de extra instap

- `node o2/p60.cjs`, o2/p60-resultaat.txt. Alle 535 mogelijke terugkeer- en 947 vervolgsignalen hebben een M15-balk op de verwachte opening. Bij beide kostenprofielen ligt de gemodelleerde openingsprijs tussen stop en doel. Dit zijn signaaltellingen vóór positiecontrole. Geen bewijs voor werkelijke fills, minimale brokerafstanden, tickvolgorde of demoprestaties.
- Volgende proef kan de terugkeerregel op goud alleen op M5 en M15 isoleren en de extra kosten per type order onderzoeken. Geen nieuwe prijzen, liveorders of brokerverbinding.

## Ronde 43 — Terugkeer naar mediaan op goud zonder BTC

- `bash o2/p61.sh` (o2/p61-resultaat.txt). Zelfde risico en signalen als ronde 41, BTC volledig uit simulatie en schaduw. M15 en M5 uitvoering met signalen op H1 en M15. High zonder extra instap uit ronde 36. X3 ook zonder extra instap gedraaid. Geen nieuwe prijzen. Laatste start telkens minstens 90 kalenderdagen vóór einde data.

- M15 high 13/9/42/16, x3 6/8/43/16. M5 high 15/16/42/18, x3 10/8/42/16. Jaarproef 2023 bij high op beide roosters −5,72%, bij x3 −5,87% en −5,90%. Geen aanvaardbare goudregel.

## Ronde 44 — Gevoeligheid per kostensoort

- `bash o2/p62.sh` (o2/p62-resultaat.txt). Mix uit ronde 32 met en zonder de extra goudregel van ronde 41. Verhoog vanaf high steeds één kostenpost op beide markten inclusief schaduw. Spread of instapcommissie van factor 1,6 naar 2,5 of prijsafwijking bij stoporders van 0,006% naar 0,01%. Swap ongewijzigd. Referenties high en x3 in p51 en p59. De deelverschillen mogen niet worden opgeteld omdat kosten ook de handelsbeslissingen veranderen.

- Extra geslaagde starts over de 244 overlappende vensters ten opzichte van de overeenkomstige basis zonder extra goudregel. High +5, alleen spread verhoogd +7, alleen commissie +4, alleen prijsafwijking bij stops +1, x3 samen 0. Het grootste verlies aan meerwaarde bij één wijziging komt hier van uitvoering van stoporders. Dit omvat zowel instapstops als beschermende stops van de hele mix.

## Ronde 45 — Limietorder bij terugkeer

- `bash o2/p63.sh` (o2/p63-resultaat.txt). In de mix dezelfde signalen als ronde 41, maar gedurende het volgende uur alleen instappen bij een gunstiger prijs. Limiet op een kwart of de helft van de afstand van signaalslot naar stop. Zelfde stop en doel, risicogewicht van 0,5 naar 0,375 of 0,25 voor gelijke geplande omvang bij vulling precies op de limiet tegenover het signaalslot. Synthetische tests voor beide richtingen, omvang en dubbele positie. Bij een koerssprong kan de werkelijke omvang in het model verschillen. Geen tickdata of brokerbevestiging.
- Kwart high 19/24/42/20, x3 10/23/39/20. Half high 18/24/40/21, x3 12/24/39/21. Geen van beide verbetert het minimum ten opzichte van directe instap. Niet invoeren.

## Ronde 46 — Controle van limietuitvoering

- `node o2/p64.cjs` (o2/p64-resultaat.txt). Tel alle 535 signalen ongeacht rekening en posities. Zowel M15 als M5 telt 317 mogelijke vullingen bij een kwart en 186 bij de helft onder high. Bij x3 311 en 186. Geen onvolledige uitvoeringsuren in deze selectie. Alleen bij strikte overschrijding van de limiet. Bij high raakt de kwartvariant op M15 in 24 instapbalken ook de stop en op M5 in 10. Door de verschillende balkduur zijn dit geen vergelijkbare totale verliescijfers. Geen onafhankelijke demo.

## Ronde 47 — Controle van de vergelijkingen

- `node o2/p65.cjs` (o2/p65-resultaat.txt). Alle 28 configuraties uit p51/54/59/61/62/63 hebben vier jaren met elk 61 opgetelde uitkomsten. De jaartellingen stemmen overeen met de tekstsamenvattingen. Jaarpercentages zijn aparte simulaties, 2026 t/m 18 december. Conclusies blijven verkennend wegens hergebruik van dezelfde startdatums en prijzen. Tactieken ongewijzigd.
- Volgende stap is om de prijsafwijking bij stopinstappen apart van die bij beschermende stops te toetsen en een instap op bevestigd uurslot te vergelijken met de bestaande trendstop. Gebruik ongewijzigde risicolimiet en vergelijk per jaar met de overeenkomstige basis.

## Ronde 48 — Prijsafwijking bij openen en sluiten

- `bash o2/p66.sh` (o2/p66-resultaat.txt). Verhoog bij high de ongunstige prijsafwijking van 0,006% naar 0,01% voor alleen stopinstappen of alleen beschermende stops, op goud en BTC inclusief schaduw. Gelijke 61 starts per jaar en vaste 90 kalenderdagen als ronde 32. Referenties uit p51, p59 en p62.
- Alleen instap basis 18/24/39/20 en terugkeer 19/24/41/20. Alleen uitstap basis 18/24/38/20 en terugkeer 20/24/40/20. Het voordeel van de extra terugkeerregel in aantallen over alle starts is +5 bij high, +3 bij alleen duurdere stopinstap, +4 bij alleen duurdere stopuitstap en +1 bij beide. De extra regel gebruikt zelf een marktinstap. Ook de andere posities en schaduw veranderen. Geen eenduidige verklaring door één kostenpost.

## Ronde 49 — Goudtrend pas na bevestigd uurslot

- `bash o2/p67.sh` (o2/p67-resultaat.txt). Vergelijk met de mix zonder terugkeerregel. Voor eerste positie, bijplaatsen of beide moet het H1-slot boven de instapgrens liggen die volgt uit het vorige uur. Voor bijplaatsen met de huidige open posities. Geen signaal als beide uren niet aansluiten. Instap op de volgende beschikbare opening inclusief spread en dezelfde prijsafwijking als een stopinstap. Stop blijft op het niveau van het berekende ordervoorstel. Synthetische tests voor gelijk slot, ontbrekend uur, afkapping en bijplaatsen.
- High eerste 12/23/45/19, extra 16/24/38/20, alle 9/23/42/17. X3 eerste 7/23/41/17, extra 11/23/36/18, alle 3/23/37/17. Zwakste jaar telkens slechter dan basis 18 en 14. De winst in 2025 bij eerste op high rechtvaardigt geen wijziging. Alle drie afgewezen.

## Ronde 50 — Risico inclusief begrote uitvoeringskosten

- `bash o2/p68.sh` (o2/p68-resultaat.txt). Optie netRisk voor zowel de schaduw als rekening. Deel het risicobudget door de afstand van gemodelleerde instap tot stop plus de gemodelleerde prijsafwijking op de stop en instapcommissie per eenheid. Maximaal 0,90% gepland per positie. De spread en eventuele afwijking bij stopinstap zitten al in de instapkoers. Geen garantie bij koerssprongen, swap, lotafronding of extra kosten bij sluiting. De simulator kent de instapprijs bij het berekenen van de omvang. Dat is een beperking voor vooraf geplaatste orders.
- 16 synthetische combinaties bij de risicogrens gecontroleerd met twee richtingen, twee ordertypes en vier kostenprofielen. Zonder koerssprong tot de oorspronkelijke stop telkens 0,90% verlies. High mix zonder extra goudregel 20/24/40/20 en met terugkeer 20/24/42/20. X3 respectievelijk 14/24/39/18 en 14/24/40/20. Terugkeer aparte jaarproeven high +35,84/+30,61/+74,16/+26,59%, x3 +24,97/+25,00/+59,57/+5,36%. Jaarproef start opnieuw in januari. 2026 t/m 18 december. Nog ver onder 52 en 55 per jaar.

## Ronde 51 — Handelsuren bij bevestigde uitbraken

- `node o2/p69.cjs` (o2/p69-resultaat.txt). Alle mogelijke eerste bevestigingen vóór rekeningfilters overtreffen de vorige 48 uurhoogtes. De 199/271/367/190 signaaluren bevatten alle vier M15-balken. In 3/11/10/6 gevallen volgt de eerst beschikbare opening pas op een volgende kalenderdag. Geen ontbrekende vervolgopening of stop aan de verkeerde kant onder high. Dit zegt niets over volledigheid van andere uren. De 1.027 signalen zijn geen uitgevoerde trades.

## Ronde 52 — Goud zonder BTC met kosten in het risicobudget

- `bash o2/p70.sh` (o2/p70-resultaat.txt). Terugkeer uit ronde 50 met alleen goud, ook in de schaduw. High M15 14/14/43/16 en M5 15/14/46/17. X3 M15 7/7/41/16 en M5 5/9/43/16. De jaarproef 2023 blijft negatief bij high (−5,72% en −5,74%) en x3 (beide −5,93%). De 46 voor 2025 is geen stabiel algemeen resultaat. Alle 72 jaarregels uit p66/67/68/70 hebben elk 61 uitkomsten inclusief uitval.
- Volgende stap is om de bijdrage van de drie goudonderdelen (trend, adaptieve ochtendregel en terugkeer) afzonderlijk te meten door er telkens één weg te laten, met netRisk en dezelfde jaren. Onderzoek of hun samenloop verlies versterkt. Geen aanpassing aan 1.0–1.2, onafhankelijke demo of liveorders.

## Ronde 53 — Eén goudregel weglaten

- `bash o2/p71.sh M15` en `bash o2/p71.sh M5`. Alleen goud zoals ronde 52. Laat per proef één regel uit de rekening en de schaduw. T is de trend, A de adaptieve ochtendregel en V de terugkeer naar de mediaan. De overige gewichten blijven gelijk. Meet het effect op het hele pakket, inclusief veranderde positiegrootte en stopbeheer. Dit is geen uitsplitsing van individuele transactiewinsten.
- M15 high zonder T 0/0/6/7, zonder A 8/10/37/6 en zonder V 8/11/43/16. In de jaarproef 2023 zonder A +3,47% tegenover −5,72% voor het hele pakket, maar het aantal geslaagde starts daalt van 14 naar 8. X3 zonder A +2,92% in de jaarproef 2023. Alle scores in o2/p71-M15.txt en o2/p71-M5.txt.

## Ronde 54 — Overlap tussen goudregels

- `bash o2/p72.sh M15` (o2/p72-M15.txt). Bij uitvoering vervalt een order als een andere regel al een positie heeft in tegengestelde richting (tegen), gelijke richting (mee) of ongeacht richting (apart). Bijplaatsen binnen dezelfde regel blijft toegestaan. Ook de schaduw volgt deze regel. De volgorde T/A/V bij gelijktijdige orders en controle van de instap vóór stopuitvoering binnen de balk kunnen uitmaken. Synthetische tests voor richting, trenduitbreiding, lege portefeuille en marktselectie.
- High tegen 12/27/45/10, mee 3/4/38/8, apart 6/23/43/11. X3 tegen 4/25/43/19, mee 1/4/35/8, apart 0/20/41/12. Tegen helpt sterk in 2024, maar alle drie verlagen het minimum van de vier jaren. Geen invoering.

## Ronde 55 — Richting leren vanaf een uitvoerbare ochtendinstap

- `bash o2/p73.sh M15` (o2/p73-M15.txt). Vervang alleen de richtingskeuze van A. Speel voor beide richtingen de eerst beschikbare opening direct na het H1-signaal na op M15 met high, commissie, netRisk, stopbeheer en tijdsuitstap van G. Afzonderlijke simulatie zonder andere posities tot de volgende serverdag, fase 2 instellingen, risico 0,7%, deel resultaat door 0,7. Dit is een schatting voor de richting, geen volledige kopie van beide fases. Voor de werkelijke fase 1 kan een ander koersdoel gelden.
- Gebruik alleen eerder voltooide serverdagen, minimaal 60 en maximaal 120 met beide scores, verschil groter dan 2 risico-eenheden. Positief vereist aanvullend dat de winnaar boven nul uitkomt. Beide varianten leren met high, ook in de x3-toets. Afkappen vóór 2025 geeft bij alle 483 eerdere signaaldagen dezelfde keuze. Geen onafhankelijke periode.
- High keuze 16/10/40/16 en positief 8/9/40/16. X3 keuze 9/7/38/16 en positief 7/7/38/16. Jaarproef 2023 blijft negatief in alle vier. Geen overstap.

## Ronde 56 — Controle uitkomsten en tijdstippen

- `node o2/p74.cjs` vergelijkt 26 vaste configuraties inclusief referenties met 104 gecontroleerde jaartellingen van 61 starts. Zie o2/p74-resultaat.txt. Letters T/A/V betekenen weggelaten onderdeel. Zonder A blijven de vier afzonderlijke jaarproeven positief op M5 én M15 bij beide kostenprofielen. M5 high 8/13/39/6 en x3 7/11/35/6. Slechts 6 van 61 in 2026 t/m 18 december. Jaarwinst en op tijd slagen verschillen sterk.
- `node o2/p75.cjs` (o2/p75-resultaat.txt). Op 179/198/188/191 dagen, samen 756 van 955, lag de oorspronkelijke oefeninstap vóór de opening na het H1-signaal. Op 199 dagen viel deze samen. Geen ontbrekende oefenprijs, laatste M15-balk of aansluitende opening bij deze signalen. Dit betreft de historische richtingsvergelijking, geen bewijs dat challengeorders te vroeg zijn uitgevoerd.
- Volgende proef kan de ochtendregel beperken tot situaties waarin de richting overeenkomt met de reeds opgebouwde trend, met afzonderlijke controle van de gevallen zonder trendpositie. Behoud de gelijke startdatums en begrote kosten. Geen nieuwe prijzen, brokerverbinding, demo of aanpassing van 1.0–1.2.

## Ronde 57 — Ochtendsignaal ten opzichte van geopende trend

- `bash o2/p76.sh M15` (o2/p76-M15.txt). Goud met netRisk en dezelfde signalen, kosten en startroosters als ronde 52. Besluit bij het H1-slot voor de volgende opening. A alleen bij een al geopende T in dezelfde richting (mee), de andere richting (tegen) of geen open T (vrij). Gelijktijdige nieuwe T-orders tellen dan nog niet. T en V blijven intact. Dezelfde selectie voor de schaduw. Trend T is alleen koop, dus mee en tegen selecteren ook richting.
- High mee 13/15/43/6, tegen 3/5/35/15, vrij 6/26/40/9. X3 mee 9/14/42/5, tegen 3/5/32/14, vrij 4/19/37/10. Mee brengt de afzonderlijke jaarproef 2023 bij high naar +6,27%, bij x3 −1,18%. Geen van de drie verbetert het minimum. Controles met meerdere trendposities, gemengde richting en V zonder T geslaagd.

## Ronde 58 — Risico na twintig ochtendsignalen

- `bash o2/p77.sh M15` (o2/p77-M15.txt). Oorspronkelijke A-richting op elke signaaldag afzonderlijk op M15 volgen vanaf de geplande opening. Vast high-kostenmodel en fase 2 instellingen, geen andere posities, stop en commissie begroot. Meet tot het einde van de serverdag. Als de laatste twintig beschikbare afgesloten dagproeven samen hoogstens nul opleveren, pauzeer A of halveer het gewicht van 0,8 naar 0,4. Ook tijdens een pauze doorrekenen. Geen rem vóór twintig complete waarnemingen. Dezelfde beslissingen bij x3. Eerste fase kan een ander koersdoel gebruiken.
- 347 van 884 potentiële signalen geremd. Bij afkappen vóór 2025 dezelfde keuzes voor alle 418 eerdere signalen. Synthetische risicocontrole geslaagd. High pauze 14/4/39/19, half 15/6/40/16. Vooral 2024 verslechtert.
- X3 pauze 15/4/36/16, half 16/4/38/16. In beide gevallen 2023 negatief in de jaarproef. Beide varianten afgewezen.

## Ronde 59 — Richting scheiden van de trendpositie

- `bash o2/p78.sh M15` (o2/p78-M15.txt). Behoud T en V. Laat bij A uitsluitend koop, uitsluitend verkoop of beide richtingen toe zolang er geen T open is en anders alleen koop (geenHedge). Die laatste optie controleert enkel de nieuwe ochtendaanvraag. Zij voorkomt geen later tegengestelde order of tegengestelde V-positie. Synthetische tests voor alle drie de gevallen.
- High koop 13/25/45/5, verkoop 9/5/41/16 en geenHedge 5/29/43/10. X3 koop 12/22/43/5, verkoop 0/1/40/15 en geenHedge 8/25/42/18. GeenHedge verbetert bij x3 alle vier de aantallen tegenover ronde 52 maar verliest onder high negen successen in 2023 en zes in 2026. Jaarproef 2023 −5,84% en −5,94%. Geen robuuste verbetering.

## Ronde 60 — Telcontrole en overlap

- `node o2/p79.cjs` (o2/p79-resultaat.txt). Alle 18 vaste configuraties inclusief twee referenties bevatten 61 starts in elk jaar. Geen van de acht nieuwe regels verbetert het minimum bij high. Dagrooster inclusief laatste beschikbare koersen t/m 18 december 2026. Naburige volledige 90-dagenvensters delen 83–84 dagen in 2023–2025 en 85–86 dagen in 2026. Uit 244 starts zijn maximaal 15 onderling niet-overlappende volledige vensters te kiezen, berekend op volgorde van vroegste einddatum bij gelijke lengte. Dit is geen statistisch aantal onafhankelijke proeven. Vroege afronding verkort de feitelijke handelsperioden en de schaduw gebruikt gedeelde historie.
- Geen onafhankelijke demo of nieuwe koersen. Geen aanpassing aan de geïnstalleerde tactieken. Vervolg kan meetbaar onderscheid maken tussen tijdverlies door de eerste trendinstap en verlies door bijplaatsen. Test bijplaatsen op hernieuwde uitbraak van de vorige top na een terugval in plaats van alleen afstand vanaf de laatste instap, met dezelfde risico- en kostengrenzen.

## Ronde 61 — Hernieuwde uitbraak na een terugval

- `bash o2/p80.sh M15` (o2/p80-M15.txt). Goud met T, A en V uit ronde 52, netRisk, strikt vier instapdagen per fase en samen 90 kalenderdagen. Geen = maximaal één T-positie. Top = vanaf de tweede T-positie wachten tot een heel uur onder de eerdere top blijft en minstens een halve ATR48 eronder sluit. Meet die top over de aaneengesloten hele uren na de meest recente nog open T-instap, exclusief de terugvalbalk. Nieuwe koopstop op het hoogste van die top en het gebruikelijke niveau. Stopafstand blijft gelijk. Laat = dezelfde regel vanaf de derde positie. Synthetische tests voor tijdsgat, afkapping, eerste instap, terugval en bijplaatsen.
- High geen 0/4/27/9, top 1/11/30/9, laat 11/10/35/13. X3 geen 0/4/16/11, top 0/6/28/9, laat 1/8/34/13. Zwakste jaar bij elk van deze drie slechter dan basis (14 bij high en 7 bij x3). Afgewezen.

## Ronde 62 — Wat leveren de posities apart op?

- `bash o2/p81.sh` (o2/p81-resultaat.txt). Aparte rekeningen per kalenderjaar zonder winstdoel uit ronde 52, in 2026 t/m 18 december. T1 t/m T4 geeft het aantal open trendposities direct na de instap. V is terugkeer en A de ochtendregel. Per groep aantal instappen, aantal met netto verlies en netto bijdrage in procentpunten inclusief commissie en swap, open posities tegen laatste slotwaarde. De som vóór afronding stemt bij alle 16 rekeningen overeen met de eindwaarde minus beginwaarde binnen 0,00000001. Geen schatting van wat er zonder die orders zou zijn gebeurd.
- M15 high in 2023 T1 −0,344, T2 t/m T4 samen −4,351, A −1,104 en V +0,076. In 2025 T2 t/m T4 samen +33,348. Het verschil tussen jaren maakt een vaste beperking van bijplaatsen riskant voor de slagingsscore.

## Ronde 63 — Risico verdelen over instappen

- `bash o2/p82.sh M15` (o2/p82-M15.txt). Vroeg vermenigvuldigt de vier trendgewichten met 1,25/1,25/0,75/0,75. Afbouw met 1/0,75/0,5/0,25. Tempo halveert alleen bijplaatsen als het uurslot hoogstens halverwege de oudste open instap en de hoogste prijs sinds die instap ligt. Alleen volledige volgende uren, zonder nieuwe top ook halveren. De rest van de simulatie blijft gelijk. Hoogste geplande trendrisico vóór afremmen bij vroeg is 0,70% × 0,70 × 1,25 = 0,6125%. Controles op gewichten en grenswaarden geslaagd.
- High vroeg 8/10/43/16, afbouw 9/6/38/14 en tempo 10/10/45/15. X3 vroeg 6/8/41/16, afbouw 3/4/36/10 en tempo 4/6/35/15. Afbouw beperkt in 2023 het verlies bij high tot −1,23% maar bij x3 resteert −5,88%. Geen verbetering van het zwakste jaar in slagingsaantallen.

## Ronde 64 — Aansluiting jaarrekening en starttellingen

- `node o2/p83.cjs` (o2/p83-resultaat.txt). Alle 16 jaarrekeningen komen op twee decimalen overeen met ronde 52. Ook na afronding per groep klopt de optelling binnen 0,009 procentpunt. Alle 64 startjaartellingen van de zes proeven en de referenties bevatten 61 starts. De bijdrage van bijkopen is op beide roosters onder beide kostenmodellen negatief in 2023 en positief in 2024–2026. Dezelfde historische prijzen, 2026 t/m 18 december. Geen onafhankelijke demo of wijziging van de EA.
- Vervolg: splits de trendseries naar vooraf meetbare uitbraaksterkte. Onderzoek of een terugval onder het eerste uitbraakniveau binnen enkele uren een bruikbaar signaal is om de hele reeks te beëindigen. Vergelijk ook normale stopuitvoering met de fijnere M5-uitvoering en toets alle jaren samen zonder selectie per jaar.

## Ronde 65 — Een mislukte uitbraak vroeg sluiten

- `bash o2/p84.sh M15` en `bash o2/p84.sh M5`, resultaten in o2/p84-M15.txt en o2/p84-M5.txt. Referentie p70, alleen goud met T, A en V, 61 starts per jaar en afzonderlijke jaarrekeningen. NetRisk en gezamenlijke stopgrens 3% behouden. Bij eerste T-instap bewaart de motor het oorspronkelijke 48-uurs uitbraakniveau. Alle bijkopen erven de groep zolang er nog een T open is.
- In de eerste zes klokuren na instap controleren op een H1-slot strikt onder het niveau (een), twee opeenvolgende zulke slotstanden met beide uurstarts vanaf instap (twee) of één slot alleen bij zwakke aanloop (zwak). Sterk betekent een stijging van minstens één ATR48 over zes H1-balken tot en met het slot waarop de eerste order is aangevraagd. Die zes balken kunnen een handelspauze overspannen. Geen extra aankoop op het uitstapsignaal. Sluit de groep op de eerstvolgende beschikbare opening met ongunstige prijsafwijking. Ook in de schaduw. Geen wijziging van de andere twee regels.
- `node o2/p87.cjs` verifieert met synthetische koersen de uitvoering van twee groepsposities op de volgende opening, ook bij een handelspauze, op beide roosters. P84 controleert de tijdsgrens, richting en het afschermen van V.

## Ronde 66 — Bijdrage van sterke en zwakke aanloop

- `bash o2/p85.sh` (o2/p85-resultaat.txt). Zelfde definitie als ronde 65, zonder vroege uitstap. Groepeer per eerste T-instap met alle bijkopen. Per groep netto vanaf oorspronkelijke instap tot sluiting of einde jaarproef, inclusief kosten. Controle op groepsaantal en som van de totale rekening inclusief A en V. Beschrijvende vergelijking, geen selectie van jaren.

## Ronde 67 — Vóór instap filteren

- `bash o2/p86.sh M15` (o2/p86-M15.txt). Bij zwakke aanloop de eerste T-order niet plaatsen (sterk) of de hele nieuwe serie inclusief bijkopen half risico geven (half). Beoordeel een nog niet ingevulde eerste order ieder uur opnieuw. Dezelfde regel in de schaduw en alle jaren. Geen vroege uitstap. Grenswaarde, overerving en risicofactor synthetisch gecontroleerd.

## Ronde 68 — Gecombineerde controle en besluiten

- `node o2/p88.cjs` (o2/p88-resultaat.txt). Alle 80 jaartellingen bevatten 61 starts. Alle 16 rekeningen met de indeling sterk/zwak reproduceren het eerder opgeslagen jaarresultaat van ronde 52, de aantallen eerste en extra T-posities en de T-bijdrage van ronde 62 binnen de afronding. Aanloop zwak draagt in elk rooster en kostenprofiel negatief bij in 2023 en 2026 en positief in 2024 en 2025. Sterk blijft in 2023 negatief.
- Ronde 65 high M15 een 6/6/36/10, twee 13/14/45/16 en zwak 11/13/44/16. M5 een 9/11/38/11, twee 14/18/46/17 en zwak 11/14/42/16. Bij x3 twee M5 12/12/41/16 tegenover basis 5/9/43/16. M15 x3 twee 9/7/43/16 met verlies in de jaarproeven van 2023 en 2024. Het betere minimum op M5 bij x3 herhaalt zich niet op M15. Geen inzetwijziging.
- Ronde 67 M15 high sterk 13/11/44/16 en half 9/9/39/16. X3 sterk 9/4/41/16 en half 5/5/34/16. Jaarproef 2023 blijft negatief in elke variant. Geen onafhankelijke data of demo. De 61 starts overlappen en de varianten zijn op dezelfde koersen onderzocht.
- Vervolg kan na twee zwakke slotstanden de volgende herinstap onderzoeken. Meet hoeveel reeksen na de vroege sluiting binnen dezelfde sessie terugkeren en test een nieuwe instap uitsluitend na herstel van de oude top of na een nieuwe handelsdag. Vergelijk met twee én de ongewijzigde basis op M5 en M15. Geen wijzigingen in 1.0–1.2.

## Ronde 69 — Hoe vaak volgt een nieuwe instap?

- `bash o2/p89.sh` (o2/p89-resultaat.txt). Jaarproef met de twee slotstanden uit ronde 65, zonder beperking voor de herinstap. Per trendserie met vroege groepssluiting tellen of de eerstvolgende trendserie op dezelfde serverdatum als de uitgevoerde sluiting begint. Netto omvat die volledige volgende serie met bijkopen, kosten en eventuele waardering bij jaarafsluiting. Niet alleen de dagwinst. Geen vermenging met de overlappende challengevensters.
- M5 high vroege sluitingen 35/32/38/34, dezelfde dag opnieuw ingestapt 15/12/14/14, daarvan verlies 13/8/10/14. Netto bijdrage in procentpunten −0,650/+7,425/+11,501/−6,248. M15 high zelfde teken voor alle jaren. In 2025 is de meerderheid verliesgevend met een positieve gezamenlijke bijdrage. Gemiste winnaars kunnen een vast verbod dus duur maken.

## Ronde 70 — Hervatten na een vroege groepssluiting

- `bash o2/p90.sh M15` en `bash o2/p90.sh M5` (o2/p90-M15.txt en o2/p90-M5.txt). Na twee zwakke uurstanden en daadwerkelijke sluiting blokkeert dag de volgende T-uitvoering tot een latere serverdatum. Top blokkeert T tot een voltooid uurslot strikt boven de hoogste biedprijs van de vorige serie vanaf de instapbalk, met het eerste uitbraakniveau als minimum. Pas dan kan een nieuwe reguliere stoporder volgen. Een slot gelijk aan de top telt niet. Geen verlooptermijn voor top binnen een fase. De beperking start leeg per fase en per jaarproef. A en V blijven actief. De schaduw doorloopt de regel zelfstandig. Dezelfde geplande risicogrens en netto kosten als ronde 65.
- `node o2/p87.cjs` en `node o2/p91.cjs` controleren de uitvoeringsvolgorde, dagwissel, gelijk slot, tellen en opnieuw starten op M15 en M5. Alle synthetische proeven geslaagd.

## Ronde 71 — Uitkomst ronde 70 en overzicht beste resultaten (Claude)

- `bash o2/p90.sh M15` en `M5` uitgevoerd, uitkomst in o2/p90-M15.txt en o2/p90-M5.txt. Vergeleken met ronde 65 `twee` herstelt geen van beide herinstapregels het zwakste jaar (M15 high top 1/12/43/13). Afgewezen.
- Opnieuw nagerekend: 1.2 strict 20/24/46/24 en ronde 30 `reject:"lang"` 21/24/47/23 (zonder strictDays 21/25/48/23). Bij x3 14/22/39/23 tegen 16/23/40/24. Over rondes 23–70 en labs 2883–2893 is er geen robuuste verbetering op 1.2. Overzichtstabel staat in OVERDRACHT.md §5.

## Ronde 72 — Apart risico per fase op tactiek 1.2 (Claude)

- `p38.cjs` geeft nu optie `r2` door aan de motor (risico in fase 2; `engP` had die al). Het gepland risico per trade blijft begrensd op 0,90% (bij r 1,0: trend 0,70%, Azië 0,80%, BTC 0,50%).
- Raster r 0,7–1,1 × r2 0,7–0,95, high en x3, 90 dagen, ef60 eg0,5. Zie o2/p38-fase-risico-grid.txt. Plateau: fase-1-risico 0,95–1,1 verhoogt het zwakste jaar bij high van 20 naar 23–27 en bij x3 van 16 naar 17–21. Fase-2-risico maakt weinig uit (kolom 0,85 is steeds een dip, dus ruis).
- Kandidaat r 1,0 / r2 0,8: high 24/27/49/27 (was 20/25/46/25), x3 19/27/47/24 (was 16/24/40/25), echt 29/27/49/29, strictDays 23/26/48/26 (x3 18/26/46/23). Buren ef40 25/27/51/27, ef80 26/27/50/28. 180 dagen 30/46/61/39.
- Nadeel: over max 1 jaar is het 56/53/61, met y26 2026 29/61 (1.2: 56/61/61/61). Dit komt niet door accountverlies maar door fase 2 die blijft hangen onder de rem (f2-tijd). Ook r2 0,7 lost dat niet op: het komt door het eerdere moment van fase 2.
- Oordeel: duidelijke maar beperkte winst binnen 90 dagen (+4 in het zwakste jaar, gemiddeld 48% → 52%). Ver onder 85% (52/61). Ten koste van de lange termijn. Niet automatisch ingebouwd.
- Gebouwd als tactiek 1.3 (V27.42, EA 2.23 ongewijzigd). Het kantoor gebruikt dezelfde schaduw als 1.2. Getoetst met `shCap` 6,4286 (= 4,5/0,7): 25/27/51/26, x3 18/25/49/25, strictDays 24/26/50/25. Keten-test `checks/fund-e2e5.cjs` met STAGE=phase1/phase2 geeft een Azië-orderrisico van 0,40/0,32. Zie `../../Beste trade strategie/Snel Challenge/TACTIEK.md`.

## Ronde 73 — Afstellen bovenop 1.3 (Claude)

- Basis 1.3 (r 1,0, r2 0,8, ef60, shCap 6,4286). Raster: filterfactor eg 0,3/0,5/0,7, trendgewicht tw 0,7/0,9, inhaalregel a 0/0,5 (mx 1,3), high en x3. Zie o2/p38-ronde73.txt.
- Alles valt binnen ±2 starts van 1.3 (high 25/27/51/26, x3 18/25/49/25). Beste minimum: eg 0,3 met 26 (x3 18), eg 0,7 met 25 (x3 20). tw 0,9 verlaagt 2023 naar 19–23. Geen verbetering boven ruis. 1.3 blijft ongewijzigd.
- De ChatGPT-regel VierLos/G staat al op de M5-data van de gebruiker (ronde 12: G mee 11/27/20/46, combinatie verlaagt 2023). Geen nieuwe combinatie mogelijk zonder andere markten.
- Conclusie: binnen goud + BTC ligt het zwakste jaar nu rond 25/61 (41%). 85% vraagt een extra rendementsbron: MT5 H1 + M15 vanaf 2023 voor US500, US100, GER40, EURUSD, USDJPY.

## Ronde 74 — Meer blootstelling en extra onderdelen bovenop 1.3 (Claude)

- Aanleiding: 0 verloren accounts, terwijl bijna alle mislukte starts op tijd stranden (vooral fase 1). Getest: r 1,0/1,1/1,25 × open-risicoplafond 4,5/6/7,5 × trend-eenheden 4/6. Daarnaast ETH-trend, BTC-gewicht 0,35/0,7, Azië-gewicht 0,6/1,0, BTC-short en goud-short, high en x3. Zie o2/p38-ronde74.txt.
- Meer blootstelling: het beste minimum is 27 (r 1,1, plafond 4,5, U4: 27/28/48/28). Zodra plafond of eenheden omhoog gaan, ontstaan verloren accounts (1–5%) en zakt het zwakste jaar (17–26).
- Extra onderdelen: ETH 17/28/48/17 (x3 9, 4–8% verloren). Goud-short maakt 2026 13. BTC-short 22 (zoals ronde 19). bw 0,7 en aw 1,0 geven elk 26 (x3 19). Allemaal binnen ruis of slechter dan 1.3.
- Conclusie: met goud + BTC + ETH ligt het plafond van het zwakste jaar op ongeveer 25–27/61 (≈43%) binnen 90 dagen. Het rendement per eenheid risico is de grens, niet de verliesregels. 85% (52/61) vraagt nieuwe markten.

## Ronde 75 — Externe markten bovenop 1.3 (Claude)

- Data: openbare M5-reeksen van Hugging Face, omgezet naar servertijd. Zie `../marktdata-extern/README.md`.
  - US500 en US100: ES- en NQ-futures, contractwissels weggerekend.
  - EURUSD en USDJPY: Dukascopy.
  - DAX afgevallen: de bron mengt er een ander instrument doorheen en heeft te weinig minuten.
- Code: `o2/mktX.cjs` laadt de reeksen, zet ze om naar H1/M15 en rekent met geschatte kosten (spread ongeveer 1 bp voor indices en 0,3 bp + commissie voor FX). `p38.cjs` heeft nieuwe optie `ext` (Donchian-trend per markt).
- Raster: per markt long of beide richtingen × N48/96 × gewicht 0,3/0,5, daarna combinaties en x3. Invoer staat in o2/p38-ronde75-invoer.txt.
- Uitkomsten bij high (1.3 zelf: 25/27/51/26):

| Variant | Uitkomst | Verloren |
|---|---|---|
| US100 long N96 w0,2 (beste) | 30/29/50/28 | 0,4% |
| US500 long N48 w0,5 | 29/29/48/28 | — |
| Beide richtingen | slechter (2025 zakt naar 25–43) | — |
| EURUSD | verlaagt 2023 (16–22) | — |
| USDJPY | ongeveer gelijk | — |
| Combinaties | niet beter dan US100 alleen | — |

- Bij x3-kosten (1.3 zelf: 18/25/49/25):

| Variant | Uitkomst |
|---|---|
| US100 w0,3 | 17/26/44/26 |
| US100 + USDJPY | 23/26/44/27 |

  Geen robuuste winst.
- Oordeel: +2 à 3 starts in het zwakste jaar bij high. Binnen ruis, en weg bij hogere kosten. De ruwe futures-data en geschatte kosten maken dit onzeker. Ver onder 52/61. Niet ingebouwd.
- Volgende stap: echte FTMO MT5-exports (met spread) van US100/US500 om dit te bevestigen. Daarnaast andere signaalsoorten op indices (bijvoorbeeld dip kopen na een openingsdaling) in plaats van alleen trend.

## Ronde 76 — ChatGPT-rondes 76–128 bekeken; beschermd bijkopen op 1.3 (Claude)

- ChatGPT werkte in `Team-van-Wijk/onderzoek/` met een eigen, strengere motor. Die gebruikt strictDays, een gecorrigeerde klok, datagaten en een stopruimte van 3,5%.
- Zijn basis fijn111 scoort high 117/244 (25/25/47/20). Geen van de rondes 76–128 verbetert het einddoel robuust.
- De beste ideeën:
  - Ronde 128 "trend": in fase 2 pas bijkopen als de oudste trendpositie een stop op of boven instap heeft. Gaf x3 99 tegen 95.
  - Ronde 123: stopruimte per markt. Meer starts door fase 1, niet door beide fases.
- Ronde 128 nagebouwd als `o2/p94.cjs`, in p38 als optie `prot` = f1/f2/all (`protB` ook voor BTC). Uitkomsten op 1.3:

| Variant | High | x3 |
|---|---|---|
| 1.3 zelf | 25/27/51/26 | 18/25/49/25 |
| f2 | 27/27/48/25 | 18/25/46/25 |
| f1 | 20/25/42/24 | — |
| all | 24/26/35/25 | x3 2023 14 |
| met BTC | nog slechter (x3 2023 3–8) | — |

- Afgewezen. In deze motor kost het remmen van bijkopen juist de trendwinst die fase 1 nodig heeft.

## Ronde 77 — Index-dip kopen (Claude)

- `o2/p95.cjs`, in p38 via `ext` met `kind:'dip'`. Werking:
  - instap: H1-slot onder SMA(n) − k×stdev en D1 boven EMA(tf);
  - uitstap: boven de SMA of na x uur.
- Raster US100/US500 × k 1,5/2/2,5 × stop 1,5/3 ATR, plus tf200 en n40/x48.
- Uitkomst: het zwakste jaar 17–26 bij high, met 0,4–5,7% verloren accounts. Afgewezen.

## Ronde 78 — US100-trend: stabiliteit (Claude)

- Buren van US100 long N96 w0,2 bovenop 1.3 (w 0,15/0,2/0,25, N 72/96/120):
  - high: zwakste jaar steeds 27–28 (1.3 zelf 25);
  - x3: 17–26 (1.3 zelf 18), wisselend;
  - verloren accounts 0–0,4%;
  - strictDays: high 28/28/48/26, x3 19/24/43/25.
- Oordeel: kleine maar stabiele winst bij high (+2 à 3). Bij x3 ruis. Data zijn futures met geschatte kosten.
- Kandidaat voor 1.4 zodra echte FTMO-US100-data (MT5-export met spread) dit bevestigen. Nog steeds ver van 52/61.

## Ronde 79 — Zilver, olie en GBPJPY bovenop 1.3 (Claude)

- **Data:** OANDA-CFD 1m-reeksen, omgezet naar M5 in servertijd (`../marktdata-extern/`). Zie `o2/mktX.cjs`.
  - XAGUSD, WTI-olie (USOIL) en GBPJPY, januari 2023 – 11 december 2026.
  - Geschatte spread: zilver 6 bp, olie 4 bp, GBPJPY 1 bp + commissie.
- **Raster:** Donchian-trend per markt bovenop 1.3, long of beide richtingen × N48/96 × gewicht 0,2/0,4. Daarna combinaties met US100, D1-trendfilter tf50, en high en x3. Invoer in o2/p38-ronde79-invoer.txt.
- **Uitkomsten bij high** (1.3 zelf: 25/27/51/26):

| Variant | Zwakste jaar | Bijzonderheden |
|---|---|---|
| Zilver | 17–25 | — |
| Olie | 13–20 | maakt 2023 zwak, tot 2,5% verloren accounts |
| GBPJPY | 17–27 | beste: long N48 w0,4 = 27/27/43/28, maar 2025 zakt |
| tf50-varianten | 17–22 | x3 10–18 |

- **Combinaties met US100:**

| Variant | High | x3 |
|---|---|---|
| US100 alleen | 30/29/50/28 | 21/26/44/26 |
| + GBPJPY w0,2 | 28/28/48/28 | 21/28/40/24 |
| + zilver | — | 2026 zakt naar 16 |
| + zilver + GBPJPY | 28/27/50/26 | — |

- **Oordeel:** geen van de drie markten helpt. Ze voegen geen eigen opbrengst toe in de zwakke periodes. US100-trend (ronde 78) blijft de enige kleine verbetering. Het plafond van het zwakste jaar ligt rond 28/61.

## Ronde 80 — FTMO 1-Step in plaats van 2-Step (Claude)

- **Regels (FTMO-site, december 2026):**
  - één fase met een doel van 10%;
  - daggrens 3% vanaf het middernachtsaldo;
  - maximaal verlies 10%, meeschuivend vanaf het hoogste middernachtsaldo;
  - de beste dag hoogstens 50% van de totale winst;
  - geen minimum aantal handelsdagen, onbeperkte tijd, geen terugbetaling.
- **Code:** `engP.cjs` heeft optie `one` (staat standaard uit; 1.3 blijft 25/27/51/26). p38 heeft `one`, en `why` toont de faalredenen per jaar.
- **Uitkomsten bij 90 dagen, pakket 1.3:**

| Rem | Risico r | High | Verloren | x3 |
|---|---|---|---|---|
| Rem vanaf startsaldo | 0,7 | 26/27/50/14 | 9% | — |
| Rem vanaf startsaldo | 1,1 | — | 30% | — |
| Rem vanaf hoogste middernachtsaldo | 0,5–1,1 | zwakste jaar 5–15 | 0–5% | zwakste jaar 3–14 |

- Bij de eerste rem gaat het mis door de meeschuivende grens (f1-max).
- **Oordeel:** slechter dan 2-Step. De daggrens van 3% en de meeschuivende verliesgrens wegen zwaarder dan het voordeel van één fase.

## Ronde 81 — Startmoment kiezen (Claude)

- Optie `startIf` in p38: alleen tellen als de schaduwlijn op de startdag 'in vorm' is.
  - `sh`: boven het 60-daags gemiddelde;
  - `up`: hoger dan k dagen terug.
- **Uitkomsten 1.3:**

| Variant | High | x3 |
|---|---|---|
| sh | 17/39 (44%), 21/48 (44%), 38/45 (84%), 17/34 (50%) | 31/36/81/40% |
| up20 | 43/49/87/58% | 26/44/83/53% |

- **Oordeel:** de zwakke jaren verbeteren nauwelijks. De vorm van het systeem houdt geen 90 dagen aan. Geen bruikbare hefboom.

## Ronde 82 — Beschikbare tijd (Claude)

- Zelfde starts, langere termijn D (high):

| Termijn D | 1.3 | 1.2 |
|---|---|---|
| 90 | 25/27/51/26 | 20/25/46/25 |
| 120 | 28/32/54/32 | 24/31/54/32 |
| 150 | 29/39/58/33 | 32/39/58/28 |
| 180 | 30/45/61/39 | 33/45/61/32 |
| 270 | 42/50/61/31 | 42/59/61/61 |

- Bij 270 dagen zijn er in 2026 alleen starts tot begin maart, door het einde van de data. Over 1 jaar haalt 1.2 56/61/61/61 (ronde 71).
- Beide hebben 0 verloren accounts.
- **Conclusie:** de grens is de 90-dagentermijn, niet het accountbehoud. FTMO heeft geen tijdslimiet. Met geduld slaagt 1.2 in ±92–100%.

## Ronde 83 — Nieuwsverrassingen (Claude)

- **Data:** Forex Factory-kalender (Hugging Face `Ehsanrs2/Forex_Factory_Calendar`, MIT), met werkelijke en verwachte cijfers t/m april 2025. Niet in de repo opgenomen (68 MB).
- **Methode:** 585 USD-high-impactcijfers vanaf 2023, tegen goud M5 in servertijd. Werkloosheid krijgt een omgekeerd teken.
- **Uitkomst (goud tegen de USD-verrassing in, na 3 bp kosten):**

| Instap | Na 1 uur | Na 4 uur | Na 24 uur |
|---|---|---|---|
| Vóór het cijfer (meting met vooruitkijken, niet handelbaar) | +3,3 bp, t 3,5 | — | — |
| 5 minuten na het cijfer (eerlijk) | +2,1 bp, raak 43% | +1,2 bp, t 0,7 | +7,2 bp, t 2,0 |

- **Oordeel:** de beweging zit vrijwel volledig in de eerste minuten. Wat overblijft (enkele bp per gebeurtenis) is te klein voor de challenge.

## Ronde 84 — Macrofilter: reële rente, dollar, inflatieverwachting (Claude)

- **Data:** FRED (`data/fred/`):
  - DFII10: 10-jaars reële rente;
  - DTWEXBGS: brede dollarindex;
  - T10YIE: inflatieverwachting.
- **Losse meting:** het 20-daagse goudrendement verschilt per regime, maar wisselend per periode. Een dalende dollar over 20 dagen geeft +142 bp, een dalende reële rente over 60 dagen +176 bp. Andere vensters geven het omgekeerde, en in 2026 klopt het verband niet.
- **Code:** `o2/p96.cjs`, in p38 als optie `macro` {id, L, lo}. Gebruikt alleen waarden van vóór de handelsdag. In een ongunstig regime gaat het risico van de goudtrend × lo.
- **Uitkomsten op 1.3** (1.3 zelf: high 25/27/51/26, x3 18/25/49/25):

| Filter | High zwakste jaar | x3 zwakste jaar |
|---|---|---|
| Alle varianten | 17–24 | 7–17 |
| Dollar L20 lo0,5 | 22/27/48/28 | — |

- **Oordeel:** de macrostand voorspelt de goudtrend niet beter dan de trend zelf. Filteren kost juist de trades die fase 1 nodig heeft. Afgewezen.
- **COT-data:** niet bereikbaar vanuit deze omgeving (CFTC weigert met 403).

## Ronde 85 — Risico afstemmen op GVZ en VIX (Claude)

- **Data:** CBOE-dagslot (`data/fred/GVZ.csv` en `VIX.csv`, omgezet naar FRED-formaat), t/m 18 december 2026. FRED zelf weigerde VIXCLS/GVZCLS deze keer.
- **Code:** p38 optie `volT` {id, p, lo, hi, ref}.
  - Risicofactor = (normaal / slot gisteren)^p, begrensd tussen lo en hi.
  - Normaal = mediaan over 250 dagen, of 20-daags gemiddelde (`ma20`).
  - Werkt op alle onderdelen; het plafond van 0,9% per trade blijft.
- **Uitkomsten op 1.3** (1.3 zelf: high 25/27/51/26, x3 18/25/49/25):

| Variant | High zwakste jaar | x3 zwakste jaar | Verloren |
|---|---|---|---|
| GVZ | 23–25 (beste ma20: 25/27/49/26) | 17–19 | — |
| VIX | 21–26 (ma20: 27/28/45/26) | 15–18 | 0–2,5% |
| Omgekeerd (p −1: meer risico bij hoge beweeglijkheid) | 23 | 13–14 | — |

- **Oordeel:** geen verbetering.
  - De stops staan al op ATR, dus het risico in procenten past zich al aan de werkelijke beweeglijkheid aan.
  - Een hoge GVZ valt vaak samen met de sterke goudtrends (2025), en die zou je met deze regel juist kleiner handelen.
  - Afgewezen.

## Ronde 86 — Volumeprofiel (handelsvolume per prijsniveau) op goud (Claude)

- **Data:**
  - Echte goud-futures (GC, 1m, Hugging Face syncster) lopen pas vanaf 19 september 2025. Daarom het tickvolume uit de MT5-M5-export van de gebruiker (2023 – december 2026) als vervanger.
  - Controle op de overlap (sept 2025 – okt 2026): correlatie per uur 0,69 (log 0,72). De POC valt op 78% van de dagen in hetzelfde derde van het dagbereik. Bruikbaar als benadering.
- **Code:** `vp/profiel.py` maakt een dagprofiel: vakken van 0,05%, POC, en een waardegebied (VA) van 70%. `vp/setups.py <kosten bp>` toetst gebeurtenissen met het profiel van de vorige dag, uitkomst in R na kosten.
- **Setups:**
  - A = 80%-regel: opening buiten de VA, twee H1-sloten terug erin, doel de andere VA-rand.
  - B = uitbraak met acceptatie: opening binnen de VA, twee H1-sloten buiten de VA, stop op de POC, doel 2R.
  - C = eerste aanraking van de VA-rand van buitenaf, inzetten op terugkaatsen.
- **Uitkomsten bij 2 bp kosten:**

| Setup | Trades | Gemiddeld | Raak | t | Per jaar |
|---|---|---|---|---|---|
| A | 261 | −0,08R | — | −1,0 | 2023 −0,32 |
| B | 505 | +0,11R | 43% | +1,8 | −0,04 / +0,24 / +0,15 / +0,09 |
| C | 314 | −0,57R | — | — | — |

  Bij 4 bp: B +0,06R (t 0,95), A −0,13R.
- **Oordeel:** alleen B is licht positief. B is in wezen een uitbraaktrend en overlapt met de bestaande trenddelen. Ook B verliest in 2023, het jaar waar de extra opbrengst nodig is. Niet toegevoegd aan het pakket.
- Profielen van de echte futures zouden dit pas vanaf 2025-09 kunnen toetsen; te kort voor 2023+.

## Ronde 87 — Nieuwswachter met het brein (Claude)

- **Doel:** een AI die dagelijks het nieuws leest, als beschermlaag.
- **Terugtoetsen op 2023+ niet mogelijk:**
  - Hugging Face-nieuwssets beginnen pas in oktober 2026.
  - Alpha Vantage NEWS_SENTIMENT is historisch alleen betaald.
  - GDELT blokkeert deze omgeving ("één verzoek per 5 seconden", ook bij grotere tussenpozen).
- **Gebouwd in V27.43 (Snel Challenge):**
  - Paneel Nieuwswachter onder Live sessie. Gebruikt dezelfde `claude-study`/`chatgpt-study`-route met webzoeken en JSON.
  - Uitspraak NORMAAL/VOORZICHTIG/PAUZE met redenen, tijdstippen en bronnen. Logboek in localStorage (max 400). Eén keer per dag vanzelf.
  - Standen Uit / Schaduw (standaard) / Actief. Actief vermenigvuldigt `tvwFundRiskNow` met 1/0,5/0,25, alleen omlaag. Een uitspraak geldt 26 uur.
- **Controle:**

| Toets | Uitkomst |
|---|---|
| Keten-test `checks/fund-e2e6.cjs`, fase 1 | Azië-order 0,40 / 0,20 / 0,10% |
| Keten-test `checks/fund-e2e6.cjs`, fase 2 | 0,32 / 0,16% |
| Paginafouten | geen |
| Paneel rendert | ja |
| `tests.cjs` | exit 0 |

- **Beoordeling:** pas na een paar maanden schaduwlogboek (stand tegen de goudbeweging erna) beslissen of Actief helpt.

## Ronde 88 — Spelregels en kosten als hefboom (Claude)

- p38 heeft nieuwe opties `t1`/`t2` (fasedoelen, standaard 10/5). Uitkomsten op 1.3, high, 90 dagen:

| Variant | Uitkomst |
|---|---|
| 1.3 zelf | 25/27/51/26 |
| Kosten echt | 29/27/51/28 (0,4% verloren) |
| Kosten x3 | 18/25/49/25 |
| Doelen 8/5 (andere prop-firma's) | 27/30/51/28 (x3: 18/27/50/28) |
| Doelen 8/4 | 28/30/51/28 |
| Doelen 6/6 | 27/30/50/30 |
| Doelen 8/5, 120 dagen | 29/36/54/35 |

- **Oordeel:** lagere doelen en betere uitvoering geven elk maar +2 à 4 starts. In de mislukte vensters verdient het pakket vrijwel niets. Het tekort zit dus in de opbrengst in die perioden, niet in de hoogte van het doel of de kosten.

## Ronde 89 — Paarhandel, markt-neutraal (Claude)

- **Code:** `paren/paren.py` op H1:
  - spread = log A − beta·log B, met rollende beta (500 u) en z-score (100 u), alleen uit het verleden;
  - instap bij |z| > zin, uit bij z = 0, stop bij |z| > 4, maximaal 120 u;
  - beide benen even zwaar, na kosten.
- **Uitkomsten:**

| Paar | Instap | Gemiddeld | Per jaar |
|---|---|---|---|
| XAU/XAG | z 2 | +2,7 bp/trade | −1,4 / +8,4 / +2,6 / −5,7% |
| XAU/XAG | z 1,5 en 2,5 | negatief | — |
| US500/US100 | z 2 | +2,3 bp | −0,8 / +5,4 / +0,4 / −1,6% |

- **Oordeel:** geen betrouwbare markt-neutrale opbrengst. Afgewezen.

## Ronde 90 — Leren welke eigen trades werken (Claude)

**Opzet, vastgelegd vóór het trainen**

- **Leerstof:** alle gesloten trades van tactiek 1.3 vanaf 2023 met hun uitkomst in R (`leer/trades.cjs`), afgekapt op 6R.
- **Tijd:** elk kwartaal opnieuw trainen op trades die vóór dat kwartaal al gesloten waren. Eerste voorspelling 2024-01-01. 2023 is alleen leerjaar en zegt dus niets over het model.
- **Kenmerken:** beweeglijkheid, trendkwaliteit, afstand tot 200-uurs gemiddelde, momentum 20/60 dagen, plek in de 60-daagse range, uur, weekdag, EURUSD, GVZ, VIX, reële rente (twee dagen vertraagd), zilver en de laatste 10 eigen trades. Alles bekend vóór de order.
- **Gebruik:** risico × 0,5 tot 1,5 naar de rang van de voorspelling binnen hetzelfde onderdeel (gemiddeld 1 op de leerdata). De grens van 0,90% per trade blijft.
- **Hoofdmodel:** één ridge-model over alle onderdelen, straf 300. Nevenmodellen: ridge per onderdeel en kleine boosting. Meer varianten niet.
- **Oordeel:** alleen 2024, 2025 en 2026 bij high en x3, tegen 1.3 én tegen 20 placebo's met geschudde uitkomsten. Slagen betekent: beter dan 1.3 in elk van die jaren en beter dan minstens 19 van de 20 placebo's.

**Uitkomst: afgewezen**

- **Code:** `leer/trades.cjs`, `leer/model.py` (scikit-learn alleen voor boosting), `leer/toets.py`, optie `meta` in `o2/p38.cjs`. Alle regels in `leer/ronde90-uitslag.txt`. De basis 25/27/51/26 is na de wijziging gelijk gebleven.
- **Leerstof:** 2091 trades bij high, 2108 bij x3.

| Model | high 2024/25/26 | x3 2024/25/26 | Rangcorrelatie high |
|---|---|---|---|
| Tactiek 1.3 | 27/51/26 | 25/49/25 | — |
| Ridge (hoofdmodel) | 26/47/24 | 26/45/24 | −0,05 / −0,02 / −0,13 |
| Ridge per onderdeel | 29/50/30 | 27/46/28 | +0,08 / −0,04 / −0,01 |
| Boosting | 29/46/24 | 27/44/24 | −0,02 / −0,03 / −0,02 |
| 20 placebo's, laagste–hoogste | 24–30 / 37–52 / 20–29 | 24–29 / 35–47 / 17–30 | — |
| Met voorkennis (controle) | 61/61/49 | 61/61/44 | — |

- **Hoofdmodel:** slechter dan 1.3 en middenin de placebo's.
- **Per onderdeel:** in 2024 en 2026 iets hoger, in 2025 lager dan 1.3. Dat haalt de vooraf gestelde lat niet, en de voorspelling rangschikt trades in 2025 en 2026 niet. Het is bovendien de beste van drie modellen en de placebo's zijn alleen met het hoofdmodel gemaakt. Niet gebruiken.
- **Ruis:** willekeurig schuiven met het risico geeft al 24–30, 37–52 en 20–29 starts. Een verschil van 2 tot 4 starts is dus geen bewijs. Dat geldt ook voor de kleine winst van US100 (ronde 75/78) en van lagere doelen (ronde 88).
- **Bovengrens:** zelfs met vooraf weten welke trades winnen (risico ×1,5 of ×0,5) komt 2026 op 49/61, onder de 52. Trades kiezen of wegen binnen dit pakket haalt 85% in 2026 dus niet, met deze grenzen aan het risico.
- **Beperking:** 2023 is alleen leerjaar. EURUSD ontbreekt vanaf augustus 2026.

## Ronde 91 — Doorbouwen op 1.2 met 1 jaar als doel (Claude)

**Nieuw doel van de gebruiker (2026-12-22):** beide fases binnen 1 jaar is goed. Basis is tactiek 1.2 (`Beste trade strategie/Geen haast altijd slagen`).

**Opzet, vastgelegd vóór de test**

- **Startpunt 1.2, 365 dagen:** high 56/61/61/61, x3 46/57/61/20. Alle missers zijn tijd op (x3: 7 in fase 1, 52 in fase 2), 0 accounts verloren. Starts in 2026 lopen van januari t/m februari, tot 1 december.
- **Hefboom:** de rem na verlies (nu ×0,7/0,4/0,25/0,1 onder 99,5/98/96/94) per fase milder, en risico r en r2 0,70/0,85/1,00. Vijf remvormen per fase, samen 225 combinaties. Onderdelen, instap en uitstap blijven gelijk.
- **Kiezen:** met blok-bootstrap op dagresultaten (`o2/p97.cjs`), op slagen binnen 365 dagen bij x3, met hoogstens 1,0% verloren accounts bij high en x3. Bij bijna gelijke uitkomst de zachtste wijziging.
- **Kruiscontrole:** kiezen op dagen uit 2023–2024 en beoordelen op 2025–2026, en andersom.
- **Slagen:** in de echte motor elk jaar minstens 52/61 bij high én x3, nergens slechter dan 1.2, buren ook goed, hoogstens 1% verloren.

**Uitkomst ronde 91: afgewezen**

- **Fout gevonden:** de toevalsgenerator in de oude bootstrapscripts (`p19`–`p37f`) herhaalt zich na circa 14.500 trekkingen. Hersteld in `p37f.cjs` en `p97.cjs`. De eerdere uitkomst verandert nauwelijks: 1.2 haalt binnen 1 jaar 82–83% (high) en 74% (x3), 0,0–0,1% verloren, binnen 2 jaar 95–96% (high). `p97` geeft 79% en 70%, omdat het filter daar al 60 dagen aanloop heeft.
- **Gekozen volgens de regel:** alleen fase 2 iets milder (×0,85/0,6/0,4/0,2). Bootstrap 81/73%, verloren 0,4/0,8%. De kruiscontrole koos steeds andere varianten, met hoogstens 2–3 punten winst.
- **Echte motor, 1 jaar:** high 54/61/61/61, x3 43/59/61/20, tegen 56/61/61/61 en 46/57/61/20 voor 1.2. Slechter in 2023, dus niet overnemen. Milder in fase 1 laat 2026 bij high terugvallen naar 29.
- **Langer dan een jaar (1.2):** binnen 540 dagen high 61/61/61 en x3 49/58/61 (starts 2023, 2024 en begin 2025). Binnen 700 dagen 61/61 bij beide kosten (starts 2023 en 2024). Alle missers waren tijd op.
- **Code:** opties `b1`/`b2` in `o2/p38.cjs`, invoer `o2/p38-ronde91-invoer.txt`.

## Ronde 92 — Extra markt bij 1.2 met 1 jaar als doel (Claude)

**Opzet vooraf:** 1.2 plus één trendmarkt (N96 X24, zelfde regel als BTC): US100, US500, zilver of ETH, gewicht 0,1/0,2/0,35. Slagen: elk jaar ≥52/61 bij high én x3 binnen 1 jaar, nergens slechter dan 1.2, buurgewichten ook goed, hoogstens 1% verloren.

**Uitkomst ronde 92: afgewezen**

| Extra markt (gewicht 0,1 / 0,2 / 0,35) | Zwakste jaar high | Zwakste jaar x3 | 2026 bij x3 |
|---|---|---|---|
| Geen (1.2) | 56 | 20 | 20 |
| US100 | 57 / 50 / 43 | 20 / 20 / 10 | 20 / 20 / 10 |
| US500 | 57 / 56 / 56 | 20 / 12 / 21 | 20 / 12 / 21 |
| Zilver | 56 / 53 / 28 | 21 / 23 / 23 | 21 / 23 / 23 |
| ETH | 53 / 55 / 35 | 20 / 51 / 14 | 20 / 57 / 14 |

- Niemand haalt ≥52 bij high én x3. ETH 0,2 (x3 53/51/61/57) staat alleen: beide buren vallen terug naar 14–20.
- 2026 springt per kleine wijziging tussen 10 en 61. De starts liggen in januari en februari en lopen door dezelfde markt, dus 2026 telt in feite als één waarneming. Niet op afstellen.
- US100 en US500 zijn futures tot 21 oktober 2026 met geschatte kosten.
- Invoer: `o2/p38-ronde92-invoer.txt`.

**Vervolg:** 1.2 blijft de basis voor het 1-jaarsdoel. Open punt is niet de kans op verlies (0%), maar tijd: 2023 en 2026 bij x3. Beoordeel nieuwe ideeën op 365 en 540 dagen, high en x3, met `p37f`/`p97` ernaast.

## Ronde 93 — Patronen herkennen (Claude)

**Vraag van de gebruiker:** kijk in de geschiedenis, herken "dit zag er toen zo uit" en handel daarop.

**Opzet, vastgelegd vóór de test** (`patronen/`, goud en BTC, alleen 2023 en later)

- **Eén meetlat:** instap op de volgende uuropening, stop 2 ATR(48), uitstap na vaste tijd, kosten high en x3 inclusief swap, uitkomst in R. Bij twijfel binnen een balk geldt de stop. Vergelijking met de gemiddelde trade in dezelfde richting in hetzelfde jaar ("extra R"), want goud steeg sterk.
- **A. Gelijkende momenten:** elke 4 uur de vorm van de laatste W uren (24 punten, schaalvrij) vergelijken met alle eerdere momenten waarvan de afloop al bekend was. Voorspelling = gemiddelde afloop van de 50 meest gelijkende min het gemiddelde van alle eerdere momenten. Handelen bij de sterkste 20%, met de grens uit het verleden. W 24/72/240 en looptijd 12/24/72 uur. Hoofdvariant W72, looptijd 24. Placebo: 100 keer willekeurige buren.
- **B. Bekende patronen:** dubbele top/bodem, hoofd-schouders, driehoek, vlag, omhullende kaars, speldkaars, binnenbalk-uitbraak, drie soldaten/kraaien en ster, op H1 en H4, beide richtingen.
- **C. Leren welke patronen werken:** elk kwartaal alleen patronen handelen die tot dan toe minstens 30 keer voorkwamen met t > 1,5 op extra R. Dit is de eerlijke toets van B.
- **Slagen:** extra R positief in elk jaar bij high én x3, en A beter dan 95% van de placebo's of B met t > 3,2 (correctie voor circa 70 toetsen). Alleen dan door naar tactiek 1.2 met het 1-jaarsdoel.

**Uitkomst ronde 93: nog geen bruikbaar patroon, driehoek op de volglijst**

- **A. Gelijkende momenten:**
  - Goud: hoofdvariant (W72, 24 uur) extra R +0,25/−0,24/−0,11/−0,31, slechter dan alle 100 placebo's. Ook de andere vormen falen.
  - BTC W240/24 uur leek goed (+0,18/+0,19/+0,11/+0,22, beter dan 100% van de placebo's), beste van 18. Geen plateau: raster 1 uur later t 0,2, 100 buren t 0,3, venster 200 of 360 uur t −0,2 en −0,7. Toeval.
- **B. Bekende patronen:** 55 toetsen, één met t > 2 en ook één met t < −2. Geen enkele haalt t 3,2. Alleen "driehoek omhoog" op goud H1 (194 trades, extra +0,39/+0,26/+0,09/+0,07, t 1,7) en "omhullend verkoop" op BTC H1 (netto ongeveer 0) zijn elk jaar positief. BTC-driehoek omhoog: +0,34/−0,04/+0,23/+0,09.
- **C. Leren welke patronen werken:** extra R 2024 +0,29 (38 trades), 2025 −0,18 (91), 2026 −0,01 (89). Werkt niet vooruit.
- **Driehoek bij 1.2, 1 jaar (verkennend, viel buiten de vooraf gestelde lat):**

| Variant | high 23/24/25/26 | x3 23/24/25/26 |
|---|---|---|
| 1.2 | 56/61/61/61 | 46/57/61/20 |
| + driehoek goud en BTC 0,3 | 55/61/61/61 | 52/60/61/22 |
| + driehoek goud en BTC 0,5 | 59/61/61/61 | 54/59/61/21 |
| + 10x willekeurig kopen 0,3 (laagste–hoogste) | 54–58 / 58–61 / 61 / 22–61 | 45–54 / 50–57 / 61 / 20–61 |

- Bij x3 is 2023+2024 samen 112 met driehoek, 103 zonder en 95–110 bij willekeurig kopen. Een zwakke aanwijzing, geen bewijs. 2026 bij x3 blijft op 21–23 en springt ook bij willekeurige trades tussen 20 en 61.
- **Besluit:** niet inbouwen. De driehoekregel staat vast in `patronen/bekend.py`. Pas opnieuw beoordelen op nieuwe prijzen na 19 december 2026, zonder de regel aan te passen.
- **Code:** `patronen/` (data, basis, lijken, buren, bekend, toets), `o2/p98.cjs`, optie `pat` in `o2/p38.cjs`. Uitvoer in `patronen/ronde93-*.txt`.

## Ronde 94 — Breed zoeken voor 90 dagen: 5-minutenscalps en regels van internet (Claude)

**Vraag van de gebruiker:** terug naar 1.3 en 90 dagen, super breed denken, ook mini-scalps, ideeën van internet, 85% bewezen met geschiedenis.

**Hoe goed moet het zijn?** Simulatie met dikstaartige dagresultaten en de rem van 1.3: Sharpe 2 → 38%, 3 → 54%, 4 → 68%, 5 → 80% slaagt binnen 90 dagen. 85% vraagt dus een Sharpe van ongeveer 5. Dat kan alleen met veel winstbronnen die niet samen bewegen.

**Opzet, vastgelegd vóór de test** (`scalp/`)

- **Regels met bron:** Londen-uitbraak uit Azië-range met OCO, stop overkant ≤0,6%, 2,5R, break-even 1,5R (mql5 777540); 30-minuten-uitbraak Londen, COMEX en New York en Donchian M15 en RSI-terugveer (mql5 782288); ruiszone-momentum met VWAP-stop (Zarattini, Aziz, Barbon); eerste half uur voorspelt laatste half uur (Gao e.a.); nachtrendement goud (Blose e.a.); volatiliteitsuitbraak vanaf de dagopening (Williams/Crabel); Bollinger-terugveer in Azië.
- **Markten:** goud M5 (MT5, echte spread) als hoofdmarkt. Daarnaast US100, US500, zilver, olie, EURUSD, USDJPY, GBPJPY (M5, geschatte kosten) en BTC (M15/M30).
- **Uitvoering:** per M5-balk, bij twijfel eerst de stop, winstdoel niet op de instapbalk. Kosten high en x3.
- **Kiezen en toetsen:** per soort en markt de beste instelling kiezen op alleen 2023–2024 (hoogste t bij high). Overleven = in 2025 én 2026 positief bij high én x3. Daarna de overlevers samen naast 1.3 in de challenge-toets, 90 dagen, 61 starts per jaar.
- **Winstpercentage:** apart laten zien wat een tactiek met circa 85% winnende trades netto oplevert.

**Uitkomst ronde 94: geen scalp werkt na kosten, 1.3 blijft**

- **Raster:** 1.710 varianten (11 soorten, 9 markten). 90 (5%) positief na hoge kosten en nachtrente. Van 99 gekozen instellingen waren er 27 positief in 2023–2024 en 9 daarvan ook in 2025–2026. RSI- en Bollinger-scalps, openingsuitbraken en het eerste halfuur zijn gemiddeld negatief in kiezen én toetsen.
- **Overlever:** Donchian M15 op goud, alleen koop (N96, 3 ATR): high +0,13/+0,20/+0,53/+0,07R, x3 +0,08/+0,16/+0,49/+0,05R. Lijkt sterk op onderdeel T van 1.3.
- **Londen-uitbraak uit mql5 777540, exacte regels:** high −0,016/+0,111/+0,031/+0,121R, t 1,5 (nog zonder nachtrente, de trade sluit dezelfde dag). Positief, maar veel kleiner dan de maker meldt.
- **Goud in Aziatische uren (01–10u, koop):** high +0,5/+2,4/+6,7/+0,6 bp per nacht, t 1,8; x3 −1,2/+1,0/+5,4/−0,7.
- **Hoog winstpercentage is geen bewijs:** doel 0,15% en stop 1% geeft 86% winnende trades (2.046 trades) en toch −52R.
- **Naast 1.3, 90 dagen** (`o2/p38-ronde94-invoer.txt`):

| Variant | high | x3 |
|---|---|---|
| 1.3 | 25/27/51/26 | 18/25/49/25 |
| + Aziatische uren 0,5 | 25/27/50/28 | 20/25/45/25 |
| + M15-trend 0,3 | 24/29/54/28 | 20/28/46/29 |
| + M15-trend 0,5 | 26/31/49/29 | 19/28/46/26 |
| + beide 0,5 | 29/32/53/22 | 24/29/49/22 |

- Alles binnen de ruis van ronde 90 (±3 tot 5 starts) en geen variant beter in elk jaar bij beide kosten. Niet inbouwen. M15-trend op de volglijst.
- **Meerdere accounts tegelijk** (`scalp/accounts.cjs`): minstens één van vier (1.3, goudtrend, Azië, BTC) slaagt in 30/30/53/36 (high) en 21/28/51/34 (x3). Ook geen 52.
- **Waarom 85% in 90 dagen zo ver weg is:** nodig is een Sharpe van circa 5. Pakket 1.3 per jaar: high 2023: Sharpe 1.3 | 2024: Sharpe 2.1 | 2025: Sharpe 3.1 | 2026: Sharpe 1.3; x3 2023: Sharpe 1.3 | 2024: Sharpe 1.7 | 2025: Sharpe 2.8 | 2026: Sharpe 1.0 (`scalp/sharpe.cjs`).

## Ronde 95 — Mand van crypto's naast 1.3 (Claude)

**Opzet vooraf:** Zarattini, Pagani en Barbon melden Sharpe > 1,5 met Donchian-trend op 20 crypto's. Tien munten die eind 2022 al groot waren (XRP, LTC, ADA, DOGE, DOT, SOL, AVAX, LINK, BNB, BCH; openbare Binance-koersen, `crypto/haal.sh`). Regel exact gelijk aan BTC in 1.3 (N96 X24, 3 ATR, 3 eenheden), geen afstelling. Kosten: FTMO-commissie 0,0325% per kant, spread 5 bp, nachtrente als BTC. Gewicht per munt 0,05/0,1/0,2, alleen koop en beide kanten. Slagen: 90 dagen in elk jaar beter dan 1.3 bij high en x3, buren ook, hoogstens 1% verloren. Ook 1.3 zelf met de echte FTMO-commissie op BTC.

**Uitkomst ronde 95: afgewezen**

| Variant | high | x3 |
|---|---|---|
| 1.3 | 25/27/51/26 | 18/25/49/25 |
| 1.3 met FTMO-commissie op BTC | 24/27/50/26 | 16/25/48/25 |
| + 10 crypto's 0,05 koop | 14/26/49/26 | 11/25/50/26 |
| + 10 crypto's 0,1 koop | 11/29/48/27 | 10/25/45/25 |
| + 10 crypto's 0,2 koop | 15/30/43/29 | 13/28/38/28 |
| + 10 crypto's, beide kanten (0,05/0,1/0,2) | zwakste jaar 16/13/9 | zwakste jaar 10/8/6 |

- De munten bewegen samen met BTC en verliezen in 2023 en 2025. Bij 0,2 gaat 3 tot 5% van de accounts verloren.
- **Kosten BTC:** FTMO rekent 0,0325% per kant (ftmo.com, 25 juli 2025). Ons model rekende minder commissie maar meer spread. Voor 1.3 scheelt dat hooguit 2 starts per jaar (optie `btcF`).
- Koersen staan niet in de repo (circa 60 MB); `bash crypto/haal.sh <map>` haalt ze op, daarna `TVW_ALT=<map>`.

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

- Circa 35 tot 40 instappen per 30 dagen. Onder 94 na 30 dagen is ongewoon slecht en reden om kosten en uitvoering na te kijken.
