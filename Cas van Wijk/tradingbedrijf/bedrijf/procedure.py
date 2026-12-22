"""De vaste werkwijze van zestien stappen. Elke stap is een echte taak van een medewerker en komt in het dossier."""
import json
import time

import numpy as np

from . import analyse as A
from . import bronnen, data, db, onderzoek, risico, taalmodel, uitvoering
from . import medewerkers as M
from .markten import MARKTEN, MINUTEN
from .mt5 import NietVerbonden

TIJDFRAMES = ("M1", "M5", "M15", "M30", "H1", "H4", "D1", "W1")
MAG = ("GOEDGEKEURD", "KANDIDAAT")
# welk onderzoek hoort bij welk soort feit
BEWIJS = {"trend_ema": ("trend_ema", "swing", "donchian"), "smc": ("smc_sweep", "smc_orderblock"), "mean_reversion": ("rsi_terug", "bollinger_terug", "zscore"), "momentum": ("macd_momentum",), "price_action": ("price_action", "fibonacci")}


class Stop(Exception):
    """De procedure stopt: niet handelen, met reden."""


def koersen(mt5, markt, tf, n=600):
    """MT5 eerst. Zonder MT5 de lokale historie, duidelijk gemerkt als niet live."""
    if mt5.leeft() and mt5.namen.get(markt):
        d = mt5.kaarsen(markt, tf, n)
        if d is not None:
            return d, "MetaTrader 5"
    d = data.historie(markt, tf, n)
    return d, "Lokale historie (niet live)" if d is not None else "GEEN DATA"


def staat_van_bewijs(soort, markt):
    """Hoe deed dit soort signaal het in ons eigen onderzoek op deze markt?"""
    r = [x for x in db.rijen("SELECT strategie,oordeel FROM onderzoek WHERE markt=?", markt) if x["strategie"].split(" + ")[0] in BEWIJS.get(soort, ())]
    return {"getest": len(r), "over": sum(x["oordeel"] in MAG for x in r)}


def kandidaten(markt):
    return [json.loads(x["rapport"]) | {"oordeel": x["oordeel"], "naam": x["strategie"]} for x in db.rijen("SELECT * FROM onderzoek WHERE markt=? AND oordeel IN ('GOEDGEKEURD','KANDIDAAT')", markt)]


def sein_nu(mt5, k):
    """Berekent de regel van een strategie op de laatste gesloten kaars. Geeft (richting, stopafstand, doel, uren, kaarstijd)."""
    tf, markt = k["tijdframe"], k["markt"]
    d = data.historie(markt, tf) if k["strategie"] == "ml_gbm" else mt5.kaarsen(markt, tf, 3000)
    if d is None or len(d) < 400:
        return None
    if data.server_nu() - (int(d.t.iat[-1]) + MINUTEN[tf] * 60) > max(600, MINUTEN[tf] * 6):       # alleen vlak na het sluiten van de kaars
        return 0, 0, 0, 0, int(d.t.iat[-1])
    v, _ = onderzoek.seinen(k["strategie"], markt, d, k["filter"])
    s = next(s for p, s in v if p == k["instellingen"])
    return int(s.r[-1]), float(s.stop[-1]), s.doel, s.uren, int(d.t.iat[-1])


def _weeg(feiten, kant, markt):
    """Verzamelt argumenten voor een kant en de zwakke plek van elk argument, uit eigen onderzoek."""
    uit = []
    for f in feiten:
        if f["kant"] != kant:
            continue
        b = staat_van_bewijs(f["soort"], markt)
        uit.append({**f, "zwak": f"In eigen onderzoek bleven op {markt} {b['over']} van de {b['getest']} tests met dit soort signaal over." if b["getest"] else "Hierover is geen eigen onderzoek."})
    return uit


def _debat(rol, kant, eigen, ander, met_model):
    tekst = None
    if met_model and eigen:
        tekst = taalmodel.vraag("FEITEN:\n" + "\n".join("- " + x["tekst"] for x in eigen[:8]) + f"\n\nVerdedig in hoogstens drie korte zinnen waarom {kant} hier logisch kan zijn. Zeg eerlijk wat zwak is.", rol)
    return {"argumenten": eigen, "kritiek": [f"Tegen “{x['tekst']}”: {x['zwak']}" for x in ander], "tekst": tekst, "geschreven_door": "taalmodel" if tekst else "vaste regels"}


