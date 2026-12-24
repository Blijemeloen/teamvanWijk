# Overdracht onderzoek Team van Wijk (voor ChatGPT / Codex of een andere assistent)

Lees dit eerst, daarna `Team-van-Wijk-onderzoek.md` (het volledige onderzoekslog, ronde 1–32; vervolg in `onderzoek-vanaf-33.md`, `onderzoek-vanaf-96.md`, `onderzoek-vanaf-100.md`, `onderzoek-vanaf-107.md`, `onderzoek-vanaf-111.md`, `onderzoek-vanaf-116.md`, `onderzoek-vanaf-122.md` en `onderzoek-vanaf-128.md`).

Mappen in deze repo: `Cas van Wijk/` (werkmap: onderzoek, marktdata, oudere tactieken), `Beste trade strategie/` (Snel Challenge = 1.3, Geen haast altijd slagen = 1.2), `Yvo van Wijk/`, `Cas leijenhorst/`. Oudere logregels noemen nog de vroegere map `Team-van-Wijk/`.
Alles hieronder is te reproduceren met Node.js 18+ zonder extra pakketten (alleen de paginatest gebruikt Playwright).

## 1. Doel van de gebruiker

- Markt: XAU/USD (plus BTCUSD als tweede markt in het pakket). Beoordeel **alleen 2023 en later**.
  Sinds 22 december 2026 mag 2007–2022 als extra controle en informatiebron (goud OANDA, BTC Binance; `oud/`). Zet oude jaren altijd apart.
- Sinds 22 december 2026 ook aandacht voor **forex** (euro, dollar, yen): alles onthouden wat er aan koersen is en melden als de prijs op een vaak bezocht niveau of orderblock komt. Daarvoor is het programma `../forex-geheugen/`.
- FTMO 2-Step, 10k-account, hefboom 1:100. Fase 1 +10%, fase 2 +5%. Dagverlies 5%, max verlies 10% (statisch).
  Minstens 4 handelsdagen per fase. FTMO zelf heeft geen tijdslimiet.
- **Hoofddoel sinds 24 december 2026: beide fases samen binnen een half jaar (180 dagen)**, in elk startjaar zo vaak mogelijk, streven 85% (vraag van Cas: "Ja, verbeter 1.3 Plus voor een half jaar"). 1.3 Plus staat daar bij FTMO-kosten op 53/58/83/69% (2023–2026, samen 66%); zie ronde 129 in `onderzoek-vanaf-128.md`. Alles hieronder over 90 dagen is het oude doel.
- **Oude hoofddoel: beide fases samen binnen 90 dagen** halen in ≥ 52 van 61 verspreide starts (85%), **in elk jaar**. Beste tactiek daarvoor is **1.3**. Dit doel is nog niet gehaald (53% met hoge kosten, zwakste jaar 41%). Met een nieuwe challenge na elk verlies (hoogstens vijf, ronde 107) is het 85% samen, zwakste jaar 70%.
  **Met de kosten die FTMO eind 2026 echt rekent** (goudspread 47–55 cent tegen 7–10 cent in de MT5-export, rente 1,7 bp per nacht op goud en 8,3 bp op BTC) haalt 1.3 49% op de MT5-koersen en 42% op OANDA, zwakste jaar 37% en 26%. De herstart: 80% en 77%, zwakste jaar 59% (ronde 110). Het kantoor nagebootst met hele lots op 10.000 dollar: 45–48% en 39–44%, herstart 74–78% en 71–72% (ronde 111). **Met hoogstens 2 challenges** haalt de herstart (de "snelle versie") bij FTMO-kosten 73%, zwakste jaar 50%, in het nagebootste kantoor 67–74% op de MT5-koersen en 63–64% op OANDA (V27.49); 1.3 met dezelfde 2 dagen controle 45%. De snelle versie zit na een ja van Cas (23 december 2026) als aparte tactiek in het kantoor, V27.49, **alleen voor een demo**. Reken nieuwe voorstellen altijd ook daarmee, zie sectie 4.
  Einddoel 55/61 en elk jaar positief bij hogere kosten. Maximaal 0,90% gepland risico per trade.
  Binnen 1 jaar is **1.2** de beste (sectie 5); Cas wil dat die bewaard blijft. Bij FTMO-kosten haalt 1.2 dan 80% (MT5) en 56% (OANDA). De rustige trend **R** (ronde 111) haalt 82% en 83%, maar bij de eigen broker op MT5 83% tegen 98%. R zit na een ja van Cas (23 december 2026) als aparte tactiek in het kantoor, V27.48, **alleen voor een demo**.
- **Geen echte handel met TVW-ORB** zonder uitdrukkelijke toestemming van Cas (23 december 2026). De EA kan alleen op een demo handelen; laat die grens staan.
- **De losse robot TVW-Plus** (1.3 Plus in MetaTrader, ja van Cas op 24 december 2026) handelt alleen op een demo met het ingevulde nummer. Laat dat slot staan, ook voor een challenge-rekening, tot Cas daar zelf ja op zegt.
- **Niet inbouwen zonder een duidelijk ja van Cas:** 1.4, 1.4b, "1.5" (het risicoplan van ronde 103), de herstart van ronde 107 met meer dan 2 challenges, op tijd opnieuw beginnen (ronde 115), meerdere rekeningen naast elkaar, een grens per idee in 1.3, weekgrens, FTMO Futures of een andere firma (ronde 109), en de proefregels K, L en SD. Het beurssignaal voor BTC (ronde 123) kreeg een ja, maar is niet gebouwd: de bron bleek achteraf herrekend en live niet te gebruiken. De rustige trend R en de snelle versie mogen alleen op een demo: laat de blokkade in de pagina (`tvwStartLive`) en in de brug (`alleenDemo`) staan. Een spreadwaarschuwing in het kantoor wilde Cas niet (23 december 2026).
- **Rekeningtype bij FTMO: Standard, niet Swing** (ronde 107). Swing heeft te weinig hefboom voor 1.3 en sinds 17 december 2026 in sommige landen zwaardere eisen (fase 2 6%, dagverlies 3%). Oudere teksten die Swing aanraden gaan over een andere tactiek.
- Funded: 3–4% per maand met een heel kleine kans om de account kwijt te raken.
- Rapporteer kort, in het Nederlands, als tabel: **Jaar | Voorheen | Nieuw | Percentage**. Noem het zwakste jaar en de beperkingen.
- **OANDA beslist niet meer mee** (vraag van Cas, 24 december 2026): er wordt bij FTMO via MT5 gehandeld. Beslis op MT5-koersen met FTMO-kosten, de eigen broker en extra glijden; OANDA is hoogstens een extra blik.
- Geen liveorders of brokerverbinding vanuit het onderzoek. Een echte demobevestiging blijft apart.
- Deel geen wachtwoorden, sleutels of rekeningnummers.

## 2. Mappen

