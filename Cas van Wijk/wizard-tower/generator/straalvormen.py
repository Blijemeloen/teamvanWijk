"""Hoe elke straal eruitziet: de vliegende bol met zijn staart, het spoor, de klap en wat er met een geraakte speler gebeurt.

Alles bestaat uit gewone Minecraft-dingen: witte blokjes met een gekleurde gloed eromheen, tekens en deeltjes. Er is dus geen
texture pack voor nodig. Een straal vliegt naar +z van zijn eigen kijkrichting (^ ^ ^1 is vooruit).
"""
import math

from pak import num

GEEN = "[0f,0f,0f,1f]"
FEL = "brightness:{sky:15,block:15}"


def rgb(hex_):
    return [round(int(hex_[i:i + 2], 16) / 255, 2) for i in (0, 2, 4)]


def stof(hex_, maat, plek="~ ~ ~", spreid=0, n=1):
    return f"particle dust{{color:{rgb(hex_)},scale:{maat}}} {plek} {spreid} {spreid} {spreid} 0 {n} force"


def deel(naam, plek="~ ~ ~", spreid=0.0, snel=0.0, n=1):
    return f"particle {naam} {plek} {spreid} {spreid} {spreid} {snel} {n} force"


def vuur(plek="~ ~ ~", spreid=0.0, n=1, maat=1.5):
    """Oranje gloed. Het gewone vlammetje gebruiken we hiervoor niet: dat is in het texture pack paars."""
    return f"particle dust_color_transition{{from_color:[1.,.82,.25],to_color:[1.,.16,.02],scale:{maat}}} {plek} {spreid} {spreid} {spreid} 0 {n} force"


def vorm(t, s, draai=GEEN):
    f = lambda v: ",".join(f"{num(q)}f" for q in v)
    return f"transformation:{{translation:[{f(t)}],scale:[{f(s)}],left_rotation:{draai},right_rotation:{GEEN}}}"


def quat(as_, graden):
    h = math.radians(graden) / 2
    v = {"x": (math.sin(h), 0, 0), "y": (0, math.sin(h), 0), "z": (0, 0, math.sin(h))}[as_]
    return "[" + ",".join(f"{num(q)}f" for q in (*v, math.cos(h))) + "]"


def balk(nr, gloed, dik=.09, lang=3.4, achter=0.0, x=0.0, y=0.0, blok="white_concrete"):
    """Een lichtstaaf achter de bol: eerst heel kort, en na een tik schiet hij uit tot zijn volle lengte. Geeft (begin, uitgegroeid)."""
    gl = f'Glowing:1b,glow_color_override:{int(gloed, 16)},' if gloed else ""
    basis = f'{{id:"minecraft:block_display",Tags:["wt.sx","wt.s{nr}"],{gl}{FEL},view_range:3f,teleport_duration:1,block_state:{{id:"minecraft:{blok}"}},'
    kort, vol = vorm((x - dik / 2, y - dik / 2, -.1 - achter * .05), (dik, dik, .1)), vorm((x - dik / 2, y - dik / 2, -lang - achter), (dik, dik, lang))
    return basis + kort + "}", f"execute on passengers if entity @s[tag=wt.s{nr}] run data merge entity @s {{start_interpolation:0,interpolation_duration:2,{vol}}}"


def blokje(nr, blok, t, s, gloed=None, draai=GEEN):
    """Een vast onderdeel, bijvoorbeeld een vleugel."""
    gl = f'Glowing:1b,glow_color_override:{int(gloed, 16)},' if gloed else ""
    return f'{{id:"minecraft:block_display",Tags:["wt.sx","wt.s{nr}"],{gl}{FEL},view_range:3f,teleport_duration:1,block_state:{{id:"minecraft:{blok}"}},{vorm(t, s, draai)}}}', None


def spiraal(armen, straal=.34, slagen=8, per=45):
    """Deeltjes die om de straal heen draaien; armen = [(deeltje-functie, beginhoek)]. Fase #sf loopt van 0 tot en met 7."""
    uit = []
    for k in range(slagen):
        for maak, hoek in armen:
            h = math.radians(per * k + hoek)
            uit.append(f"execute if score #sf wt.tmp matches {k} run " + maak(f"^{num(straal * math.cos(h))} ^{num(straal * math.sin(h))} ^"))
    return uit


