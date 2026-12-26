# Onderzoek vanaf ronde 144

Vervolg op `onderzoek-vanaf-137.md`.

## Ronde 144: een tactiek voor een eigen account (Claude, 26 december 2026)

**Vraag van Cas.** "Ik wil later op een eigen privé account traden en dat heeft geen regels. Ik wil daar ook een goede tactiek op. Ik wil maximaal liefst 10% verliezen in totaal, maar de trades kunnen wel meer risico hebben. Liefst 5% per maand winst. Geheel forex trading kijken, niet alleen goud ook de valuta's."
Alleen onderzoek: er wordt niets gebouwd en niets verandert aan kantoor of robot. Voor eigen geld bij een andere broker is er nog geen ja.

**Wat hier anders is dan bij FTMO.** Geen winstdoel, geen daggrens, geen uitbetaling elke 14 dagen (winst blijft staan en groeit mee), geen verplicht dicht rond nieuws of in het weekend, en de broker mag je zelf kiezen (rente per nacht, spread). De grens van 0,90% per trade geldt hier niet; de grens van 10% verlies in totaal wel.

**Vooraf: wat kan er theoretisch?** Wie nooit meer dan een deel d onder zijn hoogste stand mag komen, groeit op lange termijn hoogstens met d × S² / 2 per jaar (Grossman en Zhou 1993, Cvitanić en Karatzas 1995), met S = de Sharpe. Bij d = 10%: S 1 geeft 0,4% per maand, S 1,5 geeft 0,9%, S 2 geeft 1,7%. Voor 5% per maand is S 3,4 nodig. Telt de 10% alleen vanaf de **inleg** en mag gemaakte winst weer verloren gaan, dan is die grens er niet, maar dan zijn de terugvallen veel dieper.

**Plan, vastgelegd vóór elke uitkomst**

*A. De bestaande drie onderdelen (goudtrend, Azië, bitcointrend) als eigen account.* De echte robotcode in de proefbank, zonder FTMO-regels, winst blijft staan. De inzet hangt af van de buffer boven de vloer: inzet = K × gewicht van 1.3 Plus × buffer / 10%. Dichter bij de vloer dus altijd kleiner, nooit groter na verlies.
- *Vloer T:* 90% van het hoogste gesloten saldo. *Vloer I:* 90% van de inleg. Hoogstens 3 keer de gewichten van 1.3 Plus (ongeveer 3% per trade).
- *K:* 0,5 / 0,75 / 1 / 1,5 / 2 / 3. Ook met en zonder dicht in het weekend en rond nieuws.
- *Metingen:* één doorlopend pad 2018–2022 en één 2023 – november 2026, vier klokken, kosten van FTMO, lots van nu op 10.000 dollar. Per maand meetkundig, diepste val vanaf de hoogste stand, diepste stand onder de inleg.
- *Kiezen op 2018–2022:* de hoogste opbrengst waarbij in alle vier klokken de val vanaf het hoogste gesloten saldo hoogstens 10% is. *Controle op 2023–2026:* dezelfde grens. Daarna dubbel glijden, en starts per maand met een jaar en drie jaar de tijd.

*B. Valuta's.* Veel is al afgevallen (rondes 99, 100, 101, 107, 112, 118, 120 en 122), maar altijd met de kosten en de nachtrente van FTMO. Op een eigen account mag de broker anders zijn. Daarom:
- *B1:* de oude valutaregels opnieuw met drie soorten nachtrente: FTMO, een goedkope broker (0,5% opslag per jaar per kant) en futures (geen opslag, alleen het echte renteverschil): dagtrend over 28 paren, kracht, renteverschil, dollar-rente.
- *B2:* waarde (de munt die 5 jaar het meest gezakt is kopen, de duurste verkopen; Asness, Moskowitz en Pedersen 2013). *Buren:* 3 en 4 jaar, twee tegen twee.
- *B3:* korte terugval: de munten die 1, 5 of 21 dagen het meest stegen verkopen, de zwakste kopen.
- *B4:* nachtelijke terugval op rustige paren, 5-minutenkoersen, tussen het slot van New York en de opening van Londen: koers verder dan z keer de spreiding van het gemiddelde, terug naar het gemiddelde. Spread 's nachts drie keer die van overdag.
- *B5:* alle valutaregels samen, zonder te kiezen, met evenveel risico.
- *Eis:* Sharpe na kosten (dubbele spread) minstens 0,5 in 2007–2014 én 2015–2022, en minstens de helft van de buren positief in beide helften. Alleen dan één blik op 2023–2026 en daarna naast A op de rekening.

*C. Wat kost 5% per maand?* Voor A en I aflezen hoe diep de val wordt bij de K die 5% per maand haalt, als die er is.

**Uitkomst A op het doorlopende pad vanaf 1 januari 2018** (geen lots, kosten van FTMO, vier klokken; per maand, diepste val vanaf het hoogste saldo, laagste onder de inleg)

| Vloer | K 0,25 | 0,5 | 0,75 | 1 | 1,5 | 2 | 3 |
|---|---|---|---|---|---|---|---|
| T (hoogste saldo) | **+0,25%** | +0,20% | +0,09% | −0,14% | −0,13% | −0,12% | −0,13% |
| I (inleg) | −0,03% (val −69%) | −0,16% (−84%) | −0,18% (−67%) | −0,18% | −0,18% | −0,18% | −0,18% |

- De vloer werkt: T komt nooit verder dan 10,0% onder het hoogste saldo, I nooit verder dan 10,0% onder de inleg.
- **Maar meer inzet is op deze jaren slechter.** 2018 was een verliesjaar. Wie dan groot handelt, is zijn buffer meteen kwijt en kan daarna bijna niets meer inzetten. Dat is de prijs van een harde grens van 10%.
- *Al gezien vóór dit punt:* één proefpad op 2023–2026 (klok 0): T met K 1 maal 1,64 (+1,1% per maand), I met K 1 maal 23 (+6,9% per maand), maar met een val van 76% onderweg.

**Uitkomst B: valuta's, geen enkele regel haalt de eis, ook niet zonder opslag op de rente** (Sharpe na dubbele spread, 2007–2014 / 2015–2022; eis 0,5 / 0,5)

| Regel | FTMO-rente | Goedkope broker | Futures, geen opslag | Zonder spread en opslag, alle jaren |
|---|---|---|---|---|
| Dagtrend, 28 paren | −0,03 / −0,75 | +0,05 / −0,63 | +0,12 / −0,52 | +0,01 |
| Kracht, 12 maanden | −0,16 / −0,44 | −0,02 / −0,27 | +0,09 / −0,13 | 0,00 |
| Renteverschil | −0,31 / −0,37 | −0,21 / −0,22 | −0,12 / −0,10 | −0,10 |
| Dollar-rente | −0,65 / −0,13 | −0,57 / −0,04 | −0,50 / +0,04 | −0,22 |
| Waarde, 5 jaar | −0,13 / −0,26 | +0,05 / −0,09 | +0,19 / +0,04 | +0,12 |
| Terugval, 5 dagen | −0,59 / −0,51 | −0,45 / −0,36 | −0,32 / −0,22 | −0,05 |
| Nacht, terug naar het gemiddelde (74.741 trades) | −20,9 / −26,1 | idem | idem | +0,68 |
| Alles samen, zonder de nacht | −0,41 / −1,04 | −0,38 / −0,66 | −0,36 / −0,35 | |

Van de 20 buren haalt er ook geen een 0,5 in beide helften; het dichtst bij komen, zonder opslag, renteverschil over veertien munten (+0,15 / +0,28) en waarde twee tegen twee (+0,43 / +0,14). Bij de nacht is de winst vóór kosten 0,25 bp per trade, tegen 1,4 bp gewone spread en 4,2 bp 's nachts. **Valuta's vallen dus af, en het ligt niet aan de kosten: ook zonder kosten is er bijna geen voordeel.** Geen blik op 2023–2026.

