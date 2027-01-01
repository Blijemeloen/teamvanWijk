"""Opnieuw beginnen: de Ascensie-knop op de bovenste etage, de bevestiging en de herstart zelf."""
import eco
import plein
from eco import ALG, ASC, S
from pak import DONKER, KLAAR, NF, OP, PAARS, T, TMP, TORENS, blok, j, kleur_int, plek, vloer_y

GOUD = kleur_int(0xD0805010)
O = "scoreboard players operation"
LAATSTE = len(ASC) - 1


def per_toren(p, t, f, r, L):
    """Knop op de bovenste etage: eerst grijs, en goud zodra alles op deze etage op niveau 5 staat."""
    from torens import TEKST_HOOG, tekstblok
    x, z = OP
    y = vloer_y(f)
    pre = f"t{t}/f{f}/"
    tag = f"wt.k.{t}.{f}.6"
    rs = [f"scoreboard players set {L(f, 6)} {o}" for o in ("wt.knop 0", "wt.ph 0", "wt.pl 0", "wt.groen 1")] + [f"scoreboard players set #k {TMP} 0"]
    rs += [f"{O} #k {TMP} += {L(f, m)} wt.lvl" for m in range(6)]
    rs += [f"{O} #asc {TMP} = #t{t} wt.asc",
           f"execute if score #asc {TMP} matches ..{LAATSTE - 1} if score #k {TMP} matches 30.. run scoreboard players set {L(f, 6)} wt.knop 1",
           f"setblock {blok(t, x, y, z)} crying_obsidian", f"setblock {blok(t, x, y + 1, z)} warped_pressure_plate",
           f"execute unless entity @e[type=text_display,tag={tag}] run " + tekstblok([f"wt.t{t}", tag], '""', plek(t, x, y + TEKST_HOOG, z), DONKER, schaal=.8),
           f"execute as @e[type=text_display,tag={tag},limit=1] run function wt:ascensie/tekst"]
    p.zet(pre + "knop6", rs)
    p.zet(pre + "gekocht6", "return 0")


