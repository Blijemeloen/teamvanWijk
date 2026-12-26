# Team van Wijk – Opening Range Breakout M15

**Concept 1.01 voor XAUUSD. Advies: alleen meekijken.** Geen instelling uit de nieuwe basis- en filterproeven was elk jaar positief bij hogere kosten. De gewenste 208 van 244 starts en 5% per maand zijn niet aangetoond. Geen wijziging aan de actieve tactieken, geen brokerverbinding of echte of demo-orders.

## Wat is gebouwd

Bij het verversen van de branch was inmiddels een afzonderlijke ORB-EA aanwezig in [het kantoor](../../../Cas%20van%20Wijk/kantoor/). Hierop bouwt de nieuwe versie voort. [TVW-ORB.mq5](TVW-ORB.mq5) is de bron van de EA. [build.py](build.py) maakt een nieuwe kantoorkopie met dezelfde EA en het extra onderzoekspaneel in het bestaande ORB-scherm. Er worden geen bestanden in het bronkantoor vervangen. De bestaande ORB-bridge, het brein, medewerkers en livevelden blijven aanwezig. Livevelden vereisen actuele gegevens uit MT5. Zonder valutakoers is een eurobedrag niet betrouwbaar.

De EA neemt de uitersten inclusief wicks van twee gesloten kwartieren, tekent de lijnen en zoekt een strikt slot buiten de range. De eerste tick van een nieuw kwartier roept de controle aan. De bestaande timer kan ook reageren bij vertraging, tot de ingestelde limiet. Een herstart kan gegevens opnieuw uit de brokerhistorie lezen. Eén positie per sessie als uitgangspunt. De verkoopstop ligt op de bovenkant, de koopstop op de onderkant. A/B/C zijn $10/$15/$20 per ounce. D is 1R. De EA rekent prijsafstanden apart van brokerpunten en tickgrootte. Bij afwijkende fills kan de afstand tot het vooraf geplaatste doel veranderen.

Nieuw in de conceptkopie: buiten de tester maximaal 0,90%, reserve voor slippage aan beide kanten, gemeten of opgegeven commissie vereist bij demo, blokkade bij een andere grafiek dan het handelssymbool, een open order of onbekend stoprisico. Bestaand en gepland stoprisico tellen mee voor de terugvalgrens. De werkelijke uitvoering kan bij een koerssprong slechter zijn. 1% blijft alleen een onderzoeksscenario. De algemene kantoorbrug hanteert een andere RR-poort dan de aparte EA. Rondes 182–184 vervangen daarom de eerdere selectie en de Europese tijdzone-aanname uit rondes 180–181.

## Resultaten

[Standaard sessies](standard.csv), lokale opening, 1R, 0,25%, maximaal 15% spread ten opzichte van de stopafstand. De sessie bepaalt wanneer instappen mag. Stop en doel blijven daarna gelden. Elk schema is een zelfstandig experiment op $10.000 met theoretische positiegrootte, zonder stillegging. Geen optelsom over sessies.

| Sessie | Trades | Gemiddelde maand | Geschatte terugval | Winstfactor |
|---|---:|---:|---:|---:|
| Tokio 09.00–17.00 | 1004 | −0,42% | 19,42% | 0,84 |
| Londen 08.00–16.30 | 1006 | −0,35% | 17,14% | 0,87 |
| New York 08.00–17.00 | 966 | −0,38% | 19,20% | 0,85 |
| New York 09.30–16.00 | 893 | −0,12% | 10,81% | 0,94 |

Aandelenopening 09.30: 50,84% winnaars, netto −$599,06, gemiddeld +$22,63 per winnaar en −$24,77 per verliezer. Verwachting −$0,67 per trade. Sharpe −0,42. Langste verliesreeks zeven. Beste maand september 2025 +2,05%, slechtste september 2026 −2,35%. 27 van 48 maanden negatief en 0 vanaf 5%. Jaarresultaat 2023 −1,93%, 2024 −1,44%, 2025 −0,21%, 2026 −2,54% tot 18 december. Januari 2023 en december 2026 zijn onvolledig.

