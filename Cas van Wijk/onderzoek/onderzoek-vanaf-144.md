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

Van de 26 buren haalt er ook geen een 0,5 in beide helften; de beste is waarde twee tegen twee zonder opslag: +0,43 / +0,14. Bij de nacht is de winst vóór kosten 0,25 bp per trade, tegen 1,4 bp gewone spread en 4,2 bp 's nachts. **Valuta's vallen dus af, en het ligt niet aan de kosten: ook zonder kosten is er bijna geen voordeel.** Geen blik op 2023–2026.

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