def voer_uit(markt, mt5, afdeling, met_model=False, melden=lambda *_: None):
    """Doorloopt de procedure voor één markt en geeft het dossier. Het besluit is BUY, SELL of NO TRADE."""
    if markt not in MARKTEN:
        raise ValueError("Onbekende markt")
    D = {"markt": markt, "t": time.time(), "stappen": [], "besluit": "NO TRADE", "reden": ""}

    def stap(nr, naam, wie, tekst, goed=True, **meer):
        D["stappen"].append({"nr": nr, "naam": naam, "wie": wie, "tekst": tekst, "goed": bool(goed), **meer})
        melden("stap", {"markt": markt, "nr": nr, "naam": naam})

    keuze, order, besluit = None, None, None
    cijfers = 5 if MARKTEN[markt].soort == "valuta" else 2
    try:
        with M.taak(M.SPECIALIST[markt], "Marktgegevens verzamelen", markt) as u:
            K = {tf: koersen(mt5, markt, tf) for tf in TIJDFRAMES}
            bron = K["H1"][1]
            try:
                koers = mt5.koers(markt) if mt5.leeft() else None
            except NietVerbonden:
                koers = None
            D.update(bron=bron, koers=koers, spec=mt5.contract(markt) if koers else None)
            u["tekst"] = f"{sum(d is not None for d, _ in K.values())} tijdframes uit {bron}"
            stap(1, "Marktgegevens verzamelen", M.SPECIALIST[markt], u["tekst"], bron != "GEEN DATA")
        with M.taak("kwaliteit", "Gegevens keuren", markt) as u:
            Q = {tf: A.kwaliteit(d, tf, data.server_nu()) for tf, (d, _) in K.items()}
            live = bool(koers and koers["leeftijd"] <= risico.grenzen()["koers_oud_s"]) and bron == "MetaTrader 5"
            nodig = [tf for tf in ("M15", "H1", "D1") if not Q[tf]["goed"]]
            D.update(kwaliteit=Q, live=live)
            u["tekst"] = "Koersen zijn vers en compleet" if live and not nodig else "Niet geschikt om te handelen: " + ("geen verse live koers" if not live else "; ".join(f"{t} {Q[t]['reden']}" for t in nodig))
            stap(2, "Kwaliteit controleren", "kwaliteit", u["tekst"], live and not nodig)
            handelbaar = live and not nodig
        if K["H1"][0] is None:
            raise Stop("GEEN DATA voor deze markt")
        with M.taak("technisch", "Technische analyse", markt) as u:
            T = {tf: A.tijdframe(d, cijfers) for tf, (d, _) in K.items()}
            F = [f for tf in ("H1", "H4", "D1") for f in A.feiten(tf, T[tf])]
            r = int(np.sign(sum(f["kant"] for f in F if f["soort"] in ("trend_ema", "momentum"))))
            D["analyse"] = T
            u["tekst"] = f"Beeld is {A.NAMEN[r]}. " + "; ".join(f["tekst"] for f in F if f["soort"] in ("trend_ema", "momentum"))[:400]
            stap(3, "Technische analyse", "technisch", u["tekst"], richting=r)
        for wie, soort, naam in (("smc", "smc", "Smart Money Concepts"), ("price_action", "price_action", "Price action")):
            with M.taak(wie, naam, markt) as u:
                x = [f for f in F if f["soort"] == soort]
                k = int(np.sign(sum(f["kant"] for f in x)))
                h = T["H1"] or {}
                u["tekst"] = "; ".join(f["tekst"] for f in x) or "Geen duidelijk signaal"
                if wie == "price_action":
                    u["tekst"] += f". Steun {', '.join(str(n['prijs']) for n in h.get('steun', [])) or 'onbekend'}; weerstand {', '.join(str(n['prijs']) for n in h.get('weerstand', [])) or 'onbekend'}"
                stap(3, naam, wie, u["tekst"], richting=k)
                if live:
                    M.voorspel(wie, markt, k, koers["bied"])
        if live:
            M.voorspel("technisch", markt, r, koers["bied"])
        with M.taak("scalping", "Kosten voor korte trades meten", markt) as u:
            a = (T["M5"] or {}).get("atr")
            u["tekst"] = f"Spread is {koers['spread'] / a:.0%} van de gemiddelde M5-beweging" if koers and a else "Geen live spread om te meten"
            stap(3, "Scalping", "scalping", u["tekst"])
        with M.taak("fundamenteel", "Rente en dollar", markt) as u:
            rente, _, _ = bronnen.gegevens("rentes")
            if rente and len(rente) > 5:
                v = rente[-1]["10j"] - rente[-6]["10j"]
                u["tekst"] = f"Amerikaanse 10-jaarsrente {rente[-1]['10j']:.2f}% op {rente[-1]['datum']}, {v:+.2f} punt in vijf dagen"
                if abs(v) >= .1 and MARKTEN[markt].soort == "metaal":
                    F.append({"soort": "rente", "kant": -int(np.sign(v)), "tekst": f"10-jaarsrente bewoog {v:+.2f} punt in vijf dagen"})
            else:
                u["tekst"] = "GEEN DATA over rentes"
            stap(4, "Fundamentele analyse", "fundamenteel", u["tekst"], bool(rente))
        with M.taak("macro", "Economische kalender", markt) as u:
            nieuws, vers = bronnen.rond_nieuws(markt, risico.grenzen()["nieuws_minuten"])
            kal, _, _ = bronnen.gegevens("kalender")
            straks = [x for x in kal or [] if x["belang"] == 3 and x["valuta"] in bronnen.VALUTA[markt] and 0 < x["t"] - time.time() < 86400]
            D["agenda"] = straks[:6]
            u["tekst"] = "Kalender is niet bijgewerkt" if not vers else "Nu belangrijk nieuws: " + "; ".join(nieuws) if nieuws else f"{len(straks)} belangrijke berichten in de komende 24 uur"
            stap(5, "Economische gebeurtenissen", "macro", u["tekst"], vers and not nieuws)
        with M.taak("nieuws", "Nieuws lezen", markt) as u:
            kop = bronnen.koppen(markt)
            D["nieuws"] = [{k: x[k] for k in ("titel", "bron", "link", "t")} for x in kop[:8]]
            u["tekst"] = f"{len(kop)} koppen in 48 uur"
            stap(5, "Nieuws", "nieuws", u["tekst"])
        with M.taak("sentiment", "Toon meten", markt) as u:
            s = sum(bronnen.toon(x["titel"]) for x in kop)
            angst, _, _ = bronnen.gegevens("angst")
            u["tekst"] = f"Koppen: saldo {s:+d} van {len(kop)}" + (f". Fear & Greed {angst[0]['waarde']} ({angst[0]['naam']})" if angst and MARKTEN[markt].soort == "crypto" else "") + ". Dit is een telling en geen bewezen voorspeller."
            stap(5, "Sentiment", "sentiment", u["tekst"])
        with M.taak("quant", "Marktregime bepalen", markt) as u:
            D["regime"] = A.regime(K["D1"][0])
            u["tekst"] = f"{D['regime'] or 'Onbekend'}; sessie: {', '.join(A.sessie(data.server_nu()))}"
            stap(6, "Marktregime", "quant", u["tekst"], bool(D["regime"]))
        with M.taak("strategie", "Strategieën selecteren", markt) as u:
            alle = kandidaten(markt)
            uit = set(db.lees("strategie_uit", []) or [])
            raak = []
            for k in alle if handelbaar else []:
                if f"{k['naam']}|{markt}" in uit:
                    continue
                with M.taak("ml", "Model trainen en voorspellen", markt) if k["strategie"] == "ml_gbm" else _niets():
                    x = sein_nu(mt5, k)
                if x and x[0] and x[1] > 0:
                    raak.append((k, x))
            raak.sort(key=lambda q: (q[0]["oordeel"] != "GOEDGEKEURD", -q[0]["walk_forward"]["sharpe"]))
            D["strategieen"] = [{"naam": k["naam"], "oordeel": k["oordeel"], "sein": next((x[0] for q, x in raak if q is k), 0)} for k in alle]
            keuze = raak[0] if raak else None
            u["tekst"] = f"{len(alle)} strategieën mogen op demo meedoen, {len(raak)} geven nu een signaal" if handelbaar else f"{len(alle)} strategieën mogen op demo meedoen; zonder verse koers geen signaal"
            stap(7, "Strategieën selecteren", "strategie", u["tekst"], bool(keuze))
        koop, verkoop = _weeg(F, 1, markt), _weeg(F, -1, markt)
        D["debat"] = {}
        for nr, wie, naam, zelf, ander in ((8, "bull", "kopen", koop, verkoop), (9, "bear", "verkopen", verkoop, koop)):
            with M.taak(wie, f"Pleidooi voor {naam}", markt) as u:
                D["debat"][wie] = _debat(M.TEAM[wie]["naam"], naam, zelf, ander, met_model)
                u["tekst"] = D["debat"][wie]["tekst"] or "; ".join(x["tekst"] for x in zelf) or f"Geen feiten die voor {naam} pleiten"
                stap(nr, M.TEAM[wie]["naam"], wie, u["tekst"])
        stap(10, "Kritiek op elkaar", "bull", f"{len(D['debat']['bull']['kritiek'])} keer kritiek van de bull, {len(D['debat']['bear']['kritiek'])} keer van de bear")
        if not keuze:
            raise Stop("Geen verse live koers" if not live else "Gegevens onvoldoende" if nodig else "Geen enkele toegestane strategie geeft nu een signaal")
        k, (kant, stop, doel, uren, kaars) = keuze
        with M.taak("quant", "Historisch bewijs wegen", markt) as u:
            e = k["eindtest"]
            u["tekst"] = f"{k['naam']}: {e['trades']} trades in de eindtest, gemiddeld {e['expectancy_R']:+.2f}R, 95% tussen {e['expectancy_95'][0]:+.2f} en {e['expectancy_95'][1]:+.2f}R. Na correctie voor {k['proeven_totaal']} pogingen is de kans dat dit geen toeval is {k['deflated_sharpe']:.0%}."
            stap(11, "Historische resultaten", "quant", u["tekst"], e["expectancy_R"] > 0)
        with M.taak("backtest", "Cijfers aanleveren", markt) as u:
            u["tekst"] = f"Validatie {k['validatie']['expectancy_R']:+.2f}R, doorlopende test {k['walk_forward']['expectancy_R']:+.2f}R, eindtest bij dubbele kosten {k['eindtest_kosten']['x2']:+.2f}R"
            stap(11, "Backtest", "backtest", u["tekst"])
        with M.taak("portefeuille", "Samenhang bekijken", markt) as u:
            p = afdeling.posities()
            c = A.correlaties({m: koersen(mt5, m, "D1", 90)[0] for m in {markt, *(x["markt"] for x in p if x["markt"] in MARKTEN)}})
            dubbel = [x["markt"] for x in p if (c.get(markt, {}).get(x["markt"]) or 0) * x["richting"] * kant > .8 and x["markt"] != markt]
            u["tekst"] = f"{len(p)} trades open" + (f"; bijna dezelfde trade als {', '.join(dubbel)}" if dubbel else "; geen dubbele blootstelling")
            stap(12, "Portefeuille", "portefeuille", u["tekst"], not dubbel)
        with M.taak("risk", "Risico laten controleren", markt) as u:
            koers = mt5.koers(markt)
            instap = koers["laat"] if kant > 0 else koers["bied"]
            order = risico.Order(uitvoering.rekening(), markt, koers["symbool"], kant, round(instap - kant * stop, cijfers), round(instap + kant * stop * doel, cijfers), k["naam"], f"{uitvoering.rekening()}|{k['naam']}|{markt}|{kaars}", risico.grenzen()["per_trade"])
            besluit = afdeling.keur(order)
            D["risico"] = {"goed": besluit.goed, "lots": besluit.lots, "bedrag": besluit.risico, "redenen": besluit.redenen, "controles": besluit.controles}
            D["order"] = {"richting": kant, "instap": instap, "stop": order.stop, "doel": order.doel, "uren": uren, "strategie": k["naam"], "oordeel": k["oordeel"]}
            u["tekst"] = f"Akkoord: {besluit.lots:g} lot, risico {besluit.risico:.2f}" if besluit.goed else "VETO: " + "; ".join(besluit.redenen)
            stap(12, "Riskmanager", "risk", u["tekst"], besluit.goed)
        with M.taak("kwaliteit", "Dossier keuren", markt) as u:
            mis = [n for n in range(1, 13) if not any(s["nr"] == n for s in D["stappen"])]
            slecht = [s["naam"] for s in D["stappen"] if not s["goed"]]
            u["tekst"] = "Dossier is compleet" if not mis and not slecht else f"Dossier niet in orde: {', '.join(slecht) or 'stap ontbreekt'}"
            stap(13, "Dossier keuren", "kwaliteit", u["tekst"], not mis and not slecht)
        with M.taak("emy", "Besluit nemen", markt) as u:
            if mis or slecht:
                D["reden"] = "Niet handelen, want niet in orde: " + ", ".join(slecht)
            else:
                D["besluit"] = "BUY" if kant > 0 else "SELL"
                D["reden"] = f"{k['naam']} geeft een signaal, het dossier is compleet en het risicosysteem is akkoord."
                if k["oordeel"] != "GOEDGEKEURD":
                    D["reden"] += " Let op: deze strategie is kandidaat, nog niet bewezen. Alleen voor papier en demo."
            u["tekst"] = D["besluit"] + ". " + D["reden"]
            stap(13, "Oordeel van Emy", "emy", u["tekst"], D["besluit"] != "NO TRADE")
    except Stop as e:
        with M.taak("emy", "Besluit nemen", markt) as u:
            D["reden"] = str(e)
            u["tekst"] = "NO TRADE. " + str(e)
            stap(13, "Oordeel van Emy", "emy", u["tekst"], False)
    except NietVerbonden as e:
        D["reden"] = f"Verbinding weggevallen: {e}"
    stap(14, "Besluit", "emy", D["besluit"], D["besluit"] != "NO TRADE")
    id_ = db.doe("INSERT INTO voorstellen(t,markt,besluit,reden,dossier) VALUES(?,?,?,?,?)", D["t"], markt, D["besluit"], D["reden"], json.dumps(D, default=str))
    if D["besluit"] != "NO TRADE":
        try:
            with M.taak("uitvoering", "Order laten plaatsen", markt) as u:
                r = afdeling.plaats(order, besluit, uren, id_)
                u["tekst"] = f"{r['status']} {r['tekst']}".strip()
                D["uitvoering"] = r
                stap(15, "Uitvoeren op demo", "uitvoering", u["tekst"], r["status"] == "open")
        except (PermissionError, NietVerbonden) as e:
            D["uitvoering"] = {"status": "geweigerd", "tekst": str(e)}
            stap(15, "Uitvoeren op demo", "uitvoering", str(e), False)
        db.doe("UPDATE voorstellen SET dossier=? WHERE id=?", json.dumps(D, default=str), id_)
    D["id"] = id_
    db.log("besluit", f"{markt}: {D['besluit']}. {D['reden']}", "emy", voorstel=id_)
    return D


