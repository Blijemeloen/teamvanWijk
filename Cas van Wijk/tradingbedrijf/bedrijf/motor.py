"""Achtergrondproces: koersen volgen, trades bewaken, analyses draaien, kennis bijhouden, onderzoek en back-ups."""
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import bronnen, brein, data, db, instellingen as inst, medewerkers as M, onderzoek, opleiding, procedure, risico, uitvoering
from .markten import MARKTEN
from .mt5 import MT5, NietVerbonden

OPTIES = {"analyse_aan": True, "analyse_minuten": 15, "onderzoek_aan": False, "toetsen_aan": False, "debat_met_model": False, "telefoon": False, "meestarten": False}


def opties():
    o = db.lees("opties", {}) or {}
    return {k: o[k] if type(o.get(k)) is type(v) else v for k, v in OPTIES.items()}


def _meestarten(aan):
    """Start mee met Windows via de eigen Opstarten-map. Vraagt geen systeemrechten."""
    if not os.environ.get("APPDATA"):
        if aan:
            raise ValueError("Meestarten kan alleen op Windows")
        return
    f = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup/TeamVanWijkBedrijf.cmd"
    if aan:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f'@chcp 65001 >nul\n@set "TVW_STIL=1"\n@set "TVW_GEEN_PAUZE=1"\n@call "{inst.BASIS / "START.bat"}"\n', encoding="utf-8")
    else:
        f.unlink(missing_ok=True)


def zet_opties(n):
    for k, v in n.items():
        if k not in OPTIES or type(v) is not type(OPTIES[k]) or (k == "analyse_minuten" and v not in (5, 15, 30, 60)):
            raise ValueError("Ongeldige optie: " + str(k))
    if "meestarten" in n:
        _meestarten(n["meestarten"])
    db.zet("opties", {**opties(), **n})
    db.log("instelling", "Opties aangepast", "gebruiker", **n)


class EenProces:
    """Zorgt dat het bedrijf maar één keer draait. Het besturingssysteem geeft het slot vrij, ook na een crash."""

    def __init__(self):
        inst.THUIS.mkdir(parents=True, exist_ok=True)
        self.f = open(inst.THUIS / "draait.lock", "a+")

    def neem(self):
        try:
            self.f.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            return False


