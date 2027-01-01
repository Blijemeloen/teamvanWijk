"""Rekenen met grote getallen in scoreboards: twee delen (miljarden en rest) en negen groepjes van drie cijfers."""
from eco import ALG, ASC, ETAGES, bonus, factor
from pak import KLAAR, TMP

N = 9


def maak(p):
    o = f"scoreboard players operation"
    # #L0..#L8 (duizendtallen) keer #n
    r = [f"{o} #L{i} {TMP} *= #n {TMP}" for i in range(N)]
    for i in range(N - 1):
        r += [f"{o} #k {TMP} = #L{i} {TMP}", f"{o} #k {TMP} /= #1000 wt.sys",
              f"{o} #L{i} {TMP} %= #1000 wt.sys", f"{o} #L{i + 1} {TMP} += #k {TMP}"]
    p.zet("getal/maal", r)
    # #L0..#L8 gedeeld door #n, naar beneden afgerond
    r = [f"scoreboard players set #k {TMP} 0"]
    for i in reversed(range(N)):
        r += [f"{o} #k {TMP} *= #1000 wt.sys", f"{o} #k {TMP} += #L{i} {TMP}", f"{o} #L{i} {TMP} = #k {TMP}",
              f"{o} #L{i} {TMP} /= #n {TMP}", f"{o} #k {TMP} %= #n {TMP}"]
    p.zet("getal/deel", r)
    # groepjes naar #vh (miljarden) en #vl (rest)
    r = []
    for doel, i in (("#vl", 0), ("#vh", 3)):
        r += [f"{o} {doel} {TMP} = #L{i + 2} {TMP}", f"{o} {doel} {TMP} *= #1000 wt.sys", f"{o} {doel} {TMP} += #L{i + 1} {TMP}",
              f"{o} {doel} {TMP} *= #1000 wt.sys", f"{o} {doel} {TMP} += #L{i} {TMP}"]
    p.zet("getal/samen", r)

    def keer(naam, q):                       # #L0..#L8 maal een breuk; de noemer gaat naar #d
        p.zet(naam, [f"scoreboard players set #n {TMP} {q.denominator}", f"{o} #d {TMP} *= #n {TMP}",
                     f"scoreboard players set #n {TMP} {q.numerator}", "function wt:getal/maal"])
    for a in range(1, len(ASC)):
        keer(f"reken/bonus{a}", bonus(a))

    # waarde van een product: verwacht #l1..#l5 (niveaus) en #asc (hoe vaak deze toren opnieuw begon)
    for f in KLAAR:
        ms = ETAGES[f - 1]["machines"]
        b = factor(ms[0], 1)                 # basiswaarde direct in groepjes: kan groter zijn dan een scorebord aankan
        r = [f"scoreboard players set #L{i} {TMP} {b.numerator // 1000**i % 1000}" for i in range(N)]
        r.append(f"scoreboard players set #d {TMP} {b.denominator}")
        for m in range(1, 6):
            for n in range(1, 6):
                r.append(f"execute if score #l{m} {TMP} matches {n} run function wt:reken/f{f}_m{m}_n{n}")
                keer(f"reken/f{f}_m{m}_n{n}", factor(ms[m], n))
        r += [f"execute if score #asc {TMP} matches {a} run function wt:reken/bonus{a}" for a in range(1, len(ASC))]
        r += [f"{o} #n {TMP} = #d {TMP}", "function wt:getal/deel", "function wt:getal/samen",
              f"{o} #wh {TMP} = #vh {TMP}", f"{o} #wl {TMP} = #vl {TMP}",
              f"scoreboard players set #n {TMP} {ALG['regenboog_keer']}", "function wt:getal/maal", "function wt:getal/samen"]
        p.zet(f"reken/f{f}", r)

    # tonen: #h (miljarden) en #l (rest) naar storage wt:f uit
    p.zet("getal/toon", f"""
        execute if score #h {TMP} matches 1.. run return run function wt:getal/toon_groot
        execute store result storage wt:f x.a int 1 run scoreboard players get #l {TMP}
        execute if score #l {TMP} matches ..999 run return run function wt:getal/macro1 with storage wt:f x
        {o} #c {TMP} = #l {TMP}
        {o} #c {TMP} %= #1000 wt.sys
        {o} #b {TMP} = #l {TMP}
        {o} #b {TMP} /= #1000 wt.sys
        {o} #a {TMP} = #b {TMP}
        {o} #b {TMP} %= #1000 wt.sys
        {o} #a {TMP} /= #1000 wt.sys
        execute store result storage wt:f x.a int 1 run scoreboard players get #a {TMP}
        execute store result storage wt:f x.b int 1 run scoreboard players get #b {TMP}
        execute store result storage wt:f x.c int 1 run scoreboard players get #c {TMP}
        data modify storage wt:f x.q set value ""
        execute if score #c {TMP} matches ..99 run data modify storage wt:f x.q set value "0"
        execute if score #c {TMP} matches ..9 run data modify storage wt:f x.q set value "00"
        execute if score #a {TMP} matches 0 run return run function wt:getal/macro2 with storage wt:f x
        data modify storage wt:f x.p set value ""
        execute if score #b {TMP} matches ..99 run data modify storage wt:f x.p set value "0"
        execute if score #b {TMP} matches ..9 run data modify storage wt:f x.p set value "00"
        function wt:getal/macro3 with storage wt:f x
    """)
    p.zet("getal/macro1", '$data modify storage wt:f uit set value "$(a)"')
    p.zet("getal/macro2", '$data modify storage wt:f uit set value "$(b).$(q)$(c)"')
    p.zet("getal/macro3", '$data modify storage wt:f uit set value "$(a).$(p)$(b).$(q)$(c)"')
    p.zet("getal/macro4", '$data modify storage wt:f uit set value "$(a),$(p)$(b) $(u)"')
    r = []
    for lijf, naam, deel, hond in (("..999", "mld", None, None), ("1000..999999", "bln", 1000, 10),
                                   ("1000000..999999999", "bld", 10**6, 10**4), ("1000000000..", "trln", 10**9, 10**7)):
        c = f"execute if score #h {TMP} matches {lijf} run "
        r.append(c + f'data modify storage wt:f x.u set value "{naam}"')
        if deel is None:
            r += [c + f"{o} #a {TMP} = #h {TMP}", c + f"{o} #b {TMP} = #l {TMP}", c + f"{o} #b {TMP} /= #10000000 wt.sys"]
        else:
            r += [c + f"{o} #a {TMP} = #h {TMP}", c + f"{o} #a {TMP} /= #{deel} wt.sys", c + f"{o} #b {TMP} = #h {TMP}",
                  c + f"{o} #b {TMP} %= #{deel} wt.sys", c + f"{o} #b {TMP} /= #{hond} wt.sys"]
    r += [f"execute store result storage wt:f x.a int 1 run scoreboard players get #a {TMP}",
          f"execute store result storage wt:f x.b int 1 run scoreboard players get #b {TMP}",
          'data modify storage wt:f x.p set value ""',
          f'execute if score #b {TMP} matches ..9 run data modify storage wt:f x.p set value "0"',
          "function wt:getal/macro4 with storage wt:f x"]
    p.zet("getal/toon_groot", r)
