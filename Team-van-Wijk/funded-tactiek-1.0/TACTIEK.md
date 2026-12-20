# Funded-tactiek 1.0 (Team van Wijk V27.38, EA 2.21)

Voor gebruik **na** het halen van de FTMO 2-Step challenge (funded account, 100k, hefboom 1:100).
Regels die we aanhouden: dagverlies 5% (t.o.v. de dagstart, inclusief open verlies), max verlies 10% statisch, uitbetaling elke 14 dagen.

## Onderdelen ("Funded-portefeuille goud + BTC (0,60%)")
| Onderdeel | Markt | Regel | Risico per trade |
|---|---|---|---|
| Goud-trend | XAUUSD | H1-uitbraak boven het 48-uurs hoog (long), tot 4 eenheden, elke 1 ATR een extra eenheid, stop naar het 24-uurs laag | 0,42% |
| Azië adaptief (regel A) | XAUUSD | Instap 02:00–02:15 UTC uit de Azië-box, long en short; break-even/vastzetten, uitstap 08:00 NY of 17:00 UTC | 0,48% |
| BTC-trend | BTCUSD | H1-uitbraak boven het 96-uurs hoog (long), tot 3 eenheden, stop naar het 24-uurs laag | 0,30% |

Basisrisico 0,60% × gewicht (0,7 / 0,8 / 0,5).

## Bescherming
- **Rem in stappen** (t.o.v. startkapitaal): ×0,7 vanaf 0,5% onder de start, ×0,4 vanaf 2%, ×0,25 vanaf 4%, noodrem ×0,1 vanaf 6%.
- **Plafond open risico**: is het totale verlies tot alle stops (inclusief open winst die je teruggeeft) meer dan 4,5% van het vermogen × remfactor, dan worden alle stops evenredig strakker gezet.
- **Uitbetalen met 3%-buffer**: neem alleen winst op boven start + 3%.
- Maximaal 8 posities tegelijk.

## Resultaat (2023–2026, hoge kosten)
- Bootstrap (4000 paden van 12 maanden, 3 zaad/bloklengtes): 0,0–0,1% kans eruit, 3,6–3,9% uitbetaald per maand.
- Echte volgorde (183 starts, elke week): 0 eruit, gemiddeld 4,25% per maand, laagste punt 92,3% van de start.
- Bij 3× kosten: 0,0–0,3% eruit, 3,0–3,2% per maand.

## Beperkingen
- Slechts 4 jaar data, in een sterke goudmarkt (goud- en BTC-trend zijn long-only).
- Instellingen gekozen op dezelfde data (risico op overoptimalisatie).
- EA niet gecompileerd/getest op een echt MT5-account in dit onderzoek: eerst op demo draaien.
- Verhoog het risico niet boven 0,60%.

## Starten
Zie `LEESMIJ.txt` en `START.cmd`. Zet `TeamVanWijk.mq5` in MT5 (Experts), kies in het kantoor de tactiek "Funded-portefeuille goud + BTC (0,60%)" en vul onder Funded je startkapitaal in.
