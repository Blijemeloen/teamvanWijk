"""Wat de minigames delen: de Speelpoort op het plein, het menu in het Toverboek en het bouwen van de speelvelden in de Leegte."""
import doolhof
import doolhofontwerp as DO
import draak
import kluis
import draakontwerp as E
import duel
import plein
import reus
import reusontwerp as R
import spelontwerp as D
from balspel import KNOP as GLIM
from eco import S
from pak import DONKER, j
from waren import knop

I = S["spellen"]
MENU = 17                                    # nummer in het Toverboek
VELDEN = {"duel": (D.arena, D.ARENA, (-32, -32, 31, 47)), "draak": (E.grot, E.PLEK, E.LAADT), "doolhof": (DO.tuin, DO.PLEK, DO.LAADT), "reus": (R.veld, R.PLEK, R.LAADT)}
POORTEN = [(D.KNOP_DOOLHOF, "doolhof", "dool/mee"), (D.KNOP_DUEL, "toverduel", "duel/mee"), (D.KNOP_DRAAK, "drakenei", "draak/mee"), (D.KNOP_REUS, "reus", "reus/mee")]


def maak(p):
    from torens import tekstblok
    px, pz = D.POORT
    g = plein.GROND
    bord = lambda tekst, onder, x, y, z, s: tekstblok(["wt.spelbord"], j([{"text": tekst, "color": "gold", "bold": True}, {"text": "\n" + onder, "color": "white", "bold": False}]), f"{x + .5} {y} {z + .5}", DONKER, schaal=s, zicht=.8, breed=170)
    p.zet("bouw/speelpoort", ["kill @e[tag=wt.spelbord]", *D.speelpoort().commandos(rel=False), bord("✦ " + I["poort"] + " ✦", I["poort_onder"], px, g + 6.6, pz, 1.2),
                              *[bord(S[id_]["naam"], S[id_]["bord"], x, g + 2.6, z, .7) for (x, z), id_, _ in POORTEN]])
    velden(p)
    w, d, e, gl, dl = 200, S["toverduel"], S["drakenei"], S["glimvangst"], S["doolhof"]
    p.js("data/wt/dialog/spellen.json", {"type": "minecraft:multi_action", "title": {"text": I["knop"], "color": "light_purple"}, "pause": False, "columns": 1, "body": [{"type": "minecraft:plain_message", "contents": {"text": I["uitleg"]}, "width": 260}],
                                         "actions": [knop(d["knop"], duel.NR_MEE, d["knop_uitleg"], "red", w), knop(d["kijk_knop"], duel.NR_KIJK, d["kijk_knop_uitleg"], "aqua", w), knop(e["knop"], draak.NR_MEE, e["knop_uitleg"], "gold", w), knop(dl["knop"], doolhof.NR_MEE, dl["knop_uitleg"], "green", w), knop(gl["knop"], GLIM, gl["knop_uitleg"], "yellow", w), knop(S["reus"]["knop"], reus.NR_MEE, S["reus"]["knop_uitleg"], "light_purple", w), knop(S["kluis"]["knop"], kluis.NR, S["kluis"]["knop_uitleg"], "gold", w)]})


def velden(p):
    """De speelvelden bouwen we zodra de Leegte er is, in stapjes en met alleen dat stuk geladen."""
    er = "execute in wt:leegte run "
    p.zet("spel/maak", ["scoreboard players set #spel_klaar wt.sys 0", "execute unless score #leegte_er wt.sys matches 1 run return 0", "execute unless score #leegte_klaar wt.sys matches 1 run return run schedule function wt:spel/maak 10t",
                        *[er + f"forceload add {x + a} {z + b} {x + c} {z + d}" for _, (x, z), (a, b, c, d) in VELDEN.values()], "schedule function wt:spel/bouw0 10t"])
    wacht, stappen = [], []
    for naam, (teken, (x, z), (a, b, c, d)) in VELDEN.items():
        wacht += [f"execute in wt:leegte unless loaded {q} 64 {v} run return run schedule function wt:spel/bouw0 10t" for q in range(x + a, x + c, 16) for v in range(z + b, z + d, 16)]
        cmd = teken().commandos(rel=True)
        for i in range(0, len(cmd), 2500):
            p.zet(f"spel/{naam}{i // 2500}", cmd[i:i + 2500])
            stappen.append([f"execute in wt:leegte positioned {x} 0 {z} run function wt:spel/{naam}{i // 2500}"])
    stappen.append([er + f"forceload remove {x + a} {z + b} {x + c} {z + d}" for _, (x, z), (a, b, c, d) in VELDEN.values()] + ["scoreboard players set #spel_klaar wt.sys 1"])
    for i, r in enumerate([wacht, *stappen]):
        p.zet(f"spel/bouw{i}", r + ([f"schedule function wt:spel/bouw{i + 1} 4t"] if i < len(stappen) else []))


def knop_regels():
    return [f"execute if entity @s[x={x + .5},y={plein.GROND + 1},z={z + .5},distance=..1] run return run function wt:{f}" for (x, z), _, f in POORTEN]


def menu_regels(m):
    return [m + f"{MENU} run return run dialog show @s wt:spellen", m + f"{duel.NR_MEE} run return run function wt:duel/mee", m + f"{duel.NR_KIJK} run return run function wt:duel/kijk", m + f"{draak.NR_MEE} run return run function wt:draak/mee", m + f"{doolhof.NR_MEE} run return run function wt:dool/mee", m + f"{kluis.NR} run return run function wt:kluis/mee", reus.menu_regel(m)]
