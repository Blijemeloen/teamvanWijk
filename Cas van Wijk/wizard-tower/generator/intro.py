"""De intro: een korte film bij de eerste keer, met vliegende tovenaars en een voorbeeldtoren die helemaal af is.

Elke kijker heeft een eigen camera (wt.cam) en een eigen teller (wt.intro). De tovenaars zijn er voor iedereen samen
en verdwijnen zodra er niemand meer kijkt.
"""
import introontwerp as W
import machines as M
import plein
import toren
import torens
from bezemmodel import DRAGER, gewoon
from eco import ETAGES, S
from pak import T, TMP, j, num, plek, vloer_y
from torens import O

I, KL = S["intro"], S["torens"][0]
NR, STAP, SPAWN = W.TOREN, W.STAP, W.SPAWN
IN = {"overworld": "execute in minecraft:overworld ", "leegte": "execute in wt:leegte "}
GEBIED = f"{W.TX - 48} {W.TZ - 48} {W.TX + 47} {W.TZ + 47}"
SKINS = [("alex", "slim"), ("sunny", "wide"), ("efe", "slim"), ("kai", "wide"), ("zuri", "slim"), ("steve", "wide"), ("noor", "slim"), ("ari", "wide"), ("makena", "slim")]
KLEDING = [("purple", 0x8A3FE0), ("blue", 0x3F5BE0), ("red", 0xD0342F), ("lime", 0x5FB82A), ("cyan", 0x18A5B0), ("magenta", 0xC94FBE), ("orange", 0xF08A24),
           ("red", 0xE03A34), ("yellow", 0xF5C92E), ("light_blue", 0x55C4F0)]              # de laatste drie vliegen voor de camera uit
KIJKERS = "@a[scores={wt.intro=1..}]"


def tovenaar(i, tags, gids=0):
    """Een NPC met gewaad en punthoed, als nbt. De hoed is van blokjes, dus er is geen texture pack voor nodig.

    DeathTime: bij het opruimen is hij dan meteen weg, zonder om te vallen. Half omgevallen kan de server hem niet opslaan.
    """
    skin, model = SKINS[i % len(SKINS)]
    kleur, gewaad = KLEDING[6 + gids if gids > 0 else i % 7]
    tag = f"Tags:[{','.join(j(t) for t in tags)}]"
    hoed = []
    for blok, breed, y, hoog, naar in ((f"{kleur}_concrete", .84, -.06, .05, 0), ("gold_block", .5, -.01, .08, 0), (f"{kleur}_concrete", .47, .07, .17, 0), (f"{kleur}_concrete", .35, .24, .17, .03),
                                       (f"{kleur}_concrete", .23, .41, .15, .08), (f"{kleur}_concrete", .12, .56, .13, .15)):
        hoed.append(f'{{id:"minecraft:block_display",{tag},teleport_duration:10,block_state:{{id:"minecraft:{blok}"}},transformation:{{translation:[{num(-breed / 2)}f,{num(y)}f,{num(-breed / 2 - naar)}f],'
                    f'scale:[{num(breed)}f,{num(hoog)}f,{num(breed)}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}')
    stuk = lambda plek_, wat: f'{plek_}:{{id:"minecraft:leather_{wat}",components:{{"minecraft:dyed_color":{gewaad}}}}}'
    return (f'{{id:"minecraft:mannequin",{tag},profile:{{texture:"minecraft:entity/player/{model}/{skin}",model:"{model}"}},immovable:1b,hide_description:1b,Invulnerable:1b,Silent:1b,DeathTime:19s,'
            f'equipment:{{{stuk("chest", "chestplate")},{stuk("legs", "leggings")},{stuk("feet", "boots")}}},Passengers:[{",".join(hoed)}]}}')


def zonder_id(nbt):
    return nbt.replace('id:"minecraft:mannequin",', "", 1)


