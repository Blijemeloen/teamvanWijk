"""Strategiefamilies als vaste regels.

Elke functie krijgt gesloten kaarsen `d` en instellingen `p` en geeft een Sein: richting per balk, stopafstand, doel in keren de stop
en hoe lang een trade hoogstens open blijft. De instap is altijd op de eerste koers na het sluiten van de kaars.
"""
from dataclasses import dataclass
from itertools import product

import numpy as np

from . import indicatoren as I
from . import smc
from .data import naar_utc


@dataclass
class Sein:
    r: np.ndarray        # -1, 0 of 1
    stop: np.ndarray     # afstand in prijs
    doel: float          # keer de stop
    uren: float          # hoogstens open


def _nieuw(v):
    """Alleen het eerste moment dat een voorwaarde waar wordt."""
    v = np.asarray(v, dtype=int)
    return np.where(v != np.r_[0, v[:-1]], v, 0)


def _utc_uur(d):
    u = naar_utc(d.t.to_numpy())
    return (u % 86400) / 3600


def trend_ema(d, p):
    s, t = I.ema(d.c, p["snel"]), I.ema(d.c, p["traag"])
    return Sein(_nieuw(np.sign(np.nan_to_num(s - t))), I.atr(d) * p["atr"], p["doel"], 240)


def donchian(d, p):
    op, neer = d.c > I.hoogste(d.h, p["n"]), d.c < I.laagste(d.l, p["n"])
    return Sein(_nieuw(op.astype(int) - neer.astype(int)), I.atr(d) * p["atr"], p["doel"], 240)


def rsi_terug(d, p):
    r = I.rsi(d.c, p["n"])
    return Sein(_nieuw((r < p["grens"]).astype(int) - (r > 100 - p["grens"]).astype(int)), I.atr(d) * 1.5, p["doel"], 24)


def bollinger_terug(d, p):
    lo, _, hi = I.bollinger(d.c, 20, p["k"])
    a, _, _ = I.adx(d)
    rustig = a < p["adx"]
    return Sein(_nieuw(((d.c < lo) & rustig).astype(int) - ((d.c > hi) & rustig).astype(int)), I.atr(d) * 1.5, 1.0, 24)


def _sessie_uitbraak(d, p, begin, eind, tot):
    """Uitbraak uit de range tussen begin en eind (UTC-uur), tot `tot`. Een trade per dag."""
    u, dag = _utc_uur(d), naar_utc(d.t.to_numpy()) // 86400
    n = len(d)
    r, stop = np.zeros(n, dtype=int), np.full(n, np.nan)
    a = I.atr(d, 56)
    h, l, c = d.h.to_numpy(), d.l.to_numpy(), d.c.to_numpy()
    nu, hi, lo, klaar = None, -np.inf, np.inf, False
    for i in range(n):
        if dag[i] != nu:
            nu, hi, lo, klaar = dag[i], -np.inf, np.inf, False
        if begin <= u[i] < eind:
            hi, lo = max(hi, h[i]), min(lo, l[i])
        elif eind <= u[i] < tot and not klaar and hi > lo:
            k = 1 if c[i] > hi else -1 if c[i] < lo else 0
            if k:
                klaar = True
                r[i], stop[i] = k, max((hi - lo) * p["stop"], a[i])
    return Sein(r, stop, p["doel"], p.get("uren", 8))


def londen(d, p):
    return _sessie_uitbraak(d, p, 0, 7, 10)


