"""Versieringen kopen, uitproberen en kiezen in het Toverboek. Wat je gekocht hebt staat als bits in wt.sier en wt.sier2."""
import waren
from ascensie import O
from eco import S
from pak import T, TMP, TORENS, j
from versiering import LIJST, SCORE

W, PER_VAK, MLD = S["versierwinkel"], 30, 10**9
SCORES = ["sier", "sier2"]
MENU, PLEK_NR, GEEN_NR, BEKIJK_NR, KOOP_NR, KIES_NR, PROEF_NR = 4, 700, 710, 720, 800, 300, 860
TELLEN = 20                                  # zo lang duurt uitproberen
# plaatje naast de naam: een gewoon Minecraft-plaatje; het texture pack tekent er de echte versiering overheen
PLAAT = {"toverster": "mojang_banner_pattern", "draak": "piglin_banner_pattern", "maan": "flow_banner_pattern", "regenboog": "guster_banner_pattern", "vos": "flower_banner_pattern", "uil": "globe_banner_pattern", "hert": "creeper_banner_pattern", "eenhoorn": "skull_banner_pattern",
         "feest": "glow_berries", "maanlicht": "sea_pickle", "vuur": "lantern", "ster": "copper_lantern", "glazen": "glow_item_frame", "pompoenlicht": "pumpkin_pie", "kaarsen": "candle", "blauwvuur": "soul_campfire",
         "glitter": "raw_gold", "vonken": "charcoal", "bloesem": "pink_dye", "krans": "yellow_dye", "sneeuw": "powder_snow_bucket", "vliegjes": "lime_dye", "poollicht": "disc_fragment_5", "onweer": "trident",
         "pompoenen": "pumpkin_seeds", "ketels": "cauldron", "krijsplant": "flower_pot", "harnas": "iron_horse_armor", "spuwer": "flint", "schaak": "nether_brick", "wilg": "mangrove_propagule", "hond": "wolf_armor",
         "klimop": "kelp", "portret": "filled_map", "roos": "item_frame", "klok": "compass_00", "vuurkop": "ominous_bottle",
         "vogels": "paper", "boeken": "writable_book", "uilen": "goat_horn", "spoken": "ghast_tear", "feniks": "cod", "trein": "minecart", "planeten": "brush", "torendraak": "saddle"}
BELONING = {q["beloning"]: q for q in S["prestaties"] if q.get("beloning")}


def vak(i):
    n, bit = divmod(i - 1, PER_VAK)
    return SCORES[n], 2 ** bit


def plaat(i):
    return {"type": "object", "atlas": "minecraft:items", "sprite": f"minecraft:item/{PLAAT[LIJST[i - 1]['id']]}"}


def heb_ik(i):
    """Zet #k op 1 als je nummer i hebt."""
    score, bit = vak(i)
    return [f"scoreboard players set #m {TMP} {bit}", f"function wt:sier/heeft_{score}"]


def maak(p):
    assert len(LIJST) <= len(SCORES) * PER_VAK and set(PLAAT) == {v["id"] for v in LIJST} and len(set(PLAAT.values())) == len(PLAAT)
    assert all(v["prijs"] > 0 and v["soort"] in waren.ZELDZAAM for v in LIJST)
    for score in SCORES:
        p.zet(f"sier/heeft_{score}", [f"{O} #k {TMP} = @s wt.{score}", f"{O} #k {TMP} /= #m {TMP}", f"{O} #k {TMP} %= #n {TMP}"])
    # wat je met een prestatie verdient krijg je erbij, ook als je hem al lang geleden haalde
    p.zet("sier/begin", [f"scoreboard players add @s wt.{s} 0" for s in (*SCORES, *SCORE.values())] + [f"scoreboard players set #n {TMP} 2"]
          + [f"execute if entity @s[advancements={{wt:p/{BELONING[v['id']]['id']}=true}}] run function wt:sier/bij{i}" for i, v in enumerate(LIJST, 1) if v["id"] in BELONING])
    toren = ["function wt:sier/begin", "execute unless score @s wt.toren matches 1.. run return run tellraw @s " + j({"text": T["eerst_toren"], "color": "yellow"})]
    for i, v in enumerate(LIJST, 1):
        per_stuk(p, i, v, toren)
    for k, (plek, score) in enumerate(SCORE.items()):
        p.zet(f"sier/geen{k}", toren + [f"scoreboard players set @s wt.{score} 0", "function wt:speler/versier"])
        bladzij(p, k, plek, score, toren)
    for t in TORENS:                         # wordt uitgevoerd als de eigenaar
        p.zet(f"sier/proef{t}", [f"scoreboard players remove #t{t} wt.vproef 1", f"execute if score #t{t} wt.vproef matches 1.. run return 0", f"function wt:t{t}/versier_van"])
    p.zet("speler/versier", [f"execute if score @s wt.toren matches {t} in minecraft:overworld run function wt:t{t}/versier_van" for t in TORENS])
    menu(p, toren)


