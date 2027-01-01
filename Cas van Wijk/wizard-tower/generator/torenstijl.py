"""De vier torenstijlen na een Ascensie: Vuur, IJs, Natuur en Leegte.

Een stijl komt over de gewone toren heen. Eerst ruilen we de stenen om, daarna hangt er versiering aan de buitenkant.
De eigen kleur van de toren (dak, ramen en loper) blijft altijd staan.
"""
import math

from bouwen import Tekening
from toren import DAK_HOOG, HOOG

VUUR, IJS, NATUUR, LEEGTE = 1, 2, 3, 4
BLAD = ["oak_leaves[persistent=true]"] * 2 + ["azalea_leaves[persistent=true]"] * 2 + ["flowering_azalea_leaves[persistent=true]"]
BLOEM = ["poppy", "allium", "pink_tulip", "orange_tulip", "azure_bluet", "oxeye_daisy", "cornflower"]

# gewone steen -> steen van de stijl; de volgorde telt, want iets wat net geruild is mag niet nog eens geruild worden
RUIL = {
    VUUR: [("stone_bricks", "nether_bricks"), ("andesite", "red_nether_bricks"), ("cracked_stone_bricks", "cracked_nether_bricks"),
           ("mossy_stone_bricks", "magma_block"), ("cobblestone", "blackstone"), ("mossy_cobblestone", "magma_block"), ("polished_andesite", "polished_basalt[axis=y]"),
           ("deepslate_bricks", "polished_blackstone_bricks"), ("polished_deepslate", "chiseled_polished_blackstone"), ("chiseled_stone_bricks", "chiseled_nether_bricks"),
           ("chiseled_deepslate", "gilded_blackstone"), ("deepslate_tiles", "red_nether_bricks"), ("sea_lantern", "shroomlight")],
    IJS: [("stone_bricks", "packed_ice"), ("andesite", "snow_block"), ("cracked_stone_bricks", "snow_block"), ("mossy_stone_bricks", "blue_ice"),
          ("cobblestone", "packed_ice"), ("mossy_cobblestone", "blue_ice"), ("polished_andesite", "blue_ice"), ("deepslate_bricks", "snow_block"),
          ("polished_deepslate", "smooth_quartz"), ("chiseled_stone_bricks", "chiseled_quartz_block"), ("chiseled_deepslate", "sea_lantern"), ("deepslate_tiles", "packed_ice")],
    NATUUR: [("mossy_stone_bricks", "moss_block"), ("stone_bricks", "mossy_stone_bricks"), ("andesite", "moss_block"), ("cracked_stone_bricks", "mossy_cobblestone"),
             ("cobblestone", "mossy_cobblestone"), ("polished_andesite", "oak_log[axis=y]"), ("deepslate_bricks", "oak_log[axis=y]"),
             ("polished_deepslate", "stripped_oak_log[axis=y]"), ("chiseled_stone_bricks", "moss_block"), ("chiseled_deepslate", "ochre_froglight[axis=y]"),
             ("deepslate_tiles", "moss_block"), ("sea_lantern", "ochre_froglight[axis=y]")],
    LEEGTE: [("stone_bricks", "obsidian"), ("andesite", "obsidian"), ("cracked_stone_bricks", "crying_obsidian"), ("mossy_stone_bricks", "amethyst_block"),
             ("cobblestone", "obsidian"), ("mossy_cobblestone", "crying_obsidian"), ("polished_andesite", "crying_obsidian"), ("deepslate_bricks", "purpur_pillar[axis=y]"),
             ("polished_deepslate", "obsidian"), ("chiseled_stone_bricks", "amethyst_block"), ("chiseled_deepslate", "pearlescent_froglight[axis=y]"),
             ("deepslate_tiles", "obsidian"), ("sea_lantern", "pearlescent_froglight[axis=y]")],
}
TRAP = {VUUR: "red_nether_brick_stairs", IJS: "quartz_stairs", NATUUR: "mossy_stone_brick_stairs", LEEGTE: "purpur_stairs"}
TEGEL = {VUUR: "nether_brick_slab", IJS: "quartz_slab", NATUUR: "mossy_stone_brick_slab", LEEGTE: "purpur_slab"}
KANTEN = range(4)


