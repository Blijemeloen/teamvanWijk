"""Backtest op de kleinste kaarsen (M5 of M15).

Instap op de eerste koers na het signaal. Raken stop en doel in dezelfde kaars, dan telt de stop. Een gat door de stop heen telt tegen de
slechtere openingskoers. Per strategie staat hoogstens een trade open. Koersen zijn biedprijzen; kopers betalen de spread bij de instap,
verkopers bij de uitstap.
"""
import numpy as np
import pandas as pd

from .data import naar_utc
from .markten import MARKTEN, MINUTEN

MOTOR = 1   # verhoog bij elke wijziging die uitkomsten verandert


def voer_uit(markt, tf, d, sein, basis, kosten=1.0, van=None, tot=None, vertraging=0):
    """d = kaarsen van het signaal, basis = kleinste kaarsen. Tijden in servertijd. Geeft een tabel met trades; R = resultaat in keren de stop."""
    m = MARKTEN[markt]
    bt, bo, bh, bl, bs = (basis[k].to_numpy() for k in ("t", "o", "h", "l", "spread"))
    duur = MINUTEN[tf] * 60
    i = np.flatnonzero((sein.r != 0) & np.isfinite(sein.stop) & (sein.stop > 0))
    t0 = d.t.to_numpy()[i] + duur
    ok = (t0 >= (van or 0)) & (t0 < (tot or 1 << 60))
    i, t0 = i[ok], t0[ok]
    begin = np.searchsorted(bt, t0) + vertraging
    slip, com = m.slip * kosten, m.commissie * kosten
    uit, vrij = [], 0
    for q, j in zip(i, begin):
        if j >= len(bt) or bt[j] < vrij or bt[j] - (d.t.iat[q] + duur) > 7200:   # weekend of gat: geen instap
            continue
        k, stop = int(sein.r[q]), float(sein.stop[q])
        spread = max(bs[j], m.spread) * kosten
        instap = bo[j] + (spread + slip if k > 0 else -slip)
        sl, tp = instap - k * stop, instap + k * stop * sein.doel
        e = min(np.searchsorted(bt, bt[j] + sein.uren * 3600), len(bt) - 1)
        if tot:
            e = min(e, max(j, np.searchsorted(bt, tot) - 1))
        extra = np.maximum(bs[j:e + 1], m.spread) * kosten if k < 0 else 0
        hoog, laag = bh[j:e + 1] + extra, bl[j:e + 1] + extra
        fs, fd = (laag <= sl, hoog >= tp) if k > 0 else (hoog >= sl, laag <= tp)
        x, y = int(fs.argmax()) if fs.any() else 1 << 40, int(fd.argmax()) if fd.any() else 1 << 40
        if x <= y and x < 1 << 40:
            z, soort = j + x, "stop"
            op = bo[z] + (extra[x] if k < 0 else 0)
            prijs = (min(sl, op) if k > 0 else max(sl, op)) - k * slip
        elif y < 1 << 40:
            z, prijs, soort = j + y, tp, "doel"
        else:
            z, soort = e, "tijd"
            prijs = bo[z] - slip if k > 0 else bo[z] + extra[-1] + slip
        nachten = int(bt[z] // 86400 - bt[j] // 86400)
        swap = nachten / 365 * (m.swap_lang if k > 0 else m.swap_kort) * instap * kosten
        r = (k * (prijs - instap) - com - swap) / stop
        uit.append((bt[j], bt[z], k, instap, prijs, stop, r, soort, (spread + 2 * slip + com + swap) / stop))
        vrij = bt[z] + 1
    return pd.DataFrame(uit, columns=["t", "eind", "richting", "instap", "uitstap", "stop", "R", "soort", "kosten"])


def sessie(t):
    u = (naar_utc(t) % 86400) / 3600
    return np.select([u < 7, u < 13, u < 21], ["Azië", "Londen", "New York"], "Laat")


def regime(d1, t):
    """Marktregime uit de laatst gesloten dagkaars: trend of zijwaarts, rustig of beweeglijk."""
    from .indicatoren import adx, atr
    a = adx(d1)[0]
    v = pd.Series(atr(d1) / d1.c)
    hoog = (v > v.rolling(120, min_periods=30).median()).to_numpy()
    j = np.searchsorted(d1.t.to_numpy() + 86400, np.asarray(t), side="right") - 1
    n = np.where(np.nan_to_num(a) >= 25, "Trend", "Zijwaarts").astype(object) + np.where(hoog, ", beweeglijk", ", rustig")
    return np.where(j >= 30, n[np.maximum(j, 0)], "Onbekend")
