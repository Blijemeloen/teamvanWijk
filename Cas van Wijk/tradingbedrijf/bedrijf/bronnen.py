"""Openbare bronnen: agenda, nieuws, rentes en sentiment. Alles van internet is onbetrouwbare tekst: het wordt ingekort, ontdaan van opmaak en nooit uitgevoerd."""
import csv
import datetime as dt
import email.utils
import html
import io
import json
import re
import time
import xml.etree.ElementTree as ET

import httpx

from . import db

KOP = {"User-Agent": "Mozilla/5.0 (compatible; rss-reader)"}
AGENDA = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
# naam -> (adres, officieel)
NIEUWS = {
    "Federal Reserve": ("https://www.federalreserve.gov/feeds/press_all.xml", True), "ECB": ("https://www.ecb.europa.eu/rss/press.html", True),
    "Bank of England": ("https://www.bankofengland.co.uk/rss/news", True), "Bank of Japan": ("https://www.boj.or.jp/en/rss/whatsnew.xml", True),
    "investingLive": ("https://www.investinglive.com/feed/news", False), "BBC Business": ("https://feeds.bbci.co.uk/news/business/rss.xml", False),
}
VALUTA = {"XAUUSD": ("USD",), "EURUSD": ("EUR", "USD"), "GBPUSD": ("GBP", "USD"), "USDJPY": ("USD", "JPY"), "NAS100": ("USD",), "US30": ("USD",), "SP500": ("USD",), "BTCUSD": ("USD",), "ETHUSD": ("USD",)}
WOORDEN = {"XAUUSD": r"\bgold\b|bullion|\bXAU", "EURUSD": r"\beuro\b|\bECB\b|eurozone|\bEUR", "GBPUSD": r"\bpound\b|sterling|bank of england|\bBOE\b|\bGBP", "USDJPY": r"\byen\b|\bBOJ\b|bank of japan|\bJPY",
           "NAS100": r"nasdaq|tech stocks|nvidia", "US30": r"\bdow\b|wall street", "SP500": r"s&p|wall street|us stocks", "BTCUSD": r"bitcoin|\bBTC\b|crypto", "ETHUSD": r"ethereum|\bETH\b|crypto"}
OP = r"\b(rise[sn]?|rising|rall(?:y|ies|ied)|gain(?:s|ed)?|jump(?:s|ed)?|surge[sd]?|climb(?:s|ed)?|higher|record high|soar(?:s|ed)?)\b"
NEER = r"\b(fall(?:s|en|ing)?|fell|drop(?:s|ped)?|slide[sd]?|slump(?:s|ed)?|tumble[sd]?|lower|declin(?:e|es|ed)|plunge[sd]?|sink(?:s|ing)?|sank)\b"


def _haal(url, maximaal=3_000_000):
    with httpx.stream("GET", url, headers=KOP, timeout=20, follow_redirects=True) as r:
        r.raise_for_status()
        b = b""
        for x in r.iter_bytes():
            b += x
            if len(b) > maximaal:
                raise ValueError("Bron is te groot")
        return b


def schoon(t, n=400):
    t = re.sub(r"<(script|style).*?</\1>", " ", html.unescape(t or ""), flags=re.S | re.I)
    t = re.sub(r"[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]+", " ", re.sub(r"<[^>]*>", " ", t))
    return re.sub(r"\s+", " ", t).strip()[:n]


def lees_rss(b):
    if re.search(rb"<!ENTITY", b[:100000], re.I):
        raise ValueError("Bron bevat verboden onderdelen")
    uit = []
    for i in ET.fromstring(b.lstrip()).iter():
        if i.tag.split("}")[-1] not in ("item", "entry"):
            continue
        v = {k.tag.split("}")[-1]: (k.text or k.get("href") or "") for k in i}
        d = v.get("pubDate") or v.get("date") or v.get("published") or v.get("updated") or ""
        try:
            t = email.utils.parsedate_to_datetime(d.strip())
        except (ValueError, TypeError):
            try:
                t = dt.datetime.fromisoformat(d.strip().replace("Z", "+00:00"))
            except ValueError:
                t = None
        if t and t.tzinfo is None:
            t = t.replace(tzinfo=dt.timezone.utc)
        link = v.get("link", "").strip()
        uit.append({"titel": schoon(v.get("title"), 240), "tekst": schoon(v.get("description") or v.get("summary")), "link": link if link.startswith("https://") or link.startswith("http://") else "", "t": t.timestamp() if t else None})
    return [x for x in uit if x["titel"]]