def maak(p):
    zin = lambda tekst, **m: tekst.format(**m)
    titel = {"text": T["ascensie"], "color": "gold", "bold": True}
    onder = lambda tekst, kleur="white": {"text": "\n" + tekst, "color": kleur, "bold": False}
    extra = [dict(naam=a["naam"], bonus=eco.toon_factor(eco.bonus(i)), nr=i) for i, a in enumerate(ASC)]
    # tekst bij de knop: #asc = hoe vaak al opnieuw begonnen, #k = opgetelde niveaus van deze etage
    rs = [f"execute if score #asc {TMP} matches {LAATSTE}.. if score #k {TMP} matches 30.. run data modify entity @s text set value "
          + j([{"text": T["toren_klaar"], "color": "gold", "bold": True}, onder(T["toren_klaar_onder"])]),
          f"execute if score #asc {TMP} matches {LAATSTE}.. if score #k {TMP} matches 30.. run return run data modify entity @s background set value {PAARS}",
          f"execute if score #asc {TMP} matches {LAATSTE}.. run return run data modify entity @s text set value "
          + j([{"text": T["toren_bijna"], "color": "gray", "bold": True}, onder(T["ascensie_nog_niet"], "gray")]),
          f"execute if score #k {TMP} matches ..29 run data modify entity @s background set value {DONKER}",
          f"execute if score #k {TMP} matches ..29 run return run data modify entity @s text set value "
          + j([{**titel, "color": "gray"}, onder(T["ascensie_nog_niet"], "gray")]),
          f"data modify entity @s background set value {GOUD}"]
    rs += [f"execute if score #asc {TMP} matches {a} run data modify entity @s text set value "
           + j([titel, onder(zin(T["ascensie_knop"], **extra[a + 1])), onder(zin(T["ascensie_bonus"], **extra[a + 1]), "yellow")]) for a in range(LAATSTE)]
    p.zet("ascensie/tekst", rs)

    # op de knop: twee keer opstappen binnen tien seconden
    p.zet("ascensie/knop", [
        "$execute unless score @s wt.toren matches $(t) run return run function wt:melding/niet_van_jou",
        f"$execute unless score #t$(t).f{NF}.m6 wt.knop matches 1 run return run function wt:melding/ascensie_nog_niet",
        "$execute if score @s wt.zeker >= #tik wt.sys run return run function wt:ascensie/doe {t:$(t)}",
        f"{O} @s wt.zeker = #tik wt.sys", "scoreboard players add @s wt.zeker 200", f"{O} #asc {TMP} = @s wt.asc",
        "title @s times 5 160 15", "title @s title " + j({"text": T["ascensie_vraag"], "color": "gold"}), "title @s subtitle " + j({"text": T["ascensie_bevestig"], "color": "white"}),
        "tellraw @s " + j({"text": T["ascensie_kwijt"], "color": "yellow"}),
        *[f"execute if score #asc {TMP} matches {a} run tellraw @s " + j({"text": zin(T["ascensie_krijgt"], **extra[a + 1]), "color": "green"}) for a in range(LAATSTE)],
        "playsound block.bell.use player @s ~ ~ ~ .8 .8"])
    p.zet("melding/ascensie_nog_niet", ["title @s actionbar " + j({"text": T["ascensie_nog_niet"], "color": "yellow"}), "scoreboard players set @s wt.meld 8",
                                        "playsound block.note_block.bass player @s ~ ~ ~ .4 1"])
    # de herstart, uitgevoerd als de eigenaar
    p.zet("ascensie/doe", [
        "scoreboard players add @s wt.asc 1", "scoreboard players set @s wt.zeker 0", "scoreboard players set @s wt.mh 0", f"scoreboard players set @s wt.ml {ALG['startmunten']}",
        "$function wt:ascensie/toren {t:$(t)}", "$function wt:ascensie/gezien {t:$(t)}"])
    p.zet("ascensie/toren", [                # de toren zelf; niemand blijft in een verdwenen etage hangen
        "$" + O + " #t$(t) wt.asc = @s wt.asc", "$function wt:t$(t)/naar_buiten", "$function wt:t$(t)/leegmaken", "$function wt:t$(t)/herbouw"])
    p.zet("ascensie/gezien", [f"{O} #asc {TMP} = @s wt.asc", "title @s times 10 90 20"] + [regel for a in range(1, LAATSTE + 1) for regel in (
        f"execute if score #asc {TMP} matches {a} run title @s title " + j({"text": zin(T["ascensie_titel"], **extra[a]), "color": ASC[a]["kleur"]}),
        f"execute if score #asc {TMP} matches {a} run title @s subtitle " + j({"text": zin(T["ascensie_bonus"], **extra[a]), "color": "yellow"}),
        f"execute if score #asc {TMP} matches {a} run tellraw @a " + j([{"selector": "@s"}, {"text": zin(T["ascensie_melding"], **extra[a]), "color": ASC[a]["kleur"]}]))]
        + ["$function wt:t$(t)/knal", "execute as @a at @s run playsound ui.toast.challenge_complete player @s ~ ~ ~ .7 1", "playsound block.beacon.activate player @s ~ ~ ~ 1 1"])
    for t in TORENS:
        tx, tz, r = plein.TORENS[t - 1]
        hoog = vloer_y(NF + 1) + 32 - plein.GROND + 4
        p.zet(f"t{t}/naar_buiten", [f"execute as @a[x={tx - 11},y={plein.GROND - 4},z={tz - 11},dx=22,dy={hoog},dz=22,gamemode=!spectator] unless score @s wt.baan matches 1.. run tp @s {plek(t, 0, plein.GROND + 1, 20)} {(180 + 90 * r) % 360} -20"])
        p.zet(f"t{t}/knal", [f"particle explosion_emitter {plek(t, 0, plein.GROND + 12, 0)} 6 6 6 0 6 force", f"particle end_rod {plek(t, 0, plein.GROND + 14, 0)} 8 9 8 .15 400 force",
                             f"particle totem_of_undying {plek(t, 0, plein.GROND + 20, 0)} 6 6 6 .6 300 force"]
              + [vuurwerk(plek(t, x, plein.GROND + 20, z), k) for x, z, k in ((-9, 9, 0), (9, 9, 1), (0, 12, 2))])
    kiezer = "$execute unless data storage wt:const t$(toren) run return run tellraw @s " + j({"text": "Kies een toren van 1 tot en met 8.", "color": "red"})
    p.zet("admin/ascensie", [
        kiezer, "$execute unless entity @a[scores={wt.toren=$(toren)}] run return run tellraw @s " + j({"text": "De eigenaar van deze toren moet online zijn.", "color": "red"}),
        f"$execute if score #t$(toren) wt.asc matches {LAATSTE}.. run return run tellraw @s " + j({"text": "Deze toren is al vier keer opnieuw begonnen.", "color": "red"}),
        "$execute as @a[scores={wt.toren=$(toren)},limit=1] at @s run function wt:ascensie/doe {t:$(toren)}"])


def vuurwerk(pos, k=0, duur=14):
    kleuren = [[11743532, 16759552], [6719955, 15790320], [10040217, 16738047], [4312372, 16777045]][k % 4]
    return (f'summon firework_rocket {pos} {{LifeTime:{duur},FireworksItem:{{id:"minecraft:firework_rocket",count:1,components:{{"minecraft:fireworks":{{flight_duration:1b,'
            f'explosions:[{{shape:"{["large_ball", "star", "burst", "large_ball"][k % 4]}",colors:[I;{",".join(map(str, kleuren))}],has_trail:1b,has_twinkle:1b}}]}}}}}}}}')
