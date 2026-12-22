"""Prestatiecijfers uit echte trades. Rendement bij een vast risico per trade."""
import math

import numpy as np
import pandas as pd

RISICO = .0025


def _dag(tr, van, tot):
    dagen = np.arange(van // 86400, tot // 86400 + 1)
    x = np.zeros(len(dagen))
    if len(tr):
        np.add.at(x, np.clip(tr.eind.to_numpy() // 86400 - dagen[0], 0, len(x) - 1), tr.R.to_numpy() * RISICO)
    return x


def drawdown(x):
    e = np.cumprod(1 + np.r_[0, x])
    return float((1 - e / np.maximum.accumulate(e)).max())


def cijfers(tr, van, tot, uitgebreid=False, d1=None):
    n = len(tr)
    maanden = max((tot - van) / 86400 / 30.4375, 1e-9)
    if not n:
        return {"trades": 0, "netto_pct": 0.0, "maand_pct": 0.0}
    r = tr.R.to_numpy()
    w, v = r[r > 0], r[r <= 0]
    dag = _dag(tr, van, tot)
    netto = float(np.prod(1 + r * RISICO) - 1)
    sd, neer = dag.std(), math.sqrt((np.minimum(dag, 0) ** 2).mean())
    reeks = m = 0
    for q in r:
        m = m + 1 if q <= 0 else 0
        reeks = max(reeks, m)
    uit = {"trades": n, "netto_pct": netto * 100, "maand_pct": ((1 + netto) ** (1 / maanden) - 1) * 100, "winrate": float((r > 0).mean() * 100),
           "profit_factor": float(w.sum() / -v.sum()) if v.sum() < 0 else None, "max_drawdown_pct": drawdown(r * RISICO) * 100,
           "sharpe": float(dag.mean() / sd * math.sqrt(365)) if sd else 0.0, "sortino": float(dag.mean() / neer * math.sqrt(365)) if neer else 0.0,
           "expectancy_R": float(r.mean()), "gem_winst_R": float(w.mean()) if len(w) else 0.0, "gem_verlies_R": float(v.mean()) if len(v) else 0.0,
           "risk_reward": float(w.mean() / -v.mean()) if len(w) and v.sum() < 0 else None, "langste_verliesreeks": reeks, "kosten_R": float(tr.kosten.mean())}
    if uitgebreid:
        from .backtest import regime, sessie
        groep = lambda k: {str(a): {"trades": len(g), "winrate": float((g > 0).mean() * 100), "expectancy_R": float(g.mean())} for a, g in tr.R.groupby(k)}
        uit["per_sessie"] = groep(sessie(tr.t.to_numpy()))
        if d1 is not None:
            uit["per_regime"] = groep(regime(d1, tr.t.to_numpy()))
        mnd = pd.to_datetime(tr.eind, unit="s").dt.strftime("%Y-%m")
        uit["per_maand"] = {k: float((np.prod(1 + g * RISICO) - 1) * 100) for k, g in tr.R.groupby(mnd.to_numpy())}
        uit.update(monte_carlo(r))
    return uit


def monte_carlo(r, n=2000, zaad=7):
    """Trekt blokken van vijf trades opnieuw, zodat reeksen verlies samen blijven."""
    g = np.random.default_rng(zaad)
    L = len(r)
    if L < 10:
        return {}
    b = max(1, math.ceil(L / 5))
    ix = (g.integers(0, L, (n, b))[:, :, None] + np.arange(5)).reshape(n, -1)[:, :L] % L
    x = r[ix]
    e = np.cumprod(1 + x * RISICO, axis=1)
    top = np.maximum.accumulate(np.c_[np.ones(n), e], axis=1)[:, 1:]
    dd = (1 - e / top).max(axis=1) * 100
    p = lambda a, *q: [float(v) for v in np.percentile(a, q)]
    return {"expectancy_95": p(x.mean(axis=1), 2.5, 97.5), "netto_95": p((e[:, -1] - 1) * 100, 2.5, 97.5), "winrate_95": p((x > 0).mean(axis=1) * 100, 2.5, 97.5),
            "drawdown_mc_mediaan": p(dd, 50)[0], "drawdown_mc_95": p(dd, 95)[0], "kans_verlies_pct": float((e[:, -1] < 1).mean() * 100),
            "kans_drawdown_5pct": float((dd >= 5).mean() * 100)}


def _phi(x):
    return .5 * (1 + math.erf(x / math.sqrt(2)))


def _phi_inv(p):
    from statistics import NormalDist
    return NormalDist().inv_cdf(p)


def deflated_sharpe(r, sharpes, proeven):
    """Kans dat de Sharpe per trade echt boven nul ligt, nadat er `proeven` varianten zijn geprobeerd (Bailey en Lopez de Prado, 2014)."""
    n = len(r)
    if n < 20 or r.std() == 0:
        return 0.0
    s = r.mean() / r.std(ddof=1)
    var = float(np.var(sharpes, ddof=1)) if len(sharpes) > 1 else 0.0
    g = .5772156649
    N = max(proeven, 2)
    grens = math.sqrt(var) * ((1 - g) * _phi_inv(1 - 1 / N) + g * _phi_inv(1 - 1 / (N * math.e)))
    z = (r - r.mean()) / r.std()
    noemer = 1 - (z ** 3).mean() * s + ((z ** 4).mean() - 1) / 4 * s * s
    return _phi((s - grens) * math.sqrt(n - 1) / math.sqrt(max(noemer, 1e-9)))
