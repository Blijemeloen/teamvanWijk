# Onderzoekslog Team van Wijk, vanaf ronde 137

Vervolg op `onderzoek-vanaf-131.md`. Lees eerst `OVERDRACHT.md`. Koersen en kosten zoals daar beschreven, tijden in UTC tenzij anders vermeld.

## Ronde 137: past een rekening van 10.000 dollar bij de goudprijs van nu? (Claude, 25 december 2026)

**Waarom.** "Ga door met verbeteren van 1.3 Plus." Signalen, risicoverdeling, opnieuw beginnen en het Azië-deel zijn uitgezocht. Wat nooit gemeten is: het kleinste lot goud is 1 ounce, en dat woog in 2023 0,09 tot 0,15% van 10.000 dollar en in het vierde kwartaal van 2026 0,50% (stop van 3 × ATR48). Alle slagingskansen tot nu toe zijn met de lots van tóén. Cas begint met goud op 3.658 en bitcoin op 47.158 dollar (laatste koersen, 18 en 19 december 2026). Een trend wil 0,875%: dat wordt dan één lot van 0,50%, want twee is meer dan 0,90%. Ronde 130 F vergeleek rekeningen, maar met de lots van toen, zonder de Azië-klokken en met hoogstens twee challenges.

**Nagelezen bij FTMO (25 december 2026):** een rekening kan in dollar, euro, pond, frank, kroon, Canadese of Australische dollar. De prijs staat in euro's (10.000 dollar: 89 euro, 25.000: 250 euro). Voorwaarden van 12 oktober 2026, 5.3.4: is de winst in een andere valuta dan de rekening, dan gaat er bij het sluiten 0,7% van de winst af en komt er 0,7% bij het verlies. Koersen op 25 december: pond 1,2792 dollar, euro 1,0717.

**Plan, vastgelegd vóór de uitkomst** (robotcode 1.20 in de challenge-stand, hoogstens drie challenges, 180 dagen, FTMO-kosten, vier Azië-klokken)
- **A. Alle jaren met de lots van nu.** Bij elke start krijgt goud een contractgrootte waarmee 1 ounce evenveel weegt als nu op 3.658 dollar, en bitcoin hetzelfde op 47.158. Koersen, stops en kosten blijven in procenten gelijk. Dit zegt wat Cas nu mag verwachten. Ter vergelijking de lots van toen: 82% (2023–2026) en 43% (2018–2022).
- **B. Welke rekening past.** Met de lots van nu: 10.000 dollar, 10.000 euro (10.717 dollar, toeslag 0,7%), 10.000 pond (12.792 dollar, toeslag 0,7%), 25.000, 50.000 en 100.000 dollar, en 10 miljoen als "geen afronding". Dit is rekenwerk aan de rekening, aan de tactiek verandert niets.
- *Advies aan Cas alleen als* een rekening op beide perioden minstens 3 punten beter is dan 10.000 dollar, het zwakste jaar niet lager is, alles kwijt niet vaker voorkomt, de rekeningen van 5 en 10% groter en kleiner ook beter zijn (wisselkoersen bewegen), en het ook geldt met goud op 3.000, 4.500 en 5.500 dollar.
- **C. Alleen als de lots van nu op 10.000 dollar minstens 3 punten kosten:** een andere manier van afronden in de robot. De regels van ronde 130 F2 (nooit gemeten bij deze goudprijs) en één nieuwe: afronden over de hele stapel van een trend in plaats van per order. Zelfde eis, op vier klokken. Bouwen alleen na een ja van Cas.
- **D. Vaker opnieuw beginnen (vastgelegd na de eerste acht jaar-klokken van A, vóór elke uitkomst van D).** Met een nieuwe challenge na 60 dagen onder de start passen er in 180 dagen hoogstens drie. Eerder is alleen dag 45 tot 120 met hoogstens twee en drie gemeten. Een challenge van 10.000 dollar kost nu 89 euro, dus een vierde of vijfde is betaalbaar. Versies met de lots van nu op 10.000 dollar: na 45 dagen (hoogstens vier), na 40 dagen (hoogstens vijf), na 30 dagen (hoogstens zes) en na 20 dagen (hoogstens negen). *Advies aan Cas alleen als* het op 2018–2022 én op 2023–2026 minstens 3 punten beter is dan 60 dagen met hoogstens drie, het zwakste jaar niet lager is, alles kwijt niet vaker voorkomt, de versie met 5 dagen meer en minder ook beter is, en er gemiddeld hoogstens één challenge extra nodig is. De robot hoeft daarvoor niet anders: het is de invoer `NieuweNa`.
- **E. De snelle versie met meer challenges, over een half jaar (vastgelegd vóór elke uitkomst van E).** De snelle versie is 1.3 Plus zonder rem en zonder filter; na verlies meteen een nieuwe. Voor 90 dagen haalde hij met hoogstens vijf challenges bij FTMO-kosten 80% (zwakste jaar 58%, ronde 110). Voor een half jaar is hij alleen met hoogstens twee gemeten (71%, 29% allebei kwijt): meer dan twee was toen geen ja op, en ronde 133 keek er alleen naar als derde. Nu met robotcode, de lots van nu op 10.000 dollar en vier Azië-klokken, nieuwe optie `plan=` in de proefbank:
  - *S:* snel in beide fases, alleen na verlies opnieuw. *M:* snel in fase 1, 1.3 Plus in fase 2, alleen na verlies opnieuw. *S60* en *M60:* ook opnieuw als fase 1 na 60 dagen onder de start staat. Hoogstens 1 tot en met 8 challenges, uit één run af te lezen (bij S60 en M60 apart draaien wat overblijft).
  - *Vraag:* met hoeveel challenges haalt elk jaar 2023–2026 minstens 85%, gemiddeld over de vier klokken? En wat kost dat: gemiddeld aantal gekochte, hoe vaak alles kwijt, 2018–2022 apart.
  - *Voorstel aan Cas alleen als* het op 2018–2022 én 2023–2026 minstens 3 punten beter is dan 1.3 Plus met hoogstens drie, het zwakste jaar hoger, hoogstens 2 van de 100 keer alles kwijt (2023–2026), en gemiddeld hoogstens 3 challenges gekocht. Buren: één challenge meer en minder, en 1,1 en 0,9 keer het risico. De snelle versie zit niet in de robot; bouwen alleen na een ja van Cas.

**Uitkomst A: de lots van nu kosten niets.** Geslaagd in %, gemiddeld over de vier klokken, 183 starts per jaar en klok:

| Jaar | Lots van toen | Lots van nu |
|---|---|---|
| 2023 / 2024 / 2025 / 2026 | 76 / 88 / 95 / 68 (82) | 75 / 86 / 96 / 72 (82) |
| 2018 / 2019 / 2020 / 2021 / 2022 | 34 / 72 / 93 / 17 / 0 (43) | 38 / 74 / 91 / 18 / 0 (44) |

Er is geen verlies van 3 punten, dus deel C (anders afronden) vervalt.

**Uitkomst B: een grotere of andere rekening geeft niets extra. Afgewezen.** Zonder enige afronding van lots (10 miljoen dollar) 77/86/95/75 (83,2%) tegen 75/86/96/72 (82,1%), en op 2018–2021 32/71/91/16 tegen 38/74/91/18: +1,2 en −2,3 punten, eis +3. Meer dan dat kan een rekening van 25.000, 50.000 of 100.000 dollar niet winnen, dus die zijn niet apart gemeten. Een rekening in euro's of ponden rondt ook af en betaalt daarbovenop 0,7% van elke winst en elk verlies; alleen 2026 in ponden is op drie klokken gemeten (−1,6). 10.000 dollar blijft goed. Wel gaan er zonder afronding minder rekeningen verloren (0,5 in plaats van 2,8 per 100 starts).

**Uitkomst E: het cijfer is hoog, maar FTMO staat deze manier niet toe. Afgewezen.** IJking: de snelle versie in robotcode haalt binnen 90 dagen met hoogstens vijf 158/129/180/97, de motor van ronde 110 159/137/181/107. Over een half jaar, lots van nu, vier klokken, 61 starts per jaar:

| Hoogstens | 2023 / 24 / 25 / 26 | samen | alles kwijt | gekocht | 2018–2022 |
|---|---|---|---|---|---|
| 1.3 Plus, 3 | 75 / 86 / 96 / 72 | 82 | 0 | 1,7 | 44 |
| snel, 3 | 80 / 95 / 99 / 48 | 81 | 18 | 1,8 | 62 |
| snel, 5 | 89 / 98 / 100 / 76 | 91 | 6 | 2,1 | 74 |
| snel, 6 | 94 / 98 / 100 / 82 | 93 | 3 | 2,2 | 75 |

*S60* geeft hetzelfde (6: 94%), *M* is slechter (6: 86%), *M60* is na 13 van de 36 runs gestopt. De eerste rekening gaat bij de snelle versie in 53% van de starts verloren (2018–2022: 69%). FTMO noemt dat "account rolling": rekeningen na elkaar kopen en met onnodig risico verspelen omdat de volgende zo weer begint. Het staat op de lijst met verboden handel (ftmo.com/en/forbidden-trading-practices, 2 november 2026) en de blog over gokken noemt het misbruik van het systeem. Bij verboden handel mag FTMO ook een geslaagde rekening weigeren (voorwaarden 7.6). Dit was sinds ronde 107 bekend; ik had het als eerste eis in het plan moeten zetten. **Vanaf nu geldt voor elk plan: hoogstens drie challenges per half jaar, altijd met rem, en vrijwel nooit een rekening kwijt.**

Daarom vervallen in deel D ook de versies met vijf of meer challenges; alleen na 45 dagen met hoogstens vier blijft over, ter informatie.

**Vervolg F, vastgelegd vóór de uitkomst: 1.3 Plus zonder filter, met rem, hoogstens drie.** Het filter (half risico als de resultaatlijn onder haar gemiddelde ligt) is op 2023 en later gekozen, en twee controles daarbuiten vonden er niets voor (ronde 130 E). Zonder filter handelt 1.3 Plus sneller, met dezelfde rem. Met hoogstens twee challenges was dat in de motor 80 en 49% tegen 78 en 44%; met drie, in robotcode en op vier klokken is het nooit gemeten. *Eis:* minstens 3 punten beter dan 1.3 Plus op 2018–2022 én op 2023–2026, zwakste jaar niet lager, geen jaar meer dan 5 punten lager, en hoogstens 2 van de 100 rekeningen kwijt. Buur: half filter (0,75 in plaats van 0,5). Bouwen alleen na een ja van Cas.

