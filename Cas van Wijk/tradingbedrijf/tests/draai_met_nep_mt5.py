"""TECHNISCHE TEST: start de server met een nagemaakte MetaTrader. De broker heet dan 'TEST (nagemaakt)'. Niet voor gebruik.

Oude koersen worden hele weken opgeschoven, zodat er kaarsen tot nu zijn.
"""
import math
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
assert os.environ.get("TVW_THUIS"), "Zet TVW_THUIS op een lege testmap"
import uvicorn  # noqa: E402

from bedrijf import data, instellingen, motor, server  # noqa: E402
from bedrijf.mt5 import MT5  # noqa: E402
from nep_mt5 import NepMT5  # noqa: E402

k = {}
for markt, naam in (("XAUUSD", "XAUUSD.p"), ("EURUSD", "EURUSD.p"), ("BTCUSD", "BTCUSD"), ("NAS100", "NAS100.r")):
    b = data.basis(markt).copy()
    b["t"] += math.ceil((data.server_nu() + 3600 - b.t.iat[-1]) / 604800) * 604800
    k[naam] = b
server.app.state.motor = motor.Motor(MT5(NepMT5(koersen=k)))
uvicorn.run(server.app, host="127.0.0.1", port=instellingen.POORT, log_level="warning")
