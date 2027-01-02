# Wizard Tower Tycoon – uitleg (compleet: deel 1 tot en met 4)

Voor Minecraft Java **26.3**. De server draait op **Java 25**. Vrienden joinen met een gewone client.

## Al bezig met een vorige versie? Zo werk je bij

1. Zet de server uit en maak een kopie van de map `world`.
2. Vervang alleen `world/datapacks/Wizard_Tower_datapack.zip` door de nieuwe. Upload **niet** de nieuwe wereld, want dan ben je alles kwijt.
3. Start de server. Na ongeveer een halve minuut zijn de torens bijgewerkt en is alles wat nieuw is gebouwd. Niemand raakt iets kwijt: geld, machines en etages blijven bewaard.

Doe dit echt met uit- en aanzetten. Met alleen `/reload` kent Minecraft de nieuwe menu's nog niet.

## Uploaden en starten (kant-en-klare wereld)

1. Maak bij je host een **aparte** server met versie 26.3 (vanilla) en zet hem uit.
2. Pak `oplevering/Wizard_Tower_wereld.zip` uit. Er zit één map in: `world`.
3. Upload die map naar de hoofdmap van de server. Staat er al een map `world`, geef die dan eerst een andere naam.
4. Zet in `server.properties`: `level-name=world`, `gamemode=adventure`, `difficulty=peaceful`, `spawn-protection=0`, `allow-flight=true` en `command-spam-threshold-seconds=60`. Dat laatste voorkomt dat je wordt gekickt als je heel snel achter elkaar iets kiest in het Toverboek.
5. Start de server. Alles staat er al; je hoeft niets te installeren.

## Weggaan en terugkomen

Je toren hoort bij jou, niet bij een kleur.

- **Ga je weg**, dan is je toren meteen helemaal weg: etages, machines, versiering, familiar en je regel op de ranglijst. De plek is weer vrij en een ander mag hem kiezen.
- **Kom je terug**, dan kies je een vrije toren, welke kleur je maar wilt. Alles wat je had staat daar meteen weer.
- Zijn alle acht de torens bezet, dan mag je rondkijken tot er een vrijkomt. Alles wat je had blijft bewaard.
- Zolang je op de server bent draaien al je banden door en verdien je, waar je ook loopt. Ben je van de server af, dan verdien je niets.

## Nieuw: zes dingen tegelijk

Meedoen mag altijd en hoeft nooit. Niemand verliest geld, en niemand kan iets van je afpakken.

- **De reus:** ongeveer elke 50 minuten klimt er een reus uit De Leegte. Klik in de chat op Doe mee, of stap op de gouden knop bij de Speelpoort. Schiet met je toverstok. Ga weg bij rode cirkels, spring over de golf en mik op zijn hart als dat opengaat: dat telt drie keer. Winnen jullie, dan krijgt iedereen die hem minstens vijf keer raakte geld en een trofee bij zijn toren. Na 5 keer winnen wordt die van goud, na 15 keer van diamant.
- **Familiars groeien:** loop rond met je dier en het krijgt levels, van 1 tot 5. Het wordt groter, gaat glanzen, leert vier trucjes en geeft op het eind 2% extra geld. Elk dier heeft zijn eigen level. In het Toverboek staat hoe ver je nog moet lopen.
- **Het Levende Doolhof:** zoek de gouden beker in het midden. De heggen schuiven elke 12 tellen. Twee keer per potje mag je een heg wegsnoeien met je toverstok. Alleen of tegen elkaar.
- **De Diepe Kluis:** aan de zuidkant van het plein staat een karretje. Dat rijdt in 20 tellen door de grotten naar een zaal met acht kluizen. Jouw deur gaat alleen voor jou open. Daar ligt je geld als een berg goud, en die groeit als je rijker wordt.
- **Het Spokenuur:** ongeveer elke 45 minuten wordt het donker en zweven er spoken door de stad. Tik ze aan met je toverstok voor extra geld. Heb je nog geen stok, loop er dan tegenaan.
- **De Toverkaart:** de grote tafel voor de Speelpoort. Je ziet de stad in het klein, met een poppetje voor iedereen die er is.

Hoe vaak iets komt en wat het oplevert staat in `instellingen.toml` onder `[reus]`, `[familiars.groei]`, `[doolhof]`, `[kluis]`, `[spokenuur]` en `[toverkaart]`. Zet je `elke_minuten` op 0, dan komt de reus of het Spokenuur nooit vanzelf.

## Torenversiering kopen

Druk op `G` en kies Torenversiering. Er zijn 45 versieringen, op zes plekken: vaandels, lichtjes, tuin, gevel, lucht en weer. Van elke plek kun je er een tegelijk hebben.

