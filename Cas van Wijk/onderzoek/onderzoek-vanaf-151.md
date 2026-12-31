# Onderzoek vanaf ronde 151 (vervolg op `onderzoek-vanaf-149.md`)

## Ronde 151: cijfers en nieuws als extra informatie voor het privéaccount (Claude, 27 december 2026)

**Vraag van Cas:** "Kijk anders naar Quantitative and qualitative data." Cijfers dus (posities, funding, angstmeter) én tekst (nieuws, stemming, taal van de Fed). Doel blijft: echt 5% per maand, 2016 tot en met 2026, geen verliesjaar, val rond 30%.

**Uitgangspunt.** De rekening van ronde 150: sweep op bitcoin en ether, goudtrend en zwak slot op vier Amerikaanse indexen (2 : 1 : 1, index samen hoogstens 2 keer het vermogen). Bij 30% val 5,2% per maand, slechtste jaar +8%. Zwak punt: weinig ruimte als het tegenvalt.

**Al getest en niet opnieuw:** Fear & Greed en netwerkcijfers als aan/uit voor bitcoin (107, 116, 124–126), Wikipedia-bezoek (116), wereldrisico (GPR), beleidsonzekerheid en rente voor de goudtrend van de robot (96, 97), weekposities van grote handelaren (115), nieuws in de eerste seconden (109), rentebesluiten (125). Nieuw is hier: de toon van nieuwsteksten, en informatie als weging van de drie bronnen van ronde 150.

**Geen AI die oud nieuws beoordeelt.** Een taalmodel weet hoe het afliep met bitcoin in 2020 en 2022; zo'n test lijkt altijd goed ([Glasserman en Lin](https://arxiv.org/abs/2309.17322), [Lookahead Bias in Large Language Models](https://arxiv.org/pdf/2612.05165)). Daarom vaste woordenlijsten en krantenindexen. De AI-labels die bij de koppen zitten gebruik ik niet.

### Bronnen

