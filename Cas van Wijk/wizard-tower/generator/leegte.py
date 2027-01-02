"""De Leegte: een eigen dimensie met een zwevend eiland tussen de sterren, en de doorgang in de Grote Poort."""
import math
import random

import plein
from bouwen import Tekening
from eco import S
from pak import T, TMP, j, kleur_int

VLOER = 80                                   # bovenste blok van het eiland; je loopt op 81
AANKOMST = f"0.5 {VLOER + 1} 27.5"
TERUG = (0, VLOER + 4, 33)                   # hart van de poort terug
HOEK = 64                                    # zover laden we tijdens het bouwen
MIDDEN = plein.GROND + 9


def dimensie(p):
    """Sterrenhemel zonder zon, altijd hetzelfde licht, en verder helemaal leeg."""
    p.js("data/wt/dimension_type/leegte.json", {
        "ambient_light": 0.35, "coordinate_scale": 1.0, "has_ceiling": False, "has_ender_dragon_fight": False, "has_fixed_time": True, "has_skylight": True,
        "height": 256, "logical_height": 256, "min_y": 0, "infiniburn": "#minecraft:infiniburn_end", "monster_spawn_block_light_limit": 0, "monster_spawn_light_level": 0,
        "attributes": {"minecraft:visual/ambient_light_color": "#4a3f66", "minecraft:visual/sky_light_factor": .45, "minecraft:visual/sky_light_color": "#b49cff",
                       "minecraft:visual/star_brightness": 1.0, "minecraft:visual/sun_angle": 180.0, "minecraft:visual/moon_angle": 35.0, "minecraft:visual/star_angle": 20.0,
                       "minecraft:visual/cloud_color": "#00000000"}})
    p.js("data/wt/worldgen/biome/leegte.json", {
        "attributes": {"minecraft:visual/sky_color": "#06030f", "minecraft:visual/fog_color": "#0d0620",
                       "minecraft:visual/ambient_particles": [{"particle": {"type": "minecraft:end_rod"}, "probability": .0006}]},
        "carvers": [], "features": [], "downfall": 0.0, "temperature": .5, "has_precipitation": False, "effects": {"water_color": "#6a3fe4"}})
    p.js("data/wt/dimension/leegte.json", {"type": "wt:leegte", "generator": {"type": "minecraft:flat", "settings": {
        "biome": "wt:leegte", "layers": [], "features": False, "lakes": False, "structure_overrides": []}}})