class Motor:
    def __init__(self, mt5=None, melden=lambda *_: None):
        self.mt5 = mt5 or MT5()
        self.afdeling = uitvoering.Orderafdeling(self.mt5, lambda m: bronnen.rond_nieuws(m, risico.grenzen()["nieuws_minuten"]))
        self.melden, self.klaar = melden, threading.Event()
        self.koersen, self.rekening, self.meting, self.posities = {}, None, None, []
        self.werk, self.fouten, self.laatst = threading.Lock(), {}, {}
        self.onderzoek_proces = None

    # --- hulp
    def _veilig(self, naam, f, *a):
        """Een fout in één onderdeel stopt de rest niet. Dezelfde fout komt hoogstens elke tien minuten in het logboek."""
        try:
            r = f(*a)
            self.laatst[naam] = time.time()
            self.fouten.pop(naam, None)
            return r
        except NietVerbonden as e:
            self.fouten[naam] = (str(e), time.time())
        except Exception as e:
            t = f"{type(e).__name__}: {e}"
            oud = self.fouten.get(naam)
            if not oud or oud[0] != t or time.time() - oud[1] > 600:
                self.fouten[naam] = (t, time.time())
                db.log("fout", f"{naam}: {t}"[:600])

    def start(self):
        if db.lees("modus") is None:
            db.zet("modus", "demo")
            db.zet("rekening", "papier")
        db.doe("UPDATE taken SET fout='afgebroken' WHERE einde IS NULL")
        for f in (self._lus_koers, self._lus_bewaak, self._lus_werk):
            threading.Thread(target=f, daemon=True, name=f.__name__).start()
        db.log("systeem", "Bedrijf gestart")

    def stop(self):
        self.klaar.set()
        if self.onderzoek_proces and self.onderzoek_proces.poll() is None:
            self.onderzoek_proces.terminate()
        db.log("systeem", "Bedrijf gestopt")

    # --- lussen
    def _lus_koers(self):
        was, probeer = None, 0
        while not self.klaar.wait(1):
            leeft = self.mt5.leeft()
            if not leeft and time.time() > probeer:
                leeft = bool(self._veilig("MetaTrader 5", self.mt5.verbind))
                probeer = time.time() + 15
            if leeft != was:
                db.log("verbinding", "MetaTrader 5 verbonden" if leeft else "MetaTrader 5 niet verbonden: " + self.mt5.reden)
                was = leeft
            self.koersen = {m: self._veilig("koers " + m, self.mt5.koers, m) for m in MARKTEN if self.mt5.namen.get(m)} if leeft else {}
            self.melden("koersen", self.koersen)

    def _lus_bewaak(self):
        while not self.klaar.wait(3):
            if self.mt5.leeft():
                m = self._veilig("Trades bewaken", self.afdeling.bewaak)
                self.meting = m or self.meting
                r = self._veilig("Rekening lezen", self.afdeling.rekening)
                p = self._veilig("Posities lezen", self.afdeling.posities)
                self.rekening, self.posities = r, p or []
                self._veilig("Trades evalueren", procedure.evalueer)
            else:
                self.rekening, self.posities = None, []

    def _lus_werk(self):
        rond, uur, dag = -1, 0, 0
        while not self.klaar.wait(2):
            nu = time.time()
            with M.taak("nieuws", "Bronnen verversen") if self._bronnen_oud() else procedure._niets() as u:
                n = self._veilig("Bronnen", bronnen.ververs)
                u["tekst"] = ", ".join(n or []) or "Niets nieuws"
            if nu - uur > 3600:
                uur = nu
                self._veilig("Kennisbank", brein.onderhoud)
                self._veilig("Voorspellingen meten", M.meet_voorspellingen, lambda m: (self.koersen.get(m) or {}).get("bied") if (self.koersen.get(m) or {}).get("leeftijd", 1e9) < 60 else None)
                self._veilig("Historie aanvullen", self.vul_historie)
                self._veilig("Onderzoek", self.start_onderzoek)
            if nu - dag > 86400:
                dag = nu
                self._veilig("Opruimen", db.ruim_op)
                self._veilig("Back-up", db.backup)
            o = opties()
            stap = o["analyse_minuten"] * 60
            if o["analyse_aan"] and self.mt5.leeft() and int(nu // stap) != rond and nu % stap >= 5:
                rond = int(nu // stap)
                for m in MARKTEN:
                    if self.klaar.is_set():
                        break
                    if (self.koersen.get(m) or {}).get("leeftijd", 1e9) < 60:
                        self._veilig("Analyse " + m, self.analyseer, m, o["debat_met_model"])
            if o["toetsen_aan"] and nu - (db.lees("laatste_toets") or 0) > 3600:
                db.zet("laatste_toets", nu)
                self._veilig("Toets", self.toets_volgende)

    def _bronnen_oud(self):
        t = (db.lees("bron:nieuws") or {})
        return time.time() - max(t.get("t", 0), t.get("probeer", 0)) > 900

    # --- taken
    def analyseer(self, markt, met_model=False):
        with self.werk:
            return procedure.voer_uit(markt, self.mt5, self.afdeling, met_model, self.melden)

    def vul_historie(self):
        if not self.mt5.leeft():
            return
        for m in MARKTEN:
            if self.mt5.namen.get(m):
                d = self.mt5.kaarsen(m, MARKTEN[m].basis, 50000)
                if d is not None:
                    data.vul_aan(m, d)

    def toets_volgende(self):
        n = db.rijen("SELECT wie, MAX(t) t FROM toetsen GROUP BY wie")
        t = {x["wie"]: x["t"] for x in n}
        wie = min(M.TEAM, key=lambda k: t.get(k, 0))
        with M.taak("opleiding", "Toets afnemen bij " + M.TEAM[wie]["naam"]) as u:
            r = opleiding.toets(wie)
            u["tekst"] = str(r.get("niveaus") or r.get("reden"))
        return r

    def start_onderzoek(self, nu_meteen=False, n=4):
        """Los proces met lage prioriteit, zodat de handel er geen last van heeft."""
        if self.onderzoek_proces and self.onderzoek_proces.poll() is None:
            return "Onderzoek loopt al"
        if not (nu_meteen or opties()["onderzoek_aan"]):
            return "Uit"
        extra = {"creationflags": 0x08000000 | 0x4000} if os.name == "nt" else {"preexec_fn": lambda: os.nice(10)}
        self.onderzoek_proces = subprocess.Popen([sys.executable, "-m", "bedrijf.motor", "onderzoek", str(n)], cwd=inst.BASIS, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, "OMP_NUM_THREADS": "1"}, **extra)
        return "Gestart"


def eerste_keer():
    """Laadt meegeleverde onderzoeksrapporten en startkennis."""
    pad = inst.BASIS / "resultaten" / "onderzoek.jsonl.gz"
    if pad.exists() and not db.rij("SELECT 1 x FROM onderzoek LIMIT 1"):
        onderzoek.laad_bestand(pad)
    brein.startkennis()
    if db.lees("onderzoek_in_brein") != (n := db.rij("SELECT COUNT(*) n FROM onderzoek")["n"]):
        brein.leer_onderzoek()
        db.zet("onderzoek_in_brein", n)


def draai_onderzoek(n):
    t = onderzoek.volgende(n)
    if not t:
        with M.taak("strategie", "Nieuwe hypotheses zoeken") as u:
            u["tekst"] = "Alle hypotheses zijn al getest. Er is geen dubbel onderzoek gedaan."
        return
    with M.taak("strategie", "Nieuwe hypotheses kiezen") as u:
        u["tekst"] = "; ".join(f"{a} op {b} ({c})" for a, b, c in t)
    with M.taak("backtest", "Backtests draaien") as u:
        nieuw, over = onderzoek.ronde(t, 1)
        u["tekst"] = f"{nieuw} onderzoeken gedaan, {over} overgeslagen omdat ze al bestonden"
    brein.leer_onderzoek()
    db.zet("nameting", {"t": time.time(), "uitkomst": onderzoek.nameting()})


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "onderzoek":
    draai_onderzoek(int(sys.argv[2]))
