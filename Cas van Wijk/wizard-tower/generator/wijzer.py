"""De vliegwijzer: een pijltje onder in beeld dat vertelt welke kant je op moet sturen, en licht dat alleen in de volgende ring draait.

Met het texture pack is het een grote getekende pijl in zestien standen, anders een gewoon pijltje uit Minecraft.
"""
import math

import numpy as np
from PIL import Image

from ascensie import O
from pak import TMP, j, num

STANDEN = 16                                 # 0 = rechts, 4 = omhoog, 8 = links, 12 = omlaag
GEWOON = "➡⬈⬆⬉⬅⬋⬇⬊"
TEKEN = 0xE100                               # eigen tekens van het texture pack: de zestien pijlen en het rondje
PIJL = {"storage": "wt:wijs", "nbt": "pijl", "interpret": True}
GRENZEN = [199, 668, 1497, 5027]             # tangens (keer duizend) van 11,25, 33,75, 56,25 en 78,75 graden


def maak(p):
    naam = lambda i, los, kleur: f"data modify storage wt:wijs pijl set value {j({'translate': f'wt.pijl.{i}', 'fallback': los, 'color': kleur})}"
    meet = lambda score, plek, wie="@s": f"execute store result score {score} {TMP} run data get entity {wie} Rotation[{plek}] 10"
    p.zet("wijs/fase", [f"{O} #fase2 {TMP} = #fase4 wt.sys", f"{O} #fase2 {TMP} %= #2 wt.sys", f"scoreboard players set #n {TMP} 5", f"{O} #wijs {TMP} = #fase40 wt.sys", f"{O} #wijs {TMP} /= #4 wt.sys", f"{O} #wijs {TMP} %= #n {TMP}"])
    p.zet("wijs/laad", naam(4, GEWOON[2], "gold"))
    # als de speler, op zijn ogen, met de blik naar het doel; #ruim = zoveel tienden van graden mag je ernaast zitten
    p.zet("wijs/richt", [
        "execute summon marker run function wt:wijs/doel", meet("#wy", 0), meet("#wp", 1),
        f"scoreboard players set #n {TMP} 3600", f"{O} #wx {TMP} -= #wy {TMP}", f"scoreboard players add #wx {TMP} 1800", f"{O} #wx {TMP} %= #n {TMP}", f"scoreboard players remove #wx {TMP} 1800",
        f"{O} #wp {TMP} -= #wd {TMP}",       # boven nul = omhoog kijken
        # achter je: alleen de kant op waar je het snelst omdraait
        f"execute unless score #wx {TMP} matches -900..900 run scoreboard players set #wp {TMP} 0",
        f"{O} #wa {TMP} = #wx {TMP}", f"execute if score #wa {TMP} matches ..-1 run {O} #wa {TMP} *= #-1 wt.sys", f"{O} #wb {TMP} = #wp {TMP}", f"execute if score #wb {TMP} matches ..-1 run {O} #wb {TMP} *= #-1 wt.sys",
        f"execute if score #wa {TMP} <= #ruim {TMP} if score #wb {TMP} <= #ruim {TMP} run return run {naam('raak', '◎', 'green')}",
        f"{O} #wb {TMP} *= #1000 wt.sys", f"execute if score #wa {TMP} matches 0 run scoreboard players set #wa {TMP} 1", f"{O} #wb {TMP} /= #wa {TMP}", f"scoreboard players set #ws {TMP} 0",
        *[f"execute if score #wb {TMP} matches {g}.. run scoreboard players set #ws {TMP} {i}" for i, g in enumerate(GRENZEN, 1)],
        # van een kwart cirkel naar een hele
        f"execute if score #wp {TMP} matches ..-1 run {O} #ws {TMP} *= #-1 wt.sys", f"execute if score #wx {TMP} matches ..-1 run scoreboard players set #n {TMP} 8", f"execute if score #wx {TMP} matches ..-1 run {O} #n {TMP} -= #ws {TMP}", f"execute if score #wx {TMP} matches ..-1 run {O} #ws {TMP} = #n {TMP}",
        f"execute if score #ws {TMP} matches ..-1 run scoreboard players add #ws {TMP} {STANDEN}",
        *[f"execute if score #ws {TMP} matches {i} run {naam(i, GEWOON[round(i / 2 + .01) % 8], 'gold')}" for i in range(STANDEN)]])
    p.zet("wijs/doel", ["rotate @s ~ ~", meet("#wx", 0), meet("#wd", 1), "kill @s"])


