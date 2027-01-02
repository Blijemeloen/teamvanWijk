"""Bouwstenen voor de stralen: deeltjes, tekens, lichtbundels en losse voorwerpen die meevliegen.

Met het texture pack is een straal een echte bundel licht (zie straalplaatjes.py). Zonder texture pack is het een buis van
gekleurd glas met een witte kern; die verdwijnt als het pack er wel is. Een straal vliegt naar +z van zijn eigen kijkrichting.
"""
import math

from pak import num

GEEN = "[0f,0f,0f,1f]"
FEL = "brightness:{sky:15,block:15}"
KAAL = "wt_kaal"


def rgb(hex_):
    return [round(int(hex_[i:i + 2], 16) / 255, 2) for i in (0, 2, 4)]


def stof(hex_, maat, plek="~ ~ ~", spreid=0, n=1):
    return f"particle dust{{color:{rgb(hex_)},scale:{maat}}} {plek} {spreid} {spreid} {spreid} 0 {n} force"


def deel(naam, plek="~ ~ ~", spreid=0.0, snel=0.0, n=1):
    return f"particle {naam} {plek} {spreid} {spreid} {spreid} {snel} {n} force"


def vuur(plek="~ ~ ~", spreid=0.0, n=1, maat=1.5):
    """Oranje gloed. Het gewone vlammetje gebruiken we hiervoor niet: dat is in het texture pack paars."""
    return f"particle dust_color_transition{{from_color:[1.,.82,.25],to_color:[1.,.16,.02],scale:{maat}}} {plek} {spreid} {spreid} {spreid} 0 {n} force"


def vorm(t, s, draai=GEEN):
    f = lambda v: ",".join(f"{num(q)}f" for q in v)
    return f"transformation:{{translation:[{f(t)}],scale:[{f(s)}],left_rotation:{draai},right_rotation:{GEEN}}}"


def quat(as_, graden):
    h = math.radians(graden) / 2
    v = {"x": (math.sin(h), 0, 0), "y": (0, math.sin(h), 0), "z": (0, 0, math.sin(h))}[as_]
    return "[" + ",".join(f"{num(q)}f" for q in (*v, math.cos(h))) + "]"


def mooi(merk, kleuren=()):
    """Een voorwerp dat alleen met het texture pack te zien is."""
    k = f",colors:[{','.join(str(int(q, 16)) for q in kleuren)}]" if kleuren else ""
    return f'item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"minecraft:air","minecraft:custom_model_data":{{strings:["wt_{merk}"]{k}}}}}}}'


def kaal(blok):
    """Een voorwerp dat juist verdwijnt als het texture pack er is."""
    return f'item:{{id:"minecraft:{blok}",count:1,components:{{"minecraft:custom_model_data":{{strings:["{KAAL}"]}}}}}}'


def echt(voorwerp):
    """Een gewoon Minecraft-voorwerp, met en zonder texture pack hetzelfde."""
    return f'item:{{id:"minecraft:{voorwerp}",count:1}}'


def stuk(nr, wat, t, s, draai=GEEN, groei=None, vrij=False):
    """Een onderdeel dat meevliegt: (nbt, hoe hij uitgroeit). groei = (plek, maat, tikken); vrij = altijd naar de kijker toe."""
    b = 'billboard:"center",' if vrij else ""
    nbt = f'{{id:"minecraft:item_display",Tags:["wt.sx","wt.s{nr}"],{b}{FEL},view_range:4f,teleport_duration:1,{wat},{vorm(t, s, draai)}}}'
    if not groei:
        return nbt, None
    t2, s2, tikken = groei
    return nbt, f"execute on passengers if entity @s[tag=wt.s{nr}] run data merge entity @s {{start_interpolation:0,interpolation_duration:{tikken},{vorm(t2, s2, draai)}}}"


def bundel(nr, id_, lang=9.6, dik=1.15):
    """De lichtbundel. Hij groeit net zo snel als de straal vliegt: zo lijkt het licht echt uit de stok te stromen."""
    return stuk(nr, mooi(f"straal_{id_}"), (0, 0, -.05), (dik, dik, .03), groei=((0, 0, -lang / 2), (dik, dik, lang / 3), 4))


def buis(nr, blok, dik, lang=7.2, x=0.0, y=0.0):
    """Het stuk glas (of de witte kern) voor wie geen texture pack heeft."""
    return stuk(nr, kaal(blok), (x, y, -.05), (dik, dik, .1), groei=((x, y, -lang / 2), (dik, dik, lang), 3))


def spiraal(armen, straal=.34, slagen=8, per=45):
    """Deeltjes die om de straal heen draaien; armen = [(deeltje-functie, beginhoek)]. Fase #sf loopt van 0 tot en met 7."""
    uit = []
    for k in range(slagen):
        for maak, hoek in armen:
            h = math.radians(per * k + hoek)
            uit.append(f"execute if score #sf wt.tmp matches {k} run " + maak(f"^{num(straal * math.cos(h))} ^{num(straal * math.sin(h))} ^"))
    return uit


def boog(maak, straal, n, y=0.0):
    """Een kring van n plekken om je heen, plat op de grond."""
    return [maak(f"~{num(straal * math.cos(math.tau * k / n))} ~{num(y)} ~{num(straal * math.sin(math.tau * k / n))}") for k in range(n)]


def stoot(naam, n, snel, y=.9):
    """Kring van deeltjes die naar buiten schiet."""
    return [f"particle {naam} ~ ~{y} ~ {num(math.cos(math.tau * k / n))} 0 {num(math.sin(math.tau * k / n))} {snel} 0 force" for k in range(n)]


def teken_nbt(teken, kleur, schaal, vast=True):
    """Een groot gloeiend teken, gecentreerd op zijn plek (nbt zonder tags)."""
    t = [0, -.125 * schaal, 0]
    return f'text:{{text:"{teken}",color:"#{kleur}"}},background:0,{FEL},view_range:3f,{"" if vast else chr(34).join(["billboard:", "center", ","])}{vorm(t, (schaal,) * 3)}'