def ruil(s, vlakken):
    """Fill-regels die in de gegeven vlakken (x1 y1 z1 x2 y2 z2) de stenen omruilen. Werkt in elke draairichting."""
    paren, klaar = list(RUIL[s]), set()
    for oud, nieuw in paren:
        assert oud not in klaar, oud
        klaar.add(nieuw.split("[")[0])
    paren += [(f"deepslate_brick_stairs[facing={k},half=top]", f"{TRAP[s]}[facing={k},half=top]") for k in ("north", "east", "south", "west")]
    paren.append(("stone_brick_slab[type=bottom]", f"{TEGEL[s]}[type=bottom]"))
    return ["fill " + " ".join(f"~{v or ''}" for v in vlak) + f" {nieuw} replace {oud}" for oud, nieuw in paren for vlak in vlakken]


def muren(onder, boven, buiten):
    """De vier muren; buiten = 11 neemt ook de uitstekende rand mee."""
    return [(-buiten, onder, -buiten, buiten, boven, -10), (-buiten, onder, 10, buiten, boven, buiten),
            (-buiten, onder, -9, -10, boven, 9), (10, onder, -9, buiten, boven, 9)]


def rondom(t, teken):
    """Roept teken(v, kant) aan voor elke kant; v wordt daarna gedraaid. In v ligt de muur op z = 10."""
    for k in KANTEN:
        v = Tekening(t.r.randrange(10**6))
        teken(v, k)
        t.plak(v, k)


def etage(s, f):
    """Versiering aan de buitenmuur van etage f. De onderste etage ligt half in de grond en houdt de ingang vrij."""
    t = Tekening(s * 100 + f)
    laag = 5 if f == 1 else 1

    def vrij(i, k):
        return not (f == 1 and k == 0 and abs(i) <= 3)

    def kant(v, k):
        diep = k % 2 == 0                    # alleen voor en achter is er ruimte voor twee blokken diep
        r = v.r
        if s == VUUR:
            for i in (-8, 8):                # lavazuilen achter glas, aan de zijkant gloeiende steen
                if f == 1:
                    continue
                v.vul(i - 1, 1, 11, i + 1, 7, 11, "nether_bricks")
                if diep:
                    v.vul(i, 2, 11, i, 6, 11, "lava")
                    v.vul(i, 2, 12, i, 6, 12, "glass")
                    for y, half in ((1, "top"), (7, "bottom")):
                        v.zet(i, y, 12, f"red_nether_brick_stairs[facing=north,half={half}]")
                else:
                    v.vul(i, 2, 11, i, 6, 11, ["magma_block", "magma_block", "shroomlight"])
            for i in (-5, 0, 5):             # vuurbakken onder de ramen
                if f > 1:
                    v.zet(i, 1, 11, "netherrack")
                    v.zet(i, 2, 11, "fire")
                    for d in (-1, 1):
                        v.zet(i + d, 1, 11, "nether_brick_fence")
        if s == IJS:
            for i in range(-11, 12):         # ijspegels aan de rand erboven, sneeuw op de rand
                if vrij(i, k) and r.random() < .55:
                    for d in range(r.choice([1, 1, 2, 2, 3, 4])):
                        v.zet(i, 8 - d, 11, ["light_blue_stained_glass_pane", "white_stained_glass_pane"][d == 0 and r.random() < .6])
                if f > 1 and abs(i) < 11:
                    v.zet(i, 1, 11, f"snow[layers={r.choice([1, 2, 2, 3, 4])}]")
            for i in (-8, 8):
                if f > 1:
                    for y in range(1, 7):
                        v.zet(i, y, 11, "sea_lantern" if y == 4 else "snow_block" if y == 6 else ["blue_ice", "packed_ice"])
                    v.zet(i, 7, 11, "snow[layers=3]")
        if s == NATUUR:
            for i in range(-11, 12):         # bladeren en bessenranken langs de bovenkant
                if not vrij(i, k):
                    continue
                if r.random() < (.85 if abs(i) >= 7 else .4):
                    lang = r.choice([0, 1, 2, 3] if abs(i) >= 7 else [0, 0, 1])
                    v.zet(i, 8, 11, "moss_block" if lang else BLAD)     # ranken blijven niet aan bladeren hangen
                    for d in range(lang):
                        v.zet(i, 7 - d, 11, BLAD if abs(i) >= 8 and d < 2 else
                              f"cave_vines{'' if d == lang - 1 else '_plant'}[berries={'true' if r.random() < .6 else 'false'}]")
            for i in (-5, 0, 5):             # bloembakken onder de ramen
                if f > 1:
                    for d in (-1, 0, 1):
                        v.zet(i + d, 1, 11, "moss_block")
                        v.zet(i + d, 2, 11, BLOEM + ["fern"])
            for i in (-9, 9):
                if f > 1:
                    v.zet(i, 1, 11, BLAD)
                    v.zet(i, 2, 11, BLAD)
        if s == LEEGTE:
            for i in (-8, 8):                # zuilen met paars licht
                if f > 1:
                    for y in range(1, 8):
                        v.zet(i, y, 11, "pearlescent_froglight[axis=y]" if y in (2, 6) else "crying_obsidian" if y == 4 else "purpur_pillar[axis=y]")
            for i in (-5, 0, 5):             # kristallen onder de ramen
                if f > 1:
                    v.zet(i, 1, 11, "amethyst_block")
                    v.zet(i, 2, 11, "amethyst_cluster[facing=up]")
                    for d in (-1, 1):
                        v.zet(i + d, 1, 11, "medium_amethyst_bud[facing=up]" if r.random() < .5 else "large_amethyst_bud[facing=up]")
            for i, y in ((-10, laag + 2), (9, 8), (10, laag + 1)):       # sterren op de hoeken
                v.zet(i, y, 11, "end_rod[facing=south]")
    rondom(t, kant)
    return t