- [Standaard challenge](standard-prop.csv) apart per sessie en risico, 0,25/0,50/0,90%. Overal 0/244, 244 tijdoverschrijdingen en geen gemeten grensuitval. [Extra challenge](prop.csv) met vier uur instaptijd en 2R bij 09.30 en 0,90% gaf 3/244 in 2025 en 241 keer tijd op. In drie overlappende vervolgvensters van 90 dagen geen uitval met of zonder maandelijkse afroming boven het startsaldo. Dat is onvoldoende bewijs voor accountbehoud. Bij de aparte 15%-toets geen geslaagde starts.
- [Vergelijking](compare.txt) opnieuw gedraaid met de eigen portefeuillemotor, inclusief BTC. Tactiek 1.1 scoort 118/244, 1.2 scoort 116/244. Verschillende uitvoeringsmodellen. [Eerder projectonderzoek](../../../Cas%20van%20Wijk/onderzoek/orb/RAPPORT.md) onderzocht ook 2007–2026 en de combinatie met 1.3. Een eigen nieuw resultaat met 20 jaar data claimen we hier niet.
- [Basis](base.csv) 900 reeksen. Vier uur instaptijd met −30/0/+30 minuten vanaf elke opening. 8 dollarafstanden, 5 RR-doelen, 1× range of 1× gemiddelde true range over 14 gesloten M15. Vijf risiconiveaus. [Extra](extras.csv) 380 reeksen, inclusief EMA, ATR, volume, range, spread, slotafstand, H1/H4, retest, beheer en tweede kans. Tweede kans alleen bij 1R na stop, terugkeer binnen de range en tegengestelde uitbraak. Dit is strenger dan de optionele tweede entry in de EA. Bij 09.30 en 0,50% van −$917,61 naar −$884,76. Overige filters vooral rond 2R. Geen promotie. Het nieuwsbestand ontbreekt hier. De [eerdere nieuwstoets](../../../Cas%20van%20Wijk/onderzoek/orb/uitkomst/filters.csv) gaf −0,010R verschil in de testperiode met onvolledige kalender. De EA gebruikt de MT5-agenda waar beschikbaar.
- [Echte ticks](ticks.csv) 300 reeksen, 168.904.918 bied/laatticks oktober 2019–december 2022 zonder januari 2020. Eigen vieruursproef met tijdsluiting en werkelijke spread. Alleen complete kwartierroosters binnen maandbestanden, zonder aanvulling over maandgrenzen. NYSE 1R 0,50% 717 trades en gemiddeld −0,70% per maand. Andere bron en uitstap. Niet aan de recente curve geplakt.
- [Brein](diagnose.csv) registreert 7.190 uitbraakgebeurtenissen voor de vier hoofdopeningen, incl. latere uitbraken. Fake betekent stop vóór doel of tijdsluiting bij 1R. MFE en MAE in R tot de uitgang, volgorde binnen een M5 is onzeker. [Walk-forward](folds.csv) leert vanaf 2023 op eerdere afgesloten transacties en test op 2024, 2025 en 2026 achtereenvolgens het weglaten van de slechtste weekdag, beste richting en gunstigste helft van de rangebreedtes. Geen van de 24 regels positief in alle drie volgende jaren. 2026 was al bekend uit eerder onderzoek. [Monte Carlo](monte.csv) 2.000 circulaire bloksteekproeven van vijf trades per sessie en RR bij 0,50%. NYSE 1R eindigde 75,8% in verlies. Dit is gevoeligheidsanalyse op historische trades. Geen onafhankelijke marktvoorspelling.

## Uitvoering en beperkingen

MT5-export van 3 januari 2023 tot 18 december 2026. Servertijd New York +7 volgens stratG. Lokale opening via zoneinfo. [Controle](coverage.json) 93.765 van 93.792 kwartieren volledig uit drie M5, alle overlappende OHLC exact gelijk. 27 onvolledige kwartieren niet aangevuld. Bij ontbrekende opening of signaalbalk vervalt de kans. In de 12 basisroosters 133 ontbrekende openingen, 47 onderbrekingen. In de lotproef 131.522 van 281.338 M5 binnen een positie, andere balken kunnen nog dienen voor indicatoren en signalen. Onderbrekingen inclusief dagsluiting en weekenden tellen mee in gapTrades.