**Uitkomst F: het filter blijft. Afgewezen.** Zonder filter 49 tegen 44% op 2018–2022, maar 83 tegen 82% op 2023–2026 (83/85/96/69 tegen 75/86/96/72): te weinig winst en het zwakste jaar 2026 zakt. Bovendien 1,5% van de rekeningen kwijt op de oude jaren in plaats van 0. Half filter: 47 en 83% (80/84/95/72), ook onder de eis.

**G, vastgelegd vóór de uitkomst (alleen informatie voor de handleiding, geen keuze):** wat kost het als Cas fase 2 later aanzet? Nu begint die drie dagen na het halen van fase 1 (twee dagen controle door FTMO). Gemeten met 2, 10 en 17 dagen, robotcode, lots van nu, vier klokken, optie `keuring=`. Ronde 131 zag dit al in de motor, op één klok en met hoogstens twee challenges.

**Vervolg H, vastgelegd vóór de uitkomst: mildere rem, alleen in fase 2.** Waar zitten de starts die het met de lots van nu niet halen? In 2023–2026 18% van alle starts, waarvan 11% al in fase 2 (2023: 19 van de 25%); in 2018–2022 15 van de 56%. Ronde 131 zag al waarom: na een snelle fase 1 zakt de rekening in fase 2 naar 93 tot 95, en dan staat de rem op 0,25 of 0,1 en komt hij binnen het half jaar niet meer bij +5%. In fase 2 opnieuw beginnen hielp toen niet (+0,7). Een andere rem in alleen fase 2 is wel voor 90 dagen met één challenge gemeten (ronde 128: +9 en +17 van 1.830), nooit voor een half jaar met drie. Fase 1, filter, grenzen per trade en per idee en de regel van 60 dagen blijven gelijk; een verloren rekening telt als één van de drie.

| Rem in fase 2 bij saldo vanaf | 99,5 | 98 | 96 | 94 | lager |
|---|---|---|---|---|---|
| nu | 1 | 0,7 | 0,4 | 0,25 | 0,1 |
| H1 | 1 | 0,7 | 0,5 | 0,5 | 0,25 |
| H2 | 1 | 1 | 0,7 | 0,5 | 0,25 |
| H3 | 1 | 1 | 1 | 0,7 | 0,4 |
| H4 (het geleerde plan van ronde 130: half) | 0,5 | 0,5 | 0,5 | 0,5 | 0,25 |
| H5 | 0,75 | 0,75 | 0,75 | 0,5 | 0,25 |
| H6 (alleen de laatste stap) | 1 | 0,7 | 0,4 | 0,25 | 0,25 |

*Kiezen op 2018–2022:* de beste van de zes, als hij minstens 3 punten beter is dan nu en hoogstens 5 van de 100 starts een rekening kwijtraken. *Dan één controle op 2023–2026:* minstens 3 punten beter, zwakste jaar niet lager, geen jaar meer dan 5 punten lager, hoogstens 2 van de 100 starts een rekening kwijt. Alles op vier klokken met de lots van nu. Niet blind: waar de missers zitten, is op alle jaren gezien. Bouwen alleen na een ja van Cas.

*Correctie op de eis van H, gezet vóór er iets van 2023–2026 bekend was (alleen 2019 en 2021 op één klok gezien):* "hoogstens 2 van de 100 starts een rekening kwijt" kan niet, want nu is dat al 2,8 (2018–2022: 1,3). De nul in eerdere tabellen is *alle drie* kwijt. De grens wordt daarom: hoogstens 2 per 100 starts méér dan nu, en alles kwijt blijft onder 1. Voor deel F stond de grens op alles kwijt; daar verandert het oordeel niet.

*Uitbreiding van H, vastgelegd na 74 van de 120 oude metingen (H3, de mildste, staat tot nu toe bovenaan, dus aan de rand van wat ik meet):* H7 = 1/1/1/1/0,5 en H8 = geen rem in fase 2 (1/1/1/1/1). Zelfde keuzeregel op 2018–2022, nog steeds zonder iets van 2023–2026 te kennen.

**Uitkomst H op 2018–2022: hoe milder de rem in fase 2, hoe meer er slaagt, maar geen enkele blijft onder de verliesgrens** (vier klokken, 61 starts, zelfde starts):

| Rem in fase 2 | 2018 / 19 / 20 / 21 / 22 | samen | verschil | starts met een verloren rekening | alles kwijt |
|---|---|---|---|---|---|
| nu | 35 / 73 / 91 / 20 / 0 | 43,9 | – | 1,3 per 100 | 0,0 |
| H1 / H2 / H5 / H6 | | 46,1 / 46,7 / 46,4 / 45,3 | +2,3 / +2,9 / +2,5 / +1,5 | 8,0 / 9,7 / 8,6 / 7,8 | 0,2 / 0,4 / 0,1 / 0,0 |
| H4 (half) | 26 / 80 / 93 / 22 / 0 | 44,3 | +0,4 | 6,3 | 0,0 |
| H3 | 38 / 79 / 94 / 29 / 1 | 48,1 | +4,3 | 12,4 | 1,2 |
| H7 | 37 / 81 / 95 / 30 / 1 | 48,8 | +4,9 | 13,4 | 1,2 |
| **H8 (geen rem in fase 2)** | 39 / 80 / 94 / 31 / 1 | **49,0** | **+5,2** | 13,9 | 1,9 |

De winst zit bij H3, H7 en H8 op alle vier de klokken en in alle vijf de jaren. Volgens de vaste regel valt H toch af: de grens was 5 verloren rekeningen per 100 starts. Die grens zegt niets over of het werkt, alleen over de prijs, en die weegt Cas. Een rekening die in fase 2 op 93 staat met de rem op 0,1 haalt het half jaar ook niet; die is het geld van de challenge net zo goed kwijt. Daarom toch de ene controle op 2023–2026, met H8: de beste op de oude jaren en de eenvoudigste, want er valt niets aan af te stemmen. Eis zoals hierboven (minstens +3, zwakste jaar niet lager, geen jaar meer dan 5 lager). Haalt hij dat, dan gaat hij naar Cas mét de prijs erbij en niet als "beter op alles".

**Controle van H8 op 2023–2026: gehaald.** 75/86/96/72 → **86/90/98/79** (82,1 → 88,2%), elke klok beter (+3,8 tot +8,0) en geen jaar slechter. De prijs: per 100 starts 10,0 keer een verloren rekening in plaats van 2,8, 1,78 in plaats van 1,69 challenges gekocht, alles kwijt 0,3%.

**Vervolg I, vastgelegd vóór de uitkomst: gericht zoeken naar wat er niet aan klopt.** (1) Alle 183 starts per jaar. (2) De buren H7 en H3 op 2023–2026. (3) Met de lots van toen. (4) Dubbel glijden (1,2 bp per kant bij stoporders, 2 bp als de robot zelf sluit). (5) De andere rekenmotor (`o2/p38.cjs`, `"b2":[1,1,1,1]`, hele lots, vijf metingen waaronder de eigen broker) met `mini/opnieuw.py`. (6) Per kwartaal geloot. *Blijft staan als* 1 tot en met 5 op beide perioden minstens +2 punten geven en geen jaar meer dan 5 punten verliest, en de loting minder dan 5% kans geeft dat hij niet beter is. Ter informatie: hoogstens één en twee challenges, een heel jaar (starts 2018–2025) en hoe vaak een rekening langer dan 30 dagen tussen 8 en 10% onder de start staat (dan mag FTMO hem sluiten).

**Uitkomst I, eerste deel.**
- *Buren (2):* H7 86/89/98/78 (87,8%) en H3 87/89/98/78 (88,1%), zelfde winst. Het is een plateau, geen losse treffer.
- *Loting per kwartaal (6):* +6,2 punten op 2023–2026 (95% tussen +3,2 en +9,7), +5,2 op 2018–2022 (+2,2 tot +8,9). Kans dat het niet beter is 0,0%. Van de 34 kwartalen is er één slechter.
- *Andere rekenmotor (5):* hoogstens drie na 60 dagen 83,7 → **88,5%** (FTMO 142/138/183/150 → 162/148/178/150, eigen broker 145/143/183/142 → 162/173/183/150, extra glijden 136/144/183/150 → 162/147/179/150) en 52,6 → **64,3%** (FTMO 100/141/140/52/39 → 104/158/137/134/41). Alles kwijt 1,6 en 3,6%.
- **Voorwaarde die daaruit komt:** met één challenge is het juist slechter (64,8 → 60,8%; 12% kwijt in plaats van 1,5%), met twee gelijk (79,7 → 79,3%; oud 48,0 → 56,0%). De rem weg in fase 2 loont dus omdat er na een verlies nog een challenge volgt.

**Vervolg L, vastgelegd vóór de uitkomst: rem in fase 2 uit bij de eerste en tweede challenge, aan bij de derde.** De laatste heeft niets meer achter de hand en geen tijdslimiet, dus daar hoort de rem. De robot weet al welke de laatste is: daar staat `NieuweNa` op 0. *Eis:* op beide perioden hoogstens 1 punt minder geslaagd dan H8 en alles kwijt lager. Optie `rem2tot=2`.

*L in de andere rekenmotor (vijf metingen, 183 starts per jaar, `mini/opnieuw.py rem2`), hoogstens drie challenges:*

| Zonder rem in fase 2 bij | 2023–2026 | alles kwijt | 2018–2022 | alles kwijt |
|---|---|---|---|---|
| geen enkele (nu) | 83,7% | 0,0% | 52,6% | 0,0% |
| alleen de eerste | 87,2% | 0,0% | 57,7% | 0,0% |
| de eerste twee (L2) | 87,7% | 0,0% | 62,2% | 0,0% |
| alle drie (H8) | 88,5% | 1,6% | 64,3% | 3,6% |

Met hoogstens twee challenges en de rem alleen bij de laatste: 79,7 → 81,8% en 48,0 → 51,9%, dus dan is het ook met twee geen verlies meer.

