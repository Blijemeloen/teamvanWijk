"""Procedure, brein, opleiding, bronnen en server. Netwerk en MetaTrader zijn nagemaakt."""
import json
import math
import time

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from bedrijf import analyse, beheer, brein, bronnen, data, db, koppeling, medewerkers as M, motor, onderzoek, opleiding, procedure, risico, server, taalmodel, uitvoering
from bedrijf.mt5 import MT5
from nep_mt5 import NepMT5

GEEN_MODEL = {"verbonden": False, "modellen": [], "model": None, "aanbevolen": "x", "reden": "Ollama draait niet"}


def koers(zaad=5):
    """Een jaar M5-koersen tot nu, met een duidelijke uitbraak omhoog op de laatste gesloten uurkaars."""
    g = np.random.default_rng(zaad)
    nu = data.server_nu()
    t = np.arange(nu // 300 * 300 - 90000 * 300, nu + 86400, 300)
    c = 2000 + np.cumsum(g.normal(0, .08, len(t)))
    laatste = nu // 3600 * 3600
    c = c - c[np.searchsorted(t, laatste)] + 2000
    c[t >= laatste - 3600] += 60
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"t": t, "o": o, "h": np.maximum(o, c) + .05, "l": np.minimum(o, c) - .05, "c": c, "v": 100.0, "spread": .1})


@pytest.fixture
def kantoor(monkeypatch):
    monkeypatch.setattr(taalmodel, "stand", lambda: GEEN_MODEL)
    monkeypatch.setattr(bronnen, "ververs", lambda alles=False: [])
    k = koers()
    data._geheugen.clear()
    data._geheugen["XAUUSD"] = k[k.t < data.server_nu()].reset_index(drop=True)
    m = motor.Motor(MT5(NepMT5(koersen={"XAUUSD.p": k})))
    m.mt5.verbind()
    m.mt5.koers("XAUUSD")
    time.sleep(.003)
    db.zet("modus", "demo")
    nu = time.time()
    db.zet("bron:kalender", {"t": nu, "data": [{"t": nu + 7200, "titel": "CPI", "valuta": "USD", "belang": 3, "verwacht": "", "vorige": ""}]})
    db.zet("bron:rentes", {"t": nu, "data": [{"datum": f"2026-12-{i:02}", "2j": 4.0, "10j": 4.2} for i in range(1, 12)]})
    yield m
    data._geheugen.clear()


@pytest.fixture
def kandidaat(kantoor, monkeypatch):
    c = {"trades": 50, "expectancy_R": .3, "expectancy_95": [.1, .5], "maand_pct": .5, "max_drawdown_pct": 2.0, "sharpe": 1.0, "profit_factor": 1.4}
    p = {"n": 24, "atr": 2, "doel": 4}
    r = {"strategie": "donchian", "markt": "XAUUSD", "filter": "geen", "tijdframe": "H1", "instellingen": p, "varianten": 12, "eisen": {}, "train": c, "validatie": c, "walk_forward": c, "eindtest": c, "eindtest_kosten": {"x2": .2, "x3": .1}, "proeven_totaal": 5374, "deflated_sharpe": .01, "gevoeligheid": [], "ml": None, "sharpes": [.1], "_R": [1.0, -1.0]}
    db.doe("INSERT INTO onderzoek VALUES('k',0,'donchian','XAUUSD','KANDIDAAT',?)", json.dumps(r))
    echt = data.server_nu
    laatste = echt() // 3600 * 3600
    verschil = echt() - (laatste + 60)                       # een minuut na het sluiten van de uurkaars
    monkeypatch.setattr(data, "server_nu", lambda nu=None: echt(nu) - verschil)
    kantoor.mt5.koers("XAUUSD")
    time.sleep(.003)
    kantoor.mt5.koers("XAUUSD")
    db.zet("papier_start", 100000)
    return kantoor


