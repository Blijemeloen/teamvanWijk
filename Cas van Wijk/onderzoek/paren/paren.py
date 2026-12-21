# Ronde 89: paarhandel (markt-neutraal) op H1. spread = log(A) - beta*log(B), beta en z over een rollend venster (alleen verleden).
# Instap |z|>zin, uit bij z door 0 of na maxh uur, stop bij |z|>zstop. Rendement per trade = som beide benen (gelijke waarde), na kosten.
import sys, glob, numpy as np, pandas as pd
R = __file__.rsplit("/", 3)[0]
def mt5(prefix):
    f = glob.glob(f"{R}/marktdata-mt5/{prefix}*.csv")[0]; d = pd.read_csv(f, sep="\t")
    return pd.Series(d["<CLOSE>"].values, index=pd.to_datetime(d["<DATE>"] + " " + d["<TIME>"]))
def ext(name):
    d = pd.read_csv(f"{R}/marktdata-extern/{name}_M5_servertijd.csv", sep="\t")
    return pd.Series(d["<CLOSE>"].values, index=pd.to_datetime(d["<DATE>"] + " " + d["<TIME>"]))
def h1(s): return s.resample("1h").last().dropna()
def pair(a, b, cost_bp, W=500, Z=100, zin=2.0, zstop=4.0, maxh=120):
    x = pd.concat([np.log(h1(a)), np.log(h1(b))], axis=1, keys=["a", "b"]).dropna()
    cov = x.a.rolling(W).cov(x.b); var = x.b.rolling(W).var(); beta = (cov / var).shift(1)
    sp = x.a - beta * x.b; mu = sp.rolling(Z).mean().shift(1); sd = sp.rolling(Z).std().shift(1); z = (sp - mu) / sd
    ra, rb = x.a.diff().shift(-1), x.b.diff().shift(-1)  # rendement van volgend uur
    pos, held, out, cur = 0, 0, [], 0.0; bt = 1.0
    for t, zz, r1, r2, bb in zip(x.index, z.values, ra.values, rb.values, beta.values):
        if np.isnan(zz) or np.isnan(r1) or np.isnan(r2): continue
        if pos == 0 and abs(zz) > zin and abs(zz) < zstop:
            pos, held, cur, bt, t0 = -np.sign(zz), 0, -cost_bp / 1e4, min(max(bb, 0.2), 3), t
        if pos != 0:
            w = 1 / (1 + bt)  # gelijke verdeling: been A gewicht w, been B gewicht bt*w
            cur += pos * (w * r1 - bt * w * r2); held += 1
            if (pos * zz >= 0) or abs(zz) > zstop or held >= maxh: out.append((t0.year, cur)); pos = 0
    r = pd.DataFrame(out, columns=["y", "r"]); return r
pairs = {"XAU/XAG": (mt5("XAUUSD__H1"), ext("XAGUSD-oanda"), 4), "US500/US100": (ext("US500-fut"), ext("US100-fut"), 2),
         "EURUSD/GBPUSD*": (ext("EURUSD-dukascopy"), None, 1)}
for name, (a, b, c) in pairs.items():
    if b is None: continue
    for zin in [1.5, 2.0, 2.5]:
        r = pair(a, b, c, zin=zin)
        sh = r.r.mean() / r.r.std() * np.sqrt(len(r) / 4) if len(r) > 2 else 0
        print(f"{name} z{zin}: n{len(r)} gem {r.r.mean()*1e4:+.1f}bp raak {(r.r>0).mean():.0%} jaar-Sharpe~{sh:+.2f} | " +
              " ".join(f"{y}:{g.r.sum()*100:+.1f}%({len(g)})" for y, g in r.groupby("y")))