Instap volgende M5-open als schatting van eerste tick. Hoge kosten volgens engP/mkt, spread maximaal van 8 punten en balkspread maal 1,6 met 0,01 per punt, 0,006% slip op instap, stop en tijdsluiting, commissie ineens 0,0048%, swaps per kalendernacht long 0,02% en short 0,005% met twee extra nachten bij donderdag. Geen geverifieerde individuele brokertarieven. Balkspread is geen gegarandeerde openingsquote. Bij dubbele treffer stop eerst (413 basisgevallen), twaalf eindafrekeningen. Cijfers per maand op sluiting, Sharpe op maandbasis geannualiseerd met nul referentierente. ddPct schat vanaf eerdere gesloten toppen tot ongunstigste open stand. [Equitycontrole](equity.csv) gebruikt ook gunstige intrabar toppen vóór dalen, 1 oz-stap tot 100 oz, bij 0,25%. NYSE met voorafgaande 5%-rem nog 209 transacties, −$192,51 en circa 4,99% terugval. De rem kan langdurig blokkeren. Geen garantie tegen gaps.

Challengeproef op de afzonderlijke kandidaatstromen, 61 gespreide starts per jaar, 10% en 5%, vier instapdagen per fase, tweede fase vanaf volgende UTC-dag, samen 90 dagen. Afbouw bij 0,5/2/4/6% onder start, hele ounces, maximaal 100 oz. 5% dagverlies en 10% totaal worden benaderd via ongunstigste beweging per positie. Open trades over de deadline worden niet bijgeteld. De simulatie gebruikt geen volledige intraday rekeninghistorie rond middernacht en hergebruikt de eerder bepaalde handelssignalen. Consistentie hier als beste winstdag maximaal 15% van nettowinst bij faseafsluiting. De EA gebruikt een intraday instaprem. Geen officiële FTMO-certificering.

## Reproduceren

Vanuit deze map in de volledige branch. Python 3.11+, pandas 2.2, numpy, httpx, DuckDB voor ticks, Node 22+, Playwright, Chromium en g++ C++20. De lokale bestanden en SQLite-database worden uitgesloten van Git. Voor de oorspronkelijke tickproef zijn de bestaande lokale lab2772, lab2773 en lab2775/prices22 nodig. Herkomst volgens het project CarlosSilva1/xauusd-ticks, CC BY 4.0. Geen ruwe prijzen, rekeninggegevens of afhankelijke pakketten meegeleverd.

```sh
python ticks.py /workspace && python stats.py ticks
for run in base extras standard; do python orb.py "$run" && python stats.py "$run"; done
TVW_THUIS="$PWD/local-brain" python review.py
python audit.py
sh compare.sh > compare.txt
python build.py local-office
node panel-test.cjs local-office
python office-test.py local-office
python replay.py local-office /workspace/lab2772
```

Gebruik voor build.py een nieuwe map. De kopie bevat START.cmd en de aanvullende gegevens in het bestaande ORB-scherm. review.py gebruikt bedrijf.brein en bewaart onbevestigde kennis apart. Het dashboard toont een momentopname van die proeven en de bestaande livevelden. Het paneel telt 1.580 basis-, aanvullende en tickreeksen, de 20 standaardcontroles staan apart. De kantoortest met nagebootste brug slaagde op alle 14 onderdelen, waaronder livevelden, grafiek, dossier, medewerkers, brein en telefoonformaat. Het extra paneel is afzonderlijk op alle vier sessies getest.

De C++-adapter draait de vertaalde EA op februari en maart 2020 zonder broker. 143 afgesloten proeftransacties in nagebootste demo, nul bij meekijken, onbekende commissie, echte rekening, nieuwsblokkade en te hoog risico. Dit test de toestemmingslogica. Er is hier geen MetaEditor-compilatie, native Strategietester of echte demobevestiging. De twee extra blokkades voor open orders en ontbrekend stoprisico zijn in broncode gecontroleerd, niet met een echte rekening. Alleen meekijken blijft aan.
