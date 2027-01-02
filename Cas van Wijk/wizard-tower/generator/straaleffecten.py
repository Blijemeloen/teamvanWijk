"""De gekke effecten van de duurdere stralen, op de plek van wie geraakt is. Alles verdwijnt vanzelf weer."""
import math

import feniksmodel
from fx import groei, knal, teken
from pak import num
from straalvormen import FEL, GEEN, deel, kaal, mooi, quat, rgb, stof, teken_nbt, vorm, vuur

ZICHT = f"{FEL},view_range:4f"
OP = quat("x", -90)                          # een lichtbundel rechtop zetten: de kop wijst omhoog
GELUID = lambda naam, v=1, t=1, ver=40: f"playsound {naam} player @a[distance=..{ver}] ~ ~ ~ {v} {t}"


def glas(blok, t, s, q=GEEN, eigenschap=""):
    return f'{ZICHT},block_state:{{id:"minecraft:{blok}"{eigenschap}}},{vorm(t, s, q)}'


def sprite(merk, t, s, q=GEEN, vrij=False):
    """Een plaatje of model uit het texture pack."""
    return ('billboard:"center",' if vrij else "") + f"{ZICHT},{mooi(merk)},{vorm(t, s, q)}"


def plek(straal, hoek, y=0.0):
    return f"~{num(straal * math.cos(hoek))} ~{num(y)} ~{num(straal * math.sin(hoek))}"


def bijzonder(p, fx):
    natuur(fx)
    weer(fx)
    wezens(p, fx)
    hemels(fx)
    feest(fx)
    hoofd(p)
    fx.zet("botsing", [knal(6.5, "ffe080", "ffffff"), knal(4, "ffffff", "ffb040", wacht=3), (*teken("✦", "ffffff", .1, 1, 5)[:3], {1: [groei(4, (0, -1.6, 0), (13,) * 3)], 6: [groei(4, (0, 0, 0), (.1,) * 3)]}, 11)],
           ["particle electric_spark ~ ~ ~ .3 .3 .3 1.4 130 force", "particle firework ~ ~ ~ .1 .1 .1 .35 90 force", "particle end_rod ~ ~ ~ .1 .1 .1 .25 60 force", GELUID("entity.generic.explode", .9, 1.5, 60), GELUID("block.bell.resonate", 1, 1.6, 60), GELUID("entity.lightning_bolt.impact", .8, 1.6, 60)])