def boog(maak, straal, n, y=0.0):
    """Een kring van n plekken om je heen, plat op de grond."""
    return [maak(f"~{num(straal * math.cos(math.tau * k / n))} ~{num(y)} ~{num(straal * math.sin(math.tau * k / n))}") for k in range(n)]


def stoot(naam, n, snel, y=.9):
    """Kring van deeltjes die naar buiten schiet."""
    return [f"particle {naam} ~ ~{y} ~ {num(math.cos(math.tau * k / n))} 0 {num(math.sin(math.tau * k / n))} {snel} 0 force" for k in range(n)]


def ding(item, schaal, gloed=None, vast=False, draai=GEEN):
    gl = f'Glowing:1b,glow_color_override:{int(gloed, 16)},' if gloed else ""
    return f'{gl}{FEL},view_range:3f,item:{{id:"minecraft:{item}",count:1,components:{{"minecraft:enchantment_glint_override":false}}}},{"" if vast else chr(34).join(["billboard:", "center", ","])}{vorm((0, 0, 0), (schaal,) * 3, draai)}'


klank = lambda g, v, t: (g, v, t)
VUUR = lambda q: vuur(q, .02, 1, 1.1)
VONK = lambda q: deel("electric_spark", q, .03, .05, 2)


def eenvoudig(kleur, licht, teken="✦"):
    """Gewone stralen: een lichtstaaf in een kleur, met een spoor van gloeiende stipjes."""
    return {"kleur": [kleur], "kop": ding("nether_star", .55, kleur), "staart": [balk(1, kleur), balk(2, kleur, .05, 2.2, 3.4)],
            "spoor": [stof(kleur, 1.1, spreid=.03, n=2), stof(licht, .6, spreid=.09)], "teken": [(teken, kleur, 7)], "klap": [stof(kleur, 1.4, spreid=.35, n=26), deel("end_rod", n=7, snel=.09)],
            "raak": [stof(kleur, 1.5, "~ ~1 ~", .45, 30), deel("firework", "~ ~1 ~", .1, .12, 10)], "klank": [klank("entity.illusioner.cast_spell", .7, 1.7), klank("block.amethyst_block.chime", .8, 1.2)], "klapklank": [klank("block.amethyst_cluster.break", .9, 1.3)]}


def regenboog():
    k = ["ff3030", "ff9020", "ffee30", "40f050", "30b0ff", "5050ff", "d050ff"]
    return {"kleur": k, "kop": ding("nether_star", .7, "ffffff"), "staart": [balk(i + 1, c, .1, 3.2 - .25 * abs(i - 3), .2 * abs(i - 3), 0, .36 - .12 * i) for i, c in enumerate(k)],
            "spoor": [stof(c, 1, f"^ ^{num(.36 - .12 * i)} ^", 0) for i, c in enumerate(k)], "teken": [("✺", "ff9020", 10), ("✦", "30b0ff", 6)],
            "klap": [stof(c, 1.8, spreid=.6, n=9) for c in k] + [deel("firework", n=30, snel=.18)],
            "raak": [regel for i, c in enumerate(k) for regel in boog(lambda q, c=c: stof(c, 1.3, q), .9 + .14 * i, 8, .25 * i + .2)] + [deel("firework", "~ ~1 ~", .2, .25, 40), "effect give @s glowing 2 0 true"],
            "klank": [klank("block.amethyst_block.resonate", 1, 1.6), klank("entity.allay.item_given", .9, 1.3)], "klapklank": [klank("entity.firework_rocket.twinkle", 1, 1.2), klank("entity.firework_rocket.blast", .8, 1.4)]}


