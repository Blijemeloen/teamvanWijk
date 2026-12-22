"""Draait in de eigen omgeving van Freqtrade: rekent met hun cijfermodule trades na. Er wordt geen bot gestart en geen beurs benaderd."""
import json
import sys

import pandas as pd
from freqtrade.data.metrics import calculate_expectancy, calculate_max_drawdown

v = json.load(sys.stdin)
t = pd.DataFrame({"close_date": pd.to_datetime(v["eind"], unit="s", utc=True), "profit_abs": v["winst"], "profit_ratio": [x / 10000 for x in v["winst"]]})
e, _ = calculate_expectancy(t)
dd = calculate_max_drawdown(t, starting_balance=10000)
print("UITKOMST " + json.dumps({"goed": True, "tekst": "", "verwachting": float(e), "drawdown": float(dd.relative_account_drawdown * 100)}))
