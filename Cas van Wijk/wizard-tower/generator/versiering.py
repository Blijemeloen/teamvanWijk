"""Torenversieringen: vlaggen naast de ingang, lichtjes langs de gevel en deeltjes rond de toren."""
import math

import plein
from ascensie import O
from bouwen import draai_xz
from eco import S
from pak import TORENS, num, plek

LIJST = S["versieringen"]
G = plein.GROND
RECHT = "left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]"


def blokje(blok, hoek, maat, staat="", kantel=0):
    """Blokje met zijn kleinste hoek op deze plek (x, y, z ten opzichte van de toren, voorkant = +z)."""
    f = lambda v: ",".join(f"{num(q)}f" for q in v)
    s = f",properties:{{{staat}}}" if staat else ""
    draai = f"left_rotation:[0f,0f,{num(math.sin(kantel / 2))}f,{num(math.cos(kantel / 2))}f],right_rotation:[0f,0f,0f,1f]" if kantel else RECHT
    return hoek, "block_display", f'block_state:{{id:"minecraft:{blok}"{s}}},transformation:{{translation:[0f,0f,0f],scale:[{f(maat)}],{draai}}}'


def ding(item, midden, maat, extra=""):
    return midden, "item_display", f'item:{{id:"minecraft:{item}"}},transformation:{{translation:[0f,0f,0f],scale:[{num(maat)}f,{num(maat)}f,{num(maat)}f],{RECHT}}}{extra}'


def vlag(soort):
    """Twee vaandels aan palen, links en rechts van het pad."""
    uit = []
    doek = {"toverster": "purple_wool", "draak": "red_wool", "maan": "blue_wool", "regenboog": None}[soort]
    for kant in (-1, 1):
        x, z = 5.6 * kant, 13.4
        uit += [blokje("polished_blackstone", (x - .12, 1, z - .12), (.24, 7.2, .24)), blokje("gold_block", (x - .22, 8.2, z - .22), (.44, .44, .44))]
        m = x + 1.35 * kant                                         # midden van het doek
        uit.append(blokje("gold_block", (min(x, m + 1.15 * kant), 7.5, z - .09), (abs(m + 1.15 * kant - x), .18, .18)))
        if doek:
            uit.append(blokje(doek, (m - 1, 4.1, z - .05), (2, 3.4, .1)))
            for i in range(3):                                      # franje
                uit.append(blokje("gold_block" if i == 1 else doek, (m - .95 + i * .7, 3.75, z - .05), (.5, .35, .1)))
        if soort == "regenboog":
            for i, kleur in enumerate(("red", "orange", "yellow", "lime", "light_blue", "purple")):
                uit.append(blokje(f"{kleur}_wool", (m - 1, 6.9 - i * .6, z - .05), (2, .6, .1)))
        if soort == "toverster":
            uit.append(ding("nether_star", (m, 5.9, z), 1.9))
        if soort == "draak":
            uit.append(ding("dragon_head", (m, 5.9, z + .1), 1.5))
        if soort == "maan":
            for a, b, c, d in ((-.1, 6.75, .75, .25), (-.35, 6.5, .5, .25), (-.5, 5.4, .45, 1.1), (-.35, 5.15, .5, .25), (-.1, 4.9, .75, .25)):
                uit.append(blokje("gold_block", (m + a, b, z - .09), (c, d, .18)))
    return uit


def licht(soort):
    """Twee slingers langs de voorgevel, met lampjes eraan."""
    uit = []
    for links, rechts in ((-10.6, 0), (0, 10.6)):
        n = 7
        punt = lambda i: (links + (rechts - links) * i / n, 9.3 - 5.2 * (i / n) * (1 - i / n), 12.35)
        for i in range(n):
            a, b = punt(i), punt(i + 1)
            lang = math.dist(a, b)
            uit.append(blokje("gray_concrete", a, (lang, .06, .06), kantel=math.atan2(b[1] - a[1], b[0] - a[0])))
        for i in range(n + (rechts > 5)):
            x, y, z = punt(i)
            if soort == "feest":
                uit.append(blokje(["red", "yellow", "lime", "light_blue", "magenta"][(i + (rechts > 5) * n) % 5] + "_concrete", (x - .17, y - .42, z - .17), (.34, .42, .34)))
            elif soort == "maanlicht":
                uit.append(blokje("pearlescent_froglight", (x - .2, y - .46, z - .2), (.4, .4, .4)))
            elif soort == "vuur":
                uit.append(blokje("lantern", (x - .5, y - 1, z - .5), (1, 1, 1), 'hanging:"true"'))
            else:
                uit.append(ding("nether_star", (x, y - .4, z), .8, ',billboard:"center"'))
    return uit