def feniks():
    """Een vogel van vuur; zijn vleugels slaan twee keer per seconde."""
    op, neer = quat("z", 32), quat("z", -28)
    op2, neer2 = quat("z", -32), quat("z", 28)
    goud = "ffb020"
    vl = lambda nr, blok, x, lang, z, diep, h: blokje(nr, blok, (x, 0, z), (lang, .07, diep), goud, h)
    delen = [blokje(1, "orange_concrete", (-.22, -.2, -.75), (.44, .4, .95), "ff6010"), blokje(2, "shroomlight", (-.16, .05, .1), (.32, .32, .34), "ff6010"), blokje(3, "gold_block", (-.06, .1, .42), (.12, .1, .24), goud),
             blokje(4, "ochre_froglight", (-.04, .36, .05), (.08, .3, .22), goud),
             vl(5, "shroomlight", .15, 1.5, -.6, .7, op), vl(6, "shroomlight", -1.65, 1.5, -.6, .7, op2), vl(7, "orange_stained_glass", .9, 1.25, -.85, .6, op), vl(8, "orange_stained_glass", -2.15, 1.25, -.85, .6, op2),
             balk(9, "ff3010", .12, 2.8, .7, -.14), balk(10, goud, .12, 3.4, .7, 0, .06), balk(11, "ff3010", .12, 2.8, .7, .14)]
    slag = {}
    for t, a, b in ((3, neer, neer2), (7, op, op2), (11, neer, neer2), (15, op, op2)):
        slag[t] = [f"execute on passengers if entity @s[tag=wt.s{nr}] run data merge entity @s {{start_interpolation:0,interpolation_duration:4,transformation:{{left_rotation:{q}}}}}" for nr, q in ((5, a), (7, a), (6, b), (8, b))]
    return {"kleur": ["ff3010", goud], "kop": ding("fire_charge", .01), "staart": delen, "slag": slag, "spoor": [vuur(spreid=.22, n=3), stof(goud, 1.2, "^.9 ^ ^", .1), stof(goud, 1.2, "^-.9 ^ ^", .1), vuur(spreid=.5, n=3, maat=.9)],
            "teken": [("✹", "ff5010", 13), ("✺", goud, 9)], "klap": [vuur(spreid=.7, n=70, maat=2.2), deel("lava", n=9), deel("firework", n=24, snel=.15)],
            "raak": [*boog(lambda q: vuur(q, .1, 2, 1.8), 1.2, 14, .3), *boog(lambda q: vuur(q, .1, 2, 1.8), 1.9, 20, .6), vuur("~ ~1 ~", .5, 40, 2), deel("lava", "~ ~.5 ~", .2, 0, 8), "function wt:fx/feniks"],
            "klank": [klank("entity.phantom.flap", 1.3, 1.2), klank("item.firecharge.use", .9, 1.1), klank("entity.parrot.imitate.phantom", 1, 1.4)], "klapklank": [klank("entity.blaze.death", .6, 1.6), klank("entity.generic.explode", .5, 1.5)]}


def draak():
    """Een gloeiende drakenkop met een staart van paars vuur."""
    p, r = "b030ff", "ff40d0"
    return {"kleur": [p, r], "kop": ding("dragon_head", 1.5, p, True, quat("y", 180)), "staart": [balk(1, p, .24, 4, .4), balk(2, r, .12, 5.2, .4, .2, .16), balk(3, r, .12, 5.2, .4, -.2, .16), balk(4, "ffffff", .1, 3, 4.4)],
            "spoor": [deel("dragon_breath{power:1.}", spreid=.12, snel=.01, n=3), *spiraal([(lambda q: stof(p, 1.5, q), 0), (lambda q: stof(r, 1.5, q), 180)], .55)],
            "teken": [("✹", p, 14), ("❂", r, 9)], "klap": [deel("dragon_breath{power:1.}", spreid=.3, snel=.12, n=60), stof(p, 2.5, spreid=.8, n=40)],
            "raak": [*stoot("dragon_breath{power:1.}", 24, .2, .3), deel("dragon_breath{power:1.}", "~ ~1 ~", .5, .05, 50), deel("soul_fire_flame", "~ ~1 ~", .3, .1, 30), stof(r, 2, "~ ~1 ~", .6, 24), "function wt:fx/klauw"],
            "klank": [klank("entity.ender_dragon.growl", .55, 1.7), klank("entity.ender_dragon.shoot", .8, 1.3)], "klapklank": [klank("entity.dragon_fireball.explode", .8, 1.2), klank("entity.ender_dragon.flap", 1, .8)]}


