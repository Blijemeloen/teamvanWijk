# Ronde 93A vervolg: is BTC W240 H24 een plateau, en is het meer dan gewoon trend volgen? Gebruik: python buren.py <datamap>
import sys, numpy as np
from basis import *
D = sys.argv[1]; m = 'BTC5'; H = 24; b = load(D, m); lc = np.log(b.c.values); y = year(b); n = len(b); at = b.atr.values / b.c.values
R = {(c, d): excess(simR(b, m, H, d, c), y) for c in COST for d in (1, -1)}
def sig(W, K, Q, off, STEP=4):
    pts = np.linspace(-W, 0, 25).round().astype(int); I = np.arange(W + 1 + off, n - H - 1, STEP); P = lc[I[:, None] + pts]; P = P - P.mean(1, keepdims=True); P /= P.std(1, keepdims=True) + 1e-12
    fwd = np.clip((lc[I + H] - lc[I]) / at[I], -8, 8); lag = H // STEP + 1; N = len(I); sq = P @ P.T; cs = np.cumsum(fwd); s = np.full(N, np.nan); start = 750 + lag
    for i in range(start, N): s[i] = fwd[np.argpartition(-sq[i, :i - lag + 1], K)[:K]].mean() - cs[i - lag] / (i - lag + 1)
    z = np.abs(s); thr = np.full(N, np.nan)
    for i in range(start + 250, N, 60): thr[i:i + 60] = np.quantile(z[start:i], Q)
    g = np.where(z > thr)[0]; g = g[np.isin(I[g], nonoverlap(I[g], H))]; return I[g], np.sign(s[g])
def show(name, i, d):
    o = [f'{name:26s} n={len(i):4d}']
    for c in COST:
        x = np.where(d > 0, R[c, 1][i], R[c, -1][i]); o.append(c + ' ' + '/'.join(f'{x[y[i] == v].mean():+.2f}' for v in (2023, 2024, 2025, 2026)) + f' t={x.mean() / x.std() * len(x) ** .5:+.1f}')
    print(' | '.join(o))
for W, K, Q, off in [(240, 50, .8, 0), (240, 50, .8, 1), (240, 50, .8, 2), (240, 50, .8, 3), (240, 25, .8, 0), (240, 100, .8, 0), (240, 50, .7, 0), (240, 50, .9, 0), (168, 50, .8, 0), (200, 50, .8, 0), (300, 50, .8, 0), (360, 50, .8, 0), (480, 50, .8, 0)]:
    i, d = sig(W, K, Q, off); show(f'W{W} K{K} q{Q} start+{off}', i, d)
i, d = sig(240, 50, .8, 0); mo = np.sign(lc[i] - lc[i - 240]); print(f'zelfde kant als 10-daagse trend: {np.mean(mo == d) * 100:.0f}%'); show('zelfde momenten, trend', i, mo); q = mo == d; show('eens met trend', i[q], d[q]); show('oneens met trend', i[~q], d[~q])
