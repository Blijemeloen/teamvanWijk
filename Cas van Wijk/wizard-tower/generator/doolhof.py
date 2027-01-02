"""Het Levende Doolhof als spel: wie het eerst bij de gouden beker in het midden is, wint. Kan alleen of tegen elkaar.

#dool: 0 = dicht, 1 = er kan nog iemand bij, 2 = zoeken maar, 3 = er is een winnaar. Om de zoveel tellen schuiven de heggen:
#dl_s telt af, #dl_z is de volgende wissel (0 t/m 6 heen, 7 t/m 13 terug) en #dl_m de tik van de beweging.
Met een klik van de toverstok snoei je een heg weg, tot de heggen weer schuiven.
"""
import doolhofontwerp as D
import wijzer
from ascensie import O, vuurwerk
from eco import S
from pak import TMP, j, num
from straalvormen import FEL, GEEN
from duel import knop

I = S["doolhof"]
BAAN, NR_MEE = 9, 22
MEE = f"@a[scores={{wt.baan={BAAN}}}]"
PX, PZ, V = *D.PLEK, D.Y + 1                 # V = hoogte waarop je loopt
BX, BZ = PX + .5, PZ + .5
BEKER_Y = V + 1.35
BEKER = f"{num(BX)} {num(BEKER_Y)} {num(BZ)}"
ER = "execute in wt:leegte "
LADEN = f"{PX + D.LAADT[0]} {PZ + D.LAADT[1]} {PX + D.LAADT[2]} {PZ + D.LAADT[3]}"
AANTAL = len(D.STAPPEN)                      # wissels heen; daarna dezelfde weer terug
OP, NEER = (0, 3, 6, 9), (12, 15, 18, 21)    # tikken waarop een laag zakt of opkomt
sec = {"score": {"name": "#b", "objective": TMP}, "color": "yellow"}


def allen(regel):
    return f"execute as {MEE} at @s run {regel}"


def maak(p):
    p.zet("dool/laad", ["bossbar add wt:dool " + j({"text": I["naam"]}), "bossbar set wt:dool style notched_12", "bossbar set wt:dool color green", f"bossbar set wt:dool max {I['schuif_seconden'] * 20}", "bossbar set wt:dool players", "scoreboard players add #dool wt.sys 0"])
    heggen(p)
    beker(p)
    meedoen(p)
    verloop(p)
    speler(p)
    einde(p)


