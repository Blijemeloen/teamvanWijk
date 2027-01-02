"""De Toversteeg neerzetten: stukken land laden, bomen weg, huizen bouwen en daarna alles wat zweeft of leeft."""
import math

import intro
import steegontwerp as D
import waren
from bezemmodel import DRAGER, drager, gewoon
from eco import S
from pak import DONKER, T, j, num
from straalsoorten import VORM
from straalvormen import FEL, vorm

G = D.G
ST = S["steeg"]
# noordkant van de kaart; hier is normaal alleen iets geladen als er iemand in de buurt is
LADEN = "-64 -112 63 -49"
LOS = "-64 -112 63 -65"                      # het stuk vanaf -64 hoort bij het vaste gebied rond het plein
SOORT = {"stok": "stok", "boek": "spreuk", "snoep": "snoep", "hoed": "hoed", "gewaad": "gewaad", "bezem": "bezem"}     # winkel -> menu
STRAALKNOP = (-1, -3)
KRING = 1.42                                 # zo ver van de knop zweven de buisjes met stralen


def ding(tags, pos, item, schaal, yaw=0, draai="[0f,0f,0f,1f]"):
    return (f'summon item_display {pos} {{Tags:[{",".join(j(t) for t in tags)}],item:{item},item_display:"fixed",Rotation:[{yaw}f,0f],brightness:{{sky:15,block:15}},view_range:.8f,'
            f"transformation:{{translation:[0f,0f,0f],scale:[{schaal}f,{schaal}f,{schaal}f],left_rotation:{draai},right_rotation:[0f,0f,0f,1f]}}}}")


def item(tekst):
    """Van geef-notatie (naam[a=b]) naar de notatie in een wezen; alleen voor simpele voorwerpen."""
    return f'{{id:"minecraft:{tekst}",count:1}}'


def merk(soort, i):
    d = waren.SOORTEN[soort][0][i - 1]
    return f'{{id:"minecraft:{d["voorwerp"]}",count:1,components:{{"minecraft:custom_model_data":{{strings:["wt_{soort}{i}"]}}}}}}'


def jas(i):
    k = S["gewaden"][i - 1]["kleur"][0]
    return f'{{id:"minecraft:leather_chestplate",count:1,components:{{"minecraft:dyed_color":{k},"minecraft:custom_model_data":{{strings:["wt_gewaad{i}"]}}}}}}'


def boek(i):
    return f'{{id:"minecraft:book",count:1,components:{{"minecraft:custom_model_data":{{strings:["wt_boek{i}"]}}}}}}'