def newyork(d, p):
    """Eerste uur na 09:30 New York. Rekent in New Yorkse tijd, dus klopt in zomer en winter."""
    ny = ((d.t.to_numpy() - 7 * 3600) % 86400) / 3600
    dag = (d.t.to_numpy() - 7 * 3600) // 86400
    uit = np.zeros(len(d), dtype=int)
    stop = np.full(len(d), np.nan)
    a = I.atr(d, 56)
    h, l, c = d.h.to_numpy(), d.l.to_numpy(), d.c.to_numpy()
    nu, hi, lo, klaar = None, -np.inf, np.inf, False
    for i in range(len(d)):
        if dag[i] != nu:
            nu, hi, lo, klaar = dag[i], -np.inf, np.inf, False
        if 9.5 <= ny[i] < 9.5 + p["range"]:
            hi, lo = max(hi, h[i]), min(lo, l[i])
        elif 9.5 + p["range"] <= ny[i] < 13 and not klaar and hi > lo:
            k = 1 if c[i] > hi else -1 if c[i] < lo else 0
            if k:
                klaar, uit[i], stop[i] = True, k, max((hi - lo) * p["stop"], a[i])
    return Sein(uit, stop, p["doel"], 5)


def macd_momentum(d, p):
    _, _, h = I.macd(d.c)
    t = I.ema(d.c, p["filter"])
    k = np.where((h > 0) & (d.c > t), 1, np.where((h < 0) & (d.c < t), -1, 0))
    return Sein(_nieuw(k), I.atr(d) * p["atr"], p["doel"], 120)


def price_action(d, p):
    """Kaarspatroon vlak bij de laatste bodem (koop) of top (verkoop)."""
    k, a = I.kaarspatroon(d), I.atr(d)
    top, bodem, _, _ = I.draaipunten(d, p["k"])
    bij = np.where(k > 0, np.abs(d.l - bodem) < .5 * a, np.abs(d.h - top) < .5 * a)
    return Sein(np.where(bij, k, 0), a * 1.5, p["doel"], 72)


def smc_sweep(d, p):
    """Liquiditeit gepakt, daarna een change of character met fair value gap binnen `wacht` balken."""
    s = smc.structuur(d, p["k"])
    g, _, _ = smc.fvg(d, .1)
    n, a = len(d), I.atr(d)
    laatst = np.zeros(n, dtype=int)
    kant, sinds = 0, -10**9
    for i in range(n):
        if s["sweep"][i]:
            kant, sinds = s["sweep"][i], i
        laatst[i] = kant if i - sinds <= p["wacht"] else 0
    gap = np.where(g != 0, g, np.where(np.r_[0, g[:-1]] != 0, np.r_[0, g[:-1]], 0))
    b = s["choch"]
    return Sein(np.where((b != 0) & (b == laatst) & (gap == b), b, 0), a * 2, p["doel"], 72)


def smc_orderblock(d, p):
    raak, lo, hi, _ = smc.orderblocks(d, smc.structuur(d, 3), p["uitbraak"])
    a = I.atr(d)
    c = d.c.to_numpy()
    stop = np.where(raak > 0, c - lo, hi - c) + .25 * a
    goed = (raak != 0) & (stop > .5 * a)
    return Sein(np.where(goed, raak, 0), np.maximum(stop, a * .5), p["doel"], 120)


def fibonacci(d, p):
    """Terugval tot het gekozen deel van de laatste beweging, in de richting van de structuur."""
    s, a = smc.structuur(d, 5), I.atr(d)
    t, b = s["top"], s["bodem"]
    bereik = t - b
    lang, kort = t - p["deel"] * bereik, b + p["deel"] * bereik
    k = np.where((s["trend"] > 0) & (d.l <= lang) & (d.c > lang), 1, np.where((s["trend"] < 0) & (d.h >= kort) & (d.c < kort), -1, 0))
    return Sein(np.where(bereik > 2 * a, _nieuw(k), 0), a * 2, p["doel"], 120)


def zscore(d, p):
    m, s = I.sma(d.c, p["n"]), I.std(d.c, p["n"])
    z = np.nan_to_num((d.c - m) / s)
    return Sein(_nieuw((z < -p["z"]).astype(int) - (z > p["z"]).astype(int)), I.atr(d) * 2, p["doel"], 48)


def scalp_vwap(d, p):
    """Scalp terug naar de VWAP, alleen tijdens Londen en New York."""
    a, w, u = I.atr(d), I.vwap(d), _utc_uur(d)
    x = (d.c - w) / a
    open_ = (u >= 7) & (u < 19)
    r = I.rsi(d.c, 7)
    return Sein(_nieuw((open_ & (x < -p["ver"]) & (r < 25)).astype(int) - (open_ & (x > p["ver"]) & (r > 75)).astype(int)), a * 2, p["doel"], 3)