def test_hele_procedure_tot_order(kandidaat):
    d = kandidaat.analyseer("XAUUSD")
    assert d["besluit"] == "BUY", (d["reden"], d.get("risico"))
    assert sorted({s["nr"] for s in d["stappen"]}) == list(range(1, 16))
    assert d["uitvoering"]["status"] == "open" and "nog niet bewezen" in d["reden"]
    o = db.rij("SELECT * FROM orders")
    assert o["rekening"] == "papier" and o["risico"] <= 250 and o["stop"] < o["instap"] < o["doel"]
    wie = {x["wie"] for x in db.rijen("SELECT DISTINCT wie FROM taken")}
    assert set(M.TEAM) - wie == {"ml", "opleiding", "forex", "crypto", "index"}   # goud: alle anderen deden echt iets
    d2 = kandidaat.analyseer("XAUUSD")                                    # zelfde kaars: geen tweede order
    assert d2["besluit"] == "NO TRADE" and db.rij("SELECT COUNT(*) n FROM orders")["n"] == 1
    kandidaat.afdeling.papier.sluit(1)
    procedure.evalueer()                                                  # stap 16
    assert json.loads(db.rij("SELECT evaluatie FROM orders")["evaluatie"])["verwacht"] == .3


@pytest.mark.parametrize("breek,reden", [
    (lambda m: risico.noodstop("test"), "Riskmanager"), (lambda m: db.zet("modus", "analyse"), "Riskmanager"), (lambda m: db.zet("strategie_uit", ["donchian|XAUUSD"]), "Geen enkele"),
    (lambda m: db.zet("bron:kalender", {}), "Economische"), (lambda m: db.zet("bron:kalender", {"t": time.time(), "data": [{"t": time.time() + 600, "titel": "NFP", "valuta": "USD", "belang": 3}]}), "Economische"),
    (lambda m: setattr(m.mt5.m, "tikt", False) or m.mt5.gezien.clear(), "verse live koers"), (lambda m: setattr(m.mt5.m.a, "trade_mode", 2) or db.zet("rekening", "mt5demo:555"), "Riskmanager"),
    (lambda m: db.doe("UPDATE onderzoek SET oordeel='AFGEKEURD'"), "Geen enkele")])
def test_procedure_zegt_nee(kandidaat, breek, reden):
    breek(kandidaat)
    d = kandidaat.analyseer("XAUUSD")
    assert d["besluit"] == "NO TRADE" and reden in d["reden"], d["reden"]
    assert not db.rij("SELECT 1 x FROM orders")


def test_meerderheid_maakt_geen_order(kandidaat, monkeypatch):
    """Alle feiten wijzen omhoog, maar geen enkele geteste strategie geeft een sein."""
    db.doe("DELETE FROM onderzoek")
    monkeypatch.setattr(analyse, "feiten", lambda tf, x: [{"soort": "smc", "kant": 1, "tekst": "koop"}] * 9)
    assert kandidaat.analyseer("XAUUSD")["besluit"] == "NO TRADE"


def test_zonder_mt5_eerlijk(kantoor):
    kantoor.mt5.m.aan = False
    d = kantoor.analyseer("XAUUSD")
    assert not d["live"] and "niet live" in d["bron"] and d["besluit"] == "NO TRADE"
    d = kantoor.analyseer("GBPUSD")
    assert d["reden"] == "GEEN DATA voor deze markt"
    assert not db.rij("SELECT 1 x FROM voorspellingen")


def test_mislukte_taak_wordt_vastgelegd():
    with pytest.raises(ZeroDivisionError), M.taak("quant", "Delen"):
        1 / 0
    q = next(x for x in M.overzicht() if x["id"] == "quant")
    assert q["taken_gedaan"] == 1 and q["mislukt"] == 1 and q["fouten"] == 1 and q["stand"] == "INACTIEF"
    assert all(x["taken_gedaan"] == 0 and x["laatst"] is None for x in M.overzicht() if x["id"] != "quant")
    assert len(M.TEAM) == 24 and all(set(m["onderdelen"]) <= set(opleiding.BANK) and len(m["onderdelen"]) >= 4 for m in M.TEAM.values())