def per_stuk(p, i, v, toren):
    score, bit = vak(i)
    keuze, kleur = SCORE[v["plek"]], waren.ZELDZAAM[v["soort"]]["kleur"]
    p.zet(f"sier/bij{i}", heb_ik(i) + [f"execute if score #k {TMP} matches 0 run {O} @s wt.{score} += #m {TMP}"])
    p.zet(f"sier/kies{i}", toren + heb_ik(i) + [f"execute if score #k {TMP} matches 0 run return 0", f"execute if score @s wt.{keuze} matches {i} run return run function wt:sier/geen{list(SCORE).index(v['plek'])}",
                                                 f"scoreboard players set @s wt.{keuze} {i}", "function wt:speler/versier", "execute at @s run playsound block.amethyst_block.chime player @s ~ ~ ~ 1 1.2",
                                                 "title @s actionbar " + j([{"text": "✔ "}, plaat(i), {"text": " " + v["naam"], "color": kleur}]), "scoreboard players set @s wt.meld 8"])
    groot = v["soort"] in ("episch", "legendarisch")
    p.zet(f"sier/koop{i}", toren + heb_ik(i) + [f"execute if score #k {TMP} matches 1 run return 0", f"scoreboard players set #ph {TMP} {v['prijs'] // MLD}", f"scoreboard players set #pl {TMP} {v['prijs'] % MLD}", "function wt:speler/betaal",
                                                 f"execute if score #ok {TMP} matches 0 run return 0", f"function wt:sier/bij{i}", f"scoreboard players set @s wt.{keuze} {i}", "function wt:speler/versier",
                                                 "tellraw @s " + j([{"text": W["gekocht"], "color": "light_purple"}, plaat(i), {"text": " " + v["naam"], "color": kleur}, {"text": "\n" + v["uitleg"], "color": "gray"}]),
                                                 "execute at @s run particle end_rod ~ ~1 ~ .5 .8 .5 .06 30 normal", "execute at @s run playsound entity.player.levelup player @a[distance=..12] ~ ~ ~ .5 1.4"]
          + (["tellraw @a[scores={wt.gezien=1..}] " + j([{"selector": "@s"}, {"text": W["pronk"], "color": "gray"}, plaat(i), {"text": " " + v["naam"], "color": kleur, "bold": v["soort"] == "legendarisch"}, {"text": "!", "color": "gray"}])] if groot else [])
          + (["execute at @s run playsound ui.toast.challenge_complete player @a[distance=..40] ~ ~ ~ .7 1"] if groot else []))
    p.zet(f"sier/probeer{i}", toren + [f"execute if score @s wt.toren matches {t} run function wt:sier/toon{t} {{s:\"{keuze}\",i:{i}}}" for t in TORENS]
          + ["tellraw @s " + j([plaat(i), {"text": " " + v["naam"], "color": kleur}, {"text": "\n" + W["probeer_nu"], "color": "gray"}])])
    knop, prijs = waren.knop, waren.prijs_tekst(v["prijs"])
    ook = [f"{W['ook']}{uitleg_van(BELONING[v['id']])}."] if v["id"] in BELONING else []
    uitleg = " ".join([v["uitleg"] + ("" if v["uitleg"][-1] in ".!" else "."), T["prijs"].format(prijs=prijs) + ".", *ook])
    p.zet(f"sier/bekijk{i}", toren + heb_ik(i) + [f"execute if score #k {TMP} matches 1 run return run function wt:sier/kies{i}", "data modify storage wt:menu a set value " + j([
        knop(W["koop"].format(prijs=prijs), KOOP_NR + i, "", "green", 240, plaat(i)), knop(W["probeer"], PROEF_NR + i, W["probeer_uitleg"], "aqua", 240), knop(W["terug"], PLEK_NR + 1 + list(SCORE).index(v["plek"]), "", "gray", 240)])]
          + waren.toon(f"{v['naam']} · {v['soort']}", uitleg, 1))