def swing(d, p):
    """Swing: rendement over n dagen, met de trend mee."""
    v = d.c.to_numpy() / np.r_[np.full(p["n"], np.nan), d.c.to_numpy()[:-p["n"]]] - 1
    return Sein(_nieuw(np.sign(np.nan_to_num(v))), I.atr(d) * p["atr"], p["doel"], 24 * 20)


def combinatie(d, p):
    """Uitbraak alleen met trend en genoeg beweging (ADX)."""
    a, _, _ = I.adx(d)
    t = I.ema(d.c, 200)
    op = (d.c > I.hoogste(d.h, p["n"])) & (d.c > t) & (a > p["adx"])
    neer = (d.c < I.laagste(d.l, p["n"])) & (d.c < t) & (a > p["adx"])
    return Sein(_nieuw(op.astype(int) - neer.astype(int)), I.atr(d) * 2, p["doel"], 240)


def raster(**k):
    return [dict(zip(k, w)) for w in product(*k.values())]


# naam -> (functie, tijdframe, stijl, uitleg, instellingen)
FAMILIES = {
    "trend_ema": (trend_ema, "H1", "Trend following", "EMA-kruising", raster(snel=[20, 50], traag=[100, 200], atr=[2, 3], doel=[2, 4])),
    "donchian": (donchian, "H1", "Breakout / momentum", "Uitbraak uit de hoogste of laagste koers", raster(n=[24, 48, 96], atr=[2, 3], doel=[2, 4])),
    "rsi_terug": (rsi_terug, "H1", "Mean reversion", "RSI te hoog of te laag", raster(n=[7, 14], grens=[20, 25, 30], doel=[1, 2])),
    "bollinger_terug": (bollinger_terug, "M30", "Mean reversion", "Buiten de Bollinger Band in een rustige markt", raster(k=[2, 2.5], adx=[20, 30])),
    "londen": (londen, "M15", "London breakout", "Uitbraak uit de Aziatische range", raster(stop=[.5, 1], doel=[1, 2, 3])),
    "newyork": (newyork, "M15", "New York session", "Uitbraak na de Amerikaanse opening", raster(range=[.5, 1], stop=[.5, 1], doel=[1, 2])),
    "macd_momentum": (macd_momentum, "H1", "Momentum", "MACD met trendfilter", raster(filter=[100, 200], atr=[1.5, 3], doel=[1.5, 3])),
    "price_action": (price_action, "H1", "Price action", "Kaarspatroon bij de laatste top of bodem", raster(k=[3, 5], doel=[1, 2, 3])),
    "smc_sweep": (smc_sweep, "M15", "Smart Money Concepts", "Liquidity sweep, CHoCH en fair value gap", raster(k=[3, 5], wacht=[10, 20], doel=[2, 3])),
    "smc_orderblock": (smc_orderblock, "H1", "Smart Money Concepts", "Eerste terugkeer in een orderblock", raster(uitbraak=[1, 2], doel=[1, 2, 3])),
    "fibonacci": (fibonacci, "H1", "Price action", "Fibonacci-terugval met de structuur mee", raster(deel=[.382, .5, .618], doel=[1, 2, 3])),
    "zscore": (zscore, "H1", "Statistisch", "Ver van het gemiddelde", raster(n=[50, 100], z=[2, 2.5], doel=[1, 2])),
    "scalp_vwap": (scalp_vwap, "M5", "Scalping", "Terug naar de VWAP", raster(ver=[2, 3, 4], doel=[1, 1.5])),
    "swing": (swing, "D1", "Swingtrading", "Rendement over meerdere weken", raster(n=[20, 60], atr=[2, 3], doel=[3, 6])),
    "combinatie": (combinatie, "H1", "Strategiecombinatie", "Uitbraak, trend en ADX samen", raster(n=[24, 48], adx=[20, 25], doel=[2, 4])),
}