def heggen(p):
    plek = lambda q: (PX + q[0], PZ + q[1], q[2] - 1, q[3] - 1)
    for i, (op, dicht) in enumerate(D.STAPPEN):
        for naam, banen in (("a", op), ("b", dicht)):
            segs = [(plek(D.heg(r)), D.heg(r)[4]) for b in banen for r in b]
            for h in range(D.HOOG):
                p.zet(f"dool/{naam}{i}_op{h}", [f"fill {x} {V + h} {z} {x + dx} {V + h} {z + dz} air" for (x, z, dx, dz), _ in segs] + [f"particle block{{block_state:\"minecraft:azalea_leaves\"}} {x + dx / 2 + .5} {V + h} {z + dz / 2 + .5} {dx / 3 + .1:.1f} .1 {dz / 3 + .1:.1f} 0 5 normal" for (x, z, dx, dz), _ in segs])
                p.zet(f"dool/{naam}{i}_dicht{h}", [f"fill {x} {V + h} {z} {x + dx} {V + h} {z + dz} {D.blad(h, x - PX, z - PZ)}" for (x, z, dx, dz), _ in segs] + [f"particle block{{block_state:\"minecraft:azalea_leaves\"}} {x + dx / 2 + .5} {V + h + 1} {z + dz / 2 + .5} {dx / 3 + .1:.1f} .1 {dz / 3 + .1:.1f} 0 5 normal" for (x, z, dx, dz), _ in segs])
            p.zet(f"dool/{naam}{i}_let", [f"particle happy_villager {x + dx / 2 + .5} {V + .3} {z + dz / 2 + .5} {dx / 2.6 + .1:.2f} .15 {dz / 2.6 + .1:.2f} 0 5 normal" for (x, z, dx, dz), _ in segs])
            # wie in de weg staat, wordt zacht naar het vak ernaast geduwd
            p.zet(f"dool/{naam}{i}_duw", [f"execute as @a[scores={{wt.baan={BAAN}}},x={x},y={V},z={z},dx={dx},dy=4,dz={dz}] run tp @s {num(BX + vx)} {V} {num(BZ + vz)}" for (x, z, dx, dz), (vx, vz) in segs])
    for s, open_ in enumerate(D.STAND):      # een hele stand in een keer, ook om gesnoeide gaten weer dicht te maken
        r = []
        for b in D.BANEN:
            for q in b:
                x, z, dx, dz = plek(D.heg(q))
                r += [f"fill {x} {V} {z} {x + dx} {V + D.HOOG - 1} {z + dz} air"] if b in open_ else [f"fill {x} {V + h} {z} {x + dx} {V + h} {z + dz} {D.blad(h, x - PX, z - PZ)}" for h in range(D.HOOG)]
        p.zet(f"dool/stand{s}", r)
    W = 2 * AANTAL
    kies = lambda wat, soort: [f"execute if score #dl_z wt.sys matches {k} run function wt:dool/{wat if k < AANTAL else {'a': 'b', 'b': 'a'}[wat]}{k if k < AANTAL else W - 1 - k}_{soort}" for k in range(W)]
    p.zet("dool/let_op", kies("b", "let") + [allen("playsound block.azalea_leaves.step player @s ~ ~ ~ 1.5 .6"), allen("playsound block.roots.break player @s ~ ~ ~ 1 .6")])
    for h in range(D.HOOG):
        p.zet(f"dool/op{h}", kies("a", f"op{h}"))
        p.zet(f"dool/dicht{h}", kies("b", f"dicht{h}"))
    p.zet("dool/duw", kies("b", "duw"))
    p.zet("dool/herstel", [f"execute if score #dl_z wt.sys matches {k} run function wt:dool/stand{k if k < AANTAL else W - k}" for k in range(W)])              # #dl_z staat dan al op de volgende wissel
    p.zet("dool/beweeg", ["scoreboard players add #dl_m wt.sys 1", *[f"execute if score #dl_m wt.sys matches {t + 1} run function wt:dool/op{D.HOOG - 1 - n}" for n, t in enumerate(OP)],
                          *[r for n, t in enumerate(NEER) for r in (f"execute if score #dl_m wt.sys matches {t + 1} run function wt:dool/duw", f"execute if score #dl_m wt.sys matches {t + 1} run function wt:dool/dicht{n}")],
                          *[f"execute if score #dl_m wt.sys matches {t + 1} " + allen("playsound block.azalea_leaves.place player @s ~ ~ ~ 1.2 .7")[8:] for t in (*OP, *NEER)],
                          f"execute if score #dl_m wt.sys matches {NEER[-1] + 4}.. run function wt:dool/bewogen"])
    p.zet("dool/bewogen", ["function wt:dool/duw", "scoreboard players add #dl_z wt.sys 1", f"execute if score #dl_z wt.sys matches {W}.. run scoreboard players set #dl_z wt.sys 0", "function wt:dool/herstel", "scoreboard players set #dl_m wt.sys -1", f"scoreboard players set #dl_s wt.sys {I['schuif_seconden'] * 20}"])


