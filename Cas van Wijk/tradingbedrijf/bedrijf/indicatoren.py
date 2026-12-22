"""Indicatoren. Elke waarde op balk i gebruikt alleen balken tot en met i."""
import numpy as np
import pandas as pd


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False, min_periods=n).mean().to_numpy()


def sma(x, n):
    return pd.Series(x).rolling(n).mean().to_numpy()


def std(x, n):
    return pd.Series(x).rolling(n).std(ddof=0).to_numpy()


def wilder(x, n):
    return pd.Series(x).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()


def atr(d, n=14):
    v = d.c.shift(1).fillna(d.o)
    return wilder(np.maximum(d.h, v) - np.minimum(d.l, v), n)


def rsi(x, n=14):
    v = pd.Series(x).diff().fillna(0)
    op, neer = wilder(v.clip(lower=0), n), wilder(-v.clip(upper=0), n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(neer == 0, np.where(op == 0, 50, 100), 100 - 100 / (1 + op / neer))


def macd(x, snel=12, traag=26, sein=9):
    m = ema(x, snel) - ema(x, traag)
    s = pd.Series(m).ewm(span=sein, adjust=False, min_periods=sein).mean().to_numpy()
    return m, s, m - s


def adx(d, n=14):
    op, neer = d.h.diff().fillna(0), (-d.l.diff()).fillna(0)
    p = np.where((op > neer) & (op > 0), op, 0.0)
    m = np.where((neer > op) & (neer > 0), neer, 0.0)
    a = atr(d, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        pdi, mdi = 100 * wilder(p, n) / a, 100 * wilder(m, n) / a
        dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
    return wilder(np.nan_to_num(dx), n), pdi, mdi


def bollinger(x, n=20, k=2):
    m, s = sma(x, n), std(x, n)
    return m - k * s, m, m + k * s


def vwap(d):
    """Gemiddelde prijs naar tickvolume, elke serverdag opnieuw. Tickvolume is geen echt beursvolume."""
    dag = d.t // 86400
    p = (d.h + d.l + d.c) / 3
    v = d.v.clip(lower=1)
    return ((p * v).groupby(dag).cumsum() / v.groupby(dag).cumsum()).to_numpy()


def hoogste(x, n):
    """Hoogste van de n balken voor deze balk."""
    return pd.Series(x).rolling(n).max().shift(1).to_numpy()


def laagste(x, n):
    return pd.Series(x).rolling(n).min().shift(1).to_numpy()


def draaipunten(d, k=3):
    """Laatst bevestigde top en bodem per balk. Een punt telt pas k balken later mee."""
    h, l = d.h, d.l
    # het midden van het venster van 2k+1 balken, bekend op de laatste balk ervan
    top = h.shift(k).eq(h.rolling(2 * k + 1).max())
    bodem = l.shift(k).eq(l.rolling(2 * k + 1).min())
    return h.shift(k).where(top).ffill().to_numpy(), l.shift(k).where(bodem).ffill().to_numpy(), top.to_numpy(), bodem.to_numpy()


def divergentie(d, k=3):
    """1 = lagere bodem in prijs met hogere RSI, -1 = hogere top met lagere RSI, op het moment van bevestigen."""
    r = pd.Series(rsi(d.c)).shift(k)
    _, _, top, bodem = draaipunten(d, k)
    uit = np.zeros(len(d), dtype=int)
    for vlag, prijs, kant in ((bodem, d.l.shift(k), 1), (top, d.h.shift(k), -1)):
        i = np.flatnonzero(vlag)
        if len(i) > 1:
            p, q = prijs.to_numpy()[i], r.to_numpy()[i]
            uit[i[1:][(kant * np.diff(p) < 0) & (kant * np.diff(q) > 0)]] = kant
    return uit


def kaarspatroon(d):
    """1 = koop, -1 = verkoop: omsluitende kaars of lange staart."""
    o, h, l, c = (d[k].to_numpy() for k in "ohlc")
    vo, vc = np.r_[o[0], o[:-1]], np.r_[c[0], c[:-1]]
    b = np.maximum(h - l, 1e-12)
    lijf = np.abs(c - o)
    uit = np.zeros(len(d), dtype=int)
    uit[((c > o) & (vc < vo) & (c >= vo) & (o <= vc)) | ((np.minimum(o, c) - l > .6 * b) & (lijf < .3 * b))] = 1
    uit[((c < o) & (vc > vo) & (c <= vo) & (o >= vc)) | ((h - np.maximum(o, c) > .6 * b) & (lijf < .3 * b))] = -1
    return uit
