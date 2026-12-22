# Onderzoek vanaf ronde 107

Vervolg op `onderzoek-vanaf-100.md` (ronde 100–106). Doel blijft: beide fases van de FTMO 2-Step samen binnen 90 dagen, in elk startjaar 2023–2026 minstens 85% van de starts, hoogstens 0,90% gepland risico per trade. Uitgangspunt is tactiek 1.3. De demo van Cas blijft zoals hij is.

## Ronde 107: FTMO-regels van nu, nieuwe informatie en een tweede poging (Claude)

**Vraag van Cas:** "Ga door met verbeteren tot elk jaar 85% in 90 dagen."

**Opzet, vastgelegd vóór de uitkomst (22 december 2026)**

Vooraf bekend, want al gemeten in ronde 106: 1.3 zonder BTC-longs deed het in 2026 beter (50% tegen 37% met het risicoplan). Regel H hieronder is dus niet blind voor 2026. Hij wordt daarom eerst op de oude jaren gekozen.

- **A. Wat FTMO nu vraagt (meten, niets kiezen).** De regels zijn in oktober, november en december 2026 aangepast. Vijf metingen op 1.3, MT5 hoog, 183 starts per jaar:
  1. *Risico per idee.* FTMO telt alle posities in één markt en één richting als één idee, ook bij opnieuw instappen binnen een uur, en kijkt naar het echte verlies, open of gesloten. Hoe groot wordt dat bij 1.3, en wat blijft er over met een grens van 1, 1,5, 2 of 3% per idee?
  2. *Controle tussen fase 1 en 2* (1 tot 2 werkdagen): fase 2 begint 2 of 4 dagen later dan nu in de test.
  3. *Swing-rekening gekocht vanaf 17 december 2026* (in sommige landen): doel fase 2 is 6% en dagverlies 3%.
  4. *Marge:* hoogste gebruik bij Standard (goud 1:50, BTC 1:3,33) en Swing (1:15 en 1:1).
  5. *Dagverlies precies volgens de tekst:* saldo om middernacht min 5%. De motor rekent nu strenger (het hoogste van saldo en vermogen).
- **B. Wanneer is BTC in een dalende fase?** In die fase alleen BTC-short (zelfde regel gespiegeld: uitbraak 96 uur, uitstap 24 uur, 3 eenheden, zelfde gewicht), anders alleen long zoals nu. Vier bronnen, elk ook met "niets doen" in plaats van short (…0), dus acht regels:
  - *H, halveringscyclus:* maand 18 tot en met 30 na een halvering (28-11-2012, 9-7-2016, 11-5-2020, 20-4-2024).
  - *M, on-chain:* MVRV van gisteren onder het gemiddelde van 180 dagen.
  - *F, sentiment:* Fear & Greed, gemiddelde van 30 dagen, onder 50.
  - *S, stablecoins:* voorraad USDT plus USDC lager dan 30 dagen geleden.
  - **Kiezen op de oude jaren:** meeste geslaagde starts samen op 2018–2022 (hoog en x3), en de regel moet de Sharpe van het losse BTC-deel ook op dagkoersen 2012–2017 verbeteren. Alleen de beste gaat één keer naar 2023–2026.
  - **Overnemen in het pakket als** het totaal op alle vijf metingen minstens gelijk is, geen jaar op MT5 meer dan 9 van 183 starts verliest, en 2026 minstens 9 van 183 starts beter is. Alleen daar kan H iets doen; 2023 verandert er niet door.