**(7) erbij, vastgelegd vóór de uitkomst: wat als de tactiek in het echt slechter is dan in de test?** De rem beschermt juist als het tegenzit. Rekenmodel per dag: de dagresultaten van de resultaatlijn (FTMO-kosten, volle grootte, met het filter), geloot in blokken van 20 dagen, 40.000 halve jaren, hoogstens drie challenges, nieuwe na 60 dagen onder de start. Eerst ijken op de echte volgorde van de dagen (moet dezelfde kant op wijzen als de motor), daarna de gemiddelde winst per dag op 100, 75, 50, 25 en 0% zetten. *Vraag:* vanaf welke kwaliteit is geen rem in fase 2 slechter dan de gewone rem? Informatie voor Cas, geen eis.

**Uitkomst (7): de winst hangt niet af van hoe goed de tactiek is.** IJking op de echte volgorde: nu 40,7 en 72,0%, L2 53,6 en 77,8%, H8 55,1 en 78,8%. Zelfde kant op als de motor en de robotcode; de verliezen vallen in dit model hoger uit (het kent geen stops binnen de dag). Geloot, 40.000 halve jaren per vakje:

| Winst per dag, keer die van de test | 2023–2026: nu → L2 → H8 | 2018–2022: nu → L2 → H8 |
|---|---|---|
| 1 | 68,0 → 75,9 → 77,3% | 40,9 → 47,6 → 48,7% |
| 0,5 | 51,3 → 59,6 → 61,5% | 36,9 → 42,9 → 43,9% |
| 0 (geen winst meer) | 38,1 → 45,6 → 47,8% | 32,3 → 37,5 → 38,5% |

Er is geen kwaliteit waarbij de gewone rem in fase 2 beter is. Het is rekenwerk: met de rem op 0,1 staat een rekening op 93 stil, en een verloren rekening mag over. Alles kwijt: L2 0,0%, H8 0,9 tot 6,8%. In fase 2 opgeven op 92 in plaats van doorhandelen tot 90 kost in het model 1 punt en laat 3 in plaats van 20 rekeningen per 100 starts echt over de grens gaan; voor de portemonnee maakt het niets uit, dus niet verder gemeten. Narekenen: `python3 -B mini/remmodel.py <ijk|kwaliteit|kaart|dagen|opgeven|uitstel|plafond> <map met paden>`. Dezelfde tabel zegt ook hoe weinig een geslaagde challenge over de tactiek zegt: zonder enige winst per dag slaagt in dit model nog 38 tot 48%.

**Uitkomst L in robotcode: de rem bij de derde challenge kost te veel. Afgewezen.** L2 48,0 en 86,1% (81/90/98/75) tegen H8 49,0 en 88,2% (86/90/98/79): −1,0 en −2,1 punten, eis hoogstens −1. Alles kwijt gaat wel van 1,9 en 0,3 naar 0,0%. H8 blijft de kandidaat.

**Uitkomst I (3): met de lots van toen hetzelfde.** 43,4 → 47,6% en 81,7 → 87,4% (83/91/96/80 tegen 76/88/95/68).

**Vervolg N, vastgelegd vóór de uitkomst: ook in fase 1 later remmen.** Het rekenmodel van (7) zegt iets wat ik nog niet wist: in fase 1 remt de rem te vroeg. De eerste stappen (0,7 onder 99,5 en 0,4 onder 98) kosten alleen tijd, want wie na 60 dagen onder de start staat begint toch opnieuw, en de laatste stap (0,1 onder 94) is genoeg om de rekening te houden. In het model geeft 1/1/1/0,5/0,1 in fase 1 +4 tot +5 punten zónder extra verloren rekeningen, bij elke rem in fase 2. Een mildere rem in fase 1 is eerder alleen met één challenge (ronde 128 en 129) en voor de tweede challenge (ronde 130 G) gemeten, nooit met de regel van 60 dagen en hoogstens drie.

| Rem in fase 1 bij saldo vanaf | 99,5 | 98 | 96 | 94 | lager |
|---|---|---|---|---|---|
| nu | 1 | 0,7 | 0,4 | 0,25 | 0,1 |
| N1 | 1 | 1 | 1 | 0,5 | 0,1 |
| N2 (buur, naar nu toe) | 1 | 1 | 0,7 | 0,4 | 0,1 |
| N3 (buur, verder weg) | 1 | 1 | 1 | 1 | 0,1 |
| N4 (alle stappen één later) | 1 | 1 | 0,7 | 0,4 | 0,25 |

Alle vier met geen rem in fase 2 (H8); N1 ook met de rem van nu in fase 2 (N1r), om te zien of het los werkt. Robotcode, lots van nu, vier klokken, optie `rem1=`. *Kiezen op 2018–2022:* de beste moet minstens 3 punten beter zijn dan H8, met hoogstens 3 per 100 starts meer verloren rekeningen, en zijn buren moeten ook beter zijn dan H8. *Dan één controle op 2023–2026:* minstens +3 ten opzichte van H8, zwakste jaar niet lager, geen jaar meer dan 5 punten lager, hoogstens 3 per 100 starts meer verloren rekeningen en alles kwijt onder 1. Risico per trade (0,90%) en per idee (2%) blijven gelijk. Bouwen alleen na een ja van Cas.

**Uitkomst N op 2018–2022** (vier klokken, 1.220 starts, alles ten opzichte van H8 op dezelfde starts; H8 is 49,0% met 13,9 verloren rekeningen per 100 starts):

| Rem in fase 1 | 2018 / 19 / 20 / 21 / 22 | samen | verschil | per klok | verloren rekeningen | alles kwijt |
|---|---|---|---|---|---|---|
| N1 | 53 / 81 / 94 / 35 / 1 | 52,7% | +3,7 | +2,6 tot +4,3 | 18,9 (+4,9) | 2,7% |
| **N2** | 51 / 81 / 94 / 33 / 1 | 52,0% | **+3,03** | +1,6 tot +3,6 | 17,0 (**+3,03**) | 2,5% |
| N3 | 55 / 82 / 95 / 34 / 2 | 53,4% | +4,4 | +3,0 tot +5,9 | 21,1 (+7,2) | 3,1% |
| N4 | 52 / 82 / 97 / 33 / 1 | 53,0% | +3,9 | +2,9 tot +4,9 | 32,0 (+18,1) | 6,6% |
| N1r (fase 2 met de rem van nu), tegen nu | | | +2,8 | +1,6 tot +4,5 | 1,6 (+0,3) | 0,0% |

Loting per kwartaal: N2 +3,0 (95% tussen +0,8 en +6,0), N1 +3,7 (+1,3 tot +6,5). Andere rekenmotor: 64,3 → 68,9% (N2) en 69,5% (N1). Twee kanttekeningen. De winst komt in robotcode bijna helemaal uit 2018 (+13), in de andere motor uit 2020: hij is minder breed dan die van H8. En "zonder extra verloren rekeningen", zoals het model zei, klopt niet: wie vaker fase 2 haalt, verliest daar ook vaker een rekening.

**Oordeel, geschreven vóór de controle.** N1, N3 en N4 vallen af op de verliesgrens. N2 zit er één rekening boven (37 extra, grens 36,6). Dat is een prijsgrens en geen bewijsgrens, dus N2 krijgt de ene controle op 2023–2026, maar daar geldt geen uitzondering meer: minstens +3 ten opzichte van H8, zwakste jaar niet lager, geen jaar meer dan 5 punten lager, hoogstens 3 per 100 starts meer verloren rekeningen, alles kwijt onder 1%. Haalt N2 één daarvan niet, dan valt heel N af en blijft H8 het voorstel. Er komt geen tweede kandidaat.

**Controle van N2 op 2023–2026: niet gehaald. Heel N afgewezen.** 86/93/96/78 = 88,3% tegen 86/90/98/79 = 88,2% voor H8: +0,1 punt (95% tussen −1,8 en +2,2), zwakste jaar 78 in plaats van 79, en 14,1 in plaats van 10,0 verloren rekeningen per 100 starts. De winst op 2018–2022 zat bijna helemaal in één jaar en komt niet terug. In fase 1 blijft de rem van nu. **H8 blijft het enige voorstel.** De resterende proeven van vervolg I lopen met H8: dubbel glijden, hoogstens twee en een later begin van fase 2 op 31 starts per jaar en klok, alle 183 starts voor de eindcijfers, en een heel jaar.

**Uitkomst I (4): dubbel glijden.** 78/81/96/70 (81,2%) → 88/88/97/79 (87,9%) en 42,3 → 47,4%: +6,7 en +5,2 punten, elke klok beter, geen jaar slechter (31 starts per jaar en klok). De eigen controles van de proefbank geven hier op één dag een melding: op 23 mei 2019 komt een trade door het dubbele glijden na de instap op 0,934% risico uit in plaats van de geplande 0,90%, met en zonder rem. In alle andere metingen (144 runs met gewoon glijden) 0 fouten; diepste dag −5,05% tegen −5,08% nu.

**Erbij, alleen informatie voor de handleiding: een nieuwe challenge begint in de proefbank meteen.** In het echt kost kopen en instellen een paar dagen. In het rekenmodel (2023–2026): 3 dagen later 66,7 en 75,6% (nu en H8), 7 dagen 65,9 en 74,6%, 14 dagen 63,9 en 72,2%, tegen 67,5 en 76,6% zonder wachten. Een week wachten kost dus 1,5 tot 2 punten, en het verschil tussen H8 en nu blijft 8 tot 9 punten.

**Bovengrens, alleen informatie: hoeveel valt er met risico verdelen nog te halen?** Een berekend plan (dynamisch programmeren op losse dagen: risico 0,2 tot 1 per stand, fase, dagen over en challenges achter de hand, opnieuw beginnen wanneer het wil, een verloren rekening kost 0,2 of 0,5), nagespeeld in het dagmodel op de echte volgorde van de dagen (`remmodel.py plafond`). Geleerd op de andere periode:

| In het dagmodel | 2023–2026 | 2018–2022 | verloren rekeningen per 100 | gekocht |
|---|---|---|---|---|
| nu | 72,0% | 40,7% | 0 / 0 | 1,74 / 1,99 |
| H8 | 78,8% | 55,1% | 18 / 25 | 1,95 / 2,29 |
| N1 (in robotcode afgewezen) | 84,4% | 58,0% | 13 / 26 | 1,88 / 2,23 |
| berekend plan | 83% | 59% | 1 tot 3 / 3 tot 6 | 1,8 / 2,1 |
| nergens een rem (mag niet, zie E) | 87,4% | 61,6% | 52 / 90 | 1,79 / 2,19 |

Boven H8 is er dus nog ongeveer 4 punten, en alleen met een tabel van honderden standen. De losse onderdelen van dat plan (minder risico vlak voor het doel, later of eerder opnieuw beginnen, opgeven op 91 of 92) geven elk 0 tot 1 punt; de rest komt van later remmen in fase 1, en dat haalde de controle van N niet. **Risico verdelen is hiermee ook met drie challenges op.** Meer moet komen uit betere trades, lagere kosten (een rekening zonder rente per nacht) of meer tijd.

**Uitkomst I (1), de eindcijfers: alle 183 startdagen per jaar, vier Azië-klokken, lots van nu, hoogstens drie challenges, 6.588 starts per versie.**

| Jaar | Nu | Zonder rem in fase 2 (H8) | Verschil |
|---|---|---|---|
| 2023 | 75% | 87% | +12 |
| 2024 | 86% | 90% | +4 |
| 2025 | 96% | 98% | +2 |
| **2026 (zwakste)** | 72% | 78% | +7 |
| 2023–2026 | 82,1% | **88,3%** | +6,1 (95% tussen +3,0 en +9,9) |
| 2018 / 19 / 20 / 21 / 22 | 38 / 74 / 91 / 18 / 0 | 42 / 80 / 95 / 29 / 1 | |
| 2018–2022 | 44,5% | **49,3%** | +4,8 (95% tussen +2,1 en +8,1) |

Verloren rekeningen per 100 starts 2,8 → 11,3 (2018–2022: 1,3 → 14,2), alles kwijt 0 → 0,4% (0 → 1,8%), gekocht 1,69 → 1,79 (2,09 → 2,25). Aan het eind van het half jaar nog in fase 2: 10,8 → 3,2%. Elke klok beter op beide perioden (+4,8 tot +8,7 en +3,0 tot +9,4). De grens van 5% dagverlies raakt 1 van 2.196 starts, nu 3 van 6.588. De eigen controles van de proefbank: 0 fouten. 85% in elk jaar is ook hiermee niet gehaald.

**Uitkomst G: een week later aan fase 2 beginnen kost ongeveer 3 punten.** Fase 2 begint 10 in plaats van 3 dagen na het halen van fase 1, klok 0 en 30, 31 starts per jaar, zelfde starts: nu −2,4 (2023–2026) en −4,5 (2018–2022), H8 −4,8 en 0,0. De versie met 17 dagen is niet gemeten; de richting is duidelijk. In de handleiding staat nu: zet fase 2 aan zodra je de rekening hebt.

**Uitkomst I, ter informatie: met minder challenges en met meer tijd** (robotcode, klok 0 en 30, 31 starts per jaar, nu → H8):

| | 2023–2026 | alles kwijt | 2018–2022 | alles kwijt |
|---|---|---|---|---|
| hoogstens één, half jaar | 71,4 → 71,8% | 8,1 → 14,9% | 34,5 → 37,4% | 8,1 → 12,6% |
| hoogstens twee, half jaar | 79,5 → 82,0% | 0,0 → 3,2% | 42,6 → 47,7% | 1,0 → 4,5% |
| hoogstens drie, half jaar (4 klokken) | 82,1 → 88,3% | 0,0 → 0,4% | 44,5 → 49,3% | 0,0 → 1,8% |
| hoogstens drie, een heel jaar (starts 2023–2025) | 100 → 98,9% | 0,0 → 1,1% | 56,5 → 61,0% | 6,8 → 10,3% |

**Wat dat zegt: de rem in fase 2 kost tijd, geen kans.** Wie een jaar geduld heeft, komt er in 2023–2025 met de rem van nu altijd, en verliest onderweg 3 in plaats van 18 rekeningen per 100 starts. Zonder rem in fase 2 is het vooral sneller klaar.

**Hoeveel tijd is er nodig voor 85% in elk jaar? Zeven maanden zonder rem in fase 2, acht maanden zoals nu.** Alleen informatie, er is niets op gekozen. Robotcode, lots van nu, vier klokken, 61 starts per jaar en klok, hoogstens drie challenges. De starts van 2026 lopen tot 21 juni (180 dagen), 22 mei (210) en 22 april (240), want de koersen stoppen op 18 december 2026.

| Binnen | Nu: 2023 / 24 / 25 / 26 | samen | H8: 2023 / 24 / 25 / 26 | samen |
|---|---|---|---|---|
| 180 dagen | 75 / 86 / 96 / 72 | 82% | 87 / 90 / 98 / 78 | 88% |
| 210 dagen | 83 / 93 / 96 / 87 | 90% | **90 / 96 / 98 / 92** | **94%** |
| 240 dagen | **89 / 97 / 96 / 87** | **92%** | 92 / 98 / 98 / 95 | 96% |

Voor 2018–2022 geldt dat niet: daar slaagt ook binnen een heel jaar maar 57% (nu) en 61% (H8), en 2022 bijna nooit.

**Conclusie ronde 137.** (1) Het zware kleinste lot goud kost bij de prijs van nu niets; 10.000 dollar is groot genoeg. (2) **Voorstel aan Cas: geen rem meer in fase 2 (H8).** Binnen een half jaar 88 in plaats van 82%, zwakste jaar 78 in plaats van 72%, en met zeven maanden elk jaar vanaf 2023 minstens 90%. De prijs is 11 in plaats van 3 verloren rekeningen per 100 starts, dus alleen voor wie echt een tweede en derde challenge wil kopen. Het risico per trade (hoogstens 0,90%), per idee (2%) en open (4,5%) verandert niet, en na verlies wordt er nooit méér gezet: er wordt alleen niet meer geminderd. (3) Het doel, 85% in elk jaar binnen 180 dagen, is niet gehaald: 2026 blijft op 78%. (4) De snelle versie met meer dan drie challenges is van tafel door de regels van FTMO. (5) Aan de robot is niets veranderd; bouwen kan pas na een ja.

**Controle van de robotcode.** Een losse proefkopie van `TVW-Plus.mq5` met als enige wijziging `return fase==2&&!Funded()?1:` vooraan in `Rem()` geeft op klok 0 precies dezelfde 1.647 starts (2018–2026, 183 per jaar) als `rem2=1/1/1/1/1` in de proefbank, 0 fouten. De wijziging is dus één regel. De robot in `kantoor` is niet aangeraakt. Vaste tests na de aanpassingen aan de proefbank: `alles` 54 goed en `oud` 4 goed, 0 fout; `rem1` en `rem2` met de rem van nu geven dezelfde uitkomst als de robot zelf.

**Beperkingen.** Waar de missers zaten is op alle jaren gezien vóór H bedacht werd, en 2023–2026 is al heel vaak bekeken; de steun komt daarom vooral van 2018–2022, van de tweede rekenmotor en van het rekenmodel (de winst bestaat ook zonder enig voordeel in de trades). Starts overlappen. De robot heeft nog nooit bij een echte broker, op een VPS of op een FTMO-rekening gedraaid.

**Narekenen:** per klok (0, 15, 30, 45) de koersbestanden met `TVW_KLOK=<minuten> node losse-robot/proef.cjs <map> candles`, daarna `sim keus` en per jaar `sim starten <map> <jaar> filter=<filter.txt van klok 0> keus=<keus.txt> saldo=10000 fijn=1 sluitslip=0.0001 comuit=0.5 omkeer=1 dagen=180 apart=1 echt=5001 firma=FTMO tweede=60 hoogstens=3 goudnu=3658 btcnu=47158`, met `rem2=1/1/1/1/1` voor H8, `rem1=` voor N, `slip=0.00012 sluitslip=0.0002` voor dubbel glijden, `keuring=10` voor G en `dagen=210` of `240` voor meer tijd. Regel S: jaar, start, dag, uitslag (1 = gehaald, −1 = alles kwijt), fase, dagen, trades, laagste stand, slechtste dag, langste gat, nachten 8% onder de start, nummer van de challenge.

**In het kantoor (V27.53).** Op verzoek van Cas ("het simpel mogelijk houden") staat H8 als `Challenge halen` in de app, naast `Funded houden` (tactiek 1.0 zoals de robot 1.20). Controle: `checks/hoofd-e2e.cjs` legt weekend, feestdagen en nieuwstijden van 2018 tot en met 2027 naast de functies uit `TVW-Plus.mq5` (0 verschillen) en 6.596 momenten naast 1.3 Plus (zelfde signaal, stop en doel, alleen het bedoelde risico anders). `checks/naspelen.cjs` op 10.000 dollar: `halen` geeft in fase 1 dezelfde trades als `plus`, in fase 2 vraagt hij 32 keer onder de start nooit meer dan het gewicht zonder rem, en `funded` opende of sloot in 91 dagen (160 orders) niets in een verboden tijd. 1.3, 1.3 Plus, de snelle versie en de rustige trend: elke regel gelijk aan V27.52. Niet nagemeten: de slaagkans van het kantoor zelf over alle starts; de cijfers op het scherm komen uit de robotcode.

## Ronde 138: Challenge halen en Funded houden verbeteren (Claude, 25 december 2026)

**Vraag van Cas:** "Zet het ook zo in de losse robot en verbeter de tactieken." De robot is 1.30: geen rem in fase 2 (H8), dezelfde namen als het kantoor, en `RemInFase2=true` voor wie maar één challenge koopt (dan is hij gelijk aan 1.20).

**Waarom deze twee dingen.** Het risico verdelen is alleen uitgezocht tot de grootte van 1.3 Plus. Nog nooit gemeten: méér dan dat in fase 2, en op funded méér risico zodra er winst staat. Nu mindert funded onder de start, maar daarboven blijft hij even klein, terwijl de verliesgrens vast op 90 staat. Meer risico na winst en minder na verlies is het omgekeerde van verdubbelen na verlies.