**Vervolg A2, vastgelegd vóór de uitkomst.** Eén pad vanaf 2018 zegt te weinig, want de startdag bepaalt daar alles. Daarom zes starts per jaar, een jaar lang, vier klokken (120 starts op 2018–2022), nog steeds zonder lots.
- *Gewichten:* W (1.3 Plus: 0,875 / 1,0 / 0,625), H (half Azië: 0,875 / 0,5 / 0,75) en Z (zonder Azië: 0,875 / 0 / 0,90). Niet blind: uit ronde 139 weet ik dat zonder Azië op 2018–2022 beter is en op 2023–2026 gelijk, met een zwakker 2026.
- *K:* 0,25 / 0,5 / 1 / 2 met vloer T, en 0,5 / 1 met vloer I.
- *Kiezen op 2018–2022:* de versie met vloer T met het hoogste gemiddelde na een jaar, als hij ook niet slechter is dan zijn twee buren in K samen. Vloer I is een aparte, veel wildere keuze en wordt alleen getoond.
- *Controle op 2023–2026* van de gekozen versie, W met dezelfde K en vloer I. Eis: nergens meer dan 10% onder het hoogste saldo (dubbel glijden: hoogstens 11%), en gemiddeld winst in elk jaar.
- *Daarna:* de kosten van de eigen broker (spread uit de MT5-export), hele lots op 1.000, 2.500, 5.000 en 10.000 dollar, en de hefboom van een Europese broker (goud 1:20, bitcoin 1:2).

**Uitkomst A2 op 2018–2022** (120 starts, een jaar, geen lots; gemiddeld na een jaar, middelste, % van de starts met winst, diepste val vanaf het hoogste saldo)

| Versie | K 0,25 | K 0,5 | K 1 | K 2 |
|---|---|---|---|---|
| W, vloer T | +3,4% | +5,5% | +5,1% | +4,1% |
| H (half Azië), vloer T | +5,7% | +9,4% | +12,5% | +5,9% |
| **Z (zonder Azië), vloer T** | +6,5% | +11,9% | **+17,8%** (middelste −0,8%, 45% winst, val 10,0%) | +15,5% |

| Vloer I (inleg) | K 0,5 | K 1 |
|---|---|---|
| W | +16,1% (middelste −4,4%, val 54%) | +34,9% (−9,3%, 71%) |
| H | +34,9% (−1,6%, 47%) | +74,7% (−7,2%, 64%) |
| Z | +44,3% (−1,3%, 45%) | +102,4% (−6,1%, 55%; 31% van de starts verdubbelt, 38% wint) |

Gekozen volgens de regel: **Z met vloer T en K 1** (hoogste, en niet lager dan het gemiddelde van K 0,5 en K 2). Per startjaar: 2018 +24,5%, 2019 +57,6%, 2020 +20,9%, 2021 −7,6%, 2022 −6,5%.

**Controle op 2023–2026** (96 starts; 2026 is negen maanden)

| Versie | Gemiddeld | Winst | Diepste val vanaf hoogste saldo | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| **Z, vloer T, K 1** | +36,3% | 84% | −9,9% | +60,7% | +38,6% | +45,0% | +1,0% |
| idem, dubbel glijden | +34,1% | 82% | −9,9% | +54,0% | +35,9% | +46,0% | +0,6% |
| W, vloer T, K 1 | +25,1% | 82% | −10,6% | +34,1% | +29,1% | +35,5% | +1,9% |
| Z, vloer I, K 1 | +145% (middelste +72%) | 69% | −68,8% | +244% | +175% | +171% | −7,3% |

**Eis gehaald** (val hoogstens 10%, dubbel glijden hoogstens 11%, elk startjaar gemiddeld winst). Kanttekeningen: 2026 is bijna nul; vanaf de hoogste stand mét open winst is de val 15%; en de goudtrend en het bitcoindeel zijn in eerdere rondes mede op 2023–2026 gekozen, dus dit is geen schone, nooit geziene periode.

**Uitkomst: zoals het echt is** (Z, vloer T, K 1; hele lots bij de prijs van nu, FTMO-kosten; gemiddeld na een jaar, diepste val vanaf het hoogste saldo)

| Rekening | 2018–2022 | 2023–2026 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| zonder lots | +17,8%, −10,0% | +36,3%, −9,9% | +60,7% | +38,6% | +45,0% | +1,0% |
| 1.000 dollar | +11,6%, −7,0% | +8,0%, −8,3% | +17,5% | +4,3% | +1,9% | +8,2% |
| 2.500 dollar | +21,7%, −8,2% | +16,9%, −9,3% | +61,0% | +13,0% | −1,8% | −4,5% |
| 5.000 dollar | +17,1%, −9,1% | +16,5%, −9,7% | +53,5% | +14,4% | +3,1% | −5,0% |
| **10.000 dollar** | +18,2%, −9,5% | +29,3%, −9,8% | +50,9% | +28,0% | +40,4% | −2,0% |
| 10.000, hefboom 1:20 goud en 1:2 bitcoin | +18,2%, −9,5% | +29,2%, −9,8% | +51,4% | +27,8% | +39,7% | −2,0% |
| zonder lots, dicht in weekend en rond nieuws | +17,8%, −9,9% | +29,5%, −9,9% | +58,9% | +35,4% | +26,4% | −2,7% |

Drie jaar achter elkaar, 10.000 dollar met hele lots: starts in 2018–2019 gemiddeld +86% (1,7% per maand, slechtste +7%), starts in 2023 +173% (2,8% per maand, slechtste +33%). Onder 10.000 dollar slaat hij te veel trades over, want het kleinste lot is dan te groot. De hefboom van een Europese broker is genoeg.

**Vervolg A3, vastgelegd vóór de uitkomst**
- *S, begonnen op een slecht moment:* starts op 1 januari en 2 juli van 2021 en 2022, doorgerekend tot 1 december 2026 (met het hoogste saldo van vóór 2023 als vloer), zonder lots en met lots op 10.000 dollar, vier klokken. Alleen ter informatie.
- *M, een tussenvorm:* vloer = het hoogste van 90% van de inleg en p maal het hoogste saldo, p 0,70 / 0,80 / 0,85, K 0,5 / 1. Nooit meer dan 10% van de inleg kwijt, maar van de winst mag meer terug. Kiezen op 2018–2022: hoogste gemiddelde *samengestelde* groei (gemiddelde van de logaritme van de eindstand). Eén controle op 2023–2026: nooit meer dan 10% onder de inleg (dubbel glijden 11%) en meer samengestelde groei dan Z met vloer T. Lukt het in één van beide periodes niet, dan blijft Z met vloer T het advies.
- *Kosten eigen broker* (spread uit de MT5-export: goud 0,3 bp, bitcoin 2 bp; dat is het laagste per kaars, dus te gunstig): alleen ter informatie, net als vloer I met hele lots op 10.000 dollar.

**Uitkomst A3, de tussenvorm M op 2018–2022** (120 starts, een jaar, geen lots; samengesteld / gewoon gemiddelde, middelste, winst, diepste val vanaf het hoogste saldo; onder de inleg overal hoogstens 9,9%)

