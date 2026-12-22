"""Centrale server: API, live verbinding en het dashboard. Luistert alleen op deze computer, tenzij de telefoon is aangezet."""
import asyncio
import hmac
import ipaddress
import json
import secrets
import socket
import threading
import time
from contextlib import asynccontextmanager

import numpy as np
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from . import VERSIE, analyse, brein, bronnen, data, db, instellingen as inst, koppeling, medewerkers as M, onderzoek, opleiding, procedure, risico, taalmodel, uitvoering
from .markten import MARKTEN, MINUTEN
from .motor import EenProces, Motor, eerste_keer, opties, zet_opties

WEB = inst.BASIS / "web" / "dist"
TELEFOON_MAG = {"/api/noodstop", "/api/analyse"}
schermen, lus, motor = set(), None, None


def meld(soort, gegevens):
    if lus and schermen:
        t = json.dumps({"soort": soort, "data": gegevens}, default=str)
        for q in list(schermen):
            lus.call_soon_threadsafe(lambda q=q: q.full() or q.put_nowait(t))


@asynccontextmanager
async def leven(app):
    global lus, motor
    lus = asyncio.get_running_loop()
    eerste_keer()
    motor = getattr(app.state, "motor", None) or Motor()
    motor.melden = meld
    M.luister.append(meld)
    motor.start()
    yield
    motor.stop()


app = FastAPI(title="Team van Wijk", version=VERSIE, lifespan=leven, docs_url=None, redoc_url=None, openapi_url=None)


def _host(h):
    h = (h or "").rsplit(":", 1)[0].strip("[]").lower()
    if h in ("127.0.0.1", "localhost"):
        return "pc"
    try:
        a = ipaddress.ip_address(h)
        return "net" if a.is_private or a in ipaddress.ip_network("100.64.0.0/10") else None
    except ValueError:
        return "net" if h.endswith(".ts.net") else None


def telefoon_sleutel():
    s = db.lees("telefoon_sleutel")
    if not s:
        s = secrets.token_urlsafe(24)
        db.zet("telefoon_sleutel", s)
    return s


def _mag(c, pad, schrijven=False):
    """Deze computer mag alles. Een telefoon heeft de sleutel nodig en mag alleen kijken, analyseren en de noodstop gebruiken."""
    soort = _host(c.headers.get("host"))
    lokaal = c.client and c.client.host in ("127.0.0.1", "::1", "testclient")
    o = c.headers.get("origin")
    if not soort or (o and o.split("://", 1)[-1] != c.headers.get("host")):
        return False
    if soort == "pc":
        return bool(lokaal)
    return opties()["telefoon"] and hmac.compare_digest(c.cookies.get("tvw", ""), telefoon_sleutel()) and (not schrijven or pad in TELEFOON_MAG)


@app.middleware("http")
async def bewaker(r: Request, volgende):
    if (k := r.query_params.get("sleutel")) and r.url.path == "/" and opties()["telefoon"] and hmac.compare_digest(k.encode(), telefoon_sleutel().encode()):
        a = RedirectResponse("/", 303)
        a.set_cookie("tvw", k, max_age=90 * 86400, httponly=True, samesite="strict")
        return a
    schrijven = r.method not in ("GET", "HEAD")
    if not _mag(r, r.url.path, schrijven) or (schrijven and r.headers.get("x-tvw") != "1"):
        return JSONResponse({"detail": "Geen toegang"}, 403)
    a = await volgende(r)
    a.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store" if r.url.path.startswith("/api") else "no-cache",
                      "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' ws: wss:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"})
    return a


@app.exception_handler(ValueError)
@app.exception_handler(PermissionError)
@app.exception_handler(uitvoering.NietVerbonden)
async def fout(_, e):
    return JSONResponse({"detail": str(e)}, 403 if isinstance(e, PermissionError) else 503 if isinstance(e, uitvoering.NietVerbonden) else 400)


@app.websocket("/ws")
async def ws(w: WebSocket):
    if not _mag(w, "/ws"):
        return await w.close(1008)
    await w.accept()
    q = asyncio.Queue(200)
    schermen.add(q)

    async def lees():
        while True:
            await w.receive_text()
    lezer = asyncio.create_task(lees())
    try:
        while not lezer.done():
            try:
                await w.send_text(await asyncio.wait_for(q.get(), 5))
            except asyncio.TimeoutError:
                await w.send_text('{"soort":"klop"}')
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        schermen.discard(q)
        lezer.cancel()