# ── De voorbeeldtoren, ver weg in de Leegte ─────────────────
def voorbeeldtoren(p):
    plein.TORENS.append((W.TX, W.TZ, 0))
    try:
        torens.bouwdelen(p, NR, KL)
        torens.lopende_band(p, NR, 0, altijd_mooi=True)
        p.zet(f"t{NR}/verkocht", ["particle wax_on ~ ~.6 ~ .3 .2 .3 0 3 normal", "kill @s"])
        L = lambda f, m: f"#t{NR}.f{f}.m{m}"
        F = lambda f: f"#t{NR}.f{f}"
        hier = lambda f: f"positioned {plek(NR, 0, vloer_y(f), 0)} run function"
        n = len(ETAGES)
        rand = lambda a: range(a - 48, a + 48, 16)
        wacht = [f"{IN['leegte']}unless loaded {x} 64 {z} run return run schedule function wt:intro/bouw0 10t" for x in rand(W.TX) for z in rand(W.TZ)]
        t = W.Tekening()
        t.b = W.eiland()
        cmd = t.commandos(rel=False)
        stappen = [["scoreboard players set #show_klaar wt.sys 0", f"{IN['leegte']}run forceload add {GEBIED}"], wacht + ["kill @e[tag=wt.toon]", "kill @e[tag=wt.show]", f"kill @e[tag=wt.p{NR}]", f"scoreboard players set #t{NR} wt.asc 0"]]
        stappen += [cmd[i:i + 2500] for i in range(0, len(cmd), 2500)]
        for f in range(1, n + 1):
            r = [f"execute {hier(f)} wt:bouw/t{NR}/etage{f}", f"scoreboard players set #lvl {TMP} 5"]
            for m in range(6):
                r += [f"scoreboard players set {L(f, m)} wt.lvl 5", f"execute {hier(f)} wt:bouw/r0/f{f}_m{m}", f"execute {hier(f)} wt:bouw/r0/lampen{m}"]
            r += [f"tag @e[tag=wt.nieuw] add wt.e{NR}f{f}", "tag @e[tag=wt.nieuw] add wt.toon", f"tag @e[tag=wt.t{NR}] add wt.toon", "tag @e[tag=wt.nieuw] remove wt.nieuw",
                  f"scoreboard players set {F(f)} wt.timer {f * 3}", f"scoreboard players set {F(f)} wt.per {ETAGES[f - 1]['bron_ticks'][4]}"]
            k = 1 if f % 2 == 0 else -1          # de tovenaar staat aan de kant waar de camera naar kijkt
            x, z, yaw = (-k * 2.6, -1.2, k * 90) if f > 1 else (-2.6, 0, 90)
            r.append(f"summon mannequin {plek(NR, x, vloer_y(f) + 1, z)} " + zonder_id(tovenaar(f + 1, ["wt.toon", "wt.npcb"])))
            r += [f"execute as @e[tag=wt.npcb] run rotate @s {yaw} 8", "tag @e[tag=wt.npcb] remove wt.npcb"]
            stappen.append(r)
        stappen.append([f"execute {hier(n + 1)} wt:bouw/t{NR}/dak", f"execute positioned {plek(NR, 0, W.G, 0)} run function wt:versier/r0/v{1 + [v['id'] for v in S['versieringen']].index('maanlicht')}",
                        "tag @e[tag=wt.vnieuw] add wt.toon", "tag @e[tag=wt.vnieuw] remove wt.vnieuw"])
        stappen.append([f"forceload remove {GEBIED}", "scoreboard players set #show_klaar wt.sys 1"])
        for i, r in enumerate(stappen):
            volgende = f"schedule function wt:intro/bouw{i} 3t"
            if i < 2:                            # laden en wachten; daarna alles in de Leegte zelf
                p.zet("intro/bouw" if i == 0 else "intro/bouw0", r + ([volgende] if i == 0 else ["schedule function wt:intro/bouw1 3t"]))
            else:
                p.zet(f"intro/bouw{i - 1}", [f"{IN['leegte']}run function wt:intro/deel{i - 1}"] + ([f"schedule function wt:intro/bouw{i} 3t"] if i + 1 < len(stappen) else []))
                p.zet(f"intro/deel{i - 1}", r)

        # hij draait alleen tijdens de film
        r = []
        for f in range(1, n + 1):
            r += [f"scoreboard players remove {F(f)} wt.timer 1", f"execute if score {F(f)} wt.timer matches ..0 positioned {plek(NR, -7, vloer_y(f) + 2.3, 7)} run function wt:intro/maak{f}"]
            p.zet(f"intro/maak{f}", [f"{O} {F(f)} wt.timer += {F(f)} wt.per", f"execute summon item_display run function wt:intro/product{f}"])
            p.zet(f"intro/product{f}", torens.nieuw_product(NR, f, 0))
            p.zet(f"intro/sfeer{f}", torens.machine_sfeer(NR, f, vloer_y(f), L))
        r += [f"execute if score #fase4 wt.sys matches 1 as @e[type=item_display,tag=wt.p{NR}] at @s run function wt:t{NR}/band"]
        r += [f"execute if score #fase10 wt.sys matches 4 if entity @a[x={W.TX - 16},y={vloer_y(f) - 2},z={W.TZ - 16},dx=32,dy={toren.HOOG},dz=32] run function wt:intro/sfeer{f}" for f in range(1, n + 1)]
        p.zet("intro/toren", r)
    finally:
        plein.TORENS.pop()