| Map | Inhoud |
|---|---|
| `../marktdata-mt5/` | Echte MT5-exports van de gebruiker: XAUUSD H1/M30/M15/M5 en BTCUSD/ETHUSD H1/M30/M15 (2023 t/m 18–19 dec 2026, servertijd, spread per balk) |
| `data/` | Hulpdata: `fz_XAU_1h_data.csv` (XAU H1 2021–2023, alleen voor opwarmen vóór 2023), `bin/` (Binance BTC/ETH 1h, alleen opwarmen 2022), `av/` (Alpha Vantage dag: XAU, EURUSD, USDCHF, USDJPY), `etf/` (SPY/QQQ/DIA/IWM/EWG dag t/m 2026-08-28) |
| `o2/` | Alle onderzoeksscripts (motor, strategieën, rondes p1–p46) |
| `breed/` | Ronde 99: ophalen en toetsen van 50+ markten (OANDA via Hugging Face, 5 minuten en dag, vanaf 2005). Ronde 112: `jacht_bin.py`, `jacht.cjs` en `jacht.py` (trendjacht over 34 markten), `vorm.py` (regels op hun eigen vorm). Koersen zelf staan niet in de repo |
| `niveau/` | Ronde 100: forex vanaf 1971, vaak bezochte niveaus en orderblocks. Bouwt ook het geheugen voor `../forex-geheugen/` (`geheugen.cjs`, `kansen.py`, `groei.cjs`). Ronde 101: 1:3 met Fibonacci (`fibo.cjs`, `fibo.py`) |
| `../forex-geheugen/` | Programma dat sterke niveaus en orderblocks van tien paren toont en meldt, met een live koers op pc en telefoon (alleen lezen, geen orders). Test: `node test/test.cjs` in die map |
| `orb/` | Ronde 108: TVW-ORB, opening range breakout M15. Begin met `orb/RAPPORT.md`. Backtestmotor (`motor.cpp`), tabellen (`uitkomst/`) en een proefstand die de echte EA-code op ticks draait (`ea/`). Koersen staan niet in de repo |
| `mini/` | Ronde 109: mini-scalps op tikken, nieuws in seconden, marktbreedte, optiestromen, losse aandelen, één leermodel over 24 markten en 1.3 op FTMO Futures. `firma.cjs` rekent 1.2 of 1.3 met de kosten en de rente van een firma. Ronde 110: `mand.py` maakt goud tegen een mand van zes munten. Ronde 112: `paar.cjs` (andere tactiek per fase), `premie.py` (dollarpremie BTC), `munten.py` (crypto op kracht), `g_dag.py` en `g_cijfers.py` (bedrijfscijfers). Ronde 113: `licht.py` (startlicht). Ronde 115: `optijd.py` (challenges aan elkaar rijgen met een stopregel) en `cot.py` (weekposities van de CFTC). Koersen staan niet in de repo Ronde 116: `tweede.py` (twee challenges na elkaar, elk met een eigen tactiek) en `omloop.py` (voorwaarden uit geldomloop, Wikipedia en bitcoin-rekenkracht). Ronde 123: `eigen.py` (signaal aan of uit naast de eigen trades). Ronde 124 en 125: `vast.py` (bitcoin-netwerk, hefboomkosten, rentebesluiten). Ronde 126: `netwerk.py` (elf andere munten). Ronde 127: `meter.py` (26 signalen die samen stemmen, met ijking en een bestand voor `poort`). Ronde 128: `veel.cjs` (veel versies van 1.3 Plus in één keer, ruim vier keer sneller) en `kruis.py` (per testjaar kiezen op de andere jaren) |
| `robot/` | Ronde 114: de orderlijst van een goudrobot van iemand anders ontleed en nagebootst op goudtikken. `lijst.py`, `motor.cpp`, `toets.py`. De orderlijst zelf staat niet in de repo |
| `losse-robot/` | Proefbank voor `../kantoor/TVW-Plus.mq5` (1.3 Plus als losse robot): `proef.cjs` vertaalt de echte robotcode naar C++ en laat hem handelen in een nagebootste MT5 (`mt5.hpp`, `sim.cpp`), met 183 starts per jaar, storingen, sloten, oude jaren en echte tikken. Draai hem na elke wijziging aan de robot en vertaal de robot daarna in MetaEditor |
| `../kantoor/` | Kantoor V27.52 (eenvoudiger Funded-scherm; 1.3 Plus en Opnieuw beginnen sinds V27.51; overzichtelijker scherm sinds V27.50) met EA 2.23: tactiek 1.3 van `Snel Challenge`, plus Koers (V27.44), Controle (V27.45), live handelen zoals de test (V27.46, ronde 106), ORB (V27.47, ronde 108: `Programma/orb*` en de losse EA `TVW-ORB.mq5`, alleen demo, standaard meekijken), 1.3 Plus als losse robot (`TVW-Plus.mq5` 1.00, 24 december 2026, alleen demo), de rustige trend R (V27.48, ronde 111, alleen demo) en de snelle versie (V27.49, ronde 107 en 115, alleen demo; de regels van de ronde staan in `Programma/snel.js`) en 1.3 Plus (V27.51, ronde 117 Df, alleen demo, zelfde bestand). `Programma/opnieuw.js` = Opnieuw beginnen: Funded, ronde, demo-meter en geschiedenis (die wordt verborgen, niet gewist). `Programma/koers.cjs` start `../forex-geheugen/` als apart proces; in de zip staat dat programma in `Programma/koers/` |
| `checks/` | Kantoortests: pariteit kantoor ↔ onderzoek en ketentests pagina → brug → nagebootste EA. Nieuw in ronde 106: `sessie-e2e.cjs` met zeven delen (`DEEL=regels`, `sessie`, `vensters`, `weigering`, `herstart`, `storing` of `signaal`). Ronde 108: `orb-e2e.cjs` (`DEEL=kantoor`, `ea` of `overgang`) en `orb-live.cjs <van> <tot>`. V27.48: `rustig-e2e.cjs` met `TACTIEK=rustig` (`DEEL=gelijk`, `handel`, `slot` of `meter`; `gelijk` vergelijkt ook de trends van 1.0 t/m 1.3 uur voor uur met de motor) en `shadow-parity.cjs <pagina> rustig`. V27.49: `snel-ronde.cjs <jaren>` (de regels van de ronde tegen de motor), `snel-e2e.cjs` met `TACTIEK=snel KLOK=1793779230000` (`DEEL=regels`, `gelijk`, `handel`, `fase2`, `verlies`, `slot` of `meter`) en `naspelen.cjs` (echte koersen door de hele kantoorpagina, naast de test; uitleg bovenaan het bestand) V27.51: `plus-e2e.cjs` met `TACTIEK=plus` (`DEEL=regels`, `gelijk`, `handel`, `verlies`, `slot`, `meter`, `opnieuw`, `scherm` of `weigeren`), `snel-ronde.cjs plus <jaren>` en `naspelen.cjs plus`. |
| `../tactieken/1.0 funded/`, `../tactieken/1.1 challenge/` | Oudere opgeleverde kantoor + EA per tactiek (met `TACTIEK.md`) |
| `../../Beste trade strategie/Snel Challenge/` (tactiek 1.3), `../../Beste trade strategie/Geen haast altijd slagen/` (tactiek 1.2) | De beste tactieken: kantoor + EA + `TACTIEK.md` |