| Versie | Samengesteld | Gemiddeld | Middelste | Winst | Val |
|---|---|---|---|---|---|
| Vloer T, K 1 | +14,2% | +17,8% | −0,8% | 45% | 10,0% |
| p 0,85, K 0,5 / 1 | +14,8 / +20,2% | +18,3 / +27,4% | 0,0 / −4,0% | 47 / 44% | 13,3 / 14,9% |
| p 0,80, K 0,5 / 1 | +18,6 / +25,9% | +24,0 / +37,4% | −0,2 / −5,1% | 46 / 44% | 17,5 / 19,9% |
| p 0,70, K 0,5 / **1** | +23,9 / **+34,4%** | +32,8 / **+54,9%** | −0,2 / −5,1% | 46 / 42% | 26,2 / 29,7% |
| Vloer I, K 1 | +48,1% | +102,4% | −6,1% | 38% | 55,2% |

Gekozen volgens de regel: **p 0,70 met K 1**.

**Controle van M op 2023–2026: gehaald**

| Versie | Samengesteld | Gemiddeld | Middelste | Winst | Onder de inleg | Val vanaf hoogste saldo |
|---|---|---|---|---|---|---|
| Vloer T, K 1 | +33,0% | +36,3% | +37,7% | 84% | 9,9% | 9,9% |
| **M** | **+79,4%** | +107,8% | +83,2% | 74% | 9,9% | 29,6% |
| M, dubbel glijden | +69,1% | +92,9% | +76,6% | 74% | 9,9% | 29,6% |
| Vloer I, K 1 | +91,0% | +145,4% | +71,5% | 69% | 9,9% | 68,8% |

**Met hele lots op 10.000 dollar, bij de prijs van nu** (gemiddeld na een jaar per startjaar; 2026 is negen maanden)

| Jaar | Rustig (vloer T) | Tussenvorm (M) | Wild (vloer I) |
|---|---|---|---|
| 2018 | +26,9% | +75,1% | +83,1% |
| 2019 | +56,8% | +185,1% | +365,9% |
| 2020 | +20,5% | +41,0% | +81,8% |
| 2021 | −7,0% | −8,9% | −8,9% |
| 2022 | −6,0% | −6,5% | −6,5% |
| 2023 | +50,9% | +173,9% | +210,7% |
| 2024 | +28,0% | +96,4% | +166,5% |
| 2025 | +40,4% | +119,7% | +152,1% |
| 2026 | −2,0% | −5,0% | −8,1% |
| Gemiddeld per maand, 2018–2022 / 2023–2026 | 1,4 / 2,2% | 3,8 / 5,8% | 6,1 / 7,2% |
| Starts met winst, 2018–2022 / 2023–2026 | 45 / 78% | 43 / 68% | 38 / 62% |
| Middelste start, 2018–2022 / 2023–2026 | −1,3 / +30,5% | −4,6 / +67,1% | −6,1 / +59,4% |
| Diepste val vanaf hoogste saldo | 9,8% | 29,5% | 67,6% |
| Laagste onder de inleg | 9,7% | 9,7% | 9,7% |
| Slechtste dag | 3,7% | 11,3% | 13,0% |

- M op 5.000 dollar: +56% / +82%, op 2.500 dollar +62% / +65% (2023–2026 middelste −5%, 43% winst). Vanaf ongeveer 5.000 dollar werkt het. Met hefboom 1:20 op goud en 1:2 op bitcoin: +60% / +89%, dus dat past.
- Vloer T met de spread uit de MT5-export: +30,8% tegen +29,3% (2023–2026). De broker maakt weinig uit.

**S, begonnen in 2021 of 2022.** Eind 2022 stond iedereen op −2 tot −9%. Met hele lots op 10.000 dollar kwamen alle 16 starts daarna terug: vloer T tot 1,8 à 2,9 keer de inleg in december 2026, M tot 2,8 à 11 keer. Dat is wel steeds dezelfde goede periode (de bitcoinstijging van januari 2023), dus het telt als één geval. Zonder lots, zoals op een grote rekening, stond vloer T daarna een tot drie jaar bijna stil: de buffer was op 0,01% na weg. Met hele lots stopt hij vanzelf als er nog ongeveer 0,7% buffer over is.

**C. Wat kost 5% per maand?** Gemiddeld 5% per maand kan alleen als je van de *winst* 30% (M, alleen in 2023–2026) tot ruim 65% (vloer I) laat teruglopen. De inleg blijft daarbij op 90% of meer. Met hoogstens 10% verlies vanaf het hoogste saldo is 1,4 tot 2,2% per maand de uitkomst. Een vaste 5% elke maand bestaat niet: 2021, 2022 en 2026 geven bij elke versie verlies.

**Beperkingen.** (1) De goudtrend en het bitcoindeel zijn in eerdere rondes mede op 2023–2026 gekozen, en dat Azië eruit mocht wist ik uit ronde 139. (2) Een grote winst per jaar komt van een paar lange stijgingen van goud en bitcoin; blijven die weg, dan is het een verliesjaar. (3) De grens van 10% hangt aan stops die op tijd worden uitgevoerd; bij een groot gat in de koers kan het meer zijn. (4) Rente per nacht en kosten zijn die van FTMO; een andere broker kan anders rekenen. (5) Belasting en opnames zitten er niet in.

**Vaste tests na de wijzigingen in de proefbank:** 55 goed en 0 fout (`alles`), 4 goed en 0 fout (`oud`). Zonder de nieuwe opties is de uitkomst gelijk aan die van ronde 143.

**Niets gebouwd.** De robot blijft op slot voor eigen geld; een eigen account vraagt een apart ja van Cas en eerst een demo.

**Narekenen:** `losse-robot/proef.cjs <map> candles`, daarna `sim starten … funded=5001 firma=FTMO modus=2 eigen=1 gewf=0.875/0/0.9 vloer=1` (rustig), `vloer=3 terug=0.7` (tussenvorm) of `vloer=2` (wild), met `starts=6 dagen=365`; `top=` geeft het hoogste saldo van vóór de start mee. Valuta's: `breed/forex.py`.

## Ronde 145: de tussenvorm verbeteren en bouwen

Cas op 26 december 2026: "Ja isgoed en verbeter het nog meer". Dat is een ja op de tussenvorm (M) als derde tactiek in de losse robot, voorlopig alleen voor een demo. Een robot op eigen geld heeft nog steeds geen ja.

**Idee.** M gebruikt nog grenzen die voor FTMO bedacht zijn: open risico samen hoogstens 4,5%, hoogstens 2% per idee, halve inzet als de tactiek uit vorm is. Op een eigen account hoeft dat niet. De vloer (90% van de inleg, 70% van het hoogste saldo) blijft zoals hij is, want dat is wat Cas koos.

**Versies, vastgelegd vóór de uitkomst** (elk één verandering aan M; alles × de inzetfactor van M)

| Groep | Nu | Proeven |
|---|---|---|
| A. plafond op het open risico | 4,5% | 7% / 10% / geen |
| B. grens per idee | 2% | 3% / 4% |
| C. inzet als de tactiek uit vorm is | halve | hele / geen |
| D. verdeling goud / bitcoin | 0,875 / 0,90 | 0,90 / 0,45 en 0,45 / 0,90 |
| E. K en hoogste factor | K 1, hoogstens 3 | K 0,75 / 1,5 en hoogstens 2 / 5 |
| F. stop van de trend | laagste punt van 24 uur | 48 uur |

*Kiezen op 2018–2022* (120 starts, een jaar, vier klokken, zonder lots): een versie telt als beter als de samengestelde groei hoger is dan die van M, over alle starts én apart in 2018–2019 en in 2020–2022. Van elke groep gaat de beste door. Zijn er meer, dan ook de combinatie; die wint alleen als hij beter is dan de beste losse.
*Eén controle op 2023–2026* van de winnaar: samengestelde groei hoger dan M, nooit meer dan 10% onder de inleg (dubbel glijden 11%), en hoogstens 33% onder het hoogste saldo. Daarna met hele lots op 10.000 dollar: ook daar beter dan M in beide periodes. Haalt hij dat niet, dan wordt M zelf gebouwd.
*Alleen ter informatie:* een broker met lagere rente per nacht, en elke maand storten.