# ── De tovenaars op hun bezem ───────────────────────────────
def show(p):
    vliegers = W.vliegers()
    for i, (wereld, rij) in enumerate([*vliegers, *((None, r) for r in W.gidsen())]):
        gids = i - len(vliegers) + 1             # 1 t/m 3 horen bij de camera van één speler
        x, y, z, yaw, pitch = rij[0]
        bezem = [d.replace('"wt.bz"', '"wt.show"').replace("teleport_duration:2", "teleport_duration:10") for d in gewoon()]
        p.zet(f"intro/npc{i}", [f'summon item_display {num(x)} {num(y)} {num(z)} {{Tags:["wt.show","wt.npc",{f'"wt.gids","wt.g{gids}","wt.in"' if gids > 0 else f'"wt.npc{i}"'}],Rotation:[{num(yaw)}f,{num(pitch)}f],teleport_duration:10,brightness:{{sky:15,block:13}},'
                                + DRAGER + f",Passengers:[{tovenaar(i, ['wt.show'], gids)},{','.join(bezem)}]}}"])
    for k in range(W.RONDE):
        r = []
        for i, (wereld, rij) in enumerate(vliegers):
            x, y, z, yaw, pitch = rij[(k + 1) % W.RONDE]
            r.append(f"{IN[wereld]}run tp @e[type=item_display,tag=wt.npc{i},limit=1] {' '.join(num(v) for v in (x, y, z, yaw, pitch))}")
        p.zet(f"intro/v{k}", r)
    p.zet("intro/v", "$function wt:intro/v$(v)")
    p.zet("intro/mee", ["execute on passengers run rotate @s ~ ~", "execute on passengers on passengers run rotate @s ~ 0", "particle end_rod ^ ^-.2 ^-1.5 .1 .1 .1 .01 1 force", "particle witch ^ ^-.2 ^-1.5 .15 .1 .15 0 2 force"])
    wie = lambda w: [f"function wt:intro/npc{i}" for i, (wereld, _) in enumerate(vliegers) if wereld == w]
    p.zet("intro/show_start", ["kill @e[tag=wt.show]", "scoreboard players set #show wt.sys 1", "scoreboard players set #show_vers wt.sys 1", "scoreboard players set #show_toren wt.sys 0", f"{IN['overworld']}run function wt:intro/npc_plein"])
    p.zet("intro/npc_plein", wie("overworld"))
    p.zet("intro/npc_toren", [f"kill @e[tag=wt.p{NR}]", "scoreboard players set #show_toren wt.sys 1"] + wie("leegte"))
    hoeken = " ".join(f"if loaded {x} 64 {z}" for x in (W.TX - 32, W.TX, W.TX + 32) for z in (W.TZ - 32, W.TZ, W.TZ + 32))
    p.zet("intro/show", [
        "scoreboard players add #show wt.sys 1",
        f"execute if score #fase40 wt.sys matches 3 unless entity {KIJKERS} run return run function wt:intro/show_stop",
        "execute if score #show_toren wt.sys matches 1 in wt:leegte run function wt:intro/toren",
        f"scoreboard players set #n {TMP} {STAP}", f"{O} #m {TMP} = #show wt.sys", f"{O} #m {TMP} %= #n {TMP}", f"execute unless score #m {TMP} matches 0 run return 0",
        f"execute if score #show_klaar wt.sys matches 1 unless score #show_toren wt.sys matches 1 in wt:leegte run forceload add {GEBIED}",
        f"execute if score #show_klaar wt.sys matches 1 unless score #show_toren wt.sys matches 1 in wt:leegte {hoeken} run function wt:intro/npc_toren",
        f"{O} #m {TMP} = #show wt.sys", f"{O} #m {TMP} /= #n {TMP}", f"scoreboard players set #n {TMP} {W.RONDE}", f"{O} #m {TMP} %= #n {TMP}",
        f"execute store result storage wt:intro v int 1 run scoreboard players get #m {TMP}", "function wt:intro/v with storage wt:intro",
        "execute as @e[type=item_display,tag=wt.npc] at @s run function wt:intro/mee"])
    p.zet("intro/show_stop", ["scoreboard players set #show wt.sys 0", "scoreboard players set #show_toren wt.sys 0", "kill @e[tag=wt.show]", f"kill @e[tag=wt.p{NR}]",
                              "schedule function wt:intro/los 1s"])
    # even later pas loslaten: wie net is weggehaald kan de server niet meer opslaan. En niet tijdens het bouwen.
    p.zet("intro/los", f"execute unless score #show wt.sys matches 1.. if score #show_klaar wt.sys matches 1 in wt:leegte run forceload remove {GEBIED}")
    # na een herstart midden in een film blijft er anders een tovenaar hangen
    p.zet("intro/opruimen", f"execute unless entity {KIJKERS} run kill @e[tag=wt.show]")


