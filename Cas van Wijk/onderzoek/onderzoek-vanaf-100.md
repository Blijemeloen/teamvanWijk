# Onderzoek vanaf ronde 100: forex

Vervolg op `onderzoek-vanaf-96.md`. Nieuwe opdracht van Cas (22 december 2026): meer focus op euro, dollar en yen, zo ver mogelijk terug in de geschiedenis, en een programma dat het merkt als de prijs op een niveau komt waar hij heel vaak is geweest (sterk orderblok en dat soort dingen).

## Ronde 100: werken vaak bezochte niveaus en orderblocks?

### Koersen

| Bron | Periode | Soort |
|---|---|---|
| Amerikaanse centrale bank (H.10) | 1971–1998 | 1 koers per dag |
| Europese centrale bank | 1999–nu | 1 koers per dag |
| OANDA via Hugging Face | 2005–11 december 2026 | 5 minuten, 10 paren |

Mark omgerekend naar euro met de vaste koers 1,95583. Scripts: `niveau/oud.py`, `niveau/klaar.py`.

### Wat er al bekend was

- Osler (New York Fed, 2000): bij niveaus van zes banken stopte de beweging binnen 15 minuten in 60,8% van de gevallen, bij willekeurige niveaus 56,2%. Yen +5,6 punt. Niveaus die de banken zelf "sterk" noemden deden het niet beter.
- Garzarelli e.a. (2014) en Chung en Bellotti (2021): hoe vaker een niveau hield, hoe groter de kans dat het weer houdt; dat effect slijt met de tijd.
- Geen van drieën rekent handelskosten mee. Dat doen we hier wel.

### Vastgelegd vóór de uitkomsten

- **Dag en ATR:** dag van 17.00 tot 17.00 uur New York. ATR = gemiddeld dagbereik van de laatste 20 afgesloten dagen.
- **Draaipunt:** een top of bodem waarna de prijs minstens 1 ATR terugliep. Telt pas mee vanaf het moment dat die terugloop er is (geen kennis vooraf).
- **Sterkte:** aantal draaipunten in het geheugen binnen 0,1 ATR van het niveau.
- **Bezoek:** de prijs raakt een niveau (raster van 5 pips) nadat hij er minstens 1 ATR vanaf is geweest.
- **Uitkomst:** draait de prijs eerst een half ATR terug (gedraaid) of loopt hij eerst een half ATR door (gebroken)? Kansloos toeval is 50%. Ook met 0,25 en 1 ATR.
- **Kenmerken (15):** draaipunten ooit, laatste jaar, ten opzichte van de omgeving, aan dezelfde kant; dagen bezocht; aantal keer achter elkaar gehouden; ronde getallen (00/50); top en bodem van vorige dag, week, maand en jaar; orderblok op H1, H4 en D1; tijd op prijs (60 dagen); tijd sinds het laatste draaipunt.
- **Kiezen:** EURUSD, USDJPY, EURJPY, GBPUSD, GBPJPY, 2005–2022. **Controle:** (a) dezelfde paren 2023–2026, (b) AUDUSD, NZDUSD, USDCAD, USDCHF, EURGBP.
- **Eis om er iets op te laten handelen:** t ≥ 3 bij hoge kosten (2×), beide helften positief (2005–2013 en 2014–2022), positief bij 3×, daarna positief in beide controles.
- **Eis om het als kans te tonen:** verschil met gewone niveaus t ≥ 3 en dezelfde richting in beide controles. Anders toont het programma het niveau zonder voorspelling.
- **Controle op de rekenmethode:** dezelfde toets op kunstmatige koersen (richting van elke balk willekeurig omgedraaid) moet overal ongeveer 50% geven.
- t-waarden met weken als groep, omdat bezoeken binnen één week samenhangen. 2023–2026 is eerder drie keer als controle gebruikt voor andere regels.
