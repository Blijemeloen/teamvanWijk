"""Draait in de eigen omgeving van gs-quant. Alleen lokale berekeningen; er is geen account bij Goldman Sachs nodig."""
import json
import sys

import gs_quant.timeseries as ts
import pandas as pd

v = json.load(sys.stdin)
s = pd.Series(v["c"], index=pd.to_datetime(v["t"], unit="s").normalize()).astype(float)
s = s[~s.index.duplicated(keep="last")]
r = {"volatiliteit": float(ts.volatility(s, 60).iloc[-1]), "drawdown": float(-ts.max_drawdown(s).min() * 100), "rsi": float(ts.relative_strength_index(s, 14).dropna().iloc[-1].squeeze())}
print("UITKOMST " + json.dumps({"goed": True, "tekst": "", "cijfers": r}))
