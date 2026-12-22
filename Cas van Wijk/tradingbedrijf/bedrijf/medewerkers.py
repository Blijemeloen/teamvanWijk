"""De 24 medewerkers: functie, taken, kennis en toegang. Prestaties komen alleen uit taken die echt zijn uitgevoerd."""
import json
import time
from contextlib import contextmanager

from . import db

# sleutel: (naam, functie, omschrijving, taken, kennis, toegang, toetsonderdelen)
TEAM = {k: dict(zip(("naam", "omschrijving", "taken", "kennis", "toegang", "onderdelen"), v)) for k, v in {
    "emy": ("Emy, Deskmanager", "Eindverantwoordelijk. Weegt het hele dossier en besluit: kopen, verkopen of niet handelen.", ["Voorstel beoordelen", "Besluit nemen en uitleggen"], ["Procedure", "Verwachting", "Risicoregels"], ["Dossiers", "Voorstellen", "Kennisbank"], ["verwachting", "risicogrens", "bewijs", "besluit"]),
    "technisch": ("Technisch analist", "Leest trend, momentum en volatiliteit op alle tijdframes.", ["Indicatoren berekenen", "Richting vastleggen"], ["EMA, SMA, RSI, MACD, ADX, ATR, Bollinger, VWAP"], ["Koersen", "Indicatoren"], ["trend", "rsi", "atr", "bewijs"]),
    "fundamenteel": ("Fundamenteel analist", "Volgt rente en dollar en wat die voor een markt betekenen.", ["Rentes vergelijken", "Dollar volgen"], ["Amerikaanse rentes", "Dollarindex"], ["Rentes", "Koersen"], ["rente", "dollar", "correlatie", "bewijs"]),
    "macro": ("Macro-economisch analist", "Bewaakt de economische kalender en de rentecurve.", ["Kalender lezen", "Rentecurve berekenen"], ["Kalender", "Centrale banken"], ["Kalender", "Rentes"], ["rente", "curve", "nieuwsvenster", "bewijs"]),
    "nieuws": ("Nieuwsanalist", "Leest nieuws van centrale banken en financiële media.", ["Nieuws ophalen", "Koppen per markt verzamelen"], ["Bronnen", "Betrouwbaarheid"], ["Nieuwsbronnen", "Kennisbank"], ["nieuwsvenster", "bron", "dollar", "bewijs"]),
    "sentiment": ("Sentimentanalist", "Telt de toon van koppen en volgt de Fear & Greed Index voor crypto.", ["Toon tellen", "Uitersten melden"], ["Fear & Greed", "Koppen"], ["Nieuwsbronnen", "Fear & Greed"], ["bron", "steekproef", "correlatie", "bewijs"]),
    "xauusd": ("XAUUSD-specialist", "Verzorgt de gegevens en het beeld van goud.", ["Koersen van goud verzamelen", "Goud en dollar vergelijken"], ["Goud", "Contract van goud"], ["MetaTrader 5", "Historie"], ["lots", "rr", "dollar", "sessie"]),
    "forex": ("Forexspecialist", "Verzorgt de gegevens en het beeld van valutaparen.", ["Koersen van valuta verzamelen", "Sessies volgen"], ["Valutaparen", "Pips"], ["MetaTrader 5", "Historie"], ["pips", "lots", "sessie", "dollar"]),
    "crypto": ("Cryptocurrency-specialist", "Verzorgt de gegevens en het beeld van Bitcoin en Ethereum.", ["Koersen van crypto verzamelen"], ["Bitcoin", "Ethereum", "Handel in het weekend"], ["MetaTrader 5", "Historie"], ["lots", "atr", "drawdown", "correlatie"]),
    "index": ("Indicespecialist", "Verzorgt de gegevens en het beeld van NAS100, US30 en S&P 500.", ["Koersen van indexen verzamelen"], ["Indexen", "Opening van New York"], ["MetaTrader 5", "Historie"], ["sessie", "lots", "atr", "correlatie"]),
    "smc": ("Smart Money Concepts-specialist", "Zoekt structuurbreuken, sweeps, fair value gaps en orderblocks volgens vaste regels.", ["Structuur bepalen", "Zones vastleggen"], ["BOS", "CHoCH", "FVG", "Orderblocks"], ["Koersen"], ["structuur", "fvg", "rr", "bewijs"]),
    "price_action": ("Price Action-specialist", "Zoekt kaarspatronen, steun, weerstand en Fibonacci-niveaus.", ["Patronen herkennen", "Niveaus bepalen"], ["Kaarspatronen", "Steun en weerstand"], ["Koersen"], ["kaars", "fibonacci", "rr", "bewijs"]),
    "scalping": ("Scalping-specialist", "Meet of de kosten klein genoeg zijn voor korte trades.", ["Spread met beweging vergelijken"], ["Spread", "Sessies"], ["Live koers", "Koersen"], ["kosten", "sessie", "atr", "verwachting"]),
    "quant": ("Quantitative researcher", "Bepaalt het marktregime en beoordeelt of historische cijfers iets bewijzen.", ["Regime bepalen", "Bewijs wegen"], ["Statistiek", "Toeval bij veel tests"], ["Onderzoek", "Koersen"], ["steekproef", "verwachting", "drawdown", "bewijs"]),
    "ml": ("Machine learning engineer", "Traint modellen op oude koersen en meet ze op koersen die ze niet kenden.", ["Model trainen", "Voorspelling meten"], ["Gradient boosting", "Uitdijend venster"], ["Historie", "Modellen"], ["vooruitkijken", "steekproef", "overfit", "bewijs"]),
    "strategie": ("Strategieontwikkelaar", "Bedenkt regels, laat ze testen en kiest welke voor een markt mogen meedoen.", ["Hypotheses opstellen", "Strategieën selecteren"], ["Strategiefamilies", "Afkeurregels"], ["Onderzoek", "Kennisbank"], ["overfit", "verwachting", "rr", "bewijs"]),
    "backtest": ("Backtesting-specialist", "Voert de tests uit en meldt de cijfers met kosten.", ["Backtests draaien", "Cijfers aanleveren"], ["Kosten", "Walk-forward", "Monte Carlo"], ["Historie", "Onderzoek"], ["vooruitkijken", "kosten", "drawdown", "winstfactor"]),
    "bull": ("Bull researcher", "Zoekt de sterkste argumenten voor kopen en valt het beer-verhaal aan.", ["Koop verdedigen", "Verkoop bekritiseren"], ["Alle feiten in het dossier"], ["Dossiers"], ["bewijs", "steekproef", "rr", "besluit"]),
    "bear": ("Bear researcher", "Zoekt de sterkste argumenten voor verkopen en valt het stier-verhaal aan.", ["Verkoop verdedigen", "Koop bekritiseren"], ["Alle feiten in het dossier"], ["Dossiers"], ["bewijs", "steekproef", "rr", "besluit"]),
    "risk": ("Riskmanager", "Legt elk voorstel voor aan het risicosysteem en heeft altijd vetorecht.", ["Risico laten berekenen", "Veto geven"], ["Risicogrenzen", "Positiegrootte"], ["Risicosysteem (alleen lezen)", "Rekening"], ["risicogrens", "lots", "drawdown", "martingale"]),
    "portefeuille": ("Portefeuillemanager", "Bekijkt samenhang tussen markten en wat er al open staat.", ["Correlaties berekenen", "Spreiding bewaken"], ["Correlatie", "Open risico"], ["Posities", "Koersen"], ["correlatie", "risicogrens", "drawdown", "lots"]),
    "uitvoering": ("Order execution specialist", "Laat goedgekeurde demo-orders versturen en controleert de uitvoering.", ["Order laten plaatsen", "Uitvoering controleren"], ["Ordersoorten", "Slippage"], ["Orderafdeling (alleen na goedkeuring)"], ["kosten", "pips", "lots", "martingale"]),
    "kwaliteit": ("Kwaliteitscontroleur", "Keurt gegevens en dossiers en beoordeelt trades achteraf.", ["Gegevens keuren", "Dossier keuren", "Trades evalueren"], ["Datakwaliteit", "Procedure"], ["Logboek", "Dossiers", "Koersen"], ["vooruitkijken", "bron", "steekproef", "bewijs"]),
    "opleiding": ("Opleidingsmanager", "Toetst alle medewerkers en houdt hun niveau bij.", ["Toetsen afnemen", "Niveaus bepalen"], ["Socratic-tutor van Jane Street"], ["Toetsen", "Kennisbank"], ["bewijs", "steekproef", "verwachting", "bron"]),
}.items()}
SPECIALIST = {"XAUUSD": "xauusd", "EURUSD": "forex", "GBPUSD": "forex", "USDJPY": "forex", "NAS100": "index", "US30": "index", "SP500": "index", "BTCUSD": "crypto", "ETHUSD": "crypto"}
_bezig = {}
luister = []          # functies die een wijziging doorgeven aan het scherm