def zwart_gat():
    """Een bol van niets met sterren eromheen; bij een treffer zuigt hij alles op en ontploft dan als een ster."""
    p, b = "8a4dff", "40c8ff"
    ring = [blokje(nr, blok, t, (.16,) * 3, c) for nr, blok, t, c in ((2, "white_concrete", (.62, -.08, -.08), "ffffff"), (3, "white_concrete", (-.78, -.08, -.08), b), (4, "white_concrete", (-.08, .62, -.08), p), (5, "white_concrete", (-.08, -.78, -.08), "ffd860"))]
    draai = {t: [f"execute on passengers if entity @s[tag=wt.s{nr}] run data merge entity @s {{start_interpolation:0,interpolation_duration:3,transformation:{{translation:[{num(.7 * math.cos(h) - .08)}f,{num(.7 * math.sin(h) - .08)}f,-.08f]}}}}"
                 for nr, a in ((2, 0), (4, 90), (3, 180), (5, 270)) for h in [math.radians(a + 70 * k)]] for k, t in enumerate((1, 4, 7, 10, 13, 16), 1)}
    return {"kleur": [p, b], "kop": ding("black_concrete", .9, p), "staart": [balk(1, p, .14, 4.4, .3), *ring, balk(6, b, .06, 6.5, .5)], "slag": draai,
            "spoor": [deel("reverse_portal", spreid=.14, snel=.04, n=5), deel("end_rod", spreid=.3, snel=.005), *spiraal([(lambda q: stof(p, 1.3, q), 0), (lambda q: stof(b, 1, q), 120), (lambda q: stof("ffd860", .8, q), 240)], .6)],
            "teken": [("❂", p, 15), ("✺", b, 10), ("✦", "ffffff", 6)], "klap": ["function wt:fx/gat"], "raak": ["function wt:fx/gat_raak", "effect give @s slowness 1 2 true"],
            "klank": [klank("block.end_portal.spawn", .35, 1.9), klank("block.respawn_anchor.deplete", .9, 1.5), klank("block.beacon.activate", .8, 1.7)], "klapklank": [klank("block.respawn_anchor.charge", 1, .6), klank("block.portal.trigger", .35, 1.9)]}


def _vorst():
    v = eenvoudig("70e0ff", "ffffff", "❄")
    v.update(kop=ding("snowball", .5, "70e0ff"), spoor=[deel("snowflake", spreid=.06, snel=.01, n=2), *spiraal([(lambda q: stof("70e0ff", .9, q), 0), (lambda q: stof("ffffff", .8, q), 180)])],
             klap=[deel("snowflake", spreid=.3, snel=.12, n=45), 'particle block{block_state:"minecraft:ice"} ~ ~ ~ .2 .2 .2 0 25 force'],
             raak=[deel("snowflake", "~ ~1 ~", .5, .06, 50), "function wt:fx/ijs", "effect give @s slowness 1 3 true"], klank=[klank("block.glass.break", .5, 1.8), klank("entity.player.hurt_freeze", .6, 1.5)], klapklank=[klank("block.glass.break", 1, 1.3)])
    return v


def _vuurslang():
    v = eenvoudig("ff5a10", "ffd040", "✹")
    v.update(kop=ding("fire_charge", .7, "ff5a10"), spoor=[vuur(spreid=.06, n=2, maat=1.3), *spiraal([(VUUR, 0), (VUUR, 180)], .42)], klap=[vuur(spreid=.5, n=45, maat=1.9), deel("lava", n=5)],
             raak=[vuur("~ ~1 ~", .5, 40, 1.8), *boog(lambda q: vuur(q, .05, 2), 1.3, 14, .5), deel("campfire_cosy_smoke", "~ ~1.6 ~", .2, .02, 6)], klank=[klank("item.firecharge.use", .9, 1.3), klank("entity.blaze.shoot", .5, 1.5)], klapklank=[klank("block.fire.extinguish", .6, 1.5), klank("entity.blaze.hurt", .5, 1.6)])
    return v


def _slijm():
    v = eenvoudig("60e040", "c0ff80", "✿")
    drup = lambda q: f'particle item{{item:"minecraft:slime_ball"}} {q} .02 .02 .02 .02 1 force'
    v.update(kop=ding("slime_ball", .9, "60e040"), staart=[balk(1, "60e040", .3, 1.6, 0, blok="lime_stained_glass"), balk(2, "c0ff80", .18, 1.5, 1.6), balk(3, "60e040", .1, 1.5, 3.1)],
             spoor=[deel("item_slime", spreid=.12, n=2), stof("60e040", 1.2, spreid=.05), *spiraal([(drup, 0)], .25)], klap=[deel("item_slime", spreid=.4, n=40), stof("60e040", 2, spreid=.4, n=14)],
             raak=[deel("item_slime", "~ ~1 ~", .5, 0, 60), "function wt:fx/slijm", "effect give @s jump_boost 2 3 true"], klank=[klank("entity.slime.attack", 1, 1.3), klank("entity.slime.jump", .8, 1.5)], klapklank=[klank("entity.slime.squish", 1, .9), klank("block.slime_block.break", 1, .8)])
    return v


