# Ronde 93A: "dit zag er toen zo uit". Gebruik: python lijken.py <datamap> [placebo's]
import sys, numpy as np
from basis import *
D, NP = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100; K, STEP, MINLIB = 50, 4, 750
for m in ('XAU', 'BTC5'):
    b = load(D, m); lc = np.log(b.c.values); y = year(b); n = len(b); at = b.atr.values / b.c.values
    for W in (24, 72, 240):
        pts = np.linspace(-W, 0, 25).round().astype(int)
        for H in (12, 24, 72):
            I = np.arange(max(W, 48) + 1, n - H - 1, STEP); P = lc[I[:, None] + pts]; P = P - P.mean(1, keepdims=True); P /= P.std(1, keepdims=True) + 1e-12
            fwd = np.clip((lc[I + H] - lc[I]) / at[I], -8, 8); lag = H // STEP + 1  # afloop van buur j moet bekend zijn op besluit i
            sq = P @ P.T; N = len(I); run = {False: None}; rng = np.random.default_rng(5)
            R = {(c, d): excess(simR(b, m, H, d, c), y) for c in COST for d in (1, -1)}; raw = {(c, d): simR(b, m, H, d, c) for c in COST for d in (1, -1)}
            cs = np.cumsum(fwd); NB = np.zeros((N, K), int); start = MINLIB + lag
            for i in range(start, N): NB[i] = np.argpartition(-sq[i, :i - lag + 1], K)[:K]
            def score(real):
                s = np.full(N, np.nan)
                q = NB[start:] if real else (rng.random((N - start, K)) * (np.arange(start, N) - lag + 1)[:, None]).astype(int)
                s[start:] = fwd[q].mean(1) - cs[np.arange(start, N) - lag] / (np.arange(start, N) - lag + 1); return s
            def trade(s):
                z = np.abs(s); thr = np.full(N, np.nan)
                for i in range(start + 250, N, 60): thr[i:i + 60] = np.quantile(z[start:i], .8)
                g = np.where(z > thr)[0]
                keep = np.isin(I[g], nonoverlap(I[g], H)); g = g[keep]; return I[g], np.sign(s[g])
            def res(idx, sd, c, T): return np.where(sd > 0, T[c, 1][idx], T[c, -1][idx])
            s = score(True); idx, sd = trade(s); ok = ~np.isnan(s); ic = np.corrcoef(s[ok], fwd[ok])[0, 1]; pl = []
            for _ in range(NP): a, e = trade(score(False)); pl.append(np.nanmean(res(a, e, 'high', R)))
            line = []
            for c in COST:
                x = res(idx, sd, c, R); w = res(idx, sd, c, raw); line.append(c + ' extra ' + '/'.join(f'{np.nanmean(x[y[idx] == v]):+.2f}' for v in (2023, 2024, 2025, 2026)) + f' t={np.nanmean(x) / np.nanstd(x) * len(x) ** .5:+.1f} netto {np.nanmean(w):+.2f}')
            mu = np.nanmean(res(idx, sd, 'high', R)); print(f'{m:4s} W{W:<3d} H{H:<2d} n={len(idx):4d} long {np.mean(sd > 0) * 100:3.0f}% corr {ic:+.3f} | ' + ' | '.join(line) + f' | beter dan {np.mean(mu > np.array(pl)) * 100:.0f}% placebo')
