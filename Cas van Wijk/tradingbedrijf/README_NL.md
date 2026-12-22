# Team van Wijk: AI-tradingbedrijf 0.1.0

Een kantoor op je eigen computer dat markten analyseert, strategieën eerlijk test en op papier of een demo handelt. Live handelen zit er niet in.

## Starten

1. Pak de zip helemaal uit.
2. Open MetaTrader 5 van BlackBull Markets en log in op een **aparte demorekening**. Gebruik niet de demo waar tactiek 1.3 op draait.
3. Dubbelklik `START.bat`. De eerste keer wordt alles geïnstalleerd; bij elk extra programma wordt eerst gevraagd. Beheerdersrechten zijn niet nodig.
4. Het kantoor opent in je browser op `http://127.0.0.1:18790`.

| Bestand | Wat het doet |
|---|---|
| `START.bat` | Start het kantoor op de achtergrond. Installeert eerst als dat nog niet gebeurd is |
| `STOP.bat` | Stopt het kantoor. Open MT5-trades houden hun stop-loss bij de broker |
| `INSTALLEREN.bat` | Installeert of herstelt, ook Ollama en de losse GitHub-projecten |
| `UPDATE.bat` | Haalt de nieuwste versie uit je GitHub. Je gegevens blijven staan |
| `CONTROLE.bat` | Laat zien wat werkt en wat ontbreekt, en draait alle tests |

## Wat je zelf nog moet doen

| Wat | Waarom | Nodig? |
|---|---|---|
| MetaTrader 5 openen en inloggen op demo | Live koersen, rekening en trades | Ja |
| Ollama installeren | Debat in gewone taal, toetsen, zoeken op betekenis | Handig |
| Alpaca PAPER-sleutels invullen bij Systeeminstellingen | Papieren trades in Amerikaanse aandelen | Alleen daarvoor |
| FRED-sleutel (gratis) | Extra economische reeksen via OpenBB | Nee |

Je MetaTrader-wachtwoord is nergens nodig. Vul het nergens in.

## Drie standen

| Stand | Wat er gebeurt |
|---|---|
| Alleen analyse | Geen orders |
| Papier (staat aan bij de eerste start) | Oefentrades in het programma, op echte koersen uit MT5 |
| MT5-demo | Echte orders op je demorekening. Zet je zelf aan bij Brokerverbindingen door het rekeningnummer te typen |

Een echte rekening wordt bij elke order opnieuw gecontroleerd en geweigerd.

## Risicogrenzen

| Grens | Standaard | Maximum |
|---|---|---|
| Per trade | 0,25% | 0,50% |
| Alle open trades samen | 1% | 1% |
| Dagverlies | 2% | 2% |
| Weekverlies | 4% | 4% |
| Drawdown, daarna automatisch stop | 5% | 5% |

Strenger mag, ruimer niet. Medewerkers en het taalmodel kunnen hier niet bij.

**Let op bij 10.000 dollar:** 0,25% is 25 dollar. Een stop van 30 dollar op goud kost met het kleinste lot (0,01) al 30 dollar, dus veel goudtrades worden dan geweigerd. Kies op papier een groter startbedrag of zet het risico op 0,50%.

## Wat het onderzoek zegt

| | |
|---|---|
| Onderzoeken en instellingen getest | 653 en 5.374 |
| Bewezen goed | **0** |
| Kandidaat, alleen voor papier en demo | 14 |
| Beste kandidaat in 2026, bij 0,25% risico | 0,59% per maand |
| Doel van 5% per maand | niet gehaald |

Van de 14 kandidaten zijn er 12 op goud, en goud steeg in deze jaren hard. Na zoveel pogingen ziet de beste er altijd goed uit, daarom heet niets hier "bewezen". De koersen van 2026 waren al eerder gebruikt in het oudere onderzoek van het kantoor; pas koersen van na 19 december 2026 zijn echt nieuw.

## Waar staat wat

Je database, back-ups en sleutels staan in `%LOCALAPPDATA%\TeamVanWijkBedrijf`, buiten deze map. Verwijder je die map, dan ben je alles kwijt.

De losse projecten hebben eigen licenties (backtesting.py AGPL-3.0, Freqtrade GPL-3.0, de rest Apache-2.0 of MIT). Voor eigen gebruik is dat geen probleem; laat je anderen je systeem gebruiken, lees ze dan eerst.

Geen financieel advies. Handelen met hefboom kan je hele inleg kosten.