| Bron | Soort | Vanaf | Wanneer bekend |
|---|---|---|---|
| 59.250 nieuwskoppen over bitcoin ([Hugging Face](https://huggingface.co/datasets/HiyawErtiro/bitcoin-news-sentiments-latest)) tot 13 juli 2026 | tekst | 2013 | koppen tot en met de dag ervoor (UTC) |
| Nieuwstoon van 24 Amerikaanse kranten ([San Francisco Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/daily-news-sentiment-index/)) | tekst | 1980 | stand van de laatste zondag, vanaf dinsdag |
| Onzekerheid in kranten ([Economic Policy Uncertainty](https://www.policyuncertainty.com/)) | tekst | 1985 | 2 dagen later |
| Verklaringen van de Fed ([federalreserve.gov](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)) | tekst | 2006 | de dag erna |
| Fear & Greed voor bitcoin ([alternative.me](https://alternative.me/crypto/fear-and-greed-index/)) | stemming | feb 2018 | de dag erna |
| Open posities en lang/kort-verhouding, Binance-futures (`prive/posities.py`) | cijfers | sep 2020 (ether dec 2021) | per uur |
| Funding van Binance (`prive/rente.py`) | cijfers | sep 2019 | per 8 uur |
| Angstmeter VIX en VIX3M (CBOE) | cijfers | 1990 / 2009 | slot van de dag ervoor |

Niet bruikbaar: enquête van AAII (weigert), NAAIM (sinds augustus 2026 alleen nog betaald of drie maanden later), CNN Fear & Greed (weigert).

### Zo wordt gemeten

Elke bron van winst houdt al zijn trades. Alleen de inzet verandert: **1,5 keer als het signaal gunstig staat, 0,5 keer als het ongunstig staat, 1 keer als het ontbreekt.** Gunstig staat hieronder vooraf vast. "Normaal" is steeds het eigen verleden, nooit de toekomst.

**Sweep op bitcoin en ether** (kiezen op 2016–2018 en 2019–2021)
- *N1 toon van de koppen:* 7 dagen tegen 90 dagen. Vooraf geen richting te noemen (goed nieuws mee, of juist instappen bij slecht nieuws), dus beide kanten, elk met de dubbele eis.
- *N2 hoeveelheid nieuws:* koppen in 3 dagen tegen het gemiddelde van 90 dagen; meer nieuws = grotere bewegingen = gunstig.
- *N3 Fear & Greed:* tegen zijn gemiddelde van 30 dagen, beide kanten (kiezen op 2018–2019 en 2020–2021).
- *K1 open posities:* gedaald van de sweepkaars tot de instap = er zijn echt posities weggeveegd = gunstig.
- *K2 de menigte:* bij koop gunstig als minder rekeningen dan normaal (30 dagen) lang zitten, bij verkoop andersom.
- *K3 funding:* bij koop gunstig als de funding van de laatste dag lager is dan het gemiddelde van 30 dagen, bij verkoop andersom (kiezen op 2020 en 2021).
- K1 en K2 bestaan pas sinds september 2020: kiezen op september 2020 – februari 2022 en maart 2022 – augustus 2023, controle op september 2023 – november 2026.

**Zwak slot op indexen** (kiezen op 2007–2015 en 2016–2021)
- *N4 nieuwstoon* somberder dan zijn middelste waarde van een jaar = gunstig (sombere kranten drukken de koers even en dat trekt bij: Tetlock 2007, Garcia 2013).
- *N5 onzekerheid* van 7 dagen boven de middelste waarde van een jaar = gunstig.
- *K4 VIX* boven zijn middelste waarde van een jaar = gunstig (terugveren levert meer op als iedereen bang is: Nagel 2012).
- *K5 VIX gedeeld door VIX3M* boven zijn middelste waarde van een jaar = gunstig (kiezen op 2010–2015 en 2016–2021).

**Goudtrend** (kiezen op 2007–2015 en 2016–2021)
- *N6 nieuwstoon* van 7 dagen lager dan die van 60 dagen = gunstig (goud als vluchthaven).
- *N7 taal van de Fed:* de nieuwste verklaring is soepeler dan de vorige = gunstig, strenger = ongunstig. Telling: per zin woorden als "increase, strong, elevated" tegen "decline, weak, moderate" bij woorden als "inflation, growth, employment".

**Los als eigen bron**
- *N8* de vier indexen alleen lang als de nieuwstoon boven zijn gemiddelde van 60 dagen staat. *N9* goud lang na een soepeler verklaring van de Fed, tot de volgende.

**Samen:** per bron van winst één meter, het gemiddelde van zijn signalen met een vaste richting (sweep N2, K1, K2, K3; zwak slot N4, N5, K4, K5; goud N6, N7). Inzet 1 + 0,5 × het gemiddelde.

### Eisen, vooraf

1. *Op de oude jaren:* de Sharpe van die bron is met weging beter dan zonder in allebei de helften, én beter dan 95% van 500 keer hetzelfde signaal op een willekeurig ander moment (N1 en N3: 97,5%), én de hele rekening verdient bij 30% val meer per maand. N8 en N9: Sharpe minstens 0,5 in beide helften en beter dan 95%.
2. *Eén controle op de latere jaren* voor wat slaagt: Sharpe van die bron weer beter, beter dan 80% van 500 willekeurige momenten, de hele rekening bij 30% val beter, en geen verliesjaar.
3. 19 proeven: door toeval komt er ongeveer één door de eerste eis. Daarom telt alleen wat ook de controle haalt. Buren (andere aantallen dagen) laat ik zien, maar kies ik niet.

### Uitkomst op de oude jaren: 1 van de 19 haalt de eis

Sharpe van de bron zonder → met weging. "Toeval" = beter dan zoveel procent van 500 keer hetzelfde signaal op een willekeurig ander moment (eis 95, bij N1 en N3 97,5). Laatste kolom: de hele rekening per maand bij 30% val in de jaren waarop gekozen is.

| Signaal | Helft 1 | Helft 2 | Toeval | Rekening per maand |
|---|---|---|---|---|
| N1 toon van de koppen mee | 2,40 → 2,23 | 1,62 → 1,31 | 0 | 6,2 → 5,2 |
| **N1 tegen de toon van de koppen in** | **2,40 → 2,48** | **1,62 → 1,89** | **100** | **6,2 → 6,8** |
| N2 veel nieuws | 2,40 → 2,42 | 1,62 → 1,37 | 20 | 6,2 → 5,9 |
| N3 Fear & Greed mee | 1,53 → 1,46 | 1,54 → 1,34 | 22 | 5,0 → 4,5 |
| N3 tegen Fear & Greed in | 1,53 → 1,56 | 1,54 → 1,72 | 85 | 5,0 → 5,3 |
| K1 open posities gedaald | 1,53 → 1,41 | 1,08 → 1,08 | 33 | 3,7 → 3,9 |
| K2 menigte aan de andere kant | 1,53 → 1,52 | 1,08 → 1,06 | 52 | 3,7 → 3,3 |
| K3 funding aan de goede kant | 1,74 → 1,74 | 1,32 → 1,63 | 79 | 5,9 → 6,6 |
| Meter sweep (N2, K1, K2, K3) | 2,40 → 2,42 | 1,62 → 1,53 | 45 | 6,2 → 6,1 |
| N4 sombere kranten, zwak slot | 0,63 → 0,40 | 0,91 → 0,83 | 20 | 6,2 → 5,9 |
| N5 onzekerheid, zwak slot | 0,63 → 0,42 | 0,91 → 0,69 | 8 | 6,2 → 5,9 |
| K4 VIX hoog, zwak slot | 0,63 → 0,47 | 0,91 → 0,74 | 24 | 6,2 → 6,1 |
| K5 VIX tegen VIX3M, zwak slot | 0,57 → 0,43 | 0,91 → 0,87 | 43 | 6,2 → 6,1 |
| Meter zwak slot (N4, N5, K4, K5) | 0,63 → 0,45 | 0,91 → 0,82 | 11 | 6,2 → 6,1 |
| N6 nieuwstoon daalt, goud | 0,45 → 0,46 | 0,32 → 0,28 | 64 | 6,2 → 5,3 |
| N7 taal van de Fed soepeler, goud | 0,45 → 0,26 | 0,32 → 0,12 | 10 | 6,2 → 5,8 |
| Meter goud (N6, N7) | 0,45 → 0,39 | 0,32 → 0,21 | 27 | 6,2 → 5,6 |
| N8 indexen lang bij goede nieuwstoon | los 0,08 | los 0,40 | 62 | eis 0,5 en 0,5 |
| N9 goud lang na soepeler Fed | los −0,02 | los 0,36 | 62 | eis 0,5 en 0,5 |

**N1 nagekeken voor de controle** (alleen 2016–2021): instappen tegen de toon in, dus kopen bij sombere koppen en verkopen bij juichende koppen. Alle buren zijn ook beter dan zonder (3 of 14 dagen, tegen 60 of 180 dagen: samen 2,04 tot 2,19 tegen 1,94), één tot drie dagen later nieuws ook (2,06 tot 2,17). Een deel is gewoon de koers: dezelfde regel op de koers van de laatste week in plaats van nieuws geeft 2,08. Nieuws én koers gunstig: 301 trades, gemiddeld +1,41R; allebei ongunstig: 526 trades, +0,56R. Wel wisselend: bij ether kopen was het andersom (+0,76R tegen +1,58R).

### De ene controle op 2022–2026: N1 valt af

| | Zonder | Met N1 | Eis |
|---|---|---|---|
| Sharpe van de sweep | 0,98 | **0,86** | beter |
| Beter dan willekeurige momenten | – | 16% | 80% |
| Rekening per maand bij 30% val | 4,8% | **4,0%** | beter |

**Conclusie ronde 151: cijfers en nieuws maken het privéaccount niet beter.** Van de 19 signalen kwam er één door de oude jaren, precies wat je door toeval verwacht, en die hield geen stand. Er verandert niets aan de tactiek.

*Werkt de meting zelf?* Ja. Een signaal dat de uitkomst al kent brengt de sweep van 1,94 naar 2,77, zwak slot van 0,91 naar 2,53 en goud van 0,32 naar 4,27; omgekeerd zakken ze naar 0,91, −0,60 en −4,68. Zonder signaal is alles gelijk aan ronde 150.

*Beperkingen.* De koppen zijn van één verzamelaar, die begin 2024 van bron wisselde en op 13 juli 2026 stopt; de woordenlijst is simpel (een kop als "ETF approved" telt als goed, ironie niet). Een taalmodel leest beter, maar is op oud nieuws niet eerlijk te toetsen. Dat kan alleen vooruit: vanaf nu elke dag de koppen laten beoordelen en over een jaar kijken.

**Narekenen** (map met de koppelingen van ronde 150 in `TVW_DATA`, plus `nieuws/` en `pos/`):

```
python3 prive/nieuws.py haal <TVW_DATA>/nieuws      # koppen, kranten, onzekerheid, Fear & Greed, VIX, Fed-verklaringen
python3 prive/posities.py <TVW_DATA>/pos            # open posities per uur
python3 prive/weging.py kies                        # tabel op de oude jaren
python3 prive/weging.py uitleg                      # waar komt N1 vandaan
python3 prive/weging.py controle N1tegen:7          # de ene controle
```

## Ronde 152: de derde bron (zwak slot) in zeven andere landen (Claude, 27 december 2026)

**Waarom.** Ronde 151 leverde niets op, en meer spreiding is de enige andere weg naar meer winst bij dezelfde val. Zwak slot (kopen vlak voor het slot als de koers onderin de dag staat, verkopen bovenin) werkt op vier Amerikaanse indexen, maar die bewegen bijna gelijk. Dezelfde regel is nog nooit getest op de beurzen van andere landen. Dat is meteen een eerlijke proef op de regel zelf. In de literatuur werkt hij op aandelenfondsen van veel landen ([Pandey en Joshi 2023](https://arxiv.org/abs/2306.12434), [Quantpedia 2026](https://quantpedia.com/buy-the-panic-skip-the-euphoria-the-internal-bar-strength-effect-thirteen-years-later-2013-2026/)).

**De regel** is precies die van `prive/zwakslot.py`: koop onder 0,20, verkoop boven 0,80, vijf minuten voor het slot van de eigen beurs, grootte 1% dagbeweging per index, geen stop. Alleen de tijden zijn anders:

| Index | Dag vanaf | Handelen om | Tijdzone |
|---|---|---|---|
| GER40, FRA40, EU50 | 9.00 | 17.25 | Berlijn |
| UK100 | 8.00 | 16.25 | Londen |
| JP225 | 9.00 | 14.55 (vanaf 5 november 2024: 15.25) | Tokio |
| AUS200 | 10.00 | 15.55 | Sydney |
| HK50 | 9.30 | 15.55 | Hongkong |

Kosten per index zoals in `breed/markt.py`, rente 5,8% per jaar zoals bij de Amerikaanse.

**Drie mandjes, elk even zwaar:** alle zeven, Europa (vier), Azië (drie).

**Eisen, vooraf.** *Kiezen op 2007–2015 en 2016–2021:* (1) Sharpe van het mandje minstens 0,3 in allebei de helften, met open trades elke dag meegeteld; (2) half Amerika en half het nieuwe mandje is in allebei de helften beter dan alleen Amerika; (3) de hele rekening verdient op 2016–2021 bij 30% val meer. Slagen er meer, dan gaat het grootste mandje door. *Eén controle op 2022–2026:* Sharpe van het mandje minstens 0,2, de hele rekening bij 30% val beter, geen verliesjaar. Geen losse landen uitkiezen.

### Uitkomst ronde 152: in andere landen werkt zwak slot niet, afgewezen

| Mandje | Sharpe 2007–2015 | Sharpe 2016–2021 | Samen met Amerika (half om half) | Rekening 2016–2021 bij 30% val |
|---|---|---|---|---|
| Amerika (vier, zoals nu) | 0,63 | 0,91 | – | 6,1% per maand |
| Alle zeven andere | **−0,24** | **−0,34** | 0,31 / 0,43 | 4,8% |
| Europa (vier) | −0,22 | −0,41 | 0,23 / 0,26 | 4,8% |
| Azië (drie) | −0,15 | −0,05 | 0,42 / 0,61 | 4,8% |

Eis: 0,3 in allebei de helften en beter dan alleen Amerika. Geen enkel mandje komt in de buurt, dus 2022–2026 is niet geopend. Los heeft alleen Japan een kleine plus (0,21 en 0,13). Amerika is na de aanpassing van `zwakslot.py` precies gelijk gebleven aan ronde 150.

**Wat dit zegt over de derde bron.** Hij werkt alleen in Amerika. Een mogelijke reden is dat daar veel fondsen vlak voor het slot moeten handelen en dat de dag er echt eindigt; in Europa gaat New York nog 4,5 uur door. Dat is een uitleg achteraf. Reken dus met minder zekerheid.

### B (plan, vastgelegd vóór het meten): gaat het om de klok van New York?

Na uitkomst A gelezen: [Quantpedia (oktober 2026)](https://quantpedia.com/buy-the-panic-skip-the-euphoria-the-internal-bar-strength-effect-thirteen-years-later-2013-2026/) deed de regel over op vijftien fondsen van landen, met de jaren na mei 2013 als eerlijke proef. Kopen op een zwak slot bleef werken (Sharpe 1,11, elk fonds in de plus), verkopen op een sterk slot niet meer. Zonder kosten. Die fondsen handelen allemaal in New York en sluiten dus op New Yorkse tijd, ook die van Duitsland en Japan. In A gebruikte ik het slot van elk land zelf.

*Proef:* precies dezelfde regel op GER40, UK100, FRA40, EU50, JP225 en AUS200, maar met de dag van New York (9.30 uur, handelen om 15.55 uur). HK50 heeft op dat uur geen koers. Kosten twee keer zo hoog, want de spread is buiten de eigen beurstijd groter. Eén mandje van zes, dezelfde drie eisen als bij A en dezelfde ene controle.

**Uitkomst B: afgewezen.** Sharpe 0,20 (2007–2015) en −0,02 (2016–2021), eis 0,3. Samen met Amerika 0,48 / 0,51 in plaats van 0,63 / 0,91, en de rekening 4,9 in plaats van 6,1% per maand. De samenhang met Amerika is +0,68 per week, dus het spreidt ook nauwelijks. Wel is het op de klok van New York in tien van de twaalf vergelijkingen beter dan op de eigen klok, ondanks dubbele kosten (Duitsland −0,16 → +0,38, Japan 0,13 → 0,49): de uitleg klopt deels, maar er valt niet mee te verdienen. 2022–2026 is niet geopend.

### Wat blijft er over als de voordelen in het echt kleiner zijn? (`drie.py watals`)

Zelfde trades en zelfde schommelingen, alleen het gemiddelde voordeel kleiner. Bekend uit onderzoek naar 97 gepubliceerde tactieken: buiten de test is de winst gemiddeld 26% lager, na publicatie 58% lager ([McLean en Pontiff, samenvatting CFA Institute](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary)). Zonder lots, 0,58% risico:

| Voordeel | Per maand | Diepste val | Verliesjaren 2016–2026 | Kans op een verliesjaar (geloot) |
|---|---|---|---|---|
| Zoals in de test | 5,2% | −30% | geen | 6% |
| Driekwart | 3,6% | −40% | 2018 −9, 2022 −13 | 16% |
| De helft | 2,0% | −59% | 2018, 2021, 2022 en 2024 | 30% |
| Een kwart | 0,4% | −78% | vijf | 47% |
| Alleen zwak slot zonder voordeel | 4,3% | −36% | 2018 −4, 2022 −7 | 11% |
| Zwak slot zo slecht als in andere landen | 3,9% | −39% | 2018 −8, 2022 −12 | 14% |
| Zonder zwak slot (ronde 149) | 4,3% | −36% | geen (2022 +1) | 10% |

- De derde bron mag erin blijven: werkt hij niet, dan is de rekening ongeveer gelijk aan die zonder.
- De sweep draagt het meeste: met de helft daarvan 2,9% per maand.
- **Voorzichtig beginnen helpt meer dan elk filter.** Risico 0,30% geeft in de test 3,0% per maand met 17% val, en met het halve voordeel 1,3% met 33% val in plaats van 59%.

**Afronden op lots.** Zonder afronden is 2022 bij elk risico +5 tot +6% en 2018 +4 tot +5%. Met 10.000 dollar en hele lots schuift 2022 tussen −7% (risico 0,40%), −4% (0,30%), +2% (0,49%) en +12% (0,58%); met 25.000 dollar is het +6 of +7%. "Geen verliesjaar" is op 10.000 dollar dus deels geluk met afronden.

**Meelopen op papier kan zonder pc, VPS of broker.** De openbare map van Binance heeft elke dag nieuwe koersen van bitcoin en ether (4 uur), goud (XAUUSDT, 5 minuten, sinds 11 december 2025) en de Amerikaanse indexen via SPYUSDT en QQQUSDT (sinds 6 april 2026) en IWMUSDT (sinds 8 juni 2026); US30 ontbreekt. Niets gebouwd: dat wacht op een ja van Cas.

**Conclusie.** Rondes 150 tot en met 152 leveren één verbetering op (zwak slot op Amerikaanse indexen, van 3,7 naar 5,2% per maand bij 30% val in de test). Negentien signalen uit cijfers en nieuws en vier mandjes met andere landen vielen af. Oude koersen geven geen nieuw bewijs meer: alleen vooruit testen kan nog laten zien hoeveel van het voordeel echt is.

```
python3 prive/zwakslot.py <npz> <TVW_DATA>/slot.npz   # Amerika, ongewijzigd
python3 prive/landen.py kies                          # ronde 152 A
python3 prive/landen.py newyork                       # ronde 152 B
python3 prive/drie.py watals                          # kleinere voordelen
```

## Ronde 153: Funded houden met de twee winstbronnen van het privéaccount (Claude, 27 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van Funded houden." Doel: 3 tot 4% per maand, hoogstens 1% kans om de rekening te verliezen.

**Waarom dit.** Ronde 141 en 143: meer risico, een andere verdeling of een mildere rem helpt niet; funded staat stil in jaren zonder trend in goud en bitcoin. Daar helpt alleen een winstbron die dan wél verdient. Ronde 149 en 150 vonden er twee: de sweep op bitcoin en ether (4 uur, break-even) en zwak slot op vier Amerikaanse indexen. Die zijn nooit op funded gemeten.

**Plan, vastgelegd vóór de uitkomst.** De echte code van TVW-Plus 1.41 handelt zoals altijd; de extra trades lopen op hetzelfde saldo mee, zodat rem, plafond, daggrens en uitbetalen alles samen zien.
- *Regels van de bronnen:* niets veranderd, behalve wat FTMO vraagt: vrijdag alles dicht (sweep 23 uur servertijd, zwak slot 15.55 uur New York, geen instap op vrijdag bij zwak slot en in het weekend bij de sweep).
- *Kosten:* bitcoin 7 bp en ether 10 bp heen en terug plus 2 bp glijden per kant, nachtrente 8,3 bp (30% per jaar) zoals bij FTMO; indexen zoals in ronde 150.
- *Grootte:* bedrag vast bij de instap, keer de rem van de robot. Sweep: s% per trade, dagelijks plafond van 2 keer s per munt. Zwak slot: z% van het saldo per gewone dagbeweging van de vier samen. Hele lots tegen de prijs van nu (0,01 bitcoin, 0,1 ether, 0,01 lot index).
- *Negen versies:* S1 (s 0,15), S2 (s 0,30), Z1 (z 0,20), Z2 (z 0,40), SZ11, SZ22, en zonder het Azië-deel A0, A0SZ11, A0SZ22.
- *Kiezen op 2018–2022* (vier klokken, 31 starts per jaar en klok, een jaar per start, 10.000 dollar, lots van nu): hoogste opbrengst met hoogstens 1% kwijt en slechtste dag niet onder −4%.
- *Overnemen alleen als* de gekozen versie op 2023–2026 hoogstens 1% kwijtraakt, minstens 20% meer opbrengt dan nu, het zwakste jaar niet lager is, een jaar zonder uitbetaling niet vaker voorkomt, en hij met dubbele kosten in beide perioden nog meer opbrengt dan nu.
- *Niet blind:* de sweep is gekozen op 2016–2021 en gecontroleerd op 2022–2026, zwak slot op 2007–2021 en 2022–2026. De bronnen zelf kennen dus beide perioden; alleen hun werking op funded is nieuw. Een echte bevestiging kan alleen een demo geven.

**Aanpassing, vastgelegd na de losse bronnen en vóór elke uitkomst op een rekening.** Vrijdag sluiten brengt de sweep van gemiddeld +0,47/+0,44R naar +0,11/+0,13R per trade (bitcoin/ether): de grote winnaars lopen weken. Nagelezen: FTMO vraagt sinds 11 oktober 2026 alleen nog om te sluiten voor een pauze van meer dan 2 uur (ftmo.com/en/faq/can-i-hold-positions-overnight-or-over-the-weekend), en BTCUSD en ETHUSD handelen daar ook zaterdag en zondag met een pauze van hoogstens 1 uur en 10 minuten (bestprops.com, proea.app). De sweep blijft daarom in alle negen versies het weekend open. Uitbetalen vraagt dat alles dicht is: staat er een sweep open, dan betaalt hij alleen uit als er minstens 2% te halen is en sluit hij de sweep dan. Zwak slot gaat wel elke vrijdag dicht.

### Ronde 153 B: helpt de nieuwe informatie uit de databank? (plan, vóór de uitkomst)

`../databank/` heeft nu 58 reeksen. Tien daarvan zijn nog nooit als weging getest. Zelfde proef en zelfde eisen als ronde 151 (1,5 / 0,5 keer de inzet; beter in beide helften, beter dan 95% van 500 verschoven momenten, rekening beter; daarna één controle op 2022–2026). Een getal telt pas mee vanaf de dag dat het bekend was. "Hoog" = boven de middelste waarde van een jaar.
- *Zwak slot:* D1 VVIX hoog = gunstig; D2 aandelen bewegen samen (COR1M) hoog = gunstig; D3 SKEW laag = gunstig; D4 kas van de overheid in 20 beursdagen gedaald = gunstig (er komt geld in de markt).
- *Goudtrend:* D5 onrust in olie (OVX) hoog = gunstig; D6 bezit van de Fed gegroeid in 13 weken = gunstig; D7 kas van de overheid gedaald = gunstig; D8 laatste veiling van 10 jaar minder gevraagd dan het gemiddelde van de twaalf ervoor = gunstig.
- *Sweep:* D9 geld in de markt (bezit Fed − kas − reverse repo) gegroeid in 4 weken = gunstig bij koop, ongunstig bij verkoop; D10 VVIX hoog = gunstig.

**Uitkomst (`TVW_DATA=... python3 -B prive/databank.py kies`, daarna `controle D5:0`): alle tien afgewezen.** Sharpe van de bron zonder → met weging:

| Signaal | Eerste helft | Tweede helft | Beter dan toeval | Oordeel |
|---|---|---|---|---|
| Zwak slot: VVIX hoog | 0,63 → 0,40 | 0,91 → 0,73 | 7% | nee |
| Zwak slot: aandelen bewegen samen | 0,63 → 0,66 | 0,91 → 0,90 | 78% | nee |
| Zwak slot: SKEW laag | 0,63 → 0,39 | 0,91 → 0,84 | 20% | nee |
| Zwak slot: kas overheid daalt | 0,63 → 0,58 | 0,91 → 0,84 | 51% | nee |
| Goud: onrust in olie hoog | 0,45 → 0,51 | 0,32 → 0,59 | 97% | door naar de controle |
| Goud: bezit Fed groeit | 0,45 → 0,26 | 0,32 → 0,25 | 12% | nee |
| Goud: kas overheid daalt | 0,45 → 0,60 | 0,32 → −0,13 | 40% | nee |
| Goud: slappe veiling | 0,45 → 0,28 | 0,32 → 0,47 | 54% | nee |
| Sweep: geld in de markt groeit | 2,40 → 2,39 | 1,62 → 1,55 | 69% | nee |
| Sweep: VVIX hoog | 2,40 → 2,16 | 1,62 → 1,74 | 58% | nee |

Controle op 2022–2026 van onrust in olie: 1,13 → 0,96, beter dan 43% van de willekeurige momenten. Dus toeval; één op de tien door de eerste eis was te verwachten.

### Ronde 153 A: uitkomst van Funded houden met extra bronnen

Vooraf gecontroleerd: met de extra trades op nul is elke uitkomst gelijk aan de robot, en de bijgeboekte winst klopt met een los geschreven berekening (0,61/1,28/0,44% tegen 0,614/1,275/0,438%).

**2018–2022** (620 starts per versie, 0 rekeningen kwijt bij alle versies):

| Versie | Per maand | 2018 / 19 / 20 / 21 / 22 | Slechtste dag | Jaar zonder uitbetaling |
|---|---|---|---|---|
| Nu | 0,67% | 0,40 / 1,30 / 1,57 / 0,09 / 0,01 | −2,7% | 48% |
| S1 sweep 0,15 | 1,05% | 0,99 / 2,01 / 2,14 / 0,10 / 0,01 | −3,5% | 48% |
| S2 sweep 0,30 | 1,32% | 1,53 / 2,80 / 2,11 / 0,13 / 0,05 | −4,3% (valt af) | 46% |
| Z1 zwak slot 0,20 | 0,69% | 0,47 / 1,26 / 1,60 / 0,09 / 0,01 | −3,2% | 47% |
| Z2 zwak slot 0,40 | 0,71% | 0,48 / 1,27 / 1,68 / 0,10 / 0,01 | −3,9% | 46% |
| SZ11 | 1,07% | 1,01 / 2,00 / 2,24 / 0,10 / 0,01 | −3,3% | 47% |
| SZ22 | 1,27% | 1,55 / 2,47 / 2,22 / 0,12 / 0,02 | −4,3% (valt af) | 46% |
| A0 zonder Azië | 1,03% | 1,03 / 2,95 / 1,16 / 0,01 / 0,01 | −2,8% | 47% |
| A0SZ11 | 1,47% | 1,85 / 3,63 / 1,83 / 0,03 / 0,02 | −3,5% | 44% |
| **A0SZ22 (gekozen)** | **1,73%** | 2,17 / 4,22 / 2,15 / 0,08 / 0,02 | −3,9% | 41% |

**Controle op 2023–2026: niet gehaald.** A0SZ22: 1,90 → 2,01% per maand (eis +20%), per jaar 2,20/1,59/2,62/0,88 → 4,16/1,63/1,49/0,26, jaar zonder uitbetaling 11 → 29%, slechtste dag −4,6%. Afgewezen. Het weglaten van Azië gaf in ronde 139 al hetzelfde beeld.

**Tweede poging, vastgelegd vóór de uitkomst.** SZ11 is op 2018–2022 de beste geldige versie die Azië houdt. Omdat 2023–2026 nu al een keer bekeken is, geldt een strengere eis: hoogstens 1% kwijt, minstens 20% meer per maand, géén van de vier jaren meer dan 0,05 lager dan nu, jaar zonder uitbetaling niet vaker, slechtste dag niet onder −4%, en met dubbele kosten in beide perioden nog beter dan nu. Haalt hij dit niet, dan stopt deze richting; er komt geen derde versie.

**Uitkomst van de tweede poging (SZ11, 2023–2026): niet gehaald, deze richting stopt.** 0 kwijt, 1,90 → 2,19% per maand (+15%, eis +20%), per jaar 2,20/1,59/2,62/0,88 → 3,07/1,93/2,66/0,66, jaar zonder uitbetaling 11 → 17% (2026: 20 → 40%), slechtste dag −3,2%. Met dubbele kosten op de extra trades (11 van de 16 klok-jaren, daarna gestopt omdat de eis al gemist was) 1,71 → 1,66%.

**Wat er van de extra bronnen op de rekening aankomt** (SZ11, gemiddeld per rekeningjaar, 2018 tot en met 2026): sweep +7,4/+6,7/+7,3/+0,5/−0,5/+3,7/+0,5/+0,4/−0,4%, zwak slot tussen −0,2 en +1,2%. Los verdiende de sweep in 2021 en 2026 wel (+84 en +126 keer het risico, alle zes niveaus en beide munten), maar in 2026 kwam dat bijna allemaal in het derde kwartaal, na twee kwartalen verlies. In 2021 zijn gemiddeld 326 van de 489 extra trades overgeslagen, omdat ze niet meer onder het plafond pasten of te klein waren voor het kleinste lot. Waarschijnlijke oorzaak dus: na verlies houdt de rem alles klein en mist de rekening de winst die daarna komt. Niet los bewezen; een mildere rem hielp in ronde 143 ook niet.

**Reproduceren:** `TVW_DATA=<map> python3 -B losse-robot/extra.py <uit.bin> 1 weekend` (kosten keer 2: `2 weekend`), daarna `sim starten … funded=5001 extra=<uit.bin> exs=0.15 exz=0.20 [gewf=0.42/0/0.30]`.

## Ronde 154: meer bronnen, en waar laat Funded houden geld liggen? (Claude, 27 december 2026)

**Vraag van Cas:** "Zoek nog meer bronnen en verbeter veder." Dus twee sporen: meer gegevens in `../databank/`, en Funded houden beter maken (doel 3 tot 4% per maand, hoogstens 1% kans om de rekening te verliezen).

**A. Waterval, alleen meten, niets kiezen (vastgelegd vóór de uitkomst).** 153 rondes zochten naar betere trades. Nooit gemeten: hoeveel de afzonderlijke beperkingen op funded kosten. Echte code van TVW-Plus 1.41, een jaar per start, 10.000 dollar, lots van nu, klok 0 en 30, 16 starts per jaar, 2018–2026. Steeds één ding uit:
- *Regels van FTMO:* goud niet dicht voor weekend en feestdagen (`openlaten=1`), bitcoin door in het weekend (`2`), goud niet dicht rond nieuws (leeg nieuwsbestand), alles samen.
- *Rekening:* 100.000 dollar, dus geen afronding van lots.
- *Kosten:* geen nachtrente; helemaal geen kosten.
- *Bescherming:* geen filter; geen rem.

**Wat ermee gebeurt, ook vooraf.** Kost een regel van FTMO minstens 0,15% per maand in beide perioden, dan komt er een versie die netjes sluit en daarna dezelfde trade weer opent als de trend nog loopt (B). Kost een regel minder, dan is daar niets te halen en stopt dat spoor.

**Nagelezen bij FTMO (27 december 2026).** Terugkopen na het weekend mag: verboden is alleen "gap trading", een trade openen in de laatste twee uur voor een pauze van minstens twee uur, of openen terwijl groot nieuws eraan komt. Bitcoin staat niet in de weekendregel zolang hij doorhandelt. Een Swing-rekening kent geen sluitregels, met goud 1:15 en bitcoin 1:1; bij kopers uit "bepaalde landen" geldt daar sinds 17 december 3% dagverlies en 6% in fase 2, en welke landen dat zijn staat alleen in het bestelformulier.

**Tussenstand A (alle jaren binnen voor deze vier; de rest loopt nog).** Opbrengst per maand:

| Versie | 2018–2022 | 2023–2026 |
|---|---|---|
| Funded houden nu | 0,82% | 1,60% |
| Goud open in weekend en feestdagen | 1,02% | 1,97% |
| Bitcoin open in het weekend | 1,02% | 1,76% |
| Goud niet dicht rond nieuws | 0,74% | 1,52% |

Dus volgens de afspraak: weekend goud en weekend bitcoin gaan door naar B. Dicht rond nieuws kost niets, dat spoor stopt.

**B. Terugkopen na het weekend (vastgelegd vóór de uitkomst).** Ging een trend alleen dicht omdat FTMO dat wil, koop dan na de pauze dezelfde eenheden terug zolang de koers boven de stop staat die er anders had gestaan (de stop van toen, of het laagste punt van 24 uur als dat hoger ligt). Zelfde lots, ieder als losse trade, hoogstens 0,90% per trade en 2% per idee, spread hoogstens 15% van de stopafstand. Staat de koers op of onder die stop, dan is de trend voorbij en komt er niets terug. Geen nieuwe instap, geen groter risico, geen extra inzet na verlies.
- *B1:* alleen goud (weekend en feestdagen). *B2:* goud en bitcoin allebei terugkopen. *B3:* goud terugkopen, bitcoin door laten lopen in het weekend.
- *Kiezen* op 2018–2022, klok 0 en 30, 16 starts per jaar: de hoogste opbrengst van de versies die aan alles voldoen. *Eisen,* in 2018–2022 en daarna in één controle op 2023–2026 (vier klokken): niet meer rekeningen kwijt, slechtste dag niet onder −4%, minstens 10% meer opbrengst, zwakste jaar niet lager, niet vaker een jaar zonder uitbetaling, en ook met dubbele kosten beter dan nu met dubbele kosten.
- *Waarom 10% en niet meer:* het is geen nieuw signaal maar dezelfde trade zonder gat erin. De meting hierboven laat zien dat er hoogstens ongeveer 25% te halen is, en terugkopen kost spread.

**C. Swing-rekening, alleen meten (vastgelegd vóór de uitkomst).** Alles blijft open, geen nieuwe goudtrade in de laatste twee uur voor een pauze en geen nieuwe rond nieuws (dan is het geen gap trading), hefboom 1:15 en 1:1. *C1:* gewone regels. *C2:* 3% dagverlies, met open risico hoogstens 2,5% per dag. Een voorstel aan Cas komt er alleen als C1 in beide perioden minstens 10% meer geeft dan de beste van nu en B, en de challenge op Swing hoogstens 5 punten minder vaak slaagt.

**D. Alle reeksen in één keer (vastgelegd vóór de uitkomst).** Reeks voor reeks proberen levert altijd wel iets op dat toeval is. Daarom nu alle 102 reeksen uit `../databank/` tegelijk, met één drempel die rekening houdt met het aantal pogingen.
- *Trades:* goudtrend 48 uur 2007–2021, bitcointrend 96 uur 2016–2021, en de Azië-trades van de robot zelf 2018–2021. Uitslag in R na kosten.
- *Per reeks twee signalen, alleen met wat die dag al bekend was:* hoog of laag (boven of onder de middelste waarde van het jaar ervoor) en stijgend of dalend (tegen 28 dagen eerder). Minstens drie jaar gegevens en honderd trades.
- *D1, één reeks:* hoeveel beter gaan trades bij een gunstige stand, als t-waarde. Drempel: de hoogste t-waarde van alle reeksen samen in 1.000 proeven waarbij de trades op een verschoven moment vallen; de echte moet in minstens 95% daarvan hoger zijn, en in beide helften dezelfde kant op.
- *D2, alles samen:* elk jaar op 1 januari leert een eenvoudig rekenmodel (ridge, vaste rem van 20 keer het aantal trades) uit alle eerdere trades hoe zwaar elk signaal telt; daarna 1,5 of 0,5 keer de inzet. Goud vanaf 2010, bitcoin vanaf 2018, Azië vanaf 2020. Eis: beide helften beter en beter dan 95% van 200 verschoven proeven.
- *Controle:* alleen wat slaagt, één keer op 2022–2026 (beter, en beter dan 80% van de verschoven momenten). Daarna pas op een funded rekening, met de eisen van B.

### Uitkomst D: 102 reeksen in één keer, niets gevonden

`TVW_DATA=<map> python3 -B prive/databank.py alles <map met de Azië-trades>` (die trades: `sim starten … gewf=0/0.05/0 filter=goed rem1=1/1/1/1/1 handel=1`, regels met `T;`). 2.392 goudtrades, 708 bitcointrades en 900 Azië-trades; 91 van de 102 reeksen gaan ver genoeg terug.

- **D1: geen enkele reeks door.** Drempel t 6,4; bij toeval is de hoogste van alles samen al 4,8. De hoogste echte: onrust in olie bij Azië (−4,2, toeval haalt dat in 89% van de proeven), Europese rente bij bitcoin (−4,0) en vraag bij de 30-jaarsveiling bij goud (+3,6). De drempel is hoog omdat trades in groepjes vallen en reeksen maanden hetzelfde zeggen.
- **D2: alles samen helpt ook niet.** Goud 2010–2021 +0,005 → +0,022R per eenheid inzet, beter dan 71% van de verschoven proeven (eis 95%); bitcoin 2018–2021 +0,354 → +0,323R (45%); Azië 2020–2021 +0,119 → +0,166R (79%), maar de tweede helft was slechter.
- **Dus:** 2022–2026 is niet geopend. De databank is goed om terug te zoeken en te begrijpen wat er speelt, niet om trades groter of kleiner te maken. Te kort om te testen (minder dan drie jaar voor 2022): SOFR, VIX1D, DVOL, Hormuz, Suez, funding, bitcoin-ETF's en PAXG.

### Uitkomst A: waar het geld blijft

Klok 0 en 30, 16 starts per jaar, opbrengst per maand. Alle versies 0 rekeningen kwijt, behalve zonder rem.

| | 2018–2022 | 2023–2026 |
|---|---|---|
| Nu | 0,82% | 1,60% |
| Zonder de drie sluitregels van FTMO | 1,04% | 2,03% |
| Rekening van 100.000 (geen afronding van lots) | 0,83% | 1,99% |
| Zonder nachtrente | 0,93% | 1,93% |
| **Zonder alle kosten** | **1,65%** | **3,61%** |
| Zonder filter | 0,74% | 1,79% |
| Zonder rem | 1,22%, maar 67% kwijt | 2,80%, maar 43% kwijt |

- **De kosten eten de helft op.** Zonder kosten haalt dezelfde tactiek het doel van 3 tot 4%. Dat is geen rekenfout van ons: de goudspread van FTMO is nagekeken en was 52 cent op 5 augustus en op 3 december 2026, 47 tot 58 cent eind december (27 cent op 13 april), bij een goudprijs van ongeveer 3.670. Wij rekenen 1,45 bp, dus 53 cent.
- De rem is onmisbaar. Het filter doet in de oude jaren iets goeds en in de nieuwe niets.
- Op 10.000 dollar kost het afronden van lots in de nieuwe jaren 0,4% per maand.

### Uitkomst B, eerste meting (2018–2022)

| Versie | Per maand | 2018 / 19 / 20 / 21 / 22 | Diepste stand | Slechtste dag | Jaar zonder uitbetaling |
|---|---|---|---|---|---|
| Nu | 0,82% | 0,67 / 1,46 / 1,80 / 0,15 / 0,01 | −6,9% | −2,6% | 48,1% |
| B1 goud terugkopen | 0,88% (+7%) | 0,71 / 1,67 / 1,85 / 0,17 / 0,02 | −6,8% | −2,6% | 44% |
| B2 goud en bitcoin terugkopen | 0,89% (+9%) | 0,68 / 1,72 / 1,88 / 0,17 / 0,02 | −6,8% | −2,6% | 44% |
| B3 goud terugkopen, bitcoin open | 1,05% (+28%) | 0,86 / 2,23 / 1,99 / 0,17 / 0,01 | −8,2% | −2,6% | 48,8% |

B1 en B2 halen de 10% niet. B3 mist de eis "niet vaker een jaar zonder uitbetaling" met één start van de 160. Zo'n verschil kun je met 160 starts niet meten. **Daarom, vastgelegd vóór de uitkomst:** B3 één keer nauwkeuriger op dezelfde oude jaren, met vier klokken en 31 starts per jaar (620 starts), dezelfde eisen. Haalt hij het ook daar niet, dan stopt B. Haalt hij het wel, dan de ene controle op 2023–2026.

**Nagezocht over bitcoin in het weekend bij FTMO:** een gewone funded rekening moet dicht zijn voor een pauze van meer dan twee uur. Bitcoin heeft in een gewoon weekend pauzes van 10 en 70 minuten, dus open laten mag. Maar bij onderhoud ligt het platform soms langer stil: op 21 november 2026 van 03.00 tot 18.00 uur, voor alle platforms. Hoe FTMO dat dan ziet, staat nergens. B3 kan dus alleen met een robot die onderhoud herkent, of na een schriftelijk antwoord van FTMO.

**E. Geen "gap trading" in de challenge (vastgelegd vóór de uitkomst).** De verboden praktijken van FTMO gelden ook in de challenge: geen trade openen in de laatste twee uur voor een pauze van minstens twee uur, of terwijl groot nieuws gepland staat. Dat stond nog nergens in onze logboeken. `Challenge halen` kan nu wél op vrijdagavond of rond nieuws instappen in goud. Hoe streng FTMO dit toepast is niet bekend, maar een geslaagde challenge laten afkeuren is duurder dan een trade overslaan.
- *E1:* geen nieuwe goudtrade in de laatste twee uur (vrijdag vanaf 21.50 uur servertijd, en voor feestdagen). *E2:* ook niet van 5 minuten voor tot 3 minuten na de vaste tijden van groot dollarnieuws. *S1:* E2 op een Swing-rekening (hefboom 1:15 en 1:1), voor C.
- *Meting:* zoals ronde 137 (H8, hoogstens drie challenges, 180 dagen, lots van nu), klok 0 en 30, 61 starts per jaar, 2018–2026.
- *Voorstel aan Cas* om E2 in te bouwen als hij hoogstens 2 punten kost in 2018–2022 en in 2023–2026; anders E1; kost ook E1 meer, dan alleen melden. Dit is geen verbetering van de winst maar het naleven van een regel.

**F. Ruimere stop bij de trends op funded (vastgelegd vóór de uitkomst).** Uit A: de kosten zijn de grootste lekkage. Een ruimere stop maakt de positie bij gelijk risico kleiner, dus ook de kosten per trade. Ronde 110 vond op 210 van 210 goudversies dat de stop meteen op de uitstapgrens (laagste punt van 24 uur) beter is dan 3 ATR. Op funded is dat alleen met de oude motor gemeten (2018–2022 0,31 → 0,81% per maand, 2023–2026 ongeveer gelijk; dus **niet blind**), nooit met de echte robotcode, hele lots en de rem van nu.
- *Regel:* goudtrend en bitcointrend krijgen hun eerste stop op het laagste punt van 24 uur, minstens 2 ATR ver. Past het kleinste lot daar niet bij, dan de stop van nu. De rest blijft gelijk.
- *Versies:* F1 risico zoals nu (0,42 / 0,48 / 0,30%); F2 trends anderhalf keer (0,63 / 0,48 / 0,45%); F3 zoals F2 zonder Azië. Elk op 10.000 en 25.000 dollar.
- *Kiezen en controle:* zoals B, per rekeninggrootte tegen nu op dezelfde rekening.

### Uitkomst B, nauwkeurige meting: net niet, B stopt

2018–2022, vier klokken, 620 starts per versie, 0 rekeningen kwijt bij allebei:

| Versie | Per maand | 2018 / 19 / 20 / 21 / 22 | Diepste stand | Slechtste dag | Jaar zonder uitbetaling |
|---|---|---|---|---|---|
| Nu | 0,67% | 0,40 / 1,30 / 1,57 / 0,09 / 0,01 | −8,1% | −2,7% | 298 van 620 |
| B3 goud terugkopen, bitcoin open | 0,88% (+31%) | 0,73 / 1,80 / 1,73 / 0,11 / 0,01 | −8,2% | −2,8% | **300 van 620** |

De opbrengst is duidelijk hoger, maar de eis "niet vaker een jaar zonder uitbetaling" is weer gemist, met twee starts. Vooraf was afgesproken dat B dan stopt. Dat blijft zo: de dubbele kosten zijn niet gemeten en de controle op 2023–2026 is **niet geopend**. Wie dit later toch wil, begint met een antwoord van FTMO over bitcoin tijdens onderhoud, en telt deze twee missers mee.

### Uitkomst F, keuze op 2018–2022: de ruimere stop helpt niet

Klok 0 en 30, 160 starts per versie, 0 kwijt, opbrengst per maand (tussen haakjes jaren zonder uitbetaling):

| Versie | 10.000 dollar | 25.000 dollar |
|---|---|---|
| Nu | 0,82% (48%) | 0,78% (46%) |
| F1 ruime stop, zelfde risico | 0,54% (49%) | 0,58% (48%) |
| F2 ruime stop, trends 1,5 keer | 0,66% (45%) | 0,69% (43%) |
| F3 zoals F2, zonder Azië | 1,02% (44%) | 1,03% (47%) |

F1 en F2 vallen af. F3 haalt op 10.000 dollar de eerste eisen (op 25.000 niet), maar dat komt van het weglaten van Azië en niet van de stop: in ronde 153 gaf zonder Azië met de stop van nu ook 1,03%, en dat viel in de nieuwe jaren af door 2026. Volgens de afspraak krijgt F3 op 10.000 dollar de dubbele kosten en de ene controle op 2023–2026 (vier klokken). Verwachting vooraf: 2026 wordt het struikelblok.

### Uitkomst F, controle op 2023–2026: afgewezen

| Versie (vier klokken, 496 starts, 0 kwijt) | Per maand | 2023 / 24 / 25 / 26 | Jaar zonder uitbetaling | Slechtste dag |
|---|---|---|---|---|
| Nu | 1,90% | 2,20 / 1,59 / 2,62 / 0,88 | 11% | −3,0% |
| F3 ruime stop, zonder Azië | 2,34% | 2,25 / 2,42 / 3,69 / 0,41 | 20% | −3,1% |

Gemiddeld meer (+23%), ook met dubbele kosten op de oude jaren (0,47 → 0,67%), maar het zwakste jaar halveert en in 2026 krijgt 65% van de starts een jaar geen uitbetaling (nu 20%). Twee eisen gemist, dus F stopt. Zonder Azië is nu in ronde 139, 153 en 154 om dezelfde reden gestrand: **niet opnieuw proberen.**

### Uitkomst C: Swing-rekening geeft meer (klok 0 en 30, 16 starts per jaar, 0 kwijt)

**Verbeterd in ronde 161 (31 december 2026): deze Swing-cijfers zijn te mooi en het advies is Standard.** In deze test liepen de trades bij een uitbetaling door, terwijl FTMO pas betaalt als alles dicht is. Zie `onderzoek-vanaf-160.md`.

| Versie | 2018–2022 | per jaar | 2023–2026 | per jaar | Jaar zonder uitbetaling (nieuw) |
|---|---|---|---|---|---|
| Nu, Standard | 0,82% | 0,67 / 1,46 / 1,80 / 0,15 / 0,01 | 1,60% | 2,00 / 0,96 / 2,31 / 0,91 | 13% |
| C1 Swing, gewone regels | 1,01% (+23%) | 0,68 / 2,22 / 1,94 / 0,22 / 0,00 | 2,07% (+29%) | 2,61 / 0,80 / 3,51 / 1,06 | 16% |
| C2 Swing, 3% dagverlies | 1,06% (+29%) | 0,67 / 2,26 / 2,13 / 0,22 / 0,00 | 1,80% (+13%) | 2,49 / 0,84 / 2,53 / 1,13 | 16% |

C1 haalt de eis van 10% in beide perioden. Nu nog de tweede helft van de afspraak: de challenge op Swing (S1) mag hoogstens 5 punten minder vaak slagen.

### Uitkomst E en S1: de FTMO-regel kost niets, en de challenge op Swing bijna niets

Geslaagd binnen een half jaar met hoogstens drie challenges, klok 0 en 30, 1.098 starts per versie:

| Versie | 2018 / 19 / 20 / 21 / 22 | Samen | 2023 / 24 / 25 / 26 | Samen | Alles kwijt (oud / nieuw) |
|---|---|---|---|---|---|
| Nu | 48 / 77 / 92 / 46 / 2 | 53,0% | 84 / 84 / 100 / 84 | 88,1% | 1,3 / 0,4% |
| E1 niet vlak voor een pauze | 48 / 79 / 93 / 46 / 2 | 53,4% | 84 / 84 / 100 / 84 | 88,1% | 1,3 / 0,4% |
| **E2 ook niet rond groot nieuws** | 48 / 78 / 93 / 46 / 2 | 53,3% | 84 / 86 / 100 / 84 | 88,7% | 1,1 / 0,4% |
| S1 E2 op Swing | 46 / 84 / 97 / 44 / 2 | 54,6% | 78 / 84 / 100 / 82 | 86,1% | 0,7 / 0,6% |

- **E2 haalt de afspraak** (hoogstens 2 punten kosten): +0,3 en +0,6. Voorstel aan Cas om hem in te bouwen.
- **S1 haalt de afspraak** (hoogstens 5 punten minder): +1,6 en −2,0. Samen met C1 dus een voorstel: Swing kopen in plaats van Standard. Niet gemeten: de strengere Swing-regels voor "bepaalde landen" (3% dagverlies, 6% in fase 2) in de challenge.

### Waar de kosten zitten (klok 0 en 30, opbrengst per maand)

| | 2018–2022 | 2023–2026 |
|---|---|---|
| Nu | 0,82% | 1,60% |
| Zonder spread en commissie op goud | 1,26% | 2,58% |
| Zonder extra glijden | 0,95% | 2,06% |
| Zonder spread en commissie op bitcoin | 0,84% | 1,78% |

De goudspread is veruit de grootste. Een rekening met een krappere goudspread is dus meer waard dan een nieuw signaal.

**Reproduceren:** `sim starten … funded=5001` met `openlaten=1..4`, `heropen=1..3`, `daggrens=3`, `ruim=2`, `gewf=…`, `spreadg=0 comg=0`; de challenge zoals ronde 137 met `gap=1` of `2` en voor Swing `hefg=15 hefb=1`.

**Vaste proeven na deze ronde:** `alles` 79 goed, `oud` 4 goed, databank 19 goed, 0 fout. Robot en kantoor zijn niet veranderd.