def rots(t, cx, cy, cz, straal, diep, r, top, binnen):
    """Zwevende rots: vlak van boven, puntig van onderen."""
    fase = [r.uniform(0, 6.28) for _ in range(3)]
    for x in range(-straal - 4, straal + 5):
        for z in range(-straal - 4, straal + 5):
            h = math.atan2(z, x)
            rand = straal * (1 + .07 * math.sin(3 * h + fase[0]) + .05 * math.sin(5 * h + fase[1]) + .03 * math.sin(9 * h + fase[2]))
            d = math.hypot(x, z) / rand
            if d > 1:
                continue
            n = max(1, round(diep * (1 - d ** 1.6) + 1.5 * math.sin(x * .9 + fase[1]) * math.cos(z * .8 + fase[2])))
            zak = 1 if d > .93 else 0
            for y in range(cy - n, cy + 1 - zak):
                t.zet(cx + x, y, cz + z, top(x, z, d, r) if y == cy - zak else binnen[min(len(binnen) - 1, (cy - y) * len(binnen) // (diep + 1))])


def eiland():
    t = Tekening(21)
    r = random.Random(21)

    def top(x, z, d, r):
        a = math.hypot(x, z)
        plek = math.sin(x * .31 + 1) * math.cos(z * .27) + .6 * math.sin(x * .13 - z * .19 + 2) + .25 * r.random()     # grote vlekken in plaats van spikkels
        if abs(x) <= 2 and 15 < z < 31:                            # pad naar de machine
            return "purpur_pillar[axis=y]" if abs(x) == 2 else "end_stone_bricks"
        if 14.5 < a <= 16:
            return "purpur_block"
        if a <= 14.5:
            return "end_stone_bricks"
        if d > .97:
            return "end_stone"
        return "moss_block" if plek > .95 else "amethyst_block" if plek < -1.02 else "purpur_block" if plek < -.86 else r.choice(["end_stone"] * 30 + ["crying_obsidian"])
    rots(t, 0, VLOER, 0, 37, 24, r, top, ["end_stone", "end_stone", "obsidian", "crying_obsidian"])
    for i in range(8):                                             # sterrenlantaarns in een kring
        h = math.radians(45 * i + 22.5)
        x, z = round(19 * math.cos(h)), round(19 * math.sin(h))
        t.vul(x, VLOER + 1, z, x, VLOER + 4, z, "purpur_pillar[axis=y]")
        t.zet(x, VLOER + 5, z, "pearlescent_froglight[axis=y]"), t.zet(x, VLOER + 6, z, "end_rod[facing=up]")
        for dx, dz, f in ((1, 0, "east"), (-1, 0, "west"), (0, 1, "south"), (0, -1, "north")):
            t.zet(x + dx, VLOER + 5, z + dz, f"end_rod[facing={f}]")
    for i, (x, z, hoog) in enumerate(((-25, 8, 7), (26, 4, 8), (-21, -19, 9), (20, -22, 7), (2, -29, 8), (-14, 26, 6), (15, 25, 6))):
        boompje(t, x, VLOER + 1, z, hoog, ["magenta", "purple", "light_blue"][i % 3], r)
    for _ in range(46):                                            # kristallen in het gras
        h, a = r.uniform(0, 6.28), r.uniform(20, 32)
        x, z = round(a * math.cos(h)), round(a * math.sin(h))
        if abs(x) > 4 and (x, VLOER + 1, z) not in t.b and t.b.get((x, VLOER, z)):
            t.zet(x, VLOER + 1, z, r.choice(["amethyst_cluster[facing=up]", "amethyst_cluster[facing=up]", "large_amethyst_bud[facing=up]", "allium", "chorus_flower"]))
    for i in range(11):                                            # kleine eilandjes eromheen
        h, a = math.radians(i * 360 / 11 + 12), r.uniform(45, 54)
        s, y = r.choice([3, 4, 5]), VLOER + r.randint(-10, 16)
        x, z = round(a * math.cos(h)), round(a * math.sin(h))
        rots(t, x, y, z, s, s + 3, r, lambda x, z, d, r: r.choice(["end_stone", "end_stone", "moss_block"]), ["end_stone", "obsidian"])
        if i % 3 == 0:
            boompje(t, x, y + 1, z, 5, ["light_blue", "magenta"][i % 2], r)
        else:
            t.zet(x, y + 1, z, "amethyst_block"), t.zet(x, y + 2, z, "amethyst_cluster[facing=up]"), t.zet(x + 1, y + 1, z, "pearlescent_froglight[axis=y]")
    poort_terug(t)
    return t


def boompje(t, x, y, z, hoog, kleur, r):
    """Boom van huilend obsidiaan met glazen bladeren."""
    t.vul(x, y, z, x, y + hoog - 2, z, "crying_obsidian")
    for dx in range(-3, 4):
        for dy in range(-2, 4):
            for dz in range(-3, 4):
                if dx * dx + dz * dz + dy * dy * 1.7 <= 8.6 and (dx, dz) != (0, 0) or (dx, dz) == (0, 0) and dy >= 1 and dy < 3:
                    if r.random() < .86:
                        t.zet(x + dx, y + hoog - 2 + dy, z + dz, [f"{kleur}_stained_glass"] * 7 + ["pearlescent_froglight[axis=y]"])


def poort_terug(t):
    cx, cy, cz = TERUG
    for x in range(-5, 6):
        for dy in range(-5, 6):
            d = math.hypot(x, dy)
            if cy + dy > VLOER and 3.4 <= d <= 4.6:
                t.zet(cx + x, cy + dy, cz, "amethyst_block" if (x + dy) % 3 == 0 else "crying_obsidian")
            elif cy + dy > VLOER and d < 3.4:
                t.zet(cx + x, cy + dy, cz, GAT)


GAT = 'end_gateway{Age:-9223372036854775808L}'         # sterrengat; zonder bestemming doet het blok zelf niets


def doorgang():
    """Het sterrengat in de ring van de Grote Poort."""
    t = Tekening()
    for x in range(-6, 7):
        for dy in range(-6, 7):
            if math.hypot(x, dy) < 6.6 and MIDDEN + dy > plein.GROND + 2:
                t.zet(x, MIDDEN + dy, 0, GAT)
    return t


def maak(p):
    from torens import tekstblok
    dimensie(p)
    cmd = eiland().commandos(rel=False)
    stukken = [cmd[i:i + 2500] for i in range(0, len(cmd), 2500)]
    for i, r in enumerate(stukken):
        p.zet(f"leegte/eiland{i}", r)
    # opbouwen in stapjes; de stukken wereld worden alleen daarvoor geladen
    rand = range(-HOEK, HOEK, 16)
    p.zet("leegte/maak", ["scoreboard players set #leegte_er wt.sys 0", "scoreboard players set #leegte_klaar wt.sys 0", "scoreboard players set #show_klaar wt.sys 0", "execute in wt:leegte run scoreboard players set #leegte_er wt.sys 1",
                          "execute unless score #leegte_er wt.sys matches 1 run return run tellraw @a " + j({"text": "Herstart de server een keer, dan verschijnt de Leegte.", "color": "red"}),
                          f"execute in wt:leegte run forceload add {-HOEK} {-HOEK} {HOEK - 1} {HOEK - 1}", "schedule function wt:leegte/maak0 10t"])
    for i in range(len(stukken)):
        wacht = [f"execute in wt:leegte unless loaded {x} 64 {z} run return run schedule function wt:leegte/maak0 10t" for x in rand for z in rand] if i == 0 else []
        if i == 0:
            wacht += ["execute in wt:leegte run worldborder center 0 0", "execute in wt:leegte run worldborder set 2000", "execute in wt:leegte run worldborder warning distance 2"]
        p.zet(f"leegte/maak{i}", wacht + [f"execute in wt:leegte run function wt:leegte/eiland{i}", f"schedule function wt:leegte/maak{i + 1} 4t"])
    p.zet(f"leegte/maak{len(stukken)}", ["execute in wt:leegte run function wt:eind/bouw", "schedule function wt:leegte/maak_klaar 10t"])
    p.zet("leegte/maak_klaar", ["execute in wt:leegte run forceload remove all", "execute in wt:leegte run forceload add -48 -48 47 47", "scoreboard players set #leegte_klaar wt.sys 1", "function wt:intro/bouw"])
    cx, cy, cz = TERUG
    p.zet("leegte/bord", ["kill @e[tag=wt.leegtebord,distance=0..]", tekstblok(["wt.leegtebord"], j({"text": T["leegte_terug"], "color": "light_purple", "bold": True}),
                                                                   f"{cx + .5} {cy + 5.6} {cz + .5}", kleur_int(0x80101018), schaal=1.4)])

    # de doorgang: open zodra de eerste speler vier keer opnieuw is begonnen
    p.zet("leegte/open", ["scoreboard players set #leegte wt.sys 1", "function wt:leegte/doorgang", "function wt:eind/begin", "function wt:poort/bouw",
                          "tellraw @a " + j({"text": T["leegte_open"], "color": "light_purple", "bold": True}), "execute as @a at @s run playsound block.end_portal.spawn player @s ~ ~ ~ .6 1",
                          f"particle reverse_portal 0.5 {MIDDEN} 0.5 3 3 .5 .3 400 force"])
    p.zet("leegte/doorgang", doorgang().commandos(rel=False))
    p.zet("leegte/in", [
        "execute if score @s wt.meld matches 1.. unless score @s wt.asc matches 4.. unless score #eind_af wt.sys matches 1 run return 0",
        "execute unless score @s wt.asc matches 4.. unless score #eind_af wt.sys matches 1 run return run function wt:melding/leegte_dicht",
        "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:dier/weg",
        "particle reverse_portal ~ ~1 ~ .4 .8 .4 .1 60 force", f"execute in wt:leegte run tp @s {AANKOMST} 180 -8",
        "title @s times 10 50 20", "title @s subtitle " + j({"text": T["leegte_welkom_onder"], "color": "white"}), "title @s title " + j({"text": T["leegte_welkom"], "color": "light_purple"}),
        "execute at @s run playsound block.portal.travel player @s ~ ~ ~ .25 1.4"])
    p.zet("melding/leegte_dicht", ["title @s actionbar " + j({"text": T["leegte_dicht"], "color": "yellow"}), "scoreboard players set @s wt.meld 12",
                                   "playsound block.note_block.bass player @s ~ ~ ~ .4 1"])
    p.zet("leegte/uit", ["function wt:dier/weg", "execute in minecraft:overworld run tp @s 0.5 64 13.5 0 0", "execute at @s run playsound block.portal.travel player @s ~ ~ ~ .2 1.6"])
    p.zet("leegte/speler", [
        "execute if score @s wt.baan matches 6..8 run return 0",       # een minigame regelt het zelf
        "execute if block ~ ~ ~ end_gateway run return run function wt:leegte/uit",
        f"execute if entity @s[y=-64,dy={64 + VLOER - 24}] run return run function wt:leegte/gevallen",
        "execute if block ~ ~ ~ #wt:knop run return run function wt:eind/op_knop",
        "execute if score @s wt.op matches 1 unless block ~ ~-1 ~ #wt:knop run scoreboard players set @s wt.op 0"])
    p.zet("leegte/gevallen", [f"tp @s {AANKOMST} 180 -8", "execute at @s run playsound entity.enderman.teleport player @s ~ ~ ~ .5 1.2"])
