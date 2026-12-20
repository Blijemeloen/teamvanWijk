# OANDA 1m-maandbestanden (bunqi/OANDA_*) -> MT5-formaat M5 in FTMO-servertijd. Gebruik: python3 -I oanda.py <oanda-map> <uitmap>
import sys, glob, os, pandas as pd
src, out = sys.argv[1], sys.argv[2]
def server(ts): return ts.dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=7)
os.makedirs(out, exist_ok=True)
for r, name in [("OANDA_XAGUSD_Silver","XAGUSD-oanda"),("OANDA_WTICOUSD_West-Texas-Oil","USOIL-oanda"),("OANDA_GBPJPY_GBPJPY","GBPJPY-oanda")]:
    d = pd.concat(pd.read_parquet(f) for f in sorted(glob.glob(f"{src}/{r}/*.parquet"))).drop_duplicates("time").sort_values("time")
    d["t"] = server(pd.to_datetime(d.time, unit="s", utc=True))
    g = d.set_index("t").resample("5min").agg({"open":"first","high":"max","low":"min","close":"last","volume":"sum"}).dropna()
    g = g[g.index >= "2023-01-01"]
    with open(f"{out}/{name}_M5_servertijd.csv","w") as f:
        f.write("<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>\n")
        for t,x in zip(g.index, g.itertuples()): f.write(f"{t:%Y.%m.%d}\t{t:%H:%M:%S}\t{x.open:.5f}\t{x.high:.5f}\t{x.low:.5f}\t{x.close:.5f}\t{int(x.volume)}\t0\t0\n")
    r_ = (g.open/g.close.shift()-1).abs()
    print(name, len(g), g.index[0], g.index[-1], "maxgap%", round(r_.max()*100,2), "per jaar", g.groupby(g.index.year).size().to_dict())
