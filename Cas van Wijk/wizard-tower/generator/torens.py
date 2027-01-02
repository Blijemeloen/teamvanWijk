"""Alles wat per toren gemaakt wordt: bouwen, knoppen, lopende band, herstel."""
import ascensie
import eco
import machines as M
import plein
import toren
import versiering
import torenstijl
from bouwen import draai_xz, lucht
from eco import ASC, ETAGES, MLD, S
from pak import (BASIS_Y, DONKER, GROEN, KLAAR, NEER, NF, OP, PAARS, T, TMP, TORENS, blok, doos, j, num, plek, snbt, vloer_y)

TEKST_HOOG = 4.15          # boven de knoppen, zodat je eronderdoor de machine ziet werken
LAMP_AAN, LAMP_UIT = "ochre_froglight", "tinted_glass"
O = "scoreboard players operation"


def tekstblok(tags, tekst, pos, achter, rot=None, schaal=1.0, zicht=.5, breed=220):
    vast = f',Rotation:[{rot}f,0f]' if rot is not None else ',billboard:"center"'
    return (f'summon text_display {pos} {{Tags:[{",".join(j(t) for t in tags)}],text:{tekst},background:{achter},'
            f'line_width:{breed},view_range:{zicht}f,brightness:{{sky:15,block:15}}{vast},transformation:{{translation:[0f,0f,0f],'
            f'scale:[{schaal}f,{schaal}f,{schaal}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}')


def machine_plek(m):
    return M.PLEKKEN[m]


def knop_xz(m):
    x, z, k = machine_plek(m)
    dx, dz = draai_xz(M.KNOP_B, 0, k)
    return x + dx, z + dz


def voorwerp(f, m):
    """Product na machine m, met een merkje waar het texture pack een plaatje aan hangt."""
    item = ETAGES[f - 1]["machines"][m]["item"]
    naam, rest = item.rstrip("]").split("[", 1) if "[" in item else (item, "")
    return f'{naam}[{rest + "," if rest else ""}custom_model_data={{strings:["wt_f{f}_m{m}"]}}]'


def knop_tekst(f, m, n, asc):
    """Tekst bij machine m op niveau n (0 = nog te koop), met de prijs na asc keer opnieuw beginnen."""
    e = ETAGES[f - 1]
    ma = e["machines"][m]
    fac = lambda q: eco.toon_factor(eco.factor(ma, q))
    sec = lambda q: f"{e['bron_ticks'][q - 1] / 20:.1f}".replace(".", ",")
    naam = {"text": ma["naam"], "color": "white", "bold": True}
    if m == 0:
        effect = f"1 {e['enkel']} per {sec(n)} s" + (f" → {sec(n + 1)} s" if n < 5 else "")
    elif n == 0:
        effect = f"{e['product']} x{fac(1)}"
    else:
        effect = f"x{fac(n)}" + (f" → x{fac(n + 1)}" if n < 5 else "")
    rang = f"  niveau {n}" if n else ""
    if n == 5:
        onder = {"text": T["maximaal"], "color": "aqua"}
    else:
        onder = {"text": ("Kopen: " if n == 0 else "Upgrade: ") + f"{eco.toon(eco.prijs(ma, n, asc))} {T['munten']}", "color": "gold"}
    return j([naam, {"text": rang, "color": "gray", "bold": False}, {"text": f"\n{effect}\n", "color": "aqua" if n < 5 else "white", "bold": False},
              {**onder, "bold": False}])


