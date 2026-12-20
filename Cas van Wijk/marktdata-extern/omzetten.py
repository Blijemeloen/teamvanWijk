# Zet externe 1m/5m-data om naar M5 in MT5-exportformaat (servertijd FTMO = New York + 7 uur), vanaf 2023.
import pandas as pd, sys, os
src, out = sys.argv[1], sys.argv[2]
def server(ts):  # UTC -> servertijd: NY + 7 uur
    return (ts.dt.tz_convert("America/New_York") + pd.Timedelta(hours=7)).dt.tz_localize(None)
def m5(d):
    d = d.set_index("t").sort_index()
    g = d.resample("5min", label="left", closed="left").agg({"open":"first","high":"max","low":"min","close":"last","volume":"sum"}).dropna(subset=["open"])
    return g
def write(g, name):
    g = g[g.index >= "2023-01-01"]
    with open(os.path.join(out, name), "w") as f:
        f.write("<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>\n")
        for t, r in g.iterrows():
            f.write(f"{t:%Y.%m.%d}\t{t:%H:%M:%S}\t{r.open:.5f}\t{r.high:.5f}\t{r.low:.5f}\t{r.close:.5f}\t{int(r.volume)}\t0\t0\n")
    print(name, len(g), g.index.min(), g.index.max())
def roll_adjust(d, ref=None):
    # Contractwissel: grootste sprong op de eerste handelsminuut van een maandag (of zondagavond) in maart/juni/sept/dec, dag 8-18.
    d = d.sort_values("ts").reset_index(drop=True)
    gap = d.open - d.close.shift()
    wd = d.ts.dt.weekday
    m = (d.ts.dt.month.isin([3,6,9,12]) & d.ts.dt.day.between(7,22) & (d.ts.dt.minute==0)
         & ((wd.isin([0,1])&(d.ts.dt.hour==0)) | ((wd==6)&d.ts.dt.hour.isin([22,23])) | ((wd==0)&(d.ts.dt.hour==22))))
    adj = pd.Series(0.0, index=d.index); log=[]
    for (y, mo), grp in d[m].groupby([d.ts.dt.year, d.ts.dt.month]):
        i = gap[grp.index].idxmax(); g = gap[i]
        if ref is not None and d.ts[i].weekday()==6:  # zondag-open: weekendsprong eraf (schatting via ES op dezelfde minuut)
            r = ref.set_index("ts"); t = d.ts[i]; k = r.index.get_loc(t)
            g -= d.close[i-1] * (r.open.iloc[k]/r.close.iloc[k-1]-1)
        adj[i] = g; log.append((str(d.ts[i])[:16], round(g,2)))
    cum = adj[::-1].cumsum()[::-1].shift(-1).fillna(0)  # alles vóór een wissel verschuiven
    for c in ["open","high","low","close"]: d[c] = d[c] + cum
    print("wissels", log); return d
os.makedirs(out, exist_ok=True)
es = pd.read_parquet(f"{src}/fut_ES.parquet"); es = es[es.ts >= "2022-12-01"].sort_values("ts").reset_index(drop=True)
for root, name in [("ES","US500-fut"),("NQ","US100-fut")]:
    d = pd.read_parquet(f"{src}/fut_{root}.parquet"); d = d[d.ts >= "2022-12-01"]; d = roll_adjust(d, None if root=="ES" else es)
    d["t"] = server(d.ts); write(m5(d), f"{name}_M5_servertijd.csv")
for s in ["EURUSD","USDJPY"]:
    d = pd.read_csv(f"{src}/{s}_5min.csv"); d["ts"] = pd.to_datetime(d.timestamp, utc=True); d = d[d.ts >= "2022-12-01"]
    d["t"] = server(d.ts); write(m5(d), f"{s}-dukascopy_M5_servertijd.csv")
