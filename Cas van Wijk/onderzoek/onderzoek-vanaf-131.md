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