def gedeeld(p):
    """Functies die niet per toren verschillen (of alleen per draairichting)."""
    for r in range(4):
        for f in KLAAR:
            for m, maak in enumerate(M.MACHINES[f]):
                x, z, k = machine_plek(m)
                tek = maak()
                regels = toren.Tekening().plak(tek, k, x, 0, z).gedraaid(r).commandos()
                regels += [summon(ent, x, z, k, r) for ent in tek.ents]
                p.zet(f"bouw/r{r}/f{f}_m{m}", regels)
        x, z, k = M.KIST
        tek = M.verkoopkist()
        p.zet(f"bouw/r{r}/kist", toren.Tekening().plak(tek, k, x, 0, z).gedraaid(r).commandos()
              + [summon(ent, x, z, k, r) for ent in tek.ents])
        for m in range(6):                   # niveaulampjes: een kolom van vijf
            x, z, k = machine_plek(m)
            dx, dz = draai_xz(1, -2, k)
            lx, lz = draai_xz(x + dx, z + dz, r)
            regels = []
            for n in range(1, 6):
                for conditie, lit in ((f"{n}..", LAMP_AAN), (f"..{n - 1}", LAMP_UIT)):
                    regels.append(f"execute if score #lvl {TMP} matches {conditie} run setblock ~{lx} ~{n + 1} ~{lz} {lit}")
            p.zet(f"bouw/r{r}/lampen{m}", regels)
    for f in KLAAR:
        for m in range(6):
            niv = range(1 if m == 0 else 0, 6)
            p.zet(f"tekst/f{f}_m{m}", [f"execute if score #lvl {TMP} matches 5 run return run data modify entity @s text set value {knop_tekst(f, m, 5, 0)}"]
                  + [f"execute if score #asc {TMP} matches {a} if score #lvl {TMP} matches {n} run return run data modify entity @s text set value {knop_tekst(f, m, n, a)}"
                     for a in range(len(ASC)) for n in niv[:-1]])
            prijzen(p, f, m, {(a, n): eco.prijs(ETAGES[f - 1]["machines"][m], n, a) for a in range(len(ASC)) for n in niv[:-1]})
            if m:
                tek = M.MACHINES[f][m]()
                mooi = [q for q in tek.langs if q.split()[0] in ("particle", "playsound")]
                r = [f"item replace entity @s contents with {voorwerp(f, m)}"] + [q for q in tek.langs if q not in mooi]
                if m == 5:
                    r += [f"execute store result score #k {TMP} run random value 1..100",
                          f"execute if score #k {TMP} matches ..{eco.ALG['regenboog_kans']} run function wt:item/regenboog"]
                p.zet(f"langs/f{f}_m{m}", r)
                p.zet(f"langs/f{f}_m{m}_mooi", mooi)          # deeltjes en geluid, alleen als er iemand bij is
                if tek.slag:                 # bewegend deel: omlaag vlak voor het product er is, daarna terug
                    rust, uitslag, heen, terug = tek.slag
                    for naam, waar, duur in (("neer", uitslag, heen), ("op", rust, terug)):
                        p.zet(f"langs/f{f}_m{m}_{naam}", "execute as @e[type=block_display,tag=wt.stoot,distance=..5,limit=1,sort=nearest] run data merge entity @s "
                              f"{{start_interpolation:0,interpolation_duration:{duur},transformation:{{translation:[{','.join(f'{w}f' for w in waar)}]}}}}")
        if f < NF:
            prijzen(p, f, 6, {(a, 0): eco.prijs_etage(f + 1, a) for a in range(len(ASC))})
            p.zet(f"tekst/f{f}_m6", [f"execute if score #asc {TMP} matches {a} run data modify entity @s text set value " + j([
                {"text": "Zweefsteen", "color": "light_purple", "bold": True},
                {"text": f"\nOpent etage {f + 1}: {ETAGES[f]['naam']}\n", "color": "aqua", "bold": False},
                {"text": f"Kopen: {eco.toon(eco.prijs_etage(f + 1, a))} {T['munten']}", "color": "gold", "bold": False}]) for a in range(len(ASC))])
    p.zet("item/verkocht", [
        "particle wax_on ~ ~.6 ~ .3 .2 .3 0 3 normal",
        "execute if entity @s[tag=wt.rb] run particle totem_of_undying ~ ~.6 ~ .2 .3 .2 .25 25 normal",
        "execute if entity @s[tag=wt.rb] run playsound entity.player.levelup block @a[distance=..14] ~ ~ ~ .4 1.6",
        "playsound entity.experience_orb.pickup block @a[distance=..9] ~ ~ ~ .06 1.3"])
    p.zet("item/regenboog", """
        tag @s add wt.rb
        data merge entity @s {item:{id:"minecraft:end_crystal",components:{"minecraft:custom_model_data":{strings:["wt_regenboog"]}}},Glowing:1b,glow_color_override:16738047,transformation:{translation:[0f,.1f,0f],scale:[.9f,.9f,.9f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}
        particle dust{color:[1.,.2,.2],scale:1.2} ~ ~.5 ~ .4 .4 .4 0 6 normal
        particle dust{color:[1.,1.,.2],scale:1.2} ~ ~.5 ~ .4 .4 .4 0 6 normal
        particle dust{color:[.2,1.,.4],scale:1.2} ~ ~.5 ~ .4 .4 .4 0 6 normal
        particle dust{color:[.3,.5,1.],scale:1.2} ~ ~.5 ~ .4 .4 .4 0 6 normal
        playsound block.amethyst_block.resonate block @a[distance=..14] ~ ~ ~ .8 1.4
    """)