**Uitkomst op 2018–2022** (120 starts, een jaar, zonder lots; samengestelde groei over alles / 2018–2019 / 2020–2022)

| Versie | Alles | 2018–2019 | 2020–2022 | Beter in allebei |
|---|---|---|---|---|
| **M, ongewijzigd** | +34,4% | +99,8% | +3,2% | |
| A. plafond 7% | +38,5% | +121,8% | +1,2% | nee |
| A. plafond 10% | +43,3% | +124,9% | +6,1% | ja |
| **A. geen plafond** | **+48,0%** | +138,6% | +7,7% | ja, beste van A |
| B. 3% per idee | +42,7% | +119,0% | +7,2% | ja |
| B. 4% per idee | +46,7% | +137,3% | +6,5% | ja, beste van B |
| C. uit vorm: hele inzet / geen inzet | +30,7 / +21,2% | +91,8 / +55,5% | +1,3 / +2,6% | nee |
| D. meer goud / meer bitcoin | +34,4 / +38,6% | +104,5 / +115,0% | +1,6 / +3,4% | nee / ja |
| E. K 0,75 / 1,5 | +30,6 / +31,8% | +86,5 / +89,9% | +3,0 / +3,4% | nee |
| E. hoogstens 2 / 5 keer | +32,4 / +34,4% | +90,8 / +99,8% | +3,8 / +3,2% | nee (5 is gelijk aan M: met deze vloer komt de factor nooit boven 3) |
| F. stop op 48 uur | +40,1% | +109,3% | +7,2% | ja |
| Combinatie van A, B, D en F | +44,5% | +141,0% | +2,7% | minder dan de beste losse |

Winnaar volgens de regel: **geen plafond**.

**De ene controle op 2023–2026: niet gehaald.**

| Versie | Samengesteld | Middelste | Winst | Onder de inleg | Val vanaf hoogste saldo |
|---|---|---|---|---|---|
| **M** | **+79,4%** | +83,2% | 74% | 9,9% | 29,6% |
| Geen plafond | +63,3% | +67,7% | 77% | 9,8% | 29,6% |
| M, dubbel glijden | +69,1% | +76,6% | 74% | 9,9% | 29,6% |
| Geen plafond, dubbel glijden | +56,6% | +57,8% | 76% | 9,9% | 29,6% |

In 2023, 2024 en 2025 is geen plafond slechter, alleen in 2026 iets beter (−2,9 tegen −3,3%). Dus wordt **M zelf** gebouwd. De andere versies zijn niet op 2023–2026 bekeken en krijgen ook geen tweede kans: dat zou kiezen op de controlejaren zijn.

**Correctie: de starts van 2022 liepen geen heel jaar.** De oude koersen stoppen op 31 december 2022. Een start van oktober 2022 liep dus maar tot het eind van dat jaar, en een challenge die dan nog liep telde als niet gehaald. Voor het *kiezen* is dat goed (zo blijven 2018–2022 en 2023–2026 gescheiden), maar als cijfer voor Cas klopt het niet. Opnieuw gerekend met de koersen van 2023 erachter (naad gecontroleerd: bitcoin sluit op 16.548,30 en opent op 16.548,28; de reeksen van 2021 zijn op de samengevoegde koersen gelijk aan die van eerst):

| Starts van 2022, 10.000 dollar met hele lots | Gemeld | Heel jaar |
|---|---|---|
| Eigen account, tussenvorm, na een jaar | −6,5% | **−4,3%** |
| Eigen account, rustig, na een jaar | −6,0% | **−3,0%** |
| Challenge halen, binnen een half jaar, hoogstens drie | 1% | **26%** (124 starts) |
| 1.3 Plus met rem, binnen een half jaar, hoogstens drie | 0% | **1%** (124 starts) |
| Hele plan in geld na een jaar (ronde 142, H3) | −418 dollar | **−391 dollar** |

De winst van Challenge halen op 1.3 Plus wordt er in 2022 dus groter van. Samen over 2018–2022 wordt het ongeveer 54% in plaats van 49% (gemiddelde van vijf jaren). Andere cijfers over 2022 in rondes 122 tot en met 144 hebben dezelfde beperking en zijn niet opnieuw gerekend. De jaren 2018–2021 en 2023–2026 veranderen niet.

**Gebouwd: TVW-Plus 1.40 met `EigenRekening`.** De tussenvorm zoals in ronde 144, in de robot zelf: `PRIVE` (gewichten), `Vloer()` en `Basis()` (inzetfactor). De proefbank gebruikt nu die code en niet meer een eigen nabootsing.
- *Sloten:* alleen een demo, niet van FTMO, alleen het ingevulde nummer, alleen hedging, en niet samen met een van de andere nummers. Echt geld blijft dicht: daar is geen ja voor.
- *Inleg en hoogste saldo* rekent hij elke keer uit de handelsgeschiedenis uit, dus een herstart verandert niets. Storten telt bij allebei. Opnemen verkleint ze in verhouding, zodat de inzetfactor gelijk blijft. Na de verliesgrens opent hij niets meer tot er geld bij komt.
- *Naast ronde 144* (216 starts met hele lots): 34 van de 36 reeksen precies gelijk. In de andere twee (klok 0, 2018 en 2019) nam de robot een keer 0,24 lot in plaats van 0,25. De robot kent elk saldo na elke trade, de nabootsing van ronde 144 keek alleen op het moment dat er iets geopend werd en miste zo een hoogste saldo van 56 dollar. De robot is hier de juiste.

**Ter informatie: de rente per nacht telt zwaarder dan elke verandering aan de regels.** Dezelfde robot, 10.000 dollar met hele lots, gemiddeld na een jaar (2022 met een heel jaar, 2026 is negen maanden). Gewone rente = die van FTMO in deze tests: long goud 1,7 bp en long bitcoin 8,3 bp per nacht, bij de prijs van nu 62 dollar per lot goud en 39 dollar per lot bitcoin.

| Startjaar | Rente van FTMO | Halve rente | Geen rente |
|---|---|---|---|
| 2018 | +75,1% | +101,6% | +128,7% |
| 2019 | +185,7% | +235,1% | +296,0% |
| 2020 | +41,0% | +58,9% | +75,7% |
| 2021 | −8,9% | −8,8% | −8,7% |
| 2022 | −4,3% | +4,3% | +8,4% |
| 2023 | +173,9% | +231,4% | +289,2% |
| 2024 | +96,4% | +132,5% | +176,7% |
| 2025 | +119,7% | +157,3% | +207,5% |
| 2026 | −5,0% | −4,7% | −4,0% |
| Gemiddeld per maand, 2018–2022 / 2023–2026 | 3,9 / 5,8% | 4,9 / 7,2% | 6,0 / 8,5% |
| Starts met winst | 46 / 68% | 49 / 72% | 51 / 77% |

Onder de inleg overal hoogstens 9,7%, onder het hoogste saldo hoogstens 29,5%. Een rekening zonder rente rekent vaak andere kosten; die zitten hier niet in. Bij het kiezen van een broker is de rente per nacht op goud en bitcoin dus het eerste om naar te kijken.

**Ter informatie: elke maand 500 dollar storten** (start 10.000, elf of twaalf keer, 2026 minder): eind min alles wat erin ging, gemiddeld per startjaar: 2018 +11.252, 2019 +24.315, 2020 +4.645, 2021 −1.327, 2022 +305, 2023 +27.411, 2024 +15.317, 2025 +16.605, 2026 −656 dollar.