# --- lezen
@app.get("/api/stand")
def stand():
    t = taalmodel.stand()
    leeft = motor.mt5.leeft()
    b = {k: {"t": bronnen.gegevens(k)[1], "fout": bronnen.gegevens(k)[2]} for k in bronnen.TAKEN}
    broker = motor.mt5.rekening() if leeft else None
    return {"versie": VERSIE, "nu": time.time(), "servertijd": data.server_nu(), "sessie": analyse.sessie(data.server_nu()), "modus": uitvoering.modus(), "rekening": uitvoering.rekening().split(":")[0], "mt5": {"verbonden": leeft, "reden": motor.mt5.reden, "account": broker, "symbolen": motor.mt5.namen if leeft else {}},
            "taalmodel": t, "account": motor.rekening, "meting": motor.meting, "noodstop": risico.noodstop_stand(), "bronnen": b, "opties": opties(), "fouten": {k: v[0] for k, v in motor.fouten.items()}, "laatst": motor.laatst,
            "besluiten": db.rijen("SELECT id,t,markt,besluit,reden FROM voorstellen ORDER BY id DESC LIMIT 8"), "log": db.rijen("SELECT t,soort,wie,tekst FROM logboek ORDER BY id DESC LIMIT 12"), "open": len(motor.posities), "onderzoek": {x["oordeel"]: x["n"] for x in db.rijen("SELECT oordeel,COUNT(*) n FROM onderzoek GROUP BY oordeel")}}


@app.get("/api/medewerkers")
def medewerkers():
    return M.overzicht()


@app.get("/api/medewerkers/{wie}")
def medewerker(wie: str):
    if wie not in M.TEAM:
        raise HTTPException(404, "Onbekende medewerker")
    return M.dossier(wie)


@app.get("/api/markten")
def markten():
    l = {x["markt"]: x for x in db.rijen("SELECT markt,MAX(id) id,t,besluit,reden FROM voorstellen GROUP BY markt")}
    uit = []
    for k, m in MARKTEN.items():
        b = data.basis(k)
        uit.append({"markt": k, "soort": m.soort, "symbool": motor.mt5.namen.get(k) if motor.koersen else None, "koers": motor.koersen.get(k), "historie_tot": int(b.t.iat[-1]) if b is not None else None, "historie_bron": m.bron if b is not None else None, "laatste": l.get(k)})
    return uit


def _markt(markt, tf="H1"):
    if markt not in MARKTEN or tf not in MINUTEN:
        raise HTTPException(404, "Onbekende markt of tijdframe")


@app.get("/api/kaarsen")
def kaarsen(markt: str, tf: str = "H1", n: int = 300):
    _markt(markt, tf)
    n = max(50, min(n, 1000))
    d, bron = procedure.koersen(motor.mt5, markt, tf, n + 250)
    if d is None:
        return {"bron": "GEEN DATA", "kaarsen": []}
    from . import indicatoren as I
    lo, _, hi = I.bollinger(d.c)
    extra = {"ema20": I.ema(d.c, 20), "ema50": I.ema(d.c, 50), "ema200": I.ema(d.c, 200), "vwap": I.vwap(d), "bb_laag": lo, "bb_hoog": hi, "rsi": I.rsi(d.c)}
    rond = lambda v: [None if x != x else round(float(x), 6) for x in v[-n:]]
    return {"bron": bron, "kaarsen": [[int(r.t), r.o, r.h, r.l, r.c, r.v] for r in d.iloc[-n:].itertuples()], "lijnen": {a: rond(b) for a, b in extra.items()}, "analyse": analyse.tijdframe(d, 5 if MARKTEN[markt].soort == "valuta" else 2)}


@app.get("/api/correlaties")
def correlaties():
    return analyse.correlaties({m: procedure.koersen(motor.mt5, m, "D1", 90)[0] for m in MARKTEN})


@app.get("/api/voorstellen")
def voorstellen(markt: str = "", alleen_handel: bool = False):
    return db.rijen("SELECT id,t,markt,besluit,reden FROM voorstellen WHERE (?='' OR markt=?) AND (?=0 OR besluit!='NO TRADE') ORDER BY id DESC LIMIT 200", markt, markt, int(alleen_handel))