class _niets:
    def __enter__(self):
        return {}

    def __exit__(self, *_):
        return False


def evalueer():
    """Stap 16: elke gesloten trade vergelijken met de verwachting van zijn strategie."""
    for o in db.rijen("SELECT * FROM orders WHERE status='gesloten' AND evaluatie NOT LIKE '%verwacht%'"):
        with M.taak("kwaliteit", "Trade evalueren", o["markt"]) as u:
            r = o["resultaat"] / o["risico"] if o["risico"] else 0
            x = db.rij("SELECT rapport FROM onderzoek WHERE strategie=? AND markt=?", o["strategie"], o["markt"])
            v = json.loads(x["rapport"])["eindtest"] if x else None
            soort = "winst" if r > 0 else "verlies groter dan gepland" if r < -1.15 else "normaal verlies"
            e = {**json.loads(o["evaluatie"] or "{}"), "R": round(r, 2), "soort": soort, "verwacht": v["expectancy_R"] if v else None}
            db.doe("UPDATE orders SET evaluatie=? WHERE id=?", json.dumps(e), o["id"])
            if soort != "winst":
                db.fout("uitvoering" if "groter" in soort else "strategie", soort, f"{o['markt']} {o['strategie']}: {r:+.2f}R")
            u["tekst"] = f"{o['markt']}: {r:+.2f}R, {soort}"