def bewoners(p):
    """Winkeliers, uithangborden en wat er in de winkels ligt."""
    from torens import tekstblok
    r = ["kill @e[tag=wt.steeg]"]
    naar = lambda naam, x, y, z: (lambda q: (f"{num(q[0])} {num(G + y)} {num(q[1])}", q[2]))(D.waar(naam, x, z))
    for i, w in enumerate(ST["winkels"]):
        n = w["id"]
        pos, yaw = naar(n, 0, 1, -6)
        r += [f"summon mannequin {pos} " + intro.zonder_id(intro.tovenaar(i, ["wt.steeg", "wt.wink"])), f"execute positioned {pos} as @e[tag=wt.wink,distance=..3] run rotate @s {yaw} 0"]
        pos, _ = naar(n, 0, 3.55, -6)
        r.append(tekstblok(["wt.steeg"], j({"text": w["winkelier"], "color": "yellow"}), pos, DONKER, schaal=.6, zicht=.15))
        pos, _ = naar(n, 0, 6.05, 3.1)       # uithangbord: draait met je mee
        r.append(tekstblok(["wt.steeg"], j([{"text": w["naam"], "color": "gold", "bold": True}, {"text": "\n" + w["onder"], "color": "white", "bold": False}]), pos, DONKER, schaal=.72, zicht=.6, breed=130))
        pos, _ = naar(n, 1, 2.1, -3)
        r.append(tekstblok(["wt.steeg"], j({"text": waren.NAAM["stok"] if n == "stok" else "Stap hier om te kijken", "color": "aqua"}), pos, DONKER, schaal=.5, zicht=.12))
        pos, yaw = naar(n, 2.9, 7.4, 2.9)
        bord = {"stok": merk("stok", 2), "boek": boek(2), "snoep": item(waren.PLAAT["snoep"][5]), "hoed": merk("hoed", 3), "gewaad": jas(3)}
        if n in bord:
            for k in (0, 180):
                r.append(ding(["wt.steeg"], pos, bord[n], 1.6, (yaw + 90 + k) % 360))
        else:
            r.append(f'summon item_display {pos} {{Tags:["wt.steeg","wt.sbz"],brightness:{{sky:15,block:13}},{DRAGER},Passengers:[{",".join(gewoon()).replace("wt.bz", "wt.steeg")}]}}')
            r += ["execute as @e[tag=wt.sbz] run rotate @s 0 -20", "execute as @e[tag=wt.sbz] on passengers run rotate @s 0 -20", "tag @e[tag=wt.sbz] remove wt.sbz"]
    # in de stokkenwinkel ligt links een tweede knop: de stralen
    pos, _ = naar("stok", *STRAALKNOP[:1], 2.1, STRAALKNOP[1])
    r.append(tekstblok(["wt.steeg"], j({"text": waren.NAAM["straal"], "color": "green"}), pos, DONKER, schaal=.5, zicht=.12))
    # koopwaar op de toonbank en aan de muur
    for i, x in enumerate((-3.1, -2.2, -1.3, 1.3, 2.2, 3.1), 1):
        pos, yaw = naar("stok", x, 3.35, -6.3)
        r.append(ding(["wt.steeg"], pos, merk("stok", i), .95, yaw, f"[0f,0f,{.1 if i % 2 else -.1}f,.995f]"))
    for i, x, y, z in ((1, -3, 2.45, -1), (2, -3, 2.45, -2), (4, -3, 2.45, -3), (3, -2, 4.35, -6.9), (7, 0, 4.35, -6.9), (8, 2, 4.35, -6.9), (6, -1.5, 2.3, -5), (5, -2.8, 2.3, -5)):
        pos, yaw = naar("hoed", x, y, z)
        r.append(ding(["wt.steeg"], pos, merk("hoed", i), 1.2, yaw))
    for i, x in ((1, -3), (3, -1.5), (4, 0), (5, 1.5), (8, 3)):
        pos, yaw = naar("gewaad", x, 3.5 if x % 3 else 3.4, -6.4)
        r.append(ding(["wt.steeg"], pos, jas(i), 1.1, yaw))
    for i, x, y, z in ((1, -3, 2.4, -5), (2, -1, 2.4, -5), (3, 1, 2.4, -5), (4, -2.6, 3.5, -6.2), (5, -1.5, 3.9, -6.2), (6, 1.5, 3.9, -6.2), (7, 2.6, 3.5, -6.2), (8, -2.2, 4.6, -6.2), (9, 2.2, 4.6, -6.2)):
        pos, yaw = naar("boek", x, y, z)     # de spreukboeken zweven voor de kasten
        r.append(ding(["wt.steeg"], pos, boek(i), .75, yaw))
    for i, x, y, z in ((1, -3, 2.3, -5), (2, -1, 2.3, -5), (3, 1, 2.3, -5), (4, -2, 3.9, -6.2), (5, 1.2, 3.9, -6.2), (6, 2.4, 3.9, -6.2)):
        pos, yaw = naar("snoep", x, y, z)
        r.append(ding(["wt.steeg"], pos, item(waren.PLAAT["snoep"][i - 1]), .75, yaw))
    for k, x, y in ((1, -2, 2.6), (2, 2.1, 2.9), (3, -2, 3.5), (4, 2.1, 3.8)):
        pos, yaw = naar("bezem", x, y, -6.6)
        r.append(f'summon item_display {pos} {{Tags:["wt.steeg","wt.sbz"],brightness:{{sky:15,block:13}},{drager(k)},Passengers:[{",".join(gewoon(k)).replace("wt.bz", "wt.steeg")}]}}')
        r += [f"execute as @e[tag=wt.sbz] run rotate @s {(yaw + 90) % 360} 0", f"execute as @e[tag=wt.sbz] on passengers run rotate @s {(yaw + 90) % 360} 0", "tag @e[tag=wt.sbz] remove wt.sbz"]
    r.append(tekstblok(["wt.steeg"], j([{"text": "✦ " + ST["naam"] + " ✦", "color": "gold", "bold": True}, {"text": "\n" + ST["onder"], "color": "white", "bold": False}]), f"0.5 {G + 7.2} -27.4", DONKER, schaal=1.5, zicht=1))
    r.append(tekstblok(["wt.steeg"], j({"text": ST["naam"], "color": "gold", "bold": True}), f"0.5 {G + 9.2} -54.5", DONKER, schaal=1.6, zicht=.8))
    p.zet("steeg/bewoners", r)
    p.zet("steeg/kijk", ["execute unless entity @p[distance=..8] run return 0", "rotate @s facing entity @p eyes", "execute at @s on passengers run rotate @s ~ 0"])


