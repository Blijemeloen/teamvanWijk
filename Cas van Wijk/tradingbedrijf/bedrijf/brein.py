"""Kennisbank. Houdt vijf dingen uit elkaar: opgeslagen informatie, teruggevonden informatie, getrainde modellen, bewezen onderzoek en hypotheses.

Opslaan is geen training: het taalmodel verandert er niet van.
"""
import hashlib
import json
import re
import time

import numpy as np

from . import bronnen, db, instellingen as inst, taalmodel

SOORTEN = {"informatie": "Opgeslagen informatie", "onderzoek": "Eigen onderzoeksresultaat", "hypothese": "Onbewezen hypothese"}
HOUDBAAR = {"informatie": 30 * 86400, "onderzoek": 365 * 86400, "hypothese": 180 * 86400}


def _vinger(titel):
    return hashlib.sha256(re.sub(r"\W+", " ", titel.lower()).strip().encode()).hexdigest()


def bewaar(titel, tekst, bron, gepubliceerd=None, soort="informatie", stand="nieuw"):
    """Geeft het nummer, of None als het er al staat. Zonder bron of datum blijft iets altijd ongecontroleerd."""
    if soort not in SOORTEN or not titel or not bron:
        raise ValueError("Kennis heeft een titel, bron en bekende soort nodig")
    titel, tekst = bronnen.schoon(titel, 300), bronnen.schoon(tekst, 6000)
    if db.rij("SELECT id FROM kennis WHERE vinger=?", _vinger(titel)):
        return None
    if not gepubliceerd:
        stand = "nieuw"
    return db.doe("INSERT INTO kennis(vinger,titel,tekst,bron,gepubliceerd,opgeslagen,soort,stand) VALUES(?,?,?,?,?,?,?,?)", _vinger(titel), titel, tekst, bron, gepubliceerd, time.time(), soort, stand)


def zoek(vraag, n=6, alleen_gecontroleerd=False):
    """Woorden zoeken, aangevuld met betekenis als het zoekmodel er is."""
    w = [x for x in re.findall(r"\w{3,}", vraag.lower())][:12]
    filter_ = "AND k.stand='gecontroleerd'" if alleen_gecontroleerd else "AND k.stand!='verouderd'"
    r = db.rijen(f"SELECT k.id,k.titel,k.tekst,k.bron,k.gepubliceerd,k.soort,k.stand FROM kennis_zoek z JOIN kennis k ON k.id=z.rowid WHERE kennis_zoek MATCH ? {filter_} ORDER BY rank LIMIT ?", " OR ".join(f'"{x}"' for x in w), n) if w else []
    v = db.rijen(f"SELECT k.id,k.titel,k.tekst,k.bron,k.gepubliceerd,k.soort,k.stand,k.vector FROM kennis k WHERE k.vector IS NOT NULL {filter_}")
    if v and (q := taalmodel.vector([vraag])) is not None:
        s = np.stack([np.frombuffer(x["vector"], "float32") for x in v]) @ q[0]
        for i in np.argsort(-s)[:n]:
            if s[i] > .6 and all(x["id"] != v[i]["id"] for x in r):
                r.append({k: w for k, w in v[i].items() if k != "vector"})
    return r[:n]


def controleer():
    """Nieuwe kennis telt pas mee na controle: een officiële bron met datum, of twee verschillende bronnen over hetzelfde."""
    nieuw = db.rijen("SELECT id,titel,bron,gepubliceerd FROM kennis WHERE stand='nieuw' AND soort='informatie' AND gepubliceerd IS NOT NULL")
    rest = db.rijen("SELECT id,titel,bron FROM kennis WHERE soort='informatie' AND opgeslagen>?", time.time() - 5 * 86400)
    w = {x["id"]: set(re.findall(r"[a-z]{4,}", x["titel"].lower())) for x in rest + nieuw}
    n = 0
    for x in nieuw:
        ok = x["bron"] in bronnen.NIEUWS and bronnen.NIEUWS[x["bron"]][1]
        ok = ok or any(y["bron"] != x["bron"] and len(w[x["id"]] & w[y["id"]]) >= 4 for y in rest)
        if ok:
            db.doe("UPDATE kennis SET stand='gecontroleerd' WHERE id=?", x["id"])
            n += 1
    return n


def tegenspraak():
    """Zelfde markt, zelfde twee dagen, tegengestelde kop. Wordt gemeld, niet weggepoetst."""
    r = db.rijen("SELECT id,titel,opgeslagen FROM kennis WHERE soort='informatie' AND opgeslagen>?", time.time() - 2 * 86400)
    n = 0
    for m, p in bronnen.WOORDEN.items():
        x = [(k["id"], bronnen.toon(k["titel"]), k["titel"]) for k in r if re.search(p, k["titel"], re.I)]
        for a in [k for k in x if k[1] > 0][:5]:
            for b in [k for k in x if k[1] < 0][:5]:
                if not db.rij("SELECT 1 x FROM conflicten WHERE a=? AND b=?", a[0], b[0]):
                    db.doe("INSERT INTO conflicten(t,a,b,uitleg) VALUES(?,?,?,?)", time.time(), a[0], b[0], f"{m}: “{a[2][:110]}” tegenover “{b[2][:110]}”")
                    n += 1
    return n