def uitleg_van(q):
    import prestaties
    u = prestaties.uitleg(q)
    return u[0].lower() + u[1:]


def bladzij(p, k, plek, score, toren):
    """Alle versieringen voor een plek, van goedkoop naar duur."""
    erbij, r, knop = "data modify storage wt:menu a append value ", ["data modify storage wt:menu a set value []"], waren.knop
    for i in sorted((i for i, v in enumerate(LIJST, 1) if v["plek"] == plek), key=lambda i: LIJST[i - 1]["prijs"]):
        v, prijs = LIJST[i - 1], waren.prijs_tekst(LIJST[i - 1]["prijs"])
        kleur = waren.ZELDZAAM[v["soort"]]["kleur"]
        doe = lambda als, *q: f"execute if score #k {TMP} matches {als} run {erbij}{j(knop(*q))}"
        r += heb_ik(i) + [doe(f"1 unless score @s wt.{score} matches {i}", v["naam"] + W["van_jou"], KIES_NR + i, v["uitleg"], kleur, 198, plaat(i)), doe(f"1 if score @s wt.{score} matches {i}", "✔ " + v["naam"], KIES_NR + i, v["uitleg"], "yellow", 198, plaat(i)),
                          doe("0", f"{v['naam']} · {prijs}", BEKIJK_NR + i, f"{v['uitleg']}\n{v['soort'].capitalize()}", "gray" if kleur == "white" else kleur, 198, plaat(i))]
    titel, onder, geen = W["plekken"][plek]
    r += [erbij + j(knop(geen, GEEN_NR + k, "", "gray", 198)), erbij + j(knop(W["terug"], MENU, "", "gray", 198))]
    p.zet(f"sier/plek{k}", toren + r + waren.toon(titel, f"{onder}. {W['uitleg']}", 2))


def menu(p, toren):
    knoppen = []
    for k, (plek, score) in enumerate(SCORE.items()):
        titel, onder, _ = W["plekken"][plek]
        duurste = max((i for i, v in enumerate(LIJST, 1) if v["plek"] == plek), key=lambda i: LIJST[i - 1]["prijs"])
        knoppen.append(waren.knop(titel, PLEK_NR + 1 + k, onder, ("gold", "yellow", "green", "aqua", "light_purple", "white")[k], 240, plaat(duurste)))
    p.zet("sier/menu", toren + ["data modify storage wt:menu a set value " + j(knoppen)] + waren.toon(W["knop"], W["uitleg"], 1))
    m = f"execute if score #m {TMP} matches "
    n = len(LIJST)
    for naam, nr, rij in (("kies", KIES_NR, range(1, n + 1)), ("bekijk", BEKIJK_NR, range(1, n + 1)), ("koop", KOOP_NR, range(1, n + 1)), ("probeer", PROEF_NR, range(1, n + 1)), ("geen", GEEN_NR, range(len(SCORE)))):
        p.zet(f"sier/doe_{naam}", [m + f"{nr + i} run return run function wt:sier/{naam}{i}" for i in rij])
    for t in TORENS:                         # uitproberen: alleen de toren verandert, jouw eigen keuze blijft bewaard
        p.zet(f"sier/toon{t}", [f"function wt:t{t}/versier_van", f"$scoreboard players set #t{t} wt.$(s) $(i)", f"scoreboard players set #t{t} wt.vproef {TELLEN * 2}", f"function wt:t{t}/versier"])


def menu_regels(m):
    n = len(LIJST)
    return [m + f"{MENU} run return run function wt:sier/menu"] + [m + f"{PLEK_NR + 1 + k} run return run function wt:sier/plek{k}" for k in range(len(SCORE))] + [
        m + f"{nr + a}..{nr + b} run return run function wt:sier/doe_{naam}" for naam, nr, a, b in (("kies", KIES_NR, 1, n), ("geen", GEEN_NR, 0, len(SCORE) - 1), ("bekijk", BEKIJK_NR, 1, n), ("koop", KOOP_NR, 1, n), ("probeer", PROEF_NR, 1, n))]
