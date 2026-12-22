"""Onafhankelijk risicosysteem.

De grenzen hieronder staan vast in de code. Instellingen kunnen ze alleen strenger maken. Medewerkers en taalmodellen krijgen dit onderdeel niet
in handen: ze leveren een voorstel, en de orderafdeling weigert elke order zonder een verse goedkeuring van hier. Er is geen uit-knop.
"""
import hashlib
import hmac
import json
import math
import secrets
import time
from dataclasses import asdict, dataclass, field
from types import MappingProxyType

from . import db

PLAFOND = MappingProxyType({
    "per_trade": .005,        # te kiezen tot dit maximum; STANDAARD hieronder geldt zonder keuze
    "max_per_trade": .005,    # absoluut maximum per trade
    "max_open": .01,          # alle open trades samen
    "max_dag": .02, "max_week": .04, "max_drawdown": .05,
    "koers_oud_s": 30, "spread_keer": 2.5, "marge_deel": .3, "nieuws_minuten": 30, "max_trades_per_dag": 10,
})
STANDAARD = MappingProxyType({"per_trade": .0025})
MINIMUM = {"nieuws_minuten"}         # hier is hoger strenger
_geheim = secrets.token_bytes(32)    # alleen in het geheugen van dit proces
_gebruikt = set()


@dataclass(frozen=True)
class Order:
    rekening: str
    markt: str
    symbool: str
    richting: int
    stop: float
    doel: float
    strategie: str
    sleutel: str              # uniek per strategie, markt en kaars
    risico_deel: float = STANDAARD["per_trade"]


@dataclass
class Toestand:
    """Alles wat de broker nu meldt."""
    verbonden: bool
    demo: bool
    valuta: str = "USD"
    login: str = ""
    balans: float = 0.0
    vermogen: float = 0.0
    vrije_marge: float = 0.0
    handel_toegestaan: bool = False
    bied: float = 0.0
    laat: float = 0.0
    koers_leeftijd: float = 1e9
    spread_normaal: float = 0.0
    contract: dict = field(default_factory=dict)
    posities: list = field(default_factory=list)      # dicts: markt, risico (geld, None = onbekend), eigen
    verlies_per_lot: float = 0.0                       # in rekeningvaluta, bij de stop, met kosten
    marge_per_lot: float = 0.0
    nieuws: list = field(default_factory=list)         # belangrijke berichten binnen het venster
    kalender_vers: bool = True


@dataclass(frozen=True)
class Besluit:
    goed: bool
    lots: float
    risico: float
    redenen: tuple
    controles: tuple
    kenmerk: str = ""
    tot: float = 0.0


def grenzen():
    """De geldende grenzen: het plafond, of strenger als dat is ingesteld. Kapotte of ruimere instellingen tellen niet."""
    eigen = db.lees("risico_grenzen", {}) or {}
    uit = {}
    for k, v in PLAFOND.items():
        w = eigen.get(k, STANDAARD.get(k))
        if isinstance(w, (int, float)) and not isinstance(w, bool) and math.isfinite(w) and w > 0:
            v = max(v, w) if k in MINIMUM else min(v, w)
        uit[k] = v
    uit["per_trade"] = min(uit["per_trade"], uit["max_per_trade"])
    return uit


def stel_in(nieuw):
    for k, v in nieuw.items():
        if k not in PLAFOND:
            raise ValueError("Onbekende grens: " + str(k))
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            raise ValueError("Ongeldige waarde voor " + k)
        if (v < PLAFOND[k]) if k in MINIMUM else (v > PLAFOND[k]):
            raise ValueError(f"Deze grens mag alleen strenger: {'minstens' if k in MINIMUM else 'hoogstens'} " + (f"{PLAFOND[k] * 100:g}%" if PLAFOND[k] < 1 else f"{PLAFOND[k]:g}"))
    db.zet("risico_grenzen", {**(db.lees("risico_grenzen", {}) or {}), **nieuw})
    db.log("risico", "Grenzen aangepast", "gebruiker", **nieuw)


def noodstop(reden, wie="gebruiker"):
    db.zet("noodstop", {"aan": True, "reden": reden, "t": time.time(), "wie": wie})
    db.log("noodstop", "NOODSTOP AAN: " + reden, wie)


def noodstop_uit():
    """Alleen bereikbaar via de knop van de gebruiker. Lost een bereikte drawdown niet op: die blokkeert zelf ook."""
    db.zet("noodstop", {"aan": False, "reden": "", "t": time.time(), "wie": "gebruiker"})
    db.log("noodstop", "Noodstop uit", "gebruiker")