def hoed(y):
    """Straal en midden van het dak op hoogte y, zelfde formule als toren.dak."""
    f = (y - 1) / (DAK_HOOG - 4)
    return 9.6 * (1 - f) ** 1.18 + .5, 4.5 * max(0, f - .45) ** 1.5 / .4, 2.2 * max(0, f - .5) ** 1.5 / .35


def dak(s):
    """Een slinger om de tovenaarshoed, versierde kantelen en torentjes."""
    t = Tekening(s * 31)
    r = t.r
    top = DAK_HOOG - 3
    slinger = {VUUR: ["magma_block", "magma_block", "shroomlight"], IJS: ["snow_block", "snow_block", "blue_ice"],
               NATUUR: BLAD, LEEGTE: ["crying_obsidian", "amethyst_block", "obsidian"]}[s]
    for y in range(5, top + 1):
        straal, bx, bz = hoed(y)
        for x in range(-11, 16):
            for z in range(-11, 16):
                d = math.hypot(x - bx, z - bz)
                buiten = s == NATUUR and straal < d <= straal + .9 and y < top - 3      # bladeren liggen erbovenop
                if not (straal - 1.1 < d <= straal or buiten):
                    continue
                hoek = (math.atan2(z - bz, x - bx) - y * .42) % math.pi                 # twee armen
                if min(hoek, math.pi - hoek) * max(straal, 1) < (1.5 if y < top - 6 else .9):
                    t.zet(x, y, z, slinger)
                elif s == IJS and (y > top - 7 or r.random() < .12 * y / top):
                    t.zet(x, y, z, "snow_block")
                elif s == LEEGTE and r.random() < .05:
                    t.zet(x, y, z, "pearlescent_froglight[axis=y]")
    straal, bx, bz = hoed(top)
    bx, bz = round(4.5 * .55 ** 1.5 / .4), round(2.2 * .5 ** 1.5 / .35)                 # punt van de hoed
    punten = [(bx, top + 2, bz)] + [(x, 8, z) for x in (-10, 10) for z in (-10, 10)]
    for x, y, z in punten:
        onder, boven = {VUUR: ("netherrack", "fire"), IJS: ("blue_ice", "end_rod[facing=up]"), NATUUR: ("moss_block", "flowering_azalea"),
                        LEEGTE: ("amethyst_block", "amethyst_cluster[facing=up]")}[s]
        t.zet(x, y, z, onder)
        t.zet(x, y + 1, z, boven)
    for i in range(-9, 10):                  # op de kantelen
        for x, z in ((i, -11), (i, 11), (-11, i), (11, i)):
            hoog = (i + 11) % 4 < 2
            if s == VUUR and not hoog and (i + 11) % 4 == 2:
                t.zet(x, 1, z, "netherrack")
                t.zet(x, 2, z, "fire")
            elif s == IJS:
                t.zet(x, 1, z, "snow_block")
                t.zet(x, 2, z, "snow_block" if hoog else f"snow[layers={r.choice([2, 3, 4, 5])}]")
            elif s == NATUUR:
                t.zet(x, 2, z, BLAD if hoog else BLOEM + ["fern", "air", "air"])
                if not hoog:
                    t.zet(x, 1, z, "moss_block")
            elif s == LEEGTE and (i + 11) % 4 == 0:
                t.zet(x, 2, z, "amethyst_block")
                t.zet(x, 3, z, "amethyst_cluster[facing=up]" if r.random() < .6 else "end_rod[facing=up]")
    if s == LEEGTE:                          # zwevende sterren en brokken rond de hoed
        plekken = []
        while len(plekken) < 18:
            y = r.randint(11, top + 2)
            straal, bx, bz = hoed(min(y, top))
            h, d = r.random() * 2 * math.pi, straal + r.uniform(2.3, 4.5)
            x, z = round(bx + d * math.cos(h)), round(bz + d * math.sin(h))
            if max(abs(x), abs(z)) <= 11 and all(abs(x - a) + abs(y - b) + abs(z - c) > 4 for a, b, c in plekken):
                plekken.append((x, y, z))
                t.zet(x, y, z, ["end_rod[facing=up]", "sea_lantern", "crying_obsidian", "pearlescent_froglight[axis=y]"][len(plekken) % 4])
    if s == NATUUR:                          # ranken aan de dakrand van de hoed
        for k in KANTEN:
            v = Tekening(k + 5)
            for i in range(-7, 8, 2):
                v.zet(i, 2, 10, BLAD)
            t.plak(v, k)
    return t


