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

### Uitkomst B: de VIX-premie is na 2015 weg, afgewezen

Dagkoersen van 261 contracten (5.176 handelsdagen). Berekening gecontroleerd met een bekend fonds: altijd verkocht zijn geeft hier 2011 −44%, 2012 +154%, 2017 +201%, 2018 −89%; het fonds XIV deed −46, +154, +188 en −92%.

| Versie (hoogstens 10% van de rekening) | Sharpe 2007–2015 | Sharpe 2016–2021 (eis 0,5) | Winst per jaar 2016 / 17 / 18 / 19 / 20 / 21 |
|---|---|---|---|
| **V1 verkoop bij meer dan 0,10 zakking per dag** | 1,12 | **−0,01** | +6 / +3 / −2 / −2 / −2 / −3 |
| V2 ook kopen bij het omgekeerde | 1,06 | −0,03 | +4 / +3 / −6 / −3 / +8 / −7 |
| buur: grens 0,05 | 0,61 | 0,21 | +8 / +4 / −2 / −1 / −0 / −3 |
| buur: grens 0,15 | 1,03 | 0,65 | +3 / +5 / −2 / +1 / +2 / +1 |
| buur: een contract later | 1,19 | 0,20 | +3 / +6 / −0 / −0 / −1 / −4 |
| dubbele kosten / zonder kosten | 0,76 / 1,47 | −0,38 / 0,36 | |

De regel was sterk in en vlak na het onderzoek waar hij uit komt en leverde daarna niets meer op, ook zonder kosten te weinig. De buur met grens 0,15 haalt de eis wel, maar dat is er één van de zes, met 6 trades per jaar; die achteraf kiezen is precies hoe je toeval vindt. **Afgewezen, 2022–2026 is niet geopend.** Op 5 februari 2018 en vanaf 24 februari 2020 stond de regel al aan de kant.

### Uitkomst A, keuze op 2018–2022

Vooraf gecontroleerd: met de extra trades op nul zijn alle 122 vergeleken starts gelijk aan de robot, en de eigen controles van de proefbank geven 0 fouten. Klok 0 en 30, 610 starts per versie, geslaagd binnen een half jaar met hoogstens drie challenges:

| Versie | 2018 / 19 / 20 / 21 / 22 | Samen | Alles kwijt (hoogstens 1,6%) |
|---|---|---|---|
| Nu | 48 / 78 / 93 / 46 / 2 | 53,3% | 1,1% |
| Z1 zwak slot 0,40 | 46 / 80 / 93 / 46 / 2 | 53,4% | 1,5% |
| Z2 zwak slot 0,80 | 47 / 76 / 93 / 48 / 2 | 53,4% | 2,6% (valt af) |
| S1 sweep 0,30 | 47 / 89 / 94 / 48 / 2 | 55,9% | 2,1% (valt af) |
| SZ11 sweep 0,30 en zwak slot 0,40 | 43 / 89 / 95 / 51 / 2 | 56,2% | 2,1% (valt af) |
| SZ12 sweep 0,30 en zwak slot 0,80 | 41 / 88 / 94 / 48 / 2 | 54,6% | 3,0% (valt af) |
| **H1 sweep 0,15 en zwak slot 0,40 (gekozen)** | 48 / 87 / 96 / 48 / 2 | **56,2%** | 1,5% |
| H2 sweep 0,15 en zwak slot 0,80 | 48 / 80 / 93 / 49 / 2 | 54,4% | 3,6% (valt af) |

Zwak slot alleen doet niets; de winst komt van de sweep in 2019. Keuze volgens de regel vooraf: H1. Nu één keer 2023–2026 open, vier klokken.

### Uitkomst A, controle op 2023–2026: afgewezen

Vier klokken, 976 starts per versie, 0 fouten in de eigen controles:

| Versie | 2023 / 24 / 25 / 26 | Samen | Alles kwijt |
|---|---|---|---|
| Nu (`Challenge halen` met E2) | 86 / 91 / 98 / 79 | **88,5%** | 0,3% |
| H1 sweep 0,15 en zwak slot 0,40 | 86 / 90 / 97 / 75 | 86,9% | 0,9% |

De eis was 2 punten beter en 2026 niet slechter; het is 1,6 punt slechter en 2026 zakt 4 punten. De dubbele kosten zijn niet meer gemeten. **De extra bronnen van het privéaccount helpen dus op geen enkele FTMO-rekening** (funded: ronde 153, challenge: deze ronde). Niet opnieuw proberen met een andere grootte. Bijvangst: `Challenge halen` zoals hij nu in het kantoor zit is voor het eerst op alle vier de klokken gemeten en houdt stand: 88,5% (2026: 79%).

### Uitkomst C: het groeiplan levert ongeveer 10% meer geld op, zonder andere trades

**Regels van FTMO, nagelezen op 29 december 2026.** Groeiplan: minstens 4 maanden sinds het begin of de vorige stap, in die 4 maanden 10% nettowinst en 2 afgeronde uitbetalingen, saldo boven de start. Dan 25% van de eerste grootte erbij en 90% in plaats van 80% van de winst. Aanvragen kan **alleen tijdens een uitbetaling**. Niet voor Instant.

**Nieuw en belangrijk:** na elke uitbetaling krijg je een **nieuwe rekening** ("After you pass a phase or receive a reward, you get a new account"). Geld laten staan heet Rollover: de winstdeling gaat er eerst af, later haal je het er voor 100% uit. Onze test liet één rekening doorlopen. Daarom eerst nagemeten met `wissel=4` (vier dagen niets, dan een nieuwe rekening met 3% extra en een lege geschiedenis). Zelfde 288 starts, klok 0 en 30, 0 rekeningen kwijt:

| Winst per maand | 2018 / 19 / 20 / 21 / 22 | Samen | 2023 / 24 / 25 / 26 | Samen |
|---|---|---|---|---|
| Een rekening die doorloopt (oude test) | 0,67 / 1,46 / 1,80 / 0,15 / 0,01 | 0,82 | 2,00 / 0,96 / 2,31 / 0,91 | 1,60 |
| **Nieuwe rekening, startsaldo 10.000 ingevuld** | 0,57 / 1,43 / 1,81 / 0,13 / 0,01 | 0,79 | 2,11 / 0,88 / 2,26 / 0,88 | **1,58** |
| Losse robot met `StartSaldo=0` | niet vergeleken | | 1,45 / 0,54 / 1,25 / 0,87 | 1,04 |

