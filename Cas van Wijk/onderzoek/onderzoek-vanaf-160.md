# Onderzoek vanaf ronde 160

Vervolg op `onderzoek-vanaf-155.md`. Zelfde afspraken: plan en eisen vóór de uitkomst, kiezen op oude jaren, één controle, niets inbouwen zonder een ja van Cas.

## Ronde 160: de bitcointrend verbeteren op jaren waar hij nooit op gemaakt is (Claude, 31 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken."

### Plan (vastgelegd vóór elke uitkomst)

**Waarom dit nieuw is.** De bitcointrend (instap boven het hoogste punt van 96 uur, drie eenheden met 1 uurbeweging ertussen, stop 3 uurbewegingen, daarna het laagste punt van 24 uur) is gekozen op 2018 en later. Zijn eigen instellingen zijn nooit apart getoetst; bij goud wel (ronde 110, 41 details). Sinds ronde 159 zijn er bitcoinkoersen per uur vanaf augustus 2011. Daarmee kan er gekozen worden op jaren die nog nergens voor gebruikt zijn.

**Versies, telkens één ding anders dan nu (43):**
- *Instap:* 24, 48, 72, 144, 192, 240 uur. *Uitstap:* laagste punt van 12, 36, 48, 72, 96 uur. *Stop:* 2, 4, 5, 6 uurbewegingen. *Eenheden:* 1, 2, 4, 6. *Afstand tussen eenheden:* 0,5, 1,5, 2 uurbewegingen. *Uurbeweging gemeten over:* 24, 96, 168 uur.
- *Tijd:* na 24, 48 of 72 uur dicht als de trade dan niet op winst staat. *Nacht:* elke dag voor de rente dicht wat niet op winst staat.
- *Stop naar de instapprijs* bij 1 of 2 keer de inzet winst. *Meeschuivende stop* op 3, 5 of 8 uurbewegingen onder de top, naast de uitstap van 24 uur.
- *Alleen instappen* als de markt rustig is, of juist druk (uurbeweging van 2 dagen onder of boven die van 20 dagen), of als de koers boven het gemiddelde van 20, 50 of 100 dagen staat.
- *Naar beneden:* gespiegeld, los en samen met omhoog. Eerder afgewezen in rondes 99 en 107, maar op koersen vanaf 2018 en voor 90 dagen; hier op nieuwe jaren.

**Meten.** Per dag in R (1 R = de inzet van één eenheid), open trades elke dag meegeteld, hoogstens 2% per idee zoals de robot. Kosten van FTMO, twee keer: (1) als deel van de prijs zoals nu, (2) meegegroeid met de beweging, zodat een trade toen in verhouding even duur is als nu (bitcoin bewoog toen veel meer, dus anders tellen kosten te weinig).

**Trap 1, kiezen op 2011–2013, 2014–2015 en 2016–2017.** Door mag een versie die, met allebei de kosten: over alle jaren samen een Sharpe heeft die minstens 0,10 hoger is, in minstens twee van de drie blokken beter is, en waarvan de buren (de waarden ernaast) samen ook beter zijn dan nu. Slagen er twee of meer uit verschillende groepen, dan mag de beste combinatie van twee mee.
**Trap 2, bevestigen op 2018–2020 en 2021–2022.** Sharpe over alles beter, en in geen van beide meer dan 0,10 lager.
**Trap 3, als hele rekening op 2018–2022** (echte robotcode, vier klokken): Challenge halen minstens 2 punten meer geslaagd of Funded houden minstens 10% meer per maand; de andere hoogstens 1 punt of 5% minder; geen extra verloren funded rekening. Hoogstens drie versies.
**Trap 4, één controle op 2023–2026** (vier klokken): Challenge halen en Funded houden allebei minstens gelijk, zwakste jaar hoogstens 1 punt lager, geen verloren funded rekening.
