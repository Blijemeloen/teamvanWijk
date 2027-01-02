"""Torenversieringen neerzetten en laten bewegen. Van elke plek hangt er een bij je toren; kopen en kiezen staat in versierwinkel.py."""
import functools
import math

import plein
import versierbeest as B
import versiergevel as GV
import versierhemel as H
import versierlucht as L
import versiertuin as TU
import versiervlag as VL
import versiervlok as VK
import versierweer as W
from ascensie import O
from bouwen import draai_xz
from eco import S
from pak import NF, TMP, TORENS, j, num, plek, vloer_y
from straalvormen import vuur
from versierding import KLOKKEN, NUMMERS, draai, vuurvogel

LIJST = S["versieringen"]
SCORE = {"vlag": "vlag", "licht": "licht", "tuin": "tuin", "gevel": "gevel", "lucht": "lucht", "deeltjes": "deel"}     # plek -> score met je keuze
G = plein.GROND
RECHT = "left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]"
# welke beelden horen bij welke versiering; wat hier niet staat is van gewone blokjes (licht)
BEELDEN = {**{n: functools.partial(VL.vaandel, n) for n in VL.KLEUR}, "glazen": VL.glazen, "pompoenlicht": VL.pompoenlampen, "kaarsen": VL.kaarsen, "blauwvuur": VL.vuurkorven,
           "pompoenen": TU.veldje, "ketels": TU.ketels, "krijsplant": TU.krijsplantjes, "harnas": TU.harnassen, "spuwer": B.waterspuwers, "schaak": B.reuzenschaak, "wilg": B.mopperwilg, "hond": B.waakhond,
           "klimop": GV.klimop, "portret": GV.portretten, "roos": GV.roosvenster, "klok": GV.toverklok, "vuurkop": GV.drakenkop,
           "vogels": L.papiervogels, "boeken": L.boeken, "uilen": L.uilen, "spoken": L.spoken, "feniks": vuurvogel, "trein": H.nachttrein, "planeten": H.hemelbol, "torendraak": H.torendraak,
           "poollicht": W.poollicht, "onweer": W.onweer, **{n: functools.partial(VK.weer, n) for n in VK.SOORTEN}, "krans": VK.sterrenkrans}


@functools.cache
def dingen(id_):
    return BEELDEN[id_]() if id_ in BEELDEN else []


def modellen():
    """Alle modellen voor het texture pack, op naam. Dezelfde naam is ook echt hetzelfde model."""
    uit = {}
    for v in LIJST:
        for d in dingen(v["id"]):
            if d.beeld:
                assert d.naam not in uit or uit[d.naam].beeld.json() == d.beeld.json(), d.naam
                uit[d.naam] = d
    return uit


def losse():
    """De gewone voorwerpen voor wie geen texture pack heeft; met het pack zijn ze onzichtbaar."""
    return sorted({w[0] for v in LIJST for d in dingen(v["id"]) for w in d.gewoon()})


# ── Lichtjes van gewone blokjes ──────────────────────────────
def blokje(blok, hoek, maat, staat="", kantel=0):
    """Blokje met zijn kleinste hoek op deze plek (x, y, z ten opzichte van de toren, voorkant = +z)."""
    f = lambda v: ",".join(f"{num(q)}f" for q in v)
    s = f",properties:{{{staat}}}" if staat else ""
    draai = f"left_rotation:[0f,0f,{num(math.sin(kantel / 2))}f,{num(math.cos(kantel / 2))}f],right_rotation:[0f,0f,0f,1f]" if kantel else RECHT
    return hoek, "block_display", f'block_state:{{id:"minecraft:{blok}"{s}}},transformation:{{translation:[0f,0f,0f],scale:[{f(maat)}],{draai}}}'


def ding(item, midden, maat, extra=""):
    return midden, "item_display", f'item:{{id:"minecraft:{item}"}},transformation:{{translation:[0f,0f,0f],scale:[{num(maat)}f,{num(maat)}f,{num(maat)}f],{RECHT}}}{extra}'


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