@app.get("/api/voorstellen/{id_}")
def voorstel(id_: int):
    v = db.rij("SELECT * FROM voorstellen WHERE id=?", id_)
    if not v:
        raise HTTPException(404, "Niet gevonden")
    return {**v, "dossier": json.loads(v["dossier"])}


@app.get("/api/orders")
def orders():
    return {"posities": motor.posities, "open_orders": db.rijen("SELECT id,ticket,markt,strategie,max_tot,status FROM orders WHERE status IN ('open','onderweg','onbekend')"), "gesloten": db.rijen("SELECT id,t,rekening,markt,richting,lots,instap,stop,doel,risico,strategie,status,sluit_t,sluitprijs,resultaat,evaluatie,voorstel FROM orders WHERE status IN ('gesloten','geweigerd') ORDER BY id DESC LIMIT 300")}


@app.get("/api/prestaties")
def prestaties():
    r = db.rijen("SELECT rekening,markt,strategie,sluit_t,resultaat,risico FROM orders WHERE status='gesloten' ORDER BY sluit_t")
    uit = {}
    for soort in ("papier", "mt5demo"):
        x = [o for o in r if o["rekening"].startswith(soort)]
        w, v = [o["resultaat"] for o in x if o["resultaat"] > 0], [o["resultaat"] for o in x if o["resultaat"] <= 0]
        R = [o["resultaat"] / o["risico"] for o in x if o["risico"]]
        som, lijn = 0, []
        for o in x:
            som += o["resultaat"]
            lijn.append([o["sluit_t"], round(som, 2)])
        uit[soort] = {"trades": len(x), "winst": round(som, 2), "winrate": 100 * len(w) / len(x) if x else None, "profit_factor": sum(w) / -sum(v) if v and sum(v) else None, "gemiddeld_R": sum(R) / len(R) if R else None, "lijn": lijn}
    n = db.lees("nameting") or {}
    return {**uit, "nameting": n, "genoeg": 100}


@app.get("/api/onderzoek")
def onderzoeken():
    uit = []
    for x in db.rijen("SELECT * FROM onderzoek"):
        r = json.loads(x["rapport"])
        kort = lambda c: {k: c.get(k) for k in ("trades", "maand_pct", "expectancy_R", "profit_factor", "max_drawdown_pct", "winrate")} if c else None
        uit.append({"sleutel": x["sleutel"], "t": x["t"], "strategie": x["strategie"], "markt": x["markt"], "oordeel": x["oordeel"], "stijl": "Machine learning" if r["strategie"] == "ml_gbm" else onderzoek.FAMILIES[r["strategie"]][2], "tijdframe": r["tijdframe"], "eisen": r["eisen"], "varianten": r["varianten"],
                    "validatie": kort(r["validatie"]), "eindtest": kort(r.get("eindtest")), "deflated_sharpe": r.get("deflated_sharpe")})
    return {"rijen": uit, "uit": db.lees("strategie_uit", []), "eisen": onderzoek.EISEN, "filters": onderzoek.FILTERS, "loopt": bool(motor.onderzoek_proces and motor.onderzoek_proces.poll() is None), "open": len(onderzoek.volgende(9999)) if db.rij("SELECT 1 x FROM onderzoek LIMIT 1") and any(data.basis(m) is not None for m in MARKTEN) else 0,
            "perioden": {"train": onderzoek.TRAIN, "validatie": onderzoek.VALIDATIE, "test": onderzoek.TEST, "eind": onderzoek.EIND}}


@app.get("/api/onderzoek/{sleutel}")
def rapport(sleutel: str):
    x = db.rij("SELECT * FROM onderzoek WHERE sleutel=?", sleutel)
    if not x:
        raise HTTPException(404, "Niet gevonden")
    r = json.loads(x["rapport"])
    r.pop("sharpes", None)
    r["lijn"] = [round(float(s), 2) for s in np.cumsum(r.pop("_R", []))]
    r["uitleg"] = "Gradient boosting op 20 kenmerken" if r["strategie"] == "ml_gbm" else onderzoek.FAMILIES[r["strategie"]][3]
    return {**x, "rapport": r}


@app.get("/api/brein")
def brein_overzicht():
    return {**brein.overzicht(), "soorten": brein.SOORTEN, "recent": db.rijen("SELECT id,titel,bron,gepubliceerd,soort,stand FROM kennis ORDER BY id DESC LIMIT 60")}


@app.get("/api/brein/zoek")
def brein_zoek(q: str):
    return brein.zoek(q[:300], 12)


