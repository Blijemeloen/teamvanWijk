"""De trofee van de reus: zijn kop in het klein op een zuiltje naast de toren. Koper, en later goud en diamant."""
import reusmodel as M
import plein
from bouwen import draai_xz
from draak import blok
from draakmodel import EEN, Deel, X, q_as
from eco import S
from pak import DONKER, TMP, TORENS, j, num, plek
from torens import tekstblok

I = S["reus"]
SOORT = [("copper_block", "cut_copper", "#F0A070", 1), ("gold_block", "raw_gold_block", "gold", I["trofee_goud"]), ("diamond_block", "light_blue_concrete", "aqua", I["trofee_diamant"])]
MAAT = .155


def kant(t):
    """Aan de buitenkant van het plein, zodat hij nergens voor de deur staat."""
    return -10.6 if t % 2 else 10.6


def beeld(k):
    """De blokjes (blok, transformatie), met de voet op de grond en het gezicht naar voren."""
    b1, b2, _, _ = SOORT[k]
    uit = [(b, Deel("", b, m, s).zet((0, 0, 0), EEN)) for b, m, s in (("polished_blackstone", (0, .14, 0), (1.5, .28, 1.5)), ("polished_blackstone_bricks", (0, .75, 0), (.95, .95, .95)), (b1, (0, .3, 0), (1.16, .08, 1.16)), ("polished_blackstone", (0, 1.3, 0), (1.25, .2, 1.25)), (b1, (0, 1.42, 0), (1.05, .06, 1.05)))]
    nek, q = (0, 1.5, -.1), q_as(X, 4)
    for n, d in enumerate(M.DELEN):
        if d.groep in ("kop", "oog", "kaak"):
            p, qq = nek, q
            if d.groep == "kaak":
                p, qq = (0, 1.5 + 1.2 * MAAT, -.1 - .6 * MAAT), q_as(X, 14)
            b = d.blok if d.blok in M.LICHT else b1 if n % 3 else b2
            uit.append((b, d.zet(p, qq, MAAT)))
    return uit


def maak(p):
    for k in range(len(SOORT)):
        b = beeld(k)
        for r in range(4):
            p.zet(f"reus/trofee{k}_{r}", [f'summon block_display ~ ~ ~ {{Tags:["wt.vnieuw"],Rotation:[{90 * r}f,0f],view_range:1.2f,brightness:{{sky:14,block:{15 if q in M.LICHT else 12}}},block_state:{blok(q)},{t}}}' for q, t in b])
        p.zet(f"reus/trofeenaam{k}", ["$" + tekstblok(["wt.vnieuw"], j([{"text": I["trofee"], "color": SOORT[k][2], "bold": True}, {"text": "\n$(n) " + I["keer_gewonnen"], "color": "white", "bold": False}]), "~ ~3.5 ~", DONKER, schaal=.62, zicht=.5)])
    for t in TORENS:
        r = plein.TORENS[t - 1][2]
        hier = f"positioned {plek(t, kant(t), plein.GROND + 1, 13.7)}"
        stand = lambda k: f"{SOORT[k][3]}.." + (str(SOORT[k + 1][3] - 1) if k + 1 < len(SOORT) else "")
        p.zet(f"reus/trofee_t{t}", [f"execute store result storage wt:tmp tf.n int 1 run scoreboard players get #t{t} wt.trof"]
              + [regel for k in range(len(SOORT)) for regel in (f"execute if score #t{t} wt.trof matches {stand(k)} {hier} run function wt:reus/trofee{k}_{r}", f"execute if score #t{t} wt.trof matches {stand(k)} {hier} run function wt:reus/trofeenaam{k} with storage wt:tmp tf")])