@contextmanager
def taak(wie, wat, markt=""):
    """Legt één echte taak vast, met begin, einde en uitkomst. `uit` krijgt het resultaat."""
    if wie not in TEAM:
        raise KeyError(wie)
    uit, begin = {}, time.time()
    _bezig[wie] = {"taak": wat, "markt": markt, "t": begin}
    for f in luister:
        f("taak", {"wie": wie, "taak": wat, "markt": markt})
    fout = None
    try:
        yield uit
    except Exception as e:
        fout = f"{type(e).__name__}: {e}"
        db.fout(wie, "taak mislukt", f"{wat}: {fout}")
        raise
    finally:
        _bezig.pop(wie, None)
        db.doe("INSERT INTO taken(wie,taak,markt,begin,einde,uitkomst,fout,resultaat) VALUES(?,?,?,?,?,?,?,?)", wie, wat, markt, begin, time.time(), str(uit.get("tekst", ""))[:1500], fout, json.dumps(uit.get("data"), default=str)[:20000] if uit.get("data") is not None else None)


def voorspel(wie, markt, richting, prijs, uren=24):
    """Bewaart een richting die later aan de echte koers wordt gemeten. Hoogstens één openstaande per medewerker en markt."""
    if richting and not db.rij("SELECT 1 x FROM voorspellingen WHERE wie=? AND markt=? AND goed IS NULL", wie, markt):
        db.doe("INSERT INTO voorspellingen(wie,markt,t,richting,prijs,tot) VALUES(?,?,?,?,?,?)", wie, markt, time.time(), richting, prijs, time.time() + uren * 3600)