def test_voorspelling_meten():
    M.voorspel("smc", "XAUUSD", 1, 100.0)
    M.voorspel("smc", "XAUUSD", 1, 100.0)
    M.voorspel("quant", "XAUUSD", -1, 100.0)
    db.doe("UPDATE voorspellingen SET tot=?", time.time() - 5)
    M.meet_voorspellingen(lambda m: None)
    assert db.rij("SELECT COUNT(*) n FROM voorspellingen WHERE goed IS NULL")["n"] == 2
    M.meet_voorspellingen(lambda m: 101.0)
    o = {x["id"]: x for x in M.overzicht()}
    assert (o["smc"]["richting_goed"], o["quant"]["richting_goed"], o["quant"]["fouten"]) == (1, 0, 1) and o["smc"]["richting_ondergrens"] < .5


def test_opruimen_houdt_tellingen():
    oud = time.time() - 40 * 86400
    db.doe("INSERT INTO taken(wie,taak,begin,einde) VALUES('emy','x',?,?)", oud, oud + 2)
    db.doe("INSERT INTO voorstellen(t,besluit,dossier) VALUES(?,'NO TRADE','{\"a\":1}'),(?,'BUY','{\"a\":1}')", oud, oud)
    db.ruim_op()
    db.ruim_op()
    e = next(x for x in M.overzicht() if x["id"] == "emy")
    assert e["taken_gedaan"] == 1 and e["duur"] == 2 and [x["dossier"] for x in db.rijen("SELECT dossier FROM voorstellen")] == ["{}", '{"a":1}']


# --- brein
def test_brein(monkeypatch):
    monkeypatch.setattr(taalmodel, "vector", lambda t: None)
    a = brein.bewaar("Gold rises to record high as dollar weakens", "x", "investingLive", "2026-12-20")
    assert brein.bewaar("Gold  rises to record HIGH as dollar weakens!", "y", "BBC Business", "2026-12-20") is None       # dubbel
    brein.bewaar("Gold falls sharply after Fed statement", "x", "BBC Business", "2026-12-20")
    brein.bewaar("Fed issues statement", "x", "Federal Reserve", "2026-12-20")
    z = brein.bewaar("Zonder datum", "x", "Federal Reserve", None, stand="gecontroleerd")
    assert brein.tegenspraak() == 1 and brein.tegenspraak() == 0
    assert brein.controleer() == 1                                                  # alleen de officiële bron
    s = {x["id"]: x["stand"] for x in db.rijen("SELECT id,stand FROM kennis")}
    assert s[a] == "nieuw" and s[z] == "nieuw"
    assert brein.zoek("gold record")[0]["id"] == a and brein.zoek("gold record", alleen_gecontroleerd=True) == []
    assert brein.zoek('"; DROP TABLE kennis; --') == [] and brein.zoek("") == []
    db.doe("UPDATE kennis SET opgeslagen=1 WHERE id=?", a)
    monkeypatch.setattr(bronnen, "gegevens", lambda n: (None, None, None))
    brein.onderhoud()
    assert db.rij("SELECT stand FROM kennis WHERE id=?", a)["stand"] == "verouderd"
    with pytest.raises(ValueError):
        brein.bewaar("Zonder bron", "x", "")


def test_opleiding(monkeypatch):
    monkeypatch.setattr(taalmodel, "stand", lambda: GEEN_MODEL)
    assert opleiding.toets("risk") == {"gedaan": False, "reden": "Ollama draait niet"} and all(v["niveau"] is None for v in opleiding.niveaus("risk").values())
    monkeypatch.setattr(taalmodel, "stand", lambda: {**GEEN_MODEL, "model": "test"})
    goed = [True]
    monkeypatch.setattr(opleiding, "_stel", lambda *a, **k: (goed[0], "les"))
    assert set(opleiding.toets("risk")["niveaus"].values()) == {3}
    assert set(opleiding.toets("risk")["niveaus"].values()) == {3}                  # niveau 4 pas na een dag
    n = db.lees("niveaus")
    for v in n["risk"].values():
        v["volgende"] = 0
    db.zet("niveaus", n)
    assert opleiding.toets("risk")["geslaagd"]
    goed[0] = False
    assert set(opleiding.toets("risk")["niveaus"].values()) == {3}                  # gezakt voor herhaling