def rek(p):
    """Alle stralen in glazen buisjes, in een kring om wie op de stralenknop staat. Stapt iedereen eraf, dan zijn ze weg."""
    mx, mz, _ = D.waar("stok", *STRAALKNOP)
    op = f"@a[x={num(mx)},y={G + 1},z={num(mz)},distance=..1,gamemode=!spectator]"
    stralen = S["stralen"]
    per = (len(stralen) + 1) // 2
    smal = lambda b, h, i: f"data merge entity @s {{start_interpolation:{i % per // 2},interpolation_duration:6,{vorm((0, 0, 0), (b, h, b))}}}"
    r, groei = ["scoreboard players set #rek wt.sys 1", "kill @e[tag=wt.rek]"], []
    for i, s in enumerate(stralen):
        h = math.tau * (i % per + (i >= per) / 2) / per
        x, z, y = mx + KRING * math.cos(h), mz + KRING * math.sin(h), G + (1.72 if i < per else 3.5)
        yaw = math.degrees(math.atan2(x - mx, mz - z)) % 360                 # met de voorkant naar het midden
        glas = f'{{id:"minecraft:{VORM[s["id"]]["glas"]}_stained_glass",count:1,components:{{"minecraft:custom_model_data":{{strings:["wt_buis_{s["id"]}"]}}}}}}'
        r.append(f'summon item_display {num(x)} {num(y)} {num(z)} {{Tags:["wt.rek","wt.rk{i}"],Rotation:[{num(yaw)}f,0f],{FEL},view_range:.4f,item:{glas},{vorm((0, 0, 0), (0, 0, 0))}}}')
        r.append(f'summon text_display {num(x)} {num(y - .56)} {num(z)} {{Tags:["wt.rek","wt.rkt"],Rotation:[{num(yaw)}f,0f],{FEL},view_range:.15f,line_width:200,background:0,text:{j({"text": s["naam"], "color": waren.ZELDZAAM[s["soort"]]["kleur"]})},{vorm((0, 0, 0), (0, 0, 0))}}}')
        groei.append(f"execute as @e[tag=wt.rk{i}] run {smal(.13, .74, i)}")
    groei.append(f"execute as @e[tag=wt.rkt] run data merge entity @s {{start_interpolation:8,interpolation_duration:5,{vorm((0, 0, 0), (.165,) * 3)}}}")
    p.zet("steeg/rek_op", [*r, "schedule function wt:steeg/rek_groei 2t", f"playsound block.amethyst_block.chime block @a[distance=..8] {num(mx)} {G + 2} {num(mz)} 1 1.3"])
    p.zet("steeg/rek_groei", groei)
    p.zet("steeg/rek_af", ["scoreboard players set #rek wt.sys 0", f"execute as @e[tag=wt.rek] run data merge entity @s {{start_interpolation:0,interpolation_duration:5,{vorm((0, 0, 0), (0, 0, 0))}}}", "schedule function wt:steeg/rek_weg 7t"])
    p.zet("steeg/rek_weg", "execute unless score #rek wt.sys matches 1 run kill @e[tag=wt.rek]")
    p.zet("steeg/rek", [f"execute if entity {op} unless score #rek wt.sys matches 1 run return run function wt:steeg/rek_op", f"execute unless entity {op} if score #rek wt.sys matches 1 run return run function wt:steeg/rek_af",
                        "execute if score #fase40 wt.sys matches 38 run function wt:steeg/rek_weg"])


def maak(p, tekeningen=(), extra=()):
    """tekeningen = geheime kamers die meegebouwd worden; extra = functies voor wat er daarna nog in komt."""
    bewoners(p)
    rek(p)
    bomen, _ = D.kap()
    stappen = [bomen.commandos(rel=False)]
    for t in (D.steeg(), *tekeningen):
        cmd = t.commandos(rel=False)
        stappen += [cmd[i:i + 2500] for i in range(0, len(cmd), 2500)]
    stappen += [[f"function wt:{f}"] for f in ("steeg/bewoners", *extra)]
    wacht = [f"execute unless loaded {x} 64 {z} run return run schedule function wt:steeg/bouw0 10t" for x in range(-64, 64, 16) for z in range(-112, -49, 16)]
    p.zet("steeg/maak", ["scoreboard players set #steeg_klaar wt.sys 0", f"forceload add {LADEN}", "schedule function wt:steeg/bouw0 10t"])
    stappen.append([f"forceload remove {LOS}", "scoreboard players set #steeg_klaar wt.sys 1"])
    for i, r in enumerate([wacht, *stappen]):
        # na het laden een seconde wachten: wezens komen iets later binnen dan de blokken
        p.zet(f"steeg/bouw{i}", r + ([f"schedule function wt:steeg/bouw{i + 1} {20 if i == 0 else 3}t"] if i < len(stappen) else []))
    x, z = 0.5, -52.5
    p.zet("menu/naar_steeg", ["execute if score @s wt.baan matches 1.. run function wt:baan/gestopt", f"execute in minecraft:overworld run tp @s {x} {G + 1} {z} 180 0", "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .5 1.4", "execute at @s run particle portal ~ ~1 ~ .4 .8 .4 .4 40 normal"])
    p.zet("menu/naar_plein", ["execute if score @s wt.baan matches 1.. run function wt:baan/gestopt", f"execute in minecraft:overworld run tp @s 0.5 {G + 1} 19.5 180 0", "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .5 1.4", "execute at @s run particle portal ~ ~1 ~ .4 .8 .4 .4 40 normal"])


def knop_regels():
    uit = []
    for n, soort in SOORT.items():
        x, z, _ = D.waar(n, 1, -3)
        uit.append(f"execute if entity @s[x={num(x)},y={G + 1},z={num(z)},distance=..1] run return run function wt:winkel/{soort}")
    x, z, _ = D.waar("stok", *STRAALKNOP)
    uit.append(f"execute if entity @s[x={num(x)},y={G + 1},z={num(z)},distance=..1] run return run function wt:winkel/straal")
    return uit
