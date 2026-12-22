"""Onderzoeksafdeling.

Vaste volgorde: instellingen kiezen op de trainperiode, controleren op de validatieperiode, doorlopende test (walk-forward), en pas als alles
klopt gaat de verzegelde eindtest één keer open. Identiek onderzoek wordt herkend aan een vingerafdruk en niet herhaald.
"""
import hashlib
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
import pandas as pd

from . import data, db, ml
from . import statistiek as st
from .backtest import MOTOR, voer_uit
from .indicatoren import atr, ema
from .markten import MARKTEN
from .strategieen import FAMILIES, Sein, _utc_uur, raster

_s = lambda x: int(pd.Timestamp(x).timestamp())
TRAIN, VALIDATIE, TEST, EIND = _s("2023-01-01"), _s("2025-01-01"), _s("2026-01-01"), _s("2026-12-19")
FILTERS = {"geen": "Zonder filter", "trend_d1": "Alleen met de trend van de dag mee", "tegen_d1": "Alleen tegen de trend van de dag in",
           "londen_ny": "Alleen 07:00-19:00 UTC", "beweeglijk": "Alleen bij hoge volatiliteit", "rustig": "Alleen bij lage volatiliteit"}
# tweede generatie: twee filters samen. Komt pas aan de beurt als alles hierboven getest is
COMBINATIES = ("trend_d1+londen_ny", "trend_d1+beweeglijk", "trend_d1+rustig", "londen_ny+beweeglijk", "londen_ny+rustig")
ML_RASTER = raster(rand=[.02, .04, .06], doel=[1, 2])
EISEN = {
    "genoeg_trades": "Minstens 60 trades in de trainperiode en 20 in de validatie",
    "validatie": "Verwachting boven nul en profit factor minstens 1,1 in de validatie",
    "dubbele_kosten": "Nog steeds winst in de validatie bij dubbele kosten",
    "walk_forward": "Winst in de doorlopende test met steeds opnieuw gekozen instellingen",
    "robuust": "Minstens 60% van alle instellingen wint in train en validatie samen",
    "vertraging": "Nog steeds winst als de instap een kaars later komt",
}


def alle_onderzoeken(filters=("geen",)):
    markten = [m for m in MARKTEN if data.basis(m) is not None]
    return [(f, m, x) for x in filters for f in [*FAMILIES, "ml_gbm"] for m in markten if not (f in ("scalp_vwap",) and MARKTEN[m].basis != "M5") and not (f == "swing" and "londen_ny" in x)]


def _filter(d, naam, markt):
    """Masker per richting (koop, verkoop). Gebruikt alleen dagkaarsen die al gesloten waren."""
    n = len(d)
    if "+" in naam:
        x = [_filter(d, k, markt) for k in naam.split("+")]
        return np.logical_and.reduce([a for a, _ in x]), np.logical_and.reduce([b for _, b in x])
    if naam == "geen":
        return np.ones(n, bool), np.ones(n, bool)
    if naam == "londen_ny":
        u = _utc_uur(d)
        k = (u >= 7) & (u < 19)
        return k, k
    from .markten import MINUTEN
    d1 = data.historie(markt, "D1")
    stap = int(d.t.diff().median())
    j = np.searchsorted(d1.t.to_numpy() + MINUTEN["D1"] * 60, d.t.to_numpy() + stap, side="right") - 1
    if naam in ("trend_d1", "tegen_d1"):
        e = ema(d1.c, 50)
        t = np.where(np.isfinite(e), np.sign(d1.c - e), 0)
        t = np.where(j >= 0, t[np.maximum(j, 0)], 0) * (1 if naam == "trend_d1" else -1)
        return t > 0, t < 0
    v = pd.Series(atr(d1) / d1.c)
    hoog = (v > v.rolling(120, min_periods=30).median()).to_numpy()
    k = np.where(j >= 30, hoog[np.maximum(j, 0)] == (naam == "beweeglijk"), False)
    return k, k


def seinen(familie, markt, d, filter_="geen"):
    """Geeft (instellingen, Sein) voor elke variant. Een generator, zodat ook het ML-model maar een keer traint."""
    lang, kort = _filter(d, filter_, markt)
    if familie == "ml_gbm":
        kans, verslag = ml.voorspel(d)
        paren = [(p, ml.seinen(d, kans, p)) for p in ML_RASTER]
    else:
        verslag, paren = None, [(p, FAMILIES[familie][0](d, p)) for p in FAMILIES[familie][4]]
    return [(p, Sein(np.where(((s.r > 0) & lang) | ((s.r < 0) & kort), s.r, 0), np.asarray(s.stop, float), s.doel, s.uren)) for p, s in paren], verslag


def tijdframe(familie):
    return "H1" if familie == "ml_gbm" else FAMILIES[familie][1]


