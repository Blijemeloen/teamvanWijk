"""Orderafdeling: papier of MT5-demo. Voor live handel bestaat hier geen code. Elke order gaat eerst langs het risicosysteem."""
import json
import time

from . import data, db, risico
from .markten import MARKTEN
from .mt5 import NietVerbonden

MODI = ("analyse", "demo")
PAPIER_START = (10_000, 25_000, 50_000, 100_000)


def modus():
    m = db.lees("modus", "analyse")
    return m if m in MODI else "analyse"


def rekening():
    """'papier', of 'mt5demo:<login>' als de gebruiker die demorekening zelf heeft vrijgegeven."""
    r = db.lees("rekening", "papier")
    return r if isinstance(r, str) and (r == "papier" or r.startswith("mt5demo:")) else "papier"


def papier_start():
    b = db.lees("papier_start", PAPIER_START[0])
    return b if b in PAPIER_START else PAPIER_START[0]


def zet_papier_start(b):
    if b not in PAPIER_START:
        raise ValueError("Kies 10.000, 25.000, 50.000 of 100.000")
    if db.rij("SELECT 1 x FROM orders WHERE rekening='papier' AND status!='geweigerd'"):
        raise ValueError("Er zijn al papieren trades. Het startbedrag staat vast")
    db.zet("papier_start", b)
    db.doe("DELETE FROM stand WHERE naam='meting:papier'")
    db.log("instelling", f"Papieren rekening begint met {b}", "gebruiker")


def zet_modus(m, mt5=None, rek="papier", login=""):
    if m == "live":
        db.log("geblokkeerd", "Poging om live handel aan te zetten is geweigerd", "gebruiker")
        raise PermissionError("Live handel is vergrendeld en zit niet in dit programma")
    if m not in MODI:
        raise ValueError("Onbekende stand")
    doel = "papier"
    if m == "demo" and rek == "mt5demo":
        a = mt5.rekening()
        if not a["demo"]:
            db.log("geblokkeerd", f"Rekening is van het type '{a['soort']}'", "Risicosysteem")
            raise PermissionError(f"Geweigerd: MetaTrader meldt een rekening van het type '{a['soort']}'")
        if str(login) != a["login"]:
            raise PermissionError("Het nummer komt niet overeen met de rekening die nu is ingelogd")
        if any(not p["eigen"] for p in mt5.posities()):
            raise PermissionError("Op deze demo staan trades van een ander programma. Gebruik een aparte demorekening")
        doel = "mt5demo:" + a["login"]
    db.zet("rekening", doel)
    db.zet("modus", m)
    db.log("stand", f"Stand is nu {m} op {doel.split(':')[0]}", "gebruiker")