def _bliksem():
    """Haaks geknikte stukken licht, elke tik een andere kant op."""
    v = eenvoudig("ffe840", "ffffff", "⚡")
    knik = [balk(1, "ffe840", .1, .9, 0, 0, 0), balk(2, "ffe840", .1, .9, .85, .22, .12), balk(3, "ffe840", .1, .9, 1.7, -.2, .05), balk(4, "60b0ff", .09, .9, 2.55, .16, -.16), balk(5, "60b0ff", .08, .9, 3.4, -.14, .18), balk(6, "60b0ff", .06, .9, 4.25, .08, 0)]
    slag = {t: [f"execute on passengers if entity @s[tag=wt.s{nr}] run data merge entity @s {{start_interpolation:0,interpolation_duration:0,transformation:{{translation:[{num(.26 * math.sin(t * 2.3 + nr * 1.9))}f,{num(.26 * math.cos(t * 3.1 + nr * 2.3))}f,{num(-.9 - .85 * (nr - 1))}f]}}}}" for nr in range(1, 7)] for t in range(3, 17)}
    v.update(kleur=["ffe840", "60b0ff"], kop=ding("nether_star", .8, "ffe840"), staart=knik, slag=slag, spoor=[deel("electric_spark", spreid=.16, snel=.12, n=4), stof("fff080", .9, spreid=.16, n=2)], klap=[deel("electric_spark", spreid=.3, snel=.8, n=60), deel("firework", n=10, snel=.1)],
             raak=[deel("electric_spark", "~ ~1 ~", .4, .9, 70), "function wt:fx/bliksem"], klank=[klank("item.trident.thunder", .25, 1.9), klank("entity.bee.sting", .7, 1.9)], klapklank=[klank("entity.lightning_bolt.impact", .5, 1.6), klank("item.trident.thunder", .3, 1.5)])
    return v


def _bloesem():
    v = eenvoudig("ff8ad0", "ffe0f4", "✿")
    v.update(kop=ding("pink_petals", .8, "ff8ad0"), spoor=[deel("cherry_leaves", spreid=.18, n=2), *spiraal([(lambda q: stof("ff8ad0", 1.1, q), 0), (lambda q: stof("ffffff", .8, q), 120), (lambda q: stof("a0ff90", .8, q), 240)], .38)],
             klap=[deel("cherry_leaves", spreid=.7, n=45), stof("ff8ad0", 1.6, spreid=.5, n=20)], raak=[deel("cherry_leaves", "~ ~2 ~", .8, 0, 60), stof("ffb0e0", 1.6, "~ ~1 ~", .6, 26), "function wt:fx/bloemen"],
             klank=[klank("block.cherry_leaves.break", 1, 1), klank("block.amethyst_block.chime", 1, 1.6)], klapklank=[klank("block.flowering_azalea.break", 1, 1.1), klank("block.amethyst_block.chime", 1, .9)])
    return v


def _bubbel():
    v = eenvoudig("40d8ff", "e0fbff", "❍")
    v.update(kop=ding("heart_of_the_sea", .6, "40d8ff"), staart=[balk(1, "40d8ff", .22, 1.2, 0, blok="light_blue_stained_glass"), balk(2, "b0f4ff", .07, 3.6)], spoor=[deel("bubble_pop", spreid=.2, n=3), deel("splash", spreid=.1, n=3), *spiraal([(lambda q: deel("bubble_pop", q, .02, 0), 0), (lambda q: stof("80e8ff", 1, q), 180)], .4)],
             klap=[deel("bubble_pop", spreid=.5, snel=.02, n=50), deel("splash", spreid=.4, n=60)], raak=[deel("bubble_pop", "~ ~1 ~", .7, .02, 60), "function wt:fx/bubbel", "effect give @s levitation 1 2 true", "effect give @s slow_falling 2 0 true"],
             klank=[klank("entity.dolphin.splash", .5, 1.6), klank("block.bubble_column.bubble_pop", 1, 1.3)], klapklank=[klank("block.bubble_column.upwards_inside", 1, 1.4), klank("entity.fishing_bobber.splash", .6, 1.5)])
    return v