- **C. Tweede poging binnen dezelfde 90 dagen.** Zonder rem beweegt 1.3 ongeveer 2,3% per dag. Eén poging duurt dan gemiddeld 3 tot 4 weken, dus er past een nieuwe in. Zelfde tactiek en zelfde signalen, nooit twee rekeningen tegelijk, dus geen tegengestelde posities.
  - *Plan met herstart:* het dynamisch programmeren van ronde 103, uitgebreid met het aantal pogingen (1, 2 of 3). Na een verloren rekening start de volgende dag een nieuwe. Het plan mag een rekening ook zelf opgeven. Elke extra rekening kost λ in de berekening.
  - *Leren en toetsen nooit op dezelfde jaren:* tabel uit 2018–2022 voor 2023–2026 en andersom. λ (0,05 / 0,15 / 0,3) wordt gekozen binnen 2018–2022, steeds met het testjaar en het jaar erna weggelaten.
  - *Laatste poging (aangevuld vóór de eerste uitkomst van C):* een verloren laatste rekening telt als −2, zoals in ronde 103, of als −λ, dan kost hij niet meer dan het inschrijfgeld. Ook deze keuze valt op 2018–2022. Bij het risicoplan is het basisrisico in fase 2 gelijk aan fase 1, zoals in ronde 103.
  - *Echte wachttijd:* de gekozen versie ook met 2 dagen controle door FTMO tussen fase 1 en 2.
  - *Eenvoudige versie:* vast risico b (0,75 / 1 / 1,25 keer), geen rem, na verlies opnieuw. b gekozen op 2018–2022.
  - **Doel gehaald als** elk jaar 2023–2026 op MT5 hoog minstens 85% haalt. **Zinvol als** het zwakste jaar minstens 10 procentpunt beter is dan één poging met hetzelfde plan en alle vijf metingen beter zijn. Altijd erbij: gemiddeld aantal rekeningen, inschrijfgeld, en hoeveel starts met niets eindigen.
  - Ook met een grens per idee van 2 en 3%, omdat FTMO daarop controleert na het slagen.
- **D. Indexen met cijfers uit de optiemarkt**, als mogelijk derde onderdeel. Eerst een goedkope toets op dagkoersen US500 2011–2022, kosten 1,5 basispunt per kant en 2 basispunt per nacht:
  - *D1:* DIX (aandeel aankopen in dark pools) minstens 45%, dan 20 handelsdagen long. *D2:* VIX onder VIX3M, dan de volgende dag long. *D3:* GEX in de laagste 20% van een jaar, dan 5 dagen long. *D4:* minstens twee van de drie.
  - **Door naar de motor als** de Sharpe na kosten over 2011–2022 minstens 1 is en in beide helften minstens 0,7. Anders afgewezen.
- **Metingen B en C:** de vijf vaste metingen (MT5 2023–2026 hoog en x3, OANDA/Binance 2023–2026 hoog, OANDA/Binance 2018–2022 hoog en x3), 183 starts per jaar.

**Tussenstand en vervolg (vastgelegd vóór de uitkomst van E, F en G)**

Drie pogingen met het gekozen plan halen op MT5 77/89/100/60% van de starts (2023–2026). De missers zitten in twee aaneengesloten periodes: starts van half april tot begin juli 2023 en van half januari tot eind april 2026. In die maanden verliest 1.3 zelf, omdat het pakket alleen koopt terwijl goud en BTC dalen of stilstaan. Extra pogingen helpen daar niet. E is dus bedacht met kennis van die periodes, daarom valt elke keuze alleen op 2018–2022.

- **E. De andere kant op als 1.3 uit vorm is.** Uit vorm = de resultaatlijn van 1.3 (alleen long, zoals nu) ligt onder zijn gemiddelde van 60 dagen. Alleen op die dagen mogen er bij komen:
  - *E1:* goudtrend short, precies gespiegeld (48 uur in, 24 uur uit, 4 eenheden, gewicht 0,7). *E2:* BTC-trend short, gespiegeld (96/24 uur, 3 eenheden, gewicht 0,5). *E3:* allebei.
  - *E4:* trend in beide richtingen op zeven andere markten (US100, US500, EURUSD, USDJPY, GBPJPY, zilver, olie; 96/24 uur, 3 eenheden, gewicht 0,4), zoals CTAG in ronde 106.
  - Elke versie *erbij* of als *wissel* (dan openen de longtrends op goud en BTC niet zolang 1.3 uit vorm is). Samen acht versies.
  - Per versie een eigen plan met drie pogingen (λ 0,05, laatste poging 0,05), geleerd zonder het testjaar en het jaar erna.
  - **Kiezen:** meeste geslaagde starts op 2018–2022, hoog en x3 samen. Alleen als dat beter is dan zonder (1.017) gaat de beste één keer naar 2023–2026.
  - **Overnemen als** alle drie metingen van 2023–2026 minstens gelijk zijn en het zwakste jaar op MT5 minstens 9 van 183 starts beter is.
