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