SFEER = {
    VUUR: ["particle lava ~ ~4 ~ 8 1 8 0 2 force", "particle flame ~ ~12 ~ 5 6 5 .01 4 force", "particle campfire_cosy_smoke ~ ~26 ~ .6 .6 .6 .01 1 force"],
    IJS: ["particle snowflake ~ ~14 ~ 10 9 10 .01 10 force", "particle end_rod ~ ~20 ~ 5 5 5 .01 1 force"],
    NATUUR: ["particle cherry_leaves ~ ~14 ~ 9 7 9 .01 4 force", "particle spore_blossom_air ~ ~8 ~ 10 5 10 0 4 force", "particle happy_villager ~ ~10 ~ 8 7 8 0 2 force"],
    LEEGTE: ["particle end_rod ~ ~16 ~ 8 8 8 .01 4 force", "particle reverse_portal ~ ~12 ~ 7 7 7 .02 8 force", "particle witch ~ ~8 ~ 9 4 9 0 3 force"],
}


def maak(p):
    """Gedeelde functies: stijl/r{draai}/<deel> kiest met #asc de juiste stijl."""
    dak_vlak = [(-11, 0, -11, 11, DAK_HOOG + 2, 11)]
    for s in RUIL:
        p.zet(f"stijl/s{s}/ruil_e1", ruil(s, muren(0, HOOG - 1, 10)))
        p.zet(f"stijl/s{s}/ruil_e", ruil(s, muren(0, HOOG - 1, 11)))
        p.zet(f"stijl/s{s}/ruil_dak", ruil(s, dak_vlak))
        p.zet(f"stijl/s{s}/sfeer", SFEER[s])
        delen = {"dak": dak(s), **{f"e{f}": etage(s, f) for f in (1, 2, 3, 4)}}
        for naam, tek in delen.items():
            basis = "dak" if naam == "dak" else "e1" if naam == "e1" else "e"
            for r in range(4):
                p.zet(f"stijl/s{s}/r{r}_{naam}", [f"function wt:stijl/s{s}/ruil_{basis}"] + tek.gedraaid(r).commandos())
    for r in range(4):
        for naam in ("dak", "e1", "e2", "e3", "e4"):
            p.zet(f"stijl/r{r}/{naam}", [f"execute if score #asc wt.tmp matches {s} run function wt:stijl/s{s}/r{r}_{naam}" for s in RUIL])
    p.zet("stijl/sfeer", [f"execute if score #asc wt.tmp matches {s} run function wt:stijl/s{s}/sfeer" for s in RUIL])


def roep(t, r, deel):
    """Regels aan het eind van een etage of dak: trek de stijl van deze toren eroverheen."""
    naam = deel if deel in ("dak", 1) else 2 + (deel - 2) % 3
    naam = naam if naam == "dak" else f"e{naam}"
    return [f"scoreboard players operation #asc wt.tmp = #t{t} wt.asc", f"execute if score #asc wt.tmp matches 1.. run function wt:stijl/r{r}/{naam}"]
