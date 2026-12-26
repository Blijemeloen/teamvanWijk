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