**Beperkingen.** Zie ronde 144; die gelden ook hier. De robot is niet getest bij een echte broker of op een VPS.

## Ronde 146: past de tactiek Eigen account bij de hefboom van een echte broker?

**Vraag van Cas:** "Ga door met verbeteren van de tactieken". **Waarom dit.** Eigen account handelt tot drie keer zo groot als de challenge. Ronde 144 rekende al uit dat het resultaat bij 1:20 en 1:2 overeind blijft, maar keek niet naar geweigerde orders en gedwongen sluiten. In Europa mag een gewone klant hoogstens 1:20 op goud en 1:2 op bitcoin, en onder 50% marge sluit de broker zelf trades (ESMA). Ook Vantage noemt voor bitcoin 1:2, terwijl goud daar tot 1:500 kan. Weigert de broker een order, dan probeert de robot het nu drie keer en slaat hij het uur over. Hij handelt dan iets anders dan getest.

**Vastgelegd vóór de uitkomsten.**

- **Hefboom, vier soorten:** *vrij* (geen grens), *FTMO* (goud 1:50, bitcoin 1:3,33), *Vantage* (1:500 en 1:2), *Europa* (1:20 en 1:2). Marge = lots × koers / hefboom, alle trades opgeteld. Zakt het vermogen onder 50% van de gebruikte marge, dan sluit de nagebootste broker de trade met het grootste verlies.
- **A. Meten** zonder iets te veranderen: hoogste gebruik van de marge, geweigerde orders, gedwongen sluitingen, resultaat na een jaar.
- **B. Versies** (alleen voor Eigen account): K1 = lots kleiner maken tot hoogstens 80% van het vermogen als marge vaststaat, en geen trade als het kleinste lot niet past; K2 = 60%; K3 = 95%; K4 = 80% en inzet hoogstens 2 keer; K5 = 80% en hoogstens 1,5 keer; K6 = 80% en half zoveel bitcoin; K7 = 80% en bitcoin samen hoogstens 50%, zodat goud altijd past.
- **Keuze op 2018–2022** (120 starts, een jaar, zoals ronde 145): hoogste samengestelde resultaat bij Europa, en in 2018–2019 én 2020–2022 minstens gelijk aan nu, bij Europa én bij Vantage.
- **Eén controle op 2023–2026** (96 starts): bij Europa én Vantage minstens gelijk aan nu, nooit meer dan 10% onder de inleg, geen geweigerde orders en geen gedwongen sluitingen. Bij *vrij* moet elke trade precies gelijk blijven aan 1.40.
- **C. Rente per nacht bij andere brokers, alleen ter informatie.** Opgezocht in december 2026: goud 57 tot 96 dollar per lot per nacht bij IC Markets, Eightcap, Pepperstone en Afterprime, dus gelijk aan FTMO (62) of duurder. Bitcoin 12,5 tot 25% per jaar bij IG en 20% bij FxPro, tegen 30% bij FTMO. De regel "helft van de rente" uit ronde 145 is dus alleen voor bitcoin echt te vinden. Gerekend: goud zoals FTMO met bitcoin 20% en 12,5% per jaar.

**Uitkomst A: het knelt echt.** 1.40 zoals gebouwd, 120 starts op 2018–2022 en 96 op 2023–2026, samengesteld na een jaar:

| Hefboom | 2018–2022 | 2023–2026 | Marge in gebruik | Geweigerde orders | Laagste vermogen / marge | Gedwongen dicht |
|---|---|---|---|---|---|---|
| Vrij | +34,5% | – | – | 0 | – | 0 |
| FTMO (1:50, 1:3,33) | +36,3% | – | 100% | 1.428 | 96% | 0 |
| Vantage (1:500, 1:2) | +35,1% | +85,1% | 100% | 23.662 / 71.914 | 91% | 0 |
| Europa (1:20, 1:2) | +36,6% | +75,7% | 100% | 30.118 / 74.920 | 92% | 0 |

Het resultaat lijdt er nauwelijks onder. Maar de broker krijgt per rekening honderden orders per jaar die niet kunnen. Het punt waarop de broker zelf gaat sluiten (50%) komt niet in de buurt.

**Uitkomst B: geen enkele versie haalt het.** Samengesteld na een jaar, 2018–2022 (2018–2019 / 2020–2022):

| Versie | Europa | Vantage |
|---|---|---|
| Nu | +36,6 (100,7 / 5,7) | +35,1 (94,6 / 5,9) |
| K1 80% | +31,1 (80,7 / 5,9) | +43,7 (122,8 / 7,2) |
| K2 60% | +22,7 (57,5 / 3,8) | +35,0 (96,3 / 5,2) |
| K3 95% | +36,7 (102,4 / 5,2) | +36,5 (99,2 / 6,1) |
| **K4 80%, hoogstens 2 keer** | **+37,5 (100,8 / 6,8)** | **+39,1 (104,1 / 7,8)** |
| K5 80%, hoogstens 1,5 keer | +33,3 (86,3 / 6,7) | +35,6 (94,2 / 6,7) |
| K6 half zoveel bitcoin | +24,3 (71,2 / 0,5) | +29,9 (88,1 / 1,5) |
| K7 bitcoin hoogstens 50% marge | +26,6 (70,8 / 3,7) | +30,2 (82,3 / 4,0) |

Alleen K4 haalde de keuze. De ene controle op 2023–2026: Europa +69,7% tegen +75,7% nu, Vantage +66,8% tegen +85,1%. **Afgewezen**, niet nog eens proberen op dezelfde koersen. (K4 had ook de eis "vrij precies gelijk" niet gehaald, want hoogstens 2 keer geldt daar ook.)

**Wel gebouwd, zonder een trade te veranderen (nog steeds 1.40, die was nog niet geleverd):**
- *Eerst kijken, dan pas versturen.* Alleen bij Eigen account: past een order niet in de vrije marge (`OrderCalcMargin` tegen `ACCOUNT_MARGIN_FREE`), dan verstuurt de robot hem niet en staat het in het logboek. Vergeleken op 16 reeksen (2019, 2020, 2023, 2025, twee klokken, Europa en Vantage): alle trades precies gelijk, geweigerde orders van 69.645 naar 0.
- *Fout gevonden door de vaste tests.* Startte de robot opnieuw op de eerste tik van een nieuw kwartier, dan sloeg hij de controle op het open risico (plafond) een kwartier over. Bij Eigen account staat dat plafond vaker in de weg, en door de meegroeiende inzet liep de rest van het jaar dan anders: bij herstarten elk uur was maar 63% van de trades gelijk (eis 99%). Hij bewaart dat kwartier nu in een globale variabele van MT5. Daarna 100% gelijk (2.402 trades, 2024), en zonder herstart verandert er niets. Na een storing controleert hij nu ook meteen in plaats van bij het volgende kwartier.
- *Proefbank:* `hefg=` en `hefb=` tellen nu ook gedwongen sluitingen en de laagste stand van vermogen tegen marge, met twee nieuwe vaste tests.

**In gewone cijfers: 10.000 dollar met hele lots, gemiddeld na een jaar** (216 starts per regel, dezelfde als in ronde 145; 2022 met een heel jaar, 2026 is negen maanden):

