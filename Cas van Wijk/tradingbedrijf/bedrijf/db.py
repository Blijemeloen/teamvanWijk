"""SQLite-opslag: logboek, analyses, voorstellen, orders, onderzoek en kennis."""
import json
import sqlite3
import threading
import time
from contextlib import contextmanager

from . import instellingen as inst

SCHEMA = """
CREATE TABLE IF NOT EXISTS stand(naam TEXT PRIMARY KEY, waarde TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS logboek(id INTEGER PRIMARY KEY, t REAL, soort TEXT, wie TEXT, tekst TEXT, gegevens TEXT);
CREATE INDEX IF NOT EXISTS logboek_t ON logboek(t);
CREATE TABLE IF NOT EXISTS taken(id INTEGER PRIMARY KEY, wie TEXT, taak TEXT, markt TEXT, begin REAL, einde REAL, uitkomst TEXT, fout TEXT, resultaat TEXT);
CREATE INDEX IF NOT EXISTS taken_wie ON taken(wie, begin);
CREATE TABLE IF NOT EXISTS taken_oud(wie TEXT PRIMARY KEY, n INTEGER, fout INTEGER, duur REAL);
CREATE TABLE IF NOT EXISTS voorspellingen(id INTEGER PRIMARY KEY, wie TEXT, markt TEXT, t REAL, richting INTEGER, prijs REAL, tot REAL, eindprijs REAL, goed INTEGER);
CREATE TABLE IF NOT EXISTS voorstellen(id INTEGER PRIMARY KEY, t REAL, markt TEXT, besluit TEXT, reden TEXT, dossier TEXT);
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, sleutel TEXT UNIQUE, t REAL, rekening TEXT, markt TEXT, symbool TEXT, richting INTEGER, lots REAL, instap REAL, stop REAL, doel REAL,
  risico REAL, status TEXT, ticket TEXT, strategie TEXT, voorstel INTEGER, sluit_t REAL, sluitprijs REAL, resultaat REAL, evaluatie TEXT, contract TEXT, max_tot REAL);
CREATE TABLE IF NOT EXISTS onderzoek(sleutel TEXT PRIMARY KEY, t REAL, strategie TEXT, markt TEXT, oordeel TEXT, rapport TEXT);
CREATE TABLE IF NOT EXISTS kennis(id INTEGER PRIMARY KEY, vinger TEXT UNIQUE, titel TEXT, tekst TEXT, bron TEXT, gepubliceerd TEXT, opgeslagen REAL, soort TEXT, stand TEXT, vector BLOB);
CREATE VIRTUAL TABLE IF NOT EXISTS kennis_zoek USING fts5(titel, tekst, content='kennis', content_rowid='id', tokenize='unicode61 remove_diacritics 2');
CREATE TRIGGER IF NOT EXISTS kennis_bij AFTER INSERT ON kennis BEGIN INSERT INTO kennis_zoek(rowid,titel,tekst) VALUES(new.id,new.titel,new.tekst); END;
CREATE TRIGGER IF NOT EXISTS kennis_weg AFTER DELETE ON kennis BEGIN INSERT INTO kennis_zoek(kennis_zoek,rowid,titel,tekst) VALUES('delete',old.id,old.titel,old.tekst); END;
CREATE TABLE IF NOT EXISTS conflicten(id INTEGER PRIMARY KEY, t REAL, a INTEGER, b INTEGER, uitleg TEXT, UNIQUE(a,b));
CREATE TABLE IF NOT EXISTS toetsen(id INTEGER PRIMARY KEY, t REAL, wie TEXT, onderdeel TEXT, vraag TEXT, antwoord TEXT, goed INTEGER, model TEXT);
CREATE TABLE IF NOT EXISTS fouten(id INTEGER PRIMARY KEY, t REAL, wie TEXT, soort TEXT, tekst TEXT);
"""
_plek = threading.local()
_schrijf = threading.RLock()


def verbinding():
    pad = str(inst.THUIS / "bedrijf.db")
    if getattr(_plek, "pad", None) != pad:
        inst.THUIS.mkdir(parents=True, exist_ok=True)
        c = sqlite3.connect(pad, timeout=30, isolation_level=None)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("PRAGMA synchronous=FULL")
        with _schrijf:
            c.executescript(SCHEMA)
        _plek.c, _plek.pad = c, pad
    return _plek.c


@contextmanager
def transactie():
    c = verbinding()
    with _schrijf:
        c.execute("BEGIN IMMEDIATE")
        try:
            yield c
        except BaseException:
            c.execute("ROLLBACK")
            raise
        c.execute("COMMIT")


def doe(sql, *p):
    with _schrijf:
        return verbinding().execute(sql, p).lastrowid


def rijen(sql, *p):
    return [dict(r) for r in verbinding().execute(sql, p)]


def rij(sql, *p):
    r = verbinding().execute(sql, p).fetchone()
    return dict(r) if r else None


def lees(naam, anders=None):
    r = rij("SELECT waarde FROM stand WHERE naam=?", naam)
    return json.loads(r["waarde"]) if r else anders


def zet(naam, waarde):
    doe("INSERT INTO stand VALUES(?,?) ON CONFLICT(naam) DO UPDATE SET waarde=excluded.waarde", naam, json.dumps(waarde))


def log(soort, tekst, wie="systeem", **gegevens):
    doe("INSERT INTO logboek(t,soort,wie,tekst,gegevens) VALUES(?,?,?,?,?)", time.time(), soort, wie, tekst, json.dumps(gegevens, default=str) if gegevens else None)


def fout(wie, soort, tekst):
    doe("INSERT INTO fouten(t,wie,soort,tekst) VALUES(?,?,?,?)", time.time(), wie, soort, str(tekst)[:600])


def ruim_op(nu=None):
    """Houdt de database klein. Dossiers met een trade, onderzoek, kennis en orders blijven altijd bewaard; oude taken tellen mee in het totaal."""
    nu = nu or time.time()
    with transactie() as c:
        c.execute("UPDATE voorstellen SET dossier='{}' WHERE besluit='NO TRADE' AND t<? AND dossier!='{}'", (nu - 2 * 86400,))
        c.execute("""INSERT INTO taken_oud SELECT wie, COUNT(*), SUM(fout IS NOT NULL), SUM(einde-begin) FROM taken WHERE begin<? GROUP BY wie
                     ON CONFLICT(wie) DO UPDATE SET n=n+excluded.n, fout=fout+excluded.fout, duur=duur+excluded.duur""", (nu - 30 * 86400,))
        c.execute("DELETE FROM taken WHERE begin<?", (nu - 30 * 86400,))
        c.execute("DELETE FROM voorstellen WHERE besluit='NO TRADE' AND t<?", (nu - 90 * 86400,))
        c.execute("DELETE FROM logboek WHERE t<? AND soort NOT IN ('order','risico','noodstop','geblokkeerd','stand')", (nu - 90 * 86400,))


def backup(bewaar=14):
    """Veilige kopie terwijl het programma draait. Bewaart de laatste veertien."""
    map_ = inst.THUIS / "backups"
    map_.mkdir(parents=True, exist_ok=True)
    doel = map_ / time.strftime("bedrijf-%Y%m%d-%H%M%S.db")
    k = sqlite3.connect(doel)
    try:
        verbinding().backup(k)
        goed = k.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    finally:
        k.close()
    if not goed:
        raise RuntimeError("Back-up is niet goed: " + doel.name)
    for oud in sorted(map_.glob("bedrijf-*.db"))[:-bewaar]:
        oud.unlink()
    return doel
