"""Machine learning: een model dat echt getraind wordt (scikit-learn), alleen op koersen van voor het moment waarop het voorspelt."""
import hashlib
import json

import numpy as np

from . import indicatoren as I
from . import smc
from .strategieen import Sein, _utc_uur

VOORUIT = 8


def kenmerken(d):
    a = I.atr(d)
    c = d.c.to_numpy()
    k = {f"rend{n}": (c - np.r_[np.full(n, np.nan), c[:-n]]) / a for n in (1, 3, 8, 24, 72)}
    k["rsi"] = I.rsi(c)
    k["macd"] = I.macd(c)[2] / a
    k["ema50"], k["ema200"] = (c - I.ema(c, 50)) / a, (c - I.ema(c, 200)) / a
    k["adx"], pdi, mdi = I.adx(d)
    k["di"] = pdi - mdi
    k["vol"] = a / I.sma(a, 240)
    k["vwap"] = (c - I.vwap(d)) / a
    k["volume"] = d.v.to_numpy() / I.sma(d.v, 120)
    s = smc.structuur(d)
    k["structuur"] = s["trend"]
    k["top"], k["bodem"] = (c - s["top"]) / a, (c - s["bodem"]) / a
    k["uur"], k["dag"] = _utc_uur(d), (d.t.to_numpy() // 86400 + 4) % 7
    return list(k), np.column_stack(list(k.values())).astype(float)


def voorspel(d, eerste=3000, stap=1500):
    """Uitdijend venster: train op alles ervoor, laat VOORUIT balken vrij, voorspel het volgende stuk. Geeft kansen en een trainingsverslag."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    namen, X = kenmerken(d)
    c = d.c.to_numpy()
    y = np.r_[c[VOORUIT:] > c[:-VOORUIT], np.zeros(VOORUIT, dtype=bool)]
    kans, verslag = np.full(len(d), np.nan), []
    for b in range(eerste, len(d), stap):
        einde = b - VOORUIT
        m = HistGradientBoostingClassifier(max_iter=120, learning_rate=.05, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=5, random_state=1)
        m.fit(X[300:einde], y[300:einde])
        e = min(b + stap, len(d))
        kans[b:e] = m.predict_proba(X[b:e])[:, 1]
        w = slice(b, min(e, len(d) - VOORUIT))
        verslag.append({"getraind_op": einde - 300, "getraind_tot": int(d.t.iat[einde]), "goed_buiten_training": float(((kans[w] > .5) == y[w]).mean())})
    return kans, {"model": "HistGradientBoostingClassifier", "kenmerken": namen, "rondes": verslag,
                  "vingerafdruk": hashlib.sha256(json.dumps(verslag).encode()).hexdigest()[:16]}


def seinen(d, kans, p):
    k = np.where(kans > .5 + p["rand"], 1, np.where(kans < .5 - p["rand"], -1, 0))
    return Sein(k, I.atr(d) * 2, p["doel"], VOORUIT)
