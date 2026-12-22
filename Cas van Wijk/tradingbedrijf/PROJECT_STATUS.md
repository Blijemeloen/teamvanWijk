# Projectstatus

Bijgewerkt: 22 december 2026, versie 0.1.0. "Werkt" betekent hier: echt uitgevoerd en de uitkomst bekeken.

## Gebouwd en getest

| Onderdeel | Stand | Hoe getest |
|---|---|---|
| Onderzoeksmotor | Werkt | 31 tests, plus narekening door backtesting.py en Freqtrade met dezelfde uitkomst |
| Risicosysteem en orderafdeling | Werkt met een nagemaakte MT5 | 44 tests: elke grens, valse en verlopen goedkeuringen, echte rekening, wisselen van rekening, verdubbeling, verbroken verbinding |
| Procedure van 16 stappen, 24 medewerkers, AI-brein, opleidingen, server | Werkt | 29 tests, plus een echte toets met qwen3:1.7b |
| Dashboard, 22 pagina's | Werkt | Alle pagina's bekeken op pc- en telefoonformaat, met en zonder MT5. Sluiten van een trade, noodstop, grenzen, rapport en demo vrijgeven bediend |
| INSTALLEREN, START, STOP, CONTROLE | Werken met Windows-Python 3.12 onder Wine op Linux | Schone installatie, dubbel starten, stoppen; alle tests ook daar geslaagd |
| UPDATE | Bijwerken getest met een zip uit git | Het downloaden van GitHub zelf kon hier niet worden getest |

## GitHub-projecten

| Project | Stand | Proef |
|---|---|---|
| OpenBB 5.0.0 | Werkt | Rentes van de Federal Reserve en de ECB-kalender opgehaald |
| gs-quant 2.5.1 | Werkt zonder Goldman-account | Volatiliteit, drawdown en RSI gelijk aan de eigen berekening. Hun marktdata vraagt een klantaccount |
| backtesting.py 0.6.6 | Werkt | 28 trades, +0,040R; eigen motor hetzelfde |
| Freqtrade 2026.11 | Werkt als rekenhulp | +0,063R; eigen motor hetzelfde. Handelt bewust niet |
| Qlib 0.9.7 | Werkt | LightGBM getraind op 2023-2024; 2025 goede kant 52,4%. Alleen Python 3.12 |
| TradingAgents 1.0.3 | Werkt via Ollama | Beantwoordt een vraag. Is tegenwoordig een Node-programma en vraagt Node.js 22 |
| Alpaca MCP Server 2.4.1 | Start, NIET VERBONDEN | Wacht op eigen PAPER-sleutels |
| agent_skills (socratic-tutor) | Ingebouwd | De regels sturen de toetsen |

Deze proeven draaiden op Linux. Voor Windows is gecontroleerd dat de pakketten bestaan, niet dat ze draaien.

## Uitkomst van het onderzoek

653 onderzoeken, 5.374 instellingen: 0 goedgekeurd, 14 kandidaat, 623 afgekeurd, 16 afgekeurd in de eindtest. Beste kandidaat 0,59% per maand in 2026 bij 0,25% risico, met 2,3% drawdown over 64 trades. Het doel van 5% per maand is niet gehaald.

## Niet getest

- Een echte MetaTrader 5 en BlackBull Markets. De MetaTrader5-module laadt en meldt netjes dat er geen MetaTrader is; verder is alles met een nagemaakte MT5 getest.
- Een echte Windows-computer, winget en Meestarten met Windows.
- Een order op een echte demorekening.
- Papieren orders bij Alpaca.

## Bekende beperkingen

- GBPUSD en US30 hebben GEEN DATA tot MetaTrader verbonden is, en zijn dus nog niet onderzocht.
- De koersen van EURUSD, USDJPY, NAS100 en SP500 komen van een andere bron dan BlackBull. Kosten zijn aannames.
- Een echte dollarindex zit er niet in als MT5 die niet geeft.
- Een klein taalmodel is zwak: qwen3:1.7b haalde niveau 0 van 5 voor lots berekenen en 1 van 5 voor risicogrenzen. Het rekent daarom nergens in mee.
- Forex Factory weigert soms een aanvraag. Zonder verse kalender opent het programma geen trades.
- Bij 10.000 dollar en 0,25% risico zijn veel goudtrades kleiner dan het kleinste lot en worden ze geweigerd.

## Nodig van de gebruiker

| Wat | Waarvoor |
|---|---|
| Aparte demorekening van BlackBull in MetaTrader 5 | Live koersen en demo-orders |
| Alpaca PAPER-sleutels | Alleen voor Alpaca |
| FRED-sleutel | Alleen voor extra OpenBB-reeksen |

## Volgende stappen

1. `CONTROLE.bat` op de echte computer draaien en de uitkomst bekijken.
2. Namen en contractgegevens van BlackBull controleren, daarna GBPUSD en US30 onderzoeken.
3. Vier tot acht weken op papier laten lopen; daarna de kandidaten vergelijken met de meting op verse koersen.
4. Pas daarna MT5-demo aanzetten.

## Verder werken

Tests: `python -m pytest tests` met `PYTHONPATH` op deze map. Dashboard: `npm install` en `npm run build` in `web/`; `web/dist` hoort in GitHub. Zie `ARCHITECTUUR.md`.
