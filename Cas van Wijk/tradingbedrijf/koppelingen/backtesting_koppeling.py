"""Draait in de eigen omgeving van backtesting.py: rekent de seinen van het bedrijf onafhankelijk na, zonder kosten."""
import json
import sys

import pandas as pd
from backtesting import Backtest, Strategy

v = json.load(sys.stdin)
d = pd.DataFrame({"Open": v["o"], "High": v["h"], "Low": v["l"], "Close": v["c"]}, index=pd.to_datetime(v["t"], unit="s"))
t = v["t"]
sein = {}
j = 0
for klaar, k, stop in v["seinen"]:           # sein hoort bij de laatste kaars voor de instap
    while j < len(t) and t[j] < klaar:
        j += 1
    if 0 < j < len(t) and t[j] - klaar <= 7200:
        sein[j - 1] = (k, stop)


class Narekening(Strategy):
    def init(self):
        self.stops = {}

    def next(self):
        i = len(self.data) - 1
        for x in self.trades:
            if t[min(i + 1, len(t) - 1)] - t[x.entry_bar] >= v["uren"] * 3600:
                x.close()
        if i in sein and not self.position:
            k, stop = sein[i]
            p = d.Open.iloc[i + 1]             # bekend op het moment van uitvoeren; alleen voor stop en doel
            self.stops[i + 1] = stop
            (self.buy if k > 0 else self.sell)(size=1, sl=p - k * stop, tp=p + k * stop * v["doel"])


b = Backtest(d, Narekening, cash=1e7, commission=0, finalize_trades=True)
r = b.run()
T = r["_trades"]
stops = r["_strategy"].stops
R = [abs(x.PnL) / abs(x.Size) / stops[x.EntryBar] * (1 if x.PnL > 0 else -1) for x in T.itertuples() if x.EntryBar in stops]
print("UITKOMST " + json.dumps({"goed": len(R) > 0, "tekst": "", "trades": len(R), "gemiddeld_R": sum(R) / max(len(R), 1), "sharpe": float(r["Sharpe Ratio"])}))