De oude cijfers kloppen dus. Maar de losse robot nam met `StartSaldo=0` het eerste saldo (10.300) als start: uitbetaald 0,79 in plaats van 1,52% per maand en vaker diep (4,7 tegen 0,8% van de starts 8% onder 10.000). **Uitleg aangepast: StartSaldo is de grootte van de rekening.** Het kantoor doet dit al goed (`maatVan` maakt van 10.300 weer 10.000); na een vergroting naar 12.500 moet Cas het startsaldo zelf invullen.

Naar Cas uitbetaald in een jaar, dollar op 10.000, met een nieuwe rekening na elke uitbetaling (`groei.py <map> nieuw`):

| Jaar | Zonder groeiplan | Met groeiplan | Minstens een stap |
|---|---|---|---|
| 2018 / 19 / 20 / 21 / 22 | 510 / 1.280 / 1.683 / 120 / 9 | 596 / 1.466 / 1.884 / 120 / 9 | 25 / 50 / 50 / 0 / 0% |
| 2023 | 1.945 | 2.169 | 72% |
| 2024 | 807 | 877 | 16% |
| 2025 | 2.110 | 2.371 | 72% |
| **2026** | **538** | **538** | 25% (te laat voor nog een uitbetaling) |
| 2018–2022 / 2023–2026 samen | 721 / 1.350 | 815 / 1.489 | 25 / 46% |

Over twee jaar (een rekening die doorloopt, start 2018, 2019, 2020, 2023 en 2024) is het 1.952 → 2.505 en 1.877 → 2.138 dollar. Telt de 3% die blijft staan niet mee als winst (eis 13%), dan verandert het weinig: 754 → 840 en 1.373 → 1.489 op de doorlopende rekening. **Dit gaat als advies in `TACTIEK.md` van Funded houden; aan de trades verandert niets.** De eerste uitbetaling is 0,6% van de start lager door de Rollover, dat zit niet in de tabel.

*Beperkt:* wat FTMO precies "saldo boven de start" noemt en of 10% over de eerste of de nieuwe grootte telt, staat niet op de site. Hier telt het over de nieuwe grootte. Vier dagen wachten is een aanname (FTMO noemt 1 tot 2 werkdagen).

### Conclusie ronde 155

A en B afgewezen, C is een advies. `Challenge halen`, `Funded houden` en `Privé account` handelen precies zoals ze deden.

*Controle na het aanpassen van de proefbank:* `proef.cjs` gewoon en met `alles` elk 79 goed, 0 fout; `oud` 4 goed, 0 fout. De robot zelf (`TVW-Plus.mq5`) en het kantoor zijn niet aangeraakt.

## Ronde 156: wanneer uitbetalen, welke tweede rekening, en de echte goudspread bij FTMO (Claude, 29 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken." De demo op de VPS blijft ongewijzigd. Nieuwe signalen zijn in 155 rondes bijna altijd na 2022 verdwenen; wat wel hielp waren de regels van FTMO zelf. Daarom drie dingen die nog nooit zijn gemeten.

### Plan (vastgelegd vóór elke uitkomst)