- **Goedkoop tot heel duur:** vuurvliegjes in een glas kosten 150.000 munten. Voor de nachttrein, het planetarium en de torendraak moet je echt lang spelen: de draak is het duurste van het hele spel.
- **Eerst uitproberen:** met de knop Probeer staat een versiering 20 tellen gratis bij je toren.
- **Twaalf kun je ook verdienen** met een prestatie. Wat je al had, blijft van jou.
- **Alleen voor de lol:** ze leveren geen geld op, en niemand kan ze afpakken. Met het texture pack zien ze er het mooist uit. Zonder pack zie je er gewone Minecraft-spullen voor in de plaats.

Alles in de winkels is ook veel duurder geworden. Na tien uur spelen heb je ongeveer een kwart, de eerste legendarische dingen komen pas na zo'n 18 uur, en voor echt alles ben je ongeveer 140 uur bezig. Handige dingen, zoals een snellere bezem of de Zweefspreuk, zijn ook iets om voor te sparen. Wat je al gekocht had, houd je. Prijzen staan in `instellingen.toml` onder `[[versieringen]]`; `python3 generator/eco.py` laat onderaan zien hoe lang je voor elk ding moet spelen.

## Stralen, Toverduel en Drakenei

Aan de linkerkant van het plein staat de Speelpoort met vier gouden knoppen. Je kunt er ook heen via het Toverboek (`G`) → Minigames. Meedoen mag altijd en hoeft nooit. Niemand gaat dood en niemand verliest geld of spullen.

- **Stralen:** met de spreuk Lichtstraal schiet je een straal uit je toverstok. Groen en rood zijn gratis. Nog 44 andere koop je in De Kromme Tak, van gewoon tot legendarisch. Kies eerst hoe zeldzaam, dan welke. Sta je op de knop, dan zweven ze allemaal om je heen. Een duurdere straal is mooier en gekker, maar raakt niet harder. Buiten het duel merkt een ander er niets van.
- **Toverduel:** voor twee tot acht spelers, twee minuten lang. Rechtermuisknop = straal. Sluipen + rechtermuisknop = schild, en dat kaatst een straal terug. Iedereen heeft vijf harten. Zijn ze op, dan ben je drie tellen een kikker en krijgt de ander een punt. In je eentje kun je oefenen op een pop. Wie niet meedoet, kan kijken vanaf het balkon.
- **Drakenei:** sluip langs de slapende draak Oude Smook en pak het gouden ei. Gromt hij, sta dan stil of verstop je achter een rots. Ziet hij je bewegen, dan spuwt hij vuur en begin je opnieuw. Botten op de grond kraken en maken hem wakker. Drie rondes; het kan alleen of met meer.

Wie wint en een toren heeft, krijgt munten. Prijzen, tijden en teksten staan in `instellingen.toml` onder `[[stralen]]`, `[toverduel]` en `[drakenei]`.

## De Toversteeg

Een winkelstraat tussen de paarse en de blauwe toren door. Je kunt er ook heen via het Toverboek (`G`) → Naar de Toversteeg. In elke winkel stap je op de gouden knop voor de toonbank.

- **Toverstok:** de eerste is gratis en kiest jou. Er zijn er zes en ze kunnen allemaal hetzelfde. Rechtermuisknop = toveren, sluipen + rechtermuisknop = volgende spreuk.
- **Spreuken:** drie krijg je bij je eerste stok, zeven koop je in de boekwinkel en twee moet je vinden. Ze zijn alleen voor de lol: niets doet pijn, maakt iets kapot of levert geld op.
- **Hoeden, gewaden, bezems en snoep:** alles wat je koopt houd je, ook na een Ascensie. Alle bezems vliegen even snel.
- **Geheime kamers:** er zijn er vier, met vier zegels. Hints staan in je Toverboek, bij de knop Geheimen. Ga met je muis op een zegel staan. Elke server heeft een eigen geheime code.
- **Glimvangst:** een balspel op bezems boven het plein, en helemaal vrijwillig. Elk half uur komt er een uitnodiging in de chat; wie niets doet, merkt er verder niets van. Zelf starten kan via het Toverboek.

Prijzen, namen en raadsels staan in `instellingen.toml`. Daar staan dus ook de antwoorden: niet kijken als je zelf wilt zoeken.

## De intro

Wie voor het eerst op de server komt, ziet een filmpje van ongeveer anderhalve minuut: tovenaars vliegen op hun bezem over het plein, je kijkt binnen in een toren die helemaal af is (alle acht etages, met draaiende machines), je krijgt een rondleiding door de Toversteeg en alle winkels, en daarna land je op het plein om een toren te kiezen. Overslaan kan met sluipen (Shift). Opnieuw kijken kan via het Toverboek (`G`) → Intro bekijken.

De voorbeeldtoren staat ver weg in de Leegte en is van niemand. Teksten, muziek en aan of uit staan in `instellingen.toml` onder `[intro]`.

## Nieuw in deel 4

