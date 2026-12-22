import pytest

from bedrijf import data, db, instellingen, risico, uitvoering
from bedrijf.mt5 import MT5
from nep_mt5 import NepMT5


@pytest.fixture(autouse=True)
def schoon(tmp_path, monkeypatch):
    monkeypatch.setattr(instellingen, "THUIS", tmp_path)
    monkeypatch.setattr(instellingen, "ENV_BESTAND", tmp_path / ".env")
    for k in instellingen.SLEUTELS:
        monkeypatch.delenv(k, raising=False)
    risico._gebruikt.clear()


@pytest.fixture
def nep():
    return NepMT5()


@pytest.fixture
def afdeling(nep):
    m = MT5(nep)
    assert m.verbind()
    db.zet("modus", "demo")
    a = uitvoering.Orderafdeling(m)
    tik(a)
    return a


def tik(a, markt="XAUUSD"):
    """Twee keer lezen: pas na een zelf geziene verandering telt een koers als vers."""
    import time
    a.mt5.koers(markt)
    time.sleep(.003)
    return a.mt5.koers(markt)
