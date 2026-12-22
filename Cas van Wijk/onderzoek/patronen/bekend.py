# Ronde 93B/C: bekende grafiekpatronen op H1 en H4, en per kwartaal leren welke werken. Gebruik: python bekend.py <datamap>
import sys, numpy as np, pandas as pd
from basis import *
D = sys.argv[1]; Y = (2023, 2024, 2025, 2026)

def pivots(h, l, k=5):
    """Toppen/bodems die pas k balken later bekend zijn: lijst (bekend op, index, prijs)."""
    n = len(h); T, B = [], []
    for i in range(k, n - k):
        if h[i] == h[i - k:i + k + 1].max(): T.append((i + k, i, h[i]))
        if l[i] == l[i - k:i + k + 1].min(): B.append((i + k, i, l[i]))
    return T, B

def detect(b):
    """Signalen op het slot van balk i, spiegelbeeldig: long = zelfde code op de omgekeerde grafiek."""
    out = {}
    for d in (1, -1):
        o, c = d * b.o.values, d * b.c.values; h, l = (b.h.values, b.l.values) if d > 0 else (-b.l.values, -b.h.values); a = b.atr.values; n = len(c)
        s = {k: np.zeros(n, bool) for k in ('dubbel', 'hoofdschouder', 'driehoek', 'vlag', 'omhullend', 'speld', 'binnenbalk', 'drie', 'ster')}
        T, B = pivots(h, l); ti = bi = 0; tp, bt = [], []; used = {}
        lo48 = pd.Series(l).rolling(48).min().values; rng = np.maximum(h - l, 1e-12); body = np.abs(c - o)
        for i in range(60, n):
            while ti < len(T) and T[ti][0] <= i: tp.append(T[ti]); ti += 1
            while bi < len(B) and B[bi][0] <= i: bt.append(B[bi]); bi += 1
            A = a[i]
            if not A > 0: continue
            def once(k, key):
                if used.get(k) == key: return
                used[k] = key; s[k][i] = True
            if len(bt) >= 2:  # dubbele bodem: twee gelijke bodems, slot boven de top ertussen
                p, q = bt[-2], bt[-1]
                if 8 <= q[1] - p[1] <= 60 and abs(p[2] - q[2]) < .75 * A and i - q[1] <= 40:
                    nk = h[p[1]:q[1] + 1].max()
                    if nk - max(p[2], q[2]) > 1.5 * A and c[i] > nk >= c[i - 1]: once('dubbel', q[1])
            if len(bt) >= 3:  # omgekeerd hoofd-schouders
                p, q, r = bt[-3:]
                if r[1] - p[1] <= 100 and q[2] < min(p[2], r[2]) - A and abs(p[2] - r[2]) < 1.5 * A and i - r[1] <= 40:
                    nk = max(h[p[1]:q[1] + 1].max(), h[q[1]:r[1] + 1].max())
                    if c[i] > nk >= c[i - 1]: once('hoofdschouder', r[1])
            if len(bt) >= 2 and len(tp) >= 2:  # driehoek: lagere toppen, hogere bodems, uitbraak boven de toplijn
                p, q, u, v = bt[-2], bt[-1], tp[-2], tp[-1]
                if v[2] < u[2] and q[2] > p[2] and max(v[1], q[1]) - min(u[1], p[1]) <= 80 and i - max(v[1], q[1]) <= 30 and v[1] > u[1]:
                    ln = lambda x: v[2] + (v[2] - u[2]) / (v[1] - u[1]) * (x - v[1])
                    if c[i] > ln(i) and c[i - 1] <= ln(i - 1): once('driehoek', (u[1], v[1]))
            for L in (8, 12, 18):  # vlag: impuls van 4 ATR in 12 balken, rustig vlak, uitbraak
                j = i - L
                if j > 14 and c[j] - c[j - 12] > 4 * A and h[j:i].max() - l[j:i].min() < 2.5 * A and l[j:i].min() > c[j] - .5 * (c[j] - c[j - 12]) and c[i] > h[j:i].max(): once('vlag', j // 24); break
            low = min(l[i], l[i - 1]) <= lo48[i]
            s['omhullend'][i] = low and c[i - 1] < o[i - 1] and c[i] > o[i - 1] and o[i] <= c[i - 1] + .05 * A and body[i] > .5 * A
            s['speld'][i] = l[i] <= lo48[i] and min(o[i], c[i]) - l[i] > .66 * rng[i] and rng[i] > A
            s['binnenbalk'][i] = h[i - 1] < h[i - 2] and l[i - 1] > l[i - 2] and rng[i - 2] > A and c[i] > h[i - 2]
            s['drie'][i] = all(c[i - x] - o[i - x] > .4 * A for x in (0, 1, 2)) and c[i] > c[i - 1] > c[i - 2] and l[i - 2] <= lo48[i - 2] + 1.5 * A
            s['ster'][i] = min(l[i - 1], l[i]) <= lo48[i] and o[i - 2] - c[i - 2] > .7 * A and body[i - 1] < .3 * A and c[i] - o[i] > .5 * A and c[i] > (o[i - 2] + c[i - 2]) / 2
        for k, v in s.items(): out[k, d] = np.where(v)[0]
    return out

rows = []; tab = []
for m in ('XAU', 'BTC5'):
    b1 = load(D, m); y1 = year(b1)
    for tf, H in (('H1', 24), ('H4', 72)):
        if tf == 'H1': b, last = b1, np.arange(len(b1)); at = b1.atr.values
        else:
            g = b1.t // (4 * HR); b = b1.groupby(g).agg(t=('t', 'first'), o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last')).reset_index(drop=True)
            last = np.where(g.values != np.append(g.values[1:], -1))[0]; pc = b.c.shift().fillna(b.o); b['atr'] = (np.maximum(b.h, pc) - np.minimum(b.l, pc)).rolling(48).mean(); at = np.full(len(b1), np.nan); at[last] = b.atr.values; at = pd.Series(at).ffill().values
        raw = {(c, d): simR(b1, m, H, d, c, at) for c in COST for d in (1, -1)}; ex = {k: excess(v, y1) for k, v in raw.items()}
        for (k, d), i in detect(b).items():
            i = nonoverlap(last[i], H); i = i[~np.isnan(raw['x3', d][i])]
            if len(i) < 20: continue
            x = ex['high', d][i]; t = x.mean() / x.std(ddof=1) * len(x) ** .5
            f = lambda c: '/'.join(f'{ex[c, d][i][y1[i] == v].mean():+.2f}' if (y1[i] == v).any() else '  -  ' for v in Y)
            tab.append((t, f"{m:4s} {tf} {k:13s} {'koop   ' if d > 0 else 'verkoop'} n={len(i):4d} t={t:+.1f} extra high {f('high')} x3 {f('x3')} netto {raw['high', d][i].mean():+.2f}/{raw['x3', d][i].mean():+.2f}", all(ex[c, d][i][y1[i] == v].mean() > 0 for c in COST for v in Y if (y1[i] == v).any())))
            for j in i: rows.append((b1.t.values[j] + HR, b1.t.values[min(j + H + 1, len(b1) - 1)], f'{m}|{tf}|{k}|{d}', *(q[c, d][j] for q in (ex, raw) for c in COST)))
tab.sort(reverse=True); print(len(tab), 'toetsen; t > 2:', sum(z[0] > 2 for z in tab), '; t < -2:', sum(z[0] < -2 for z in tab), '; elk jaar plus bij high en x3:', sum(z[2] for z in tab))
print('\n'.join(('* ' if z[2] else '  ') + z[1] for z in tab[:14])); print('  ...'); print('\n'.join('  ' + z[1] for z in tab[-4:]))
R = pd.DataFrame(rows, columns=['t', 'tuit', 'p', 'exh', 'exx', 'rh', 'rx']).sort_values('t'); R.to_csv(D + '/patroontrades.csv', index=False)
print('\nC. elk kwartaal alleen bewezen patronen (verleden: n>=30, t>1,5)'); pick = []
for q in pd.period_range('2023Q3', '2026Q4', freq='Q'):
    a, e = (int(pd.Timestamp(z).timestamp() * 1000) for z in (q.start_time, (q + 1).start_time)); past = R[R.tuit < a].groupby('p').exh.agg(['count', 'mean', 'std']); tt = past['mean'] / past['std'] * past['count'] ** .5
    good = tt[(past['count'] >= 30) & (tt > 1.5)].index; w = R[(R.t >= a) & (R.t < e) & R.p.isin(good)].assign(ng=len(good)); pick.append(w)
P = pd.concat(pick); P['y'] = pd.to_datetime(P.t, unit='ms').dt.year; print(P.groupby('y')[['exh', 'exx', 'rh', 'rx']].mean().round(3).assign(n=P.groupby('y').size()).to_string()); print('t extra R', round(P.exh.mean() / P.exh.std() * len(P) ** .5, 2))