# ── De film van één speler ──────────────────────────────────
def deuntje(s):
    """Zacht melodietje, een noot per halve seconde met af en toe een loopje. Noten tellen in halve tonen vanaf fis."""
    akkoord = [(3, 6, 10, 15), (11, 15, 18, 22), (6, 10, 13, 18), (1, 5, 8, 13)][s // 16 % 4]
    lijn = {0: 0, 2: 1, 4: 2, 6: 3, 7: 2, 8: 1, 10: 2, 12: 3, 14: 2, 15: 1}
    toon = lambda n: num(2 ** ((n - 12) / 12))
    r = []
    if s % 16 in lijn:
        r.append(f"playsound block.note_block.harp record @s ~ ~ ~ .5 {toon(akkoord[lijn[s % 16]])}")
    if s % 16 == 0:
        r.append(f"playsound block.note_block.bass record @s ~ ~ ~ .5 {toon(akkoord[0] + 2 - 2)}")
    if s % 32 in (4, 20, 26):
        r.append(f"playsound block.note_block.chime record @s ~ ~ ~ .35 {toon(akkoord[2])}")
    return r


def tekst(naam, duur):
    titel, onder = "", j({"text": ETAGES[naam - 1]["naam"], "color": "aqua"} if isinstance(naam, int) else {"text": I.get(naam, ""), "color": "white"})
    if naam == "titel":
        titel, onder = {"text": "✦ " + T["titel"] + " ✦", "color": "gold"}, j({"text": I[naam], "color": "light_purple"})
    elif str(naam).startswith("winkel:"):
        w = next(w for w in S["steeg"]["winkels"] if w["id"] == naam[7:])
        onder = j([{"text": w["naam"], "color": "gold"}, {"text": "  " + w["onder"], "color": "white"}])
    elif naam == "kies":
        onder = j({"text": I[naam], "color": "gold"})
    kort = duur < 12
    return [f"title @s times {3 if kort else 10} {duur * STAP - (8 if kort else 30)} {4 if kort else 15}", f"title @s subtitle {onder}", f"title @s title {j(titel)}"]


def film(p):
    zet = lambda q: " ".join(num(v) for v in q)
    shots, s, stappen, begin = W.shots(), 0, {}, {}
    for nr, (wereld, wacht, rij, naam) in enumerate(shots):
        begin.setdefault(naam, s)
        x, y, z, yaw, pitch = rij[0]
        voeten = zet((x, y - W.OOG, z, yaw, pitch))
        r = stappen.setdefault(s, [])
        if wacht:                                # grote sprong: de speler gaat vast vooruit, zodat de wereld kan laden
            r += ["spectate", "kill @e[type=item_display,tag=wt.ik]", f"{IN[wereld]}run tp @s {voeten}"]
            if nr == 0:
                r += tekst(naam, wacht + 11)
            for i in range(2, wacht, 2):         # blijven hangen tot de camera er is
                stappen.setdefault(s + i, []).append(f"{IN[wereld]}run tp @s {voeten}")
        s += wacht
        r = stappen.setdefault(s, [])
        r += [f'{IN[wereld]}run summon item_display {zet(rij[0][:3])} {{Tags:["wt.cam","wt.show","wt.in"],teleport_duration:10,Rotation:[{num(yaw)}f,{num(pitch)}f]}}',
              "function wt:intro/draai"]
        if nr:
            r += tekst(naam, len(rij))
        if naam == "toren":
            r.append("execute as @e[type=item_display,tag=wt.ig] run function wt:intro/weg")
        for i, q in enumerate(rij[1:], 1):
            r = stappen.setdefault(s + i, [])
            r += ["execute unless entity @e[type=item_display,tag=wt.ik] run return run function wt:intro/klaar", f"{IN[wereld]}run tp @e[type=item_display,tag=wt.ik,limit=1] {zet(q)}"]
            if wacht and i in (4, 10):           # had de speler de camera nog niet binnen, dan nu wel
                r += ["spectate", "spectate @e[type=item_display,tag=wt.ik,limit=1]"]
        s += len(rij)
    n = len(W.vliegers())
    stappen[0] += [f"{IN['overworld']}run function wt:intro/npc{n + i}" for i in range(3)] + [f"{O} @e[type=item_display,tag=wt.in] wt.cam = @s wt.cam", "tag @e[type=item_display,tag=wt.in] remove wt.in"]
    for i, rij in enumerate(W.gidsen(), 1):
        for k, q in enumerate(rij[1:], 1):
            stappen.setdefault(k, []).append(f"{IN['overworld']}run tp @e[type=item_display,tag=wt.ig,tag=wt.g{i},limit=1] {zet(q)}")
    p.zet("intro/weg", ["execute on passengers on passengers run kill @s", "execute on passengers run kill @s", "kill @s"])
    stappen[begin["toren"]].insert(0, f"execute unless score #show_toren wt.sys matches 1 run return run scoreboard players set @s wt.intro {(begin['race'] + 1) * STAP - 1}")
    for i in range(s + 3):
        r = stappen.get(i, [])
        if I["muziek"] and i < s:
            r += deuntje(i)
        if i % 8 == 4:
            r.append("title @s actionbar " + j([{"text": I["overslaan"], "color": "gray"}, {"keybind": "key.sneak", "color": "white"}]))
        if i == s + 2:
            r.append("function wt:intro/klaar")
        p.zet(f"intro/k{i + 1}", r)
    # een nieuwe camera neemt het over van de vorige
    p.zet("intro/draai", [f"{O} @e[type=item_display,tag=wt.in] wt.cam = @s wt.cam", "spectate @e[type=item_display,tag=wt.in,limit=1]", "kill @e[type=item_display,tag=wt.ik]", "tag @e[type=item_display,tag=wt.in] remove wt.in"])
    p.zet("intro/k", "$function wt:intro/k$(k)")
    from banen import TOETS
    p.zet("intro/tik", [
        "scoreboard players set @s wt.meld 3", f"execute if score @s wt.intro matches 3.. {TOETS('sneak')} run return run function wt:intro/klaar",
        # de eerste kijker zet de tovenaars gelijk met zijn film; wie later komt wacht even tot ze goed vliegen voor het eerste shot
        f"execute if score @s wt.intro matches {STAP - 1} if score #show_vers wt.sys matches 1 run function wt:intro/eerste",
        f"scoreboard players set #n {TMP} {W.RITME * STAP}", f"{O} #m {TMP} = #show wt.sys", f"{O} #m {TMP} %= #n {TMP}",
        f"execute if score @s wt.intro matches {STAP - 1} unless score #m {TMP} matches 0 run return 0",
        "scoreboard players add @s wt.intro 1", f"scoreboard players set #n {TMP} {STAP}", f"{O} #m {TMP} = @s wt.intro", f"{O} #m {TMP} %= #n {TMP}", f"execute if score #m {TMP} matches 0 run function wt:intro/stap"])
    p.zet("intro/eerste", ["scoreboard players set #show_vers wt.sys 0", f"scoreboard players set #show wt.sys {W.RONDE * STAP}"])
    p.zet("intro/stap", [
        f"{O} #id {TMP} = @s wt.cam", f"execute as @e[type=item_display,tag=wt.cam] if score @s wt.cam = #id {TMP} run tag @s add wt.ik",
        f"execute as @e[type=item_display,tag=wt.gids] if score @s wt.cam = #id {TMP} run tag @s add wt.ig",
        f"{O} #m {TMP} = @s wt.intro", f"{O} #m {TMP} /= #n {TMP}", f"execute store result storage wt:intro k int 1 run scoreboard players get #m {TMP}", "function wt:intro/k with storage wt:intro",
        "tag @e[type=item_display,tag=wt.ik] remove wt.ik", "tag @e[type=item_display,tag=wt.ig] remove wt.ig"])
    x, y, z = SPAWN
    plekje = f"{num(x)} {num(y)} {num(z)} 180 0"
    p.zet("intro/klaar", [
        f"{O} #id {TMP} = @s wt.cam", f"execute as @e[type=item_display,tag=wt.cam] if score @s wt.cam = #id {TMP} run kill @s",
        f"execute as @e[type=item_display,tag=wt.gids] if score @s wt.cam = #id {TMP} run function wt:intro/weg",
        *[f"scoreboard players set @s wt.{o} 0" for o in ("intro", "meld", "op")], "gamemode adventure @s", f"{IN['overworld']}run tp @s {plekje}", "title @s clear", 'title @s actionbar ""',
        "execute unless score @s wt.toren matches 1.. at @s run function wt:speler/welkom"])
    p.zet("intro/terug", ["function wt:intro/klaar", "function wt:speler/titel"])      # wegging tijdens de film
    eerste = W.shots()[0][2][0]
    p.zet("intro/begin", [
        "execute if score @s wt.intro matches 1.. run return 0", "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:dier/weg",
        "scoreboard players add #cam wt.sys 1", f"{O} @s wt.cam = #cam wt.sys", "scoreboard players set @s wt.intro 1", "gamemode spectator @s",
        f"{IN['overworld']}run tp @s {zet((eerste[0], eerste[1] - W.OOG, eerste[2], *eerste[3:]))}", "execute unless score #show wt.sys matches 1.. run function wt:intro/show_start"])


def maak(p):
    W.controle()
    voorbeeldtoren(p)
    show(p)
    film(p)
    p.zet("admin/intro_uit", ["scoreboard players set #intro_uit wt.sys 1", 'tellraw @s {"text":"Nieuwe spelers zien geen intro meer.","color":"gray"}'])
    p.zet("admin/intro_aan", ["scoreboard players set #intro_uit wt.sys 0", 'tellraw @s {"text":"Nieuwe spelers zien de intro weer.","color":"gray"}'])