def test_toetsvragen_kloppen():
    import random
    g = random.Random(1)
    for naam, (_, makers) in opleiding.BANK.items():
        for f in makers:
            for _ in range(20):
                v, goed, uitleg = f(g)
                assert v and uitleg and (isinstance(goed, float) and math.isfinite(goed) or goed in "ABCD"), naam
    assert opleiding.nagaan(.25, "0,25") and not opleiding.nagaan(.25, "weet niet") and opleiding.nagaan("B", "b.") and not opleiding.nagaan("B", None)


# --- bronnen
def test_bronnen_zijn_onbetrouwbaar():
    r = bronnen.lees_rss('<rss><channel><item><title>&lt;script&gt;alert(1)&lt;/script&gt;Gold rallies\u202e</title><link>javascript:alert(1)</link><pubDate>Tue, 22 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'.encode())
    assert r == [{"titel": "Gold rallies", "tekst": "", "link": "", "t": 1797933600.0}] and bronnen.toon(r[0]["titel"]) == 1
    with pytest.raises(ValueError):
        bronnen.lees_rss(b'<!DOCTYPE a [<!ENTITY x "y">]><rss/>')
    with pytest.raises(ValueError):
        bronnen.lees_agenda(b"[]")


def test_agenda_vers():
    assert bronnen.rond_nieuws("XAUUSD", 30) == ([], False)
    nu = time.time()
    db.zet("bron:kalender", {"t": nu, "data": [{"t": nu - 600, "titel": "CPI", "valuta": "USD", "belang": 3}, {"t": nu, "titel": "x", "valuta": "JPY", "belang": 3}, {"t": nu, "titel": "y", "valuta": "USD", "belang": 2}]})
    assert bronnen.rond_nieuws("XAUUSD", 30) == (["CPI (USD)"], True) and len(bronnen.rond_nieuws("USDJPY", 30)[0]) == 2
    db.zet("bron:kalender", {"t": nu - 13 * 3600, "data": [{"t": nu, "titel": "CPI", "valuta": "USD", "belang": 3}]})
    assert not bronnen.rond_nieuws("XAUUSD", 30)[1]


def test_datakwaliteit():
    d = pd.DataFrame({"t": [0, 300, 300, 900, 1200], "o": [1, 1, 1, 1, 1.0], "h": [2, 2, 2, .5, 2], "l": [.5] * 5, "c": [1, 1, 1, 1, float("nan")], "v": 1.0, "spread": 0.0})
    s, v = data.controleer(d)
    assert len(s) == 2 and v["ongeldig"] == 2 and v["dubbel"] == 1
    assert not analyse.kwaliteit(d, "M5", 1500)["goed"] and "uur oud" in analyse.kwaliteit(s, "M5", 99999)["reden"] and analyse.kwaliteit(None, "M5", 0)["reden"] == "GEEN DATA"