@app.get("/api/nieuws")
def nieuws():
    d, t, f = bronnen.gegevens("nieuws")
    return {"berichten": [{**x, "toon": bronnen.toon(x["titel"]), "tekst": x["tekst"][:300]} for x in (d or [])[:120]], "t": t, "fout": f, "bronnen": db.lees("nieuwsbronnen", {}), "angst": bronnen.gegevens("angst")[0]}


@app.get("/api/kalender")
def kalender():
    d, t, f = bronnen.gegevens("kalender")
    r, rt, _ = bronnen.gegevens("rentes")
    return {"berichten": d or [], "t": t, "fout": f, "rentes": (r or [])[-250:], "rentes_t": rt}


@app.get("/api/risico")
def risico_stand():
    return {"plafond": dict(risico.PLAFOND), "grenzen": risico.grenzen(), "minimum": sorted(risico.MINIMUM), "noodstop": risico.noodstop_stand(), "meting": motor.meting, "account": motor.rekening, "open_risico": sum(p["risico"] or 0 for p in motor.posities), "zonder_stop": sum(p["risico"] is None for p in motor.posities),
            "laatste": db.rijen("SELECT t,soort,wie,tekst FROM logboek WHERE soort IN ('risico','noodstop','geblokkeerd') ORDER BY id DESC LIMIT 30")}


@app.get("/api/koppelingen")
def koppelingen():
    return koppeling.overzicht()


@app.get("/api/instellingen")
def instellingen(r: Request):
    ip = ""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))
            ip = s.getsockname()[0]
    except OSError:
        pass
    pc = _host(r.headers.get("host")) == "pc"
    return {"sleutels": inst.overzicht() if pc else [], "opties": opties(), "papier_start": uitvoering.papier_start(), "map": str(inst.THUIS) if pc else "", "telefoon": f"http://{ip}:{inst.POORT}/?sleutel={telefoon_sleutel()}" if pc and ip and opties()["telefoon"] else "", "backups": sorted(p.name for p in (inst.THUIS / "backups").glob("*.db"))[-5:]}


@app.get("/api/logboek")
def logboek(soort: str = "", voor: int = 1 << 60):
    return db.rijen("SELECT id,t,soort,wie,tekst FROM logboek WHERE id<? AND (?='' OR soort=?) ORDER BY id DESC LIMIT 200", voor, soort, soort)


# --- doen
class Modus(BaseModel):
    modus: str
    rekening: str = "papier"
    login: str = Field("", max_length=30)


class Tekst(BaseModel):
    tekst: str = Field("", max_length=1500)


class Analyse(BaseModel):
    markt: str
    met_model: bool = False


class AlpacaOrder(BaseModel):
    symbool: str = Field(pattern=r"^[A-Z]{1,5}$")
    kant: str = Field(pattern="^(buy|sell)$")
    stop: float = Field(gt=0)


@app.post("/api/modus")
def zet_modus(m: Modus):
    uitvoering.zet_modus(m.modus, motor.mt5, m.rekening, m.login)
    return {"ok": True}


@app.post("/api/noodstop")
def noodstop(t: Tekst):
    risico.noodstop(t.tekst or "Knop ingedrukt")
    meld("noodstop", True)
    return {"ok": True}


@app.post("/api/noodstop_uit")
def noodstop_uit():
    risico.noodstop_uit()
    return {"ok": True}


@app.post("/api/nieuwe_meting")
def nieuwe_meting(t: Tekst):
    if t.tekst.strip().upper() != "OPNIEUW METEN":
        raise ValueError("Typ OPNIEUW METEN om te bevestigen")
    if motor.posities:
        raise ValueError("Er staan nog trades open")
    risico.nieuwe_meting(uitvoering.rekening(), motor.afdeling.rekening()["vermogen"], data.server_nu())
    return {"ok": True}


@app.post("/api/risico")
def zet_risico(n: dict):
    risico.stel_in(n)
    return risico.grenzen()


@app.post("/api/analyse")
def analyseer(a: Analyse):
    _markt(a.markt)
    return motor.analyseer(a.markt, a.met_model)


@app.post("/api/orders/{id_}/sluit")
def sluit(id_: int):
    motor.afdeling.sluit(id_)
    return {"ok": True}


