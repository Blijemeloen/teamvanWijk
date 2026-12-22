"""Paden en instellingen. Sleutels komen uit .env of de omgeving en gaan nooit naar de database, het logboek of de browser."""
import os
from pathlib import Path

BASIS = Path(__file__).resolve().parent.parent
THUIS = Path(os.environ.get("TVW_THUIS") or Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share")) / "TeamVanWijkBedrijf")
POORT = int(os.environ.get("TVW_POORT", "18790"))
ENV_BESTAND = Path(os.environ.get("TVW_ENV") or THUIS / ".env")
OMGEVINGEN = Path(os.environ.get("TVW_OMGEVINGEN") or THUIS / "omgevingen")

# naam -> (uitleg, geheim)
SLEUTELS = {
    "MT5_PAD": ("Pad naar terminal64.exe van je demo. Leeg = de terminal die al open staat", False),
    "MT5_SYMBOLEN": ("Afwijkende symboolnamen van je broker, bijvoorbeeld XAUUSD=XAUUSD.p,NAS100=NAS100.r", False),
    "OLLAMA_ADRES": ("Adres van Ollama", False),
    "OLLAMA_MODEL": ("Taalmodel. Leeg = passend bij je computer", False),
    "ALPACA_API_KEY": ("Sleutel van je Alpaca PAPER-account", True),
    "ALPACA_SECRET_KEY": ("Geheime sleutel van je Alpaca PAPER-account", True),
    "FRED_API_KEY": ("Gratis sleutel van FRED, voor extra economische reeksen via OpenBB", True),
}
STANDAARD = {"OLLAMA_ADRES": "http://127.0.0.1:11434"}


def _lees_env():
    uit = {}
    if ENV_BESTAND.exists():
        for regel in ENV_BESTAND.read_text(encoding="utf-8").splitlines():
            if "=" in regel and not regel.lstrip().startswith("#"):
                k, v = regel.split("=", 1)
                uit[k.strip()] = v.strip().strip('"')
    return uit


def sleutel(naam):
    return _lees_env().get(naam) or os.environ.get(naam) or STANDAARD.get(naam, "")


def bewaar_sleutels(nieuw):
    """Schrijft alleen bekende namen naar het lokale .env-bestand buiten de projectmap."""
    fout = [k for k in nieuw if k not in SLEUTELS]
    if fout:
        raise ValueError("Onbekende instelling: " + ", ".join(fout))
    alles = _lees_env()
    for k, v in nieuw.items():
        v = str(v).strip()
        if any(c in v for c in "\r\n\0") or len(v) > 400:
            raise ValueError("Ongeldige waarde voor " + k)
        if v:
            alles[k] = v
        else:
            alles.pop(k, None)
    ENV_BESTAND.parent.mkdir(parents=True, exist_ok=True)
    tijdelijk = ENV_BESTAND.with_suffix(".tmp")
    tijdelijk.write_text("".join(f"{k}={v}\n" for k, v in alles.items()), encoding="utf-8")
    try:
        os.chmod(tijdelijk, 0o600)
    except OSError:
        pass
    os.replace(tijdelijk, ENV_BESTAND)


def overzicht():
    """Voor het scherm: van geheimen alleen of ze er zijn."""
    return [{"naam": k, "uitleg": u, "geheim": g, "ingevuld": bool(sleutel(k)), "waarde": "" if g else sleutel(k)}
            for k, (u, g) in SLEUTELS.items()]
