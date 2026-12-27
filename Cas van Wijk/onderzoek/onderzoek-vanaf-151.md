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

**Waarom.** Ronde 151 leverde niets op, en meer spreiding is de enige andere weg naar meer winst bij dezelfde val. Zwak slot (kopen vlak voor het slot als de koers onderin de dag staat, verkopen bovenin) werkt op vier Amerikaanse indexen, maar die bewegen bijna gelijk. Dezelfde regel is nog nooit getest op de beurzen van andere landen. Dat is meteen een eerlijke proef op de regel zelf. In de literatuur werkt hij op aandelenfondsen van veel landen ([Pagonidis, The IBS Effect](https://www.naaim.org/wp-content/uploads/2014/04/00V_Alexander_Pagonidis_The-IBS-Effect-Mean-Reversion-in-Equity-ETFs-1.pdf)).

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
