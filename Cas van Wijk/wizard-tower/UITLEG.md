# Wizard Tower Tycoon – uitleg (deel 1 tot en met 3)

Voor Minecraft Java **26.3**. De server draait op **Java 25**. Vrienden joinen met een gewone client.

## Al bezig met een vorige versie? Zo werk je bij

1. Zet de server uit en maak een kopie van de map `world`.
2. Vervang alleen `world/datapacks/Wizard_Tower_datapack.zip` door de nieuwe. Upload **niet** de nieuwe wereld, want dan ben je alles kwijt.
3. Start de server. Na een paar seconden zijn de torens bijgewerkt. Geld, niveaus en torens blijven staan.

## Uploaden en starten (kant-en-klare wereld)

1. Maak bij je host een **aparte** server met versie 26.3 (vanilla) en zet hem uit.
2. Pak `oplevering/Wizard_Tower_wereld.zip` uit. Er zit één map in: `world`.
3. Upload die map naar de hoofdmap van de server. Staat er al een map `world`, geef die dan eerst een andere naam.
4. Zet in `server.properties`: `level-name=world`, `gamemode=adventure`, `difficulty=peaceful`, `spawn-protection=0` en `allow-flight=true`.
5. Start de server. Alles staat er al; je hoeft niets te installeren.

## Nieuw in deel 3

- **Ascensie:** staat op etage 8 alles op niveau 5, dan wordt de knop daar goud. Stap er twee keer op binnen 10 seconden en je begint opnieuw, met een nieuwe torenstijl (Vuur, IJs, Natuur, Leegte) en voor altijd meer geld. Je plek op de ranglijst houd je.
- **De Grote Poort:** geef op het plein 10% of 50% van je munten. Is de poort vol, dan krijgt iedereen 60 minuten lang 2x geld en wordt er een stuk van de poort hersteld.

## Jezelf admin maken

Typ in de **console** van je host (zonder schuine streep): `op JouwNaam`

## Het texture pack (leuk, maar niet nodig)

`oplevering/Wizard_Tower_texturepack.zip` geeft eigen magische plaatjes: alle producten, een bewegende band, runenknoppen, sterlampen en een magische zon en maan. Zonder dit pack werkt het spel precies hetzelfde, met gewone Minecraft-voorwerpen. Kies zelf hoe je het deelt:

- **Iedereen zelf:** zet de zip in je map `resourcepacks` (in het spel: Opties → Pakketten → Map openen) en zet hem aan.
- **Via de server:** zet de zip ergens online met een directe downloadlink en vul die in `server.properties` in bij `resource-pack=`. Laat `require-resource-pack=false` staan. Spelers krijgen dan bij het joinen de vraag of ze het pack willen. Verander je het pack later, geef de zip dan een nieuwe naam, anders houden spelers het oude.

## Zelf bouwen in een nieuwe wereld

Dit kan ook, in plaats van de kant-en-klare wereld:

1. Gebruik `server.properties` uit deze map, zodat de wereld plat wordt op de juiste hoogte.
2. Zet `oplevering/Wizard_Tower_datapack.zip` in `world/datapacks/` en start de server.
3. Typ als admin `/function wt:installeer`. Zolang je dat niet doet, doet het pack niets.

## Commando's voor de admin

| Commando | Wat het doet |
|---|---|
| `/function wt:installeer` | Bouwt alles. Nog een keer uitvoeren mag: geld en niveaus blijven staan. |
| `/function wt:admin/geef_toren_vrij {toren:1}` | Maakt een toren leeg en vrij. De eigenaar houdt zijn munten en mag opnieuw kiezen. |
| `/function wt:admin/geef_geld {speler:"Naam",miljard:0,munten:5000}` | Geeft geld, voor het testen. Telt niet mee voor de ranglijst. |
| `/function wt:admin/sterren_nu` | Laat meteen sterren vallen. |
| `/function wt:admin/ascensie {toren:1}` | Laat een toren meteen opnieuw beginnen, om de stijlen te bekijken. Let op: de eigenaar moet online zijn en raakt munten, machines en etages kwijt, net als bij een echte Ascensie. Dit kun je niet terugdraaien. |
| `/function wt:admin/bouwmodus_aan` en `bouwmodus_uit` | Creative aan of uit voor jezelf. |
| `/function wt:admin/herstel` | Bouwt alle torens opnieuw op vanuit de opgeslagen niveaus. |

De torens tellen met de klok mee: 1 paars, 2 blauw, 3 turquoise, 4 groen, 5 geel, 6 oranje, 7 rood, 8 roze.

## Iets aanpassen

1. Open `instellingen.toml` en verander prijzen, tijden, namen of teksten.
2. Verhoog `versie` bovenin met 1. Dan werken de torens hun teksten en knoppen vanzelf bij.
3. Draai `python3 generator/genereer.py` (Python 3.11 of nieuwer). Met `python3 generator/eco.py` zie je hoe lang elke etage en elke Ascensie duurt.
   Wil je alle prijzen opnieuw laten uitrekenen na een andere streeftijd? `python3 generator/afstellen.py` drukt ze af (eerst `pip install scipy`).
   Andere producten of plaatjes? `python3 generator/texturepack.py` maakt het texture pack opnieuw (eerst `pip install pillow numpy`).
4. Vervang de zip in `world/datapacks/` en herstart de server. Geld, niveaus en torens blijven bewaard.

Maak voor elke update een kopie van de map `world`.
