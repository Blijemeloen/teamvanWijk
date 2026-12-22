"""Markten, zoeknamen bij de broker en kostenaannames voor backtests.

Kosten staan in prijseenheden. Spread = de spread uit de MT5-balk, maar minstens `spread`. Het zijn aannames:
zodra MT5 verbonden is, gelden voor orders de echte contractgegevens van de broker. Elke strategie moet ook bij dubbele kosten overeind blijven.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Markt:
    naam: str
    soort: str
    namen: tuple          # mogelijke namen bij de broker, zonder achtervoegsel
    spread: float
    commissie: float      # heen en terug
    slip: float           # per kant
    swap_lang: float      # kosten per jaar, deel van de prijs
    swap_kort: float
    bestand: str = ""
    basis: str = "M5"
    punt: float = 0.01
    bron: str = ""


MARKTEN = {m.naam: m for m in [
    Markt("XAUUSD", "metaal", ("XAUUSD", "GOLD"), .12, .06, .05, .06, .0, "marktdata-mt5/XAUUSD+_M5_202301030100_202612182355.csv", "M5", .01, "MT5-export"),
    Markt("EURUSD", "valuta", ("EURUSD",), .00004, .00006, .00002, .025, .005, "marktdata-extern/EURUSD-dukascopy_M5_servertijd.csv", "M5", .00001, "Dukascopy"),
    Markt("GBPUSD", "valuta", ("GBPUSD",), .00007, .00006, .00002, .01, .01, "", "M5", .00001),
    Markt("USDJPY", "valuta", ("USDJPY",), .006, .009, .003, .005, .045, "marktdata-extern/USDJPY-dukascopy_M5_servertijd.csv", "M5", .001, "Dukascopy"),
    Markt("NAS100", "index", ("NAS100", "USTEC", "US100", "NASDAQ"), 1.5, 0, .5, .06, .02, "marktdata-extern/US100-fut_M5_servertijd.csv", "M5", .01, "future NQ"),
    Markt("US30", "index", ("US30", "DJ30", "WS30"), 3, 0, 1, .06, .02),
    Markt("SP500", "index", ("SPX500", "US500", "SP500", "S&P500"), .5, 0, .15, .06, .02, "marktdata-extern/US500-fut_M5_servertijd.csv", "M5", .01, "future ES"),
    Markt("BTCUSD", "crypto", ("BTCUSD",), 12, 0, 5, .20, .08, "marktdata-mt5/BTCUSD_M15_202401230615_202612191200.csv", "M15", .01, "MT5-export"),
    Markt("ETHUSD", "crypto", ("ETHUSD",), 2, 0, .4, .20, .08, "marktdata-mt5/ETHUSD_M15_202401110000_202612191200.csv", "M15", .01, "MT5-export"),
]}
MINUTEN = {"M1": 1, "M5": 5, "M15": 15, "M30": 30, "H1": 60, "H4": 240, "D1": 1440, "W1": 10080}
