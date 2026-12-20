# Team van Wijk — aanvullende onderzoeksproeven

[Overdracht](../../Cas%20van%20Wijk/onderzoek/OVERDRACHT.md) · [eerste log](../../Cas%20van%20Wijk/onderzoek/Team-van-Wijk-onderzoek.md) · [vervolg t/m 75](../../Cas%20van%20Wijk/onderzoek/onderzoek-vanaf-33.md)

De branch is tussentijds opnieuw ingedeeld. Deze concepten blijven in de aangewezen onderzoeksmap, apart van de EA. De bestaande mappen en tactieken zijn ongemoeid gelaten. Cijfers steeds per startjaar 2023 / 2024 / 2025 / 2026 t/m 18 december. Gelijke 61 verspreide starts per jaar, beide fases samen in 90 dagen en minimaal vier feitelijke instapdagen per fase. De vensters overlappen sterk.

## Ronde 76 — Herinstap op goud met half risico

Vervolg op ronde 69–70. De resultaten van p90 zijn bytegelijk aan de inmiddels opgeslagen ronde 71. Na een vroege groepssluiting mag de eerste uitgevoerde T-herinstap op dezelfde serverdatum de helft van het gebruikelijke risicobudget krijgen. Na daadwerkelijke instap of dagwisseling vervalt de beperking. Gewone bijkopen, A en V blijven intact. Dezelfde selectie voor de schaduw. P91 toetst ook de halve positie bij gewijzigd saldo.

Reproductie in een losse werkmap van commit f18ace64dcb56e94ad9c99e314f1248d0ac279d1. Kopieer de bestanden uit concept-76/o2 naar Team-van-Wijk/onderzoek/o2 in die kopie. Draai vanuit de onderzoeksmap achtereenvolgens `bash o2/p92.sh M15`, `bash o2/p92.sh M5` en `node o2/p93.cjs`. De bronbestanden zijn onderzoeksversies van vóór de herindeling. Niet over de nieuwe motor heen schrijven.

High M15 12/15/44/16 en x3 9/6/42/16. High M5 12/14/45/17 en x3 10/11/42/16. Zwakste jaar bij elk van de vier vergelijkingen slechter dan twee zonder aanpassing. Afgewezen. Zie [controles](concept-76/o2/p93-resultaat.txt). Alle 16 jaarrekeningen uit p89 sluiten aan bij twee. De oorspronkelijke ordervolgorde, datagaten en het ontbreken van ticks blijven beperkingen. Geen nieuwe prijzen, brokerverbinding of demo.

## Ronde 77 — Vergelijking met fasegebonden risico

`bash concept-76/vergelijk.sh` vanuit deze map met de onderzoeksbron van a90789e, zie [uitvoer](concept-76/vergelijk.txt). Dezelfde einddatum en dageneis, bestaande high- en x3-profielen. Tactiek 1.3 gebruikt goud plus BTC, fasegebonden risico en andere portefeuillelimieten. High 24/26/50/23 (123 van 244), x3 17/25/47/21. Bij high één dagverliesoverschrijding in de 2025-challenges. Alle vier aparte doorlopende jaarproeven raken de gesimuleerde daggrens bij beide kostenprofielen. Deze motor rekent vanaf het hoogste van saldo en rekeningwaarde bij de dagwissel. Geen officiële FTMO-validatie.

Goud M5 met twee uit ronde 65 high 14/18/46/17 (95 van 244) en x3 12/12/41/16. Vorige goudbasis ronde 52 high 15/14/46/17 (92 van 244). De 2023-jaarproef verslechtert van −5,74% naar −5,79%. Geen van de drie voldoet. Geen bewijs dat alleen de marktkeuze het verschil verklaart. Volgende proef kan de vaste risicobegrenzing van ronde 52 met de faseverdeling van 1.3 combineren.
