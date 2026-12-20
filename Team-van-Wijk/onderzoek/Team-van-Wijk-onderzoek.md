# Team van Wijk – onderzoek XAU/USD FTMO 2-Step (2023 en later)

Doel: één vaste strategie op XAU/USD die beide FTMO 2-Step-fases samen haalt binnen 90 kalenderdagen.
Alleen jaren vanaf 2023 tellen. Oudere jaren worden niet beoordeeld, gerangschikt of gerapporteerd; ze dienen alleen als opwarmdata voor indicatoren.

- Eerste doel: in elk jaar 2023–2026 minstens 52 van 61 verspreide starts (85%).
- Einddoel: minstens 55/61 in elk jaar, en elk jaar positief bij hogere kosten.
- **Funded-doel (toegevoegd 2026-12-19):** na de challenge 3–4% winst per maand, met een heel kleine kans op uitval (dagverlies 5%, max 10% statisch).
- Risico: hoogstens 0,90% gepland risico per trade (stopafstand × positiegrootte, gerekend op het actuele saldo).

Status: **niet gehaald** (zie Logboek). Geen liveorders, geen brokerverbinding. Een echte demobevestiging is niet gedaan en wordt apart gehouden.

## Toetsregels (vast)
- Fase 1: +10%. Fase 2: +5%. Dagverlies 5% van de start, gemeten tegen max(saldo, equity) bij het begin van de servertijd-dag, inclusief open verlies (intrabar slechtste geval).
- Max verlies 10% statisch (equity mag niet op of onder 90 komen). Minstens 4 handelsdagen per fase; ontbrekende dagen tellen als 1,4 kalenderdag extra.
- Fase 2 begint op de servertijd-dag na het halen van fase 1, met een vers saldo van 100. Beide fases moeten af zijn binnen 90 kalenderdagen na de start.
- Doel gehaald = equity op een slot ≥ doel; dan gaat alles dicht tegen het slot.
- Intrabar: stop gaat vóór doel. Een stop-instap en een stop in dezelfde bar tellen als verlies.
- Starts: 61 per jaar, gelijk verdeeld over de kalenderdagen van 1 januari tot min(31 december, laatste datum − 90 dagen).
- Kosten (per round trip als fractie van de prijs, plus swap per nacht op de notionele waarde; woensdag driedubbel):
  - basis: 0,012%, slip 0, swap long 0,020% en short 0,005%;
  - hoog: 0,025%, slip 0,01%, swap 0,030% en 0,010%;
  - x3: 0,040%, slip 0,02%, swap 0,040% en 0,020%.

## Data (vanaf 2023; ouder alleen als opwarmdata)
| Bron | Periode | Gebruik |
|---|---|---|
| Echte XAU H1 (`data/fz_XAU_1h_data.csv`, servertijd UTC+2/3) | t/m 2025-06-06 06:00 | 2023, 2024 en 2025 t/m 5 jun |
| PAXG H1 (Binance, `s3-ap-northeast-1.amazonaws.com/data.binance.vision`, PAXGUSDT 1h), gefilterd op goud-handelsuren | 2023-01 t/m 2026-12-01 | 2025 na 5 jun (geschaald op de mediaan van de laatste 500 uur; PAXG/XAU ≈ 0,9975) en 2026 |
| GLD dag-OHLC (github fja05680/brownbear `symbol-cache/GLD.csv`) × (AV-goud/GLD) | t/m 2026-08-28 | Alleen dagstrategieën |
| Alpha Vantage `GOLD_SILVER_HISTORY` dagprijs | t/m 2026-12-18 | Alleen controle van het niveau |

Controles:
- PAXG ten opzichte van echte XAU (overlap 2023-01 t/m 2025-06):
  - correlatie van uurrendementen 0,65 bij verschuiving 0; elke andere verschuiving geeft minder dan 0,1, dus de tijd staat goed;
  - de uurrange van PAXG is in de mediaan 1,23× zo groot (meer ruis);
  - PAXG is dus een **zwakke** benadering voor strategieën binnen de dag.
- Dag-proxy (GLD) ten opzichte van echt: de range is 1,15% tegen 1,39% echt. Daarom wordt de proxy-range ×1,2 verbreed. High en low worden in de mediaan 0,07% gemist (p90 0,4%).
- Ontbrekend: XAU-uurdata na 2025-06-06 (vervangen door PAXG); december 2026 ontbreekt helemaal. Starts in 2026 lopen daardoor t/m 2 september 2026 (PAXG) of t/m 30 mei 2026 (dag-proxy).

## Reproduceren
Scripts staan in `Team-van-Wijk/onderzoek/o2/` (in deze repo; zie OVERDRACHT.md):
- data: `data.cjs`, `bars.cjs` (dag), `paxg.cjs`, `series.cjs` (uur);
- motoren: `engine.cjs` (dag), `engH.cjs` (uur);
- standaard-evaluatie: `all.cjs`;
- strategieën: `strat.cjs`, `stratH.cjs`;
- testrondes: `run2.cjs`, `bound.cjs`, `h1base.cjs`, `g1.cjs`, enz.
Elke ronde hieronder noemt het script. `node <script>` geeft dezelfde getallen.

## Logboek (alleen 2023+)

### Ronde 1 – 2026-12-19
Kosten basis en 0,90% risico, tenzij anders vermeld. Waarden zijn geslaagde starts van 61 per jaar.

| # | Familie (script) | Beste vaste regel | 2023 | 2024 | 2025 | 2026 | Opmerking |
|---|---|---|---|---|---|---|---|
| 1 | Dag-Donchian + piramide (`run2.cjs`, 6240 combinaties, dag-OHLC) | N5 X5 stop 1×ATR20, 6 eenheden, beide richtingen | 9 | 20 | 17 | 6 | Te traag of te veel limieten |
| 2 | Referentie altijd long/short met vaste hefboom (`bound.cjs`) | long, hefboom 1,5× | 9 | 30 | 28 | 8 | Geen strategie: laat zien dat richting alleen niet volstaat |
| 3 | Bestaande "Fase 2 snel" (Azië + 20d) (`h1base.cjs`) | zoals in het kantoor | 2 | 15 | – | – | 2025 alleen starts jan–mrt (H1 eindigt 6 jun) |
| 4 | Sessie-uitbraken Azië/Londen/NY (`g1.cjs`, 672 combinaties) | alle 3, stop 2×ATR, 2R, trend EMA50 | 20 | 24 | 23 | 25 | |
| 5 | **H1-Donchian beide richtingen + piramide** (`g2.cjs`, `g3.cjs`) | **N36 uur, uitstap 24-uurs kanaal, stop 4×ATR48, 4 eenheden per 0,5 ATR** | **31** | **28** | **29** | **38** | Plateau: N36–48, X24, stop 4–6, 4–6 eenheden geven 25–31 |
| 6 | RSI(2)-terugval H1 (`g2.cjs F3`, 648) | lo20 hi70 stop 1 ATR, doel 8 ATR, EMA100 | 13 | 15 | 15 | 15 | |
| 7 | Combinatie 5 + 4 + 6 (`g5.cjs`) | – | ≤ #5 | | | | Geen winst |
| 8 | #5 met lager risico, rem, totaalcap (`g4.cjs`), ER-filter en uurfilter (`g6.cjs`), lager fase 2-risico en landing (inline) | – | ≤ #5 | | | | Geen winst |

Controles op kandidaat #5 (`chk1.cjs`):
- **Hogere kosten:**
  - hoog: 21 / 23 / 24 / 37;
  - x3: 13 / 18 / 18 / 30.
- **Doorlopend handelen** (zonder FTMO-grenzen, 0,90%), saldo aan het eind van het jaar:
  - basis: 2023 +10,5%, 2024 +18,8%, 2025 +68%, 2026 +76% (PAXG);
  - hoge kosten: 2023 **−8,5%**, 2024 +0,1%, 2025 +45%, 2026 +61%;
  - **niet elk jaar positief bij hogere kosten.**
- **Waarom het mislukt:** bijna alleen door limietraken in fase 1 (2023: 27 van 30 mislukte starts). Tijdgebrek speelt nauwelijks; wie slaagt, doet dat in een mediaan van 34–37 dagen. Lager risico verlaagt de slagingskans: het voordeel per trade is te klein.
- **Proxy-controle:** dezelfde regel op PAXG geeft voor 2023 / 2024 / 2025 maar 5 / 10 / 33, tegen 31 / 28 / 29 op echte XAU. PAXG is voor deze uurstrategie dus **geen bruikbare benadering**. De cijfers voor 2026 (en 2025 na juni) zijn onbetrouwbaar, in beide richtingen.