- **F. Vier of vijf pogingen**, zelfde plan. Oude jaren eerst, dan 2023–2026.
- **G. Eenvoudig plan:** op de oude jaren was vast risico 1,25 keer zonder rem even goed als het berekende plan (533 en 498 tegen 528 en 489). Zelfde controle op 2023–2026, met de nadelen erbij.

**Vervolg H en I (vastgelegd vóór de uitkomst)**

Stand: E en D zijn afgewezen, de eenvoudige versie (vast risico 1,25 keer 1.3, geen rem, na verlies de volgende dag opnieuw) haalt met hoogstens vijf pogingen 90/89/100/70% op MT5. In de zwakke periode van 2026 verdient niets in 1.3, dus daar helpt alleen iets dat los staat van goud en BTC.

- **H. Tweede rekening met andere markten, ook met herstart.** Alleen meten: Cas heeft geen ja gezegd op rekeningen naast elkaar. Er staat nooit een tegengestelde positie open, omdat de markten verschillen. Regel zonder afstelling gelijk aan het BTC-deel van 1.3 (96 uur in, 24 uur uit, stop 3 ATR, 3 eenheden), risico 0,90% per trade, open risico hoogstens 4,5%, hoogstens drie pogingen, geen rem.
  - *H1:* US100 en US500, alleen koop. *H2:* zelfde, beide kanten. *H3:* EURUSD, USDJPY en GBPJPY, beide kanten. *H4:* alle vijf plus olie, beide kanten.
  - Geslaagd = minstens één van de twee rekeningen haalt beide fases binnen 90 dagen na dezelfde start. Rekening 1 is de eenvoudige versie met drie pogingen.
  - **Kiezen:** meeste geslaagde starts samen met rekening 1 op 2018–2022, hoog en x3 samen. Alleen de beste gaat één keer naar 2023–2026.
  - **Doel gehaald als** elk jaar op MT5 hoog minstens 85% haalt. Erbij: x3, OANDA, aantal rekeningen en kosten, en dezelfde uitgave aan extra pogingen op rekening 1.
- **I. Grens per idee en echte wachttijd** op de eenvoudige versie: hoogstens 2% per idee, en 2 dagen controle tussen de fases. FTMO kijkt daar na het slagen naar.

**Vervolg J (vastgelegd vóór de uitkomst): beter binnen één rekening**

Uitgangspunt is de eenvoudige versie met hoogstens vijf pogingen (oude jaren 590 en 557, samen 1.147).

- *J1, meer markten in dezelfde rekening:* US100 en US500, of EURUSD, USDJPY en GBPJPY, of alle vijf plus olie. Beide kanten, 96/24 uur, 3 eenheden, gewicht 0,3 of 0,6. Zes versies.
- *J2, lager risico in fase 2:* 0,4, 0,6 of 0,8 keer het risico van fase 1 (nu gelijk).
- **Kiezen** op 2018–2022, hoog en x3 samen, per groep de beste. Alleen als die minstens 30 starts (van 1.830) beter is dan 1.147 gaat hij één keer naar 2023–2026. **Overnemen als** alle drie metingen minstens gelijk zijn en het zwakste jaar op MT5 minstens 9 starts beter is.

**Vervolg K (vastgelegd vóór de uitkomst): wat kost 85% in elk jaar?**

Twee rekeningen (rekening 1 met hoogstens vijf pogingen, indexen met hoogstens drie, 2% per idee, 2 dagen controle) halen op MT5 88/88/100/87%, maar bij kleine verschuivingen zakt het zwakste jaar tot 74%, en op x3 en OANDA blijft 2026 onder 85%. *K:* een derde rekening op valuta (H3, de enige kandidaat zonder overlap met de andere twee), zelfde regels. Vraag: haalt elk jaar dan op alle drie metingen 85%, en hoeveel challenges koop je daarvoor? Alleen meten.