def test_onderzoek_herhaalt_niet_en_houdt_eindtest_dicht(kantoor, monkeypatch):
    k = data._geheugen["XAUUSD"].copy()
    k["t"] += onderzoek.EIND - 86400 * 3 - k.t.iat[-1]
    data._geheugen["XAUUSD"] = k.reset_index(drop=True)
    monkeypatch.setattr(onderzoek, "TRAIN", onderzoek.EIND - 300 * 86400)
    monkeypatch.setattr(onderzoek, "VALIDATIE", onderzoek.EIND - 200 * 86400)
    monkeypatch.setattr(onderzoek, "TEST", onderzoek.EIND - 100 * 86400)
    onderzoek._databeeld.cache_clear()
    gezien, echt = [], onderzoek.voer_uit
    monkeypatch.setattr(onderzoek, "voer_uit", lambda *a, **kw: gezien.append(kw["tot"]) or echt(*a, **kw))
    assert onderzoek.ronde([("donchian", "XAUUSD", "geen")], 1) == (1, 0) and onderzoek.ronde([("donchian", "XAUUSD", "geen")], 1) == (0, 1)
    x = db.rij("SELECT * FROM onderzoek")
    assert x["oordeel"] == "AFGEKEURD" and "eindtest" not in json.loads(x["rapport"]) and max(gezien) == onderzoek.TEST


# --- server
@pytest.fixture
def web(kantoor):
    server.app.state.motor = kantoor
    db.zet("opties", {"analyse_aan": False})
    with TestClient(server.app, base_url="http://127.0.0.1:18790") as c:
        yield c


X = {"x-tvw": "1"}


def test_server_toegang(web):
    assert web.get("/api/stand").status_code == 200
    assert web.get("/api/stand", headers={"host": "kwaad.nl"}).status_code == 403
    assert web.get("/api/stand", headers={"origin": "http://kwaad.nl"}).status_code == 403
    assert web.post("/api/noodstop", json={}).status_code == 403
    tel = {"host": "192.168.1.5:18790"}
    assert web.get("/api/stand", headers=tel).status_code == 403                      # telefoon staat uit
    db.zet("opties", {"telefoon": True, "analyse_aan": False})
    assert web.get("/api/stand", headers=tel).status_code == 403
    k = server.telefoon_sleutel()
    assert web.get("/?sleutel=" + k, headers=tel, follow_redirects=False).status_code == 303
    web.cookies.clear()
    c = {**tel, "cookie": "tvw=" + k}
    assert web.get("/api/stand", headers=c).status_code == 200 and web.get("/api/instellingen", headers=c).json()["sleutels"] == []
    assert web.post("/api/opties", json={"telefoon": False}, headers={**c, **X}).status_code == 403
    assert web.post("/api/noodstop", json={"tekst": "tel"}, headers={**c, **X}).status_code == 200 and risico.noodstop_stand()["aan"]


def test_live_ook_via_server_dicht(web):
    r = web.post("/api/modus", json={"modus": "live"}, headers=X)
    assert r.status_code == 403 and "vergrendeld" in r.json()["detail"] and uitvoering.modus() == "demo"
    web.app.state.motor.mt5.m.a.trade_mode = 2
    assert web.post("/api/modus", json={"modus": "demo", "rekening": "mt5demo", "login": "555"}, headers=X).status_code == 403
    assert web.get("/api/stand").json()["mt5"]["account"]["soort"] == "echt"


def test_sleutels_lekken_niet(web, tmp_path):
    g = "GEHEIM-123456"
    assert web.post("/api/sleutels", json={"ALPACA_SECRET_KEY": g}, headers=X).status_code == 200
    assert g in (tmp_path / ".env").read_text()
    for p in ("instellingen", "logboek", "stand", "koppelingen"):
        assert g not in web.get("/api/" + p).text
    assert g not in "".join(db.verbinding().iterdump()) and g not in koppeling._omgeving("openbb").values() and g in koppeling._omgeving("alpaca").values()
    for fout in ({"PATH": "x"}, {"ALPACA_API_KEY": "a\nPATH=b"}):
        assert web.post("/api/sleutels", json=fout, headers=X).status_code == 400