@lru_cache(64)
def _databeeld(markt, lengte, laatste):
    b = data.basis(markt)
    b = b[(b.t >= TRAIN) & (b.t < EIND)]
    return len(b), int(b.t.iat[-1]) if len(b) else 0, round(float(b.c.sum()), 3)


def sleutel(familie, markt, filter_):
    b = data.basis(markt)
    r = ML_RASTER if familie == "ml_gbm" else FAMILIES[familie][4]
    m = MARKTEN[markt]
    vinger = [MOTOR, familie, markt, filter_, r, *_databeeld(markt, len(b), int(b.t.iat[-1])), m.spread, m.commissie, m.slip, m.swap_lang, m.swap_kort, TRAIN, VALIDATIE, TEST, EIND]
    return hashlib.sha256(json.dumps(vinger).encode()).hexdigest()[:24]


def _score(r):
    return r.mean() / r.std(ddof=1) * np.sqrt(len(r)) if len(r) > 9 and r.std(ddof=1) > 0 else -9.0


def _goed(x):
    return bool(len(x) > 0 and x.R.mean() > 0)


def onderzoek(taak):
    familie, markt, filter_ = taak
    begin = time.time()
    basis = data.basis(markt)
    tf = tijdframe(familie)
    d = data.historie(markt, tf)
    varianten, verslag = seinen(familie, markt, d, filter_)
    doe = lambda s, van, tot, **k: voer_uit(markt, tf, d, s, basis, van=van, tot=tot, **k)
    # alles tot de eindtest; de eindtest zelf wordt hier niet aangeraakt
    tr = [doe(s, TRAIN, TEST) for _, s in varianten]
    deel = lambda x, a, b: x[(x.t >= a) & (x.t < b)]
    train = [deel(x, TRAIN, VALIDATIE) for x in tr]
    keus = int(np.argmax([_score(x.R) for x in train]))
    p, s = varianten[keus]
    val = deel(tr[keus], VALIDATIE, TEST)
    # doorlopende test: elk half jaar opnieuw kiezen op alles ervoor
    start = max(TRAIN, int(d.t.iat[0]))
    stukken, g = [], max(start + 365 * 86400, _s("2024-01-01"))
    while g < TEST:
        beste = int(np.argmax([_score(deel(x, start, g).R) for x in tr]))
        stukken.append(deel(tr[beste], g, min(g + 182 * 86400, TEST)))
        g += 182 * 86400
    wf = pd.concat(stukken, ignore_index=True) if stukken else tr[0].iloc[:0]   # minder dan een jaar koersen: geen doorlopende test, dus afgekeurd
    c = st.cijfers(val, VALIDATIE, TEST)
    eis = {
        "genoeg_trades": len(train[keus]) >= 60 and len(val) >= 20,
        "validatie": _goed(val) and (c.get("profit_factor") or 99) >= 1.1,
        "dubbele_kosten": _goed(doe(s, VALIDATIE, TEST, kosten=2)),
        "walk_forward": _goed(wf),
        "robuust": float(np.mean([_goed(x) for x in tr])) >= .6,
        "vertraging": _goed(doe(s, VALIDATIE, TEST, vertraging=1)),
    }
    d1 = data.historie(markt, "D1")
    rap = {"strategie": familie, "markt": markt, "filter": filter_, "tijdframe": tf, "instellingen": p, "varianten": len(varianten),
           "sharpes": [float(x.R.mean() / x.R.std(ddof=1)) if len(x) > 9 and x.R.std(ddof=1) > 0 else 0.0 for x in tr],
           "aandeel_varianten_winst": float(np.mean([_goed(x) for x in tr])), "eisen": eis,
           "train": st.cijfers(train[keus], start, VALIDATIE), "validatie": st.cijfers(val, VALIDATIE, TEST, True, d1),
           "walk_forward": st.cijfers(wf, max(start + 365 * 86400, _s("2024-01-01")), TEST), "gevoeligheid": [
               {"instellingen": q, "trades": len(x), "expectancy_R": float(x.R.mean()) if len(x) else 0.0} for (q, _), x in zip(varianten, tr)],
           "ml": verslag, "kosten_aanname": True, "bron": MARKTEN[markt].bron}
    rap["_R"] = tr[keus].R.round(5).tolist()
    if all(eis.values()):   # nu pas, en maar een keer
        tot = min(EIND, int(basis.t.iat[-1]))
        t = doe(s, TEST, tot)
        rap["eindtest"] = st.cijfers(t, TEST, tot, True, d1)
        rap["eindtest_kosten"] = {f"x{k}": st.cijfers(doe(s, TEST, tot, kosten=k), TEST, tot).get("expectancy_R", 0) for k in (2, 3)}
    rap["duur"] = round(time.time() - begin, 2)
    return rap