def naar(plek, entiteit=""):
    """Regels om de pijl naar een plek (of wezen) te laten wijzen; aanroepen als de speler. Ver weg moet je preciezer mikken."""
    doel = f"facing entity {entiteit} feet" if entiteit else f"facing {plek}"
    rond = f"at {entiteit}" if entiteit else f"positioned {plek}"
    return [f"scoreboard players set #ruim {TMP} 60", f"execute {rond} if entity @s[distance=..32] run scoreboard players set #ruim {TMP} 100", f"execute {rond} if entity @s[distance=..16] run scoreboard players set #ruim {TMP} 190",
            f"execute at @s anchored eyes positioned ^ ^ ^ {doel} run function wt:wijs/richt"]


def ringlicht(midden, richting, straal):
    """Licht dat binnen de ring ronddraait, als een poort: vijf beelden, twee armen. Niets erbuiten en niets ervoor."""
    n = np.array(richting) / np.linalg.norm(richting)
    a = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    r = []
    for beeld in range(5):
        keer = f"execute if score #wijs {TMP} matches {beeld} run particle "
        for arm in range(2):
            for i in range(6):
                d = .5 + (straal - .5) * i / 5
                h = math.pi * (arm + beeld / 5) + d * .55
                q = np.array(midden) + d * (math.cos(h) * a + math.sin(h) * b)
                r.append(f"{keer}dust{{color:{'[1.,.85,.3]' if i % 2 else '[.8,.5,1.]'},scale:{num(2.2 + .25 * i)}}} {' '.join(num(v) for v in q)} 0 0 0 0 1 force @s")
    return r


# ── Texture pack ─────────────────────────────────────────────
def glief(hoek=None):
    """Een pijl (of het rondje) van 24 bij 24, in grijstinten: het spel kleurt hem goud of groen."""
    n, g = 24, 4
    y, x = np.mgrid[0:n * g, 0:n * g] / g + .5 / g - n / 2
    if hoek is None:
        r = np.hypot(x, y)
        vorm = lambda m: (np.abs(r - 7.4) < 1.5 + m) | (r < 2.4 + m)
    else:
        c, s = math.cos(hoek), math.sin(hoek)
        u, v = x * c - y * s, np.abs(x * s + y * c)                # u = langs de pijl
        vorm = lambda m: ((u > -9 - m) & (u < 1.5) & (v < 2.3 + m)) | ((u > -.2 - m) & (v < (9.4 - u) * .84 + m * 1.35) & (u < 9.4 + m))
    klein = lambda q: q.reshape(n, g, n, g).mean((1, 3)) > .5
    a = np.zeros((n, n, 4))
    a[klein(vorm(1.25))] = (40, 34, 30, 255)
    licht = 205 + 50 * np.clip((6 - np.mgrid[0:n, 0:n][0] + 8) / 12, 0, 1)
    for i in range(3):
        a[..., i] = np.where(klein(vorm(0)), licht, a[..., i])
    a[klein(vorm(0)), 3] = 255
    a[0, n - 1] = np.where(a[0, n - 1, 3] > 0, a[0, n - 1], (255, 255, 255, 1))       # onzichtbaar stipje: zo zijn alle pijlen even breed
    return Image.fromarray(a.astype("uint8"), "RGBA")


def pak(js, png):
    plaat = Image.new("RGBA", (24 * (STANDEN + 1), 24))
    for i in range(STANDEN + 1):
        plaat.paste(glief(math.tau * i / STANDEN if i < STANDEN else None), (24 * i, 0))
    png("assets/wt/textures/font/pijl.png", plaat)
    tekens = [chr(TEKEN + i) for i in range(STANDEN + 1)]
    js("assets/minecraft/font/default.json", {"providers": [{"type": "bitmap", "file": "wt:font/pijl.png", "height": 20, "ascent": 15, "chars": ["".join(tekens)]}]})
    js("assets/wt/lang/en_us.json", {f"wt.pijl.{i if i < STANDEN else 'raak'}": t for i, t in enumerate(tekens)})