def beker(p):
    f = lambda v: "[" + ",".join(num(round(q, 3)) + "f" for q in v) + "]"
    def deel(blok, x, y, z, b, h, d):        # de beker is anderhalf keer zo groot getekend, met de voet op dezelfde plek
        x, y, z, b, h, d = x * 1.5, y * 1.5 + .3, z * 1.5, b * 1.5, h * 1.5, d * 1.5
        return f'{{id:"minecraft:block_display",Tags:["wt.dool"],{FEL},view_range:3f,block_state:{{id:"minecraft:{blok}"}},transformation:{{translation:{f((x - b / 2, y, z - d / 2))},scale:{f((b, h, d))},left_rotation:{GEEN},right_rotation:{GEEN}}}}}'
    g = "gold_block"
    delen = [deel(g, 0, -.6, 0, .62, .1, .62), deel(g, 0, -.5, 0, .4, .08, .4), deel(g, 0, -.42, 0, .14, .32, .14), deel("raw_gold_block", 0, -.28, 0, .24, .1, .24), deel(g, 0, -.1, 0, .42, .1, .42), deel(g, 0, 0, 0, .62, .5, .62), deel("raw_gold_block", 0, .5, 0, .72, .09, .72), deel("purple_stained_glass", 0, .5, 0, .56, .11, .56)]
    delen += [deel(g, s * .42, .34, 0, .24, .07, .12) for s in (-1, 1)] + [deel(g, s * .5, .06, 0, .07, .35, .12) for s in (-1, 1)] + [deel(g, s * .38, .04, 0, .2, .07, .12) for s in (-1, 1)] + [deel("redstone_block", 0, .18, s * .31, .16, .16, .05) for s in (-1, 1)] + [deel("diamond_block", s * .31, .2, 0, .05, .12, .12) for s in (-1, 1)]
    # de straal begint boven de beker, anders zie je hem bijna niet
    STRAAL_OP = BEKER_Y + 1.5 - (V + 1 - 70 / 16)
    straal = lambda blok, b: f'summon block_display {num(BX)} {V + 1 - 70 / 16} {num(BZ)} {{Tags:["wt.dool"],{FEL},view_range:6f,block_state:{{id:"minecraft:{blok}"}},transformation:{{translation:{f((-b / 2, STRAAL_OP, -b / 2))},scale:{f((b, 70, b))},left_rotation:{GEEN},right_rotation:{GEEN}}}}}'
    p.zet("dool/beker", ["kill @e[tag=wt.dool]", f'summon item_display {BEKER} {{Tags:["wt.dool","wt.dbeker"],teleport_duration:2,Passengers:[{",".join(delen)}]}}', straal("ochre_froglight", .34)])
    p.zet("dool/beker_tik", ["execute on passengers run rotate @s ~6 0", "execute if score #fase4 wt.sys matches 1 run particle wax_on ~ ~.2 ~ .5 .5 .5 0 2 force"])


def meedoen(p):
    p.zet("dool/mee", ["execute if score @s wt.intro matches 1.. run return 0", "execute unless score #spel_klaar wt.sys matches 1 run return run title @s actionbar " + j({"text": S["spellen"]["nog_niet"], "color": "yellow"}), f"execute if score @s wt.baan matches {BAAN} run return 0", "execute if score @s wt.baan matches 1.. run function wt:baan/weg", "function wt:spreuk/stop", "function wt:dier/weg", "execute unless score #dool wt.sys matches 1.. run function wt:dool/open",
                       f"scoreboard players set @s wt.baan {BAAN}", *[f"scoreboard players set @s wt.{q} 0" for q in ("punt", "hmeld", "klok")], f"scoreboard players set @s wt.schw {I['snoeien']}", "scoreboard players add @s wt.dool 0", "scoreboard players add #dl_n wt.sys 1", f"{O} @s wt.did = #dl_n wt.sys", f"{O} @s wt.did %= #4 wt.sys",
                       "function wt:dool/plek", "tellraw @s " + j({"text": I["uitleg"], "color": "aqua"}), "execute at @s run playsound block.azalea_leaves.place player @s ~ ~ ~ 1 .7"])
    p.zet("dool/open", ["scoreboard players set #dool wt.sys 1", f"scoreboard players set #dl_t wt.sys {I['wacht_seconden'] * 20}", f"scoreboard players set #dl_s wt.sys {I['schuif_seconden'] * 20}", "scoreboard players set #dl_m wt.sys -1", "execute store result score #dl_n wt.sys run random value 0..3", f"execute store result score #dl_z wt.sys run random value 0..{2 * AANTAL - 1}",
                        ER + f"run forceload add {LADEN}", "schedule function wt:dool/maak_straks 5t", "tag @s add wt.eerst", "execute as @a[tag=!wt.eerst,scores={wt.gezien=1..}] unless score @s wt.intro matches 1.. run tellraw @s " + j([{"selector": "@a[tag=wt.eerst]"}, {"text": I["begonnen"], "color": "gray"}, knop(I["doe_mee"], NR_MEE, "green", I["knop_uitleg"])]), "tag @s remove wt.eerst"])
    hoek = f"positioned {BEKER}"
    p.zet("dool/maak_straks", ["execute unless score #dool wt.sys matches 1.. run return 0", *[ER + f"unless loaded {PX + a} {V} {PZ + c} run return run schedule function wt:dool/maak_straks 5t" for a in (-22, 0, 22) for c in (-22, 0, 22)], ER + "run function wt:dool/herstel", ER + "run function wt:dool/beker"])
    yaw = (-45, 45, 135, -135)
    p.zet("dool/plek", [f"execute if score @s wt.did matches {k} in wt:leegte run tp @s {num(BX + D.vak(v)[0])} {V} {num(BZ + D.vak(v)[1])} {yaw[k]} 0" for k, v in enumerate(D.HOEKEN)])
    p.zet("dool/uit", ["scoreboard players set @s wt.did 0", "scoreboard players set @s wt.schw 0", "execute in minecraft:overworld run tp @s 0.5 64 19.5 180 0", "title @s clear"])