- **De Leegte:** is iemand vier keer opnieuw begonnen, dan gaat in de Grote Poort de doorgang open. Op het zwevende eiland bouwen jullie samen de Sterrenmachine van 10 onderdelen. De prijs hangt af van hoeveel spelers meebouwen en samen duurt het ongeveer 22 uur. Daarna volgen vuurwerk, een titel voor iedereen en een standbeeld met alle namen. Je kunt gewoon doorspelen.
- **Toverboek:** druk op `G`, of stap op de knop bij de lessenaar op het plein. Hier kies je je familiar, titel en torenversiering.
- **Familiars:** 30 huisdieren die je af en toe vindt. Eentje zweeft met je mee en geeft 1 tot 10% extra geld.
- **Banen:** op de hoeken van het plein liggen twee parkours en twee bezemraces, elk met een eigen top 5. Op je bezem wijst een pijltje onder in beeld naar de volgende ring; wordt het een groen rondje, dan vlieg je goed.
- **Meer dan 8 spelers:** wie geen toren heeft, mag rondkijken en de banen doen, en krijgt bericht zodra er een toren vrijkomt. Dat gebeurt ook als iemand van de server gaat.

## Uit deel 3

- **Ascensie:** staat op etage 8 alles op niveau 5, dan wordt de knop daar goud. Stap er twee keer op binnen 10 seconden en je begint opnieuw, met een nieuwe torenstijl (Vuur, IJs, Natuur, Leegte) en voor altijd meer geld. Je plek op de ranglijst houd je.
- **De Grote Poort:** geef op het plein 10% of 50% van je munten. Is de poort vol, dan krijgt iedereen 60 minuten lang 2x geld en wordt er een stuk van de poort hersteld.

## Jezelf admin maken

Typ in de **console** van je host (zonder schuine streep): `op JouwNaam`

## Het texture pack (leuk, maar niet nodig)

`oplevering/Wizard_Tower_texturepack.zip` geeft eigen magische plaatjes: alle producten en alles uit de Toversteeg (toverstokken, hoeden, gewaden, bezems, spreukboeken, snoep), een bewegende band, runenknoppen, lantaarns met een ster erin, toverbloemen, glas-in-lood, boekenkasten en een magische zon en maan. Zonder dit pack werkt het spel precies hetzelfde, met gewone Minecraft-voorwerpen. Kies zelf hoe je het deelt:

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
| `/function wt:admin/geef_toren_vrij {toren:1}` | Maakt een toren leeg en vrij. De eigenaar raakt niets kwijt: na het kiezen van een andere toren staat daar alles weer. |
| `/function wt:admin/geef_geld {speler:"Naam",miljard:0,munten:5000}` | Geeft geld, voor het testen. Telt niet mee voor de ranglijst. |
| `/function wt:admin/sterren_nu` | Laat meteen sterren vallen. |
| `/function wt:admin/reus_nu` | Laat meteen de reus komen. |
| `/function wt:admin/spokenuur_nu` | Laat meteen het Spokenuur beginnen. |
| `/function wt:admin/ascensie {toren:1}` | Laat een toren meteen opnieuw beginnen, om de stijlen te bekijken. Let op: de eigenaar moet online zijn en raakt munten, machines en etages kwijt, net als bij een echte Ascensie. Dit kun je niet terugdraaien. |
| `/function wt:admin/machine_herbereken` | Rekent de prijs van het huidige onderdeel van de Sterrenmachine opnieuw uit voor wie er nu online is. Handig als iemand is gestopt. |
| `/function wt:admin/familiar` | Geeft iedereen met een toren meteen een familiar, om te testen. |
| `/function wt:admin/intro_uit` en `intro_aan` | Nieuwe spelers zien de intro niet meer, of juist weer wel. |
| `/function wt:admin/bouwmodus_aan` en `bouwmodus_uit` | Creative aan of uit voor jezelf. |
| `/function wt:admin/herstel` | Bouwt alle torens opnieuw op vanuit de opgeslagen niveaus. |

Gewone commando's zoals `/gamemode` geven geen bevestiging in de chat. Dat staat uit, zodat spelers geen technische meldingen zien als ze iets kiezen in het Toverboek. Terugzetten: `/gamerule send_command_feedback true`.

De torens tellen met de klok mee: 1 paars, 2 blauw, 3 turquoise, 4 groen, 5 geel, 6 oranje, 7 rood, 8 roze.

## Iets aanpassen

1. Open `instellingen.toml` en verander prijzen, tijden, namen of teksten.
2. Verhoog `versie` bovenin met 1. Dan werken de torens hun teksten en knoppen vanzelf bij.
3. Draai `python3 generator/genereer.py` (Python 3.11 of nieuwer). Met `python3 generator/eco.py` zie je hoe lang elke etage en elke Ascensie duurt.
   Wil je alle prijzen opnieuw laten uitrekenen na een andere streeftijd? `python3 generator/afstellen.py` drukt ze af (eerst `pip install scipy`).
   Andere producten of plaatjes? `python3 generator/texturepack.py` maakt het texture pack opnieuw (eerst `pip install pillow numpy`).
4. Vervang de zip in `world/datapacks/` en herstart de server. Geld, machines en etages blijven bewaard.

Maak voor elke update een kopie van de map `world`.