def test_server_invoer(web):
    for p, b in (("risico", {"max_dag": .5}), ("risico", {"x": 1}), ("opties", {"analyse_aan": 1}), ("opties", {"analyse_minuten": 1}), ("papier_start", {"bedrag": 1e9}), ("strategie", {"naam": "x", "aan": True}), ("nieuwe_meting", {"tekst": "ja"})):
        assert web.post("/api/" + p, json=b, headers=X).status_code == 400, p
    assert web.post("/api/analyse", json={"markt": "../x"}, headers=X).status_code == 404 and web.get("/api/kaarsen?markt=XAUUSD&tf=Z").status_code == 404
    assert web.get("/api/kaarsen?markt=GBPUSD").json()["bron"] == "GEEN DATA"


def test_backup_en_een_proces():
    db.zet("a", 1)
    assert db.backup().exists()
    a, b = motor.EenProces(), motor.EenProces()
    assert a.neem() and not b.neem()
    a.f.close()
    assert b.neem()


def test_alpaca_rekent_risico(monkeypatch):
    from bedrijf import alpaca
    verstuurd = []

    def roep(p, v):
        if v["roep"][0][0] == "place_stock_order":
            verstuurd.append(v["roep"][0][1])
            return {"goed": True, "uit": {}, "tekst": ""}
        return {"goed": True, "uit": {"get_account_info": {"equity": "100000", "last_equity": "100000", "buying_power": "200000"}, "get_clock": {"is_open": True}, "get_all_positions": [], "get_orders": [], "get_stock_latest_quote": {"quotes": {"SPY": {"ap": 500, "bp": 499.9}}}}}
    monkeypatch.setattr(koppeling, "roep", roep)
    assert alpaca.plaats("SPY", "buy", 495.0) == {"aantal": 50, "risico": 250.0}
    assert verstuurd[0]["stop_loss_stop_price"] == "495.00" and verstuurd[0]["take_profit_limit_price"] == "510.00" and verstuurd[0]["order_class"] == "bracket"
    with pytest.raises(ValueError):
        alpaca.plaats("SPY", "buy", 505.0)
    risico.noodstop("x")
    with pytest.raises(PermissionError):
        alpaca.plaats("SPY", "buy", 495.0)
    assert len(verstuurd) == 1


def test_bijwerken(tmp_path, monkeypatch):
    import zipfile
    monkeypatch.setattr(beheer, "draait", lambda: False)
    doel = tmp_path / "programma"
    (doel / "startdata").mkdir(parents=True)
    (doel / "startdata/a.npz").write_text("koers")
    (doel / "START.bat").write_text("oud")
    db.zet("bewaard", 7)

    def maak(namen):
        with zipfile.ZipFile(tmp_path / "n.zip", "w") as z:
            for n in namen:
                z.writestr("repo-main/" + n, "nieuw")
        return tmp_path / "n.zip"
    b = beheer.IN_BRON
    assert beheer.werk_bij(maak([b + "START.bat"]), doel) == 1 and (doel / "START.bat").read_text() == "oud"      # onvolledig: niets veranderd
    goed = [b + x for x in ("START.bat", "bedrijf/server.py", "web/dist/index.html", "requirements.txt")]
    assert beheer.werk_bij(maak(goed + ["Yvo van Wijk/x.txt"]), doel) == 0
    assert (doel / "START.bat").read_text() == "nieuw" and (doel / "startdata/a.npz").exists() and not (doel / "x.txt").exists() and db.lees("bewaard") == 7
    assert [p.read_text() for p in (tmp_path / "backups").glob("programma-*/START.bat")] == ["oud"]
    with pytest.raises(ValueError):
        beheer.werk_bij(maak([*goed, b + "../../weg.txt"]), doel)


def test_meestarten(tmp_path, monkeypatch):
    monkeypatch.delenv("APPDATA", raising=False)
    with pytest.raises(ValueError):
        motor.zet_opties({"meestarten": True})
    monkeypatch.setenv("APPDATA", str(tmp_path / "app"))
    motor.zet_opties({"meestarten": True})
    f = next((tmp_path / "app").rglob("TeamVanWijkBedrijf.cmd"))
    assert "START.bat" in f.read_text(encoding="utf-8")
    motor.zet_opties({"meestarten": False})
    assert not f.exists()