Conclusie van ronde 1:
- Doel 52/61 niet gehaald. Beste vaste regel ≈ 28–31 per jaar op echte data (2023–2024), en kwetsbaar voor kosten.
- Schatting met een Brownse benadering: +10 en daarna +5 halen vóór −10, in 85% van de gevallen en binnen ~60 handelsdagen, vraagt een geannualiseerde Sharpe van ongeveer 2,4–3 in elk jaar, ook in 2023. De beste regel haalt bij doorlopend handelen 2023 +10% en 2024 +19% per jaar. Dat is ongeveer een factor 3–5 te weinig voor dit doel.
- Niet geprobeerd of niet mogelijk:
  - M15/M5 na 2022 (geen data);
  - echte XAU-uurdata na 2025-06-06 (niet beschikbaar; PAXG ongeschikt);
  - andere markten (buiten opdracht).

Volgende stappen (alleen zinvol met nieuwe gegevens):
1. Echte XAU H1/M15-export uit MT5 (2023 t/m nu) om 2025 H2 en 2026 betrouwbaar te toetsen.
2. Een demobevestiging van kandidaat #5 los van de backtest.

### Ronde 2 – 2026-12-19
| # | Wat (script) | Beste | 2023 | 2024 | 2025 | 2026 | Oordeel |
|---|---|---|---|---|---|---|---|
| 9 | Varianten van #5 (`g7.cjs`): alleen long, D1-trendfilter, ensembles van kanaallengtes, chandelier-uitstap, doel in R | chandelier 6×ATR + 24-uurs kanaal | 31 | 29 | 31 | 39 | Gelijk aan #5 |
| 10 | Anti-martingaal (`g8.cjs`): risico begint op 30–70% en groeit tot 0,9% bij +2/4/6% | start 0,7, vol bij +4% | 30 | 29 | 33 | 37 | Geen winst |
| 11 | **Diagnose 2023** (`union.cjs`): per start achteraf de beste van 320 trend- en uitbraakregels | – | **51/61** | | | | Zelfs met kiezen achteraf < 52. De starts van 2 apr t/m 26 jun 2023 haalt vrijwel geen enkele trendregel |
| 12 | Diagnose apr–jun 2023 met terugval- en fade-regels (`union2.cjs`, 198 regels) | – | 15/15 | | | | Tegentrend vult het gat |
| 13 | Fade van de Azië-range (limietorders, `g9.cjs`) | range 0–7, instap tot 20, sluit 23, e 0,25, stop 0,75 ATR, 1R | 47 | 32 | 33 | 43 | Geen plateau: buren 18–32 |
| 14 | **Trend #5 ×0,7 + Azië-fade ×1** (`g10.cjs`, `rob1.cjs`) | fade e 0,6, stop 0,75 ATR, 1R | **41** | **49** | **48** | **49** | Buren meestal 34–41 |
| 15 | Gisteren-high/low-fade, fade Londen/NY (`g11.cjs`) | – | ≤ 12 | | | | Slecht |
| 16 | Uurseizoen (inline) | – | – | | | | Geen uur met een consistent teken in alle jaren (t-waarden < 2, wisselend) |
| 17 | Regime-schakeling op efficiëntieratio: trend of RSI2-terugval (`g12.cjs`) | – | ≤ 25 | | | | Slechter dan alleen trend |

Controles op #14:
- **Hoge kosten:** 26 / 30 / 28 / 38. Valt ver terug.
- **Uitvoering:** de fade leeft van limietorders die precies op de grens worden gevuld. Als de koers $0,10–0,20 (0,005–0,01%) door de limiet moet, zakt het resultaat:
  - 0,005% erdoor: minstens 35;
  - 0,01% erdoor: minstens 32;
  - 0,02% erdoor: minstens 24.
- Het voordeel van de fade is dus grotendeels een effect van de test (vullingen bij aanraken en lage kosten). **Niet betrouwbaar.**

Stand na ronde 2:
- **Robuuste beste regel:** #5, ≈ 28–31 per jaar.
- **Beste maar kwetsbare regel:** #14, 41–49 per jaar bij basiskosten en ideale vullingen.
- **Eerste doel 52/61:** niet gehaald.
- **Belangrijkste beperking:** 2023 apr–jun (trendregels werken niet) gecombineerd met kostengevoeligheid van tegentrendregels.

### Ronde 3 – 2026-12-19
| # | Wat (script) | Beste | 2023 | 2024 | 2025 | 2026 | Oordeel |
|---|---|---|---|---|---|---|---|
| 18 | Valse uitbraak van de Azië-range met marktorders (geen vulling bij aanraken), los en met trend ×0,7 (`g13.cjs`, 144 combinaties) | e 0,25, stop 0,25 ATR, 2R + trend | 24 | 20 | 36 | 21 | Slechter dan trend alleen. Bevestigt dat de fade van #14 vooral een vullingseffect was |

Stand:
- Robuuste beste regel blijft #5 (≈ 28–31 per jaar).
- Het doel vraagt een echt nieuw voordeel of betere data. Met de huidige gegevens zie ik geen route meer die niet op kosten- of vullingsaannames leunt.

### Ronde 4 – 2026-12-19 (funded-doel erbij)
Funded-toets (`fund3.cjs`, `fund4.cjs`):
- Starts elke week van 2023 t/m 2025, steeds over 1 jaar; na juni 2025 PAXG.
- Uitbetaling elke 14 dagen, van de winst boven 100 + buffer.
- Hoge kosten.
- Regel #5 met een wisselend aantal eenheden × risico.
- Equity-bewaking (`dg`): alles dicht bij x% dagverlies, met 0,15% extra slip, rest van de dag niet handelen.
- Rem (`rem a/b`): risico × b zodra het saldo meer dan a% onder de start staat.

| Instelling | Eruit binnen 1 jaar | Uitbetaald/mnd |
|---|---:|---:|
| 2 × 0,30% | 0% | 0,61% |
| **2 × 0,45% + rem 5%/×0,3** | **0%** | **0,80%** |
| 3 × 0,45% + rem 5/0,3 + buffer 3% | 5% | 0,95% |
| 3 × 0,45% + rem 5/0,3 | 7% | 1,00% |
| 4 × 0,45% + rem 5/0,3 | 14% | 1,29% |
| 4 × 0,60% + rem 5/0,3 + buffer 5% | 18% | 1,45% |
| 4 × 0,60% + buffer 5% | 52% | 1,77% (hoogste gevonden) |

- Equity-bewaking hielp niet, niet bij funded en niet bij de challenge (`dg` 2/3/4: challenge minimaal 16–27).
- Een winstbuffer laten staan voor uitbetaling helpt alleen bij veel risico, en weinig.
- **Funded-doel 3–4%/mnd: niet gehaald.** Het plafond van deze regel is ~1,5–1,8%/mnd, met 30–50% uitval. Bij bijna 0% uitval is het ~0,8%/mnd.

### Ronde 5 – 2026-12-19: echte MT5-export, nieuwe uitvoering, fade ontmaskerd
Data: MT5-export van de gebruiker, XAUUSD H1, M30 en M15, 2023-01-03 t/m 2026-12-18 (`data/mt5new/`, lader `mt5.cjs`). Controles:
- H1 23.468 balken, 0 OHLC-fouten. Gaten zijn alleen de dagpauze en de Amerikaanse feestdagen.
- Slotverschil met de oude echte XAU-reeks gemiddeld 0,013% bij verschuiving 0 (zelfde servertijd).
- Verschil met de AV-dagprijs gemiddeld 0,17%.
- Spread in de mediaan $0,08 (0,26 bp), p90 0,41 bp.
- **Vanaf nu worden PAXG en de GLD-proxy niet meer gebruikt.**

Uitvoeringsmodellen:
- `engS.cjs`: H1-balken met echte spread (vraag = bied + spread); limiet alleen gevuld als de prijs erdoorheen gaat.
  - Kosten real: commissie 0,003% plus slip 0,002% op stops.
  - Kosten high: 0,008%, slip 0,006%, spread ×1,5.
  - Kosten x3: 0,015%, slip 0,01%, spread ×2.
- **`engM.cjs` (standaard vanaf nu, `all4.cjs`):** beslissen op het H1-slot, uitvoeren op de M15-balken van het volgende uur. Stop gaat vóór doel. Er wordt geen doel genomen in de M15-bar van de vulling.

| Regel | Motor | 2023 | 2024 | 2025 | 2026 | Funded 0,45% + rem 5/0,3, 1 jaar |
|---|---|---|---|---|---|---|
| #5 trend | engS H1 real | 28 | 27 | 20 | 23 | – |
| K2 = #5 ×0,7 + Azië-fade (0–6, limiet ±0,6 ATR tot 20:00, stop 1 ATR, 0,75R, sluit 23) | engS H1 real | 45 | 51 | 53 | 54 | 0% eruit, 4,35%/mnd (!) |
| K2 | engS **M30** | 26 | 24 | 46 | 51 | 30% eruit |
| K2 | engS **M15** | 24 | 16 | 29 | 30 | 61% eruit |
| K2 | engS H1, geen doel in de instapbar | 2 | 1 | 15 | 5 | 65% eruit |
| **#5 trend** | **engM (H1 beslissen, M15 uitvoeren) real** | **28** | **29** | **22** | **25** | 20% eruit, 0,93%/mnd |
| #5 trend | engM high | 25 | 27 | 18 | 22 | 23% eruit, 0,66%/mnd |
| K2 | engM real | 24 | 2 | 18 | 6 | 31% eruit, 0,64%/mnd |

