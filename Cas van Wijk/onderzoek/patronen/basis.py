# Ronde 93: gedeelde meetlat. R van een trade vanaf elke uurbalk, na kosten, met stop 2 ATR en vaste looptijd.
import numpy as np, pandas as pd
HR = 3600000
COST = {'high': (1.6, .00006), 'x3': (2.5, .0001)}
CFG = {'XAU': (.00003, .0002, .00005, 1.4), 'BTC5': (.00005, .0006, .0006, 1.)}  # commissie, swap long/short per nacht, nachtfactor (woensdag driedubbel)

def load(D, m):
    b = pd.read_csv(f'{D}/{m}.csv'); pc = b.c.shift().fillna(b.o); b['atr'] = (np.maximum(b.h, pc) - np.minimum(b.l, pc)).rolling(48).mean(); return b

def simR(b, m, H, d, cost, atr=None):
    """R voor een besluit op het slot van balk i, instap op de opening van i+1."""
    k, slip = COST[cost]; com, sl_, ss_, nf = CFG[m]; n = len(b); o, h, l, c, sp = (b[x].values for x in ('o', 'h', 'l', 'c', 'sp'))
    a = b.atr.values if atr is None else atr; i = np.arange(n - H - 1); s = sp[i + 1] * k; e = (o[i + 1] + (s if d > 0 else 0)) * (1 + d * slip); dist = 2 * a[i]; stop = e - d * dist
    ex = np.full(len(i), np.nan); end = i + H
    for q in range(1, H + 1):
        j = i + q; sj = sp[j] * k; op = np.isnan(ex)
        hit = op & ((l[j] <= stop) if d > 0 else (h[j] + sj >= stop)); px = np.minimum(stop, o[j]) if d > 0 else np.maximum(stop, o[j] + sj)
        ex[hit] = px[hit]; end[hit] = j[hit]
    op = np.isnan(ex); j = i + H; ex[op] = (c[j] + (0 if d > 0 else sp[j] * k))[op]; ex *= 1 - d * slip
    night = (b.t.values[end] // 86400000 - b.t.values[i + 1] // 86400000) * (5 / 7 if m == 'XAU' else 1)
    r = ((ex - e) * d - e * com * k - e * (sl_ if d > 0 else ss_) * nf * night) / dist
    out = np.full(n, np.nan); out[:len(i)] = r; return out

def year(b): return pd.to_datetime(b.t + HR, unit='ms').dt.year.values

def excess(r, y):
    """R min het gemiddelde van alle momenten in dezelfde richting in hetzelfde jaar."""
    x = r.copy()
    for v in np.unique(y): x[y == v] -= np.nanmean(r[y == v])
    return x

def nonoverlap(idx, H):
    keep, last = [], -10**9
    for i in idx:
        if i >= last + H: keep.append(i); last = i
    return np.array(keep, int)