@app.post("/api/strategie")
def strategie(n: dict):
    naam, aan = str(n.get("naam", "")), n.get("aan")
    if not isinstance(aan, bool) or "|" not in naam or len(naam) > 120:
        raise ValueError("Ongeldige strategie")
    uit = set(db.lees("strategie_uit", []) or [])
    (uit.discard if aan else uit.add)(naam)
    db.zet("strategie_uit", sorted(uit))
    db.log("instelling", f"Strategie {naam} {'aan' if aan else 'uit'}", "gebruiker")
    return {"ok": True}


@app.post("/api/onderzoek_start")
def onderzoek_start():
    return {"tekst": motor.start_onderzoek(True, 12)}


@app.post("/api/toets/{wie}")
def toets(wie: str):
    if wie not in M.TEAM:
        raise HTTPException(404, "Onbekende medewerker")
    with M.taak("opleiding", "Toets afnemen bij " + M.TEAM[wie]["naam"]) as u:
        r = opleiding.toets(wie)
        u["tekst"] = str(r.get("niveaus") or r.get("reden"))
    return r


@app.post("/api/brein/hypothese")
def hypothese(t: Tekst):
    if len(t.tekst.strip()) < 10:
        raise ValueError("Schrijf minstens een korte zin")
    return {"id": brein.bewaar(t.tekst.strip(), "", "Gebruiker", time.strftime("%Y-%m-%d"), "hypothese")}


@app.post("/api/koppelingen/{p}/{wat}")
def koppeling_doe(p: str, wat: str):
    if p not in koppeling.PROJECTEN or wat not in ("proef", "installeer"):
        raise HTTPException(404, "Onbekend project")
    if db.lees("bezig:" + p):
        raise ValueError("Dit project is al bezig")

    def werk():
        if wat == "proef" or koppeling.installeer(p, lambda *_: None):
            koppeling.proef(p)
        meld("koppeling", p)
    threading.Thread(target=werk, daemon=True).start()
    return {"ok": True}


@app.post("/api/tradingagents")
def tradingagents(t: Tekst):
    if len(t.tekst.strip()) < 5:
        raise ValueError("Stel een vraag")
    return koppeling.vraag_tradingagents(t.tekst.strip(), 300)


@app.post("/api/alpaca_order")
def alpaca_order(o: AlpacaOrder):
    from .alpaca import plaats
    return plaats(o.symbool, o.kant, o.stop)


@app.post("/api/sleutels")
def sleutels(n: dict[str, str]):
    inst.bewaar_sleutels(n)
    db.log("instelling", "Verbindingsgegevens aangepast: " + ", ".join(n), "gebruiker")
    motor.mt5._verbonden_op = 0
    return {"ok": True}


@app.post("/api/opties")
def zet_optie(n: dict):
    zet_opties(n)
    return opties()


@app.post("/api/papier_start")
def papier_start(n: dict):
    uitvoering.zet_papier_start(n.get("bedrag"))
    return {"ok": True}


@app.post("/api/backup")
def backup():
    return {"bestand": db.backup().name}


@app.post("/api/stop")
def stop():
    """Netjes afsluiten, voor STOP.bat. Alleen vanaf deze computer."""
    db.log("systeem", "Afgesloten", "gebruiker")
    if s := getattr(app.state, "uvicorn", None):
        s.should_exit = True
    return {"ok": True}


@app.get("/{pad:path}")
def web(pad: str):
    f = (WEB / pad).resolve()
    if pad and f.is_file() and f.is_relative_to(WEB.resolve()):
        return FileResponse(f)
    if pad.startswith("api/"):
        raise HTTPException(404, "Onbekend")
    return FileResponse(WEB / "index.html")


def main():
    import sys

    import uvicorn
    if sys.stdout is None:   # gestart zonder venster: meldingen naar een bestand
        inst.THUIS.mkdir(parents=True, exist_ok=True)
        sys.stdout = sys.stderr = open(inst.THUIS / "programma.log", "w", encoding="utf-8", buffering=1)
    slot = EenProces()
    if not slot.neem():
        print("Team van Wijk draait al.")
        sys.exit(3)
    for x in koppeling.PROJECTEN:
        db.zet("bezig:" + x, False)
    app.state.uvicorn = uvicorn.Server(uvicorn.Config(app, host="0.0.0.0" if opties()["telefoon"] else "127.0.0.1", port=inst.POORT, log_level="warning", ws_max_size=65536, timeout_graceful_shutdown=5))
    app.state.uvicorn.run()


if __name__ == "__main__":
    main()