class Papier:
    """Rekent met echte live koersen en contractgegevens uit MT5. Zonder MT5 staat het stil."""

    def __init__(self, mt5):
        self.mt5 = mt5

    def balans(self):
        return float(papier_start()) + (db.rij("SELECT COALESCE(SUM(resultaat),0) s FROM orders WHERE rekening='papier' AND status='gesloten'")["s"])

    def _winst(self, o, prijs):
        c = json.loads(o["contract"])
        x = (prijs - o["instap"]) * o["richting"]
        return x / c["tick"] * (c["tickwaarde"] if x < 0 else c["tickwaarde_winst"]) * o["lots"] - c.get("commissie", 0) * o["lots"]

    def posities(self):
        uit = []
        for o in db.rijen("SELECT * FROM orders WHERE rekening='papier' AND status='open'"):
            try:
                k = self.mt5.koers(o["markt"])
            except NietVerbonden:
                k = None
            p = (k["bied"] if o["richting"] > 0 else k["laat"]) if k else None
            uit.append({"id": o["id"], "ticket": o["ticket"], "markt": o["markt"], "symbool": o["symbool"], "richting": o["richting"], "lots": o["lots"], "instap": o["instap"], "stop": o["stop"], "doel": o["doel"],
                        "koers": p, "winst": self._winst(o, p) if p else None, "t": o["t"], "eigen": True, "risico": o["risico"], "opmerking": o["strategie"]})
        return uit

    def rekening(self):
        p = self.posities()
        if any(x["winst"] is None for x in p):
            raise NietVerbonden("Geen live koers voor een open papieren trade")
        b = self.balans()
        v = b + sum(x["winst"] for x in p)
        marge = sum((db.lees(f"marge:{x['ticket']}", 0) or 0) for x in p)
        return {"login": "papier", "server": "", "broker": "Papier (dit programma)", "valuta": self.mt5.rekening()["valuta"], "balans": b, "vermogen": v, "vrije_marge": v - marge, "marge": marge,
                "hefboom": None, "winst_open": v - b, "soort": "papier", "demo": True, "handel_toegestaan": True}

    def bewaak(self):
        """Stop, doel en tijd. Kijkt ook naar de M1-kaarsen sinds de vorige keer, zodat een stop tijdens een storing meetelt."""
        for o in db.rijen("SELECT * FROM orders WHERE rekening='papier' AND status='open'"):
            m, k = o["markt"], self.mt5.koers(o["markt"])
            if not k:
                continue
            vorige = db.lees(f"gezien:{o['ticket']}", o["contract"] and json.loads(o["contract"])["server_t"])
            r, spread = self.mt5.kaarsen(m, "M1", min(5000, max(3, int((data.server_nu() - vorige) / 60) + 3))), k["spread"]
            uit = None
            if r is not None:
                for q in r[r.t >= vorige - vorige % 60 + 60].itertuples():
                    e = 0 if o["richting"] > 0 else max(spread, q.spread)
                    if (q.l <= o["stop"]) if o["richting"] > 0 else (q.h + e >= o["stop"]):
                        uit = (min(o["stop"], q.o) if o["richting"] > 0 else max(o["stop"], q.o + e), "stop")
                    elif (q.h >= o["doel"]) if o["richting"] > 0 else (q.l + e <= o["doel"]):
                        uit = (o["doel"], "doel")
                    if uit:
                        break
                    db.zet(f"gezien:{o['ticket']}", int(q.t))
            p = k["bied"] if o["richting"] > 0 else k["laat"]
            if not uit and (p - o["stop"]) * o["richting"] <= 0:
                uit = (p, "stop")
            if not uit and (p - o["doel"]) * o["richting"] >= 0:
                uit = (o["doel"], "doel")
            if not uit and time.time() >= o["max_tot"] and k["leeftijd"] < 60:
                uit = (p, "tijd")
            if uit:
                self._boek(o, *uit)

    def _boek(self, o, prijs, reden):
        w = self._winst(o, prijs)
        db.doe("UPDATE orders SET status='gesloten', sluit_t=?, sluitprijs=?, resultaat=?, evaluatie=? WHERE id=? AND status='open'", time.time(), prijs, w, json.dumps({"reden": reden}), o["id"])
        db.log("order", f"{o['markt']} gesloten op {reden}: {w:+.2f}", "Order execution specialist", order=o["id"])

    def sluit(self, id_):
        o = db.rij("SELECT * FROM orders WHERE id=? AND rekening='papier' AND status='open'", id_)
        k = o and self.mt5.koers(o["markt"])
        if not k:
            raise NietVerbonden("Geen koers om op te sluiten")
        self._boek(o, k["bied"] if o["richting"] > 0 else k["laat"], "hand")


