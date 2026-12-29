# Onderzoekslog vanaf ronde 155

## Ronde 155: extra winstbronnen in de challenge, VIX-futures voor privé en het groeiplan van FTMO (Claude, 29 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken dan gaat dit rustig testen." De demo op de VPS blijft ongewijzigd. Drie dingen die in 154 rondes nog nooit zijn gemeten:

### Plan (vastgelegd vóór elke uitkomst)

**A. Challenge halen met de twee winstbronnen van het privéaccount.** De sweep op bitcoin en ether (ronde 149) en zwak slot op vier Amerikaanse indexen (ronde 150) zijn alleen op funded getest (ronde 153: te weinig). In een challenge telt iets anders: op tijd +10% en +5% halen, ook als goud en bitcoin geen trend hebben. Zwakste jaar nu 2026 (78%), oude jaren 54%.
- *Basis:* `Challenge halen` zoals nu in het kantoor (H8 met E2: geen goudtrade vlak voor een pauze of rond groot nieuws), echte code van TVW-Plus 1.41, 10.000 dollar, lots van nu, 180 dagen, hoogstens drie challenges.
- *Bronnen:* zoals ronde 153, maar in de challenge hoeft niets dicht voor het weekend. Zwak slot houdt dus over het weekend vast; op vrijdag koopt hij niet nieuw (dat is "gap trading"). De winst telt mee voor het doel; is het doel of de grens bereikt, dan gaat alles dicht.
- *Grootte:* de robot handelt in de challenge ongeveer twee keer zo groot als op funded, dus ook de bronnen. Zeven versies: Z1 (zwak slot 0,40% per gewone dagbeweging), Z2 (0,80%), S1 (sweep 0,30% per trade), SZ11, SZ12, H1 (sweep 0,15% met zwak slot 0,40%) en H2 (sweep 0,15% met zwak slot 0,80%).
- *Kiezen* op 2018–2022, klok 0 en 30, 61 starts per jaar: hoogste kans op slagen, met hoogstens 0,5 punt vaker alles kwijt.
- *Overnemen alleen als* die ene versie op 2023–2026 (vier klokken) minstens 2 punten beter is, geen enkel jaar meer dan 2 punten slechter, 2026 niet slechter, alles kwijt hoogstens 0,5 punt vaker, en met dubbele kosten op de extra trades in beide perioden nog minstens gelijk aan nu.
- *Niet blind:* de bronnen zelf zijn gekozen op 2007–2021 en bekeken op 2022–2026.

**B. Vierde bron voor het privéaccount: de premie in VIX-futures.** Wie zich wil verzekeren tegen een beurskrach betaalt daarvoor. Daardoor staat de VIX-future meestal boven de VIX en zakt hij er langzaam naartoe. Regel van Simon en Campasano (gepubliceerd 2012, gemeten op 2007–2011), niets zelf afgesteld:
- *Regel:* neem de eerstvolgende future met nog minstens 10 handelsdagen. Dagelijkse zakking = (future − VIX) / handelsdagen tot de afloop. Verkoop bij meer dan 0,10 punt per dag, sluit onder 0,05. *V2* doet ook het omgekeerde: kopen onder −0,10, sluiten boven −0,05.
- *Uitvoering:* signaal op het slot, handelen op de opening van de volgende dag. Kosten 0,20 punt heen en terug (spread bij XTB 0,10, bij Plus500 0,21, plus glijden), ook bij elke wissel van contract. Geen nachtrente op een future.
- *Grootte:* vaste dagbeweging (14 dagen), maar **nooit meer dan 10% van de rekening**. Op 5 februari 2018 verdubbelde de future in één dag; dan kost hij hoogstens ongeveer 10%.
- *Eis:* Sharpe na kosten minstens 0,5 op 2007–2015 én op 2016–2021; daarna één controle op 2022–2026 van minstens 0,3. Daarna op de hele rekening (gewicht 1 naast sweep 2, goud 1, zwak slot 1): bij 30% val meer winst per maand in beide helften en geen verliesjaar. Buren (grens 0,05 en 0,15, een contract later, een dag later handelen, dubbele kosten) mogen niet omslaan.
- *Niet blind:* dat februari 2018 en maart 2020 slecht waren voor verkopers van de VIX is bekend.
- *Data:* dagkoersen per contract van de beurs zelf (Cboe, 2006 tot nu), VIX uit `../databank/`. Alleen zelf gebruiken, niet in de repo.

**C. Het groeiplan van FTMO, alleen meten.** FTMO maakt een funded rekening elke vier maanden 25% groter en geeft 90% in plaats van 80% van de winst als er in die vier maanden minstens 10% winst is gemaakt en minstens twee keer is uitbetaald, en de rekening niet onder de start staat ([FTMO](https://ftmo.com/en/scaling-plan/), gelezen 29 december 2026). Dat zat in geen enkele berekening. Meten: hoe vaak haalt `Funded houden` dat binnen een jaar, en wat scheelt het in geld? Er wordt niets aan de tactiek veranderd.