Paden staan in `o2/paden.cjs`: standaard relatief aan deze map. Andere plek? Zet `TVW_DATA` (map `data`) en/of `TVW_MT5` (map met de MT5-csv's).

## 3. De motor en het pakket

- `o2/engP.cjs`: portefeuille-motor. Beslist per markt op het H1-slot en voert uit op M15 (stops/doelen binnen de M15-balk). Bewaakt dagverlies 5% en max 10% over het hele account. Kosten: `real`, `high` (standaard voor oordelen) en `x3`.
- `o2/mkt.cjs`: marktdefinities (`MK.XAU`, `MK.BTC5` = MT5-BTC met Binance-opwarming) en kosten per markt (spread uit de balk, commissie, swap).
- Het pakket (tactiek 1.0/1.1/1.2):
  - goud-trend `donH` N48 X24 sk3 U4 step1, alleen long, gewicht 0,7 (`o2/stratH.cjs`)
  - Azië adaptief `gptA` N120 thr2, gewicht 0,8 (`o2/stratA.cjs`, kern van de ChatGPT-strategie in `o2/stratG.cjs`)
  - BTC5-trend `donH` N96 X24 sk3 U3, gewicht 0,5
- Bescherming: rem relatief aan de start ×0,7/0,4/0,25/0,1 vanaf 0,5/2/4/6% onder de start, en een open-risicoplafond van 4,5% × remfactor.
- 1.0 funded: 0,60%. 1.1 challenge: 0,70%; bij het fasedoel alles sluiten en geen nieuwe orders. 1.2: 1.1 plus een resultaatlijn-filter: schaduwcurve van het pakket (r1, zonder limiet, plafond 4,5/0,7, hoge kosten). Ligt die gisteren onder het gemiddelde van de 60 dagen ervoor, dan risico ×0,5.

## 4. Snel reproduceren (vanuit deze map)

```bash
node o2/mt5.cjs                                   # controle XAU-data (balken per jaar, gaten, spread)
node o2/p38.cjs '{"ef":60,"eg":0.5,"D":90}'       # tactiek 1.2, beide fases binnen 90 dagen  → 20 | 25 | 46 | 25
node o2/p38.cjs '{"ef":60,"eg":0.5,"D":365}'      # tactiek 1.2, max 1 jaar                   → 56 | 61 | 61
node o2/p38.cjs '{"D":90}'                        # tactiek 1.1, 90 dagen                     → 21 | 25 | 46 | 26
node o2/p43.cjs                                   # bovengrens 90 dagen (achteraf beste risico per start: 35 | 37 | 57 | 34)
node o2/p36b.cjs '{"r":0.7,"D":365}'              # 1.1, alleen 2023–2025
node o2/p36b.cjs '{"r":0.7,"D":365,"y26":true}'    # 1.1 inclusief verkort 2026-rooster
node o2/p38.cjs '{"ef":60,"eg":0.5,"D":365,"y26":true}' # 1.2 inclusief verkort 2026-rooster
node o2/p37f.cjs 0.7 high 4.5 365                 # bootstrap (EF/EG via omgeving, bv. EF=60 EG=0.5)
node checks/shadow-parity.cjs "../../Beste trade strategie/Geen haast altijd slagen/Programma/Team-van-Wijk.html"   # → 76/76 gelijk
bash checks/fund-run.sh checks/fund-e2e4.cjs      # keten-test 1.2 (Playwright nodig) → "fouten []"
```

Kosten van een firma (ronde 109 en 110): `node mini/firma.cjs '{"r":1,"r2":0.8,"cap":4.5,"ef":60,"eg":0.5,"shCap":6.428571428571429,"starts":183,"D":90}' 1.45 .14 .5 6.5 hoog 1.7 8.3` geeft 68/76/137/80 (FTMO, december 2026). Volgorde: goudspread, goudcommissie, BTC-spread, BTC-commissie (bp, heen en terug), glijden `laag`, `hoog` of `x3`, rente per nacht voor een koop op goud en BTC (bp). Een `-` als spread laat die markt op ons eigen model. Zonder de twee rentes telt de motor zoals vóór ronde 110 (te veel nachten op goud, 63/76/136/78).

Nieuwe opties van ronde 110 en 111 in `p38.cjs`, standaard uit: `sw7` = nachten goed geteld (altijd aanzetten bij nieuw onderzoek), `mee` = open trends overnemen bij de start, `dagR` en `plafIn` = ander risicoplafond, `az` = Azië-varianten, `kan` = andere lengte, uitstap, stop of eenheden, `ruim` = trend met de stop op de uitstapgrens, `kort` = de verkoopkant daarvan, `later` = na zoveel dagen andere trends, `bd` en `over` = uitbetaalregels van een Instant-rekening (samen met `one` en `maand`). Pakket R: `{"r":1.28,"shCap":8.23,"aw":0,"ef":60,"eg":0.5,"ruim":{"T":[{"N":48,"X":24,"U":4,"w":0.7}],"B":[{"N":144,"X":36,"U":3,"w":0.5}]}}`. Eén onderdeel los meten: `node o2/p110k.cjs`.

Nieuwe opties van ronde 112 in `p38.cjs`, standaard uit: `woe` = wat de woensdagnacht op goud kost in nachten (normaal 3), `duur` = bestand met per startdag de duur van elke fase en de resultaatlijn (invoer voor `mini/paar.cjs` en `mini/licht.py`), `kies` = een van meer pakketten op eigen vorm, `los` = elk onderdeel aan of uit op eigen vorm. Voorwaarde op elke instap (volume of dollarpremie): veld `poort` in de lijst van `p110k.cjs`, code in `o2/p112.cjs`. Ronde 115: `"pad":true` samen met `duur` schrijft ook de stand van elke dag weg (invoer voor `mini/optijd.py`); `poort` met `premie` leest ook de weekposities uit `mini/cot.py`.

Nieuw in ronde 117 in `p38.cjs` en `p110k.cjs`, standaard uit: `nieuw={T:{...},B:{...}}` (velden in `o2/p117.cjs`: `klok`, `vorm`, `slot`, `btc`, `leer`). `mini/tweede.py` telt met `1:<naam>` één challenge.

Nieuwe opties bij V27.49 in `p38.cjs`, standaard uit: `idee.strak` = na het afronden op hele lots nooit boven de ruimte van het idee, `kijk` = orders zoals het kantoor ze plaatst (op het kijkmoment zelf, nooit als order die een uur blijft staan), `filter` = bestand met de filterstand die het kantoor zelf per dag uitrekent.

Praktijk nabootsen (ronde 106): geef `p38.cjs` een `prak` mee, bijvoorbeeld `{"r":1,"r2":0.8,"cap":4.5,"ef":60,"eg":0.5,"shCap":6.428571428571429,"starts":183,"prak":{"lot":10000,"rond":0.5,"min":0.25}}`. Alle opties staan bovenaan `o2/praktijk.cjs`, alle uitkomsten in `info/ronde106-praktijk.txt`.

Nieuwe challenge na een verlies (ronde 107): `{"r":1,"r2":1,"cap":4.5,"ef":60,"eg":0.5,"shCap":6.428571428571429,"starts":183,"wacht":2,"idee":{"max":2},"poging":{"K":5,"b":1.25}}` geeft 153/155/183/128. `poging` = hoogstens K rekeningen na elkaar (vast risico `b` of een berekend `plan` uit `o2/p107.cjs`), `wacht` = dagen controle tussen de fases, `idee` = grens (`max`) en marge (`hef`) per markt en richting, `wknd` = dicht voor het weekend, `dl` en `dagbal` = andere daggrens, `btcfase` en `anders` = afgewezen proeven. Uitkomsten in `info/ronde107-herstart.txt`, losse narekening in `info/ronde107-keten.cjs`.

Opties van `p38.cjs` (JSON, gebruik `0.8` en niet `.8`): `r` risico, `D` dagen, `cost` (`real`/`high`/`x3`), `cap`, `rem`, `aw`/`tw`/`bw` (gewichten Azië/trend/BTC), `tu`/`ts`/`ttf` (trend-eenheden/stap/tijdframe), `ef`/`eg` (filter: venster en factor; de schaduw bestaat alleen als `ef` gezet is), `eu` (risico verhogen in goed regime), `bs`/`eth`/`gs` (BTC-short, ETH, goud-short), `y26` (2026-starts meetellen), `hz` (bv. `[365,730,1095]`: geslaagd per termijn, met `D` als langste).

Uitkomst per jaar = aantal van de 61 verspreide starts dat beide fases haalt. "verlies" = deel van de starts dat de account kwijtraakt.

## 5. Huidige stand (hoge kosten, 61 starts per jaar)

**Let op (ronde 97):** ongewijzigd op 2018–2022 haalt 1.2 binnen 1 jaar maar 26% en 1.3 binnen 90 dagen 18%. Het Azië-onderdeel heeft daar geen voordeel. De cijfers hieronder gelden voor een sterk stijgende goudmarkt. Een verbetering telt alleen als hij op oude én nieuwe jaren en op beide koersbronnen beter is. Kandidaat 1.4b: 1.2 + Londen-uitbraak 0,8 met BTC-gewicht 0,5 (`londen` in p38): challenge binnen 1 jaar oud 35% (1.2: 26%), nieuw 56/54/61/61. Als funded gelijkwaardig aan 1.2. Niet ingebouwd (ronde 98). BTC 0,9 is afgewezen: accountverlies in 2022 en 2023. Ronde 99 zocht gericht naar een onderdeel dat in 2018, 2021 en 2022 verdient (circa 160 toetsen op valuta, indexen, olie, grondstoffen en obligaties als signaal): niets doorstaat zowel 2007–2022 als 2023–2026 na kosten. Geduld is ook geen garantie: starts in 2018–2022 halen met 1.2 binnen 1/2/3 jaar 26/37/50%.

**Basis voor het 1-jaarsdoel: tactiek 1.2**

| Jaar | 1 jaar, hoge kosten | 1 jaar, extra hoge kosten (x3) | 18 maanden, hoge kosten |
|---|---|---|---|
| 2023 | 56 | 46 | 61 |
| 2024 | 61 | 57 | 61 |
| 2025 | 61 | 61 | 61 (starts begin 2025) |
| 2026 (starts jan–feb, tot 1 dec) | 61 | 20 | niet te meten |

- 0 accounts verloren. Alle missers zijn tijd op, meestal in fase 2 onder de rem.
- Bootstrap binnen 1 jaar: 79–83% (hoge kosten), 70–74% (x3). Binnen 2 jaar 95–96%.
- Afgewezen als verbetering: mildere rem (ronde 91), extra markt US100/US500/zilver/ETH (ronde 92), leren welke trades werken (ronde 90, op 1.3), grafiekpatronen en gelijkende momenten (ronde 93).
- **90 dagen (gebruiker wil dit ook verbeteren, basis 1.3):** 85% vraagt een Sharpe van circa 5. Afgewezen: 1.710 varianten scalps en dagregels van internet op 9 markten (ronde 94), mand van 10 crypto's (ronde 95). Volglijst: M15-goudtrend en driehoek omhoog, pas beoordelen op prijzen na 19 december 2026. Marktinformatie (posities en geldstromen BTC, GLD-voorraad, wereldrisico, rente; ronde 96) helpt ook niet in elk jaar. De rentecurve is in ronde 97 afgewezen op 2007–2022.
- **Demo gestopt (23 december 2026):** Cas handelt niet meer via de demo. Hij heeft nog geen VPS en wil zijn pc niet dag en nacht aan laten. De demo van 1.3 die op 22 december begon telt dus niet als bevestiging. Komt er later weer een demo of challenge: vergelijk met de tabel 'Wat is normaal op de demo' in ronde 96.

**Oudere vergelijking**

| Jaar | 1.1 binnen 90 d | 1.2 binnen 90 d | 1.2 max 1 jaar | Percentage (1.2, 90 d) |
|---|---|---|---|---|
| 2023 | 21 | 20 | 56 | 33% |
| 2024 | 25 | 25 | 61 | 41% |
| 2025 | 46 | 46 | 61 | 75% |
| 2026 | 26 | 25 | 61 (y26) | 41% |

- Zwakste jaar binnen 90 dagen: 2023. Zonder tijdslimiet haalt 1.2 bijna alles, met 0,0% verlies in de bootstrap.
- Bovengrens (`p43`): zelfs met achteraf het beste risico per start haalt dit pakket 85% binnen 90 dagen niet (35/37/57/34). **Het doel vraagt nieuwe, ongecorreleerde markten**, niet meer afstellen.

### Overzicht beste resultaten Claude + ChatGPT (t/m ronde 70, binnen 90 dagen, hoge kosten)

Strenge telling (`strictDays`: vier echte instapdagen per fase), 61 starts per jaar.

| Jaar | Voorheen (1.2) | Nieuw: beste ChatGPT-variant (ronde 30, `reject:"lang"`) | Percentage (nieuw) |
|---|---|---|---|
| 2023 | 20 | 21 | 34% |
| 2024 | 24 | 24 | 39% |
| 2025 | 46 | 47 | 77% |
| 2026 | 24 | 23 | 38% |

- Bij x3-kosten zakt deze variant naar 14/22/39/23, tegen 16/23/40/24 voor 1.2. Daarom is hij **niet ingevoerd**: tactiek 1.2 blijft de beste robuuste regel.
- Andere ChatGPT-kandidaten met een minimum van ≥ 20: ronde 34 `verkopen` 21/24/38/20 (x3: 11) en ronde 41 `terug` 20/24/42/20 (x3: 14). Ronde 32–70 (vast budget, alleen goud, vroeg sluiten, herinstap) blijven allemaal onder 1.2. Ronde 70 M15 haalt 1–13 in 2023.
- ChatGPT-labs 2883–2893 (branch `team-van-wijk/integratie-v27-33`, alleen goud, M5, 0,80%) tellen alleen complete starts: VierLos 16/48, 33/50, 17/61, 50/58. Beste variant "Achter" 16/48, 33/50, 26/61, 50/58. Een sterk 2026, maar 2023 blijft zwak (33%).
- **Ronde 72 (fase-risico):** fase 1 op r 1,0 en fase 2 op r2 0,8 (max 0,90% per trade) geeft binnen 90 dagen 24/27/49/27 high (39/44/80/44%) en 19/27/47/24 bij x3. Over 1 jaar is het slechter dan 1.2 (2026-starts 29 i.p.v. 61). Gebouwd als tactiek 1.3 (V27.42, map `../../Beste trade strategie/Snel Challenge/`): met dezelfde schaduw als 1.2 25/27/51/26, x3 18/25/49/25. Ronde 73: verder afstellen geeft geen winst boven ruis.

## 6. Al geprobeerd en afgewezen (niet herhalen)

Goud-short, ETH erbij, inhaalregel, BTC-short (+4, weg bij x3-kosten), 6 eenheden (bootstrap 5% verlies), D1-EMA-filters, mildere noodrem, dag-index/FX-trends en index-dip op dagbalken, risico verhogen in een goed regime (50–53%), andere gewichten (48–56%), goud-alleen schaduw (2026 13–21), SMC-varianten (ronde 2–9 in het log). Filtervenster ef25–80 is een plateau. ef20 is een uitschieter, dus kies niet op één beste waarde.

Ronde 99 (zie de conclusie daar): ruiszone, openingsuitbraak, laatste halfuur, nacht, dip/IBS, dagtrend, maandwissel, pre-Fed en openingsgat op indexen; fixings, betaaldagen, nieuws en trend op valuta; voorraadcijfers en trend op olie; trend op granen en metalen; obligaties en andere markten als signaal voor goud; BTC-verkoop in het pakket; mix zonder Azië. Het openingsgat en de betaaldagen van dollar-yen leken goed op 2007–2022 en vielen af op 2023–2026.

Ronde 100 (forex, 2005–2026, tien paren): handelen op vaak bezochte niveaus, ronde getallen, top of bodem van vorige dag/week/maand/jaar en orderblocks (H1/H4/D1, ook sterk, vers of met de trend mee), wachten op een bevestigingskaars, meegaan met de doorbraak, en een rekenmodel met alle kenmerken samen. Niets verdient na kosten. Niveaus van vóór 2005 voegen niets toe.

Ronde 101 (idee van Cas): 1:3 met Fibonacci (38,2/50/61,8/78,6%, stop voorbij het begin of krap, drie groottes van beweging), met en zonder trend, sterk niveau of vers orderblock, en 1:3 op die niveaus zonder Fibonacci. 90 toetsen, geen enkele haalt de eis. 24–25 winnaars per 100, 27–28 nodig. Fibonacci-percentages doen het niet anders dan de percentages ernaast.

Ronde 102 (vraag van Cas): weekgrens van 2, 3, 4 of 5% (geen nieuwe orders tot maandag, of ook alles sluiten) op 1.3, 1.2 en 1.0. Geen verbetering: minder geslaagde starts bij 2–4%, geen verschil bij 5%, en niet minder verloren rekeningen in 2023–2026.

Ronde 103 (1.3, 90 dagen): risicoplan per moment, berekend uit andere jaren (`o2/p103.cjs`). Binnen 90 dagen 60% in plaats van 53% (MT5, 183 starts per jaar) en beter op alle vijf metingen, maar na 90 dagen staat 25% van de rekeningen vlak boven de verliesgrens en binnen 1 jaar slaagt 70% in plaats van 81%. Geen vervanger; keuze voor de gebruiker (snelheid of veiligheid). Vijf mildere versies geven die winst weer weg. Trendeenheden op verschillende snelheden en Londen op 0,4: geen verbetering.

Ronde 104 (vraag van Cas): opening range breakout met filters op goud, BTC en US100, 990 varianten. Geen enkele haalt de eis op de oude jaren.

Ronde 105 (vraag van Cas): orderflow sniping op BTC, ETH, goud en de Nasdaq-future (echte trades, orderboek, Shanghai-goud, posities van gewone accounts). Geen enkele instapregel haalt de eis, ook niet op de Nasdaq. In 1.3 komt het zwakste jaar hoogstens van 41% op 44%. Er is niets ingebouwd. Volglijst: geen Azië-instap op Chinese feestdagen en koopdruk vóór een BTC-instap. Zie `info/ronde105-orderflow.txt`, code in `flow/`.

Ronde 106 (vraag van Cas: "Verbeter alles"): (A) het kantoor week live af van de test; nagebootst haalde V27.45 21–24% van de starts in plaats van 53%. Grootste oorzaken: afronden van lots op een kleine rekening, het leerfilter, en gemiste of late instappen. V27.46 herstelt dat tot 48–53%. (B) Twee tot vier challenges naast elkaar: kans op minstens één geslaagde stijgt in het zwakste jaar van 41% naar 52–63%, maar alleen met het risicoplan van ronde 103, en 85% wordt niet gehaald. (C) Indexen, valuta en startmaand als eigen rekening: afgewezen.

Ronde 107 (1.3, 90 dagen): na een verloren rekening meteen een nieuwe challenge, op vast risico 1,25 keer 1.3 en zonder rem. Met de FTMO-regels van nu 84/85/100/70% (samen 85%), in de praktijk 73–83%, op 2018–2022 55%. Prijs: 46% van de eerste rekeningen gaat verloren, gemiddeld 1,8 challenges; met één challenge is het niet beter dan 1.3. Een tweede en derde rekening op indexen en valuta brengen elk jaar op MT5 boven 85%, maar niet op x3 en OANDA, en kosten 4 tot 7 challenges per start. Afgewezen: BTC short of niets in dalende fases (halvering, MVRV, Fear & Greed, stablecoins), indexen met DIX, GEX en VIX3M, de andere kant op als 1.3 uit vorm is, meer markten in dezelfde rekening, lager risico in fase 2.

Ronde 108 (vraag van Cas): TVW-ORB, opening range breakout M15 op goud naar Tom Hougaard. 380 instellingen, 20 filters, tweede instap en 48.640 combinaties op 2007–2026. Niets haalt de eis: gemiddeld −0,027R (2007–2018), −0,051R (2019–2022) en −0,039R (2023–2026) na echte kosten. Naast 1.3 zakt de kans binnen 90 dagen van 53% naar 47–49%. Wel gebouwd zoals gevraagd (EA, kopje ORB, brein), alleen om mee te kijken. Zie `orb/RAPPORT.md`.

Ronde 109 (vraag van Cas: "elk jaar 85% in 90 dagen, al zijn het mini scalps, 0,5% per dag, kijk echt overal naar"): 703 mini-scalps en een leermodel op goudtikken en de Nasdaq per minuut, dagdoel +0,5%, nieuws in de eerste seconden, marktbreedte, optiestromen (indexen, GLD, 30 aandelen), dagregels met GEX, aandelen bij FTMO en één leermodel over 24 markten. Niets haalt de eis: de voordelen zijn 0,2 tot 7 bp per trade en de spread eet ze op. 1.3 op FTMO Futures: 100/72/112/77 van 183 met één rekening, 116/145/160/117 met hoogstens vijf, dus niet beter dan de 2-Step; FTMO verbiedt daar bovendien "account rolling". Een firma met doel 8% + 5% (FundingPips): 55–57%, en na het slagen passen de regels daar slecht bij 1.3.

Ronde 110 en 111 (vraag van Cas: "doorgaan met verbeteren van de beste strategie"): 1.3 zelf bij FTMO-kosten, ruim 900 versies. Eerst de rente per nacht in de motor hersteld (`sw7`). Afgewezen voor 90 dagen: open trends overnemen bij de start, een risicoplafond vanaf het begin van de dag, negen Azië-varianten, goud tegen een mand van munten, 41 losse details van de goudtrend (instap hoger, stop naar instapprijs, tijdgrens, meelopende stop, smal of breed kanaal, uren, rust na verlies, winstdoel), trends van verschillende lengte naast elkaar, BTC met uitstap 36 uur, goud- en BTC-verkoop met ruime stop, eerst 1.3 en daarna R. Een stop op de uitstapgrens is per eenheid risico in alle 210 goudversies beter, maar te traag voor 90 dagen (39% tegen 49%); groter handelen kost dan alleen meer rekeningen. Plafond 6% in de herstart-versie geeft 85% in plaats van 80%, maar 2026 blijft 58% of zakt, dus niet overgenomen. FTMO Instant: ongeveer 0,5–0,7% per maand op 10.000 dollar, geen betere weg.

Ronde 112 (vraag van Cas: "ga dan weer door"): zeven nieuwe ideeën, 170 versies. Elke maand de sterkste trends uit 34 markten, crypto op kracht, regels kiezen op hun eigen vorm, geen driedubbele rente op woensdag, de dollarpremie van BTC, volume bij de uitbraak, een andere tactiek per fase, en handelen rond bedrijfscijfers. Niets haalt de eis. Een andere tactiek per fase leek goed op de oude jaren (424 tegen 356) en viel weg op 2023–2026 (884 tegen 1.406). **Plafond:** wie achteraf per start altijd de beste van acht tactieken voor fase 1 én fase 2 kiest, komt bij FTMO-kosten op 69/62/93/65%. Een regel die bij de start van een fase tussen deze acht kiest, kan 85% in elk jaar dus nooit halen; binnen een fase wisselen was op de oude jaren nog slechter. Na bedrijfscijfers loopt een aandeel zonder kosten wel echt door (t 3,1 tot 3,6), maar de kosten eten het op.

Ronde 113: startlicht, dus alleen een challenge kopen als de markt goed staat (28 lichten op trendsterkte, rang en drukte van goud en BTC en op de lijn van 1.3). Op 2023–2026 is de kans op groene dagen gelijk of lager (46–47% tegen 50%). Wachten op een goed moment heeft geen zin.

Ronde 114 (vraag van Cas: "kan je hier een tactiek uit ontdekken"): de orderlijst van een goudrobot van iemand anders. Hij verkoopt een nieuw hoogste slot (of koopt een nieuw laagste) van ongeveer 130 minuten, koopt elke minuut bij als het $0,20 slechter staat en sluit alles rond $1 winst, zonder stop. 98% winst, 6,7% per maand, maar op 16 april 2026 stond 68% van het saldo open onder water. Nagebootst met zijn inzet van 2025 en 2026 is elke rekening binnen een jaar leeg. Met een stop en FTMO-kosten blijft er niets over (112 versies, ook met zijn echte instappen). Beide fases binnen 90 dagen: hooguit 17%, met 69% verloren rekeningen (1.3: 49%). Met 1:1 (stop even ver als doel) is het kop of munt: 51% winst, 51% nodig, 0 tot 0,8% binnen 90 dagen; ook 2:1, 1:2, 1:3 en wachten tot er al is bijgekocht halen niets (265 versies). Niet overnemen en niet opnieuw testen: grid, martingale of bijkopen zonder stop.

Ronde 115 (vraag van Cas: "ga door met verbeteren van 1.3 voor de 90 dagen"): eerder stoppen en opnieuw beginnen (op verlies, op tijd, samen), de snelle versie met meer risico, ruimer plafond, 3% per idee of rustiger in fase 2, eerst 1.3 en daarna snel, en de weekposities van grote handelaren (COT) als voorwaarde voor goud en BTC. Niets is beter dan de herstart van ronde 107 zelf. 1.3 met een nieuwe challenge na 40 dagen in de min gaat van 45% naar 48%; de snelle versie haalt met evenveel aankopen (1,5) 73%, maar dan zijn in 23% van de starts beide rekeningen kwijt. **Plafond:** wie achteraf altijd op de beste dag opnieuw begint, komt met 1.3 op 68% (zwakste jaar 47%). COT: goudtrades in weken waarin speculanten bijkopen leken beter (Sharpe 0,61 en 0,55 tegen 0,43 en 0,16), maar bij 3, 5 en 6 weken houdt dat geen stand. Volglijst, niet inbouwen.

Ronde 116 (vervolg na V27.49): de tweede challenge van de snelle versie voorzichtiger (1.3, vast lager risico, remmen, berekend plan) of op andere markten, 1.3 zonder of met een half filter, en nieuwe informatie (dollars in omloop, Wikipedia-bezoek, rekenkracht van bitcoin). Alles afgewezen voor de 90 dagen. Voorzichtiger is wel veiliger: met de rem 1/1/0,5/0,25 na een jaar 85% geslaagd en 15% allebei kwijt (nu 80% en 20%), maar 72 van 2.928 starts minder binnen 90 dagen. Funded doorgaan met de snelle versie kost altijd het account. Zie `onderzoek-vanaf-116.md`.

Ronde 117 ("probeer 1.3 te verbeteren"): afgewezen zijn een kanaal op marktdrukte in plaats van op de klok, latere of juist eerste eenheden groter, pas uitstappen op een uurslot, leren van 4.956 eigen trades vanaf 2007 (niet beter dan geschudde uitkomsten) en BTC op bepaalde tijden overslaan. **Wel geslaagd: 1.3 met 1,25 keer het risico in béíde fases, de rem van 1.3 en hoogstens 2% per idee.** Met filter (Df) 47% en zonder filter (D) 50% binnen 90 dagen, tegen 43% voor 1.3 (vier metingen, 2023–2026); D verloor op 2018–2022 wel 44% van de rekeningen binnen een jaar, Df 9%, 1.3 1%. Df is op verzoek van Cas gebouwd als 1.3 Plus (V27.51, alleen demo). Zie `onderzoek-vanaf-116.md`.

Ronde 118 (vervolg na V27.51): de 2% ruimte per idee beter gebruiken (stops van eerdere eenheden mee omhoog, meer eenheden, Azië minder ruimte), veertien verwante paren tegen elkaar, en elf vaste kalendervensters voor goud en BTC. Alles afgewezen. Meeschuivende stops haalden op de oude jaren 421 tegen 372, maar bij de controle op 2023–2026 1.296 tegen 1.383. Verwante markten tegen elkaar leveren ook zonder kosten niets op. Goud op vrijdag komt het dichtst bij (t 2,4 en 1,1).

Ronde 119 (vervolg na V27.52): FTMO 1-Step (één fase, 10%, dagverlies 3%, meeschuivende grens) met 1.3 Plus en als eerste of tweede challenge van de snelle versie, 24 versies op 2018–2022. Alles afgewezen. Eén challenge: meer geslaagd (tot 464 tegen 372 van 1.830) alleen met 4 tot 29% verloren rekeningen in plaats van 0,3%; na een jaar 35% geslaagd en 40% kwijt tegen 39% en 9%. Twee challenges: hoogstens 760 tegen 803. Blijf bij de 2-Step.

Ronde 120 ("Verbeter 1.3 strategie"): geldstromen die moeten handelen (pensioenfondsen die hun mix terugzetten, valuta-afdekking rond de laatste fixing van de maand), renteverschil tussen acht munten, en een andere markt als bevestiging (US100 voor BTC, zilver voor goud). Alles afgewezen. De valutaregel haalde in beide oude helften +0,81 en +0,70, maar op 2023–2026 −0,95. BTC alleen als de US100 over 10 dagen steeg: samen 361 tegen 341 bij FTMO, maar 2024 van 84 naar 62. Een gouduitbraak waar zilver ook meedoet is slechter, niet beter. Nieuwe opties in `o2/p38.cjs`: `poort` en `stroom`.

Ronde 121 (Cas: geen demo meer, nog geen VPS, pc niet 24/7 aan): 1.3 Plus haalt 47% als de pc altijd aan staat, 25% bij 7.30–23.00 uur, 12% bij 17.00–23.00 uur. Instap en stop vooraf bij de broker klaarzetten brengt dat op 32% en 22–23%. Een Windows-VPS is dus de oplossing. Opties `prak.aan` en `prak.klaar`. Klaargezette orders zitten niet in het kantoor en worden niet gebouwd zonder een ja van Cas.

Ronde 122 ("Vebeter de 1.3 strategie"): veel kleine voordelen samen. Vijftien nieuwe markten met een dagtrend, valuta op dollar-rente, op kracht en op rente over vijftien munten, seizoenen, de Fed-cyclus en alles daarvan samen: negatief op 2007–2022, vooral door de rente per nacht. Trendjacht zonder goud en BTC (+0,64 / +0,49) en elke januari kiezen uit 197 regels die over alle jaren daarvoor bewezen waren (+0,97 / +1,21) haalden de oude jaren wel, maar op 2023–2026 was hun Sharpe −0,10 en −0,20; naast 1.3 Plus 1.335 en 1.364 tegen 1.383. **Vijf keer op rij viel een voordeel buiten goud en BTC na 2022 weg (gemiddeld −0,39 waar +0,5 werd verwacht): niet meer zoeken in oude koersen van andere markten zonder nieuwe informatie.** Acht nepstromen zonder voordeel schuiven de oude jaren al 32 van 915 op: een extra stroom moet daar voortaan minstens 65 beter zijn. Het filter alleen laten tellen als de rekening in de min staat: 363 tegen 372, afgewezen (veld `efOnder`). Zie `onderzoek-vanaf-122.md`.

Ronde 123 (nieuwe informatie over goud en BTC zelf): de China-premie op goud, goudmijnen tegen goud en de breedte van de cryptomarkt zijn afgewezen. **Leek een kandidaat, valt af: BTC-trades alleen als er over zeven dagen netto bitcoins van beurzen af gaan, dan met 0,90% per trade (D2).** Bij FTMO 47% → 53% (2023–2026 36/46/66/39% → 46/48/81/38%), oude jaren 182 → 214 van 915. Acht van de negen iets andere versies zijn ook beter (gemiddeld 50%), twaalf keer hetzelfde signaal op een willekeurig ander moment niet (gemiddeld 46%). Niet bewezen (7% kans dat het niet beter is), het zwakste jaar 2026 wordt niet beter, in de snelle versie levert het niets op, en de gratis bron (Coin Metrics) rekent later ontdekte beursadressen ook in oude dagen mee. **Nagekeken op 24 december 2026:** alles van vóór 10 april 2026 is in april 2026 herrekend, en de live cijfers bevatten sprongen die geen stroom zijn (8,0% van alle beursbitcoins op één dag). Met de cijfers zoals ze toen bekend waren (108 starts vanaf 19 april 2026) haalt D2 53 en 1.3 Plus 56. Cas zei ja tegen bouwen, maar het is om deze reden niet gebouwd.

Ronde 124, 125 en 126 ("Ja en ontwerp veder"): alleen bronnen die achteraf niet veranderen. Nieuw geld in bitcoin, nieuwe houders, hefboomkosten van BTC-futures en rentebesluiten van zeventien centrale banken: afgewezen. Drukte op het bitcoin-netwerk leek sterk (0,1% kans op toeval, als rekening 445 tegen 372 op 2018–2022), maar viel af met een tweede telling (+0,05R in 2021–2022, eis +0,10R). Een meter van zes tellingen samen: +0,21 / +0,25 / +0,24R, 3,1% kans op toeval, eis 2,5%, afgewezen. Dezelfde regel op elf andere munten (6.690 trades): munten onderling −0,01R. **Het netwerk van een munt voorspelt niets; niet opnieuw proberen.** Eerst nakijken of een bron zijn cijfers later aanpast, dan pas testen. Ook gemeten: een rekening van 10.000 tot 100.000 maakt niet uit (48 tot 49%). Zie `onderzoek-vanaf-122.md`.

Ronde 127 ("bouw de losse robot en ga dan weer door"): alle zwakke signalen samen laten stemmen, 14 voor goud en 12 voor bitcoin, elk met een richting die vooraf vaststond. Los haalde geen van de vier toetsen de eis (goudtrend +0,15 / +0,18R, maar 5,3% kans op toeval; bitcoin sterk tot en met 2020, niets in 2021–2022; goud zelf voorspellen lukt niet). Als rekening haalden beide meters samen de eis op 2018–2022 wel (425 tegen 372), maar de ene controle op 2023–2026 niet: 994 tegen 1.064 van 2.196, eis 1.104. Afgewezen. **Zoeken naar informatie van buiten is hiermee klaar: 26 bronnen los en samen maken 1.3 Plus niet beter.** Nieuwe optie in `poort`: `anders` (half risico in plaats van overslaan). Zie `onderzoek-vanaf-122.md`.

Ronde 128 ("Ga door met verbeteren van 1.3 voor de 90 dagen"): het risico van 1.3 Plus anders over de 90 dagen verdelen, voor het eerst met FTMO-kosten. Op 2018–2022 leek dat sterk (tot 622 tegen 372 van 1.830), maar de ene controle op 2023–2026 en daarna een kruiscontrole (per testjaar kiezen op de andere jaren) vielen allebei af op 2024: som 1.200 tegen 1.064 van 2.196, 2024 bij FTMO 63 in plaats van 84. De prijs is ook hoog: na 90 dagen staat 29% van de rekeningen onder 92 in plaats van 2%, en na een jaar slaagt 81% in plaats van 94% (starts 2023–2025). **Plafond:** zelfs een berekend plan dat de dagresultaten van het jaar al kent, haalt binnen 90 dagen 55%, zwakste jaar 38%. Risico verdelen, wachten buiten vorm en een mildere rem zijn voor de 90 dagen afgesloten. Van de volglijst vielen de snelle goudtrend, de terugkeer naar de mediaan en de mislukte uitbraak af; de driehoek blijft staan (396 tegen 372, eis 402). Zie `onderzoek-vanaf-128.md`.

## 7. Volgende stap (open)

**Nu (24 december 2026):** de demo is gestopt (zie ronde 121); eerst iets dat dag en nacht draait, daarna pas weer een demo of challenge. 1.3 Plus is daarvoor als losse robot gebouwd (`../kantoor/TVW-Plus.mq5`, alleen demo, zie `onderzoek-vanaf-122.md`): Cas zet hem op een demo en huurt de VPS van MetaTrader. Daarna de echte trades vergelijken met `losse-robot/proef.cjs` over dezelfde dagen. Het kantoor op een Windows-VPS kan ook. Verder wachten op nieuwe informatie in plaats van verder zoeken op dezelfde koersen. (1) Alleen als er weer een demo loopt: die na 30 en 90 dagen vergelijken met ronde 96. 1.3 Plus (V27.51) is een kleine stap (45% naar 47%) en staat klaar voor een volgende demo; lijnen `p10` en `p5`. Zet Cas de snelle versie (V27.49) op een demo, dan doet hij dat na die demo van 1.3 of op een tweede pc; vergelijk hem met de lijnen `s10` en `s5` van de demo-meter en met de tabel Naspelen in `onderzoek-vanaf-116.md`. Let op vanaf welke dag V27.46 draait: trades van V27.45 weken af van de test (ronde 106). (2) Nieuwe MT5-export na circa drie maanden: volglijst (driehoek; de M15-goudtrend viel af in ronde 128) beoordelen op koersen na 19 december 2026. Cacao, koffie, katoen en stookolie zijn nooit getest omdat er geen koersen te vinden zijn; een export van die vier (H1, zo ver mogelijk terug) zou echt nieuw zijn. (3) Na circa drie maanden het logboek van `../forex-geheugen/` bekijken: draaien verse orderblocks op nieuwe koersen vaker dan gewone niveaus? (4) Voor elke aankoop bij FTMO het bestelformulier nalezen: doel fase 2 en dagverlies kunnen per land verschillen (ronde 107). (5) TVW-ORB: het brein volgt tien regels op nieuwe uitbraken; eerste oordeel per regel na 9 maanden tot ruim 2 jaar. Kijk in het kopje ORB of er iets gevalideerd is en zet de EA nooit op echt geld zonder een duidelijk ja van Cas. (6) Voor een aankoop de goudspread in MT5 van die firma aflezen: onder ongeveer 26 cent werken 1.2 en 1.3 zoals getest, bij 47–55 cent (FTMO, december 2026) zakt 1.2 binnen 1 jaar in 2024 van 61 naar 44 van de 61 (ronde 109). (7) Niet meer zoeken in kiezen of wisselen tussen de bestaande tactieken of in het startmoment (plafond van ronde 112, ronde 113). Alleen een bron die los staat van goud en BTC en na FTMO-kosten verdient, kan het zwakste jaar nog omhoog brengen. Het oudere plan hieronder is achterhaald door ronde 99.

Update ronde 24–26. Controleer beschikbaarheid met `node o2/p44.cjs`. De vijf extra markten zijn bij deze controle niet beschikbaar en blijven op verzoek buiten de simulatie. Gebruik voor de toets met vier afzonderlijke instapdagen per fase `node o2/p38.cjs '{"ef":60,"eg":0.5,"D":90,"strictDays":true}'`. Dit laat de simulatie bij vroeg doelbereik doorhandelen tot beide eisen tegelijk gelden. De originele instellingen en de geleverde tactieken zijn ongewijzigd. De BTC-impuls uit ronde 25–26 is afgewezen.

1. De gebruiker exporteert uit MT5 (servertijd, H1 + M15, met spread, vanaf 2023): **US500, US100, GER40, EURUSD, USDJPY**. Zet ze in `../marktdata-mt5/` met dezelfde naamvorm.
2. Voeg per markt een `MK.<naam>` toe in `o2/mkt.cjs`, zoals `MK.BTC5`, met eigen kosten.
3. Test eerst elke markt los (`p39`-stijl maandrendement, hoge kosten) en kijk daarna in `p38`/`p43` of de 90-dagen-bovengrens stijgt.
4. Pas daarna inbouwen: het kantoor `Team-van-Wijk.html` (de constanten `tvwChalPack*`, het schaduwblok via `o2/bundle-shadow.cjs`) en de EA `TeamVanWijk.mq5` (`PublishLong`). Bouw een nieuwe tactiek als nieuwe map `tactiek-1.3-…`, laat 1.0–1.2 ongewijzigd en controleer met `shadow-parity.cjs` en de keten-test.

## 8. Werkregels

- Eén vaste regel, geen keuze achteraf per jaar. Controleer op overoptimalisatie (plateau, x3-kosten, bootstrap) en op ontbrekende of ongebruikte prijzen.
- Werk het onderzoekslog bij met een nieuwe ronde: wat getest is, het commando, de uitkomst per jaar, het oordeel.
- Houd bestanden onder 500 regels. Commit geen secrets of `.env`.