def beoordeel_alles():
    """Eindoordeel, met correctie voor alle varianten die ooit geprobeerd zijn."""
    r = [(x["sleutel"], json.loads(x["rapport"])) for x in db.rijen("SELECT sleutel, rapport FROM onderzoek")]
    sharpes = [s for _, x in r for s in x["sharpes"]]
    for k, x in r:
        x["proeven_totaal"] = len(sharpes)
        x["deflated_sharpe"] = st.deflated_sharpe(np.array(x["_R"]), sharpes, len(sharpes))
        t = x.get("eindtest")
        if not all(x["eisen"].values()):
            o = "AFGEKEURD"
        elif t["trades"] < 20 or t["expectancy_R"] <= 0 or (t["profit_factor"] or 99) < 1.05 or x["eindtest_kosten"]["x2"] <= 0:
            o = "AFGEKEURD IN EINDTEST"
        elif x["deflated_sharpe"] >= .95:
            o = "GOEDGEKEURD"
        else:
            o = "KANDIDAAT"
        db.doe("UPDATE onderzoek SET oordeel=?, rapport=? WHERE sleutel=?", o, json.dumps(x), k)
    return {o["oordeel"]: o["n"] for o in db.rijen("SELECT oordeel, COUNT(*) n FROM onderzoek GROUP BY oordeel")}


def ronde(taken, werkers=None, stop=lambda: False):
    """Voert alleen onderzoek uit dat nog niet bestaat. Geeft (nieuw, overgeslagen)."""
    bekend = {x["sleutel"] for x in db.rijen("SELECT sleutel FROM onderzoek")}
    open_ = [(sleutel(*t), t) for t in taken]
    nieuw = [(k, t) for k, t in open_ if k not in bekend]
    werkers = werkers or max(1, (os.cpu_count() or 2) - 1)
    klaar = 0

    def bewaar(k, x):
        db.doe("INSERT OR IGNORE INTO onderzoek VALUES(?,?,?,?,?,?)", k, time.time(), x["strategie"] + ("" if x["filter"] == "geen" else " + " + x["filter"]), x["markt"], "", json.dumps(x))
    if werkers == 1 or len(nieuw) < 2:
        for k, t in nieuw:
            if stop():
                break
            bewaar(k, onderzoek(t))
            klaar += 1
    else:
        with ProcessPoolExecutor(werkers) as pool:
            for (k, _), x in zip(nieuw, pool.map(onderzoek, [t for _, t in nieuw])):
                bewaar(k, x)
                klaar += 1
    beoordeel_alles()
    return klaar, len(open_) - len(nieuw)


def nameting():
    """Hoe doen de kandidaten het op koersen van na al het onderzoek? Alleen met verse MT5-koersen; dit is de eerlijkste meting die er is."""
    uit = []
    for x in db.rijen("SELECT * FROM onderzoek WHERE oordeel IN ('GOEDGEKEURD','KANDIDAAT')"):
        r = json.loads(x["rapport"])
        b, d = data.basis(r["markt"]), data.historie(r["markt"], r["tijdframe"])
        if b is None or b.t.iat[-1] < EIND + 7 * 86400:
            continue
        s = next(s for p, s in seinen(r["strategie"], r["markt"], d, r["filter"])[0] if p == r["instellingen"])
        t = voer_uit(r["markt"], r["tijdframe"], d, s, b, van=EIND)
        uit.append({"strategie": x["strategie"], "markt": r["markt"], **st.cijfers(t, EIND, int(b.t.iat[-1]))})
    return uit


def bewaar_bestand(pad):
    """Alle rapporten naar één bestand, zodat een nieuwe installatie identiek onderzoek niet overdoet."""
    import gzip
    with gzip.open(pad, "wt", encoding="utf-8") as f:
        for x in db.rijen("SELECT * FROM onderzoek ORDER BY strategie, markt"):
            f.write(json.dumps(x) + "\n")


def laad_bestand(pad):
    import gzip
    with gzip.open(pad, "rt", encoding="utf-8") as f:
        r = [json.loads(x) for x in f]
    with db.transactie() as c:
        c.executemany("INSERT OR IGNORE INTO onderzoek VALUES(:sleutel,:t,:strategie,:markt,:oordeel,:rapport)", r)
    return len(r)


def volgende(n=1):
    """Kiest de volgende hypotheses: een nieuw filter op de families die het in train en walk-forward het minst slecht deden."""
    bekend = {x["sleutel"] for x in db.rijen("SELECT sleutel FROM onderzoek")}
    score = {}
    for x in db.rijen("SELECT rapport FROM onderzoek"):
        x = json.loads(x["rapport"])
        score[(x["strategie"], x["markt"])] = max(score.get((x["strategie"], x["markt"]), -9), x["walk_forward"].get("expectancy_R", -9))
    rest = [t for t in alle_onderzoeken((*FILTERS, *COMBINATIES)) if sleutel(*t) not in bekend]
    rest.sort(key=lambda t: ("+" in t[2], t[2] != "geen", -score.get(t[:2], -9)))
    return rest[:n]