**Conclusie:** de fade-winst (ronde 2 en ronde 5) is een **artefact van de uurbalken**. Vulling en doel vielen in hetzelfde uur, terwijl het doel in werkelijkheid vaak vóór de vulling kwam. Alle eerdere uitkomsten met limieten of doelen op H1-balken zijn daarom optimistisch. Trendregels zonder doel (zoals #5) worden er nauwelijks door geraakt.

### Ronde 6 – 2026-12-19: brede zoektocht met de strenge motor (engM, echte data)
Challenge, minimum over 2023–2026 (`t1.cjs`):

| Familie | Combinaties | Beste regel | Beste minimum | Jaren 2023 / 2024 / 2025 / 2026 |
|---|---:|---|---:|---|
| H1-trend | ~1300 | long, N48 X24 stop 3 ATR, 4 eenheden | 28 | 28 / 28 / 43 / 28 |
| Sessie-uitbraken | 400 | Azië + Londen + NY, stop 2, 3R, EMA50 | 22 | 22 / 25 / 34 / 28 |

- **Plafond blijft ≈ 28/61.** 2026 is voor alle regels zwak (scherpe daling en grote beweeglijkheid na de top).

Funded, hoge kosten, 1 jaar, starts elke week 2023–2025 (`f6.cjs`, `f7.cjs`):

| Regel | Instelling | Eruit binnen 1 jaar | Uitbetaald/mnd |
|---|---|---:|---:|
| #5 trend, beide richtingen | 4 × 0,30% + rem 5/0,3 | 0% | 0,71% |
| **Long-only N48 X24 stop 3 ATR** | **4 × 0,35% + rem 3/0,5** | **0%** | **2,01%** |
| Long-only N48 X24 stop 3 ATR | 3 × 0,50% + rem 3/0,5 | 1% | 2,04% |
| Long-only N48 X24 stop 3 ATR | meer risico (5 × 0,35%, 4 × 0,4%, 6 × 0,3%) | 30% | ≤ 1,83% |

- **Long-only 4 × 0,30% + rem per startjaar:**

| Startjaar | Real | Hoog | x3 |
|---|---:|---:|---:|
| 2023 | 1,32% | 0,85% | 0,44% |
| 2024 | 2,16% | 1,88% | 1,42% |
| 2025 | 3,15% | 2,87% | 2,63% |

  Uitval steeds 0%.
- Het omslagpunt naar 30% uitval is één marktperiode die veel overlappende starts tegelijk raakt.
- **Let op:** long-only profiteert van de goudstijging 2023–2025. Dat is een richtingsweddenschap, geen bewezen voordeel.
- **Funded-doel 3–4%/mnd: niet gehaald.** Haalbaar met bijna geen uitval is ≈ 2%/mnd gemiddeld, maar maar 0,9–1,3% in 2023.

## Ronde 7 — meer markten op één account (2026-12-19)
Motor: `o2/engP.cjs` (portefeuille, M15-uitvoering per markt, accountbrede dag/max-limiet met slechtste intrabar-stand). Markten: `o2/mkt.cjs`.
Data: XAU MT5-export; crypto eerst Binance (`data/bin/`), daarna echte MT5-export van de gebruiker (`data/mt5c/`, BTCUSD/ETHUSD H1+M30 2023-01-02 t/m 2026-12-19, M15 vanaf jan 2024; 2023 uitgevoerd op M30).
Controle MT5-crypto (`node o2/mt5c.cjs`): 0 OHLC-fouten, tijd gelijk aan Binance (verschuiving 0 u: 5 bp BTC / 10 bp ETH verschil), spread p50 BTC 2,2 bp, ETH 11,2 bp (Binance-aanname ETH 5 bp was te laag).
Scripts: `p1.cjs` (basis), `p2.cjs` (96 combinaties goud+Binance-crypto, hoge kosten), `p3.cjs` (MT5-crypto, echt+hoog, funded r0,3 + rem 5/0,3).

Uitkomst challenge (min van 2023–2026, van 61):
| Set | min | jaren |
|---|---|---|
| XAU #5 alleen, echt, r0,9 | 24 | 30/29/28/24 |
| crypto alleen (MT5) beste, echt | 17 | 17/20/28/18 |
| XAU #5 + crypto N48 X24 sk3 beide w0,3 r0,6, echt | 26 | 26/28/40/35 |
| idem hoge kosten | 22 | 22/27/38/31 |
| beste met Binance-crypto (p2), hoog | 24 | 25/27/35/24 |
Funded (12 mnd, starts 2023–2025): beste 0% eruit = XAU + crypto N96 X24 sk3 long w0,6: 1,33%/mnd (echt); XAU alleen 1,01%. Hoge kosten ≈ 0,1%/mnd lager.
Conclusie: crypto voegt een klein beetje toe voor funded (+0,3%/mnd), maar de challenge blijft rond 22–26/61 — ver van 52. Doel niet gehaald. Volgende stap: indices/FX (MT5-exports nodig) en andere strategietypen.

## Ronde 8 — inzetregels en nieuwe instaptypen op goud (2026-12-19)
Motor `engP` (alleen XAU = gelijk aan engM), r 0,9, data tot 2026-12-01. Nieuw: optie `sz` in `engP` (risicofactor per order uit saldo, dagreferentie, doel, verstreken/resterende dagen).
Waarom de beste regel (long N48 X24 sk3, 29/32/44/29) mislukt (`p5.cjs`): vooral **max-verlies in fase 1** (2023: 22 van 32 mislukte starts, 2026: 18 van 32). Tijd speelt weinig mee.

| # | Wat (script) | Beste | 2023 | 2024 | 2025 | 2026 | Oordeel |
|---|---|---|---|---|---|---|---|
| 19 | Inzet naar ruimte tot grens (CPPI 3/4/5%), kleiner vlak bij doel, groter bij achterstand (`p4.cjs`) | CPPI 3% | 28 | 35 | 47 | 29 | Helpt 2024/2025, niet het zwakste jaar |
| 20 | Vol-regimefilter ATR24/ATR480 (`p6.cjs`, `stratN.gate`) | long N48, alleen bij ≤1,3 | 29 | 34 | 43 | 34 | Hoog: 27/31/42/34. Buren 20–26: geen plateau |
| 21 | Momentumfilter D1 20/60/120 dagen (`p6.cjs`) | #5 + mom60 | 33 | 27 | 43 | 19 | 2026 slecht |
| 22 | Squeeze-uitbraak (BB-breedte laag kwantiel, `stratN.sqz`, 32 combinaties) | – | ≤10 | | | | Slecht |

Stand: plafond op goud blijft ≈ 29/61 in het zwakste jaar. Inzetregels verschuiven alleen tussen jaren. Een echt hoger plafond vraagt een nieuw, weinig gecorreleerd voordeel (indices/FX: MT5-exports nodig).

## Ronde 9 — ChatGPT-strategie (KlokDalLos/MeeBLos) nagebouwd en gecombineerd (2026-12-19)
Bron: branch `team-van-wijk/integratie-v27-33`, `Team-van-Wijk/03-Onderzoek/lab2823`, `lab2840`, `lab2882` (opgehaald met `git archive` naar `scratchpad/gpt/`). ChatGPT meldt (eigen M5-prijsbron in UTC, hoog, max 0,80%): 25/44/33/51.
Nabouw `o2/stratG.cjs` (`gpt()`): signaal om 02:00 UTC uit Azië-box 00–01 UTC + uitbraak of 30-min-beweging, eensgezinde sterke NY-vensters (12–16 NY) van de vorige 5 weekdagen, omslag via Britse piekverschuiving (laatste 10 vs vorige 10 dagen), stop max($2,5; 0,15 × typisch dagbereik), doel 8R (fase 1 bij tegengestelde 'fore': 1R), break-even na 1R vanaf 13 UTC, 50% vastzetten vanaf 2R, uitstap 17 UTC en om 08 NY bij terugval tot ≤50% van piek ≥2R. Risico 0,8%, ondergrens saldo 92,5, max 30 oz (`engP` opties `floor`, `maxU`).
Benaderingen: H1-beslissing, signaal op M15 (`gpt({M})`), instap pas om 02:00 UTC; weggelaten: ZestigLos-uitstel, MeeB-uitstel fase 2, 6R-regel.

| Regel (`p7m.cjs`, motor engP) | 2023 | 2024 | 2025 | 2026 | min |
|---|---|---|---|---|---|
| G-kern alleen, echt | 0 | 18 | 13 | 50 | 0 |
| G-kern alleen, hoog | 0 | 13 | 10 | 50 | 0 |
| Trend L48 alleen (ronde 6), echt | 29 | 32 | 44 | 29 | 29 |
| L48 ×1 + G ×0,5, echt | 20 | 30 | 39 | 35 | 20 |
| L48 ×1 + G ×0,8, echt | 16 | 30 | 40 | 47 | 16 |
| #5 ×1 + G ×0,5, hoog | 19 | 26 | 17 | 42 | 17 |
Diagnose per trade (`p9.cjs`, M15, 8R): gem. R mee-richting 2023 −0,27, 2024 +0,18, 2025 +0,05, 2026 +0,32; tegenrichting is in 2023–2025 beter. 
Conclusie: 2026 reproduceert (50 vs 51), 2023–2025 niet (0/18/13 vs 25/44/33). Waarschijnlijke oorzaken: M5-timing (instap op uitbraakmoment, stopbeheer per 5 min) en andere prijsbron. Combineren met trend verbetert 2026 maar verslechtert 2023: het zwakste jaar daalt (29 → ≤20). Geen verbetering van het doel. Voor een eerlijke beslissing nodig: XAUUSD M5-export (MT5) vanaf 2023, of de prijsbron van ChatGPT.

### Ronde 9b — controle nabouw (2026-12-19)
- Servertijd van de broker volgt **Amerikaanse** zomertijd (dagpauze XAU altijd 01:00 server, ook 12–28 mrt 2024). `stratG.cjs` rekent nu server → UTC met US-DST (was EU-DST: 1 uur fout in ~3 weken per jaar). Let op: `mkt.cjs` (Binance-omrekening, alleen opwarmdata) gebruikt nog EU-DST.
- Signaaldagen gelijk aan ChatGPT (`Goud-dagtest-2881.csv`): 2023 238 van 249, 2024 244/249, 2025 238/246, 2026 225/236 overlap.
- G-kern na fix (`p10.cjs`, r 0,8): echt 0/26/26/46, hoog 0/21/23/45 (ChatGPT 25/44/33/51).
- Per trade (`p9.cjs`, M15, 8R): 2023 gem. −0,22R ongeacht onderdelen (zonder Britse omslag −0,25, zonder eensgezinde NY-dagen −0,21, met ZestigLos-bevestiging −0,22). 2026 +0,40R.
- Combinatie (`p11.cjs`, r 0,8, ondergrens 92,5, max 30 oz): L48 alleen 26/29/42/27; + G ×0,2 23/33/40/27; ×0,35 21/34/41/32; ×0,5 20/29/39/35. Het zwakste jaar daalt steeds.
Conclusie: op de MT5-data van de gebruiker heeft de ChatGPT-regel in 2023 geen voordeel. Uitsluitsel over M5-timing pas met XAUUSD M5-export.

## Ronde 10 — adaptieve mee/tegen-keuze op het G-signaal (2026-12-19)
- Tweezijdige Azië-uitbraak met G-afwikkeling (`p12.cjs`, 96 combinaties): 2023 in elke variant negatief (beste −0,06R/trade). Afgewezen.
- Vaste richting per trade (`p13.cjs`, M15, 8R, −0,03R kosten): mee −0,25/+0,16/+0,11/+0,37; tegen +0,11/+0,21/+0,17/−0,11 (2023/2024/2025/2026).
- **Adaptief (`stratA.cjs`, `gptA`)**: per signaaldag mee of tegen, gekozen op som R van beide varianten over de laatste N afgeronde signaaldagen (alleen verleden; trades die nog liepen tellen niet). N120 drempel 2R: −0,00/+0,24/+0,35/+0,28 R per trade. 60 combinaties getest (keuze-risico!). Buren N60 d5 −0,01/+0,20/+0,31/+0,36; N120 d0 −0,06/+0,24/+0,35/+0,28.
Challenge (`p14.cjs`, r 0,8, ondergrens 92,5, max 30 oz):
| Regel | 2023 | 2024 | 2025 | 2026 | min |
|---|---|---|---|---|---|
| A N120 d2 alleen, echt | 14 | 27 | 37 | 29 | 14 |
| A N60 d5 alleen, echt | 27 | 26 | 31 | 41 | 26 |
| L48 alleen, echt | 26 | 29 | 42 | 27 | 26 |
| **L48 ×0,7 + A ×0,8, echt** | **27** | **32** | **47** | **36** | **27** |
| idem hoog | 25 | 25 | 46 | 36 | 25 |
Funded (`p15`–`p17.cjs`, 12 mnd, wekelijkse starts 2023–2025, rem 3/0,5), L48 ×0,7 + A ×0,8:
| Risico | Kosten | Eruit | Uitbetaald/mnd | 2023 / 2024 / 2025 start |
|---|---|---|---|---|
| 0,45 | echt | 0% | 3,03% | 1,69 / 2,56 / 5,03 |
| 0,45 | hoog | 6% | 2,76% | 1,31 (17% eruit) / 2,38 / 4,80 |
| 0,40 | echt | 0% | 2,69% | 1,45 / 2,34 / 4,45 |
| **0,40** | **hoog** | **0%** | **2,45%** | 1,18 / 2,06 / 4,25 |
| 0,40 | x3 | 6% | 2,14% | 0,83 (17% eruit) / 1,77 / 3,94 |
Ter vergelijking L48 alleen r 0,3: 0%, 1,92–1,96%/mnd; r 0,45: 29% eruit.
Buren bij 0,40 hoog: N60 d5 0%/2,31; N90 d2 1%/2,35; N120 d0 0%/2,55; N120 d5 0%/2,38; N150 d2 16%/2,03 (2025 50% eruit).
Conclusie: challenge nauwelijks beter (min 27). Funded wel duidelijk beter: ≈2,4–2,7%/mnd met ~0% uitval (2023-starts ≈1,2–1,5%). Beperkingen: L48 is long-only (goudstijging), A-instelling gekozen uit 60 varianten op dezelfde data, instap engine 02:00 UTC i.p.v. M15-moment, geen demo.

## Ronde 11 — meer momenten adaptief + stresstest funded (2026-12-19)
- Adaptief mee/tegen op gewone sessiemomentum (`p18.cjs`, boxen 0–2, 5–7, 6–8, 7–9, 10–12, 11–13, 12–14, 13–15, 8–13 UTC, 72 combinaties): beste minimum +0,006R/trade, vrijwel alles ≈0. Het voordeel van ronde 10 zit dus in het G-signaal zelf, niet in het adaptieve kiezen.
- Engine: `engP` legt nu optioneel dagstand en dieptepunt vast (`o.rec`), exporteert `phase`, `prep`.
- Blok-bootstrap (`p19.cjs`): dagrendementen doorlopend 2023-01 t/m 2026-11 zonder grenzen, blokken van 20 handelsdagen, 4000 paden van 12 mnd (260 dagen), uitbetaling elke 10 handelsdagen boven 100, rem 3/0,5, eruit bij dagdal ≥5 of saldo ≤90.
| Regel | Kosten | r 0,3 | r 0,4 | r 0,45 | r 0,5 |
|---|---|---|---|---|---|
| L48 ×0,7 + A ×0,8 | hoog | 1,6% eruit · 1,88%/mnd | 8,4% · 2,41% | 14,2% · 2,65% | 20,4% · 2,85% |
| L48 ×0,7 + A ×0,8 | echt | 1,2% · 2,06% | 4,5% · 2,63% | 9,3% · 2,90% | 16,1% · 3,10% |
| L48 alleen | hoog | 0,9% · 1,56% | 6,0% · 2,00% | 9,5% · 2,17% | 13,0% · 2,34% |
Doorlopend bij volle inzet (hoog): 2023 +8%, 2024 +91%, 2025 +331%, 2026 +64%; slechtste dagdal −7,6%.
Conclusie: de stresstest is strenger dan de historische starts (r 0,4 hoog: 8% i.p.v. 0% eruit). Met ~1–2% kans eruit is ≈1,9–2,1%/mnd haalbaar; 3%/mnd gaat samen met ~10–15% kans eruit.

## Ronde 12 — portefeuille + strengere rem, en XAUUSD M5 (2026-12-19)
**Stresstest portefeuille (`p20.cjs`, hoge kosten, blok-bootstrap 4000 × 12 mnd).** Goud = L48 ×0,7 + A ×0,8; crypto = MT5 BTC/ETH long-only Donchian (N96 X24 of N168 X48, sk3, U2). Rem a/b = risico × b zodra saldo > a% onder 100.
| Set | rem 3/0,5 r0,4 | rem 2/0,3 r0,3 | rem 2/0,3 r0,4 | rem 2/0,3 r0,5 |
|---|---|---|---|---|
| goud | 8,1% · 2,32% | 0,0% · 1,47% | 0,4% · 1,82% | 2,0% · 2,14% |
| goud + BTC ×0,5 (N96) | 12,4% · 2,75% | 0,0% · 1,79% | **0,6% · 2,28%** | 3,5% · 2,64% |
| goud + BTC/ETH ×0,3 (N96) | 15,1% · 2,58% | 0,0% · 1,63% | 0,6% · 2,06% | 4,5% · 2,47% |
| goud + BTC/ETH ×0,3 (N168 X48) | 12,3% · 2,74% | 0,0% · 1,75% | 0,4% · 2,16% | 2,6% · 2,56% |
| goud + BTC/ETH ×0,5 (N96) | 24,8% · 2,69% | 0,1% · 1,74% | 2,4% · 2,22% | 10,0% · 2,63% |
(eruit binnen 12 mnd · uitbetaald/mnd). De strenge rem 2/0,3 verlaagt de uitval sterk. Crypto verhoogt 2023 (goud doorlopend +8% → +40–62%).

**XAUUSD M5** (gebruiker, `Team-van-Wijk/marktdata-mt5/XAUUSD+_M5_...csv`, 2023-01-03 t/m 2026-12-18; `data/mt5new/M5.csv`). ChatGPT (lab2887, eigen regel VierLos op deze M5): hoog 16/33/17/50 met 13/11/0/3 onvolledige starts (op eigen bron 25/44/33/51).
- Engine: `engP` roept nu optioneel `S.sub()` aan per uitvoeringsbalk (instap binnen het uur). `combo` en `wrap` geven `sub` door.
- `stratG` met `{M5}`: signaal en instap op het 5-min-moment (box 00:00–00:55, uitbraak op M5-slot 01:00–01:50, anders 30-min-beweging tot 01:50, instap volgende M5). Signaaldagen: 979 van ChatGPT's 980.
- Per trade (8R, M5): mee −0,12/+0,18/−0,07/+0,48; tegen −0,11/+0,07/+0,20/−0,15.
- `stratA5.cjs` (adaptief op M5-instap), challenge `p21.cjs` (r 0,8, alles op M5): A5 N120 d2 hoog 0/11/10/24; G mee 11/27/20/46; L48 26/29/44/27; L48 ×1 + A5 ×0,5 hoog 20/27/44/33. **Adaptief met precieze instap werkt niet.**
- Ronde-10-combinatie (A met instap om 02:00 UTC) op M5-uitvoering (`p22.cjs`): challenge echt 27/33/47/36, hoog 26/26/48/36; funded r 0,4 + rem 3/0,5: echt 0% · 2,76%/mnd, hoog 0% · 2,53%/mnd. A alleen hoog 9/22/36/29, funded 1,19%.
Conclusie: de ronde-10-combinatie blijft overeind bij fijnere uitvoering, maar het voordeel van A hangt af van het instapmoment (02:00 UTC i.p.v. het signaalmoment) — dat wijst op toevalsgevoeligheid. Beste funded-kandidaat met kleine kans eruit: goud (L48 ×0,7 + A ×0,8) + BTC ×0,5, r 0,4, rem 2/0,3: ≈2,3%/mnd, ~0,6% eruit (stresstest, hoog).

## Bouw V27.34 + EA 2.21 — funded goud + BTC op 0,40% (2026-12-19)
- Kantoor: pakket "Funded-portefeuille: goud trend + Azië-signaal + BTC-trend (0,40%)" met drie onderdelen (goud L48 ×0,7 U4 stap 0,5; Azië-regel A ×0,8, instap 02:00–02:15 UTC; BTC N96 X24 U2 stap 1 ×0,5), vast basisrisico 0,40%, rem 2/0,3 t.o.v. startkapitaal. Beheer elk uur (trend: stop naar laagste punt 24 uur; Azië: BE ≥1R vanaf 13 UTC, vastzetten ≥2R, 08:00-NY-regel, uit om 17 UTC, ook short).
- EA 2.21: schrijft eens per uur `candles\XAUUSD-lang.txt` (7000 H1 + 28000 M15, UTC per candle met NY+7-zomertijdregel). Brug: route `/tvw/gold-history`, meerdere goudposities toegestaan voor de funded-onderdelen.
- Pariteit (`o2/ktest1-3.cjs`): keuze mee/tegen 901/901 dagen gelijk aan `stratA` (ook met afgekapte historie 7000/28000: 20/20); Azië-beheer per uur 830/830 trades gelijk aan `stratG.manage/exit`; trend-instapniveau, stop en meeschuivende stop 0 afwijkingen (goud 629, BTC 1149 controles).
- Ketentest (`checks/fund-e2e*.cjs`, nagebootste EA + klok op 18-12-2026 02:00:30 UTC): Azië-LONG verstuurd met risico 0,32%, stopverzoek trend-eenheid, rem ×0,3 → 0,24, short-beheer sluit om 17 UTC. Niet getest: compileren van de EA in MetaEditor.

## Ronde 13 — gewichten, ETH en getrapte rem (2026-12-19)
`p25/p26/p27.cjs`, hoge kosten, blok-bootstrap 4000 × 12 mnd, uitbetaling elke 14 dagen boven 100. Gewichten = goud-trend, Azië (A), BTC, ETH.
- ETH ×0,3 erbij: slechter (bv. .7/.8/.5/.3 rem r0,4: 1,0% eruit · 2,22% i.p.v. 0,6% · 2,28%). Afgewezen.
- Risico omhoog boven de start (×1,5 vanaf 101): uitval 7–12% bij r0,4. Afgewezen.
- Meer Azië/minder trend (.5/1/.5): iets veiliger, iets minder rendement; geen duidelijke winst.
- **Getrapte rem "rem3"**: risico ×0,7 onder 99,5 · ×0,4 onder 98 · ×0,25 onder 96 (t.o.v. start 100). Zelfde mix .7/.8/.5:
| Regel | r 0,4 | r 0,45 | r 0,5 |
|---|---|---|---|
| rem 2/0,3 (V27.34) | 0,6% · 2,28% | — | 3,5% · 2,64% |
| rem3 | ≈0,1–0,5% · 2,26–2,44% | 0,1–0,9% · 2,47–2,69% | 0,6–1,9% · 2,66–2,91% |
(eruit na 12 mnd · uitbetaald/mnd; bereik over zaden 7/11/23 en blokken 10/20/40 dagen.)
Conclusie: rem3 met r 0,45 geeft ≈2,5–2,7%/mnd bij ≤1% kans eruit — +0,2–0,3%/mnd t.o.v. V27.34 bij gelijke of lagere uitval. Robuust over zaden en bloklengtes. 3%/mnd blijft samengaan met ~10%+ uitval.

## Bouw V27.35 (2026-12-19)
Funded-pakket naar basisrisico 0,45% met rem in stappen (×0,7 > 0,5%, ×0,4 > 2%, ×0,25 > 4% onder start), zoals ronde 13. Ketentest: Azië-order 0,36%; rem 0,56 / 0,32 / 0,20 bij 0,7 / 2,9 / 4,8% onder de start; geen paginafouten. Oude pakketnaam (0,40%) wordt omgezet.

## Ronde 14 — oorzaak uitval, structuur en noodrem (2026-12-19)
`p28.cjs` (rem3, hoge kosten, bootstrap 4000 × 12 mnd; optie `real` = echte volgorde, start elke week).
- Uitval is vrijwel altijd **totaalverlies** (langzaam wegzakken), niet dagverlies (basis r0,5: dag 0 / totaal 39 paden).
- Structuur (r0,45 · r0,5, eruit · %/mnd): basis 0,5%·2,51 | 1,0%·2,66; goud-stap 1 ATR 0,3·2,53 | 0,7·2,72; U3 0,3·2,27 | 0,6·2,48; U5 slechter (dagverlies); X12 veiliger maar minder; X36/sk2,5/2e trend N120: slechter; BTC U3 0,8·2,63 | 2,4·2,87; BTC N72 ongeveer gelijk.
- **Noodrem** ×0,1 onder 94 (bovenop rem3): totaalverlies-uitval verdwijnt (stap1: r0,5 0,0%·2,66; r0,55 1,2%·2,81, alleen nog dagverlies).
- **c1 = goud-stap 1 + BTC U3 + noodrem**: r0,5 0,0–0,1% eruit · 2,83–3,10%/mnd over zaden 7/23 en blokken 10/40; r0,55 0,1–1,2% · 2,95–3,19%; r0,6 7–15% (dagverlies).
- Echte volgorde (183 weekstarts, 12 mnd): c1 r0,45 0 eruit · 3,11%/mnd; **r0,5 0 eruit · 3,32%/mnd, laagste saldo 92,1**; r0,55 8 eruit · 3,50%/mnd. V27.35 (r0,45 rem3): 0 eruit · 2,94%.
- Gebouwd als V27.36 (0,50%, noodrem, stap 1, BTC U3). Pariteit trend 0 afwijkingen; ketentest Azië-order 0,40%, rem 0,7/0,4/0,25/0,1.
Beperking: 2023–2026 = sterke goudhausse; r0,55 al randgeval op echte volgorde.

## Ronde 15 — uitbetaalbuffer en dagstop (2026-12-19)
`p28.cjs` met `pay` (buf = neem op tot 100+B; drempel = neem alles op zodra ≥100+B) en `dayStop`. Basis c1 (V27.36).
| Variant | bootstrap r0,5 (zaden/blokken) | echte volgorde r0,5 |
|---|---|---|
| c1, alles opnemen | 0,0–0,1% · 2,83–3,10% | 0/183 · 3,32% |
| buffer 1% | 0,0% · 2,98% | 0/183 · 3,49% |
| buffer 2% | 0,0% · 3,09% | 0/183 · 3,57% |
| **buffer 3%** | **0,0–0,1% · 3,17–3,43%** | **0/183 · 3,57%** |
| buffer 4–5% | 0,1% · 3,25–3,29% | 0/183 · 3,56% |
| drempel 2% | 0,0% · 2,87% | — |
r0,55 met buffer: 0,7–3,4% eruit (dagverlies) → niet doen.
- Dagstop via `sz` (bal < dagstart-equity −x%): rendement −0,4%/mnd; vergelijking gebruikt gerealiseerd saldo tegen equity incl. open winst → blokkeert te vaak. Niet bruikbaar zo; verworpen.
- V27.37: alleen uitbetaaladvies (3% buffer) in kantoor + LEESMIJ. Voorbehoud: FTMO-regels voor gedeeltelijke uitbetaling controleren.

## Ronde 16 — kicks bij hoger risico (V27.38)
- Oorzaak bij r≥0.55: dagkicks door teruglopende open winst naar trailing stops (bv. 2026-01-29, −7,8% volle schaal).
- Equity-stop (t.o.v. dagstart, engine `eqStop`): triggert nauwelijks, geen effect. Verworpen.
- riskCap op nieuwe instappen: lagere opbrengst, dagkicks blijven. Verworpen.
- eqCap (open risico-tot-stop incl. open winst > X% vermogen → stops evenredig strakker, per M15): werkt.
  Buffer 3, hoge kosten: cap4.5 r0.6 → bootstrap 0,0–0,1% eruit, 3,58–3,91%/mnd; echt 0/183, 4,25%/mnd, laagste 92,3.
  r0.65 → 0,0–0,2%, 3,73–4,01; r0.7 → 0,1–0,5%, 3,91–4,33 (x3 kosten 0,3–1,1%).
  cap4.5 r0.6 x3 kosten → 0,0–0,3%, 2,95–3,18; echt 0/183, 3,20. Zonder buffer 3,16–3,47.
  cap3 kost opbrengst, cap4 ≈ cap4.5, cap5 r0.6 0,0%, 3,62–3,90.
- Gekozen: r0.6 + cap 4,5% (× remfactor). Script `o2/p32.cjs X r cost BUF riskCap eqCap`.
- Kantoor-e2e: plafond geeft modify-stop met ":cap:"-plan, Azië-order risico 0,48, remstappen ok, geen paginafouten.

## Ronde 17 — challenge met de funded-portefeuille, en de tijdslimiet (2026-12-20)
- Funded-tactiek 1.0 (V27.38) opgeslagen in GitHub: `Team-van-Wijk/funded-tactiek-1.0/` (branch `claude/sleepy-ritchie-6cax1d`).
- **FTMO 2-Step heeft geen tijdslimiet meer** (ftmo.com/en/2-step-challenge: "Trading Period: Unlimited", gecontroleerd door derden nov/dec 2026). De 90-dagengrens is een eigen doel.
- `o2/p35.cjs` (90 d, raster r .6–1.12 × cap 0/3/4,5/6 × rem): plafond ≈ 30/61 in het zwakste jaar, gemiddeld ≈ 55–59%. Zonder rem vooral f1-max (2023, 2026); met rem 0% verlies maar tijdgebrek.
- `o2/p36.cjs` (JSON {r,rem,cap,D,cost}; rem 1 = getrapt ×.7/.4/.25/.1 t.o.v. fasestart; 61 starts/jaar tot einde data − D):

| Instelling (hoog) | 90 d | 180 d | 365 d (2023/2024/2025) | Door verlies (365 d) | Mediaan / p90 dagen |
|---|---|---|---|---|---|
| r0,6 + rem | 45% | 62% | 54/61/61 → 96% | 0% | 89 / 259 |
| r0,8 + rem | 51% | 71% | 57/58/61 → 96% | 0% | 72 / 277 |
| r1,0 + rem | 55% | 74% | 56/57/61 → 95% | 0% | 68 / 254 |
| r1,12 + rem | 56% | 69% | 54/61/61 → 96% | 2% | 68 / 240 |
| r1,0 zonder rem | 59% | 56% | 63% | 37% | 27 / 54 |
| r0,8 + rem, x3 kosten | – | – | 45/51/61 → 86% | 0% | 73 / 260 |
| r1,0 + rem, x3 kosten | – | 66% | 41/54/61 → 85% | 3% | 65 / 236 |

- Varianten zonder winst: meer risico boven +2% (`boost`), zachtere rem (13% verlies), cap 0 vs 4,5 (gelijk).
- Conclusie: binnen 90 d blijft het plafond ≈ 50–55%. Zonder deadline haalt de funded-portefeuille op r0,8 + rem ≈ 96% (hoog) / 86% (x3) binnen 365 d, met 0% verloren accounts; de rest loopt nog. 2023/2024 haalt 52/61 bij hoge kosten.
- Beperkingen: 2026-starts niet te toetsen over 365 d (data t/m dec 2026; bij 180 d is 2026 zwak: 35/61, alleen tijd); 2025-starts deels afgekapt; zelfde data als waarop de funded-instellingen gekozen zijn; long-only goud/BTC in een stijgende markt.

## Ronde 18 — tactiek 1.1 gebouwd (V27.39, EA 2.22) en getoetst met bootstrap (2026-12-20)
- Kantoor: pakket "Challenge-portefeuille … (0,80%) · tactiek 1.1" (`tvwChalPack`, `tvwFundMode`, `tvwFundRiskNow`, `tvwChalGoal`). Bij vermogen ≥ start × (1 + fasedoel uit het FTMO-profiel) sluit het kantoor de pakketposities en plaatst het geen orders.
- EA 2.22: inputs `ChallengeStartSaldo`, `ChallengeDoelPct`; sluit alles en weigert nieuwe orders na het doel.
- Ketentest (`checks/fund-e2e3.cjs`, CSTART): start 100000 → Azië-order risico 0,64, stopverzoek plafond; start 90000 → "Fasedoel 10% gehaald", CLOSE 91001, geen ORDER; funded-stand blijft 0,48; geen paginafouten. GitHub: `Team-van-Wijk/tactiek-1.1-challenge/`.
- Risico per fase (`p36`, r/r2): 0,8/0,6 … 1/0,8 alle 94–97% binnen 365 d; geen winst, niet ingebouwd.
- Bootstrap (`o2/p37.cjs r cost cap horizon`, dagreeks motor r1 met plafond cap/r, 4000 paden, zaad/blok 7/20, 23/10, 23/40):

| r | kosten | 90 d | 180 d | 365 d | 3 jaar | verloren |
|---|---|---|---|---|---|---|
| 0,6 | hoog | 40–46% | 63–67% | 83–85% | 99–100% | 0,0–0,4% |
| 0,7 | hoog | 43–48% | 63–68% | 82–85% | 98–100% | 0,0–1,1% |
| 0,8 | hoog | 43–48% | 64–67% | 80–84% | 97–99% | 0,6–2,3% |
| 0,6 | x3 | 35–41% | 56–59% | 76% | 95–96% | 0,0–1,7% |
| 0,7 | x3 | 39–43% | 57–61% | 76–77% | 94–96% | 0,6–3,0% |
| 0,8 | x3 | 35–43% | 53–59% | 73–76% | 91–94% | 2,8–5,9% |
| 1,0 | hoog | 41–47% | 59–63% | 74–77% | – | 7,6–11,4% (1 jaar) |

- Echte volgorde r0,7: hoog 48/73/96% (90/180/365 d), x3 46/64/88%, 0% verloren.
- Conclusie: bootstrap is strenger dan de echte volgorde (96% → ~82% binnen een jaar). Uiteindelijk (3 jaar) slaagt 97–99% op 0,80% bij hoge kosten. Bij hoge broker-kosten halveert 0,70% de verlieskans voor bijna dezelfde snelheid binnen een jaar.

## Ronde 19 — meer slagingen binnen 90 dagen? (2026-12-20)
`o2/p38.cjs` (JSON {r,a,mx,gs,gsTf,bs,eth,aw,tw,bw,tu,ts,D,cost}), basis = tactiek 1.1 op r0,7 + rem + plafond 4,5: 90 d hoog 21/25/46/26 = 48%, x3 46%.

| Variant (90 d, hoog) | Jaren | Totaal | Oordeel |
|---|---|---|---|
| goud-short (D1-EMA50) ×0,5 / ×0,7, EMA20, zonder filter | 15–23 / 24–25 / 45–47 / 22–25 | 45–48% | geen winst |
| ETH-trend ×0,3 / ×0,5 | 17–19 / 27–28 / 49–50 / 19–24 | 47–49% | zwakste jaar slechter |
| inhaalregel (risico × (1 + a·achterstand), max 1,3–1,8) | 22–24 / 25 / 43–45 / 26–27 | 48–49% | 0,4–0,8% verlies, geen winst |
| BTC-short (EMA50) ×0,3 | 23 / 26 / 47 / 30 | 52% | x3: 45% (geen winst) |
| BTC-short ×0,3 + r0,9 / r1,0 | 25–28 / 27–29 / 50–53 / 31–32 | 56–57% | meer risico = meer verliesrisico |
| goud 6 eenheden, stap 0,75 ATR (± BTC-short) | 27–28 / 26–27 / 50–51 / 26–29 | 54–55% | buren 4/5/8 eenheden 50–53%; x3 48%; **bootstrap 4,8–6,0% verloren** (basis 0,0–0,9%) → afgewezen |

Conclusie: binnen 90 dagen blijft het plafond ≈ 50–57% met deze markten; elke extra winst daarboven komt met meer kans op een verloren account. Gebouwd: V27.40 = tactiek 1.1 op 0,70% (geen andere wijziging). Echte vooruitgang in 90 dagen vraagt een nieuw, weinig gecorreleerd voordeel (indices/FX: MT5-exports US500, US100, GER40, EURUSD, USDJPY nodig).

## Ronde 20 — 85% per jaar? 2026 als knelpunt (2026-12-20)
- `o2/p36b.cjs` / `p38.cjs` optie `y26`: 2026-starts 1 jan – 1 mrt, looptijd tot einde data (1 dec 2026).
- Tactiek 1.1 r0,7 hoog, zonder deadline (max 1 jaar): 2023 57/61, 2024 57/61, 2025 61/61*, **2026 13/61** (alleen tijd, 0 verloren). x3: 48/52/61/13. r0,6/0,8: 2026 0/61 resp. 10/61.
- Maandrendement per onderdeel (`o2/p39.cjs`, elk los op r0,7): mrt–jul 2026 verliezen alle drie tegelijk (som −9, −15, +1, −6, +3%); daarna aug +42%, maar de rem staat dan op ×0,1–0,4 en het herstel komt te klein binnen.
- Geprobeerd: D1-EMA-trendfilter goud (20/50/100) en BTC (50): 90 d 43–49%, 2023 en 2026 slechter; milde noodrem ×0,25: 2,5% (90 d) en 21,7% (1 jaar) verloren. Afgewezen.
- Conclusie: 85% in elk jaar is niet gehaald. Binnen 90 dagen 34/41/75/43%; zonder deadline 93/93/100% maar 2026 21%. Knelpunt is een periode waarin goud-trend, Azië en BTC samen verliezen; dat vraagt een ander voordeel (indices/FX).

## Ronde 21 — dagmarkten en resultaatlijn-filter (2026-12-20)
- Data: ETF-dag (SPY, QQQ, DIA, IWM, EWG; t/m 2026-08-28, `data/etf/`), FX-dag Alpha Vantage (EURUSD, USDCHF, USDJPY t/m 2026-12-18, `data/av/*_d1.csv`). Lader `o2/mktD.cjs`. Oude FX/index-H1 (`data/fz_*`, `data/*h1.csv`) eindigen 2020–2022: onbruikbaar.
- Dag-Donchian (N20/50/100, beide richtingen, `p40.cjs`): −6…+5%/jaar per markt, mrt–jul 2026 negatief. Index-dip RSI2 boven SMA200 (`p41.cjs`): ≈ +1%/jaar per markt, mrt–jul 2026 ≈ 0. Geen bijdrage.
- **Resultaatlijn-filter** (`p38.cjs` opties ef, eg; engP geeft nu `t` aan `sz`): schaduwcurve = pakket op r1 zonder limiet; staat die (gisteren) onder haar gemiddelde van de laatste ef handelsdagen, dan risico × eg. Alleen verleden.
  - Zonder deadline (max 1 jaar; 2026: starts jan–mrt tot 1 dec), hoog: basis 57/57/61/13; ef60 eg0,5 **56/61/61/61**; ef45/80 eg0,5 56–57/61/61/61; ef25–80 eg0,3: zwakste jaar 51–57; ef20: 2026 10 (uitschieter). Echt (real): 57/61/61/61 (basis 58/61/61/15).
  - x3 kosten: ef40–80: 2023 44–52, 2024 46–57, 2025 61, **2026 14–32** → niet robuust.
  - 90 d: 46–48% (geen winst); 180 d: 70% (x3 66%).
  - Bootstrap (`p37f.cjs`, filter op de eigen schaduwcurve per pad): 1 jaar 81–83% (zonder filter 82–85%), verloren 0,0% (zonder 0,0–0,5%). Blokken 10–40 d zijn korter dan het filter, dus deze toets onderschat het filter; echte volgorde 2026 is in feite één marktperiode (61 overlappende starts).
- Stand: doel ≥ 52/61 per jaar zonder deadline gehaald bij hoge en echte kosten met ef60 eg0,5; niet bij x3 en niet binnen 90 dagen. Bouwen vraagt in het kantoor een eigen schaduwsimulatie van het pakket over de laatste ≥ 60 handelsdagen (nieuwe challenge-rekening heeft geen eigen historie).

## Ronde 22 — tactiek 1.2 gebouwd (V27.41, EA 2.23) en de 90-dagengrens (2026-12-20)
- Filter met alleen goud in de schaduw werkt niet (2026 13–21/61): BTC hoort erbij. EA 2.23 schrijft `candles\BTCUSD-lang.txt` (H1 3000, M15 12000) en spread in beide lange bestanden; brug `/tvw/btc-history`.
- Venstertoets (`o2/p42.cjs`): goud 7000/28000 + BTC 3000/12000 geeft 91/91 dezelfde filterstand als volledige historie (goud 4000/16000: 85/91).
- Kantoor: onderzoekscode ingebed (`o2/bundle-shadow.cjs` → `shadow-block.js`), `tvwShadowCompute`, pakket `tvwChalPack12`. Pariteit `checks/shadow-parity.cjs`: 76/76. Ketentest `checks/fund-e2e4.cjs` (18-12-2026): stand onder gemiddelde (288,5 < 310,6; onderzoek ook onder), Azië-order 0,28%; 1.0 blijft 0,48, 1.1 0,56; geen paginafouten. GitHub `Team-van-Wijk/tactiek-1.2-challenge/`.
- 90 dagen, hoog (`p38`): meer risico boven het gemiddelde (eu 1,3–2): 50–53%, verlies tot 0,8%; gewichten Azië ×1,1–1,25 / trend / BTC: 48–56% (= meer risico). Geen doorbraak.
- **Bovengrens** (`o2/p43.cjs`): schaduwcurve op vast risico 0,3–2,5 zonder rem; per start haalt het pakket beide fases binnen 90 dagen? Beste vaste risico 0,7: 29/23/48/29. **Achteraf het beste risico per start gekozen: 35/37/57/34.** Dus met goud-trend + Azië + BTC is 52/61 binnen 90 dagen in 2023, 2024 en 2026 niet haalbaar, wat de inzetregel ook is. Vraagt een nieuw voordeel (indices/FX H1+M15 MT5-exports).

## Ronde 23 — Herhaling hoofdstuk 4 en inventarisatie hoofdstuk 7
- Uitgangspunt 094869eb op claude/sleepy-ritchie-6cax1d. Alle negen commando's uit OVERDRACHT.md §4 uitgevoerd. mt5: 23.468 H1 en 93.792 M15 goudbalken, nul OHLC-fouten. Wel 29 intervallen van minstens drie uur binnen de week per reeks. Niet ieder interval is een datafout.
- p38 90 dagen high per startjaar 2023 / 2024 / 2025 / 2026: 1.1 21/25/46/26 en 1.2 20/25/46/25, telkens uit 61. 1.2 bij 365 dagen 56/61/61 voor 2023–2025. p43 35/37/57/34 is een achterafselectie uit geschaalde dagpaden, geen bewezen bovengrens voor andere regels, geen uitvoerbaar plan en geen toets van vier aparte handelsdagen.
- p36b met het getoonde commando geeft 57/57/61 en bevat GEEN 2026. Met y26=true is de aanvullende 2026-uitkomst 13/61. p38 met ef60, eg0.5, D365 en y26=true geeft 61/61 in 2026 op het verkorte rooster (1 januari t/m 1 maart, uiterlijk 1 december). Dat is geen 90-dagentoets.
- p37f standaard 90 dagen 43/44/48% per bootstrap, gemodelleerde verliezen over de volledige looptijd 0,3/0/0,5%. Herhaald met EF=60 EG=0.5: 42/42/47% en nul waargenomen verliezen. Geen garantie.
- shadow-parity 76/76. fund-run met fund-e2e4: fouten [], fictieve goudorder 0,28%. Systeem-Chromium via Playwright in een schone kopie, bestaande processen niet beëindigd. Geen echte demo of liveorders.

## Ronde 24 — Beschikbare markten en vier instapdagen
- `node o2/p44.cjs` en inventarisatie van alle zes Git-branches: geen bruikbare MT5-paren H1 + M15 voor US500, US100, GER40, EURUSD of USDJPY. Dagkoersen zijn geen vervanging. Volgens gebruikerskeuze niet inzetten. Geen fictieve kosten of nieuwe marktdefinities.
- De standaardmotor schat ontbrekende handelsdagen na een bereikt doel door 1,4 kalenderdag per dag toe te voegen. Nieuwe onderzoeksoptie strictDays telt echte gesimuleerde instapdagen en laat de strategie doorhandelen totdat doel en minimumdagen tegelijk zijn gehaald. Dit kan afwijken van het kantoor dat bij het doel stopt. Bestaande standaarduitkomst 1.2 opnieuw gecontroleerd.
- `node o2/p38.cjs '{"D":90,"strictDays":true}'` geeft 21/24/46/25, met ef 60 en eg 0.5 wordt dit 20/24/46/24, met daarnaast cost x3 16/23/40/24. Zwakste jaar 2023. De motor gebruikt bij BTC eerst M30 tot er M15 is. De starts overlappen, het gaat om startjaren, geen demo.

## Ronde 25 — Losse marktproef met de beschikbare MT5-data
- `node o2/p45.cjs` geeft maandcijfers (opgesplitst in p45-high.csv en p45-x3.csv). Alleen goud verhandeld. Zes afgesloten BTC-uren met één uur vertraging als signaal als goud in die zes uur minder dan één ATR bewoog van open naar slot. Richting +1 volgt BTC, -1 draait om. Drempels 1,5 / 2 / 2,5 ATR. Gepland 0,35% per order, stop 2 ATR, tijdsuitstap na zes uur. Geen nieuwe markt of extra koersbron.
- Rendement via opeenvolgende maandreferenties, 2026 t/m november. Bij drempel 2 en high geeft volgen per jaar −4,62 / +3,00 / +5,28 / −2,57%. Tegenrichting −0,35 / −5,07 / −2,51 / +2,97%. Bij x3 volgen −5,06 / +2,56 / +4,50 / −2,73%. Geen van de zes regels positief in elk jaar. Dit zijn afzonderlijke simulaties zonder challengegrenzen, geen FTMO-slagingspercentages.

## Ronde 26 — Toevoeging aan het pakket, geen nieuwe tactiek
- `node o2/p38.cjs '{"D":90,"ef":60,"eg":0.5,"strictDays":true,"impuls":1}'`. Ook met impuls -1 en beide met cost x3. Drempel 2, gewicht 0,5. Het extra signaal zit ook in de schaduw. Alleen bestaande MT5-markten. De controle zonder impuls is ronde 24.
- High: basis 20/24/46/24, volgen 15/24/48/24, tegenrichting 20/24/41/20. X3: basis 16/23/40/24, volgen 8/24/40/21, tegenrichting 16/24/39/20. Telkens 61 starts per jaar, nul gemodelleerde verliesgrensoverschrijdingen in deze proeven.
- `node o2/p46.cjs` herhaalt p43 met dezelfde volgorde van de onderdelen als p38. Achterafselectie basis 35/37/57/34, volgen 34/39/57/34, tegenrichting 35/35/56/34. Geen voldoende stabiele verbetering, geen inbouw van 1.3. Geen onafhankelijke demo. Geen intradaytest van de vijf ontbrekende markten.

## Ronde 27 — Extra trendorders en stopdekking
- Vooraf: test bij tactiek 1.2 of wachten met een extra trendpositie tot de stop op de oudste nog open positie ten minste de instap dekt, de challenge verbetert. Vergelijk met de gezamenlijke stopwaarde per trend, halve grootte zolang ongedekt, en alleen goud of BTC. Exclusief toekomstige kosten en koerssprongen. Eén regel voor alle jaren. Geen extra markten.
- Reproductie: `bash o2/p47.sh`. Beide fases maximaal 90 dagen samen, strictDays, ef60 eg0,5, geplande risico's gemaximeerd op 0,90% per positie. Dezelfde regel geldt voor de schaduw. Gelijke 61 startdatums per jaar voor iedere variant.
- High per startjaar 2023 / 2024 / 2025 / 2026: basis 20/24/46/24, eerste 4/20/36/17, portefeuille 1/19/33/18, half 17/24/35/20, goud 21/24/32/18, BTC 12/22/46/23. Geen van de vijf varianten verbetert het minimum. Bij x3 geen verbetering ten opzichte van 16/23/40/24. Zie o2/p47-resultaat.txt. Geen inzetwijziging. De extra order wordt beoordeeld bij de strategieaanvraag, niet opnieuw bij uitvoering.

## Ronde 28 — Datadekking en laatste prijzen
- `node o2/p47-dekking.cjs` (o2/p47-dekking.txt). Voor de standaardperiode zijn 39 gouduren en 52 BTC-uren onvolledig opgebouwd uit de verwachte subbalken. Volledige uren stemmen allemaal overeen in open, hoog, laag, slot. Dit detecteert geen uren die in beide reeksen ontbreken. BTC gebruikt eerst M30 en daarna M15. Goud M5 wordt in deze portefeuille niet gebruikt.
- Vanaf 1 december 2026 vallen 1288 goud- en 1777 BTC-balken buiten de standaardmeting. `node o2/p38.cjs '{"D":90,"strictDays":true,"ef":60,"eg":0.5,"through18":true}'` neemt de gedeelde periode t/m 18 december mee. Uitkomst 20/24/46/23, met cost x3 16/23/40/23. Het rooster van 61 starts in 2026 verschuift, de andere startjaren blijven gelijk. Geen onafhankelijke bevestiging. Doel niet bereikt. Geen demo of liveorders.

## Ronde 29 — Volledige uren voor nieuwe orders
- `bash o2/p48.sh` met dezelfde XAU + BTC, strictDays, ef60 eg0,5 en 90 dagen als ronde 27. In volgorde 2023/24/25/26 per 61 starts bij high. Basis en vorig waargenomen uur volledig allebei 20/24/46/24. Na 1, 3 of 6 volledige aansluitende klokuren 18/24/44/20, 15/24/41/19 en 14/22/33/18. Ook reguliere pauzes tellen mee. Geen verbetering.
- Alleen nieuwe orders geweerd, ook bij een ontbrekende eerdere deelbalk in het lopende uur. Synthetische test met afgekapt verleden geslaagd. Ontbrekende stopprijzen blijven onbekend. Geen correctie van H1-beheer of overlappende BTC-balk bij wissel M30/M15. Zie o2/p48-resultaat.txt.

## Ronde 30 — Afgewezen goud­uitbraak
- `bash o2/p49.sh`. Na overschrijding van het uiterste van 48 vorige uren en slot terug binnen die grens in de andere helft van de balk, instap bij doorbraak van de andere kant in het volgende handelsuur. Dubbele uitbraak uitgesloten. Stopafstand balkbereik + 0,25 ATR48, gewicht 0,5. Extra naast de basis. Tegengestelde posities mogelijk in simulatie.
- High kort 1R 19/24/36/24, lang 1R 21/24/47/23, beide 1R 20/24/40/25, kort 2R 20/24/41/23. Eén start beter in het zwakste jaar bij lang, één slechter in 2026. Zie o2/p49-resultaat.txt. Overlappende starts en selectie op dezelfde koersen, geen onafhankelijk bewijs.
- Bij x3 (spread en commissie ×2,5 en slip 0,01% voor stoporders) zakt lang naar 14/22/39/23 tegen basis 16/23/40/24. Geen invoering.

## Ronde 31 — Uitval per fase en doorlopende jaarproef
- `bash o2/p50.sh` met dezelfde basis, nu t/m 18 december 2026. Zie o2/p50-resultaat.txt. High 20/24/46/23. Tijd tekort fase 1 bij 28/27/8/33 starts, daarna nog 13/10/7/5 in fase 2. Aparte jaarproef met jaarlijks een nieuwe rekening, zonder winstdoel of opnames, gewaardeerd inclusief open posities bij laatste slot. High raakt in 2024–2026 de gesimuleerde daggrens, x3 in 2025 en 2026. De motor neemt bij dagwissel de hoogste van saldo en rekeningwaarde als referentie. Dit kan strenger zijn dan een toets op alleen saldo. Geen formele FTMO-validatie.

## Ronde 32 — Vast risicobudget
- `bash o2/p51.sh` idem, positiegrootte op maximaal beginsaldo en gezamenlijke stopafstand na de balk teruggebracht tot maximaal 3% van de laagste van beginwaarde en actuele rekeningwaarde. Geen harde limiet binnen de balk. Schaduw blijft proportioneel met aangepaste cap/r. Gepland stoprisico per trade onder 0,90% exclusief kosten en koerssprongen.
- High 18/24/39/20 en jaarproeven +31,94/+29,48/+71,68/+8,74%. X3 14/24/39/20 en +22,13/+22,21/+66,43/+6,22%. Zie o2/p51-resultaat.txt. Minder grensproblemen, slagingsdoel gemist. 2026 gedeeltelijk. Geen onafhankelijke demo, liveorders of wijziging aan geleverde tactieken. Vervolg in apart log met verwijzing hier, onderzoek vooral trage fase 1.

[Vervolg vanaf ronde 33](onderzoek-vanaf-33.md)