def meet_voorspellingen(prijs_nu):
    """prijs_nu(markt) geeft een verse koers of None. Te laat gemeten telt niet mee."""
    for v in db.rijen("SELECT * FROM voorspellingen WHERE goed IS NULL AND tot<=?", time.time()):
        if time.time() - v["tot"] > 6 * 3600:
            db.doe("UPDATE voorspellingen SET goed=-1 WHERE id=?", v["id"])
            continue
        p = prijs_nu(v["markt"])
        if p:
            goed = int((p - v["prijs"]) * v["richting"] > 0)
            db.doe("UPDATE voorspellingen SET eindprijs=?, goed=? WHERE id=?", p, goed, v["id"])
            if not goed:
                db.fout(v["wie"], "richting fout", f"{v['markt']}: {'omhoog' if v['richting'] > 0 else 'omlaag'} verwacht, koers ging van {v['prijs']:.5g} naar {p:.5g}")


def ondergrens(goed, n):
    """Onderkant van het 95%-gebied (Wilson)."""
    if not n:
        return None
    p, z = goed / n, 1.96
    return (p + z * z / 2 / n - z * ((p * (1 - p) + z * z / 4 / n) / n) ** .5) / (1 + z * z / n)


def overzicht():
    t = {x["wie"]: x for x in db.rijen("SELECT wie, SUM(n) n, SUM(fout) fout, SUM(duur)/SUM(n) duur, MAX(laatst) laatst FROM (SELECT wie, COUNT(*) n, SUM(fout IS NOT NULL) fout, SUM(einde-begin) duur, MAX(einde) laatst FROM taken GROUP BY wie UNION ALL SELECT wie, n, fout, duur, NULL FROM taken_oud) GROUP BY wie")}
    v = {x["wie"]: x for x in db.rijen("SELECT wie, SUM(goed=1) goed, SUM(goed>=0) n FROM voorspellingen WHERE goed IS NOT NULL GROUP BY wie")}
    f = {x["wie"]: x["n"] for x in db.rijen("SELECT wie, COUNT(*) n FROM fouten GROUP BY wie")}
    from . import opleiding
    uit = []
    for k, m in TEAM.items():
        a, b = t.get(k), v.get(k) or {"goed": 0, "n": 0}
        uit.append({"id": k, **m, "stand": "ACTIEF" if k in _bezig else "INACTIEF", "bezig": _bezig.get(k), "taken_gedaan": a["n"] if a else 0, "mislukt": a["fout"] if a else 0, "duur": round(a["duur"], 2) if a else None, "laatst": a["laatst"] if a else None,
                    "richting_goed": b["goed"] or 0, "richting_gemeten": b["n"] or 0, "richting_ondergrens": ondergrens(b["goed"] or 0, b["n"] or 0), "fouten": f.get(k, 0), "niveaus": opleiding.niveaus(k)})
    return uit


def dossier(wie):
    if wie not in TEAM:
        raise KeyError(wie)
    return {"taken": db.rijen("SELECT taak,markt,begin,einde,uitkomst,fout FROM taken WHERE wie=? ORDER BY id DESC LIMIT 60", wie), "fouten": db.rijen("SELECT t,soort,tekst FROM fouten WHERE wie=? ORDER BY id DESC LIMIT 40", wie),
            "voorspellingen": db.rijen("SELECT markt,t,richting,prijs,eindprijs,goed FROM voorspellingen WHERE wie=? ORDER BY id DESC LIMIT 40", wie), "toetsen": db.rijen("SELECT t,onderdeel,vraag,antwoord,goed,model FROM toetsen WHERE wie=? ORDER BY id DESC LIMIT 40", wie)}
