# Team van Wijk — vervolg vanaf ronde 33

[Hoofdlog en doelen](Team-van-Wijk-onderzoek.md). Alle cijfers hieronder per startjaar 2023 / 2024 / 2025 / 2026 in die volgorde. Zelfde vaste regel voor alle starts. Ronde 32 blijft de referentie, XAU en BTC, vast budget, cap 3, ef60 eg0,5, vier instapdagen per fase en samen 90 kalenderdagen. Gepland stoprisico maximaal 0,90% per positie exclusief kosten en koerssprongen. Geen aanpassing van 1.0–1.2. Geen broker, demo of liveorders.

## Ronde 33 — Waar komt fase 1 vast te zitten?

- Reproduceer met `bash o2/p52.sh`, lege retest. Zie o2/p52-resultaat.txt. De vier aantallen onder peaks verdelen de verlopen eerste fases naar de hoogste rekeningwaarde bij een uitvoeringsslot. De grenzen zijn minder dan +5%, +5 tot onder +8%, +8 tot onder +10%, en minstens +10%. De hoogste waarde binnen de balk is onbekend.
- High geeft bij 103 verlopen eerste fases respectievelijk 71, 20, 12 en 0. In 2026 bleven 28 van de 32 onder +5%. Alleen het laatste stuk van de winst eerder vastzetten zou veel starts dus ongemoeid laten. De jaarproef is een aparte simulatie met nieuw saldo per januari, zonder winstdoel, t/m 18 december voor 2026.

## Ronde 34 — Terugkeer naar een doorbroken niveau

- Zelfde commando. Na een H1-slot buiten het bereik van 24 vorige balken geldt de laatste uitbraak maximaal zes aaneengesloten volgende uren. Eerste aanraking van het niveau moet erbuiten sluiten met de juiste kaarsrichting. Bevestiging via stoporder voorbij de hertestbalk in het volgende handelsuur. Stopafstand balkbereik + 0,25 ATR48, doel 2R, gewicht 0,5. Hoogstens één RT-positie tegelijk. Gelijk in beide fases en schaduw. Ook tegengestelde goudposities zijn mogelijk in de motor.
- Synthetische tests op afkappen, richting, onderbreking en terugval geslaagd. High basis 18/24/39/20, kopen 16/24/42/20, verkopen 21/24/38/20, beide 19/24/37/20. De verkoopvariant gaat door naar de uitvoeringscontrole vanwege het hoogste minimum in deze proef. Selectie op bekende en overlappende starts.

## Ronde 35 — M5 tegenover M15

- `node o2/p53.cjs` vergelijkt de bestaande XAUUSD+ M5 met XAUUSD M15 op servertijd. Zie o2/p53-resultaat.txt. Van 93.792 kwartieren ontbreken bij 11/5/3/8 één of meer deelbalken. Bij alle 93.765 volledige kwartieren stemmen OHLC en de laagste van de drie gerapporteerde spreads overeen met M15. Geen losse M5 buiten de kwartieren. Uren die in beide ontbreken blijven onzichtbaar. Geen bewijs voor identieke contractspecificaties of werkelijke spreads op ordermoment.
