"""Korte animaties: wezens met een eigen tijdlijn die daarna vanzelf verdwijnen."""
import math

from pak import num
from straalvormen import FEL, mooi, quat, teken_nbt, vorm

BEELDEN = 8                                  # zo veel plaatjes heeft een lichtflits in het texture pack


class Fx:

    def __init__(self, p):
        self.p, self.n = p, 0

    def zet(self, naam, delen, extra=()):
        """delen = [(soort, plek, nbt zonder tags, tijdlijn {tik: [regels]}, levensduur, achterstevoren?)]."""
        r = list(extra)
        for soort, plek, nbt, tijd, duur, *om in delen:
            self.n += 1
            i = self.n
            x, _, z = plek.split()           # ^ = met de blik mee; op een plek ernaast = nooit meedraaien; anders rechtop
            draai = "execute rotated ~180 0 run rotate @s ~ ~" if om else "rotate @s ~ ~" if "^" in plek else "rotate @s 0 0" if x + z != "~~" else "rotate @s ~ 0"
            r += [f'summon {soort} {plek} {{Tags:["wt.fx","wt.fxn"],{nbt}}}', f"execute positioned {plek} as @e[type={soort},tag=wt.fxn,distance=..1,limit=1] run function wt:fx/begin{i}"]
            self.p.zet(f"fx/begin{i}", [f"scoreboard players set @s wt.p {i}", "scoreboard players set @s wt.leeft 0", draai, "tag @s remove wt.fxn"])
            self.p.zet(f"fx/t{i}", [f"execute if score @s wt.leeft matches {t} run {q}" for t, regels in sorted(tijd.items()) for q in regels] + [f"execute if score @s wt.leeft matches {duur}.. run kill @s"])
        self.p.zet(f"fx/{naam}", r)

    def klaar(self):
        r = ["scoreboard players add @s wt.leeft 1"]
        for a in range(1, self.n + 1, 10):   # in groepjes van tien, dan is zoeken snel
            b = min(self.n, a + 9)
            r.append(f"execute if score @s wt.p matches {a}..{b} run return run function wt:fx/groep{a}")
            self.p.zet(f"fx/groep{a}", [f"execute if score @s wt.p matches {i} run return run function wt:fx/t{i}" for i in range(a, b + 1)])
        self.p.zet("fx/tik", r + ["kill @s"])


def groei(duur, t, s, draai=None, extra=""):
    """Glij in zoveel tikken naar deze maat, plek en draaiing."""
    v = vorm(t, s, draai or "[0f,0f,0f,1f]")
    return f"data merge entity @s {{start_interpolation:0,interpolation_duration:{duur},{extra}{v}}}"


def teken(t, kleur, van, tot, duur, vast=False, plek="~ ~ ~", draai=90):
    """Een teken dat groeit, draait en vervaagt."""
    def op(s, q):                            # het hart van het teken blijft op zijn plek, ook als het draait
        h = math.radians(draai) if vast else 0
        return groei(duur, (.125 * s * math.sin(h), -.125 * s * math.cos(h), 0), (s,) * 3, q)
    return ("text_display", plek, teken_nbt(t, kleur, van, vast), {1: [op(tot, quat("z", draai) if vast else None)], max(2, duur - 3): ["data merge entity @s {text_opacity:90b}"], duur: ["data merge entity @s {text_opacity:45b}"]}, duur + 3)


def knal(maat, kleur, tweede, plek="~ ~ ~", wacht=0, duur=1):
    """Een lichtflits die openspat: een ster, een schokgolf en vonken. Beeld voor beeld uit het texture pack."""
    zet = lambda k: f'data modify entity @s item.components."minecraft:custom_model_data".strings set value ["wt_knal{k}"]'
    tijd = {wacht + 1 + k * duur: [zet(k)] for k in range(BEELDEN)}
    return ("item_display", plek, f'billboard:"center",{FEL},view_range:4f,{mooi("knal_uit" if wacht else "knal0", (kleur, tweede))},{vorm((0, 0, 0), (maat,) * 3)}', tijd, wacht + 1 + BEELDEN * duur)