**A. Funded houden: wanneer vraag je een uitbetaling aan, en hoeveel laat je staan?** Nu: elke 14 dagen alles boven 3%. Die 3% komt uit ronde 15, met een oudere tactiek en een rekening die doorliep. Sindsdien bekend: na elke uitbetaling een nieuwe rekening, het groeiplan (ronde 155), en **Prime**: na vier uitbetaalrondes met elk minstens 4% winst (niet per se achter elkaar, meegenomen geld telt niet mee) krijg je 90% in plaats van 80% ([FTMO](https://ftmo.com/en/faq/how-do-i-qualify-for-the-prime-status), gelezen 29 december 2026).
- *Versies:* laten staan 0, 1, 3 (nu), 5 of 8%; aanvragen elke 14 dagen (nu) of pas bij minstens 4% winst in die ronde. Zonder 8% met 4% zijn dat negen versies, met nu erbij. Trades en risico blijven gelijk.
- *Meten:* echte robotcode, nieuwe rekening na elke uitbetaling, FTMO-kosten, lots van nu. Geld voor Cas na een jaar: alles wat is uitbetaald na de winstdeling, met groeiplan en Prime, plus wat er op dat moment nog uit te halen is. Zo wint laten staan of opnemen niet vanzelf.
- *Kiezen* op 2018–2022 (klok 0 en 30, 16 starts per jaar): meeste geld na een jaar, 0 rekeningen kwijt, en na twee jaar (starts 2018–2020) ook meer dan nu.
- *Overnemen alleen als* die ene versie op 2023–2026 (vier klokken) minstens 5% meer geld geeft na een jaar en na twee jaar (starts 2023 en 2024), geen jaar meer dan 3% lager, 0 rekeningen kwijt en hoogstens 1 punt vaker 8% onder de start.

**B. Welke tweede challenge koop je van het uitbetaalde geld?** Het advies zegt "later 25.000". Dat is nooit vergeleken. De prijs per dollar rekening daalt snel: 10.000 kost 89 euro, 25.000 kost 250, 50.000 kost 345 en 100.000 kost 540.
- *Plan van de eerste rekening blijft:* 10.000 dollar, Challenge halen, hoogstens drie challenges, dan Funded houden met groeiplan.
- *Versies:* nooit een tweede; of een tweede van 10.000, 25.000, 50.000 of 100.000 zodra er genoeg is **uitbetaald**, dus nooit extra eigen geld. Mislukt die, dan pas een nieuwe als er weer genoeg is uitbetaald. Hoogstens twee rekeningen. *N* = naast elkaar, *W* = wisselen: de eerste rekening stopt als de tweede gekocht wordt (het kantoor kan er maar één tegelijk).
- *Meten:* netto geld na twee jaar (starts 2018–2020 en 2023–2024, klok 0 en 30), met alle challenges en de VPS (15 dollar per maand, bij N 30) eraf; hoe vaak eindigt Cas met verlies; en de slechtste 10%.
- *Extra versie, vastgelegd na het bekijken van één pad (start januari 2024, om het programma te controleren) en vóór elke telling:* in dat pad kwam er na de tweede uitbetaling bijna anderhalf jaar niets meer uit, omdat de rekening onder de start stond en de rem hem dan klein laat handelen. Daarom ook *V*: een nieuwe challenge van 10.000 (of 100.000) kopen zodra de funded rekening 60 dagen achter elkaar onder de start staat, uit het geld dat al is uitbetaald.
- *Advies verandert alleen als* een versie in beide perioden gemiddeld meer oplevert dan 25.000 en Cas niet meer dan 2 punten vaker met verlies eindigt dan zonder tweede rekening. Er wordt niets gebouwd.

**C. De echte goudspread bij FTMO.** De test rekent met 1,45 honderdste procent, dus 53 cent bij een goudprijs van 3.658 dollar. Een site die de spread bij FTMO doorlopend meet ([Prop Spread](https://www.propspread.com/providers/ftmo), 28 en 29 december 2026, tussen 23.00 en 04.30 UTC) laat 50 tot 65 cent zien, gemiddeld rond 60, met 5 dollar commissie per lot. Dat zijn net de uren waarin Azië handelt. Alleen meten, geen keuze: wat blijft er over van `Challenge halen` en `Funded houden` als goud altijd 64 cent kost (`spreadg=1.75`)? En ter informatie met 28 cent (0,77), wat andere firma's nu rekenen.

### Uitkomst A: zoals het nu gaat is het beste

Geld voor Cas na een jaar, dollar op 10.000 (uitbetaald plus wat er nog uit te halen is, met groeiplan en Prime), 144 starts per versie, 0 rekeningen kwijt:

| Laten staan | Aanvragen | 2018 / 19 / 20 / 21 / 22 | Samen |
|---|---|---|---|
| 0% | elke 14 dagen | 688 / 921 / 1.639 / 195 / 75 | 704 |
| 0% | bij 4% winst | 633 / 1.321 / 1.816 / 176 / 25 | 794 |
| 1% | elke 14 dagen | 532 / 897 / 1.678 / 159 / 38 | 661 |
| 1% | bij 4% winst | 585 / 1.332 / 1.709 / 164 / 19 | 762 |
| **3% (nu)** | **elke 14 dagen** | 594 / 1.487 / 1.871 / 105 / 14 | **814** |
| 3% | bij 4% winst | 572 / 1.501 / 1.737 / 115 / 6 | 786 |
| 5% | elke 14 dagen | 531 / 1.277 / 1.772 / 75 / 0 | 731 |
| 5% | bij 4% winst | 533 / 1.243 / 1.652 / 66 / 0 | 699 |
| 8% | elke 14 dagen | 460 / 1.362 / 1.815 / 61 / 0 | 740 |

Geen versie geeft na een jaar meer dan nu. De controle op 2023–2026 is niet geopend. Prime haalt nu 13% binnen een jaar en 36% binnen twee jaar; er speciaal op wachten kost meer dan het oplevert.

### Gevonden tijdens het rekenen: een rekening van 10.000 blijft na een dip te lang stilstaan

In ronde 143 stond: "stilstaan ligt aan de markt en niet aan de rem of het kleinste lot". Dat klopte voor één jaar, met steeds een verse rekening. **Over twee jaar klopt het niet.** Zelfde code, zelfde dagen, starts 2023–2024, alleen rekeningen die geslaagd zijn en daarna minstens 540 dagen liepen:

| Funded rekening | Uitbetaald per half jaar (1e / 2e / 3e) | Eerst onder 96%, daarna terug op de start | Ooit een jaar niets uitbetaald |
|---|---|---|---|
| 10.000 dollar (72 stuks) | 8,0 / 6,1 / 1,6% | 64% | 61% |
| 50.000 dollar (65 stuks) | 9,6 / 11,1 / 7,1% | 100% | 28% |

Op 2018–2022 is het verschil klein (6,3 / 3,9 / 3,1 tegen 6,0 / 6,1 / 3,3%). De oorzaak bij 10.000: onder 98% van de start wil de robot ongeveer 0,17% per goudtrade, maar het kleinste lot kost ongeveer 0,5%. Dan neemt hij **geen enkele** goudtrend meer, ook niet in een topjaar. Tussen 98 en 99,5% neemt hij juist vier keer het kleinste lot, dus meer dan bedoeld.

### Plan D: het kleinste lot over het hele idee verdelen (vastgelegd vóór elke uitkomst)

Een goudtrend bestaat uit hoogstens vier eenheden. Nu wordt elke eenheid los afgerond. Nieuw: afronden op het hele idee. Wil de robot vier keer 0,17%, dan is dat samen 0,68% en neemt hij één keer het kleinste lot in plaats van niets. Het risico per idee blijft dus zoals bedoeld. Dat is iets anders dan de versies L en M uit ronde 143: die namen alle vier de eenheden met het kleinste lot en dus tot vier keer te veel risico.
- *I1:* alleen als een eenheid onder de helft van het kleinste lot valt (nu: geen trade). *I2:* altijd als een eenheid kleiner is dan het kleinste lot, dus ook minder eenheden als nu te veel wordt genomen. Alleen goudtrend op funded; bitcoin heeft kleine lots en Azië is één trade.
- *Meten:* zoals A (nieuwe rekening na elke uitbetaling), nu met **twee jaar** als hoofdmaat. Een rekening die kwijt is brengt daarna niets meer op.
- *Kiezen* op 2018–2020 na twee jaar en 2018–2022 na een jaar (klok 0 en 30): meeste geld na twee jaar, hoogstens 1% kwijt binnen twee jaar, hoogstens 10% van de starts ooit 8% onder de start, na een jaar niet minder dan nu.
- *Overnemen alleen als* die versie op 2023–2026 (vier klokken) na twee jaar minstens 10% meer geld geeft, na een jaar gemiddeld en in 2026 niet minder, hoogstens 1% kwijt, hoogstens 10% ooit 8% onder de start, en met dubbel glijden nog steeds minstens gelijk aan nu met dubbel glijden.
- *Niet blind:* de jaren 2023–2024 van de versie van nu zijn hierboven bekeken; van I1 en I2 is nog niets bekend.

### Uitkomst D op 2018–2022: meer geld, maar niet veilig genoeg

| Versie | Geld na 1 jaar (2018 / 19 / 20 / 21 / 22) | Samen | Na 2 jaar (2018 / 19 / 20) | Samen | Kwijt | 8% onder de start | Eerste jaar niets |
|---|---|---|---|---|---|---|---|
| nu | 594 / 1.487 / 1.871 / 105 / 14 | 814 | 1.514 / 3.047 / 1.862 | 2.141 | 0 van 144 | 0% | 23% |
| I1 | 645 / 1.704 / 2.081 / 109 / 15 | 911 | 1.812 / 3.885 / 2.267 | 2.654 | 2 van 144 | 23% | 15% |
| I2 | 487 / 1.681 / 2.273 / 112 / 2 | 911 | 1.181 / 3.820 / 2.510 | 2.503 | 3 van 144 | 23% | 14% |

Beide halen de grenzen voor veiligheid niet (hoogstens 1% kwijt, hoogstens 10% ooit 8% onder de start). De controle blijft dicht.

**Vervolg D2, vastgelegd vóór elke uitkomst ervan en vóór 2023–2026.** De schade ontstaat onderin: onder 94% van de start staat de rem op 0,1 en is er nog maar een paar kleinste lots ruimte. Daarom I1 alleen zolang het saldo hoog genoeg is: vanaf **94%** (de laatste trede van de rem), **95%** of **96%** van de start; daaronder zoals nu. Zelfde eisen, zelfde keuze op de oude jaren, daarna hoogstens één controle. Haalt geen van de drie de grenzen, dan blijft `Funded houden` zoals hij is.

### Uitkomst B: een grotere tweede rekening geeft gemiddeld meer, maar de eis is niet gehaald

Het hele plan over **twee jaar**: eerste challenge 10.000 (hoogstens drie keer), dan funded met groeiplan, tweede challenge alleen van uitbetaald geld. Netto dollars na alle kosten, 138 starts (2018–2020) en 92 starts (2023–2024):

| Tweede rekening | 2018–2020 gemiddeld / middelste | Eindigt met verlies | 2023–2024 gemiddeld / middelste | Eindigt met verlies |
|---|---|---|---|---|
| Geen | 868 / 286 | 45% | 1.206 / 1.219 | 38% |
| 10.000, naast elkaar | 979 / −359 | 57% | 1.611 / 1.522 | 35% |
| **25.000, naast elkaar (advies nu)** | 1.908 / −264 | 56% | 2.914 / 2.580 | 33% |
| 50.000, naast elkaar | 2.722 / −386 | 60% | 4.484 / 2.479 | 36% |
| 100.000, naast elkaar | 4.223 / −256 | 59% | 6.272 / 1.008 | 40% |
| 25.000, eerste stopt | 1.092 / −192 | 55% | 2.051 / 1.434 | 37% |
| 50.000, eerste stopt | 1.956 / −333 | 61% | 3.657 / 2.080 | 41% |
| 100.000, eerste stopt | 3.526 / −185 | 62% | 5.675 / 188 | 48% |
| V: 10.000 pas na 60 dagen onder de start, naast elkaar | 921 / −455 | 56% | 1.558 / 1.342 | 37% |
| V: 10.000, eerste stopt | 483 / −378 | 65% | 932 / 758 | 37% |
| V: 100.000, eerste stopt | 2.898 / −185 | 62% | 4.222 / −25 | 51% |

- De slechtste 10% is in alle versies ongeveer hetzelfde (−550 tot −709 dollar), omdat de tweede nooit van eigen geld komt.
- Het gemiddelde stijgt door een paar grote winnaars. In 2018–2020 wordt de middelste start juist slechter: de kleine winst van de eerste rekening gaat dan op aan een nieuwe challenge.
- **Oordeel volgens de vooraf gezette regel: het advies blijft 25.000.** Geen enkele versie houdt de kans op verlies in 2018–2020 binnen 2 punten van "geen tweede". 25.000 haalt dat zelf ook niet; in 2023–2024 is het wel de rustigste keuze (33% verlies, hoogste middelste start).
- **Naast elkaar is steeds beter dan wisselen**, maar het kantoor kan maar één rekening tegelijk. Daarvoor zou een tweede MetaTrader met de losse robot nodig zijn (vraag aan Cas, niet gebouwd).
- **Eerlijk over het hele plan:** na twee jaar eindigt 38 tot 45% van de starts met verlies (hoogstens ongeveer 650 dollar), ook met alleen de eerste rekening. Dat was nog nooit over twee jaar gemeten.

### Uitkomst C: de hogere goudspread kost weinig

2023 / 24 / 25 / 26, klok 0 en 30; 122 challenges en 32 funded rekeningen per jaar:

| Goudspread | Challenge halen | Samen | Funded houden, per maand | Samen |
|---|---|---|---|---|
| 53 cent (test) | 84 / 86 / 100 / 84% | 88,7% | 2,02 / 0,84 / 2,20 / 0,80 | 1,46% |
| **64 cent (de duurste uren bij FTMO nu)** | 84 / 85 / 100 / 83% | **87,9%** | 1,94 / 0,86 / 2,13 / 0,65 | **1,40%** |
| 28 cent (andere firma's) | 85 / 90 / 100 / 84% | 90,0% | 2,43 / 1,35 / 2,63 / 0,87 | 1,82% |

Ook als goud altijd 64 cent kost, blijven de tactieken overeind. Bij de andere firma's in de laatste rij gelden andere regels; dat is geen advies. De spreadmeting is een momentopname uit de week na kerst, uit de nacht en de vroege ochtend; de uren van Londen en New York ontbreken.

### Uitkomst D2, keuze op 2018–2022

144 starts per versie (96 daarvan over twee jaar), klok 0 en 30, dollar op 10.000:

| Versie | Na 1 jaar | Na 2 jaar | Kwijt | 8% onder de start | Diepste stand | Ooit een jaar niets (over twee jaar) |
|---|---|---|---|---|---|---|
| nu | 814 | 2.141 | 0 | 0% | −7,3% | 68% |
| J94: I1 vanaf 94% van de start | 909 | 2.399 | 0 | 2,1% | −8,2% | 59% |
| **J95: vanaf 95% (gekozen)** | **896** | **2.507** | 0 | 1,4% | −8,3% | 56% |
| J96: vanaf 96% | 869 | 2.285 | 0 | 0% | −7,5% | 60% |

Alle drie halen de grenzen en zijn beter dan nu; J95 geeft na twee jaar het meest (+17%, na een jaar +10%). Nu één keer 2023–2026 open: vier klokken, J95 tegen nu, met de eisen uit plan D.

### Uitkomst D2, de ene controle op 2023–2026: gehaald

Vier klokken, 252 starts per versie (128 over twee jaar), dollar op 10.000, zelfde maat als hierboven:

| Startjaar | Nu, na 1 jaar | J95, na 1 jaar | Verschil | Nu, na 2 jaar | J95, na 2 jaar | Verschil |
|---|---|---|---|---|---|---|
| **2023** | 2.381 | 2.280 | **−101** | 3.416 | 4.643 | +1.227 |
| 2024 | 1.334 | 2.238 | +904 | 2.834 | 5.114 | +2.280 |
| 2025 | 2.671 | 3.397 | +726 | – | – | – |
| 2026 (zwakste) | 509 | 803 | +294 | – | – | – |
| Samen | 1.724 | 2.180 | +26% | 3.125 | 4.879 | +56% |

- Kwijt: 0 tegen 0. Ooit 8% onder de start: 0,8 tegen 1,2%. Diepste stand −9,2 tegen −9,1%, slechtste dag −3,1 tegen −2,9%.
- Ooit een jaar niets uitbetaald (over twee jaar): 13 tegen 38%. Eerste jaar niets: 3 tegen 8%.
- Per klok: na twee jaar op alle vier beter in het gemiddelde van beide jaren (klok 0 / 15 / 30 / 45), na een jaar ook op alle vier in het gemiddelde van de vier jaren.

**Breektoets (vastgelegd vóór de uitkomst, geen nieuwe keuze):** (1) dubbel glijden uit plan D; (2) goud op 5.500 dollar in plaats van 3.658, zodat het kleinste lot nog zwaarder weegt; (3) goudspread van 64 cent. Bij elk moet J95 na een en na twee jaar minstens gelijk zijn aan nu onder dezelfde omstandigheden, met hoogstens 1% kwijt.

### Uitkomst van de breektoets: J95 blijft overal ruim beter

Dollar op 10.000, nu tegen J95 onder dezelfde omstandigheden:

| Proef | Na 1 jaar | Na 2 jaar | Kwijt (nu / J95) | 8% onder de start (nu / J95) |
|---|---|---|---|---|
| Gewoon (vier klokken, 2023–2026) | 1.724 → 2.180 | 3.125 → 4.879 | 0 / 0 van 252 | 1,2 / 0,8% |
| Dubbel glijden (vier klokken) | 1.244 → 1.765 | 1.708 → 3.256 | 0 / **2** van 252 | 2,8 / 4,0% |
| Goud op 5.500 dollar (2019, 2020, 2023, 2024, 2026) | 1.087 → 1.320 | 1.718 → 2.158 | 0 / 0 van 158 | 0 / 0% |
| Goudspread 64 cent (2023, 2024, 2026) | 990 → 1.527 | 1.714 → 3.696 | 0 / 0 van 94 | 4,3 / 2,1% |

- **Zwakke plek:** met dubbel glijden gaan twee rekeningen kwijt, allebei gestart begin 2023 op klok 30, na 616 en 663 dagen, zonder ooit een uitbetaling. Op klok 0 en 30 is dat 1,6% (boven de grens van 1%), op alle vier de klokken 0,8% (eronder). Welke klokken telden, stond niet in de toets; daarom staan beide hier. Binnen het eerste jaar ging er in geen enkele proef een rekening kwijt.
- Per start vergeleken is J95 na twee jaar beter in 72% (2023) en 89% (2024) van de starts en in 50 tot 59% op 2018–2020. Zonder de beste 10% blijft het voordeel in 2023 en 2024 staan (+849 en +1.833), op 2018–2020 bijna niet (+12, +294 en −36). Het voordeel is dus vooral groot in jaren met een sterke goudtrend.
- Uitbetaald per maand in het eerste jaar, 2023 / 24 / 25 / 26: nu 2,24 / 1,29 / 2,51 / 0,80 (samen 1,71%), J95 2,11 / 2,05 / 3,06 / 1,13 (**samen 2,09%**). Op 2018–2022: 0,75 → 0,83%.

**Het hele plan van twee jaar met J95** (eerste challenge 10.000, hoogstens drie keer, daarna funded, geen tweede rekening; netto dollars na alle kosten, klok 0 en 30, zelfde starts):

| | Nu, gemiddeld / middelste | J95, gemiddeld / middelste | Eindigt met verlies, nu → J95 |
|---|---|---|---|
| 2018–2020 (138 starts) | 868 / 286 | **1.247 / 727** | 45 → **35%** |
| 2023–2024 (92 starts) | 1.206 / 1.219 | **2.353 / 2.312** | 38 → **26%** |

De slechtste 10% blijft in 2018–2020 gelijk (−645) en wordt in 2023–2024 iets beter (−550 → −455): dat zijn vooral starts waarin geen enkele challenge slaagt. Zwakste startjaar blijft 2018 (961 dollar gemiddeld, 57% eindigt met verlies).

**Oordeel: gehaald. J95 is de nieuwe beste versie van `Funded houden`.** De regel in gewone woorden: *kost het kleinste goudlot meer dan twee keer zoveel als de robot wil riskeren, dan neemt hij niet niets, maar één of twee eenheden van de vier, zolang het saldo boven 95% van de start staat.* Alles eronder blijft zoals het is. Bouwen in het kantoor en de losse robot pas na een ja van Cas.

## Ronde 157: het idee-lot in Challenge halen (Claude, 29 december 2026)

### Plan (vastgelegd vóór elke uitkomst)

In ronde 137 (plan C) stond "afronden over de hele stapel van een trend" al als idee, maar dat is toen nooit getest. In de challenge mag het kleinste lot nu al vanaf een kwart van het gewenste risico. Tussen 94 en 98% van de start neemt de robot daardoor per goudidee tot twee keer te veel, en onder 94% helemaal geen goud meer.
- *C1:* alleen als er nu geen trade komt (een eenheid onder een kwart van het kleinste lot, dus onder ongeveer 94%): afronden over het hele idee. *C2:* altijd als een eenheid kleiner is dan het kleinste lot, dus ook minder eenheden tussen 94 en 98%.
- *Basis:* `Challenge halen` zoals in het kantoor (ronde 155 A): 180 dagen, hoogstens drie challenges, 10.000 dollar, goud op 3.658 dollar.
- *Kiezen* op 2018–2022 (klok 0 en 30, 610 starts): hoogste kans op slagen, minstens 1 punt meer dan nu, hoogstens 0,5 punt vaker alles kwijt.
- *Overnemen alleen als* die versie op 2023–2026 (vier klokken) minstens 2 punten beter is, geen enkel jaar meer dan 2 punten slechter, 2026 niet slechter, en alles kwijt hoogstens 0,5 punt vaker.

### Uitkomst: afgewezen, de controle blijft dicht

| Versie | 2018 / 19 / 20 / 21 / 22 | Samen | Alles kwijt |
|---|---|---|---|
| Nu | 48 / 78 / 93 / 46 / 2 | **53,3%** | 1,1% |
| C1 | 48 / 78 / 93 / 46 / 2 | 53,3% | 1,1% |
| C2 | 47 / 77 / 89 / 47 / 1 | 52,1% | 1,1% |

C1 verandert bijna niets: onder 94% van de start wacht er na 60 dagen toch al een nieuwe challenge. C2 is iets slechter, vermoedelijk omdat hij tussen 94 en 98% minder eenheden neemt en daardoor langzamer terugkomt. **Niet opnieuw proberen.** `Challenge halen` blijft zoals hij is.

## Ronde 158: het plan slimmer, zonder iets aan het kantoor te veranderen (Claude, 30 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken." J95 bouwen we niet in (nee van Cas, 30 december 2026). De demo loopt door. Deze ronde zoekt dus verbeteringen die Cas met de hand kan doen, met de tactieken precies zoals ze nu zijn.

### Plan (vastgelegd vóór elke uitkomst)

**A. Een funded rekening die vastzit, vervangen door een nieuwe challenge van 95 dollar.** In de challenge gaf "na 60 dagen onder de start een nieuwe" 15 punten extra (ronde 130). Een funded rekening van 10.000 die diep gezakt is staat vaak een jaar stil (ronde 156) en is dan niets waard: er valt niets uit te betalen.
- *Regel:* staat het saldo W dagen achter elkaar onder T% van de start, dan stopt die rekening en begint Cas opnieuw met `Challenge halen` (hoogstens drie challenges, daarna weer funded). Van eigen geld. De regel geldt daarna ook voor de nieuwe rekening.
- *Zeven versies:* T = 97 of 95, W = 30, 60 of 120 dagen, en S: 180 dagen geen uitbetaling en onder de start.
- *Meten:* netto dollars na twee jaar vanaf de eerste challenge, met inschrijfgeld, VPS en groeiplan, zoals ronde 156 B. Eén rekening tegelijk, dus het kantoor kan dit.
- *Kiezen* op starts van 2018–2020 (klok 0 en 30): hoogste gemiddelde, met niet vaker verlies aan het eind dan nu en de slechtste 10% hoogstens 100 dollar lager.
- *Advies aanpassen alleen als* die versie op starts van 2023–2024 (vier klokken) gemiddeld minstens 10% meer geeft, in geen van beide jaren minder, niet vaker met verlies eindigt en de slechtste 10% hoogstens 100 dollar lager is.
- *Niet blind:* in ronde 156 gaf wisselen na 60 dagen onder de start (100%), betaald van uitbetaald geld, minder dan niets doen. Wisselen op een diepere stand en van eigen geld is nieuw.

**B. Hoe groot moet de eerste rekening zijn, gemeten over twee jaar?** Ronde 142 keek één jaar ver. Op 25.000 en 50.000 is het kleinste goudlot 2,5 en 5 keer minder zwaar. Alleen meten: kans op slagen, netto na twee jaar, hoe vaak verlies, het ergste geval, en winst per betaalde dollar. Cas wil met 10.000 beginnen; dat blijft zo tot hij iets anders zegt.

**C. Privéaccount: inzet naar de drukte van de hele rekening (vastgelegd op 30 december 2026, vóór de uitkomst).** In ronde 149 hielp een plafond op de schommeling per munt flink. Voor de hele rekening (sweep, goud en zwak slot samen) is dat nooit getest. In de literatuur helpt minder inzet in drukke tijden vooral bij trends (Moreira en Muir 2017; Harvey en anderen 2018). Het hangt niet af van winst of verlies, dus het is geen verdubbelen na verlies en ook geen rem.
- *Regel:* de drukte is de schommeling van de rekening over de laatste L dagen, gemeten op een schaduwrekening met vaste inzet, tot en met gisteren. Nieuwe trades krijgen inzet × (gewone drukte van het afgelopen jaar / drukte nu), binnen grenzen.
- *Zes versies:* L = 20 of 60 dagen, met grenzen 0,5 tot 1,5 (V1, V2) of 0,25 tot 1, dus alleen kleiner (V3, V4). V5 en V6: hetzelfde als V1 en V2, maar elke bron op zijn eigen drukte.
- *Kiezen op 2016–2021,* bij een inzet die daar precies 30% val geeft: winst per maand hoger dan nu in 2016–2018 én in 2019–2021, Sharpe minstens 0,10 hoger, geen verliesjaar, en de versie met de andere L ook beter dan nu.
- *Eén controle op 2022–2026:* winst per maand bij 30% val en Sharpe allebei hoger dan nu en geen slechter slechtste jaar.

**D. Een FTMO-rekening zonder rente per nacht, met de tactieken van nu (ter informatie, vastgelegd vóór de uitkomst).** Ronde 131 mat dit voor de oude tactiek: 3 tot 7 punten. Op 30 december 2026 opnieuw nagezocht: op de pagina's van FTMO zelf staat er niets over, één vergelijkingssite zegt "op verzoek via de klantenservice", drie andere vonden niets of zeggen dat het niet bestaat. Meten: Challenge halen en Funded houden met `renteg=0 renteb=0`, klok 0 en 30, 2018–2026. Er wordt niets gekozen; het zegt alleen of een berichtje aan de klantenservice de moeite waard is.

### Uitkomst A: een vastzittende funded rekening vervangen levert niets op, afgewezen

Netto dollars na twee jaar, 138 starts (2018–2020, klok 0 en 30):

| Versie | Gemiddeld | Middelste | Slechtste 10% | Eindigt met verlies | Wissels |
|---|---|---|---|---|---|
| **Nu: gewoon laten staan** | **868** | 286 | −645 | 45% | 0 |
| Onder 97%, 30 / 60 / 120 dagen | 660 / 837 / 698 | 75 / 390 / 220 | −751 / −751 / −930 | 46 / 36 / 46% | 1,4 / 1,0 / 0,7 |
| Onder 95%, 30 / 60 / 120 dagen | 767 / 862 / 830 | 360 / 315 / 286 | −835 / −645 / −645 | 45 / 40 / 45% | 0,6 / 0,4 / 0,2 |
| 180 dagen geen uitbetaling | 810 | 435 | −835 | 33% | 1,2 |

- Geen enkele versie heeft een hoger gemiddelde dan nu, dus er is niets gekozen en 2023–2024 is niet geopend. De nieuwe challenge kost tijd en geld, en een deel van de oude rekeningen komt vanzelf terug.
- Vaker klein winnen kan wel (33% verlies in plaats van 45%), maar dan zijn de grote winnaars kleiner. Het advies blijft: laat een funded rekening staan.

### Uitkomst C: inzet naar drukte is op het privéaccount slechter, afgewezen

`prive/drukte.py keuze` (15 seconden), inzet steeds zo dat de diepste val op 2016–2021 precies 30% is:

| Versie | Per maand 2016–2021 | 2016–2018 | 2019–2021 | Sharpe | 2018 (zwakste) |
|---|---|---|---|---|---|
| **Nu: vaste inzet** | **6,07%** | 5,79 | 6,36 | **2,12** | +9% |
| V1 / V2: 20 / 60 dagen, 0,5 tot 1,5 keer | 5,24 / 5,79 | 4,24 / 5,25 | 6,25 / 6,33 | 2,00 / 2,03 | −4 / +6% |
| V3 / V4: alleen kleiner | 5,23 / 5,84 | 4,47 / 5,43 | 6,00 / 6,25 | 2,04 / 2,09 | −5 / +7% |
| V5 / V6: elke bron apart | 5,43 / 6,03 | 4,42 / 5,68 | 6,44 / 6,38 | 2,02 / 2,02 | −10 / +10% |

Alle zes zijn slechter dan de vaste inzet, dus de controle is niet geopend. De bronnen verdienen juist in drukke tijden, en het plafond per munt uit ronde 149 vangt het ergste al op. Niet opnieuw proberen.

### Uitkomst B: de grootte van de eerste rekening maakt over twee jaar veel uit

Precies dezelfde tactieken, hoogstens drie challenges, daarna funded met groeiplan, netto na inschrijfgeld (89, 250 en 345 euro per keer) en VPS. 10.000 en 50.000 op vier klokken (276 en 184 starts), 25.000 alleen op klok 0 en 30:

| Eerste rekening | Fases gehaald | Netto gemiddeld | Netto middelste start | Slechtste 10% | Eindigt met verlies |
|---|---|---|---|---|---|
| 10.000, 2018–2020 | 91% | 501 | −5 | −645 | 50% |
| 25.000, 2018–2020 | 86% | 2.658 | 559 | −1.161 | 46% |
| 50.000, 2018–2020 | 89% | 6.547 | 4.329 | −1.464 | 33% |
| 10.000, 2023–2024 | 97% | 1.385 | 1.313 | −550 | 26% |
| 25.000, 2023–2024 | 98% | 5.725 | 5.770 | +2.058 | 4% |
| 50.000, 2023–2024 | 97% | 17.192 | 17.558 | +4.880 | 5% |

Per startjaar (netto gemiddeld, tussen haakjes hoe vaak verlies):

| Startjaar | 10.000 | 50.000 |
|---|---|---|
| 2018 (zwakste) | 306 (64%) | 4.455 (43%) |
| 2019 | 934 (37%) | 11.464 (15%) |
| 2020 | 262 (49%) | 3.722 (39%) |
| 2023 | 1.924 (14%) | 16.377 (8%) |
| 2024 | 846 (37%) | 18.008 (3%) |

- **De klok (geluk) telt zwaar mee.** 10.000 geeft op 2018–2020 per klok −46 / 242 / 1.782 / 25 dollar en op 2023–2024 2.298 / 1.234 / 115 / 1.895. Daarom zijn de twee andere klokken er na de eerste uitkomst bij gemeten. 50.000 is op alle vier de klokken beter: 2.134 / 6.620 / 11.306 / 6.129 en 19.479 / 15.088 / 11.471 / 22.731. Van dezelfde startdagen eindigt 50.000 in 71% en 94% hoger. De cijfers van 868 en 1.206 dollar (ronde 156 B en A hierboven) zijn van twee klokken.
- Slagen gaat ongeveer even vaak. Het verschil komt uit twee dingen. *Vaste kosten:* VPS en inschrijfgeld zijn op 10.000 samen ruim 5% van de rekening en op 50.000 ruim 2%. *Het kleinste goudlot:* een rekening van 10.000 die iets zakt neemt geen goud meer. In 2023–2024 (klok 0 en 30) staat daardoor 57, 41 en 27% van de rekeningen een jaar of langer stil bij 10.000, 25.000 en 50.000. In 2018–2020 scheelt dat niets.
- *Dubbel glijden, klok 0:* 10.000 gaat van −46 naar −253 en van 2.298 naar 1.369 dollar, 50.000 van 2.134 naar 545 en van 19.479 naar 12.434.
- *De prijs:* gaat alles mis, dan kost 50.000 ongeveer 1.464 dollar in plaats van 645 (drie keer inschrijven plus twee jaar VPS).
- *Beperking:* dit is een meting, geen keuze met een blinde controle, en de tactiek heeft nog nooit bij een echte broker gehandeld. Het verandert niets aan het kantoor of de robot; hoe groot Cas begint is zijn keuze.

### Uitkomst D: zonder rente per nacht verdient Funded houden een kwart meer (2023–2026)

Klok 0 en 30, zelfde starts, `renteg=0 renteb=0`. Funded is de opbrengst voor Cas in dollars op 10.000, een jaar vanaf een verse rekening, met groeiplan:

| Jaar | Challenge halen nu | Zonder rente | Funded nu | Zonder rente | Verschil funded |
|---|---|---|---|---|---|
| 2018–2022 | 53,3% | 54,9% | 814 | 875 | +7% |
| 2023 | 84% | 88% | 2.108 | 2.532 | +20% |
| 2024 | 86% | 89% | 825 | 1.219 | +48% |
| 2025 | 100% | 100% | 2.318 | 2.863 | +24% |
| 2026 (zwakste, 11 maanden) | 84% | 84% | 534 | 607 | +14% |
| 2023–2026 | 88,7% | 90,3% | 1.446 | 1.805 | +25% |

- Hier is geen geluk of afstelling voor nodig: het zijn dezelfde regels met minder kosten.
- Twee klokken in plaats van vier, daarom wijken de cijfers van nu iets af van 86/91/98/79.
- **Of het bestaat is niet zeker.** Op de pagina's van FTMO zelf staat niets (gezocht op 30 december 2026). [FundedTrading](https://fundedtrading.com/best-swap-free-prop-firms) schrijft "op verzoek via support, prijs niet gepubliceerd"; [PropFundHub](https://propfundhub.com/swap-free-prop-firms) vond op 19 december niets en raadt aan het schriftelijk te vragen; [PropTradingStat](https://proptradingstat.com/ftmo-rules-payouts) zegt dat het er niet is. Dus: een berichtje aan FTMO is het waard, maar reken er niet op. Vraag ook naar de prijs, een hogere spread of een vaste vergoeding per nacht, want die kunnen het voordeel opeten.

## Ronde 159: veel meer data (Claude, 31 december 2026)

**Vraag van Cas:** "Verzin nog betere dingen voor in het kantoor en zoek nog veel meer data." Dit is het deel over data. Aan de tactieken verandert niets zonder een ja van Cas.

### Plan (vastgelegd vóór elke uitkomst)

**A. Bitcoin per uur van augustus 2011 tot en met december 2015 (Bitstamp, openbare API): jaren die nog nooit bekeken zijn.** Alle bitcointactieken zijn gemaakt op 2016 en later; alleen de sweep is één keer op 2015 bekeken (ronde 150 D). Dit is een blinde proef, geen keuze: er wordt niets op afgesteld.
- *A1 bitcointrend van Challenge halen en Funded houden* (96 uur, 3 eenheden, stop 3 keer de uurbeweging, daarna het laagste punt van 24 uur), en *A2 de sweep met break-even van het privéaccount* (4 uur, trend van 50 dagen).
- Twee keer kosten: die van nu, en die van toen (zes keer de spread, vijf keer het glijden).
- *Oordeel vooraf:* boven nul met de kosten van nu, en in minstens drie van de vier jaren 2012–2015 winst = de tactiek krijgt meer vertrouwen. Zo niet, dan komt dat als waarschuwing bij de tactiek te staan.
- *Beperking:* bitcoin was toen klein, dun verhandeld en soms gemanipuleerd.

**B. Handelaren met geleend geld op Bitfinex (openbare API), nieuw voor ons:** de rente die ze voor dollars betalen (sinds juli 2016) en hun koop- en verkoopposities (sinds november 2016). Als weging van de sweep, precies zoals ronde 151 (1,5 / 1 / 0,5 keer de inzet).
- *L1 leenrente:* gemiddelde van 7 dagen onder de middelste waarde van 90 dagen = gunstig voor koop, erboven gunstig voor verkoop.
- *L2 menigte:* kopers als deel van alles onder het gemiddelde van 90 dagen = gunstig voor koop, erboven voor verkoop.
- *L3 schuld:* alle posities samen onder het gemiddelde van 90 dagen = gunstig voor allebei.
- *Buren:* 45 en 180 dagen, alleen om te zien. *Kiezen* op 2017–2018 en 2019–2021, *één controle* op 2022–2026, eisen van ronde 151.

**C. Echte goudspread per uur bij een andere MT5-broker** (openbare meting van 70.546 kaarsen, augustus 2025 tot en met juli 2026, CC-BY 4.0) naast de spread in onze eigen test. Alleen vergelijken.

### Uitkomst A: allebei de tactieken verdienen ook op jaren die nooit bekeken zijn

Som van de trades in R (1 R = de inzet van één trade), met de kosten van nu. `prive/blind12.py`, uren van drie beurzen. Bitstamp telt voor het oordeel, de andere twee zijn een extra controle.

| Jaar | Trend, Bitstamp | Trend, Bitfinex | Sweep, Bitstamp | Sweep, Bitfinex |
|---|---|---|---|---|
| 2011 (5 maanden) | −29 | | +16 | |
| 2012 | −18 | | +75 | |
| 2013 | +293 | +89 | +288 | +247 |
| 2014 | +35 | +30 | +86 | +92 |
| 2015 | +58 | +58 | +216 | +40 |

| Bitstamp, met de kosten van toen | 2011 | 2012 | 2013 | 2014 | 2015 |
|---|---|---|---|---|---|
| Trend | −27 | −12 | +189 | +18 | −4 |
| Sweep | +15 | +55 | +278 | +77 | +203 |

- **Oordeel volgens het plan: allebei gehaald.** De trend staat boven nul en wint in drie van de vier jaren (gemiddeld +0,57R per trade, t 2,0; zonder de vijf beste +0,13R). De sweep wint in alle vier (gemiddeld +1,44R). Ze krijgen dus meer vertrouwen; aan de regels en de inzet verandert niets.
- *Niet te mooi lezen:* (1) Het meeste komt uit 2013, toen bitcoin ruim vijftig keer zo duur werd. (2) De t-waarde van de sweep is geflatteerd, want zes varianten handelen hetzelfde idee. Per idee is hij −0,1 / 3,5 / 1,8 / 3,0 voor 2012 tot en met 2015. (3) In 2015 hangt de sweep sterk af van de beurs: +216 op Bitstamp, +40 op Bitfinex, +131 op Coinbase (vanaf juli) en −10 op Poloniex en Gemini in ronde 150 D. (4) De markt was klein en dun; de spread van toen is een aanname, geen meting.
- *Controle van de koersen:* 11.696 uren zitten ook in onze eigen reeks, het slot verschilt daar meestal 0,27%.

### Uitkomst C: onze test rekent voor goud niet te weinig spread

Open meting op een Standard-rekening van Exness ([Tech Kick, 2026](https://doi.org/10.5281/zenodo.21973215), CC-BY 4.0): de goudspread is in elk uur meestal 16 cent en 1 op de 10 keer 28 cent of meer. In het eerste uur na de dagelijkse pauze is dat 24 en 36 cent. Onze test rekent 53 cent en bij FTMO is eerder 50 tot 65 cent gemeten (ronde 156 C). Dus: de test is hier niet te mooi, en een broker met een kleinere spread houdt iets meer over. De sprong over het weekend is meestal 7,60 dollar. Sinds V27.58 meet het kantoor de spread bij de broker van Cas zelf.

### Uitkomst B: handelaren met geleend geld helpen de sweep niet genoeg

Openbare data: 88.702 uren met posities (november 2016 tot en met december 2026, geen gat langer dan een dag) en de leenrente per dag. `prive/geleend.py`, zelfde meetlat en eisen als ronde 151. Sharpe van de sweep zonder → met weging, op de jaren waarop gekozen wordt.

| Signaal (90 dagen) | 2017–2018 | 2019–2021 | Beter dan toeval (eis 95%) | Rekening per maand bij 30% val | Oordeel |
|---|---|---|---|---|---|
| L1 leenrente laag = koop | 2,70 → 2,64 | 1,62 → 1,71 | 82% | 6,4 → 6,3% | afgewezen |
| L2 weinig kopers = koop | 2,70 → 2,71 | 1,62 → 1,66 | 94,6% | 6,4 → 6,6% | afgewezen, net niet |
| L3 weinig schuld | 2,70 → 2,81 | 1,62 → 1,47 | 51% | 6,4 → 6,0% | afgewezen |

- **Geen van de drie haalt de eisen, dus de controle op 2022–2026 is niet geopend.** L2 zit er vlak onder, maar de winst zou ook dan klein zijn (0,2% per maand). De eis achteraf verlagen of een buur kiezen mag niet.
- *Buren van L2, alleen om te zien:* 45 dagen 1,99 → 2,10 (98%, rekening 7,0%), 180 dagen 1,99 → 2,02 (97%, rekening 6,3%, tweede helft slechter). Dat wisselt te veel om op te bouwen.

**Samen, ronde 159:** aan de tactieken verandert niets. De bitcointrend en de sweep krijgen meer vertrouwen (A), de goudspread in de test is niet te mooi (C), en geleend geld op Bitfinex voegt te weinig toe (B).
