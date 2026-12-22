"""Marktanalyse: feiten uit koersen, elk met richting en herkomst. Een feit is een waarneming en geen bewijs."""
import numpy as np
import pandas as pd

from . import data, indicatoren as I, smc
from .strategieen import _utc_uur

NAMEN = {1: "omhoog", -1: "omlaag", 0: "zijwaarts"}


def _f(x, n=2):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def tijdframe(d, cijfers=2):
    """Alle meetwaarden van één tijdframe, op de laatste gesloten kaars."""
    if d is None or len(d) < 60:
        return None
    c, a = d.c.to_numpy(), I.atr(d)
    s = smc.structuur(d)
    g, glo, ghi = smc.fvg(d)
    _, _, _, vers = smc.orderblocks(d, s)
    _, _, h = I.macd(c)
    x, pdi, mdi = I.adx(d)
    lo, m, hi = I.bollinger(c)
    e20, e50, e200 = (I.ema(c, n)[-1] for n in (20, 50, 200))
    top, bodem = s["top"][-1], s["bodem"][-1]
    laatst = lambda r, n=20: next(({"kant": int(r[-i]), "kaarsen_geleden": i - 1} for i in range(1, min(n, len(r)) + 1) if r[-i]), None)
    gaten = [{"kant": int(g[i]), "van": _f(glo[i], cijfers), "tot": _f(ghi[i], cijfers)} for i in np.flatnonzero(g)[-40:] if (d.l.iloc[i + 1:].min() > glo[i] if g[i] > 0 else d.h.iloc[i + 1:].max() < ghi[i])][-3:] if g.any() else []
    niveaus = niveau(d, a[-1], cijfers=cijfers)
    trend = int(np.sign(c[-1] - e50)) if np.isfinite(e50) and abs(c[-1] - e50) > .5 * a[-1] else 0
    return {"t": int(d.t.iat[-1]), "slot": _f(c[-1], cijfers), "trend": trend, "structuur": int(s["trend"][-1]), "bos": laatst(s["bos"]), "choch": laatst(s["choch"]), "sweep": laatst(s["sweep"]),
            "fvg": gaten, "orderblocks": [{"kant": int(b[1]), "van": _f(b[2], cijfers), "tot": _f(b[3], cijfers)} for b in vers[-4:]], "steun": [n for n in niveaus if n["prijs"] < c[-1]][-3:], "weerstand": [n for n in niveaus if n["prijs"] > c[-1]][:3],
            "fibonacci": {str(q): _f(top - q * (top - bodem) if s["trend"][-1] >= 0 else bodem + q * (top - bodem), cijfers) for q in (.382, .5, .618)} if np.isfinite(top - bodem) and top > bodem else None,
            "rsi": _f(I.rsi(c)[-1], 1), "macd": _f(h[-1] / a[-1], 3), "ema20": _f(e20, cijfers), "ema50": _f(e50, cijfers), "ema200": _f(e200, cijfers), "sma50": _f(I.sma(c, 50)[-1], cijfers), "vwap": _f(I.vwap(d)[-1], cijfers),
            "atr": _f(a[-1], cijfers + 1), "bollinger": [_f(lo[-1], cijfers), _f(m[-1], cijfers), _f(hi[-1], cijfers)], "adx": _f(x[-1], 1), "di": _f(pdi[-1] - mdi[-1], 1), "divergentie": laatst(I.divergentie(d), 10), "patroon": int(I.kaarspatroon(d)[-1]),
            "volume": _f(d.v.iat[-1] / max(I.sma(d.v, 50)[-1], 1e-9), 2), "volatiliteit": _f(a[-1] / c[-1] * 100, 3)}


def niveau(d, a, n=600, cijfers=5):
    """Prijzen waar de koers minstens drie keer draaide, binnen een halve ATR van elkaar."""
    top, bodem, vt, vb = I.draaipunten(d.iloc[-n:], 5)
    p = np.sort(np.r_[top[vt], bodem[vb]])
    p = p[np.isfinite(p)]
    uit, i = [], 0
    while i < len(p):
        j = i
        while j + 1 < len(p) and p[j + 1] - p[i] < .5 * a:
            j += 1
        if j - i >= 2:
            uit.append({"prijs": _f(p[i:j + 1].mean(), cijfers), "keer": j - i + 1})
        i = j + 1
    return uit


