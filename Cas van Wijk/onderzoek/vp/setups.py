# Ronde 86: volumeprofiel-setups op XAUUSD M5 (MT5-tickvolume), profiel van de vorige servertijd-dag.
# Uitkomst in R (stopafstand), na kosten (cost_bp heen en terug). Stop en doel in dezelfde M5-balk = stop (voorzichtig).
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/",1)[0]); from profiel import profiles
cost_bp = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
f = glob.glob(__file__.rsplit("/",3)[0] + "/marktdata-mt5/XAUUSD+_M5*.csv")[0]
m = pd.read_csv(f, sep="\t"); m.index = pd.to_datetime(m["<DATE>"] + " " + m["<TIME>"])
m = m.rename(columns={"<OPEN>":"open","<LOW>":"low","<HIGH>":"high","<CLOSE>":"close","<TICKVOL>":"vol"})
P = profiles(m); days = sorted(set(m.index.date)); P.index = pd.to_datetime(P.index)
h = m.resample("1h").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
def run(entry_t, d, px, sl, tp, end_t):
    b = m[(m.index >= entry_t) & (m.index < end_t)]; risk = abs(px - sl)
    if risk <= 0 or len(b) == 0: return None
    for lo, hi, c in zip(b.low.values, b.high.values, b.close.values):
        if (d > 0 and lo <= sl) or (d < 0 and hi >= sl): x = sl; break
        if tp is not None and ((d > 0 and hi >= tp) or (d < 0 and lo <= tp)): x = tp; break
    else: x = b.close.values[-1]
    return (d * (x - px) - px * cost_bp / 1e4) / risk
res = []
for i in range(1, len(days)):
    d0, d1 = pd.Timestamp(days[i-1]), pd.Timestamp(days[i])
    if d0 not in P.index: continue
    p = P.loc[d0]; H = h[h.index.normalize() == d1]
    if len(H) < 6: continue
    end = d1 + pd.Timedelta(hours=23, minutes=55); op = H.open.iloc[0]; done = set()
    for k in range(1, len(H) - 1):
        c1, c2 = H.close.iloc[k-1], H.close.iloc[k]; t = H.index[k] + pd.Timedelta(hours=1); px = H.open.iloc[k+1] if k+1 < len(H) else None
        if px is None: break
        ins = lambda c: p.val < c < p.vah
        # A: 80%-regel
        if "A" not in done and (op > p.vah or op < p.val) and ins(c1) and ins(c2):
            d = -1 if op > p.vah else 1; ext = H.high.iloc[:k+1].max() if d < 0 else H.low.iloc[:k+1].min()
            r = run(t, d, px, ext + (0.1 if d < 0 else -0.1), p.val if d < 0 else p.vah, end); done.add("A")
            if r is not None: res.append(("A", d1.year, r))
        # B: uitbraak met acceptatie (opening binnen VA)
        if "B" not in done and ins(op) and ((c1 > p.vah and c2 > p.vah) or (c1 < p.val and c2 < p.val)):
            d = 1 if c2 > p.vah else -1; sl = p.poc; tp = px + d * 2 * abs(px - sl)
            r = run(t, d, px, sl, tp, end + pd.Timedelta(hours=24)); done.add("B")
            if r is not None: res.append(("B", d1.year, r))
        # C: eerste aanraking van de VA-rand van buitenaf -> kaatsen
        if "C" not in done and k >= 2 and (op > p.vah and H.low.iloc[k] <= p.vah < H.close.iloc[k-1]):
            sl = p.vah - (p.vah - p.poc) * 0.5; r = run(t, 1, px, sl, px + 1.5 * (px - sl), end); done.add("C")
            if r is not None: res.append(("C", d1.year, r))
        if "C" not in done and k >= 2 and (op < p.val and H.high.iloc[k] >= p.val > H.close.iloc[k-1]):
            sl = p.val + (p.poc - p.val) * 0.5; r = run(t, -1, px, sl, px - 1.5 * (sl - px), end); done.add("C")
            if r is not None: res.append(("C", d1.year, r))
R = pd.DataFrame(res, columns=["s", "y", "r"])
for s, g in R.groupby("s"):
    t = g.r.mean() / g.r.std() * np.sqrt(len(g))
    print(f"{s} n{len(g):4} gem {g.r.mean():+.3f}R raak {(g.r>0).mean():.0%} t {t:+.2f} | " + " ".join(f"{y}:{z.r.mean():+.2f}({len(z)})" for y, z in g.groupby("y")))
