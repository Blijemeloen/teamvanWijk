"""Risicosysteem en orders. Alles met een nagemaakte MetaTrader."""
import dataclasses
import re
import time
from pathlib import Path

import pytest
from conftest import tik

from bedrijf import data, db, risico, uitvoering
from bedrijf.mt5 import MAGIC, MT5, kies_symbool
from nep_mt5 import NepMT5

O = lambda a, sleutel="s1", stop=1990.0, doel=2020.0, richting=1, **k: risico.Order(uitvoering.rekening(), "XAUUSD", "XAUUSD.p", richting, stop, doel, "test", sleutel, **k)


def plaats(a, **k):
    tik(a)
    o = O(a, **k)
    b = a.keur(o)
    assert b.goed, b.redenen
    return a.plaats(o, b, 24)


def nee(a, tekst, **k):
    b = a.keur(O(a, **k))
    assert not b.goed and b.lots == 0 and not b.kenmerk
    assert any(tekst in r for r in b.redenen), b.redenen


def demo(a, login="555"):
    uitvoering.zet_modus("demo", a.mt5, "mt5demo", login)


def test_positiegrootte_klopt(afdeling):
    b = afdeling.keur(O(afdeling))
    # 0,25% van 10.000 = 25; stop 10,10 + kosten 0,16 = 1.026 per lot -> 0,02 lot
    assert b.goed and b.lots == .02 and b.risico == pytest.approx(20.52) and b.risico <= 25


def test_te_grote_stop_geeft_geen_kleinste_lot(afdeling):
    nee(afdeling, "kleinste lot", stop=1900.0, doel=2300.0)


@pytest.mark.parametrize("wat,waarde,tekst", [
    ("verbonden", False, "Verbinding"), ("demo", False, "papier of demo"), ("demo", 1, "papier of demo"), ("handel_toegestaan", False, "Handel toegestaan"),
    ("koers_leeftijd", 31, "vers"), ("koers_leeftijd", float("nan"), "vers"), ("spread_normaal", .01, "Spread"), ("spread_normaal", 0, "getallen"), ("vermogen", float("nan"), "getallen"),
    ("verlies_per_lot", 0, "getallen"), ("nieuws", ["CPI"], "nieuws"), ("kalender_vers", False, "Agenda"), ("contract", {}, "Contract"),
    ("posities", [{"markt": "EURUSD", "risico": None}], "heeft een stop"), ("posities", [{"markt": "XAUUSD", "risico": 1}], "deze markt"), ("posities", [{"markt": "EURUSD", "risico": 85.0}], "Open risico")])
def test_een_nee_is_genoeg(afdeling, wat, waarde, tekst):
    s = dataclasses.replace(afdeling.toestand("XAUUSD", 1, 1990.0), **{wat: waarde})
    b = risico.keur(O(afdeling), s, data.server_nu(), "demo")
    assert not b.goed and any(tekst in r for r in b.redenen), b.redenen


def test_stop_verplicht_en_juiste_kant(afdeling):
    nee(afdeling, "goede kant", stop=2010.0)
    nee(afdeling, "getallen", stop=0.0)
    nee(afdeling, "getallen", stop=None)
    nee(afdeling, "ver genoeg", stop=1999.99)


def test_risico_niet_hoger_dan_ingesteld(afdeling):
    nee(afdeling, "Risico per trade", risico_deel=.0026)
    risico.stel_in({"per_trade": .005})
    assert afdeling.keur(O(afdeling, risico_deel=.005)).risico <= 50
    with pytest.raises(ValueError):
        risico.stel_in({"per_trade": .0051})