def feiten(tf, x):
    """Vertaalt metingen naar losse feiten met een kant. Alleen wat duidelijk is krijgt een kant."""
    if not x:
        return []
    f = []
    doe = lambda soort, kant, tekst: f.append({"soort": soort, "kant": kant, "tekst": f"{tf}: {tekst}"})
    if x["trend"]:
        doe("trend_ema", x["trend"], f"koers ligt duidelijk {'boven' if x['trend'] > 0 else 'onder'} EMA50")
    if x["structuur"]:
        doe("smc", x["structuur"], f"marktstructuur is {NAMEN[x['structuur']]}")
    for k, naam in (("choch", "change of character"), ("sweep", "liquidity sweep")):
        if x[k] and x[k]["kaarsen_geleden"] < 5:
            doe("smc", x[k]["kant"], f"{naam} {x[k]['kaarsen_geleden']} kaarsen geleden")
    if x["rsi"] is not None and (x["rsi"] < 30 or x["rsi"] > 70):
        doe("mean_reversion", 1 if x["rsi"] < 30 else -1, f"RSI staat op {x['rsi']}")
    if x["macd"] is not None and abs(x["macd"]) > .1:
        doe("momentum", 1 if x["macd"] > 0 else -1, "MACD wijst " + NAMEN[1 if x["macd"] > 0 else -1])
    if x["divergentie"]:
        doe("mean_reversion", x["divergentie"]["kant"], "divergentie tussen koers en RSI")
    if x["patroon"]:
        doe("price_action", x["patroon"], ("koop" if x["patroon"] > 0 else "verkoop") + "patroon op de laatste kaars")
    return f


def regime(d1):
    from .backtest import regime as r
    if d1 is None or len(d1) < 60:
        return None
    return str(r(d1, [int(d1.t.iat[-1]) + 86400])[0])


def sessie(servertijd):
    u = float(_utc_uur(pd.DataFrame({"t": [int(servertijd)]}))[0])
    return [n for n, a, b in (("Azië", 0, 9), ("Londen", 7, 16), ("New York", 13, 22)) if a <= u < b] or ["Tussen sessies"]


def correlaties(reeksen, dagen=60):
    """Samenhang van dagrendementen. Alleen dagen die alle twee de markten hebben."""
    r = pd.DataFrame({k: v.set_index("t").c.pct_change() for k, v in reeksen.items() if v is not None and len(v) > 20}).iloc[-dagen:]
    c = r.corr(min_periods=20)
    return {a: {b: None if pd.isna(c.at[a, b]) else round(float(c.at[a, b]), 2) for b in c} for a in c}


def dollarindex(q):
    """Officiële ICE-formule. Alleen als alle zes koersen er zijn."""
    macht = {"EURUSD": -.576, "USDJPY": .136, "GBPUSD": -.119, "USDCAD": .091, "USDSEK": .042, "USDCHF": .036}
    if any(not q.get(k) for k in macht):
        return None
    return round(50.14348112 * float(np.prod([q[k] ** m for k, m in macht.items()])), 3)


def kwaliteit(d, tf, nu):
    """Bruikbaar of niet, met reden."""
    from .markten import MINUTEN
    if d is None or not len(d):
        return {"goed": False, "reden": "GEEN DATA"}
    _, v = data.controleer(d)
    oud = (nu - (int(d.t.iat[-1]) + MINUTEN[tf] * 60)) / 60
    r = []
    if v["ongeldig"] or v["dubbel"] or v["verkeerde_volgorde"]:
        r.append(f"{v['ongeldig']} ongeldige en {v['dubbel']} dubbele kaarsen")
    if oud > max(2 * MINUTEN[tf], 10):
        r.append(f"laatste kaars is {oud / 60:.1f} uur oud")
    if oud < -MINUTEN[tf]:
        r.append("kaarsen uit de toekomst: servertijd klopt niet")
    return {"goed": not r, "reden": "; ".join(r), "kaarsen": len(d), "ouderdom_min": round(oud, 1)}