def verloop(p):
    p.zet("dool/tik", ["scoreboard players remove #dl_t wt.sys 1", f"execute store result score #n {TMP} if entity {MEE}", f"execute if score #n {TMP} matches 0 run return run function wt:dool/sluit", ER + "as @e[type=item_display,tag=wt.dbeker] at @s run function wt:dool/beker_tik", "execute if score #fase5 wt.sys matches 2 run function wt:dool/balk"]
          + [f"execute if score #dool wt.sys matches {k} run return run function wt:dool/fase{k}" for k in (1, 2, 3)])
    tel = [r for t, c in ((60, "3"), (40, "2"), (20, "1")) for r in (f"execute if score #dl_t wt.sys matches {t} run title {MEE} times 0 18 4", f"execute if score #dl_t wt.sys matches {t} run title {MEE} title " + j({"text": c, "color": "yellow"}), f"execute if score #dl_t wt.sys matches {t} " + allen("playsound block.note_block.pling player @s ~ ~ ~ 1 .9")[8:])]
    p.zet("dool/fase1", [*tel, "execute if score #dl_t wt.sys matches ..0 run function wt:dool/begin"])
    p.zet("dool/begin", ["scoreboard players set #dool wt.sys 2", f"scoreboard players set #dl_t wt.sys {I['duur_seconden'] * 20}", f"scoreboard players set {MEE} wt.klok 0", f"title {MEE} times 0 20 8", f"title {MEE} title " + j({"text": I["start"], "color": "gold"}), allen("playsound block.bell.use player @s ~ ~ ~ .7 1.4")])
    p.zet("dool/fase2", [f"execute if score #dl_t wt.sys matches ..0 run return run function wt:dool/tijd_op", "scoreboard players remove #dl_s wt.sys 1", "execute if score #dl_m wt.sys matches 0.. " + ER[8:] + "run function wt:dool/beweeg", *[f"execute if score #dl_s wt.sys matches {t} " + ER[8:] + "run function wt:dool/let_op" for t in (50, 30, 12)],
                         "execute if score #dl_s wt.sys matches 0 run scoreboard players set #dl_m wt.sys 0"])
    p.zet("dool/fase3", ["execute if score #dl_t wt.sys matches ..0 run function wt:dool/sluit"])
    naam = lambda *na: "name " + j([{"text": I["naam"] + "  ·  ", "color": "green"}, *na])
    p.zet("dool/balk", [f"scoreboard players set #a {TMP} 20", f"{O} #b {TMP} = #dl_t wt.sys", f"execute if score #dool wt.sys matches 2 run {O} #b {TMP} = #dl_s wt.sys", f"{O} #b {TMP} /= #a {TMP}", f"bossbar set wt:dool players {MEE}", "execute if score #dl_s wt.sys matches 0.. store result bossbar wt:dool value run scoreboard players get #dl_s wt.sys",
                        "execute if score #dool wt.sys matches 1 run bossbar set wt:dool " + naam({"text": I["begint_over"] + " ", "color": "gold"}, sec), "execute if score #dool wt.sys matches 2 if score #dl_m wt.sys matches ..-1 run bossbar set wt:dool " + naam({"text": I["schuift_over"] + " ", "color": "white"}, sec),
                        "execute if score #dool wt.sys matches 2 if score #dl_m wt.sys matches 0.. run bossbar set wt:dool " + naam({"text": I["schuift"], "color": "yellow"}), "execute if score #dool wt.sys matches 3 run bossbar set wt:dool " + naam({"text": I["gevonden"], "color": "gold"})])
    p.zet("dool/tijd_op", [f"title {MEE} times 3 40 10", f"title {MEE} title " + j({"text": I["tijd_op"], "color": "yellow"}), f"tellraw {MEE} " + j({"text": I["niemand"], "color": "yellow"}), "scoreboard players set #dool wt.sys 3", "scoreboard players set #dl_t wt.sys 50"])