def _kip():
    v = eenvoudig("fff6d8", "ff5040", "❧")
    veer = lambda q: f'particle item{{item:"minecraft:feather"}} {q} .03 .03 .03 .03 1 force'
    v.update(kleur=["fff6d8", "ff5040"], kop=ding("egg", 1.1, "ffe070"), staart=[balk(1, "fff6d8", .12, 2.6), balk(2, "ff5040", .08, 2.2, 2.6), balk(3, "ffc020", .06, 1.6, 4.8)],
             spoor=[deel("cloud", spreid=.05, snel=.01), *spiraal([(veer, 0), (veer, 180)], .3), stof("ffe070", .9, spreid=.1)], klap=['particle item{item:"minecraft:feather"} ~ ~ ~ .2 .2 .2 .16 30 force', deel("egg_crack", spreid=.3, n=20)],
             raak=['particle item{item:"minecraft:feather"} ~ ~1.4 ~ .3 .4 .3 .2 45 force', deel("poof", "~ ~1 ~", .4, .05, 16), "function wt:straal/kip"], klank=[klank("entity.chicken.hurt", 1, 1.4), klank("entity.chicken.egg", 1, 1.2)], klapklank=[klank("entity.chicken.ambient", 1, 1.3), klank("entity.turtle.egg_crack", 1, 1)])
    return v


def _krimp():
    v = eenvoudig("c050ff", "60ffd8", "◎")
    v.update(kleur=["c050ff", "60ffd8"], kop=ding("chorus_fruit", .8, "c050ff"), staart=[balk(1, "c050ff", .3, .7), balk(2, "60ffd8", .2, .7, 1.1), balk(3, "c050ff", .13, .7, 2.2), balk(4, "60ffd8", .08, .7, 3.3), balk(5, "c050ff", .04, .7, 4.4)],
             spoor=[deel("witch", spreid=.1, n=2), *spiraal([(lambda q: stof("c050ff", 1, q), 0), (lambda q: stof("60ffd8", 1, q), 90), (lambda q: stof("c050ff", 1, q), 180), (lambda q: stof("60ffd8", 1, q), 270)], .36)],
             klap=[deel("witch", spreid=.4, n=40), stof("60ffd8", 1.6, spreid=.4, n=20)], raak=[deel("witch", "~ ~1 ~", .4, 0, 50), *boog(lambda q: stof("60ffd8", 1.5, q), 1.1, 14, 1.6), *boog(lambda q: stof("c050ff", 1.5, q), .8, 12, .9), *boog(lambda q: stof("60ffd8", 1.5, q), .5, 8, .3), "function wt:straal/krimp"],
             klank=[klank("entity.puffer_fish.blow_out", 1, 1.6), klank("block.brewing_stand.brew", 1, 1.6)], klapklank=[klank("entity.puffer_fish.blow_up", 1, 1.7), klank("entity.witch.drink", .8, 1.5)])
    return v


VORM = {"smaragd": eenvoudig("20ff50", "c8ffd0"), "robijn": eenvoudig("ff2030", "ffc0b0"), "saffier": eenvoudig("3070ff", "c0e0ff"), "goud": eenvoudig("ffc820", "fff4c0"), "amethist": eenvoudig("b040ff", "f0c8ff"),
        "vuurslang": _vuurslang(), "vorst": _vorst(), "slijm": _slijm(), "bliksem": _bliksem(), "bloesem": _bloesem(), "bubbel": _bubbel(), "regenboog": regenboog(), "kip": _kip(), "krimp": _krimp(),
        "feniks": feniks(), "draak": draak(), "gat": zwart_gat()}


def icoon(id_):
    """Een straaltje in de goede kleuren, voor in de menu's en meldingen."""
    k = VORM[id_]["kleur"]
    stuk = [k[i * len(k) // 7] for i in range(7)] if len(k) > 3 else [k[0]] * 4 + [k[-1]] * 3
    return {"text": "", "extra": [{"text": "━", "color": "#" + c} for c in stuk] + [{"text": "✦", "color": "#" + k[-1]}]}


def teken_nbt(teken, kleur, schaal, vast=True):
    """Een groot gloeiend teken, gecentreerd op zijn plek (nbt zonder tags)."""
    t = [0, -.125 * schaal, 0]
    return f'text:{{text:"{teken}",color:"#{kleur}"}},background:0,{FEL},view_range:3f,{"" if vast else chr(34).join(["billboard:", "center", ","])}{vorm(t, (schaal,) * 3)}'