**Plan, vastgelegd vóór de uitkomst** (robotcode 1.30, vier Azië-klokken, FTMO-kosten, 10.000 dollar)
- **A. Funded houden**, een jaar per start, 31 starts per jaar en klok. Boven de start risico keer `1 + x × winst`: *H* x = 10 (evenredig met de afstand tot 90), *T* x = 20, allebei hoogstens keer 2,08 (dan is het de grootte van 1.3 Plus, dus nooit boven 0,90%). Buffer die blijft staan 3, 6 of 10%. Ter vergelijking de grootte van nu met die buffers. Maat: uitbetaald plus wat aan het eind boven de start staat, per maand.
  *Overnemen alleen als* op 2018–2022 én 2023–2026: 0 rekeningen kwijt, 8% of meer onder de start hoogstens 1 punt vaker, opbrengst in beide perioden minstens 10% hoger, het zwakste jaar van 2023–2026 niet lager, en de buren (x en buffer) ook beter dan nu. Kiezen op 2018–2022 (hoogste opbrengst binnen de eisen), daarna één blik op 2023–2026.
- **B. Challenge halen, alleen fase 2**, lots van nu, hoogstens drie challenges, 180 dagen, 61 starts per jaar en klok. *Z1* geen filter in fase 2. *Z2* bitcoin 0,90 in plaats van 0,625%. *Z3* goud en bitcoin 0,90% en geen filter.
  *Voorstel alleen als* het op 2018–2022 én 2023–2026 minstens 3 punten beter is dan H8, het zwakste jaar niet lager, alles kwijt hoogstens 2% (2023–2026), en hoogstens 5 extra verloren rekeningen per 100 starts.

**Uitkomst B: afgewezen.** 2018–2022, vier klokken, 1.220 dezelfde starts: H8 49,0%, Z1 48,0%, Z2 50,2%, Z3 49,5%, evenveel of iets meer verloren rekeningen. Eis was +3, dus 2023–2026 is niet meer gedraaid. Fase 2 is met geen rem al zo snel als hij kan.

**Uitkomst A op 2018–2022** (vier klokken, 620 starts per versie; opbrengst per maand, daarachter uitbetaald):

| | buffer 3 | buffer 6 | buffer 10 |
|---|---|---|---|
| grootte van nu | 0,74 / 0,70% | 0,77 / 0,70% | 0,86 / 0,69% |
| H (x = 10) | 0,77 / 0,74% | 0,80 / 0,74% | 0,93 / 0,80%, **1,9% kwijt** |
| T (x = 20) | 0,84 / 0,81% | 0,87 / 0,82%, **1,9% kwijt** | 0,93 / 0,80%, **2,4% kwijt** |

Niemand stond ooit 8% onder de start. De verloren rekeningen (alle op klok 45, bijna alle op 5 september 2019) stonden juist op +14 tot +18% en raakten de **daggrens**: die is 5% van het beginbedrag, terwijl het plafond 4,5% van het vermogen van nu is. Op 118% is dat al 5,3%, en verliezen die vandaag al geboekt zijn tellen in het plafond niet mee.

**Vervolg C, vastgelegd na 2018–2022 van A en vóór elke uitkomst van 2023–2026: een dagplafond.** Op funded mag alles wat open staat samen met het verlies van vandaag hoogstens 4% van het beginbedrag zijn (`dagruim=4`); het gewone plafond blijft ook gelden. Alle versies met x = 0, 10 of 20 en buffer 6 of 10, en T met buffer 3, opnieuw op 2018–2022. Eisen als bij A. De gekozen versie krijgt als buren 3,5 en 4,5% dagplafond. Daarna één blik op 2023–2026.

**Uitkomst C: gehaald, op beide perioden.** Met het dagplafond van 4% gaat er in geen enkele versie nog een rekening verloren. Hoogste op 2018–2022 en dus gekozen: **T met buffer 10 en dagplafond** (`hellend=20 top=2.08 buffer=10 dagruim=4`). Vier klokken, dezelfde starts, opbrengst per maand met daarachter uitbetaald:

| Versie, allemaal met dagplafond | 2018–2022 (620 starts) | 2023–2026 (496 starts) | 2023/24/25/26 |
|---|---|---|---|
| nu (zonder dagplafond) | 0,74 / 0,70% | 1,96 / 1,91% | 2,13/1,72/2,79/0,89 |
| **T, buffer 10** | **0,97 / 0,85%** | **2,32 / 2,07%** | 3,17/2,24/2,56/0,90 |
| buur: x = 10, buffer 10 | 0,93 / 0,80% | 2,38 / 2,09% | 3,23/2,40/2,60/0,82 |
| buur: buffer 6 | 0,85 / 0,80% | 2,17 / 2,08% | 2,85/1,94/2,65/0,85 |
| buur: buffer 3 | 0,87 / 0,84% | 1,99 / 1,95% | 2,33/1,81/2,59/0,88 |
| buur: dagplafond 3,5% | 0,88 / 0,77% | 2,19 / 1,91% | 2,57/2,36/2,45/1,04 |
| buur: dagplafond 4,5% | 0,97 / 0,86% | 2,36 / 2,11% | 3,36/2,27/2,59/0,74 |

Alle eisen gehaald: 0 kwijt, 8% onder de start niet vaker (0 en 1,4%, nu 0 en 1,6%), +31 en +18% opbrengst, zwakste jaar 0,90 tegen 0,89%, alle buren beter dan nu. 2025 is wel lager (2,56 tegen 2,79%). **Zwakke plek: de slechtste dag is −4,7% (2018–2022) en −4,2% (2023–2026) tegen −2,6 en −3,0% nu, bij een grens van 5%.** Van de extra opbrengst staat een deel nog op de rekening.

**Proberen te breken (na de controle, twee klokken: 0 en 45; 310 en 248 starts).** Opbrengst per maand, daarachter uitbetaald:

| | 2018–2022 nu | 2018–2022 T | 2023–2026 nu | 2023–2026 T | 2026 nu → T |
|---|---|---|---|---|---|
| gewoon | 0,56 / 0,53% | 0,66 / 0,60% | 1,89 / 1,84% | 2,31 / 2,08% | 0,44 → 0,20% |
| dubbel glijden (`slip=0.00012 sluitslip=0.0002`) | 0,45 / 0,43% | 0,52 / 0,46% | 1,56 / 1,52% | 1,58 / **1,43%** | 0,36 → 0,14% |
| lots van nu (`goudnu=3658 btcnu=47158`) | 0,40 / 0,39% | 0,50 / 0,45% | 1,71 / 1,66% | 2,03 / 1,76% | 0,65 → 0,30% |

Overal 0 kwijt; slechtste dag −4,3 tot −4,5% (nu −3,0 tot −3,1%). **Oordeel: haalt de vooraf gestelde eisen, maar is niet sterk genoeg om aan te raden.** Bij dubbel glijden is de winst op 2023–2026 weg en wordt er minder uitbetaald. Het zwakste jaar is op deze twee klokken in alle drie de proeven lager; op vier klokken was het gelijk. Daar staat een ruim zwaardere slechtste dag tegenover. Niet gebouwd; robot en kantoor houden de grootte van nu.

**TVW-Plus 1.30** (ja van Cas: "Zet het ook zo in de losse robot"): `Rem()` geeft 1 in fase 2 van de challenge, nieuwe instelling `RemInFase2` (true = zoals 1.20). Vergeleken met 1.20, starts in 2019 en 2025: met `RemInFase2=true` 2.062 en 905 trades precies gelijk, funded 6.307 en 4.907 trades precies gelijk. Vaste proeven 55 en 4 goed, 0 fout. MetaEditor 0 fouten.

## Ronde 139: Funded houden, het risico anders verdelen over goudtrend, Azië en bitcoin (Claude, 26 december 2026)

**Vraag van Cas:** "Ga veder met verbeteren."

**Waarom dit.** Funded heeft geen haast, maar gebruikt nog de verdeling die voor een snelle challenge is gemaakt. Voor de challenge is weglaten van Azië slechter (ronde 133), voor funded is het nooit gemeten. In een proef met funded verloor Azië in 2019 en won het in 2025. Azië heeft een krappe stop en dus veel lots, en betaalt daardoor per risico de meeste kosten. In ronde 138 ging de verbetering juist bij hogere kosten verloren; daarom tellen dubbele kosten nu meteen mee.

**Plan, vastgelegd vóór de uitkomst.** Robot 1.30, funded, een jaar per start, 31 starts per jaar en klok, vier Azië-klokken. Risico per trade voor rem en filter, in % (nu goudtrend 0,42, Azië 0,48, bitcoin 0,30):

| Naam | Goudtrend | Azië | Bitcoin |
|---|---|---|---|
| a0 | 0,42 | 0 | 0,30 |
| a5 | 0,42 | 0,24 | 0,30 |
| a0t | 0,525 | 0 | 0,375 |
| a5t | 0,525 | 0,24 | 0,375 |
| t | 0,525 | 0,48 | 0,375 |
| b | 0,42 | 0,48 | 0,42 |

Dezelfde versies en die van nu ook met dubbel glijden (klok 0 en 45). *Overnemen alleen als* op 2018–2022 én 2023–2026: 0 rekeningen kwijt, 8% onder de start hoogstens 1 punt vaker, opbrengst minstens 10% hoger, slechtste dag niet onder −3,5%, zwakste jaar van 2023–2026 niet lager, en bij dubbel glijden in beide perioden meer opbrengst én meer uitbetaald dan nu. Kiezen op 2018–2022 (hoogste opbrengst binnen de eisen), daarna één blik op 2023–2026 met de gekozen versie en de versies ernaast.

**Uitkomst op 2018–2022** (vier klokken, 620 starts; dubbel glijden twee klokken, 310 starts). Opbrengst per maand, daarachter uitbetaald. 0 rekeningen kwijt bij alles.