def speler(p):
    half = D.HALF + .5
    binnen = f"x={num(BX - half)},y={V - 3},z={num(BZ - half)},dx={2 * D.HALF},dy={D.HOOG + 2.4:.1f},dz={2 * D.HALF}"
    p.zet(f"baan/tik{BAAN}", ["execute unless dimension wt:leegte run return run function wt:baan/gestopt", f"execute unless entity @s[{binnen}] run return run function wt:dool/plek", "execute if score @s wt.hmeld matches 1.. run scoreboard players remove @s wt.hmeld 1",
                              "execute if score #dool wt.sys matches 1 run return run function wt:dool/wacht", "execute unless score #dool wt.sys matches 2 run return 0", f"execute positioned {BEKER} if entity @s[distance=..2.6] run return run function wt:dool/gewonnen",
                              "function wt:wijs/fase", f"execute if score #fase2 {TMP} matches 1 if score @s wt.hmeld matches 0 run function wt:dool/toon"])
    # tot de bel gaat, blijf je in je eigen hoek
    p.zet("dool/wacht", [f"execute if score @s wt.did matches {k} positioned {num(BX + D.vak(v)[0])} {V} {num(BZ + D.vak(v)[1])} unless entity @s[distance=..2.2] run function wt:dool/plek" for k, v in enumerate(D.HOEKEN)] + ["title @s actionbar " + j({"text": I["wacht"], "color": "yellow"})])
    p.zet("dool/wijs", wijzer.naar(BEKER))
    p.zet("dool/toon", ["function wt:dool/wijs", f"{O} #t {TMP} = @s wt.klok", f"scoreboard players set #a {TMP} 20", f"{O} #t {TMP} /= #a {TMP}", "title @s actionbar " + j([{"text": "✂ ", "color": "green"}, {"score": {"name": "@s", "objective": "wt.schw"}, "color": "yellow"}, {"text": "     "}, wijzer.PIJL, {"text": "     "}, {"score": {"name": "#t", "objective": TMP}, "color": "aqua"}, {"text": " s", "color": "aqua"}])])
    # snoeien: de eerste heg waar je naar kijkt, tot vijf blokken ver
    p.zet("dool/klik", ["execute unless score #dool wt.sys matches 2 run return 0", "execute unless score @s wt.schw matches 1.. run return run function wt:dool/op_is_op", f"scoreboard players set #raak {TMP} 0", "execute at @s anchored eyes positioned ^ ^ ^ run function wt:dool/zoek",
                        f"execute if score #raak {TMP} matches 0 run return 0", "scoreboard players remove @s wt.schw 1", "swing @s mainhand", "title @s actionbar " + j({"text": I["gesnoeid"], "color": "green"}), "scoreboard players set @s wt.hmeld 20"])
    p.zet("dool/op_is_op", ["title @s actionbar " + j({"text": I["snoei_op"], "color": "yellow"}), "scoreboard players set @s wt.hmeld 20"])
    p.zet("dool/zoek", [f"execute positioned ^ ^ ^{num(d / 4)} unless block ~ ~ ~ #wt:straal align xyz run return run function wt:dool/snoei" for d in range(1, 21)])
    p.zet("dool/snoei", [f"execute unless predicate {{type:\"minecraft:location_check\",predicate:{{position:{{y:{{min:{V},max:{V + 4}}}}}}}}} run return 0", "summon marker ~ ~ ~ {Tags:[\"wt.snoei\"]}", f"execute store result score #x {TMP} run data get entity @e[type=marker,tag=wt.snoei,limit=1] Pos[0]", f"execute store result score #z {TMP} run data get entity @e[type=marker,tag=wt.snoei,limit=1] Pos[2]", "kill @e[type=marker,tag=wt.snoei]",
                         *[f"scoreboard players {'remove' if q > 0 else 'add'} #{a} {TMP} {abs(q)}" for a, q in (("x", PX - D.HALF), ("z", PZ - D.HALF))], *[f"execute unless score #{a} {TMP} matches 1..{2 * D.HALF - 1} run return 0" for a in "xz"],
                         *[r for a in "xz" for r in (f"{O} #m{a} {TMP} = #{a} {TMP}", f"{O} #m{a} {TMP} %= #4 wt.sys")], f"execute if score #mx {TMP} matches 0 if score #mz {TMP} matches 0 run return 0", f"scoreboard players set #dx {TMP} 0", f"scoreboard players set #dz {TMP} 0",
                         *[r for a in "xz" for r in (f"execute unless score #m{a} {TMP} matches 0 run {O} #{a} {TMP} -= #m{a} {TMP}", f"execute unless score #m{a} {TMP} matches 0 run scoreboard players add #{a} {TMP} 1", f"execute unless score #m{a} {TMP} matches 0 run scoreboard players set #d{a} {TMP} 2")],
                         *[f"scoreboard players {'add' if q > 0 else 'remove'} #{a} {TMP} {abs(q)}" for a, q in (("x", PX - D.HALF), ("z", PZ - D.HALF))], *[r for a in "xz" for r in (f"{O} #d{a} {TMP} += #{a} {TMP}", f"execute store result storage wt:tmp sn.{a} int 1 run scoreboard players get #{a} {TMP}", f"execute store result storage wt:tmp sn.{a}2 int 1 run scoreboard players get #d{a} {TMP}")],
                         "function wt:dool/weg_ermee with storage wt:tmp sn"])
    p.zet("dool/weg_ermee", [f"scoreboard players set #raak {TMP} 1", f"fill $(x) {V} $(z) $(x2) {V + D.HOOG - 1} $(z2) air", f"particle block{{block_state:\"minecraft:azalea_leaves\"}} ~.5 ~.5 ~.5 .8 1 .8 0 60 normal", "particle end_rod ~.5 ~.5 ~.5 .6 .8 .6 .05 15 normal", "playsound block.azalea_leaves.break player @a[distance=..30] ~ ~ ~ 1.5 .8", "playsound entity.sheep.shear player @a[distance=..30] ~ ~ ~ 1 1.1"])


