# Marktdata extern (niet uit MT5)

Openbare data, gevonden op Hugging Face, omgezet naar hetzelfde formaat als een MT5-export.
- Tijdframe: M5.
- Tijd: FTMO-servertijd (New York + 7 uur).
- Kolommen: tab-gescheiden `<DATE> <TIME> <OPEN> ...`.
- Spread staat op 0: er zijn geen kosten in de bestanden zelf.

| Bestand | Bron | Periode (servertijd) |
|---|---|---|
| US500-fut_M5_servertijd.csv | S&P 500 future (ES), `syncster-data/historical-market-data` | 2023-01-03 – 2026-10-21 |
| US100-fut_M5_servertijd.csv | Nasdaq 100 future (NQ), zelfde bron | 2023-01-03 – 2026-10-21 |
| EURUSD-dukascopy_M5_servertijd.csv | Dukascopy, `Rogendo/forex-dukas-copy` | 2023-01-02 – 2026-08-12 |
| USDJPY-dukascopy_M5_servertijd.csv | Dukascopy, zelfde bron | 2023-01-02 – 2026-08-12 |
| XAGUSD-oanda_M5_servertijd.csv | Zilver, OANDA-CFD 1m, `bunqi/OANDA_XAGUSD_Silver` | 2023-01-03 – 2026-12-11 |
| USOIL-oanda_M5_servertijd.csv | WTI-olie, OANDA-CFD 1m, `bunqi/OANDA_WTICOUSD_West-Texas-Oil` | 2023-01-03 – 2026-12-11 |
| GBPJPY-oanda_M5_servertijd.csv | OANDA 1m, `bunqi/OANDA_GBPJPY_GBPJPY` | 2023-01-02 – 2026-12-11 |

## Beperkingen
- **Alleen onderzoek.** De bron zegt "research and education only".
- **Futures zijn geen CFD.**
  - De contractwissels per kwartaal zijn weggerekend (back-adjusted). Daardoor wijken oudere prijzen af van de echte koers; de bewegingen kloppen wel.
  - Het juni-2026-wissel van NQ viel samen met de weekend-opening. Het weekenddeel is geschat via ES.
  - De handelsuren lijken op die van US500/US100 bij FTMO, maar zijn niet gelijk.
- **DAX (GER40) is niet opgenomen.** De bron mengt er een ander instrument doorheen en heeft per dag te weinig minuten.
- **Eigen MT5-exports van FTMO blijven beter.** Als die er zijn, gaan die vóór deze bestanden.

- OANDA-sets hebben geen licentievermelding. Alleen voor eigen onderzoek gebruiken. De grote olie-sprongen op maandag zijn echte weekendgaten.

Opnieuw maken: `python3 -I omzetten.py <map-met-brondata> <uitmap>` (OANDA: `omzetten-oanda.py <oanda-map> <uitmap>`), met pandas en pyarrow geïnstalleerd.