| Startjaar | Geen grens | Vantage | Europa | Bitcoinrente 20% | Bitcoinrente 12,5% |
|---|---|---|---|---|---|
| 2018 | +75,1% | +59,3% | +58,3% | +83,4% | +83,1% |
| 2019 | +185,7% | +199,1% | +196,9% | +204,7% | +210,0% |
| 2020 | +41,0% | +61,5% | +56,0% | +47,3% | +55,0% |
| 2021 | −8,9% | −8,9% | −8,9% | −8,8% | −8,8% |
| 2022 | −4,3% | −2,2% | −1,4% | −2,7% | −0,7% |
| 2023 | +173,9% | +146,5% | +144,5% | +194,4% | +207,4% |
| 2024 | +96,4% | +104,3% | +96,7% | +107,4% | +116,0% |
| 2025 | +119,7% | +144,7% | +121,2% | +139,0% | +148,9% |
| 2026 | −5,0% | −4,9% | −5,1% | −4,9% | −4,6% |
| Gemiddeld per maand, 2018–2022 / 2023–2026 | 3,9 / 5,8% | 4,1 / 5,8% | 4,0 / 5,5% | 4,2 / 6,3% | 4,4 / 6,7% |
| Starts met winst | 46 / 68% | 46 / 69% | 45 / 69% | 48 / 70% | 48 / 71% |

Overal hoogstens 9,7% onder de inleg en 29,5% onder het hoogste saldo. Bij Vantage en Europa stond tot 100% van het vermogen vast als marge; de laagste stand was 91% (bij 50% grijpt de broker in), geen order geweigerd en niets gedwongen gesloten. **Correctie op ronde 145:** "kies een broker met de helft van de rente" klopt alleen voor bitcoin. Op goud rekent FTMO al ongeveer het laagste tarief.

**Vaste tests van TVW-Plus 1.40** (`losse-robot/proef.cjs`): `alles` 78 goed, 0 fout (55 van 1.30, 23 nieuw voor Eigen account), `oud` 4 goed, 0 fout. Alle regels van Challenge halen en Funded houden zijn letterlijk gelijk aan die van 1.30. `checks/hoofd-e2e.cjs`: 6 goed. Echte MetaEditor: 0 fouten, 0 waarschuwingen. De eerste ronde tests (vóór het herstel van de herstart) gaf 75 goed en 1 fout: de herstart.