class Orderafdeling:
    def __init__(self, mt5, nieuws=lambda markt: ([], True)):
        self.mt5, self.papier, self.nieuws = mt5, Papier(mt5), nieuws

    def rekening(self):
        return self.papier.rekening() if rekening() == "papier" else self.mt5.rekening()

    def posities(self):
        return self.papier.posities() if rekening() == "papier" else self.mt5.posities()

    def toestand(self, markt, richting, stop):
        s = risico.Toestand(verbonden=False, demo=False)
        stop = stop if isinstance(stop, (int, float)) else 0.0
        try:
            a, k, c, p = self.rekening(), self.mt5.koers(markt), self.mt5.contract(markt), self.posities()
            if not k:
                return s
            r = self.mt5.kaarsen(markt, "M5", 300)
            instap = k["laat"] if richting > 0 else k["bied"]
            m = MARKTEN[markt]
            extra = (2 * m.slip + m.commissie) / c["tick"] * c["tickwaarde"]
            return risico.Toestand(verbonden=True, demo=a["demo"] and (rekening() == "papier" or rekening() == "mt5demo:" + a["login"]), valuta=a["valuta"], login=a["login"], balans=a["balans"], vermogen=a["vermogen"],
                                   vrije_marge=a["vrije_marge"], handel_toegestaan=a["handel_toegestaan"] and c["volledig"], bied=k["bied"], laat=k["laat"], koers_leeftijd=k["leeftijd"],
                                   spread_normaal=max(float(r.spread.median()), c["punt"]) if r is not None else 0.0, contract=c, posities=p, verlies_per_lot=self.mt5.verlies_per_lot(markt, richting, instap, stop) + extra,
                                   marge_per_lot=self.mt5.marge_per_lot(markt, richting, instap), nieuws=self.nieuws(markt)[0], kalender_vers=self.nieuws(markt)[1])
        except NietVerbonden:
            return s

    def keur(self, o):
        return risico.keur(o, self.toestand(o.markt, o.richting, o.stop), data.server_nu(), modus())

    def plaats(self, o, besluit, uren, voorstel=None):
        """Verstuurt een goedgekeurde order. Schrijft eerst op dat hij onderweg is, zodat een storing nooit tot een tweede order leidt."""
        risico.verzilver(o, besluit)
        if modus() != "demo" or o.rekening != rekening():
            raise PermissionError("Stand of rekening is intussen veranderd")
        k, c = self.mt5.koers(o.markt), self.mt5.contract(o.markt)
        m = MARKTEN[o.markt]
        c.update(commissie=m.commissie / c["tick"] * c["tickwaarde"], server_t=data.server_nu())
        prijs = k["laat"] + m.slip if o.richting > 0 else k["bied"] - m.slip
        id_ = db.doe("INSERT INTO orders(sleutel,t,rekening,markt,symbool,richting,lots,instap,stop,doel,risico,status,strategie,voorstel,contract,max_tot) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     o.sleutel, time.time(), o.rekening, o.markt, o.symbool, o.richting, besluit.lots, prijs, o.stop, o.doel, besluit.risico, "onderweg", o.strategie, voorstel, json.dumps(c), time.time() + uren * 3600)
        if o.rekening == "papier":
            r = {"status": "open", "ticket": f"P{id_}", "prijs": prijs, "lots": besluit.lots, "tekst": ""}
            db.zet(f"marge:P{id_}", besluit.lots * self.mt5.marge_per_lot(o.markt, o.richting, prijs))
        else:
            try:
                r = self.mt5.open(o.markt, o.richting, besluit.lots, o.stop, o.doel, o.rekening.split(":")[1])
            except (PermissionError, RuntimeError, NietVerbonden) as e:
                r = {"status": "geweigerd", "tekst": str(e)}
        db.doe("UPDATE orders SET status=?, ticket=?, instap=COALESCE(?,instap), lots=COALESCE(?,lots), evaluatie=? WHERE id=?", r["status"], r.get("ticket"), r.get("prijs") or None, r.get("lots") or None, json.dumps({"broker": r["tekst"]}), id_)
        db.log("order", f"{o.markt} {'koop' if o.richting > 0 else 'verkoop'} {besluit.lots:g} lot: {r['status']} {r['tekst']}".strip(), "Order execution specialist", order=id_)
        return {**r, "id": id_}

    def sluit(self, id_):
        o = db.rij("SELECT * FROM orders WHERE id=? AND status='open'", id_)
        if not o:
            raise ValueError("Deze trade staat niet meer open")
        if o["rekening"] == "papier":
            return self.papier.sluit(id_)
        r = self.mt5.sluit(o["ticket"], o["rekening"].split(":")[1])
        db.log("order", f"{o['markt']} sluiten: {r['status']} {r.get('tekst', '')}".strip(), "Order execution specialist", order=id_)

    def bewaak(self):
        """Loopt mee in de achtergrond: meet verlies, sluit op tijd, haalt uitkomsten op en herstelt orders met een onbekende afloop."""
        a = self.rekening()
        stand = risico.meet(rekening(), a["vermogen"], data.server_nu())
        self.papier.bewaak()
        rek = rekening()
        if rek != "papier" and a["login"] == rek.split(":")[1]:
            self._mt5_bij(rek)
        if stand["drawdown"] >= risico.grenzen()["max_drawdown"]:
            for o in db.rijen("SELECT id FROM orders WHERE status='open' AND rekening=?", rek):
                try:
                    self.sluit(o["id"])
                except Exception as e:
                    db.fout("Order execution specialist", "sluiten", e)
        return stand

    def _mt5_bij(self, rek):
        open_, dicht = {p["ticket"]: p for p in self.mt5.posities() if p["eigen"]}, None
        for o in db.rijen("SELECT * FROM orders WHERE rekening=? AND status IN ('open','onderweg','onbekend')", rek):
            if o["status"] != "open":
                p = next((p for p in open_.values() if p["markt"] == o["markt"] and p["richting"] == o["richting"]), None)
                if p:
                    db.doe("UPDATE orders SET status='open', ticket=?, instap=?, lots=? WHERE id=?", p["ticket"], p["instap"], p["lots"], o["id"])
                elif time.time() - o["t"] > 120:
                    db.doe("UPDATE orders SET status='geweigerd' WHERE id=?", o["id"])
                continue
            if o["ticket"] in open_:
                if time.time() >= o["max_tot"]:
                    self.sluit(o["id"])
                continue
            dicht = dicht if dicht is not None else self.mt5.historie(60)
            d = [x for x in dicht if x["positie"] == o["ticket"]]
            uit = [x for x in d if x["soort"] == "uit"]
            if uit:
                w = sum(x["winst"] for x in d)
                db.doe("UPDATE orders SET status='gesloten', sluit_t=?, sluitprijs=?, resultaat=?, evaluatie=? WHERE id=?", time.time(), uit[-1]["prijs"], w, json.dumps({"reden": uit[-1]["opmerking"] or "broker"}), o["id"])
                db.log("order", f"{o['markt']} gesloten door de broker: {w:+.2f}", "Order execution specialist", order=o["id"])