# ── In het spel ──────────────────────────────────────────────
def maak(p):
    assert len({v["id"] for v in LIJST}) == len(LIJST) and {v["plek"] for v in LIJST} == set(SCORE)
    gangen, praters = {}, set()
    for i, v in enumerate(LIJST, 1):
        alles = dingen(v["id"])
        blokjes = licht(v["id"]) if v["plek"] == "licht" and not alles else []
        assert alles or blokjes or v["id"] in W.DEELTJES, v["id"]
        for r in range(4):
            regels = []
            for (x, y, z), soort, nbt in blokjes:
                wx, wz = draai_xz(x, z, r)
                regels.append(f'summon {soort} ~{num(wx)} ~{num(y)} ~{num(wz)} {{Tags:["wt.vnieuw"],Rotation:[{90 * r}f,0f],view_range:1.2f,brightness:{{sky:15,block:15}},{nbt}}}')
            p.zet(f"versier/r{r}/v{i}", regels + [q for d in alles if not d.dak for q in d.neer(r)])
            if any(d.dak for d in alles):
                p.zet(f"versier/r{r}/d{i}", [q for d in alles if d.dak for q in d.neer(r)])
        for d in alles:
            if d.rond:                       # zo vliegen de voorwerpen zonder texture pack gewoon mee
                gangen[f"rond{d.rond}"] = [draai(d.rond)]
            if d.leeft():
                assert gangen.setdefault(d.gang, d.regels()) == d.regels(), d.gang
            if d.praat:
                praters.add(d.praat)
        if v["id"] in W.DEELTJES:
            p.zet(f"versier/deel{i}", W.DEELTJES[v["id"]])
    op_nr = {nr: naam for naam, nr in NUMMERS.items()}
    assert set(gangen) >= set(NUMMERS)
    for naam in NUMMERS:
        p.zet(f"versier/b/{naam}", gangen[naam])
    wie = lambda a, z, f: f"execute if score @s wt.vb matches {a}..{z} run return run function wt:versier/{f}"
    p.zet("versier/b", [wie(a, a + 11, f"tak{a}") for a in range(1, len(op_nr) + 1, 12)])
    for a in range(1, len(op_nr) + 1, 12):
        p.zet(f"versier/tak{a}", [wie(n, n, f"b/{op_nr[n]}") for n in range(a, a + 12) if n in op_nr])
    p.zet("versier/klok", ["scoreboard players add #vkl wt.sys 1"] + [q for n in sorted(KLOKKEN) for q in (f"scoreboard players set #k {TMP} {n}", f"{O} #vk{n} wt.sys = #vkl wt.sys", f"{O} #vk{n} wt.sys %= #k {TMP}")])
    for naam, n in (("spuw", 5), ("spuw_groot", 11)):
        p.zet(f"versier/{naam}", [vuur(f"^ ^{num(round(-.04 * z, 2))} ^{num(z)}", round(.08 + .07 * z, 2), 3 + 2 * z, round(min(4, 1 + .28 * z), 2)) for z in range(n)] + [f"particle lava ^ ^ ^{n / 2} .3 .2 .3 0 1 force", f"particle campfire_cosy_smoke ^ ^.5 ^{n} .4 .3 .4 .01 1 force"])
    for wie in praters:
        zinnen = S["versierwinkel"]["praatjes"][wie]
        p.zet(f"versier/praat_{wie}", ["kill @e[type=text_display,tag=wt.vbel,distance=..2.5]", "execute unless entity @a[distance=..14] run return 0", f"execute store result score #w {TMP} run random value 1..{len(zinnen) * 4}"]
              + [f'execute if score #w {TMP} matches {k} run summon text_display ^ ^-2.45 ^1.6 {{Tags:["wt.vbel"],Rotation:[0f,0f],billboard:"center",background:-1610612736,line_width:150,view_range:.35f,brightness:{{sky:15,block:15}},text:{j({"text": "“" + z + "”", "color": "white"})},transformation:{{translation:[0f,0f,0f],scale:[1.15f,1.15f,1.15f],{RECHT}}}}}' for k, z in enumerate(zinnen, 1)])
    for t in TORENS:
        per_toren(p, t)


def per_toren(p, t):
    r, hier = plein.TORENS[t - 1][2], f"execute if score #t{t} wt."
    midden = f"positioned {plek(t, 0, G, 0)}"
    kies = lambda soort: [f"{hier}{SCORE[v['plek']]} matches {i} run function wt:versier/r{r}/{soort}{i}" for i, v in enumerate(LIJST, 1) if any(d.dak == (soort == "d") for d in dingen(v["id"])) or soort == "v" and not dingen(v["id"]) and v["plek"] == "licht"]
    p.zet(f"t{t}/versier_hoog", kies("d"))
    p.zet(f"t{t}/versier_laag", kies("v"))
    p.zet(f"t{t}/versier", [f"kill @e[tag=wt.v{t}]", f"execute {midden} run kill @e[type=text_display,tag=wt.vbel,distance=..20]", f"execute {midden} run function wt:t{t}/versier_laag"]
          + [f"{hier}etages matches {f} positioned {plek(t, 0, vloer_y(f + 1), 0)} run function wt:t{t}/versier_hoog" for f in range(1, NF + 1)]
          + [f"execute if score #t{t} wt.trof matches 1.. run function wt:reus/trofee_t{t}", "execute as @e[type=item_display,tag=wt.vnieuw,tag=wt.vb] store result score @s wt.vb run data get entity @s data.n", f"tag @e[tag=wt.vnieuw] add wt.v{t}", "tag @e[tag=wt.vnieuw] remove wt.vnieuw"])
    p.zet(f"t{t}/versier_van", [f"{O} #t{t} wt.{s} = @s wt.{s}" for s in SCORE.values()] + [f"{O} #t{t} wt.trof = @s wt.trof", f"scoreboard players set #t{t} wt.vproef 0", f"function wt:t{t}/versier"])
    p.zet(f"t{t}/versier_deel", [f"{hier}deel matches {i} run function wt:versier/deel{i}" for i, v in enumerate(LIJST, 1) if v["id"] in W.DEELTJES])


def kijk_regel(t):
    """Voor t/kijk, twee keer per seconde: is er iemand in de buurt?"""
    return [f"execute positioned {plek(t, 0, G, 0)} store success score #t{t} wt.vzicht if entity @a[distance=..110]",
            f"execute if score #t{t} wt.vzicht matches 1 if score #t{t} wt.deel matches 1.. positioned {plek(t, 0, G, 0)} run function wt:t{t}/versier_deel",
            f"execute if score #t{t} wt.vproef matches 1.. run function wt:sier/proef{t}"]


def tik_regel(t):
    """Voor t/tik: elke stap van de klok bewegen de versieringen verder, als er iemand kijkt."""
    return f"execute if score #fase5 wt.sys matches {t % 5} if score #t{t} wt.vzicht matches 1 as @e[type=item_display,tag=wt.v{t},tag=wt.vb] at @s run function wt:versier/b"
