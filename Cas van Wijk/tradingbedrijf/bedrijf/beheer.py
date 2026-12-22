"""Starten, stoppen, bijwerken, installeren en controleren. De .bat-bestanden roepen dit aan: python -m bedrijf.beheer <opdracht>"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
import zipfile
from importlib import metadata
from pathlib import Path

from . import VERSIE, instellingen as inst

ADRES = f"http://127.0.0.1:{inst.POORT}"
NT = os.name == "nt"
STIL = {"creationflags": 0x08000000} if NT else {}
KLEUR = {"GOED": "\033[92m", "LET OP": "\033[93m", "FOUT": "\033[91m"}
BRON = "https://codeload.github.com/Blijemeloen/teamvanWijk/zip/refs/heads/main"
IN_BRON = "Cas van Wijk/tradingbedrijf/"


def _vraag(pad, post=False, tijd=5):
    r = urllib.request.Request(ADRES + pad, data=b"{}" if post else None, headers={"x-tvw": "1", "content-type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=tijd) as a:
        return json.load(a)


def draait():
    try:
        return "modus" in _vraag("/api/stand", tijd=20)
    except OSError:
        return False
    except ValueError:
        return False


def _poort_bezet():
    import socket
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", inst.POORT)) == 0


def ja(tekst):
    try:
        return input(tekst + " (j/n) ").strip().lower() in ("j", "ja", "y")
    except EOFError:
        return False


def start(open_browser=True):
    if draait():
        print("Het kantoor draait al.")
    elif _poort_bezet():
        print(f"Poort {inst.POORT} is al in gebruik door een ander programma, of het kantoor start nog op. Probeer het over een minuut opnieuw.")
        return 1
    else:
        print("Het kantoor wordt gestart...")
        py = Path(sys.executable)
        zonder = py.with_name("pythonw.exe")
        soort = {"creationflags": 0x00000008 | 0x00000200} if NT else {"start_new_session": True}   # los van dit venster
        subprocess.Popen([str(zonder if zonder.exists() else py), "-m", "bedrijf.server"], cwd=inst.BASIS, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, **soort)
        for _ in range(60):
            time.sleep(1)
            if draait():
                break
        else:
            print(f"Starten is niet gelukt. Start CONTROLE.bat en kijk in {inst.THUIS / 'programma.log'}")
            return 1
        print("Gestart.")
    print("Adres: " + ADRES)
    if open_browser and not os.environ.get("TVW_STIL"):
        webbrowser.open(ADRES)
    return 0


def stop():
    if not draait():
        print("Het kantoor draait niet.")
        return 0
    _vraag("/api/stop", post=True)
    for _ in range(40):
        time.sleep(.5)
        if not _poort_bezet():
            print("Gestopt. Open MT5-trades houden hun stop-loss en doel bij de broker.")
            return 0
    print("Het kantoor reageert, maar sluit niet af. Start de computer opnieuw als dit blijft.")
    return 1


# --- installeren (na de Python-pakketten)
def installeer():
    from . import koppeling, taalmodel
    print("\nTaalmodel. Dit schrijft het debat uit en maakt de toetsen. Zonder werkt de rest ook.")
    st = taalmodel.stand()
    if not st["verbonden"] and ja("Ollama is niet gevonden. Nu installeren via winget (ollama.com, gratis)?"):
        _winget("Ollama.Ollama")
        for _ in range(20):
            time.sleep(2)
            st = taalmodel.stand()
            if st["verbonden"]:
                break
    if st["verbonden"]:
        for m in (st["aanbevolen"], "nomic-embed-text"):
            if not any(x.split(":latest")[0] == m for x in st["modellen"]) and ja(f"Model {m} downloaden?"):
                subprocess.run([_ollama(), "pull", m])
    else:
        print("Ollama is niet verbonden. Later kan ook: https://ollama.com/download")
    print("\nDe GitHub-projecten komen elk in een eigen map en zijn nergens anders voor nodig. Samen ongeveer 2,5 GB.")
    for p, x in koppeling.PROJECTEN.items():
        if not koppeling.aanwezig(p) and ja(f"{x['naam']} installeren? {x['doel']}."):
            print("Bezig..." if koppeling.installeer(p) else "Mislukt. Het kantoor werkt ook zonder.")
    print("\nKlaar. Start het kantoor met START.bat.")
    return 0


def _winget(naam):
    w = shutil.which("winget")
    if not w:
        print("winget ontbreekt. Download het programma zelf van de website.")
        return False
    return subprocess.run([w, "install", "--id", naam, "-e", "--source", "winget"]).returncode == 0


def _ollama():
    eigen = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Ollama/ollama.exe"
    return shutil.which("ollama") or str(eigen)


# --- bijwerken
def werk_bij(zip_pad=None, doel=None):
    """Haalt de nieuwste versie uit de eigen GitHub-map. Instellingen en database staan buiten de programmamap en blijven staan."""
    from . import db
    doel = Path(doel or inst.BASIS)
    if draait() and stop():
        return 1
    print("Back-up van de database: " + db.backup().name)
    if zip_pad is None and any((p / ".git").exists() for p in (doel, *doel.parents)) and shutil.which("git"):
        r = subprocess.run(["git", "pull", "--ff-only"], cwd=doel).returncode
        print("Bijgewerkt via git." if r == 0 else "Git kon niet bijwerken. Er is niets veranderd.")
        return r
    werk = inst.THUIS / "werk" / "bijwerken"
    shutil.rmtree(werk, ignore_errors=True)
    werk.mkdir(parents=True)
    if zip_pad is None:
        print("Nieuwste versie ophalen van GitHub (Blijemeloen/teamvanWijk). Dit kan een paar minuten duren...")
        zip_pad = werk / "nieuw.zip"
        try:
            with urllib.request.urlopen(BRON, timeout=60) as a, open(zip_pad, "wb") as f:
                shutil.copyfileobj(a, f)
        except OSError as e:
            print(f"Downloaden lukte niet ({e}). Er is niets veranderd. Haal de zip anders zelf op via github.com/Blijemeloen/teamvanWijk, knop Code, Download ZIP.")
            return 1
    nieuw = werk / "nieuw"
    with zipfile.ZipFile(zip_pad) as z:
        for i in z.infolist():
            deel = i.filename.split("/", 1)[-1]
            if i.is_dir() or not deel.startswith(IN_BRON):
                continue
            f = (nieuw / deel[len(IN_BRON):]).resolve()
            if not f.is_relative_to(nieuw.resolve()):
                raise ValueError("Onveilig pad in het zipbestand")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(z.read(i))
    if not all((nieuw / x).exists() for x in ("bedrijf/server.py", "web/dist/index.html", "requirements.txt")):
        print("De download is niet compleet. Er is niets veranderd.")
        return 1
    oud = inst.THUIS / "backups" / f"programma-{VERSIE}-{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.copytree(doel, oud, ignore=shutil.ignore_patterns("startdata", "node_modules", "__pycache__"), copy_function=shutil.copyfile)
    shutil.rmtree(doel / "web/dist", ignore_errors=True)
    shutil.copytree(nieuw, doel, dirs_exist_ok=True, copy_function=shutil.copyfile)
    print(f"Bijgewerkt. De vorige versie staat in {oud}")
    return 0


# --- controleren
def controle(met_tests=True):
    from . import data, db, koppeling, motor, taalmodel
    from .markten import MARKTEN
    from .mt5 import MT5
    fouten = []

    def zeg(stand, naam, tekst):
        if stand == "FOUT":
            fouten.append(naam)
        print(f"{KLEUR[stand]}{stand:<7}\033[0m {naam:<30} {tekst}")

    def blok(naam, f):
        try:
            f()
        except Exception as e:
            zeg("FOUT", naam, f"{type(e).__name__}: {e}")

    def pakketten():
        mis = []
        for r in (inst.BASIS / "requirements.in").read_text().splitlines():
            naam, _, rest = r.partition("==")
            if r.strip() and not r.startswith("#") and (NT or "win32" not in rest):
                try:
                    if (v := metadata.version(naam)) != rest.split(";")[0].strip():
                        mis.append(f"{naam} {v}")
                except metadata.PackageNotFoundError:
                    mis.append(naam + " ontbreekt")
        zeg("LET OP" if mis else "GOED", "Python-pakketten", ", ".join(mis) + ". Start INSTALLEREN.bat" if mis else "compleet en op de vaste versies")

    def database():
        r = db.rij("PRAGMA integrity_check")
        n = db.rij("SELECT COUNT(*) n FROM onderzoek")["n"]
        zeg("GOED" if list(r.values())[0] == "ok" else "FOUT", "Database", f"{inst.THUIS / 'bedrijf.db'}, {n} onderzoeksrapporten")

    def mt5():
        m = MT5()
        if not m.verbind():
            return zeg("LET OP", "MetaTrader 5", "NIET VERBONDEN. " + m.reden)
        a = m.rekening()
        zeg("GOED" if a["demo"] else "LET OP", "MetaTrader 5", f"{a['broker']}, {a['soort']}{'' if a['demo'] else ': orders zijn hier geblokkeerd'}")
        weg = [k for k, v in m.namen.items() if not v]
        zeg("LET OP" if weg else "GOED", "Namen bij broker", "niet gevonden: " + ", ".join(weg) if weg else "alle markten gevonden")

    def koersen():
        weg = [k for k in MARKTEN if data.basis(k) is None]
        zeg("LET OP" if weg else "GOED", "Lokale koersen", "GEEN DATA tot MT5 verbonden is: " + ", ".join(weg) if weg else "alle markten")

    def model():
        s = taalmodel.stand()
        zeg("GOED" if s["model"] else "LET OP", "Taalmodel", s["model"] or "NIET VERBONDEN. " + s["reden"])

    def projecten():
        for x in koppeling.overzicht():
            zeg("GOED" if x["stand"] == "WERKT" else "FOUT" if x["stand"] == "FOUT" else "LET OP", x["naam"], x["stand"] + (". " + str(x["laatst"].get("tekst", ""))[:110] if x["laatst"] else ""))

    if NT:
        os.system("")   # kleuren aanzetten in het venster
    print(f"Team van Wijk {VERSIE}, controle van {time.strftime('%d-%m-%Y %H:%M')}\n")
    goed = (3, 12) <= sys.version_info[:2] <= (3, 13) and sys.maxsize > 2**32
    zeg("GOED" if goed else "FOUT", "Python", sys.version.split()[0] + ("" if goed else ". Nodig: 3.12 of 3.13, 64-bit"))
    blok("Python-pakketten", pakketten)
    zeg("GOED" if (inst.BASIS / "web/dist/index.html").exists() else "FOUT", "Dashboard", "aanwezig" if (inst.BASIS / "web/dist/index.html").exists() else "web/dist ontbreekt. Pak de volledige zip uit")
    zeg("GOED" if draait() else "LET OP", "Kantoor", "draait op " + ADRES if draait() else "INACTIEF. Start met START.bat")
    vrij = shutil.disk_usage(inst.BASIS).free / 1e9
    zeg("GOED" if vrij > 10 else "LET OP", "Schijfruimte", f"{vrij:.0f} GB vrij")
    blok("Startkennis", motor.eerste_keer)
    blok("Database", database)
    for naam, f in (("Lokale koersen", koersen), ("MetaTrader 5", mt5), ("Taalmodel", model), ("GitHub-projecten", projecten)):
        blok(naam, f)
    if met_tests:
        print("\nTechnische tests met nagemaakte gegevens. Je rekening en database worden niet gebruikt.")
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--disable-warnings", "tests"], cwd=inst.BASIS, env={**os.environ, "PYTHONPATH": str(inst.BASIS), "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, errors="replace")
        print("\n".join(r.stdout.strip().splitlines()[-1 if r.returncode == 0 else -40:]))
        zeg("FOUT" if r.returncode else "GOED", "Tests", "niet alles geslaagd" if r.returncode else "allemaal geslaagd")
    print("\n" + ("Niet in orde: " + ", ".join(fouten) if fouten else "Geen fouten. Bij LET OP ontbreekt iets dat je zelf kunt aanzetten."))
    return 1 if fouten else 0


def proeven():
    """Echte proef met elk geïnstalleerd project."""
    from . import koppeling
    for p in koppeling.PROJECTEN:
        if koppeling.aanwezig(p):
            r = koppeling.proef(p)
            print(p, "WERKT" if r["goed"] else "WERKT NIET", r["tekst"])
    return 0


OPDRACHTEN = {"start": start, "stop": stop, "installeer": installeer, "bijwerken": werk_bij, "controle": controle, "proeven": proeven}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in OPDRACHTEN:
        sys.exit("Gebruik: python -m bedrijf.beheer " + "|".join(OPDRACHTEN))
    sys.exit(OPDRACHTEN[sys.argv[1]]())