def onderhoud():
    """Nieuws opslaan, dubbel weglaten, controleren, tegenspraak zoeken, oud markeren en vectoren maken."""
    d, _, _ = bronnen.gegevens("nieuws")
    n = sum(1 for x in d or [] if x["t"] and time.time() - x["t"] < 7 * 86400 and bewaar(x["titel"], x["tekst"], x["bron"], time.strftime("%Y-%m-%d", time.gmtime(x["t"]))))
    g, t = controleer(), tegenspraak()
    oud = 0
    for s, h in HOUDBAAR.items():
        oud += len(db.rijen("SELECT id FROM kennis WHERE soort=? AND stand!='verouderd' AND opgeslagen<?", s, time.time() - h))
        db.doe("UPDATE kennis SET stand='verouderd' WHERE soort=? AND opgeslagen<?", s, time.time() - h)
    rest = db.rijen("SELECT id,titel,tekst FROM kennis WHERE vector IS NULL AND stand!='verouderd' ORDER BY id DESC LIMIT 32")
    v = taalmodel.vector([x["titel"] + ". " + x["tekst"] for x in rest]) if rest else None
    if v is not None:
        for x, y in zip(rest, v):
            db.doe("UPDATE kennis SET vector=? WHERE id=?", y.tobytes(), x["id"])
    return {"nieuw": n, "gecontroleerd": g, "tegenspraak": t, "verouderd": oud, "vectoren": 0 if v is None else len(v)}


def leer_onderzoek():
    """Zet de uitkomst van elk onderzoek als kennis weg. Alleen een goedgekeurde strategie heet bewezen; een kandidaat blijft een hypothese."""
    n = 0
    for x in db.rijen("SELECT strategie,markt,oordeel,rapport,t FROM onderzoek"):
        r = json.loads(x["rapport"])
        titel = f"Onderzoek {x['strategie']} op {x['markt']}: {x['oordeel'].lower()}"
        v, mis = r["validatie"], [k for k, g in r["eisen"].items() if not g]
        tekst = f"{r['varianten']} instellingen getest, {v['trades']} trades in de validatie, verwachting {v.get('expectancy_R', 0):+.3f}R. " + (f"Gezakt voor: {', '.join(mis)}." if mis else f"Eindtest: {r['eindtest'].get('expectancy_R', 0):+.3f}R over {r['eindtest']['trades']} trades.")
        n += bool(bewaar(titel, tekst, "Eigen backtest", time.strftime("%Y-%m-%d", time.gmtime(x["t"])), "hypothese" if x["oordeel"] == "KANDIDAAT" else "onderzoek", "gecontroleerd"))
    return n


def startkennis():
    """Eerder bewezen resultaten van het kantoor en uitleg uit de meegeleverde lijst."""
    pad = inst.BASIS / "resultaten" / "startkennis.json"
    return sum(bool(bewaar(x["titel"], x["tekst"], x["bron"], x["datum"], x["soort"], "gecontroleerd")) for x in json.loads(pad.read_text(encoding="utf-8"))) if pad.exists() else 0


def modellen():
    """Modellen die echt getraind zijn, met bewijs van de training."""
    uit = []
    for x in db.rijen("SELECT markt,t,rapport FROM onderzoek WHERE strategie='ml_gbm'"):
        r = json.loads(x["rapport"])
        k = r["ml"]["rondes"]
        uit.append({"naam": f"{r['ml']['model']} {x['markt']}", "t": x["t"], "trainingen": len(k), "voorbeelden": k[-1]["getraind_op"], "goed_buiten_training": round(float(np.mean([y["goed_buiten_training"] for y in k])) * 100, 1), "vingerafdruk": r["ml"]["vingerafdruk"]})
    return uit


def overzicht():
    t = {(x["soort"], x["stand"]): x["n"] for x in db.rijen("SELECT soort,stand,COUNT(*) n FROM kennis GROUP BY soort,stand")}
    som = lambda s: sum(n for (a, _), n in t.items() if a == s)
    return {"informatie": som("informatie"), "gecontroleerd": sum(n for (_, s), n in t.items() if s == "gecontroleerd"), "onderzoek": som("onderzoek"), "hypothese": som("hypothese"), "verouderd": sum(n for (_, s), n in t.items() if s == "verouderd"),
            "modellen": modellen(), "conflicten": db.rijen("SELECT t,uitleg FROM conflicten ORDER BY id DESC LIMIT 20"), "vectoren": db.rij("SELECT COUNT(*) n FROM kennis WHERE vector IS NOT NULL")["n"]}