def einde(p):
    voor, na = I["winnaar"].split("{naam}")
    p.zet("dool/gewonnen", ["scoreboard players set #dool wt.sys 3", "scoreboard players set #dl_t wt.sys 110", "scoreboard players add @s wt.dool 1", f"{O} #t {TMP} = @s wt.klok", "function wt:baan/tijd", "tag @s add wt.eerst", "function wt:dool/meld with storage wt:tmp rij", f"title {MEE} times 3 60 12", f"title {MEE} subtitle " + j({"selector": "@a[tag=wt.eerst]"}), f"title {MEE} title " + j({"text": I["gevonden"], "color": "gold"}), "tag @s remove wt.eerst",
                            f"execute store result score #wn {TMP} if entity {MEE}", *[f"execute if score #wn {TMP} matches 2.. if score @s wt.toren matches 1.. run function wt:ster/gepakt"] * I["prijs_winnaar"], *[f"execute if score #wn {TMP} matches 1 if score @s wt.toren matches 1.. run function wt:ster/gepakt"] * I["prijs_alleen"],
                            "particle totem_of_undying ~ ~1.5 ~ .5 .8 .5 .5 80 force", *[vuurwerk(f"~{dx} ~5 ~{dz}", k, 14) for k, (dx, dz) in enumerate(((3, 2), (-3, 1), (0, -4)))], allen("playsound ui.toast.challenge_complete player @s ~ ~ ~ .8 1.1"),
                            # je eigen snelste tijd
                            f"execute if score @s wt.dtijd matches 1.. if score @s wt.dtijd <= @s wt.klok run return 0", f"{O} @s wt.dtijd = @s wt.klok", "tellraw @s " + j({"text": I["record"], "color": "gold"})])
    p.zet("dool/meld", "tellraw @a " + j([{"text": voor, "color": "gold"}, {"selector": "@s"}, {"text": na, "color": "gold"}, {"text": "$(tijd)", "color": "yellow"}]))
    p.zet("dool/sluit", ["scoreboard players set #dool wt.sys 0", "bossbar set wt:dool players", f"tag {MEE} add wt.klaar", "execute as @a[tag=wt.klaar] run function wt:baan/weg", "tellraw @a[tag=wt.klaar] " + j([{"text": I["nog_een"] + " ", "color": "gray"}, knop(I["doe_mee"], NR_MEE)]), "tag @a remove wt.klaar", "kill @e[tag=wt.dool]", ER + f"run forceload remove {LADEN}"])


def tik_regel():
    return "execute if score #dool wt.sys matches 1.. run function wt:dool/tik"
