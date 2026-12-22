"""Smart Money Concepts als vaste, testbare regels. Alles op balk i gebruikt alleen balken tot en met i."""
import numpy as np

from .indicatoren import atr, draaipunten


def structuur(d, k=3):
    """Per balk: trend, break of structure (bos), change of character (choch), liquidity sweep, en de laatste top en bodem."""
    top, bodem, _, _ = draaipunten(d, k)
    c, h, l = d.c.to_numpy(), d.h.to_numpy(), d.l.to_numpy()
    n = len(d)
    trend, bos, choch, sweep = (np.zeros(n, dtype=int) for _ in range(4))
    nu, gebruikt_t, gebruikt_b = 0, np.nan, np.nan
    for i in range(1, n):
        t, b = top[i - 1], bodem[i - 1]
        if h[i] > t and c[i] < t:
            sweep[i] = -1
        elif l[i] < b and c[i] > b:
            sweep[i] = 1
        if c[i] > t and t != gebruikt_t:
            (choch if nu < 0 else bos)[i] = 1
            nu, gebruikt_t = 1, t
        elif c[i] < b and b != gebruikt_b:
            (choch if nu > 0 else bos)[i] = -1
            nu, gebruikt_b = -1, b
        trend[i] = nu
    return {"trend": trend, "bos": bos, "choch": choch, "sweep": sweep, "top": top, "bodem": bodem}


def fvg(d, minimaal=.25):
    """Fair value gap: 1 = gat omhoog tussen balk i-2 en i, -1 = omlaag. Minstens `minimaal` ATR groot. Geeft ook de randen."""
    a = atr(d)
    h2, l2 = d.h.shift(2).to_numpy(), d.l.shift(2).to_numpy()
    h, l = d.h.to_numpy(), d.l.to_numpy()
    op, neer = (l - h2) > minimaal * a, (l2 - h) > minimaal * a
    return np.where(op, 1, np.where(neer, -1, 0)), np.where(op, h2, np.where(neer, h, np.nan)), np.where(op, l, np.where(neer, l2, np.nan))


def orderblocks(d, s=None, uitbraak=1.0, leven=200):
    """Laatste tegengestelde kaars voor een structuurbreuk van minstens `uitbraak` ATR.

    Geeft per balk 1/-1 als de koers voor het eerst terugkomt in een blok, plus de onder- en bovenkant, en de blokken die nu nog vers zijn.
    """
    s = s or structuur(d)
    a = atr(d)
    o, h, l, c = (d[x].to_numpy() for x in "ohlc")
    breuk = s["bos"] + s["choch"]
    n = len(d)
    raak, onder, boven, vers = np.zeros(n, dtype=int), np.full(n, np.nan), np.full(n, np.nan), []
    for i in range(1, n):
        over = []
        for b in vers:
            begin, kant, lo, hi = b
            if i - begin > leven:
                continue
            if (kant > 0 and l[i] <= hi) or (kant < 0 and h[i] >= lo):
                if not raak[i]:
                    raak[i], onder[i], boven[i] = kant, lo, hi
                continue
            over.append(b)
        vers = over
        k = breuk[i]
        if k and np.isfinite(a[i]):
            j = i - 1
            while j > i - 12 and j > 0 and (c[j] - o[j]) * k >= 0:
                j -= 1
            if (c[j] - o[j]) * k < 0 and abs(c[i] - (h[j] if k > 0 else l[j])) >= uitbraak * a[i]:
                vers.append((i, k, l[j], h[j]))
    return raak, onder, boven, vers
