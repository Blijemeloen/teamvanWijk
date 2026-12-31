# Privé account

**Waarvoor:** later je eigen geld, zonder regels van FTMO.
**Stand:** ronde 150 tot en met 152, 27 december 2026. **Alleen getest op oude koersen. Er is nog geen robot voor.**
De tactiek Eigen account in TVW-Plus 1.41 is een andere, oudere tactiek en werkt alleen op een demo.

## De regels
Verdeling van het risico: sweep 2, goud 1, indexen 1.

**1. Liquidity sweep op bitcoin en ether (kaarsen van 4 uur)**
- Niveaus: top en bodem van gisteren, van de Aziatische uren en van vorige week, het laatste draaipunt op 1 uur en op 4 uur, en twee gelijke toppen of bodems.
- De koers prikt door zo'n niveau en sluit binnen 4 kaarsen terug.
- Daarna binnen 8 kaarsen een slot voorbij de kleine bodem of top van vlak voor de prik. Dat slot is de instap.
- Alleen met de trend mee: het slot van gisteren tegen het gemiddelde van 50 dagen.
- Stop: het uiterste punt van de prik plus een kwart van de gemiddelde kaars (ATR), en minstens een halve ATR ver.
- Break-even bij +1 keer het risico. Geen winstdoel. Na 20 dagen dicht.
- Dagelijks plafond van 2 keer het risico per munt. Samen hoogstens 1,9 keer je vermogen aan munten.

**2. Goudtrend (alleen kopen)**
- Helft: koop op het hoogste punt van 48 uur, met hoogstens 4 stappen erbij. Stop 3 keer ATR van 48 uur, daarna het laagste punt van 24 uur.
- Helft: een rustige trend op dagkoersen, een mand van uitbraken van kort tot lang.

**3. Zwak slot op US500, US100, US30 en US2000**
- Om 15.55 uur in New York: staat de koers in de onderste 20% van de dag, dan kopen. Staat hij in de bovenste 20%, dan verkopen wat je hebt.
- Geen gewone stop, want die maakt de regel kapot. Een noodstop op 12% onder de instap kost in de test bijna niets en hoort erbij.

De precieze code staat in `Cas van Wijk/onderzoek/prive` (`drie.py`), de uitleg in `onderzoek-vanaf-149.md` en `onderzoek-vanaf-151.md`.

## Cijfers uit de test
10.000 dollar, hele lots, met kosten. Risico per trade voorheen 0,49%, nieuw 0,58%.
Verbeterd op 31 december 2026: 2016 en 2017 stonden te hoog (+64% en +286%), omdat de oude koersen van die jaren te dun waren. Nu met koersen van Bitstamp en Bitfinex; de regels zijn niet veranderd.

| Jaar | Voorheen (zonder zwak slot) | Nieuw | Verschil |
|---|---|---|---|
| 2016 | +14% | +34% | +20 |
| 2017 | +114% | +214% | +100 |
| **2018 (zwakste)** | +11% | **+3%** | −8 |
| 2019 | +83% | +130% | +47 |
| 2020 | +69% | +164% | +95 |
| 2021 | +18% | +30% | +12 |
| 2022 | +3% | +12% | +9 |
| 2023 | +75% | +95% | +20 |
| 2024 | +41% | +48% | +7 |
| 2025 | +83% | +145% | +62 |
| 2026 (11 maanden) | +39% | +52% | +13 |
| **Per maand** | 3,2% | **4,7%** | +1,5 |
| Grootste val binnen een jaar | −28% | −28% | 0 |

## Let op
- Reken in het echt op minder: 3 tot 4% per maand en 10 tot 20% kans op een verliesjaar. Blijft driekwart van het voordeel over, dan is het 3,6% per maand met een val van 40%.
- 2018 en 2022 zijn kantje boord. Met 0,30 of 0,40% risico werd 2022 −4 en −7%, door het afronden op lots.
- 2015, buiten de testjaren, was ongeveer −27%.
- Begin later met 0,30% risico: in de test zonder afronden op lots 3,0% per maand met 17% val, met hele lots op 10.000 dollar en de betere koersen 2,5%.
- Minstens 10.000 dollar, en let op de rente per nacht op bitcoin en ether.