def lees_agenda(b):
    uit = []
    for x in json.loads(b):
        t = dt.datetime.fromisoformat(x["date"])
        uit.append({"t": t.timestamp(), "titel": schoon(x["title"], 120), "valuta": schoon(x["country"], 5), "belang": {"High": 3, "Medium": 2, "Low": 1}.get(x.get("impact"), 0), "verwacht": schoon(x.get("forecast"), 20), "vorige": schoon(x.get("previous"), 20)})
    if not uit:
        raise ValueError("Agenda is leeg")
    return sorted(uit, key=lambda x: x["t"])


def lees_rentes(b):
    r = list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
    uit = [{"datum": dt.datetime.strptime(x["Date"], "%m/%d/%Y").date().isoformat(), **{k: float(x[v]) for k, v in (("2j", "2 Yr"), ("5j", "5 Yr"), ("10j", "10 Yr"), ("30j", "30 Yr"), ("3m", "3 Mo")) if x.get(v)}} for x in r]
    return sorted(uit, key=lambda x: x["datum"])


def _rente_adres():
    j = dt.date.today().year
    return f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{j}/all?type=daily_treasury_yield_curve&field_tdr_date_value={j}&page&_format=csv"


def _angst(b):
    return [{"waarde": int(x["value"]), "naam": schoon(x["value_classification"], 30), "t": int(x["timestamp"])} for x in json.loads(b)["data"]]


# naam -> (functie, hoe vaak in seconden)
TAKEN = {"kalender": (lambda: lees_agenda(_haal(AGENDA)), 3 * 3600), "rentes": (lambda: lees_rentes(_haal(_rente_adres())), 6 * 3600),
         "angst": (lambda: _angst(_haal("https://api.alternative.me/fng/?limit=30")), 6 * 3600), "nieuws": (None, 900)}


def _nieuws():
    uit, stand = [], {}
    for naam, (url, officieel) in NIEUWS.items():
        try:
            x = [{**i, "bron": naam, "officieel": officieel} for i in lees_rss(_haal(url))[:40]]
            uit += x
            stand[naam] = {"goed": True, "berichten": len(x), "t": time.time()}
        except Exception as e:
            stand[naam] = {"goed": False, "reden": f"{type(e).__name__}: {str(e)[:120]}", "t": time.time()}
    db.zet("nieuwsbronnen", stand)
    if not uit:
        raise ValueError("Geen enkele nieuwsbron bereikbaar")
    return sorted(uit, key=lambda x: -(x["t"] or 0))


def ververs(alles=False):
    """Haalt op wat verlopen is. Een mislukte bron houdt zijn oude gegevens met de oude tijd erbij."""
    nieuw = []
    for naam, (f, om) in TAKEN.items():
        s = db.lees("bron:" + naam) or {}
        if not alles and time.time() - max(s.get("t", 0), s.get("probeer", 0)) < (om if not s.get("fout") else min(om, 900)):
            continue
        try:
            db.zet("bron:" + naam, {"t": time.time(), "data": (f or _nieuws)()})
            nieuw.append(naam)
        except Exception as e:
            db.zet("bron:" + naam, {**s, "probeer": time.time(), "fout": f"{type(e).__name__}: {str(e)[:160]}"})
            db.log("bron", f"{naam} niet opgehaald: {type(e).__name__}", "Nieuwsanalist")
    return nieuw


def gegevens(naam):
    s = db.lees("bron:" + naam) or {}
    return s.get("data"), s.get("t"), s.get("fout")


def rond_nieuws(markt, minuten):
    """Belangrijke berichten binnen het venster, en of de agenda nog te vertrouwen is."""
    d, t, _ = gegevens("kalender")
    nu = time.time()
    vers = bool(d) and nu - t < 12 * 3600 and max(x["t"] for x in d) > nu - 3 * 86400
    return [f"{x['titel']} ({x['valuta']})" for x in d or [] if x["belang"] == 3 and x["valuta"] in (*VALUTA[markt], "All") and abs(x["t"] - nu) <= minuten * 60], vers


def koppen(markt, uren=48):
    d, _, _ = gegevens("nieuws")
    nu = time.time()
    return [x for x in d or [] if x["t"] and 0 <= nu - x["t"] < uren * 3600 and re.search(WOORDEN[markt], x["titel"] + " " + x["tekst"], re.I)]


def toon(titel):
    """1, -1 of 0: stijgende of dalende woorden in een kop. Een telling, geen bewezen voorspeller."""
    a, b = bool(re.search(OP, titel, re.I)), bool(re.search(NEER, titel, re.I))
    return a - b
