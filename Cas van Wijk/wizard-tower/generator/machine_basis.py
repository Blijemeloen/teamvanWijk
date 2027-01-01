"""Gereedschap om machines te tekenen.

Eigen assen per machine: a = mee met de band, b = dwars (plus is de kant van de speler), h = hoogte
(vloerblok = 0, band = 1). In blokrichtingen: a+ = north, b+ = east. Het product schuift door b = 0, h = 2 en 3.
Ruimte: a van -1 tot en met 1 (bron vanaf -2), b van -2 tot en met 2, h van 1 tot en met 7.
"""
from bouwen import Tekening

HOOR = "@a[distance=..12]"
RECHT = "left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]"


def geluid(naam, hard, toon):
    return f"playsound {naam} block {HOOR} ~ ~ ~ {hard} {toon}"


class Machine(Tekening):
    """Tekening met machine-assen; elke machine krijgt onzichtbaar licht rond het product."""

    def __init__(self, zaad):
        super().__init__(zaad)
        self.ents = []                       # (a, b, h, soort, nbt)
        self.sfeer = []                      # deeltjes zolang de machine er staat, op de plek van het product
        self.langs = []                      # wat er gebeurt als het product passeert, op de plek van het product
        self.slag = None                     # (rust, uitslag, tikken heen, tikken terug) van het deel dat op het product slaat
        for b in (-1, 1):
            self.p(0, b, 3, "light[level=15]")

    def p(self, a, b, h, blok):
        self.zet(b, h, -a, blok)

    def v(self, a1, b1, h1, a2, b2, h2, blok):
        self.vul(b1, h1, -a1, b2, h2, -a2, blok)

    def _entiteit(self, soort, inhoud, a, b, h, maat, tags, wijk, midden, extra):
        # blokken draaien om hun hoek, voorwerpen om hun midden
        i = -maat / 2 if midden else 0
        x, y, z = (round(i + w, 3) for w in wijk)
        maten = "".join(f',"{t}"' for t in tags)
        self.ents.append((a, b, h, soort, f'{{Tags:["wt.nieuw"{maten}],{inhoud},transformation:{{translation:[{x}f,{y}f,{z}f],'
                          f'scale:[{maat}f,{maat}f,{maat}f],{RECHT}}},Rotation:[%Yf,0f],view_range:0.6f{extra}}}'))

    def blok(self, blok, a, b, h, maat, tags=(), staat="", wijk=(0, 0, 0), extra=""):
        """Los, zwevend blok (block_display)."""
        s = f",properties:{{{staat}}}" if staat else ""
        self._entiteit("block_display", f'block_state:{{id:"minecraft:{blok}"{s}}}', a, b, h, maat, tags, wijk, True, extra)

    def ding(self, item, a, b, h, maat, tags=(), glans=False, extra=""):
        """Los, zwevend voorwerp (item_display), met de platte kant naar de speler."""
        g = ',components:{"minecraft:enchantment_glint_override":true}' if glans else ""
        self._entiteit("item_display", f'item:{{id:"minecraft:{item}"{g}}},brightness:{{sky:15,block:15}}', a, b, h, maat, tags, (0, 0, 0), False, extra)

    def draai(self, wat, a, b, h, maat, wijk=(0, 0, 0), staat="", item=False, snel=False, licht=False):
        """Ronddraaiend deel; met wijk draait het in een baan om zijn plek. licht = altijd helder."""
        e = ",teleport_duration:10" + (",brightness:{sky:15,block:15}" if licht and not item else "")
        tag = ("wt.snel" if snel else "wt.draai",)
        if item:
            self.ding(wat, a, b, h, maat, tag, extra=e)
        else:
            self.blok(wat, a, b, h, maat, tag, staat, wijk, e)

    def stamper(self, blok, h, maat, diepte, staat="", wijk=(0, 0, 0)):
        """Deel dat op het product slaat als het langskomt."""
        self.blok(blok, 0, 0, h, maat, ("wt.stoot",), staat, wijk)
        i = -maat / 2
        rust = [round(i + w, 3) for w in wijk]
        self.slag = (rust, [rust[0], round(rust[1] - diepte, 3), rust[2]], 4, 10)

    def slinger(self, blok, b, h, maat, zwaai, staat=""):
        """Deel dat heen en weer zwaait, mee met de band."""
        self.blok(blok, 0, b, h, maat, ("wt.stoot",), staat, (0, 0, zwaai))
        i = -maat / 2
        self.slag = ([i, i, round(i + zwaai, 3)], [i, i, round(i - zwaai, 3)], 8, 12)

    # veelgebruikte vormen
    def palen(self, blok, h1, h2, voor=None, a=(-1, 1)):
        """Vier palen; voor = ander, dunner blok aan de kant van de speler."""
        for q in a:
            self.v(q, -2, h1, q, -2, h2, blok)
            self.v(q, 2, h1, q, 2, h2, voor or blok)

    def wand(self, blok, h1, h2):
        self.v(-1, -2, h1, 1, -2, h2, blok)

    def plaat(self, blok, h, b=2):
        self.v(-1, -b, h, 1, b, h, blok)


def reeks(zaad, *ontwerpen):
    """Maakt van zes ontwerpen de machinelijst van een etage: elk item geeft bij aanroep een verse machine."""
    def maker(ontwerp, nr):
        def maak():
            m = Machine(nr)
            ontwerp(m)
            return m
        return maak
    return [maker(f, zaad + i) for i, f in enumerate(ontwerpen)]


def stof(r, g, b, maat=1.0):
    return f"dust{{color:[{r},{g},{b}],scale:{maat}}}"


def deel(soort, aantal, breed=.3, hoog=.3, snel=0, op=0, kracht="normal"):
    """Deeltjesregel rond de plek van het product; op = zoveel hoger."""
    return f"particle {soort} ~ ~{op or ''} ~ {breed} {hoog} {breed} {snel} {aantal} {kracht}"