def natuur(fx):
    # ijs: vier schotsen groeien om je heen en breken weer
    ijs = []
    for k, (x, z, h, b) in enumerate(((-.5, -.2, 2.1, .5), (.15, -.45, 1.5, .55), (-.15, .2, 1.1, .6), (.3, .25, 1.8, .4))):
        q = quat("z", (-9, 7, -5, 8)[k])
        ijs.append(("block_display", "~ ~ ~", glas(["ice", "packed_ice", "blue_ice", "ice"][k], (x, 0, z), (b, .05, b), q), {1: [groei(4, (x, 0, z), (b, h, b), q)], 22: [groei(5, (x, -.3, z), (b, .02, b), q)] + (['particle block{block_state:"minecraft:ice"} ~ ~1 ~ .4 .6 .4 0 50 force', GELUID("block.glass.break", .7, 1.5, 24)] if k == 0 else [])}, 28))
    fx.zet("ijs", ijs)
    plas = lambda s, h: ((-s / 2, .02, -s / 2), (s, h, s))
    blub = {1: [groei(4, *plas(2.2, .14))], 9: [groei(4, *plas(1.5, .5))], 14: [groei(4, *plas(2, .12))], 24: [groei(6, *plas(.1, .02))]}
    fx.zet("slijm", [("block_display", "~ ~ ~", glas("slime_block", *plas(.3, .5)), blub, 31)])
    fx.zet("honing", [("block_display", "~ ~ ~", glas("honey_block", *plas(.3, .5)), blub, 31)])
    # een plas inkt met slierten die opkringelen
    sliert = {t: [stof("101830", 1.8, plek(.5 + .02 * t, .45 * t + h, .1 * t), .05, 2) for h in (0, 2.1, 4.2)] for t in range(1, 22)}
    fx.zet("inkt", [("block_display", "~ ~ ~", glas("black_concrete", *plas(.3, .03)), {**sliert, 1: [groei(5, *plas(2.3, .03))], 24: [groei(6, *plas(.1, .01))]}, 31)])
    bloem = []
    for k, naam in enumerate(["pink_tulip", "allium", "cornflower", "white_tulip", "azure_bluet", "pink_tulip", "lily_of_the_valley", "allium"]):
        bloem.append(("block_display", plek(1.15, math.tau * k / 8), glas(naam, (0, 0, 0), (.01,) * 3), {1 + k: [groei(6, (-.7, 0, -.7), (1.4,) * 3)], 50 + k: [groei(7, (0, 0, 0), (.01,) * 3)]}, 60 + k))
    fx.zet("bloemen", bloem)
    # kristallen schieten in een kring omhoog, schuin naar buiten
    punten = []
    for k in range(7):
        h = math.tau * k / 7
        s = (1.5, 1.1, 1.8)[k % 3]
        q = quat("z", 0) if k % 2 else quat("x", 0)
        punten.append(("block_display", plek(.85 + .25 * (k % 2), h), glas(("amethyst_cluster", "large_amethyst_bud")[k % 2], (0, 0, 0), (.01,) * 3, q, ',properties:{facing:"up"}'),
                       {1 + k // 2: [groei(3, (-s / 2, 0, -s / 2), (s,) * 3, q), *([GELUID("block.amethyst_cluster.place", 1, .9 + .1 * k, 24)] if k % 2 == 0 else [])], 30: [groei(6, (0, -.2, 0), (.01,) * 3, q)]}, 37))
    fx.zet("kristal", punten)
    # een kolk van herfstblaadjes, en een wervelwind: deeltjes die in een spiraal omhoog draaien
    blad = lambda c, q: f"particle tinted_leaves{{color:{rgb(c) + [1.0]}}} {q} .05 .05 .05 0 2 force"
    kolk = {t: [blad("e85a10", plek(1.2, t * .5, .12 * t)), blad("ffb020", plek(1.2, t * .5 + 2.1, .12 * t)), blad("c02810", plek(1.2, t * .5 + 4.2, .12 * t))] for t in range(1, 24)}
    wind = {t: [f"particle cloud {plek(.5 + .045 * t, t * .9 + h, .11 * t)} 0 0 0 0 1 force" for h in (0, 2.1, 4.2)] + ([GELUID("entity.breeze.idle_air", .8, 1.4, 24)] if t % 9 == 1 else []) for t in range(1, 26)}
    leeg = f"{ZICHT},{mooi('niets')},{vorm((0, 0, 0), (.01,) * 3)}"
    fx.zet("herfst", [("item_display", "~ ~ ~", leeg, kolk, 25)])
    fx.zet("wervel", [("item_display", "~ ~ ~", leeg, wind, 27)])
    heet = {t: [deel("falling_lava", "~ ~2 ~", .5, 0, 3), vuur("~ ~.3 ~", .7, 6, 1.5)] + ([deel("lava", "~ ~.2 ~", .5, 0, 2), GELUID("block.lava.pop", 1, .9, 20)] if t % 5 == 0 else []) for t in range(1, 24)}
    fx.zet("lava", [("block_display", "~ ~ ~", glas("magma_block", *plas(.3, .1)), {**heet, 1: [groei(4, *plas(2, .1))], 24: [groei(5, *plas(.1, .01))]}, 30)])
    # bellen: met het texture pack een glimmende zeepbel, anders een blokje gekleurd glas
    zeep = lambda kleur, blok, punten, duur, knap, waar="~ ~ ~": [("item_display", waar, f'billboard:"center",{ZICHT},{mooi("bel", (kleur,))},{vorm((0, 0, 0), (.05,) * 3)}', {**{t: [groei(d, (0, y, 0), (s, hoog, s))] for t, d, y, s, hoog in punten}, duur: knap}, duur),
                                                                  ("item_display", waar, f"{ZICHT},{kaal(blok)},{vorm((0, 0, 0), (.05,) * 3)}", {t: [groei(d, (0, y, 0), (s * .7, hoog * .7, s * .7))] for t, d, y, s, hoog in punten}, duur)]
    bellen = []
    for k, (c, blok, h, s) in enumerate((("80ff50", "lime_stained_glass", 0, .8), ("c060ff", "purple_stained_glass", 1.3, 1), ("80ff50", "lime_stained_glass", 2.5, .7), ("c060ff", "purple_stained_glass", 3.8, .9), ("a0ff80", "lime_stained_glass", 5.1, .8))):
        y = 1 + .4 * (k % 3)
        bellen += zeep(c, blok, [(1 + 2 * k, 14, y, s, s)], 16 + 2 * k, [f"particle item_slime ~ ~{y} ~ .2 .2 .2 0 8 force", GELUID("block.bubble_column.bubble_pop", 1, .8 + .15 * k, 20)], plek(.75, h, .3))
    fx.zet("brouwsel", bellen)
    fx.zet("bubbel", zeep("90ecff", "light_blue_stained_glass", [(1, 5, .1, 2.9, 2.9), (6, 5, .8, 3.1, 2.8), (11, 5, 1.6, 2.8, 3.1), (16, 5, 2.3, 3, 2.9)], 22, ["particle bubble_pop ~ ~2.3 ~ .7 .7 .7 .02 50 force", GELUID("block.bubble_column.bubble_pop", 1, 1, 24)], "~ ~1 ~"))


def weer(fx):
    """Bliksem: een felle flits uit de lucht die drie keer naslaat."""
    flits = []
    for k, (t, dik, h) in enumerate(((1, 3.4, 0), (4, 2.4, 70), (7, 3, 140))):
        aan, uit = vorm((0, 6, 0), (dik, dik, 4), maalq(h)), vorm((0, 6, 0), (.01, .01, 4), maalq(h))
        zet = lambda v: f"data merge entity @s {{start_interpolation:0,interpolation_duration:0,{v}}}"
        flits.append(("item_display", "~ ~ ~", f"{ZICHT},{mooi('straal_bliksem')},{uit}", {t: [zet(aan), f"particle electric_spark ~ ~3 ~ .1 2.5 .1 .1 40 force", "particle electric_spark ~ ~.2 ~ .2 .1 .2 1 30 force"], t + 2: [zet(uit)]}, t + 3))
    fx.zet("bliksem", [*flits, knal(4.5, "ffe840", "ffffff", "~ ~.4 ~", 1)], [GELUID("entity.lightning_bolt.thunder", .4, 1.5, 60)])
    # een kring van vonken die om je heen kruipt
    schok = []
    for k in range(4):
        h = 90 * k
        r = math.radians(h)
        a, b = ((.75 * math.sin(r), .5 + .35 * k, .75 * math.cos(r)), (1, 1, .55)), ((.75 * math.sin(r + 1), .9 + .2 * k, .75 * math.cos(r + 1)), (1.3, 1.3, .7))
        schok.append(("item_display", "~ ~ ~", sprite("straal_knetter", *a, quat("y", h + 90)), {k + 1: [groei(3, *b, quat("y", h + 147))], k + 5: [groei(3, *a, quat("y", h + 204))], k + 9: [groei(3, b[0], (.01,) * 3, quat("y", h + 204))]}, 14 + k))
    fx.zet("schok", schok)
    # noorderlicht: doeken van licht om je heen
    doek = []
    for k in range(5):
        h = 72 * k
        r = math.radians(h)
        s = (1.5 * math.sin(r), 1.5, 1.5 * math.cos(r))
        doek.append(("item_display", "~ ~ ~", sprite("straal_noorderlicht", (0, .2, 0), (.1, .1, .1), quat("y", h + 90)), {1: [groei(8, s, (4, 4, .7), quat("y", h + 90))], 9: [groei(12, (1.5 * math.sin(r + .7), 1.9, 1.5 * math.cos(r + .7)), (4.6, 4.6, .8), quat("y", h + 130))], 21: [groei(9, (0, 3.5, 0), (.02,) * 3, quat("y", h + 170))]}, 30))
    fx.zet("noorderlicht", doek, [stof("30ffa0", 2, "~ ~1.5 ~", 1, 20), stof("a050ff", 2, "~ ~1.5 ~", 1, 20)])


def maalq(hoek):
    """Rechtop, en daarna om zijn eigen as gedraaid."""
    a, b = math.radians(-90) / 2, math.radians(hoek) / 2
    q = (math.cos(b) * math.sin(a), math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b) * math.cos(a))
    return "[" + ",".join(f"{num(v)}f" for v in q) + "]"


def wezens(p, fx):
    # drie paarse klauwen halen uit
    r = []
    for k in range(3):
        x, q = -.65 + .6 * k, quat_maal("z", 35, "x", -90)
        r.append(("item_display", "~ ~1.1 ~", sprite("straal_draak", (x + .7, 1, .6), (.6, .6, .02), q), {2 + k: [groei(3, (x, 0, .6), (1.1, 1.1, 1), q)], 8 + k: [groei(3, (x - .5, -.8, .6), (.02, .02, .3), q)]}, 13 + k))
        r.append(("item_display", "~ ~1.1 ~", f"{ZICHT},{kaal('magenta_concrete')},{vorm((x + .7, 1, .6), (.05, .05, .05), quat('z', -35))}", {2 + k: [groei(3, (x, 0, .6), (.09, 2.4, .05), quat("z", -35))], 9 + k: [groei(3, (x - .5, -.8, .6), (.01, .2, .01), quat("z", -35))]}, 13 + k))
    fx.zet("klauw", [*r, knal(5, "b030ff", "ff40d0", "~ ~1 ~", 1)], [GELUID("entity.ender_dragon.hurt", .7, 1.3, 30)])
    feniks_op(fx)
    # vleermuizen fladderen alle kanten op
    fladder = []
    for k in range(9):
        h, y = math.tau * k / 9, .6 + .5 * (k % 3)
        ver = lambda s, op: groei(7, (s * math.cos(h + .2 * s), op, s * math.sin(h + .2 * s)), (.9,) * 3)
        fladder.append(("item_display", "~ ~ ~", sprite("vleer", (0, y, 0), (.1,) * 3, GEEN, True), {1: [ver(1.2, y + .4)], 8: [ver(2.4, y + .2)], 15: [ver(3.8, y + 1.2)], 22: [groei(5, (5 * math.cos(h + 1), y + 2, 5 * math.sin(h + 1)), (.02,) * 3)]}, 28))
    fx.zet("vleermuizen", fladder)
    # drie spookjes draaien om je heen omhoog
    fx.zet("spook", [("item_display", "~ ~ ~", sprite("spookje", (0, .5, 0), (.1,) * 3, GEEN, True), {1 + 6 * s: [groei(6, (1.1 * math.cos(h + 1.2 * s), .6 + .42 * s, 1.1 * math.sin(h + 1.2 * s)), (1, 1, 1))] for s in range(5)} | {31: [groei(6, (0, 3.6, 0), (.02,) * 3)], 16: [deel("soul", "~ ~1.5 ~", .6, .02, 6)]}, 38) for h in (0, 2.09, 4.19)])
    # schaduwen: zwarte slierten kruipen omhoog
    fx.zet("schaduw", [("item_display", "~ ~ ~", sprite("straal_schaduw", (.8 * math.cos(h), .1, .8 * math.sin(h)), (.5, .5, .02), maalq(0)), {1 + k: [groei(7, (.7 * math.cos(h + .8), 1.2, .7 * math.sin(h + .8)), (1.5, 1.5, .8), maalq(40))], 12 + k: [groei(6, (.3 * math.cos(h + 1.6), 2.6, .3 * math.sin(h + 1.6)), (.05, .05, .6), maalq(80))]}, 20 + k) for k, h in enumerate(math.tau * q / 6 for q in range(6))],
           ["particle soul_fire_flame ~ ~.2 ~ .6 .1 .6 .02 20 force"])
    # kraken: acht armen komen uit de grond en krullen om je heen
    armen = []
    for k in range(8):
        h = math.tau * k / 8
        x, z = 1.35 * math.cos(h), 1.35 * math.sin(h)
        uit_, in_ = kantel(h, 18), kantel(h, -24)
        armen.append(("item_display", "~ ~ ~", sprite("tentakel", (x, -.2, z), (.5, .05, .5), uit_), {1 + k % 3: [groei(5, (x, 0, z), (1.1, 1.5, 1.1), uit_)], 9 + k % 3: [groei(6, (x, 0, z), (1, 1.45, 1), in_)], 20 + k % 2: [groei(6, (x, 0, z), (1.1, 1.5, 1.1), kantel(h, -8))], 30: [groei(6, (x, -.3, z), (.6, .03, .6), uit_)]}, 37))
        armen.append(("item_display", "~ ~ ~", f"{ZICHT},{kaal('prismarine')},{vorm((x, 0, z), (.25, .05, .25), uit_)}", {1 + k % 3: [groei(5, (x * 1.1, .8, z * 1.1), (.22, 1.8, .22), uit_)], 9 + k % 3: [groei(6, (x * .8, .8, z * .8), (.22, 1.8, .22), in_)], 30: [groei(6, (x, -.1, z), (.1, .03, .1), uit_)]}, 37))
    fx.zet("kraken", armen, [GELUID("entity.elder_guardian.flop", 1, .7, 40), "particle splash ~ ~.2 ~ 1.4 .1 1.4 0 120 force"])
    # de maanwolf rent een rondje om je heen
    ren = {t: [*(["rotate @s ~ ~"] if t == 1 else []), "execute at @s run rotate @s ~14 ~", "execute at @s positioned ^-1.7 ^.5 ^ run particle end_rod ~ ~ ~ .1 .1 .1 .01 1 force"] for t in range(1, 30)}
    for t in range(1, 30, 4):
        ren[t].append(groei(2, (-1.7, .75 if t % 8 == 1 else .5, 0), (1.3,) * 3, quat("x", -12 if t % 8 == 1 else 10)))
    ren[30] = [groei(5, (-1.7, 1.6, 2), (.02,) * 3)]
    fx.zet("wolf", [("item_display", "~ ~ ~", "teleport_duration:1," + sprite("wolf", (-1.7, .5, 0), (.1,) * 3), ren, 36)], [GELUID("entity.wolf_big.ambient", 1, .7)])


def quat_maal(a, g, b, h):
    """Eerst h graden om b, daarna g graden om a."""
    from draakmodel import X, Y, Z, maal, q_as
    as_ = {"x": X, "y": Y, "z": Z}
    return "[" + ",".join(f"{num(v)}f" for v in maal(q_as(as_[a], g), q_as(as_[b], h))) + "]"


def kantel(h, graden):
    """Rechtop staan en daarna naar buiten (plus) of naar het midden (min) leunen; de platte kant naar het midden."""
    from draakmodel import Y, maal, q_as
    buiten = (math.sin(h), 0, -math.cos(h))
    return "[" + ",".join(f"{num(v)}f" for v in maal(q_as(buiten, graden), q_as(Y, -math.degrees(h)))) + "]"


def feniks_op(fx):
    """Uit de vlammen stijgt de feniks op: vier vleugelslagen omhoog, en dan is hij weg."""
    r = []
    for n, d in enumerate(feniksmodel.DELEN):
        tijd = {1 + 4 * k: [f"data merge entity @s {{start_interpolation:0,interpolation_duration:4,{feniksmodel.zet(d, k, 1.1 + .22 * k, (0, .8 * k, 0))}}}"] for k in range(7)}
        tijd[29] = [groei(5, (0, 7.5, 0), (.02,) * 3)]
        r.append(("item_display", "~ ~.6 ~", f"{ZICHT},{d[1]},{feniksmodel.zet(d, 0, .15)}", tijd, 35))
    vlam = {t: [vuur(f"~ ~{num(.18 * t)} ~", .35, 12, 1.7), f"particle firework ~ ~{num(.18 * t)} ~ .1 .1 .1 .05 2 force"] + ([GELUID("entity.phantom.flap", 1, 1.3, 30)] if t % 8 == 2 else []) for t in range(2, 30, 2)}
    vlam[31] = ["particle firework ~ ~6 ~ .2 .2 .2 .25 60 force", "particle lava ~ ~6 ~ .4 .4 .4 0 12 force", GELUID("entity.firework_rocket.large_blast", 1, 1.2, 50)]
    r.append(("item_display", "~ ~.6 ~", f"{ZICHT},{mooi('niets')},{vorm((0, 0, 0), (.01,) * 3)}", vlam, 32))
    fx.zet("feniks", [*r, knal(3.5, "ff8a20", "ffe060", "~ ~7 ~", 30)])


def hemels(fx):
    """Zwart gat, melkweg, sterrenregen en supernova."""
    for naam, y, k in (("gat", "0", 1), ("gat_raak", "1", 1.5)):
        z = "~ ~ ~" if y == "0" else "~ ~1 ~"
        zuig = {t: ["particle portal ~ ~-.5 ~ .2 .2 .2 2.2 45 force", f"particle dust{{color:{rgb('8a4dff')},scale:1.4}} ~ ~ ~ {1.2 * k} {1.2 * k} {1.2 * k} 0 8 force"] for t in range(1, 15, 2)}
        boem = ["particle end_rod ~ ~ ~ .1 .1 .1 .45 110 force", "particle firework ~ ~ ~ .1 .1 .1 .4 70 force", "particle reverse_portal ~ ~ ~ .2 .2 .2 .5 120 force", GELUID("entity.generic.explode", .9, 1.2, 60), GELUID("block.end_portal.spawn", .5, 1.7, 60)]
        bol = lambda s, duur: groei(duur, (0, 0, 0), (s,) * 3)
        fx.zet(naam, [("item_display", z, sprite("kop_gat", (0, 0, 0), (.1,) * 3, GEEN, True), {**zuig, 1: [bol(4.2 * k, 9), *zuig[1]], 11: [bol(.1, 4), *zuig[11]], 15: boem}, 17),
                      ("item_display", z, f"{ZICHT},{kaal('black_concrete')},{vorm((0, 0, 0), (.1,) * 3)}", {1: [bol(1.5 * k, 9)], 11: [bol(.05, 4)]}, 17), knal(7.5 * k, "8a4dff", "40c8ff", z, 15), knal(4 * k, "ffffff", "ffd860", z, 17)])
    schijf = lambda t, s, h: groei(t, (0, 1, 0), (s, s, s), quat_maal("z", 12, "y", h))
    fx.zet("melkweg", [("item_display", "~ ~ ~", sprite("schijf", (0, 1, 0), (.1,) * 3, quat_maal("z", 12, "y", 0)), {1: [schijf(8, 4.5, 80)], 9: [schijf(10, 6.5, 170)], 19: [schijf(10, 6, 260), GELUID("block.beacon.power_select", .8, 1.5)], 29: [schijf(6, .1, 330)]}, 36), knal(5, "90b0ff", "ff80e0", "~ ~1 ~", 33)],
           [stof("ff80e0", 1, "~ ~1 ~", 1.5, 20), stof("60a0ff", 1, "~ ~1 ~", 1.5, 20)] + [f"particle end_rod {plek(.35 * n, .6 * n + h, 1)} 0 0 0 0 1 force" for n in range(1, 9) for h in (0, 2.1, 4.2)])
    val = []
    for k in range(7):                       # vallende sterren
        h = k * 2.4
        x, z = (.5 + .12 * k) * math.cos(h), (.5 + .12 * k) * math.sin(h)
        val.append(("item_display", "~ ~ ~", sprite("kop_sterren", (x, 5, z), (.01,) * 3, GEEN, True), {1 + 3 * k: [f"data merge entity @s {{{vorm((x, 5, z), (1, 1, 1))}}}"], 2 + 3 * k: [groei(5, (x * .8, .2, z * .8), (1, 1, 1))], 7 + 3 * k: [f"particle firework ~{num(x * .8)} ~.3 ~{num(z * .8)} .1 .1 .1 .08 8 force", GELUID("block.amethyst_block.chime", 1, 1.2 + .1 * k, 24)]}, 7 + 3 * k))
        val.append(knal(1.5, "ffe060", "70b0ff", f"~{num(x * .8)} ~.3 ~{num(z * .8)}", 6 + 3 * k))
    fx.zet("sterren", val)
    for naam, z, k in (("nova", "~ ~ ~", 1), ("nova_raak", "~ ~1 ~", 1.3)):
        bol = lambda s, duur: groei(duur, (0, 0, 0), (s,) * 3)
        gloei = {t: [vuur(z, .7 * k, 14, 2)] for t in range(1, 18, 2)}
        fx.zet(naam, [("item_display", z, sprite("kop_supernova", (0, 0, 0), (.1,) * 3, GEEN, True), {1: [bol(5 * k, 10)], 11: [bol(4 * k, 2)], 13: [bol(5.6 * k, 2)], 15: [bol(.1, 3)], 18: ["particle end_rod ~ ~ ~ .1 .1 .1 .5 130 force", "particle lava ~ ~ ~ .5 .5 .5 0 20 force", GELUID("entity.generic.explode", 1, .8, 60), GELUID("entity.firework_rocket.large_blast", 1, .7, 60)]}, 20),
                      ("item_display", "~ ~ ~", f"{ZICHT},{mooi('niets')},{vorm((0, 0, 0), (.01,) * 3)}", gloei, 19), ("item_display", z, f"{ZICHT},{kaal('shroomlight')},{vorm((0, 0, 0), (.1,) * 3)}", {1: [bol(1.5 * k, 10)], 15: [bol(.05, 3)]}, 19),
                      knal(9 * k, "ffb020", "ff5010", z, 17), knal(6 * k, "ffffff", "ffe060", z, 20), knal(10 * k, "ff5010", "ffb020", z, 23)], [GELUID("block.respawn_anchor.charge", 1, .8, 50)])


def feest(fx):
    kleur = ["ff4060", "ffd030", "40d8ff", "60ff70", "d060ff", "ff9020"]
    snipper = {t: [stof(kleur[(t + k) % 6], .9, "~ ~2.6 ~", .9, 2) for k in range(4)] for t in range(3, 26)}
    leeg = f"{ZICHT},{mooi('niets')},{vorm((0, 0, 0), (.01,) * 3)}"
    fx.zet("feest", [("item_display", "~ ~ ~", leeg, snipper, 27)] + [knal(2.2, kleur[k], kleur[(k + 2) % 6], f"{plek(1.5, k * 1.26, 1.4 + .5 * (k % 3))}", 3 * k) for k in range(5)], ["particle totem_of_undying ~ ~1.6 ~ .2 .2 .2 .5 50 force", "particle firework ~ ~1.5 ~ .1 .1 .1 .25 60 force"])
    # een wijsje van acht noten
    wijs = {1 + 3 * k: [f"playsound block.note_block.{'bell' if k % 2 else 'harp'} player @a[distance=..30] ~ ~ ~ 1 {num(2 ** ((n - 12) / 12))}", f"particle note {plek(1, k * .8, 1 + .15 * k)} {num(k / 8)} 0 0 1 0 force"] for k, n in enumerate((3, 7, 10, 15, 14, 10, 12, 15))}
    fx.zet("noten", [("item_display", "~ ~ ~", leeg, wijs, 24)])
    klop = lambda s, y=1.2: groei(4, (0, y - .125 * s, 0), (s,) * 3)
    fx.zet("hart", [("text_display", "~ ~.6 ~", teken_nbt("❤", "ff3070", 1, False), {1: [klop(9)], 5: [klop(7)], 9: [klop(11)], 13: [klop(8)], 17: [klop(12)], 21: [klop(.1, 2.5), "particle heart ~ ~1.5 ~ .8 .6 .8 0 12 force", GELUID("block.note_block.chime", 1, 1.9, 24)]}, 26)])
    kring = lambda t, s, h: groei(t, (0, .06, 0), (s,) * 3, quat("y", h))
    fx.zet("runen", [("item_display", "~ ~ ~", sprite("kring", (0, .06, 0), (.1,) * 3), {1: [kring(6, 3.4, 60)], 7: [kring(12, 3.6, 170), "particle enchant ~ ~1.5 ~ .8 .6 .8 1 60 force"], 19: [kring(8, 3.4, 240)], 27: [kring(5, .1, 300)]}, 33),
                     ("item_display", "~ ~ ~", sprite("kring", (0, 1, 0), (.1,) * 3), {3: [groei(8, (0, 1.2, 0), (2, 2, 2), quat("y", -90))], 11: [groei(12, (0, 2.2, 0), (1.6,) * 3, quat("y", -200))], 24: [groei(5, (0, 2.6, 0), (.05,) * 3, quat("y", -260))]}, 30)], [GELUID("block.enchantment_table.use", 1, .8, 30)])
    munt = lambda n: f'particle item{{item:"minecraft:gold_nugget"}} ~ ~3.2 ~ .8 .1 .8 .02 {n} force'
    fx.zet("goudregen", [("item_display", "~ ~ ~", leeg, {t: [munt(5), 'particle item{item:"minecraft:gold_ingot"} ~ ~3.2 ~ .8 .1 .8 .02 1 force'] + ([GELUID("block.chain.place", .8, 1.6 + .02 * (t % 7), 24), GELUID("entity.experience_orb.pickup", .4, 1 + .03 * t, 24)] if t % 3 == 0 else []) for t in range(1, 30)}, 31)], ["particle wax_on ~ ~1 ~ .7 .9 .7 0 30 force"])


def hoofd(p):
    """Iets op of boven je hoofd, en klein worden. Gaat vanzelf weer over (zie duel/volg). Een oefenpop krijgt het niet."""
    mens = "execute unless entity @s[type=player] run return 0"
    p.zet("straal/kip", [mens, "function wt:duel/kip"])
    p.zet("straal/krimp", [mens, "function wt:duel/hoofd_leeg", "scoreboard players set @s wt.maat 80", "execute unless score @s wt.tover matches 80.. run scoreboard players set @s wt.tover 80", "attribute @s minecraft:scale base set .4", GELUID("entity.puffer_fish.blow_out", 1, 1.7, 24)])
    volg = lambda tag, nbt, tikken: [mens, "function wt:duel/hoofd_leeg", f'summon item_display ~ ~1.85 ~ {{Tags:["wt.volg","wt.hoofd","{tag}","wt.vnieuw"],teleport_duration:1,{nbt}}}', f"scoreboard players set @e[type=item_display,tag=wt.vnieuw] wt.leeft {tikken}", "scoreboard players operation @e[type=item_display,tag=wt.vnieuw] wt.did = @s wt.did", "tag @e[tag=wt.vnieuw] remove wt.vnieuw"]
    p.zet("straal/pompoen", volg("wt.pompoen", f'{FEL},view_range:3f,item:{{id:"minecraft:jack_o_lantern",count:1}},{vorm((0, 0, 0), (.72,) * 3, quat("y", 180))}', 80) + [GELUID("block.pumpkin.carve", 1, 1, 24)])
    wolk = f'item:{{id:"minecraft:gray_wool",count:1,components:{{"minecraft:custom_model_data":{{strings:["wt_wolk"]}}}}}}'
    p.zet("straal/wolk", volg("wt.wolk", f"{FEL},view_range:3f,{wolk},{vorm((0, 0, 0), (1.25, .5, .95))}", 90))