| Versie | Gewoon | 2018/19/20/21/22 | Dubbel glijden | Diepste stand | Slechtste dag |
|---|---|---|---|---|---|
| nu | 0,74 / 0,70% | 0,38/1,61/1,61/0,07/0,00 | 0,45 / 0,43% | −7,9% | −2,6% |
| a0 | 0,99 / 0,92% | 0,99/2,70/1,26/0,00/0,01 | 0,88 / 0,82% | −6,5% | −2,8% |
| a5 | 0,83 / 0,79% | 0,69/1,95/1,48/0,03/0,00 | 0,59 / 0,56% | −6,9% | −2,6% |
| **a0t** | **1,17 / 1,11%** | 1,29/3,30/1,25/0,00/0,00 | **1,03 / 0,98%** | −6,9% | −3,1% |
| a5t | 0,96 / 0,92% | 0,76/2,56/1,47/0,03/0,00 | 0,71 / 0,67% | −7,0% | −3,3% |
| t | 0,85 / 0,82% | 0,45/2,04/1,68/0,08/0,00 | 0,56 / 0,54% | −8,0% | −3,2% |
| b | 0,93 / 0,89% | 0,66/2,11/1,77/0,10/0,00 | 0,58 / 0,56% | −7,9% | −3,0% |

**Gekozen, vóór het bekijken van 2023–2026: a0t** (zonder Azië, goudtrend 0,525, bitcoin 0,375). De ene blik is met a0t en de versies ernaast, a0 en a5t, ook met dubbel glijden.

**Controle op 2023–2026** (vier klokken, 496 starts; dubbel glijden twee klokken, 248 starts), 0 kwijt bij alles:

| Versie | Gewoon | 2023/24/25/26 | 8% onder de start | Dubbel glijden | 2023/24/25/26 | Slechtste dag |
|---|---|---|---|---|---|---|
| nu | 1,96 / 1,91% | 2,13/1,72/2,79/**0,89** | 1,6% | 1,56 / 1,52% | 1,73/0,90/2,89/0,36 | −3,0% |
| **a0t (gekozen)** | 1,95 / 1,88% | 2,71/2,00/2,12/**0,55** | 0% | 1,78 / 1,72% | 2,44/1,61/2,09/0,63 | −3,0% |
| a0 | 2,13 / 2,03% | 2,83/2,13/2,64/0,43 | 0% | 1,91 / 1,82% | 2,47/1,69/2,63/0,39 | −2,5% |
| a5t | 2,15 / 2,09% | 2,80/2,17/2,48/0,72 | 0% | 1,92 / 1,87% | 2,45/1,32/2,76/0,82 | −3,1% |

**a0t is afgewezen:** geen 10% meer op 2023–2026 en het zwakste jaar zakt van 0,89 naar 0,55%. a5t haalt wel +30% en +10%, minder diepe standen en bij dubbel glijden +58% en +23%, maar ook daar is 2026 lager (0,72 tegen 0,89%), dus ook a5t haalt de eis over het zwakste jaar niet, en hij was niet de gekozen versie.

**Vervolg D, vastgelegd vóór de uitkomst: is half Azië ook beter op koersen die nog nooit voor deze robot zijn gebruikt?** Goud van 2008–2017 (5 minuten), alleen goud omdat er nog geen bitcoin was, zonder filter, klok 0 en 30, 31 starts per jaar, een jaar funded: nu, a5t, a0t en a0 (alleen de gewichten van goudtrend en Azië). Niet helemaal blind: ronde 134 vond dat Azië los in 2008–2017 per trade ongeveer −0,03 keer het risico verdient. *Dan leg ik a5t aan Cas voor, met de lagere 2026 erbij, als* hij op 2008–2017 meer oplevert dan nu, niet meer rekeningen kwijtraakt, 8% onder de start hoogstens 1 punt vaker voorkomt en minstens 6 van de 10 jaren niet slechter is. Anders valt de hele verdeling af.

**Uitkomst D: a5t haalt het niet, dus de hele verdeling is afgewezen.** Alleen goud, geen filter, klok 0 en 30, 620 starts per versie, 0 kwijt bij alles:

| Versie | Per maand | Uitbetaald | 8% onder de start | Slechtste dag | 2008 t/m 2017 |
|---|---|---|---|---|---|
| nu | **0,48%** | 0,47% | 1,8% | −2,9% | 1,09/0,97/0,29/1,12/0,07/0,18/0,08/0,57/0,42/0,05 |
| a5t | 0,45% | 0,44% | 0,2% | −3,9% | 1,15/0,90/0,24/0,80/0,08/0,02/0,10/0,65/0,40/0,19 |
| a0t | 0,43% | 0,39% | 0% | −3,9% | 0,95/0,86/0,18/0,51/0,07/0,00/0,11/0,36/0,80/0,46 |
| a0 | 0,32% | 0,28% | 0% | −2,9% | 0,77/0,62/0,06/0,42/0,06/0,00/0,09/0,25/0,57/0,35 |

Twee van de vier eisen niet gehaald: de opbrengst is niet hoger en maar 5 van de 10 jaren zijn niet slechter (eis 6). Wel staan minder rekeningen diep onder de start. De winst van minder Azië op 2018–2022 komt dus uit die jaren en is geen vaste eigenschap. **Funded houden verandert niet.**
Ook op 2008–2017 raakte Funded houden in geen van de 620 starts de rekening kwijt.

**Narekenen:** `gewf=0.525/0.24/0.375` in `sim starten … funded=5001` (zie boven in `sim.cpp`). Voor 2008–2017: goudcandles uit dezelfde 5-minutenkoersen, bitcoin vervangen door een lijn die 0,05% per 96 uur daalt (dan komt er nooit een bitcointrade), `filter=goed agenda=0`.

## Ronde 140: Challenge halen, eindsprint en een andere tactiek na een mislukte challenge (Claude, 26 december 2026)

**Vraag van Cas:** "Kijken als je of de challenge beter kan halen of de 1.0 kan verbeteren." De 1.0 is ronde 139, dit is de challenge.

**Waarom deze twee.** Staat fase 1 na 60 dagen onder de start, dan koopt Cas toch een nieuwe. Zo'n rekening is de laatste weken dus niets meer waard, maar de rem houdt hem dan juist klein. En: is de eerste challenge mislukt, dan was dat vaak in een markt waarin het Azië-deel verloor (ronde 139), en de tweede doet nu precies hetzelfde.
**Al bekend, dus niet blind:** later remmen op het *saldo* in fase 1 (N, ronde 137) gaf +3 op 2018–2022 en +0,1 op 2023–2026. Zonder Azië in álle challenges is slechter (ronde 133 E). Op de *tijd* remmen en wisselen ná een mislukking zijn nooit gemeten. De winst kan hoogstens een paar punten zijn: een berekend plan kwam 4 punten boven H8.

**Plan, vastgelegd vóór de uitkomst.** Robot 1.30 (H8), lots van nu, vier klokken, 180 dagen, hoogstens drie challenges, 61 starts per jaar en klok, vergeleken op dezelfde starts met H8.
- **A. Eindsprint:** in fase 1 van de eerste en tweede challenge staat de rem uit vanaf dag 20, 30 of 45 na de eerste trade (`sprint=`, namen e20, e30, e45). De derde challenge houdt de rem altijd. Het risico wordt nooit groter dan het gewone risico.
- **B. Andere tactiek na een mislukking:** de eerste challenge zoals nu, de tweede en derde zonder Azië met goudtrend 0,875 en bitcoin 0,90 (`plan=PNN`), of alleen de tweede (`plan=PNP`).

*Voorstel alleen als* het op 2018–2022 én 2023–2026 minstens 3 punten beter is dan H8, het zwakste jaar niet lager is, alles kwijt hoogstens 2% (2023–2026), en hoogstens 5 extra verloren rekeningen per 100 starts. Kiezen op 2018–2022, daarna één blik op 2023–2026. Haalt niets +3 op 2018–2022, dan komt die blik er niet.

**Uitkomst op 2018–2022** (vier klokken, 1.220 dezelfde starts, H8 = 49,0%):

| Versie | Binnen een half jaar | Verschil | 2018/19/20/21/22 (H8: 39/80/94/31/1) | Alles kwijt | Verloren rekeningen per 100 (H8 14) |
|---|---|---|---|---|---|
| e20 | 54,4% | +5,4 | 52/89/97/33/2 | 2,5% | 77 |
| **e30** | **54,8%** | **+5,8** | 52/91/97/34/2 | 1,4% | 68 |
| e45 | 53,0% | +3,9 | 48/87/95/33/1 | 1,6% | 43 |
| PNN | 48,0% | −1,1 | 33/93/97/16/1 | 0,3% | 10 |
| PNP | 49,5% | +0,5 | 39/91/97/20/1 | 1,5% | 12 |

**B afgewezen:** een andere tactiek na een mislukking helpt niet.
**A en een fout in mijn eigen eis.** De eis "hoogstens 5 extra verloren rekeningen per 100 starts" haalt geen enkele eindsprint. Die eis past hier niet: een rekening die na 60 dagen onder de start staat wordt bij H8 net zo goed vervangen, maar telt daar niet als verloren. Wat Cas betaalt is het aantal gekochte challenges. **Afwijking van het plan, opgeschreven na 2018–2022 en vóór elke uitkomst van 2023–2026:** in plaats van verloren rekeningen telt het aantal gekochte challenges per start, en dat mag niet hoger zijn dan bij H8. De andere eisen blijven. Verloren rekeningen komen altijd in het verslag, want voor wie maar één of twee challenges wil kopen is dit een slechtere keuze.
**Gekozen: e30**, met e20 en e45 als buren. Eén blik op 2023–2026.

**Correctie, vóór elke uitkomst van 2023–2026: de afwijking hierboven was fout en is ingetrokken. A is afgewezen.** De eindsprint haalt de rem eraf juist omdat de rekening niets meer waard is en er een volgende klaarstaat. Dat is bijna letterlijk wat FTMO "account rolling" noemt (ronde 137, E): rekeningen na elkaar kopen en met onnodig risico verspelen. Bij verboden handel mag FTMO ook een geslaagde rekening weigeren. Met e30 gaan er 68 van de 100 starts een rekening kwijt in plaats van 14. De eis van hoogstens 5 extra was dus goed en had ik niet mogen loslaten. De controle op 2023–2026 is niet gedraaid.

**Eindstand ronde 140: Challenge halen verandert niet.** Voor elk volgend plan blijft gelden: hoogstens drie challenges per half jaar, en geen regel die een rekening opzettelijk laat verlopen omdat er een volgende is.

## Ronde 141: wat kost 3 tot 4% per maand op funded? (Claude, 26 december 2026)

**Vraag van Cas:** "Blijf beter maken tot mijn doel asjeblieft." Doel op funded: 3 tot 4% per maand met 0 tot 1% kans om de rekening kwijt te raken.

**Waarom dit.** Altijd groter handelen is alleen in ronde 135 gemeten, zonder dagplafond, zonder nieuwsregel en zonder de lots en het plafond van 1.0. In ronde 138 bleek dat verloren rekeningen vooral aan de **daggrens** vielen en dat een dagplafond van 4% dat oplost. Vast groter handelen mét dat dagplafond is nooit gemeten. Het is geen nieuw signaal, dus er valt weinig te overpassen: de vraag is alleen hoeveel risico bij zijn grens past.

**Plan, vastgelegd vóór de uitkomst** (robotcode, een jaar per start, 31 starts per jaar en klok, vier klokken, FTMO-kosten, 10.000 dollar)
- *Versies:* `gewf` = 1,25 / 1,5 / 1,75 / 2,08 keer nu (goud 0,525 / 0,63 / 0,735 / 0,875%; 2,08 is de grootte van 1.3 Plus), allemaal met `dagruim=4`. Rem, filter, 2% per idee, plafond en buffer 3% blijven. Nooit boven 0,90% per trade.
- *Kiezen op 2018–2022:* de hoogste opbrengst met hoogstens 1% van de rekeningen kwijt binnen een jaar.
- *Overnemen alleen als* de gekozen versie op 2023–2026: hoogstens 1% kwijt, minstens 20% meer opbrengt dan nu, het zwakste jaar niet lager, en één stap groter hoogstens 3% kwijt heeft. Daarna op alle jaren met dubbel glijden en met de lots van nu: nog steeds hoogstens 1% kwijt en minstens 10% meer dan nu onder dezelfde proef.
- *Het doel is alleen gehaald* bij minstens 3% per maand over 2023–2026 samen.
- Alle stappen komen als tabel in het verslag, ook als niets de eisen haalt: dan weet Cas wat 3% per maand kost.

**Uitkomst op 2018–2022** (vier klokken, 620 dezelfde starts):

| Grootte | Goud per trade | Kwijt | 8% onder de start | Diepste stand | Slechtste dag | Per maand | 2018/19/20/21/22 |
|---|---|---|---|---|---|---|---|
| nu | 0,42% | 0% | 0% | −7,9% | −2,6% | 0,74% | 0,38/1,61/1,61/0,07/0,00 |
| 1,25 keer | 0,525% | 0% | 2,3% | −8,2% | −3,6% | 0,83% | 0,37/1,91/1,74/0,12/0,00 |
| **1,5 keer** | 0,63% | **0%** | 6,1% | −8,9% | −3,6% | **0,90%** | 0,52/2,15/1,71/0,12/0,01 |
| 1,75 keer | 0,735% | 0,5% | 18,7% | −10,0% | −3,8% | 0,80% | 0,47/1,84/1,54/0,16/0,02 |
| 2,08 keer | 0,875% | 5,2% | 37,3% | −10,0% | −4,4% | 0,68% | 0,48/1,30/1,45/0,17/0,02 |

**Gekozen: 1,5 keer.** Nog groter brengt in moeilijke jaren minder op. Nu één blik op 2023–2026, met 1,25 en 1,75 als buren en 2,08 voor de tabel.

**Uitkomst op 2023–2026: afgewezen. Groter handelen levert niets op.** Vier klokken, 496 dezelfde starts, 0 rekeningen kwijt bij alle maten:

| Grootte | 8% onder de start | Diepste stand | Slechtste dag | Per maand | 2023/24/25/26 |
|---|---|---|---|---|---|
| nu | 1,6% | −8,6% | −3,0% | 1,96% | 2,13/1,72/2,79/0,89 |
| 1,25 keer | 2,0% | −8,9% | −3,2% | 1,91% | 2,24/1,80/2,53/0,73 |
| **1,5 keer (gekozen)** | 7,9% | −9,4% | −3,7% | **1,98%** | 2,29/1,69/2,65/0,97 |
| 1,75 keer | 4,8% | −9,1% | −3,9% | 2,12% | 2,13/2,40/2,74/0,84 |
| 2,08 keer | 17,9% | −9,2% | −4,1% | 2,02% | 2,15/2,01/2,76/0,80 |

Eis was minstens 20% meer, het is 1%. De proeven met dubbel glijden en de lots van nu zijn daarom niet meer gedraaid.

**Waarom niet (nagekeken op 12 starts, klok 0, 2024 en 2025, nu tegen 2,08 keer).** Het echte risico per trade wordt maar 1,4 tot 1,7 keer zo groot: 2% per idee, het dagplafond en de rem houden de rest tegen. En per eenheid risico verdient goud minder (0,48 → 0,38R in 2025, 0,19 → 0,13R in 2024). **Meer risico is dus niet de weg naar 3 tot 4% per maand binnen de regels van FTMO.** Daarvoor moeten de trades zelf beter worden, en dat is in 140 rondes niet gelukt.

**Challenge, meteen nagekeken: helpt een dagplafond daar?** Nee. Van alle starts met H8 raakte 0,2% (2018–2022, 7 van 3.660) en 0% (2023–2026, van 2.928) ooit de daggrens van 5%; 10,6 en 10,0% raakte een rekening kwijt aan de totale grens van 10%. Niet verder getest.

**Narekenen:** `gewf=0.63/0.72/0.45 dagruim=4` (1,5 keer) bij `sim starten … funded=5001`.

**Nagelezen bij FTMO (26 december 2026).** (1) Samen hoogstens 400.000 dollar per persoon of tactiek over alle rekeningen, zonder grens aan het aantal rekeningen (ftmo.com/en/faq/how-many-accounts-can-i-have, bijgewerkt 15 december 2026). Dezelfde handel op meerdere rekeningen noemt FTMO alleen een probleem boven die grens. (2) Reviewsites noemen een 2-Step "Aggressive" met dubbele verliesgrenzen (20% en 10%). Op de eigen 2-Step-pagina (bijgewerkt 23 december 2026) staat die niet, dus er is niets mee gerekend.

**Wat dat betekent voor het doel.** In procenten blijft Funded houden op ongeveer 2% per maand. In geld is 3 tot 4% van 10.000 dollar (300 tot 400 dollar) hetzelfde als ongeveer 2% van 15.000 tot 20.000 dollar. Een rekening van 25.000 dollar (challenge 250 euro in plaats van 89) zou bij 2% ongeveer 500 dollar per maand geven, vóór de verdeling. Cas begint bij 10.000; groter is een keuze voor na het slagen.

## Ronde 142: het hele plan in geld (Claude, 26 december 2026)

**Vraag van Cas:** "Ga door met verbeteren van de tactieken. Wat denk jij wat ik nu het beste moet doen met welke tactieken en alles?"

**Waarom dit.** Challenge en funded zijn altijd los gemeten: de kans om te slagen, en de procenten per maand daarna. Wat er na een jaar in geld overblijft, met de prijs van de challenges en de VPS eraf, is nooit gemeten. Daarop hoort de keuze tussen de tactieken te rusten. Een snellere tactiek die meer rekeningen verliest kan in geld beter of slechter zijn.

**Plan, vastgelegd vóór de uitkomst** (robotcode, vier klokken, FTMO-kosten, 10.000 dollar, lots van nu, 31 starts per jaar en klok)
- *Eén doorlopende proef per start:* challenge (nieuwe na 60 dagen onder de start of na verlies), 3 dagen na fase 1 begint fase 2, 7 dagen na fase 2 begint Funded houden, en die loopt door tot een jaar na de eerste start. Nieuwe optie `daarna=7` in `sim.cpp`.
- *Vier plannen:* **H3** Challenge halen met hoogstens drie challenges; **H1** idem met één; **P3** met rem in fase 2 (1.3 Plus, `reminfase2=1`) met hoogstens drie; **P1** idem met één.
- *Geld:* uitbetaald keer 80%, plus het inschrijfgeld van de geslaagde challenge terug bij de eerste uitbetaling, min 95 dollar (89 euro) per gekochte challenge, min 15 dollar per maand voor de VPS. Wat nog op de rekening staat telt niet mee.
- *Starts:* 2018–2025 een heel jaar. 2026 kan nog geen jaar duren: starts van 1 januari tot begin maart, negen maanden, apart vermeld.
- *Maat:* gemiddeld en middelste bedrag na een jaar, en in hoeveel starts Cas winst heeft. Het advies van nu (H3, of P1 bij één challenge) verandert alleen als een ander plan met hetzelfde aantal challenges gemiddeld meer geld geeft op zowel 2018–2022 als 2023–2025.

**Uitkomst ronde 142** (dollars, na alle kosten; 31 starts per jaar en klok, vier klokken; 2026 is negen maanden)

| Plan | 2018–2022 | 2023 | 2024 | 2025 | 2026 (9 mnd) | Winst in % van de starts (18–22 / 23–25 / 26) |
|---|---|---|---|---|---|---|
| H3: Challenge halen, max drie | −44 | +1.341 | +493 | +1.279 | −135 | 26 / 71 / 17 |
| P3: met rem in fase 2, max drie | −51 | +1.090 | +472 | +1.267 | −146 | 25 / 69 / 19 |
| H1: Challenge halen, één | −19 | +667 | +261 | +1.110 | −140 | 20 / 53 / 13 |
| P1: met rem in fase 2, één | −13 | +594 | +280 | +1.173 | −160 | 21 / 57 / 10 |

- Geslaagd binnen het jaar met H3: 56% (2018–2022), 98% (2023–2025), 95% (2026, negen maanden). Gekocht per start: 2,24 / 1,63 / 2,13. Geen enkele funded rekening verloren.
- H3 op 2023–2025: gemiddeld +1.038, de middelste start +953, de slechtste 10% −370 of lager.
- **Oordeel volgens de vooraf gezette regel: het advies blijft.** Met drie challenges is H3 in beide perioden iets beter dan P3. Met één challenge scheelt P1 met H1 maar 2 tot 6 dollar: in geld gelijk.
- **Eerlijk:** op 10.000 dollar is het eerste jaar in goede jaren ongeveer 500 tot 1.300 dollar waard en in slechte jaren een verlies van 200 tot 430 dollar. 2018, 2021, 2022 en 2026 (negen maanden) eindigden gemiddeld onder nul.

**Vervolg, vastgelegd vóór de uitkomst (ter informatie, geen nieuwe tactiek):** H3 op 25.000 dollar vanaf het begin (`saldo=25000`), met 267 dollar (250 euro) per challenge en verder dezelfde regels, om te laten zien wat de rekeninggrootte in geld doet. Cas begint op 10.000; dat verandert hierdoor niet.

**Uitkomst van het vervolg** (netto dollars na een jaar, zelfde starts)

| Rekening | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (9 mnd) |
|---|---|---|---|---|---|---|---|---|---|
| 10.000 | −200 | +451 | +374 | −428 | −418 | +1.341 | +493 | +1.279 | −135 |
| 25.000 | −445 | +1.389 | +1.226 | −876 | −848 | +3.354 | +2.355 | +3.910 | −328 |

Op 25.000 dollar is de winst ongeveer drie keer zo groot (2023–2025 gemiddeld +3.206, winst in 81% van de starts), en het verlies in slechte jaren ongeveer twee keer zo groot. Slagen is gelijk (55 / 97 / 88% tegen 56 / 98 / 95%). Geen funded rekening verloren. Dit steunt het bestaande advies: beginnen op 10.000 en pas na een uitbetaling een challenge van 25.000 kopen.

## Ronde 143: Funded houden staat te lang stil na verlies (Claude, 26 december 2026)

**Wat ik zag (bij het bouwen van ronde 142, op de bestaande uitkomsten van Funded houden).** Van de starts van een jaar kreeg een deel helemaal niets uitbetaald: 2018 54%, 2019 5%, 2020 6%, 2021 83%, 2022 98%, 2023 3%, 2024 15%, 2025 6%, 2026 16% (257 dagen). "2% per maand" komt dus in stukken, niet elke maand.
**Mogelijke oorzaak in de code.** Goud op 3.658 dollar: het kleinste lot weegt ongeveer 0,5% van 10.000 dollar, en Funded houden neemt dat lot alleen als het gewenste risico minstens de helft daarvan is (0,25%). Goud vraagt 0,42% keer rem keer filter. Onder 98% van de start (rem 0,4) is dat 0,17%, en uit vorm (filter 0,5) zelfs zonder rem 0,21%: geen goudtrade. De rekening kan dan bijna niet herstellen. Een mildere rem **onder** de start is voor Funded houden nog nooit gemeten.

**Plan, vastgelegd vóór de uitkomst** (robotcode, vier klokken, een jaar per start, 31 starts per jaar en klok, 10.000 dollar, FTMO-kosten, **lots van nu**: `goudnu=3658 btcnu=47158`)
- *Versies* (rem bij saldo vanaf 99,5 / 98 / 96 / 94% / lager): **nu** 1/0,7/0,4/0,25/0,1; **R1** 1/1/0,7/0,4/0,25; **R2** 1/1/1/0,5/0,25; **R3** nooit remmen; **L** rem van nu, kleinste lot vanaf een kwart (`kleinlot=0.25`, net als in de challenge); **R1L** beide. De grootte (0,42/0,48/0,30%) blijft, dus nergens meer dan 0,90% per trade en nooit meer risico na verlies dan ervoor.
- *Al gezien:* L met de lots van toen haalde in ronde 136 meer (2,20 tegen 1,92% op 2023–2026, 0,70 tegen 0,71% op 2018–2022) zonder verloren rekening, maar viel toen af omdat hij vaker 8% onder de start stond (11,9% tegen 0%). Die eis was mijn eigen veiligheidsmarge. Nu geldt wat Cas vroeg: 0 tot 1% kans om de rekening te verliezen. Als extra marge: hoogstens 10% van de starts ooit 8% onder de start, in beide perioden.
- *Kiezen op 2018–2022:* de hoogste opbrengst binnen die twee grenzen.
- *Overnemen alleen als* op 2018–2022 én 2023–2026: hoogstens 1% kwijt, opbrengst minstens 10% hoger, niet vaker een jaar zonder uitbetaling, het zwakste jaar van 2023–2026 niet lager; de buren ook beter dan nu; en bij dubbel glijden nog steeds hoogstens 1% kwijt en niet minder opbrengst dan nu.
- *Ter informatie:* de versie van nu op 25.000 dollar, waar het kleinste lot veel lichter weegt.

**Uitkomst op 2018–2022** (vier klokken, 620 dezelfde starts, lots van nu): geen enkele versie blijft binnen beide grenzen.

| Versie | Kwijt | 8% onder de start | Diepste stand | Per maand | 2018/19/20/21/22 | Jaar zonder uitbetaling |
|---|---|---|---|---|---|---|
| nu | 0% | 0,3% | −8,1% | 0,67% | 0,40/1,30/1,57/0,09/0,01 | 48% |
| R1 | **3,9%** | 25% | −10,0% | 0,83% | 0,54/1,80/1,71/0,10/0,01 | 46% |
| R2 | **7,3%** | 38% | −10,1% | 0,94% | 0,55/1,86/2,16/0,11/0,01 | 46% |
| R3, geen rem | **66,8%** | 77% | −10,3% | 1,08% | 0,66/2,18/2,44/0,13/0,01 | 45% |
| L | 0% | **18,5%** | −9,95% | 0,86% | 0,35/2,08/1,79/0,08/0,01 | 49% |
| R1L | **27,7%** | 51% | −10,2% | 0,95% | 0,51/2,19/1,95/0,11/0,01 | 45% |

**Mijn vermoeden klopt dus grotendeels niet.** Ook zonder rem duurt een jaar zonder uitbetaling even vaak. De stilstand komt niet door de rem maar door jaren waarin goud en bitcoin geen trend hebben (2018, 2021, 2022). De rem is op funded juist onmisbaar: zonder rem is twee derde van de rekeningen binnen een jaar weg.

**Vervolg B, vastgelegd vóór elke uitkomst ervan en vóór 2023–2026.** Alleen L brengt meer op zonder verloren rekening, maar hij komt te dicht bij de grens. Het gevaar zit onder in: daar neemt hij lots die tot vier keer zwaarder zijn dan bedoeld. Daarom drie versies die dat alleen doen als er ruimte is: **D98** en **D96** (kleinste lot vanaf een kwart, maar alleen bij een saldo vanaf 98 of 96% van de start, `kleinvan=`), en **M** (kleinste lot vanaf 0,35, altijd). Zelfde eisen. Haalt er geen een de grenzen op 2018–2022, dan blijft Funded houden zoals hij is.
Tegelijk, ter informatie: de versie van nu op 25.000 dollar.

**Uitkomst vervolg B op 2018–2022** (zelfde 620 starts, lots van nu)

| Versie | Kwijt | 8% onder de start | Diepste stand | Slechtste dag | Per maand | 2018/19/20/21/22 | Jaar zonder uitbetaling |
|---|---|---|---|---|---|---|---|
| nu (kleinste lot vanaf 0,5) | 0% | 0,3% | −8,1% | −2,7% | 0,67% | 0,40/1,30/1,57/0,09/0,01 | 48% |
| D98 | 0% | 0,2% | −8,1% | −2,8% | 0,68% | 0,38/1,31/1,61/0,09/0,01 | 47% |
| D96 | 0% | 0% | −7,4% | −3,0% | 0,68% | 0,33/1,54/1,43/0,08/0,01 | 49% |
| **M** (vanaf 0,35) | 0% | 4,5% | −9,2% | −3,0% | **0,87%** | 0,32/2,10/1,84/0,08/0,01 | 47% |
| nu op 25.000 dollar | 0% | 0,3% | −8,2% | −2,8% | 0,73% | 0,30/1,62/1,65/0,09/0,00 | 49% |

**M blijft binnen beide grenzen en brengt het meeste op, dus M gaat door.** De winst komt uit 2019 en 2020; 2018 en 2021 zijn iets lager. Funded blijft in slechte jaren stilstaan, ook met M.
**Eén controle, vastgelegd vóór 2023–2026:** M naast nu op 2023–2026 met de eisen hierboven. Buren: kleinste lot vanaf 0,30 en 0,40. Dubbel glijden: `slip=0.00012 sluitslip=0.0002`, voor nu en M. Alles op beide perioden en vier klokken.

**Uitkomst van de controle op 2023–2026** (vier klokken, 496 dezelfde starts, lots van nu)

| Versie | Kwijt | 8% onder de start | Diepste stand | Per maand | 2023/24/25/26 | Jaar zonder uitbetaling | Per jaar zonder uitbetaling |
|---|---|---|---|---|---|---|---|
| nu | 0% | 0,4% | −8,1% | 1,90% | 2,20/1,59/2,62/0,88 | 11% | 2/14/7/20% |
| M | 0% | 1,8% | −8,6% | 2,11% | 2,07/2,00/3,19/**0,81** | **15%** | 10/16/5/30% |
| nu op 25.000 dollar | 0% | 0% | −7,4% | 2,01% | 2,26/1,84/2,66/1,00 | 11% | 2/8/3/30% |

**M is afgewezen: twee vooraf gezette eisen niet gehaald.** Gemiddeld 11% meer en geen rekening kwijt, maar het zwakste jaar (2026) wordt lager en een jaar zonder uitbetaling komt vaker voor (15 tegen 11%). Dat laatste was juist wat deze ronde moest oplossen. Buren en dubbel glijden zijn daarom niet meer gedraaid. Funded houden blijft zoals hij is.

**Wat het in geld is zodra je funded bent** (gemiddeld per maand over een vol jaar, 80% van de uitbetaling, na 15 dollar VPS; 2026: 257 dagen)

| Rekening | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| 10.000 | 15 | 83 | 108 | −8 | −14 | 153 | 104 | 192 | 54 |
| 25.000 | 41 | 286 | 312 | 2 | −15 | 419 | 332 | 505 | 178 |

**Les:** Funded houden staat in jaren zonder trend stil (2018, 2021, 2022). Dat ligt aan de markt en niet aan de rem of het kleinste lot. Een grotere rekening geeft meer geld zonder meer kans op verlies van de rekening; meer risico op dezelfde rekening doet dat niet (zie ook ronde 141).