**Bronnen (gelezen als zoekresultaat, 26 december 2026):** ESMA (maatregelen voor CFD's: 20:1 goud, 2:1 crypto, sluiten bij 50%), vantagemarkets.com/en-au/markets/cryptocurrency (2:1), Finance Magnates en EarnForex (rente op goud), IG en FxPro (rente op bitcoin). De tarieven wisselen; kijk altijd in MT5 zelf.

**Beperkingen.** Een broker kan de marge anders rekenen (staffels, andere hefboom per lotgrootte) en in het weekend of rond nieuws meer marge vragen. Dat zit hier niet in. Verder zie ronde 144 en 145.

## Ronde 147: blijft het verlies onder 10% bij een grote sprong in de koers?

**Vraag van Cas:** "Ga door met verbeteren van de tactieken". **Waarom dit.** Cas wil op zijn eigen account hoogstens 10% verliezen. Dat hangt aan stops die op tijd worden uitgevoerd (beperking 3 van ronde 144). Dat is nog nooit nagebootst.

**Eerst alleen de koersen gemeten (2007–2026 goud, augustus 2017–2026 bitcoin).** Grootste gat omlaag na een weekend: goud −2,42% (2 februari 2026), daarna −1,75% en −1,35%. Snelste daling binnen 15 minuten: goud −5,4% (20 juli 2015), −5,2% (29 januari 2026), −5,1% (16 oktober 2008), −4,4% (9 augustus 2021); bitcoin −15,1% (13 maart 2020), −14,9% (19 mei 2021). Binnen een uur: goud −8,0%, bitcoin −24,5%. Bitcoin handelt in het weekend door en heeft geen gat.

**Vastgelegd vóór de uitkomsten.**

- **A. Schoktoets op Eigen account zoals gebouwd.** Op elk vol uur met open trades: wat blijft er over als de koers ineens valt en alle stops pas op de nieuwe koers sluiten? Drie schokken: *S1* goud −3% en bitcoin −15% tegelijk, *S2* goud −5%, *S3* bitcoin −25%. Gemeten: in hoeveel uren en starts komt het vermogen dan onder 90% van de inleg, en hoe diep. Zelfde 120 en 96 starts als ronde 145, zonder grens op de marge. Ook los voor het laatste uur voor het weekend.
- **B. Schokgrens (Z).** Een nieuwe trade mag alleen zo groot zijn dat het vermogen na de schok niet onder 90% van de inleg komt; past het kleinste lot niet, dan geen trade. Z1 = S1; Z2 = de helft van S1 (1,5% en 7,5%); Z3 = goud −3% los en bitcoin −15% los, niet tegelijk; Z4 = Z3 en op vrijdag 22.30 uur servertijd de nieuwste trades sluiten tot het weer past; Z5 = Z1 met dezelfde vrijdagregel.
- **Keuze op 2018–2022:** het aantal uren onder de grens bij S1 moet minstens halveren, en de eindstand (samengesteld) minstens 95% van die van nu zijn, in 2018–2019 en 2020–2022 apart. Daarvan de versie met de minste uren onder de grens. **Eén controle op 2023–2026** met dezelfde twee eisen. Gehaald: dan komt hij in TVW-Plus (alleen Eigen account). Kost het meer dan 5%, dan is het een keuze voor Cas en bouw ik niets.
- **C. Eigen account op koersen die er nog nooit voor gebruikt zijn: goud 2008–2017** (alleen goud, bitcoin bestond niet of nauwelijks, zonder filter, twee klokken, zes starts per jaar). Eis: nooit meer dan 10,5% onder de inleg, ook in 2008 en 2013. Het gemiddelde resultaat staat erbij, wat het ook is.
- **D. Challenge halen met alles dicht in het weekend** (vrijdag 22.30 uur tot maandag; buur: alleen goud dicht), beide fases binnen 180 dagen, hoogstens drie challenges, vier klokken. In ronde 107 kostte dat bij 1.3 niets (49% en 49% binnen 90 dagen), en het haalt de weekendgaten weg. Eis op 2018–2022: minstens 2 punten meer geslaagd dan nu; dan één controle op 2023–2026 met minstens gelijk en geen jaar meer dan 2 punten lager. Zo niet, dan blijft Challenge halen zoals hij is.

**Uitkomst A en B op 2018–2022** (120 starts, samengesteld na een jaar; "onder de grens" = deel van de uren met open trades waarin het vermogen na de schok onder 90% van de inleg komt):

| Versie | Eindstand (2018–2019 / 2020–2022) | Onder de grens bij S1 / S2 / S3 | Uren bij S1 | Diepst bij S1 / S2 / S3 | Vrijdag 23 uur, S1 |
|---|---|---|---|---|---|
| Nu | +34,5% (+99,8 / +3,2) | 18,1 / 24,2 / 20,6% | 83.628 | −89 / −85 / −146% | 17,2%, diepst −53% |
| Z1 | +35,4% (+105,1 / +2,7) | 8,5 / 21,4 / 16,2% | 39.626 | −19 / −59 / −80% | 9,3%, −11% |
| Z2 | +33,5% (+94,2 / +4,0) | 17,6 / 23,7 / 20,0% | 81.645 | −87 / −87 / −146% | 16,8%, −53% |
| Z3 | +38,2% (+114,6 / +3,1) | 14,1 / 23,9 / 20,6% | 65.402 | −63 / −54 / −92% | 14,2%, −37% |
| Z4 | +38,3% (+114,8 / +3,2) | 13,4 / 23,9 / 20,4% | 62.248 | −61 / −54 / −92% | 10,8%, −35% |
| **Z5** | **+34,7% (+102,7 / +2,5)** | **8,0 / 21,5 / 16,3%** | **37.088** | **−18 / −59 / −80%** | **1,7%, −10%** |

Het gevaar is dus echt: zoals 1.40 nu is, kan een sprong die goud (niet als gat, wel binnen een kwartier) al had je ver onder de 10% brengen. Er stond tot 17,6 keer het vermogen aan goud open. Z1 en Z5 halen de eisen, Z5 heeft de minste uren. **Vastgelegd vóór de controle: Z5 krijgt de ene controle op 2023–2026.**

**De ene controle op 2023–2026 (96 starts): Z5 niet gehaald.** Uren onder de grens 69.866 → 32.310 (gehaald, meer dan gehalveerd), maar de eindstand +53,5% tegen +79,4% nu: 86% van de eindstand, de eis was 95%. Vooral 2023 (gemiddeld +183% → +56%): de grote bitcoinstijging van dat jaar begon toen er na een kleine winst nog weinig ruimte was. Zoals vooraf afgesproken bouw ik niets; het is een keuze voor Cas tussen veiliger en meer. (Diepst bij S1: −180% → −22%; op vrijdag −67% → −10%.)

**Uitkomst C: goud 2008–2017, nooit eerder voor Eigen account gebruikt** (120 starts, alleen goud, zonder filter): nergens meer dan 9,9% onder de inleg, **gehaald**. Het resultaat is veel lager dan op 2018–2026: gemiddeld +8,0% per jaar, 38% van de starts met winst. Per startjaar: 2008 +29, 2009 +63, 2010 +10, 2011 −7, 2012 −10, 2013 −6, 2014 −7, 2015 +3, 2016 +13, 2017 −8%. Met hele lots op 10.000 dollar bijna gelijk (+7,7%). Bitcoin ontbreekt hier, maar het is een eerlijke waarschuwing: vier van de tien jaren verlies op rij (2011–2014) kan.

**Uitkomst D op 2018–2022** (Challenge halen, 180 dagen, hoogstens drie challenges, 920 starts):

| | 2018 | 2019 | 2020 | 2021 | 2022 | Samen |
|---|---|---|---|---|---|---|
| Nu | 39,7% | 79,9% | 94,6% | 27,7% | 26,1% | 53,6% (493) |
| Alles dicht in het weekend | 41,8% | 89,7% | 96,7% | 27,2% | 22,3% | 55,5% (511) |
| Alleen goud dicht (buur) | 40,2% | 85,3% | 95,7% | 31,5% | 26,6% | 55,9% (514) |

Alles dicht komt op +1,96 punt en mist de eis van 2 punten net: afgewezen. Alleen goud dicht haalt hem (+2,28) en is in alle vijf jaren minstens gelijk. **Vastgelegd vóór de controle:** alleen de versie met goud dicht krijgt de ene controle op 2023–2026, met de eisen van hierboven (minstens gelijk, geen jaar meer dan 2 punten lager). De winst is klein (21 van 920 overlappende starts), dus ook bij slagen is het vooral een versie zonder weekendgaten, geen grote stap.

**De ene controle van D op 2023–2026: goud dicht in het weekend niet gehaald.** 2023 85,9 → 87,5%, 2024 90,2 → 89,7%, 2025 97,3 → 95,7%, 2026 78,8 → 75,0%, samen 88,0 → 87,0% (736 starts). Challenge halen blijft open in het weekend. Niet nog eens proberen.

**Ter informatie voor de keuze van Cas: Eigen account met hele lots op 10.000 dollar, vier klokken, 216 starts, gemiddeld na een jaar** (2026 negen maanden):

| Startjaar | Vantage nu | Vantage Z5 | Europa nu | Europa Z5 |
|---|---|---|---|---|
| 2018 | +59% | +74% | +58% | +55% |
| 2019 | +199% | +196% | +197% | +164% |
| 2020 | +62% | +52% | +56% | +49% |
| 2021 | −9% | −9% | −9% | −9% |
| 2022 | −2% | −7% | −1% | −7% |
| 2023 | +147% | +57% | +145% | +56% |
| 2024 | +104% | +107% | +97% | +98% |
| 2025 | +145% | +132% | +121% | +120% |
| 2026 | −5% | −6% | −5% | −6% |
| Per maand, 2018–2022 / 2023–2026 | 4,1 / 5,8% | 4,1 / 4,7% | 4,0 / 5,5% | 3,5 / 4,4% |
| Uren onder de grens bij S1 / S2 / S3 | 19,8 / 18,5 / 24,8% | 5,5 / 16,7 / 21,5% | 19,0 / 17,6 / 24,0% | 5,4 / 16,7 / 21,3% |
| Diepst bij S1 / S2 / S3 | −65 / −89 / −52% | −20 / −80 / −39% | −45 / −75 / −51% | −17 / −60 / −39% |

**Toegevoegd na de uitkomsten, alleen om te meten (geen keuze op gemaakt): hoe slecht mogen stops sluiten?** Europa, klok 0 en 30, 108 starts. `slip` geldt voor de instap van de trends en voor elke stop; de gewone test rekent 0,6 bp (ongeveer 0,22 dollar op goud, 3 dollar op bitcoin).

| Glijden | 2018–2022, gemiddeld per jaar | 2023–2026 | Per maand | Diepst onder de inleg |
|---|---|---|---|---|
| 0,6 bp (gewoon) | +58% | +96% | 3,9 / 5,8% | −9,7% |
| 2 bp (goud 0,73, bitcoin 9 dollar) | +40% | +69% | 2,9 / 4,5% | −9,7% |
| 5 bp (1,83 en 24 dollar) | +19% | +37% | 1,5 / 2,7% | −9,7% |
| 10 bp (3,66 en 47 dollar) | +1% | +7% | 0,1 / 0,6% | −9,7% |
| Elke stop op de slechtste koers van dat stuk candle (`slecht=1`) | −4% | +11% | −0,3 / 0,9% | −9,8% |

Twee dingen volgen hieruit. (1) Op het echte koersverloop van 2018–2026 bleef het verlies zelfs met de slechtste sluitkoersen onder 10%: elke daling, ook die van maart 2020, 9 augustus 2021 en 29 januari 2026, gaf de stops tijd. Alleen een echte sprong zonder koersen ertussen breekt de grens, en dan hard, vooral na veel winst (er staat dan tot 18 keer het vermogen aan goud open). (2) De winst staat of valt met goede uitvoering: vanaf ongeveer 10 bp glijden is er niets meer over. Dat moet dus op de demo gemeten worden voordat er ooit echt geld bij komt. Een demo sluit vaak netter dan een echte rekening.

**Besluit van ronde 147.** Aan de robot verandert niets. De schokgrens (Z5) is een keuze voor Cas: veiliger bij een plotselinge val, maar ongeveer 0,5 tot 1,1 procentpunt per maand minder. De uitleg in `LEESMIJ.txt` over de 10%-grens was te mild ("iets hoger") en is verbeterd.

**Narekenen:** `sim starten … prive=5001 schok=1 [schokgrens=5] [slecht=1] [slip=.0005]`, en voor D `week=1|2` bij de gewone challenge-opties.

**Vervolg E, vastgelegd vóór de uitkomst: hoeveel glijdt een stop op goud echt?** De winst hangt sterk af van het glijden, dus is 0,6 bp eerlijk? Eigen account op echte goudtikken (bied en laat, 2023–2026) naast candles uit dezelfde tikken: zes starts per jaar, hele lots op 10.000 dollar, hefboom 1:20 en 1:2. Op tikken sluit een stop op de eerste koers die er echt was. Gemeten: het verschil per gesloten trade in bp (gemiddeld, slechtste 5%, slechtste) en de eindstand. Geen keuze, alleen meten. Is het gemiddelde glijden op tikken hoger dan 1,2 bp (dubbel), dan moeten de cijfers voor Cas naar beneden. Bitcoin: geen tikken, dus dat blijft een vraag voor de demo.

**Uitkomst E: 0,6 bp is eerlijk, de cijfers blijven staan.** 24 starts, waarvan een zonder koersen (na mei 2026 zijn er geen tikken), dus 23 tellen mee.

| Eigen account, 10.000 dollar, hele lots, 1:20 en 1:2 | Op echte tikken | Op candles uit dezelfde tikken |
|---|---|---|
| Starts in 2023 | +163% | +127% |
| Starts in 2024 | +73% | +71% |
| Starts in 2025 (loopt tot en met mei 2026) | +86% | +97% |
| Starts in 2026 (5 maanden) | −1% | −2% |
| Samengesteld over 23 starts | +64,8% | +59,4% |
| Diepst onder de inleg | −9,4% | −9,5% |

- **Stops op goud:** op tikken gemiddeld 0,53 bp slechter dan het stopniveau (2.133 stops, met dezelfde trade in overlappende starts dubbel), middelste 0,27, slechtste 5% 4,1, slechtste 21,8 bp. De eis was hoogstens 1,2. De test rekent 0,6. Deze tikken-run rekende die 0,6 er nog bovenop en kwam toch niet lager uit.
- **Elke stop een keer geteld** (727 stops, eerste biedkoers op of onder de stop): gemiddeld 0,76 bp zonder vertraging, 0,51 na 0,2 seconde en 0,43 na 1 seconde. Een order die later aankomt krijgt dus gemiddeld geen slechtere prijs, wel vaker een uitschieter (boven 5 bp: 1,7 / 2,6 / 6,1%).
- **Instappen** op goud: gemiddeld 0,56 bp boven het niveau (0,80 na 1 seconde). Van 186 instappen was het moment op de tikken niet terug te vinden; die tellen niet mee.
- **Niet gemeten:** de broker zelf. Dit zijn koersen van een bank-aanbieder, geen echte sluitingen bij Vantage. Bitcoin heeft geen tikken. Daarom de meter in de robot, zie ronde 148.

**Vaste tests na de wijzigingen in de proefbank van ronde 147:** `alles` 78 goed, 0 fout, en `oud` 4 goed, 0 fout, elke regel gelijk aan ronde 146.

## Ronde 148: een langzame trend als poort voor Eigen account

**Vraag van Cas:** "Ga door met verbeteren van de tactieken". **Waarom dit.** Ronde 147 liet zien dat Eigen account op goud van 2011–2014 vier jaar op rij verloor, en ook 2021, 2022 en 2026 zijn verliesjaren. De robot koopt alleen, ook als een markt al jaren daalt of stilstaat. Een filter op het daggemiddelde is in de begintijd afgewezen, maar alleen voor de challenge van 90 dagen en alleen op 2023–2026. Op 2008–2022 en voor een rekening zonder termijn is het nooit getest.

**Vastgelegd vóór de uitkomsten.**

- **Poort,** elke serverdag per markt berekend uit dagslotkoersen tot en met gisteren: *J* = het slot staat hoger dan 365 dagen eerder; *G* = het slot staat boven het gemiddelde van de laatste 200 slotkoersen. Goud uit onze eigen koersen, bitcoin van vóór 2023 uit de slotkoersen van Kraken sinds 2013 (ronde 124). Een dichte poort raakt alleen nieuwe trades; wat open staat loopt gewoon door met zijn stop.
- **Zeven versies:** V1 = J, dicht is geen nieuwe trades. V2 = J, dicht is half risico. V3 = G, geen nieuwe trades. V4 = G, half risico. V5 = beide open vol, één open half, geen open niets. V6 = V1 alleen op goud. V7 = V3 alleen op goud.
- **Kiezen op 15 jaar:** goud 2008–2012 en goud 2013–2017 (elk 60 starts, klok 0 en 30, zonder filter) en goud met bitcoin 2018–2022 (120 starts, vier klokken). Zonder lots, zonder margegrens. Eis: de samengestelde eindstand is in alle drie de blokken minstens gelijk aan nu en in minstens twee hoger; de buren (J met 270 en 450 dagen, G met 150 en 250) zijn over de drie blokken samen ook beter dan nu. Bij meer dan één: de hoogste gemiddelde groei over de drie blokken.
- **Eén controle op 2023–2026** (96 starts): de eindstand minstens gelijk aan nu, en het zwakste startjaar niet meer dan 1 punt lager. Daarna met hele lots op 10.000 dollar bij Europa en Vantage: ook daar niet lager. Gehaald: dan leg ik Cas voor om hem in te bouwen. Niet gehaald: niets.
- *Verwachting vooraf:* de poort helpt in 2011–2014, maar mist het begin van een nieuwe stijging (goud eind 2018 en eind 2022, bitcoin januari 2023). Dat laatste kan hem de kop kosten.

**Uitkomst: alle zeven versies afgewezen, geen controle gedaan.** Samengestelde eindstand na een jaar:

| Versie | Goud 2008–2012 | Goud 2013–2017 | Goud en bitcoin 2018–2022 | Groei, drie blokken |
|---|---|---|---|---|
| **Nu, zonder poort** | **+13,2%** | **−1,7%** | +34,5% | 0,1342 |
| V1 jaar terug, dicht | +8,6% | −2,9% | +33,6% | 0,1144 |
| V2 jaar terug, half | +12,4% | −2,3% | +39,9% | 0,1432 |
| V3 200 dagen, dicht | +11,1% | −3,0% | +17,6% | 0,0792 |
| V4 200 dagen, half | +13,1% | −2,7% | +33,2% | 0,1275 |
| V5 beide | +12,3% | −3,7% | +35,5% | 0,1275 |
| V6 jaar terug, alleen goud | +8,6% | −2,9% | +43,4% | 0,1379 |
| V7 200 dagen, alleen goud | +11,1% | −3,0% | +36,8% | 0,1295 |

In beide goudblokken is elke poort slechter dan geen poort. De slechtste jaren worden iets zachter (2013 van −6 naar −2%, 2014 van −7 naar −2%), maar de poort mist het herstel erna (2009, 2015 en 2016). De vloer van 90% doet dat werk al: een slecht jaar kost hoogstens 10%, en de zeldzame goede stukken betalen alles. Buren zijn niet meer gedraaid, want geen versie haalde de eerste eis. Niet nog eens proberen, ook niet met een andere lengte.

**Narekenen:** `poort.py <uitmap> <kraken M15-csv> <btc 1H.bin> <goud 0H.bin …>` en daarna `sim starten … prive=5001 poort=<bestand>`.

**TVW-Plus 1.41: een meter voor de stops, zelfde trades.** De tikken zeggen dat het glijden klopt, maar niet wat de broker van Cas doet, en daar hangt de winst aan (ronde 147). De robot leest nu bij elke trade die op de stop dichtging het verschil tussen de stop en de sluitprijs uit de geschiedenis van MT5 (`DEAL_REASON_SL`, `DEAL_SL`, `DEAL_PRICE`). In beeld: aantal, gemiddelde in dollar en wat de test rekent (0,006% van de koers), per markt. Vanaf 10 stops en gemiddeld meer dan 0,02% (2 bp) staat er TE VEEL. In het bericht naar de telefoon staat het per trade. Er is geen invloed op de handel. Getest met `sim stopmeter`: long, short, doel, eigen sluiting en trades van iets anders.

**Vaste tests van 1.41 (26 december 2026):** 79 goed, 0 fout op de volle reeks en 4 goed, 0 fout op de oude koersen. Regel voor regel gelijk aan 1.40, op de nieuwe test van de stopmeter na (6 van 6 standen goed). MetaEditor: 0 fouten, 0 waarschuwingen. De handel is dus niet veranderd.
