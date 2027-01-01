# Wizard Tower Tycoon – uitleg (deel 1)

Voor Minecraft Java **26.3**. De server draait op **Java 25**. Vrienden joinen met een gewone client.

## Uploaden en starten (kant-en-klare wereld)

1. Maak bij je host een **aparte** server met versie 26.3 (vanilla) en zet hem uit.
2. Pak `oplevering/Wizard_Tower_wereld.zip` uit. Er zit één map in: `world`.
3. Upload die map naar de hoofdmap van de server. Staat er al een map `world`, geef die dan eerst een andere naam.
4. Zet in `server.properties`: `level-name=world`, `gamemode=adventure`, `difficulty=peaceful`, `spawn-protection=0` en `allow-flight=true`.
5. Start de server. Alles staat er al; je hoeft niets te installeren.

## Jezelf admin maken

Typ in de **console** van je host (zonder schuine streep): `op JouwNaam`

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
| `/function wt:admin/bouwmodus_aan` en `bouwmodus_uit` | Creative aan of uit voor jezelf. |
| `/function wt:admin/herstel` | Bouwt alle torens opnieuw op vanuit de opgeslagen niveaus. |

De torens tellen met de klok mee: 1 paars, 2 blauw, 3 turquoise, 4 groen, 5 geel, 6 oranje, 7 rood, 8 roze.

## Iets aanpassen

1. Open `instellingen.toml` en verander prijzen, tijden, namen of teksten.
2. Verhoog `versie` bovenin met 1. Dan werken de torens hun teksten en knoppen vanzelf bij.
3. Draai `python3 generator/genereer.py` (Python 3.11 of nieuwer). Met `python3 generator/eco.py` zie je hoe lang een etage duurt.
4. Vervang de zip in `world/datapacks/` en herstart de server. Geld, niveaus en torens blijven bewaard.

Maak voor elke update een kopie van de map `world`.
