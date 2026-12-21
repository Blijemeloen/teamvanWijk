# Welke extra gegevens helpen bij de challenge?

**Voorlopig blijft de bestaande aanpak voor goud en bitcoin voorop.** Bij verhoogde kosten haalt die 118 van 244 starts binnen 90 kalenderdagen. Het doel van 85% vraagt 208. In de simulatie raken 86 starts door hun tijd heen in de eerste fase en 40 in de tweede. Geen enkele start wordt beëindigd door een verliesgrens. Dit zegt niets met zekerheid over een nieuwe rekening.

## Zo lees je de vergelijking

Elke kolom gebruikt 61 startdatums per jaar van 2023 tot en met 2026. Het tweede rooster verschuift die datums iets. De laatste twee kolommen herhalen de proef met de zwaardere kosteninstellingen uit het project. Hoe hoger het getal, hoe meer starts beide fases hebben gehaald. De rijen zijn alternatieven en worden niet opgeteld.

| Getest | Verhoogd | Verschoven | Zwaarder | Zwaarder verschoven |
|---|---:|---:|---:|---:|
| Bestaande combinatie uit ronde 135 | 118 | 120 | 101 | 107 |
| Richting vijfminutenkoersen | 119 | 118 | 103 | 101 |
| Dezelfde richting met meer gewicht voor drukke vijf minuten | 117 | 120 | 103 | 100 |
| Dollar tegenover euro, yen en frank | 119 | 119 | 98 | 102 |
| Dollar met bevestiging van Amerikaanse reële rente | 115 | 117 | 95 | 103 |
| Verwachte beweging van goud en Amerikaanse aandelen | 117 | 122 | 101 | 104 |
| Dollar met drie dagen extra vertraging | 115 | 117 | 101 | 105 |
| Dollar en rente met die vertraging | 115 | 115 | 98 | 105 |
| Verwachte beweging met die vertraging | 120 | 123 | 101 | 106 |
| Nieuwe uitbraak bij opening Londen | 116 | 116 | 98 | 102 |
| Londen bij meer activiteit dan gebruikelijk | 116 | 117 | 98 | 102 |
| Londen met ook bevestiging van de richting | 116 | 117 | 98 | 102 |

De eerste acht varianten halveren bij een waarschuwing het risico op de ochtendtrade in fase 1. De laatste drie proberen op een ander tijdstip een goudtrade te openen in plaats van een wachtende trendorder. Alle varianten gebruiken de bestaande tweede fase. Het hoogste geplande risico in de hele portefeuille blijft 0,80% per trade.

De vergelijking van verwachte bewegingen gebruikt de goudindex GVZ en de aandelenindex VIX. Na extra vertraging haalt deze regel op de gebruikelijke datums drie eerder mislukte starts en verliest hij een eerder geslaagde start. De winst verdwijnt bij zwaardere kosten. Van de vijftien starts zonder overlap slagen er acht bij verhoogde kosten, precies evenveel als bij de bestaande aanpak.

## Wat veranderde bij een nauwkeuriger controle van de spread?

In alle 93.765 complete kwartieren was het spreadveld in MT5 gelijk aan de kleinste van de drie vijfminutenwaarden. De bestaande aanpak is opnieuw doorgerekend met eerst de waarde van de eerste vijf minuten en daarna met de hoogste van de drie als stresstest. Bij beide controles slaagden exact dezelfde starts. Wel veranderde bij zwaardere kosten voor enkele starts de fase waarin de tijd opraakte. De precieze spread op het moment van een order is hiermee nog onbekend. Zie de [uitvoeringscontrole](controle150.txt).

## Welke gegevens zouden de test sterker maken?

1. Bied- en laatprijzen per tick van dezelfde handelsomgeving. Hiermee is de volgorde van instap, stop en winstdoel binnen één kaars beter te controleren. Het aantal koersupdates in MT5 zegt hoeveel er veranderde, niet hoeveel goud er is verhandeld.
2. Historische aankondigingstijden van Amerikaans rentebeleid, inflatie en banenrapporten met de toen bekende verwachtingen en eerste publicaties. Daarmee is te toetsen of een kortere handelsperiode rond nieuws tijdverlies en kosten beperkt. Deze reeks is niet gebruikt.
3. Een nieuwe periode die tijdens de ontwikkeling buiten beeld blijft. Slechts vijftien starts per rooster hebben onderling gescheiden vensters van 90 dagen. De 244 starts zijn geen onafhankelijke kansen. De laatste koersen van goud lopen tot 18 december 2026 volgens de export.

De dagcijfers zijn met een vertraging ingelezen. Eventuele aanpassingen achteraf zijn daarmee niet uitgesloten. De tests zijn simulaties. Er zijn geen demo- of liveorders geplaatst.

Zie de [broncontrole](bronnen146.json), [ochtendproeven](controle147.txt), [extra vertraging](controle148.txt), [Londen](controle149.txt) en het [onderzoekslogboek](../Team-van-Wijk-onderzoek.md).
