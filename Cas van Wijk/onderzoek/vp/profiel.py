# Volumeprofiel per servertijd-dag: volume van elke balk gelijk verdeeld over [low, high] in prijsvakken.
# POC = drukste vak, waardegebied (VA) = 70% van het volume rond de POC.
import numpy as np, pandas as pd
def day_profile(b, bin_frac=0.0005, va=0.70):
    lo, hi = b.low.min(), b.high.max(); step = max(lo * bin_frac, 1e-9)
    n = int(np.ceil((hi - lo) / step)) + 1; v = np.zeros(n)
    for l, h, vol in zip(b.low.values, b.high.values, b.vol.values):
        i, j = int((l - lo) // step), int((h - lo) // step); v[i:j + 1] += vol / (j - i + 1)
    p = int(v.argmax()); a, z = p, p; tot = v.sum(); acc = v[p]
    while acc < va * tot and (a > 0 or z < n - 1):
        up = v[z + 1] if z < n - 1 else -1; dn = v[a - 1] if a > 0 else -1
        if up >= dn: z += 1; acc += up
        else: a -= 1; acc += dn
    px = lambda k: lo + (k + 0.5) * step
    return dict(poc=px(p), val=lo + a * step, vah=lo + (z + 1) * step, lo=lo, hi=hi)
def profiles(df):  # df: index servertijd, kolommen low, high, vol
    return pd.DataFrame({d: day_profile(g) for d, g in df.groupby(df.index.date) if len(g) > 20}).T