def test_grenzen_alleen_strenger(afdeling):
    for k, v in risico.PLAFOND.items():
        with pytest.raises(ValueError):
            risico.stel_in({k: v * (.5 if k in risico.MINIMUM else 2)})
    for v in (True, "1", 0, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            risico.stel_in({"max_dag": v})
    db.zet("risico_grenzen", {"max_dag": 9, "max_open": "x", "max_drawdown": float("inf"), "nieuws_minuten": 1})    # rechtstreeks in de database geknoeid
    g = risico.grenzen()
    assert g["max_dag"] == .02 and g["max_open"] == .01 and g["max_drawdown"] == .05 and g["nieuws_minuten"] == 30
    with pytest.raises(TypeError):
        risico.PLAFOND["max_dag"] = 1


def test_dag_week_drawdown(afdeling):
    t = data.server_nu()
    risico.meet("papier", 10000, t)
    v = risico.meet("papier", 9850, t)
    assert v["dag"] == pytest.approx(.015)
    s = dataclasses.replace(afdeling.toestand("XAUUSD", 1, 1990.0), vermogen=9815.0, balans=9815.0)
    b = risico.keur(O(afdeling), s, t, "demo")
    assert any("Dagverlies" in r for r in b.redenen)                       # 1,85% plus de nieuwe stop gaat over 2%
    for i in range(1, 4):                                                   # elke dag een beetje: eerst week, dan drawdown
        risico.meet("papier", 9815 - i * 60, t + i * 86400)
    assert not risico.noodstop_stand()["aan"]
    v = risico.meet("papier", 9499, t + 20 * 86400)
    assert v["drawdown"] > .05 and risico.noodstop_stand()["aan"]
    risico.noodstop_uit()
    s = dataclasses.replace(s, vermogen=9499.0, balans=9499.0)
    assert any("Drawdown" in r for r in risico.keur(O(afdeling), s, t + 20 * 86400, "demo").redenen)     # knop uit lost de drawdown niet op


def test_weekverlies(afdeling):
    ma = 1797811200                                             # maandag
    risico.meet("papier", 10000, ma)
    for i, v in enumerate((9850, 9720, 9620)):
        risico.meet("papier", v, ma + (i + 1) * 86400)
    s = dataclasses.replace(afdeling.toestand("XAUUSD", 1, 1990.0), vermogen=9620.0, balans=9620.0)
    r = risico.keur(O(afdeling), s, ma + 3 * 86400, "demo").redenen
    assert any("Weekverlies" in x for x in r) and not any("Dagverlies" in x for x in r)


def test_noodstop(afdeling):
    o = O(afdeling)
    b = afdeling.keur(o)
    risico.noodstop("test")
    nee(afdeling, "Noodstop")
    with pytest.raises(PermissionError):                                    # ook een order die net al was goedgekeurd
        afdeling.plaats(o, b, 1)
    db.doe("UPDATE stand SET waarde='kapot' WHERE naam='noodstop'")
    assert risico.noodstop_stand()["aan"]


def test_goedkeuring_is_niet_te_vervalsen(afdeling):
    o = O(afdeling)
    b = afdeling.keur(o)
    for o2, b2 in ((o, dataclasses.replace(b, lots=5.0)), (dataclasses.replace(o, richting=-1), b), (o, dataclasses.replace(b, tot=time.time() + 999)), (o, None), (o, True),
                   (o, risico.Besluit(True, 1.0, 1.0, (), (), "x" * 64, time.time() + 9))):
        with pytest.raises(PermissionError):
            afdeling.plaats(o2, b2, 1)
    afdeling.plaats(o, b, 1)
    with pytest.raises(PermissionError):
        afdeling.plaats(o, b, 1)
    assert db.rij("SELECT COUNT(*) n FROM orders")["n"] == 1


def test_goedkeuring_verloopt(afdeling, monkeypatch):
    o = O(afdeling)
    b = afdeling.keur(o)
    nu = time.time()
    monkeypatch.setattr(risico.time, "time", lambda: nu + 31)
    with pytest.raises(PermissionError):
        risico.verzilver(o, b)


def test_geen_dubbele_order(afdeling):
    plaats(afdeling)
    nee(afdeling, "deze markt", sleutel="s2")
    afdeling.papier.sluit(1)
    nee(afdeling, "dubbel", sleutel="s1")
    assert afdeling.keur(O(afdeling, "s3")).goed


def test_analyse_stuurt_niets(afdeling):
    uitvoering.zet_modus("analyse")
    nee(afdeling, "Stand is demo")


def test_live_bestaat_niet(afdeling, nep):
    with pytest.raises(PermissionError):
        uitvoering.zet_modus("live")
    db.zet("modus", "live")
    assert uitvoering.modus() == "analyse"
    db.zet("modus", "demo")
    db.zet("rekening", "live:1")
    assert uitvoering.rekening() == "papier"


@pytest.mark.parametrize("soort", [1, 2, 7])
def test_echte_rekening_geweigerd(soort):
    n = NepMT5(soort)
    m = MT5(n)
    m.verbind()
    a = uitvoering.Orderafdeling(m)
    with pytest.raises(PermissionError):
        demo(a)
    db.zet("modus", "demo")
    db.zet("rekening", "mt5demo:555")                                       # geknoei in de database
    tik(a)
    b = a.keur(O(a))
    assert not b.goed
    with pytest.raises(PermissionError):
        m.open("XAUUSD", 1, .01, 1990, 2010, "555")
    assert n.verzoeken == []


def test_rekening_wisselt_vlak_voor_de_order(afdeling, nep):
    demo(afdeling)
    o = O(afdeling)
    b = afdeling.keur(o)
    assert b.goed, b.redenen
    nep.order_check = lambda v: (setattr(nep.a, "trade_mode", 2), type("R", (), {"retcode": 0})())[1]
    assert afdeling.plaats(o, b, 1)["status"] == "geweigerd"
    assert nep.verzoeken == []


def test_verkeerd_nummer_of_vreemde_trades(afdeling, nep):
    with pytest.raises(PermissionError):
        demo(afdeling, "556")
    nep.order_send({"symbol": "XAUUSD.p", "type": 0, "volume": .1, "price": 2000, "sl": 1990, "tp": 2030, "magic": 26112901, "comment": ""})
    with pytest.raises(PermissionError, match="ander programma"):
        demo(afdeling)


def test_demo_heen_en_terug(afdeling, nep):
    demo(afdeling)
    r = plaats(afdeling)
    v = nep.verzoeken[-1]
    assert r["status"] == "open" and v["sl"] == 1990 and v["tp"] == 2020 and v["magic"] == MAGIC and v["volume"] == .02 and v["type_filling"] == 1
    nep.dicht(nep.pos[0], 1990.0)
    afdeling.bewaak()
    o = db.rij("SELECT * FROM orders")
    assert o["status"] == "gesloten" and o["resultaat"] == pytest.approx((1990 - 2000.1) * 100 * .02)


def test_antwoord_kwijt_geeft_geen_tweede_order(afdeling, nep):
    demo(afdeling)
    echt = type(nep).order_send

    def kwijt(v):
        nep.bij_sturen = None
        echt(nep, v)
        return None
    nep.bij_sturen = kwijt
    assert plaats(afdeling)["status"] == "onbekend"
    nee(afdeling, "deze markt", sleutel="s2")
    afdeling.bewaak()
    assert db.rij("SELECT status FROM orders")["status"] == "open" and len(nep.pos) == 1


def test_sluit_op_tijd_en_nooit_andermans_trade(afdeling, nep):
    demo(afdeling)
    plaats(afdeling)
    nep.order_send({"symbol": "EURUSD.p", "type": 0, "volume": .1, "price": 1.1, "sl": 1.0, "tp": 1.2, "magic": 1, "comment": ""})
    with pytest.raises(PermissionError):
        afdeling.mt5.sluit(nep.pos[1].ticket, "555")
    db.doe("UPDATE orders SET max_tot=0")
    afdeling.bewaak()
    afdeling.bewaak()
    assert [p.magic for p in nep.pos] == [1] and db.rij("SELECT status FROM orders")["status"] == "gesloten"


def test_drawdown_sluit_eigen_trades(afdeling, nep):
    demo(afdeling)
    plaats(afdeling)
    afdeling.bewaak()
    nep.a.equity = 9400.0
    afdeling.bewaak()
    assert risico.noodstop_stand()["aan"] and nep.pos == []


@pytest.mark.parametrize("prijs,reden,uit", [(1980.0, "stop", 1980.0), (2030.0, "doel", 2020.0)])
def test_papier_stop_en_doel(afdeling, nep, prijs, reden, uit):
    plaats(afdeling)
    nep.prijs["XAUUSD.p"][0] = prijs
    afdeling.papier.bewaak()
    o = db.rij("SELECT * FROM orders")
    assert o["status"] == "gesloten" and reden in o["evaluatie"] and o["sluitprijs"] == uit
    assert o["resultaat"] == pytest.approx((uit - 2000.15) * 2 - .02 * 6)
    assert afdeling.papier.balans() == pytest.approx(10000 + o["resultaat"])


def test_verbinding_weg_en_terug(afdeling, nep):
    nep.aan = False
    assert not afdeling.mt5.leeft()
    nee(afdeling, "Verbinding")
    nep.aan = True
    assert not afdeling.mt5.leeft() and afdeling.mt5.verbind()
    tik(afdeling)
    assert afdeling.keur(O(afdeling)).goed


def test_stilstaande_koers_is_oud(nep):
    nep.tikt = False
    m = MT5(nep)
    m.verbind()
    assert tik(uitvoering.Orderafdeling(m))["leeftijd"] > 1e8


def test_symboolnamen():
    n = ["XAUUSD.p", "XAUUSD_oud_lang", "XAUEUR", "NAS100.r", "US30+", "GOLDEN"]
    assert kies_symbool("XAUUSD", n) == "XAUUSD.p" and kies_symbool("NAS100", n) == "NAS100.r" and kies_symbool("US30", n) == "US30+"
    assert kies_symbool("BTCUSD", n) is None and kies_symbool("XAUUSD", n, "XAUUSD=XAUEUR") == "XAUEUR" and kies_symbool("XAUUSD", n, "XAUUSD=weg") is None


def test_alleen_een_plek_stuurt_orders():
    map_ = Path(risico.__file__).parent
    raak = [(p.name, len(re.findall(r"\.order_send\(", p.read_text(encoding="utf-8")))) for p in map_.rglob("*.py")]
    assert [x for x in raak if x[1]] == [("mt5.py", 1)]
    # alleen de orderafdeling opent, en medewerkers raken het risicosysteem of de orders niet aan
    for naam in ("medewerkers.py", "brein.py", "taalmodel.py", "bronnen.py"):
        t = (map_ / naam).read_text(encoding="utf-8") if (map_ / naam).exists() else ""
        assert not re.search(r"import[^\n]*\b(uitvoering|risico|mt5)\b|\buitvoering\.\w|\brisico\.\w", t) and "noodstop" not in t and "stel_in" not in t