def noodstop_stand():
    try:
        s = db.lees("noodstop", {"aan": False, "reden": ""})
        return s if isinstance(s, dict) and isinstance(s.get("aan"), bool) else {"aan": True, "reden": "Stand van de noodstop is onleesbaar"}
    except Exception as e:                             # niet te lezen = blokkeren
        return {"aan": True, "reden": f"Stand van de noodstop is onleesbaar ({type(e).__name__})"}


def meet(rekening, vermogen, servertijd):
    """Houdt top, dagstart en weekstart bij en geeft de verliezen als deel. Zet zelf de noodstop aan bij de maximale drawdown."""
    if not (isinstance(vermogen, (int, float)) and math.isfinite(vermogen) and vermogen > 0):
        raise ValueError("Vermogen onbekend")
    naam, dag = "meting:" + rekening, int(servertijd // 86400)
    week = (dag + 3) // 7
    m = db.lees(naam) or {"top": vermogen, "dag": dag, "dagstart": vermogen, "week": week, "weekstart": vermogen}
    if dag > m["dag"]:
        m.update(dag=dag, dagstart=vermogen)
    if week > m["week"]:
        m.update(week=week, weekstart=vermogen)
    m["top"] = max(m["top"], vermogen)
    db.zet(naam, m)
    v = {"drawdown": 1 - vermogen / m["top"], "dag": max(0.0, 1 - vermogen / m["dagstart"]), "week": max(0.0, 1 - vermogen / m["weekstart"]), "top": m["top"], "dagstart": m["dagstart"], "weekstart": m["weekstart"]}
    if v["drawdown"] >= grenzen()["max_drawdown"] and not noodstop_stand()["aan"]:
        noodstop(f"Drawdown {v['drawdown']:.1%} op {rekening} heeft de grens bereikt", "Risicosysteem")
    return v


def nieuwe_meting(rekening, vermogen, servertijd):
    """Alleen de gebruiker: begint opnieuw te meten na een bereikte drawdown."""
    dag = int(servertijd // 86400)
    db.zet("meting:" + rekening, {"top": vermogen, "dag": dag, "dagstart": vermogen, "week": (dag + 3) // 7, "weekstart": vermogen})
    db.log("risico", f"Nieuwe meting gestart op {rekening} bij {vermogen:.2f}", "gebruiker")


def keur(o: Order, s: Toestand, servertijd, modus):
    """Loopt alle controles langs. Eén nee is genoeg. De uitkomst is dertig seconden geldig en maar één keer te gebruiken."""
    g, controles = grenzen(), []

    def eis(naam, goed, uitleg=""):
        controles.append((naam, bool(goed), str(uitleg)))
        return bool(goed)

    n = noodstop_stand()
    eis("Noodstop uit", not n["aan"], n["reden"])
    eis("Stand is demo", modus == "demo", "Alleen analyse staat aan" if modus == "analyse" else modus)
    eis("Rekening is papier of demo", s.demo is True and (o.rekening == "papier" or o.rekening.startswith("mt5demo:")), o.rekening)
    eis("Verbinding werkt", s.verbonden is True)
    eis("Handel toegestaan door broker", s.handel_toegestaan is True)
    getallen = [s.vermogen, s.vrije_marge, s.bied, s.laat, o.stop, o.doel, s.verlies_per_lot, s.marge_per_lot, s.spread_normaal, o.risico_deel]
    heel = eis("Alle getallen zijn bekend", all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x > 0 for x in getallen))
    eis("Koers is vers", 0 <= s.koers_leeftijd <= g["koers_oud_s"], f"{s.koers_leeftijd:.0f} s oud" if s.koers_leeftijd < 1e8 else "GEEN DATA")
    eis("Agenda is bijgewerkt", s.kalender_vers)
    eis("Geen belangrijk nieuws", not s.nieuws, "; ".join(map(str, s.nieuws[:3])))
    lots = geld = 0.0
    if heel and o.richting in (1, -1):
        instap = s.laat if o.richting > 0 else s.bied
        spread = s.laat - s.bied
        eis("Spread is normaal", 0 <= spread <= g["spread_keer"] * s.spread_normaal, f"{spread:.5g} tegen normaal {s.spread_normaal:.5g}")
        eis("Stop-loss aan de goede kant", (instap - o.stop) * o.richting > 0)
        eis("Doel aan de goede kant", (o.doel - instap) * o.richting > 0)
        minimaal = float(s.contract.get("min_afstand", 0))
        eis("Stop ver genoeg volgens broker", abs(instap - o.stop) >= max(minimaal, 2 * spread), f"minimaal {max(minimaal, 2 * spread):.5g}")
        try:
            v = meet(o.rekening, s.vermogen, servertijd)
        except ValueError as e:
            v = None
            eis("Verlies is te meten", False, e)
        onbekend = [p for p in s.posities if p.get("risico") is None]
        eis("Elke open trade heeft een stop", not onbekend, f"{len(onbekend)} zonder bekend risico")
        open_ = sum(max(0.0, p["risico"]) for p in s.posities if p.get("risico") is not None)
        eis("Nog geen trade in deze markt", not any(p.get("markt") == o.markt for p in s.posities))
        eis("Order is niet dubbel", not db.rij("SELECT 1 x FROM orders WHERE sleutel=?", o.sleutel))
        # alles van de laatste minuut dat nog niet aan de positielijst te zien is
        eis("Geen order onderweg", not db.rij("SELECT 1 x FROM orders WHERE markt=? AND rekening=? AND status='onderweg'", o.markt, o.rekening))
        vandaag = db.rij("SELECT COUNT(*) n FROM orders WHERE rekening=? AND t>=? AND status NOT IN ('geweigerd')", o.rekening, time.time() - 86400)["n"]
        eis("Niet te veel trades in 24 uur", vandaag < g["max_trades_per_dag"], f"{vandaag} van {g['max_trades_per_dag']:g}")
        eis("Risico per trade", 0 < o.risico_deel <= g["per_trade"], f"{o.risico_deel:.2%}, grens {g['per_trade']:.2%}")
        c = s.contract
        stap, laagst, hoogst = (float(c.get(k, 0)) for k in ("lot_stap", "lot_min", "lot_max"))
        if eis("Contractgegevens bekend", min(stap, laagst, hoogst) > 0) and v:
            budget = min(o.risico_deel, g["per_trade"]) * min(s.vermogen, s.balans or s.vermogen)
            lots = min(budget / s.verlies_per_lot, g["marge_deel"] * s.vrije_marge / s.marge_per_lot, hoogst)
            lots = round(math.floor(lots / stap + 1e-9) * stap, 8)
            geld = lots * s.verlies_per_lot
            eis("Groot genoeg voor de kleinste lot", lots >= laagst, f"{lots:g} lot, minimaal {laagst:g}")
            eis("Open risico samen", open_ + geld <= g["max_open"] * s.vermogen * (1 + 1e-9), f"{(open_ + geld) / s.vermogen:.2%}, grens {g['max_open']:.2%}")
            # ook als alles wat open staat op de stop gaat, blijven de grenzen heel
            slecht = s.vermogen - open_ - geld
            for naam, begin, grens in (("Dagverlies", v["dagstart"], g["max_dag"]), ("Weekverlies", v["weekstart"], g["max_week"]), ("Drawdown", v["top"], g["max_drawdown"])):
                eis(naam + " blijft binnen de grens", 1 - slecht / begin <= grens, f"slechtst {1 - slecht / begin:.2%}, grens {grens:.2%}")
            eis("Geen drawdown-stop", v["drawdown"] < g["max_drawdown"], f"{v['drawdown']:.2%}")
    else:
        eis("Richting is koop of verkoop", o.richting in (1, -1))
    goed = all(c[1] for c in controles) and lots > 0
    redenen = tuple(f"{c[0]}: nee" + (f" ({c[2]})" if c[2] else "") for c in controles if not c[1])
    tot = time.time() + 30
    b = Besluit(goed, lots if goed else 0.0, geld if goed else 0.0, redenen, tuple(controles), "", tot)
    return Besluit(**{**b.__dict__, "kenmerk": _teken(o, b)}) if goed else b


def _teken(o, b):
    return hmac.new(_geheim, json.dumps([asdict(o), b.lots, b.risico, b.tot], sort_keys=True).encode(), hashlib.sha256).hexdigest()


def verzilver(o: Order, b: Besluit):
    """De orderafdeling roept dit aan vlak voor het versturen. Klopt er iets niet, dan gaat er geen order uit."""
    if not (isinstance(b, Besluit) and b.goed and b.lots > 0 and b.kenmerk and hmac.compare_digest(b.kenmerk, _teken(o, b))):
        raise PermissionError("Geen geldige goedkeuring van het risicosysteem")
    if time.time() > b.tot:
        raise PermissionError("Goedkeuring is verlopen")
    if b.kenmerk in _gebruikt:
        raise PermissionError("Goedkeuring is al gebruikt")
    if noodstop_stand()["aan"]:
        raise PermissionError("Noodstop staat aan")
    _gebruikt.add(b.kenmerk)
