"""Koersen. Tijden zijn servertijd (New York + 7 uur) in seconden, zoals MT5 ze geeft."""
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import instellingen as inst
from .markten import MARKTEN, MINUTEN

BRON = inst.BASIS.parent          # map met marktdata-mt5 en marktdata-extern
DAG = 86400
_geheugen, _slot = {}, threading.Lock()


def naar_utc(t):
    """Servertijd -> UTC, met de Amerikaanse zomertijd."""
    s = pd.to_datetime(np.atleast_1d(np.asarray(t, dtype="int64")) - 7 * 3600, unit="s")
    u = s.tz_localize("America/New_York", ambiguous=False, nonexistent="shift_forward").tz_convert("UTC")
    return (u.tz_localize(None).astype("datetime64[s]").astype("int64")).to_numpy()


def server_nu(nu=None):
    ny = pd.Timestamp(nu or time.time(), unit="s", tz="UTC").tz_convert("America/New_York")
    return int(ny.tz_localize(None).timestamp()) + 7 * 3600


def lees_csv(pad, punt):
    d = pd.read_csv(pad, sep="\t")
    d.columns = [c.strip("<>").lower() for c in d.columns]
    t = pd.to_datetime(d.date + " " + d.time, format="%Y.%m.%d %H:%M:%S").astype("datetime64[s]").astype("int64")
    return pd.DataFrame({"t": t, "o": d.open, "h": d.high, "l": d.low, "c": d.close, "v": d.tickvol.astype(float), "spread": d.spread.astype(float) * punt})


def controleer(d):
    """Datakwaliteit. Geeft de schone koersen en een verslag; vult ontbrekende koersen nooit aan."""
    n = len(d)
    ok = np.isfinite(d[["o", "h", "l", "c"]]).all(axis=1) & (d[["o", "h", "l", "c"]] > 0).all(axis=1)
    ok &= (d.h >= d[["o", "c", "l"]].max(axis=1)) & (d.l <= d[["o", "c"]].min(axis=1))
    dubbel = d.t.duplicated()
    volgorde = int((d.t.diff() < 0).sum())
    d = d[ok & ~dubbel].sort_values("t").reset_index(drop=True)
    stap = d.t.diff().median() if len(d) > 1 else 0
    gat = d.t.diff()
    weekdag = pd.to_datetime(d.t, unit="s").dt.day_of_week
    gaten = int(((gat > 6 * 3600) & (weekdag > 0) & (weekdag < 5)).sum())
    return d, {"balken": len(d), "ongeldig": int((~ok).sum()), "dubbel": int(dubbel.sum()), "verkeerde_volgorde": volgorde,
               "stap_minuten": float(stap) / 60, "gaten_doordeweeks_boven_6_uur": gaten, "verwijderd": n - len(d)}


def basis(markt):
    """Lokale historie op de kleinste tijdstap, of None als die er niet is."""
    m = MARKTEN[markt]
    with _slot:
        if markt in _geheugen:
            return _geheugen[markt]
        kas = inst.THUIS / "koersen" / f"{markt}.npz"
        bron = BRON / m.bestand if m.bestand else None
        d = None
        if kas.exists() and not (bron and bron.exists() and bron.stat().st_mtime > kas.stat().st_mtime):
            z = np.load(kas)
            d = pd.DataFrame({k: z[k] for k in ("t", "o", "h", "l", "c", "v", "spread")})
        elif bron and bron.exists():
            d, _ = controleer(lees_csv(bron, m.punt))
            _bewaar(kas, d)
        elif (start := inst.BASIS / "startdata" / f"{markt}.npz").exists():
            z = np.load(start)
            d = pd.DataFrame({k: z[k] for k in ("t", "o", "h", "l", "c", "v", "spread")})
        _geheugen[markt] = d
        return d


def _bewaar(pad, d):
    pad.parent.mkdir(parents=True, exist_ok=True)
    tijdelijk = Path(str(pad) + ".tmp.npz")
    np.savez_compressed(tijdelijk, **{k: d[k].to_numpy() for k in ("t", "o", "h", "l", "c", "v", "spread")})
    tijdelijk.replace(pad)


def vul_aan(markt, nieuw):
    """Voegt gesloten MT5-balken toe aan de lokale historie. Alleen als ze aansluiten op dezelfde broker (MT5-bron)."""
    if MARKTEN[markt].bron not in ("", "MT5-export") or not len(nieuw):
        return 0
    oud = basis(markt)
    nieuw, _ = controleer(nieuw)
    d = nieuw if oud is None else pd.concat([oud, nieuw[nieuw.t > oud.t.iloc[-1]]], ignore_index=True)
    with _slot:
        _geheugen[markt] = d
        _bewaar(inst.THUIS / "koersen" / f"{markt}.npz", d)
    return len(d) - (0 if oud is None else len(oud))


def omzetten(d, tf):
    """Grotere kaarsen uit kleinere. Dag en week volgen de servertijd (17:00 New York)."""
    s = MINUTEN[tf] * 60
    k = ((d.t - 4 * DAG) // s * s + 4 * DAG if tf == "W1" else d.t // s * s).to_numpy()
    begin = np.flatnonzero(np.r_[True, k[1:] != k[:-1]])
    eind = np.r_[begin[1:], len(d)] - 1
    return pd.DataFrame({"t": k[begin], "o": d.o.to_numpy()[begin], "h": np.maximum.reduceat(d.h.to_numpy(), begin), "l": np.minimum.reduceat(d.l.to_numpy(), begin),
                         "c": d.c.to_numpy()[eind], "v": np.add.reduceat(d.v.to_numpy(), begin), "spread": d.spread.to_numpy()[begin]})


def historie(markt, tf, n=None):
    d = basis(markt)
    if d is None:
        return None
    if MINUTEN[tf] < MINUTEN[MARKTEN[markt].basis]:
        return None
    if n:
        d = d.iloc[-int(n * MINUTEN[tf] / MINUTEN[MARKTEN[markt].basis] * 1.6) - 600:]
    u = omzetten(d, tf)
    return u.iloc[-n:].reset_index(drop=True) if n else u