def prijzen(p, f, m, lijst):
    """Zet #ph en #pl op de prijs die hoort bij #asc en #lvl."""
    p.zet(f"prijs/f{f}_m{m}", [f"execute if score #asc {TMP} matches {a} if score #lvl {TMP} matches {n} run scoreboard players set {wat} {TMP} {getal}"
                               for (a, n), pr in lijst.items() for wat, getal in (("#ph", pr // MLD), ("#pl", pr % MLD))])


def summon(ent, x, z, k, r):
    a, b, h, soort, nbt = ent
    dx, dz = draai_xz(b, -a, k)
    wx, wz = draai_xz(x + dx, z + dz, r)
    draai = 90 * ((k + r + (soort == "item_display")) % 4)      # platte voorwerpen met hun gezicht naar de speler
    return f"summon {soort} ~{num(wx)} ~{num(h)} ~{num(wz)} " + nbt.replace("%Y", str(draai))


def bouwdelen(p, t, kl):
    """De functies die een kale etage en het dak neerzetten."""
    r = plein.TORENS[t - 1][2]
    for f, e in enumerate(ETAGES, 1):
        tek = toren.etage(f, kl["blok"], kl["accent"], e["klaar"]).gedraaid(r)
        b = 10 if f == 1 else 12             # vanaf etage 2 moeten ook de oude dakrand en versiering weg
        p.zet(f"bouw/t{t}/etage{f}", lucht(-b, 0, -b, b, toren.HOOG - 1, b) + (kelder_schoon() if f == 1 else []) + tek.commandos(lucht_weg=True) + torenstijl.roep(t, r, f)
              + ([f"function wt:bouw/r{r}/kist", f"tag @e[tag=wt.nieuw] add wt.t{t}", "tag @e[tag=wt.nieuw] remove wt.nieuw"] if e["klaar"] else []))
    p.zet(f"bouw/t{t}/dak", lucht(-12, 0, -12, 12, toren.DAK_HOOG + 3, 12) + toren.dak(kl["blok"], kl["accent"]).gedraaid(r).commandos() + torenstijl.roep(t, r, "dak"))


def lopende_band(p, t, r, altijd_mooi=False):
    """Elke vier tikken, uitgevoerd als en bij elk product. Alle banden lopen altijd door, dus dit moet zuinig:
    een product schuift om de beurt een heel blok op, in acht tikken. Dat ziet er hetzelfde uit als elke vier tikken een half
    blok, maar scheelt de helft van de berichten naar de spelers, en die kosten de meeste tijd.
    Verder kijkt het alleen naar wat er op zijn eigen rechte stuk gebeurt."""
    L = lambda f, m: f"#t{t}.f{f}.m{m}"
    kijkt = lambda f: "" if altijd_mooi else f"if score #t{t}.f{f} wt.zicht matches 1 "
    yaw = (180 + 90 * r) % 360
    grens = [0, *M.HOEKEN, M.EINDE]
    stuk = lambda q: next(i for i in (1, 2, 3) if q <= grens[i])
    assert all(q % 2 == 0 for q in (*M.HOEKEN, M.EINDE, *M.STAPPEN))        # hoeken en machines liggen op hele blokken
    delen = {i: [f"execute if score #k {TMP} matches 1 run tp @s ^ ^ ^1"] for i in (1, 2, 3)}
    for i, hoek in enumerate(M.HOEKEN, 1):
        delen[i].append(f"execute if score @s wt.p matches {hoek} run rotate @s {(yaw + 90 * i) % 360} 0")
    for m in range(1, 6):
        rs = []
        rs.append(f"execute if score @s wt.p matches {M.STAPPEN[m]} at @s run function wt:t{t}/langs{m}")
        p.zet(f"t{t}/langs{m}", [f"execute if score @s wt.f matches {f} {extra}if score {L(f, m)} wt.lvl matches 1.. run function wt:langs/f{f}_m{m}{naam}"
                                 for f in KLAAR for naam, extra in (("", ""), ("_mooi", kijkt(f)))])
        slaat = [f for f in KLAAR if M.MACHINES[f][m]().slag]
        for stap, naam in ((-1, "neer"), (1, "op")) if slaat else ():
            rs.append(f"execute if score @s wt.p matches {M.STAPPEN[m] + stap} run function wt:t{t}/slag{m}_{naam}")
            p.zet(f"t{t}/slag{m}_{naam}", [f"execute if score @s wt.f matches {f} {kijkt(f)}if score {L(f, m)} wt.lvl matches 1.. run function wt:langs/f{f}_m{m}_{naam}" for f in slaat])
        assert stuk(M.STAPPEN[m] - 1) == stuk(M.STAPPEN[m] + 1)
        p.zet(f"t{t}/bij{m}", rs)
        delen[stuk(M.STAPPEN[m])].append(f"execute if score @s wt.p matches {M.STAPPEN[m] - 1}..{M.STAPPEN[m] + 1} run function wt:t{t}/bij{m}")
    for i, regels in delen.items():
        p.zet(f"t{t}/band{i}", regels)
    p.zet(f"t{t}/band", ["scoreboard players add @s wt.p 1", f"{O} #k {TMP} = @s wt.p", f"{O} #k {TMP} %= #2 wt.sys", *[f"execute if score @s wt.p matches ..{grens[i]} run return run function wt:t{t}/band{i}" for i in (1, 2)],
                         f"execute if score @s wt.p matches ..{M.EINDE - 1} run return run function wt:t{t}/band3", f"function wt:t{t}/verkocht"])


def per_toren(p, t):
    tx, tz, r = plein.TORENS[t - 1]
    kl = S["torens"][t - 1]
    hier = lambda f: f"execute positioned {plek(t, 0, vloer_y(f), 0)} run function"
    L = lambda f, m: f"#t{t}.f{f}.m{m}"
    F = lambda f: f"#t{t}.f{f}"
    voorkant = 90 * r                        # kijkrichting naar het plein

    # ── bouwen ──
    bouwdelen(p, t, kl)
    bord = plek(t, 0, plein.GROND + 2.6, 13)
    kx, kz = 0, 13
    regels = [f"kill @e[tag=wt.t{t}]", f"setblock {blok(t, kx, plein.GROND + 1, kz)} air"]
    regels += [f"execute if score #t{t} wt.etages matches {f}.. {hier(f)[len('execute '):]} wt:bouw/t{t}/etage{f}" if f > 1 else f"{hier(f)} wt:bouw/t{t}/etage{f}"
               for f in range(1, NF + 1)]
    regels += [f"execute if score #t{t} wt.etages matches {f} positioned {plek(t, 0, vloer_y(f + 1), 0)} run function wt:bouw/t{t}/dak"
               for f in range(1, NF + 1)]
    regels += [f"execute unless score #t{t} wt.bezet matches 1 run return run function wt:t{t}/vrij_bord",
               f"function wt:toren/naambord with storage wt:sys torens.t{t}"]
    for f in range(1, NF + 1):
        if f in KLAAR:
            regels.append(f"execute if score #t{t} wt.etages matches {f}.. run function wt:t{t}/f{f}/herstel")
        elif f > 1:
            regels.append(f"execute if score #t{t} wt.etages matches {f}.. run function wt:t{t}/f{f}/leeg")
    p.zet(f"t{t}/herbouw", [f"function wt:t{t}/versier"] + regels)   # eerst: bij een vrije toren stopt herbouw halverwege
    p.zet(f"t{t}/vrij_bord", [
        f"setblock {blok(t, kx, plein.GROND + 1, kz)} light_weighted_pressure_plate",
        # wie hier toevallig al staat kiest hem niet vanzelf: eerst van de knop af stappen
        f"execute as @a[{punt(t, kx, kz, plein.GROND + 1)}] run scoreboard players set @s wt.op 1",
        tekstblok([f"wt.t{t}"], j([{"text": T["vrije_toren"], "color": kl["tekstkleur"], "bold": True},
                                   {"text": "\n" + T["kies_toren"], "color": "white", "bold": False}]), bord, DONKER, zicht=.8)])
    boven = lucht(tx - 12, vloer_y(2), tz - 12, tx + 12, vloer_y(NF + 1) + toren.DAK_HOOG + 3, tz + 12, rel=False)
    p.zet(f"t{t}/leegmaken", boven + [f"kill @e[type=item_display,tag=wt.p{t}]", f"scoreboard players set #t{t} wt.etages 1"]
          + [f"scoreboard players set {L(f, m)} {o} {1 if (m == 0 and o == 'wt.lvl') else 0}"
             for f in range(1, NF + 1) for m in range(7) for o in ("wt.lvl", "wt.knop")]
          + [f"scoreboard players set {F(f)} wt.timer 20" for f in KLAAR])

    # ── knoppen ──
    zones = []
    for f in range(1, NF + 1):
        zones.append(f"execute if entity @s[{doos(t, 10, vloer_y(f) + 1, 2)}] run return run function wt:t{t}/f{f}/stap")
    p.zet(f"t{t}/stap", zones + [f"execute if entity @s[{doos(t, 14, plein.GROND + 1, 2)}] run function wt:toren/kies {{t:{t}}}"])
    for f in range(1, NF + 1):
        y = vloer_y(f)
        rs = []
        if f in KLAAR:
            for m in range(6):
                rs.append(f"execute if entity @s[{punt(t, *knop_xz(m), y + 1)}] run return run function wt:toren/koop {{t:{t},f:{f},m:{m}}}")
            if f < NF:
                rs.append(f"execute if score {L(f, 6)} wt.lvl matches 1.. if entity @s[{punt(t, *OP, y + 1)}] run return run function wt:t{t}/f{f}/omhoog")
                rs.append(f"execute if entity @s[{punt(t, *OP, y + 1)}] run return run function wt:toren/koop {{t:{t},f:{f},m:6}}")
            else:
                rs.append(f"execute if entity @s[{punt(t, *OP, y + 1)}] run return run function wt:ascensie/knop {{t:{t}}}")
        if f > 1:
            rs.append(f"execute if entity @s[{punt(t, *NEER, y + 1)}] run function wt:t{t}/f{f}/omlaag")
            p.zet(f"t{t}/f{f}/omlaag", zweef(t, *OP, vloer_y(f - 1) + 1, r, .8))
        if f < NF:
            p.zet(f"t{t}/f{f}/omhoog", zweef(t, *NEER, vloer_y(f + 1) + 1, r, 1.3))
        p.zet(f"t{t}/f{f}/stap", rs)
        if f > 1:
            nx, nz = NEER
            p.zet(f"t{t}/f{f}/neer", [
                f"setblock {blok(t, nx, y, nz)} amethyst_block", f"setblock {blok(t, nx, y + 1, nz)} warped_pressure_plate",
                f"execute unless entity @e[type=text_display,tag=wt.k.{t}.{f}.7] run "
                + tekstblok([f"wt.t{t}", f"wt.k.{t}.{f}.7"], j([{"text": T["omlaag"], "color": "light_purple", "bold": True},
                            {"text": "\n" + ETAGES[f - 2]["naam"], "color": "white", "bold": False}]), plek(t, nx, y + TEKST_HOOG, nz), PAARS, schaal=.8)])
            if f not in KLAAR:
                p.zet(f"t{t}/f{f}/leeg", [f"function wt:t{t}/f{f}/neer", f"kill @e[type=text_display,tag=wt.k.{t}.{f}.9]",
                      tekstblok([f"wt.t{t}", f"wt.k.{t}.{f}.9"], j([{"text": ETAGES[f - 1]["naam"], "color": "aqua", "bold": True},
                                {"text": "\n" + T["etage_leeg"], "color": "white", "bold": False}]), plek(t, 0, y + 3.2, -3), DONKER, schaal=1.3)])
    for f in KLAAR:
        per_etage(p, t, f, r, hier(f), L, F)

    # ── elke tik, uitgevoerd als de eigenaar ──
    rs = [f"execute unless score @s wt.gen = #t{t} wt.gen run return run function wt:speler/toren_kwijt",
          f"scoreboard players set #ih {TMP} 0", f"scoreboard players set #il {TMP} 0"]
    for f in KLAAR:
        c = f"execute if score #t{t} wt.etages matches {f}.. " if f > 1 else "execute "
        # de teller van een dichte etage staat stil, anders haalt hij na het kopen alle gemiste producten in
        rs += [c + f"run scoreboard players remove {F(f)} wt.timer 1" if f > 1 else f"scoreboard players remove {F(f)} wt.timer 1", c + f"if score {F(f)} wt.timer matches ..0 run function wt:t{t}/f{f}/maak"]
    rs += [f"execute if score #fase4 wt.sys matches {t % 4} as @e[type=item_display,tag=wt.p{t}] at @s run function wt:t{t}/band",
           f"execute if score #fase10 wt.sys matches {t} run function wt:t{t}/kijk",
           f"execute if score @s wt.dier matches 1.. unless score @s wt.intro matches 1.. unless score @s wt.baan matches 6.. at @s run function wt:t{t}/dier",
           f"execute if score #fase1200 wt.sys matches {t * 130} run function wt:dier/minuut",
           f"execute if score #fase40 wt.sys matches {4 * t + 1} at @s run function wt:dier/groei",
           f"execute if score #il {TMP} matches 1.. run function wt:speler/verdien",
           f"execute if score #ih {TMP} matches 1.. if score #il {TMP} matches 0 run function wt:speler/verdien",
           f"execute if score #fase5 wt.sys matches {t % 5} run function wt:t{t}/balk", versiering.tik_regel(t)]
    p.zet(f"t{t}/tik", rs)

    lopende_band(p, t, r)
    p.zet(f"t{t}/verkocht", [f"execute if score @s wt.f matches {f} run function wt:t{t}/f{f}/verkocht" for f in KLAAR] + ["kill @s"])
    for f in KLAAR:
        p.zet(f"t{t}/f{f}/verkocht", [f"execute if entity @s[tag=!wt.rb] run function wt:t{t}/f{f}/geld", f"execute if entity @s[tag=wt.rb] run function wt:t{t}/f{f}/geld_rb",
                                      f"execute if score {F(f)} wt.zicht matches 1 run function wt:item/verkocht"])

    # ── kijken welke etages zichtbaar zijn, kleuren en sfeer ──
    rs = []
    for f in KLAAR:
        c = f"execute if score #t{t} wt.etages matches {f}.. " if f > 1 else "execute "
        rs += [c + f"store success score {F(f)} wt.zicht if entity @a[{doos(t, 16, vloer_y(f) - 2, toren.HOOG)}]",
               c + f"if score {F(f)} wt.zicht matches 1 run function wt:t{t}/f{f}/sfeer"]
    rs += [f"{O} #asc {TMP} = #t{t} wt.asc", f"execute if score #asc {TMP} matches 1.. positioned {plek(t, 0, plein.GROND, 0)} if entity @a[distance=..90] "
           f"run function wt:t{t}/stijl_sfeer"]
    p.zet(f"t{t}/stijl_sfeer", [f"execute if score #t{t} wt.etages matches {f} positioned ~ {vloer_y(f + 1)} ~ run return run function wt:stijl/sfeer" for f in range(1, NF + 1)])
    p.zet(f"t{t}/kijk", rs + versiering.kijk_regel(t))
    rs = [f"execute if score @s wt.meld matches 1.. run return run scoreboard players remove @s wt.meld 1",
          f"{O} #h {TMP} = @s wt.mh", f"{O} #l {TMP} = @s wt.ml", "function wt:getal/toon",
          "data modify storage wt:f munten set from storage wt:f uit"]
    for f in reversed(KLAAR):
        c = f"execute if score #t{t} wt.etages matches {f}.. run return run " if f > 1 else ""
        rs.append(c + "title @s actionbar " + j([
            {"text": "✦ ", "color": "gold"}, {"storage": "wt:f", "nbt": "munten", "interpret": True, "color": "yellow"}, {"text": f" {T['munten']}", "color": "gold"},
            {"text": "     ◆ ", "color": "light_purple"}, {"storage": "wt:sys", "nbt": f"waarde.t{t}f{f}", "interpret": True, "color": "white"},
            {"text": f" per {ETAGES[f - 1]['enkel']}", "color": "light_purple"}, {"storage": "wt:sys", "nbt": "dubbel", "interpret": True, "color": "gold"}]))
    p.zet(f"t{t}/balk", rs)


def kelder_schoon():
    """Oude versiering aan de buitenkant van de kelder weghalen, alleen boven de grond."""
    return [f"fill ~{a} ~5 ~{b} ~{c} ~8 ~{d} air" for a, b, c, d in ((-12, -12, 12, -11), (-12, 11, 12, 12), (-12, -10, -11, 10), (11, -10, 12, 10))]


def punt(t, x, z, y):
    """Selector voor een knop: de voeten van de speler binnen het blok."""
    wx, wy, wz = blok(t, x, y, z).split()
    return f"x={num(int(wx) + .5)},y={wy},z={num(int(wz) + .5)},distance=..1"


def zweef(t, x, z, y, r, toon):
    p = plek(t, x, y, z)
    return ["playsound block.portal.travel player @s ~ ~ ~ .08 2", "particle portal ~ ~1 ~ .3 .8 .3 .5 40 normal",
            f"tp @s {p} {(180 + 90 * r) % 360} 0", f"execute positioned {p} run particle end_rod ~ ~1 ~ .3 .8 .3 .05 20 normal",
            f"playsound block.amethyst_block.chime player @s {p} 1 {toon}"]


def nieuw_product(t, f, r):
    """Maak van een lege item_display een product vooraan op de band."""
    return [
        f'data merge entity @s {{Tags:["wt.p{t}"],billboard:"center",teleport_duration:8,view_range:.5f,'
        'brightness:{sky:15,block:15},transformation:{translation:[0f,.1f,0f],scale:[.9f,.9f,.9f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}',
        f"item replace entity @s contents with {voorwerp(f, 0)}",
        f"rotate @s {(180 + 90 * r) % 360} 0", "scoreboard players set @s wt.p 0", f"scoreboard players set @s wt.f {f}",
        "execute at @s run particle witch ~ ~ ~ .15 .15 .15 0 4 normal"]


def machine_sfeer(t, f, y, L):
    """Draaiende delen en deeltjes van de machines op etage f."""
    ents = [x for maak in M.MACHINES[f] for x in maak().ents]
    rs = [f"execute as @e[tag=wt.{soort},tag=wt.e{t}f{f}] at @s run rotate @s ~{graden} ~"
          for soort, graden in (("draai", 20), ("snel", 50)) if any(f'"wt.{soort}"' in x[4] for x in ents)]
    for m in range(6):
        mx, mz, _ = machine_plek(m)
        for regel in M.MACHINES[f][m]().sfeer:
            rs.append(f"execute if score {L(f, m)} wt.lvl matches 1.. positioned {plek(t, mx, y + 2, mz)} run {regel}")
    return rs


def per_etage(p, t, f, r, hier, L, F):
    e = ETAGES[f - 1]
    y = vloer_y(f)
    pre = f"t{t}/f{f}/"
    volgende = ETAGES[f] if f < NF else None
    # waarde en tempo opnieuw uitrekenen
    p.zet(pre + "reken", [f"{O} #asc {TMP} = #t{t} wt.asc"] + [f"{O} #l{m} {TMP} = {L(f, m)} wt.lvl" for m in range(1, 6)] + [f"function wt:reken/f{f}",
          f"{O} {F(f)} wt.vh = #wh {TMP}", f"{O} {F(f)} wt.vl = #wl {TMP}", f"{O} {F(f)} wt.rh = #vh {TMP}", f"{O} {F(f)} wt.rl = #vl {TMP}"]
          + [f"execute if score {L(f, 0)} wt.lvl matches {n} run scoreboard players set {F(f)} wt.per {tk}" for n, tk in enumerate(e["bron_ticks"], 1)]
          + [f"{O} #h {TMP} = #wh {TMP}", f"{O} #l {TMP} = #wl {TMP}", "function wt:getal/toon",
             f"data modify storage wt:sys waarde.t{t}f{f} set from storage wt:f uit"])
    # product maken: altijd echt op de band, ook als er niemand kijkt, zodat de fabriek nooit opnieuw hoeft te beginnen
    p.zet(pre + "maak", [f"{O} {F(f)} wt.timer += {F(f)} wt.per", f"execute positioned {plek(t, -7, y + 2.3, 7)} summon item_display run function wt:{pre}nieuw"])
    p.zet(pre + "nieuw", nieuw_product(t, f, r))
    for naam, h, l in (("geld", "wt.vh", "wt.vl"), ("geld_rb", "wt.rh", "wt.rl")):
        p.zet(pre + naam, [f"{O} #ih {TMP} += {F(f)} {h}", f"{O} #il {TMP} += {F(f)} {l}", f"execute if score #il {TMP} matches 1000000000.. run function wt:getal/over"])
    # knoppen bijwerken
    for m in range(6):
        x, z = knop_xz(m)
        rs = [f"{O} #lvl {TMP} = {L(f, m)} wt.lvl", f"{O} #asc {TMP} = #t{t} wt.asc", f"scoreboard players set {L(f, m)} wt.knop 1",
              f"execute if score #lvl {TMP} matches 5.. run scoreboard players set {L(f, m)} wt.knop 2"]
        rs += [f"function wt:prijs/f{f}_m{m}"] + [f"{O} {L(f, m)} wt.{o} = #{o} {TMP}" for o in ("ph", "pl")]
        rs += knop_neer(t, f, m, x, z, y, "light_weighted_pressure_plate", "polished_blackstone", DONKER)
        rs += [f"execute as @e[type=text_display,tag=wt.k.{t}.{f}.{m},limit=1] run function wt:tekst/f{f}_m{m}",
               f"scoreboard players set {L(f, m)} wt.groen 0",
               f"execute as @e[type=text_display,tag=wt.k.{t}.{f}.{m},limit=1] run data modify entity @s background set value {DONKER}"]
        p.zet(pre + f"knop{m}", rs)
        p.zet(pre + f"bouw{m}", [f"{hier} wt:bouw/r{r}/f{f}_m{m}", f"tag @e[tag=wt.nieuw] add wt.e{t}f{f}", f"tag @e[tag=wt.nieuw] add wt.t{t}", "tag @e[tag=wt.nieuw] remove wt.nieuw"])
        # na een aankoop: #lvl is het nieuwe niveau
        rs = [f"{O} #lvl {TMP} = {L(f, m)} wt.lvl"]
        if m:
            rs += [f"execute if score #lvl {TMP} matches 1 run function wt:{pre}bouw{m}",
                   f"execute if score #lvl {TMP} matches 1 run function wt:{pre}knop{m + 1}"]
        rs += [f"{O} #lvl {TMP} = {L(f, m)} wt.lvl", f"{hier} wt:bouw/r{r}/lampen{m}", f"function wt:{pre}knop{m}", f"function wt:{pre}reken",
               f"execute positioned {plek(t, *machine_plek(m)[:1], y + 3, machine_plek(m)[1])} run function wt:toren/feest"]
        if not volgende:                     # bovenste etage: elke aankoop brengt de Ascensie dichterbij
            rs.append(f"execute if score {L(f, 5)} wt.lvl matches 1.. run function wt:{pre}knop6")
        p.zet(pre + f"gekocht{m}", rs)
    x, z = OP
    if volgende:
        rs = [f"{O} #lvl {TMP} = {L(f, 6)} wt.lvl", f"{O} #asc {TMP} = #t{t} wt.asc", f"scoreboard players set {L(f, 6)} wt.knop 1", f"function wt:prijs/f{f}_m6",
              f"{O} {L(f, 6)} wt.ph = #ph {TMP}", f"{O} {L(f, 6)} wt.pl = #pl {TMP}", f"scoreboard players set {L(f, 6)} wt.groen 0"]
        rs += knop_neer(t, f, 6, x, z, y, "warped_pressure_plate", "amethyst_block", DONKER)
        open_ = j([{"text": T["omhoog"], "color": "light_purple", "bold": True}, {"text": f"\n{volgende['naam']}", "color": "white", "bold": False}])
        als = f"execute if score #lvl {TMP} matches %s as @e[type=text_display,tag=wt.k.{t}.{f}.6,limit=1] run data modify entity @s "
        rs += [als.replace("data modify entity @s ", "") % "0" + f"function wt:tekst/f{f}_m6", als % "0" + f"background set value {DONKER}",
               als % "1.." + f"text set value {open_}", als % "1.." + f"background set value {PAARS}",
               f"execute if score #lvl {TMP} matches 1.. run scoreboard players set {L(f, 6)} wt.knop 2"]
        p.zet(pre + "knop6", rs)
        rs = [f"scoreboard players set #t{t} wt.etages {f + 1}", f"execute positioned {plek(t, 0, vloer_y(f + 1), 0)} run function wt:bouw/t{t}/etage{f + 1}",
              f"execute positioned {plek(t, 0, vloer_y(f + 2), 0)} run function wt:bouw/t{t}/dak", f"function wt:{pre}knop6", f"function wt:t{t}/versier",
              f"function wt:t{t}/f{f + 1}/" + ("herstel" if f + 1 in KLAAR else "leeg"),
              f"execute positioned {plek(t, x, y + 2, z)} run function wt:toren/feest",
              "tellraw @a " + j([{"selector": "@s"}, {"text": " heeft een nieuwe etage: ", "color": "gray"}, {"text": volgende["naam"], "color": "aqua"}]),
              f"execute positioned {plek(t, 0, vloer_y(f + 2) + 8, 0)} run particle end_rod ~ ~ ~ 6 6 6 .1 200 force",
              "playsound ui.toast.challenge_complete player @s ~ ~ ~ .7 1"]
        p.zet(pre + "gekocht6", rs)
    else:
        ascensie.per_toren(p, t, f, r, L)
    # alles van deze etage terugzetten vanuit de opgeslagen niveaus
    rs = [f"function wt:{pre}neer"] if f > 1 else []
    rs += [tekstblok([f"wt.t{t}"], j([{"text": T["verkoopkist"], "color": "gold", "bold": True}]), plek(t, 5, y + 4.1, 7), DONKER),
           f"scoreboard players add {F(f)} wt.timer 0",
           f"execute unless score {L(f, 0)} wt.lvl matches 1.. run scoreboard players set {L(f, 0)} wt.lvl 1", f"function wt:{pre}knop1"]
    for m in range(6):
        c = f"execute if score {L(f, m)} wt.lvl matches 1.. run "
        rs += [c + f"function wt:{pre}bouw{m}", f"{O} #lvl {TMP} = {L(f, m)} wt.lvl", c + f"{hier[:0]}function wt:{pre}lampen{m}", c + f"function wt:{pre}knop{m}"]
        p.zet(pre + f"lampen{m}", f"{hier} wt:bouw/r{r}/lampen{m}")
        if m:
            rs.append(c + f"function wt:{pre}knop{m + 1}")
    p.zet(pre + "herstel", rs + [f"function wt:{pre}reken"])
    # sfeer, draaiende delen en knopkleuren, alleen als er iemand in de buurt is
    rs = machine_sfeer(t, f, y, L)
    for m in range(7):
        kn = f"if score {L(f, m)} wt.knop matches 1"
        rs += [f"scoreboard players set #k {TMP} 0",
               f"execute {kn} if score @s wt.mh > {L(f, m)} wt.ph run scoreboard players set #k {TMP} 1",
               f"execute {kn} if score @s wt.mh = {L(f, m)} wt.ph if score @s wt.ml >= {L(f, m)} wt.pl run scoreboard players set #k {TMP} 1",
               f"execute {kn} unless score #k {TMP} = {L(f, m)} wt.groen run function wt:{pre}kleur{m}"]
        als = f"as @e[type=text_display,tag=wt.k.{t}.{f}.{m},limit=1] run data modify entity @s background set value"
        p.zet(pre + f"kleur{m}", [f"{O} {L(f, m)} wt.groen = #k {TMP}",
              f"execute if score #k {TMP} matches 1 {als} {GROEN}", f"execute if score #k {TMP} matches 0 {als} {DONKER}"])
    p.zet(pre + "sfeer", rs)


def knop_neer(t, f, m, x, z, y, plaat, onder, achter):
    return [f"setblock {blok(t, x, y, z)} {onder}", f"setblock {blok(t, x, y + 1, z)} {plaat}",
            f"execute unless entity @e[type=text_display,tag=wt.k.{t}.{f}.{m}] run "
            + tekstblok([f"wt.t{t}", f"wt.k.{t}.{f}.{m}"], '""', plek(t, x, y + TEKST_HOOG, z), achter, schaal=.8)]