DEELTJES = {
    "glitter": ["particle end_rod ~ ~14 ~ 9 8 9 .01 3 force", "particle wax_off ~ ~5 ~ 9 3 9 3 6 force", "particle dust{color:[1.,.9,.5],scale:1.6} ~ ~12 ~ 10 7 10 0 8 force"],
    "vonken": ["particle flame ~ ~5 ~ 9 3 9 .02 4 force", "particle small_flame ~ ~12 ~ 9 7 9 .02 6 force", "particle lava ~ ~7 ~ 9 1 9 0 2 force"],
    "bloesem": ["particle cherry_leaves ~ ~16 ~ 11 5 11 0 6 force", "particle cherry_leaves ~ ~7 ~ 12 3 12 0 4 force"],
    "krans": [f"particle dust{{color:[{k}],scale:1.8}} ~{num(round(14.5 * math.cos(i * math.pi / 15), 1))} ~{num(round(10 + 1.5 * math.sin(i * math.pi / 5), 1))} ~{num(round(14.5 * math.sin(i * math.pi / 15), 1))} .1 .1 .1 0 1 force"
              for i in range(30) for k in ("1.,.85,.35" if i % 3 else ".75,.5,1.",)] + ["particle end_rod ~ ~10 ~ 10 1 10 .01 2 force"],
}


def maak(p):
    score = {"vlag": "vlag", "licht": "licht"}
    for i, v in enumerate(LIJST, 1):
        if v["plek"] == "deeltjes":
            p.zet(f"versier/deel{i}", DEELTJES[v["id"]])
            continue
        for r in range(4):
            regels = []
            for (x, y, z), soort, nbt in (vlag if v["plek"] == "vlag" else licht)(v["id"]):
                wx, wz = draai_xz(x, z, r)
                regels.append(f'summon {soort} ~{num(wx)} ~{num(y)} ~{num(wz)} {{Tags:["wt.vnieuw"],Rotation:[{90 * r}f,0f],view_range:1.2f,brightness:{{sky:15,block:{15 if v["plek"] == "licht" else 8}}},{nbt}}}')
            p.zet(f"versier/r{r}/v{i}", regels)
    for t in TORENS:
        r = plein.TORENS[t - 1][2]
        hier = f"execute if score #t{t} wt."
        p.zet(f"t{t}/versier", [f"kill @e[tag=wt.v{t}]"] + [f"{hier}{score[v['plek']]} matches {i} positioned {plek(t, 0, G, 0)} run function wt:versier/r{r}/v{i}" for i, v in enumerate(LIJST, 1) if v["plek"] in score]
              + [f"tag @e[tag=wt.vnieuw] add wt.v{t}", "tag @e[tag=wt.vnieuw] remove wt.vnieuw"])
        p.zet(f"t{t}/versier_van", [f"{O} #t{t} wt.{s} = @s wt.{s}" for s in ("vlag", "licht", "deel")] + [f"function wt:t{t}/versier"])
        p.zet(f"t{t}/versier_deel", [f"{hier}deel matches {i} run function wt:versier/deel{i}" for i, v in enumerate(LIJST, 1) if v["plek"] == "deeltjes"])


def kijk_regel(t):
    """Voor t/kijk, twee keer per seconde."""
    return [f"execute if score #t{t} wt.deel matches 1.. positioned {plek(t, 0, G, 0)} if entity @a[distance=..90] run function wt:t{t}/versier_deel"]
