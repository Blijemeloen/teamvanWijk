"""Draait in de eigen omgeving van OpenBB (versie 5: indeling per bron). Bronnen zonder sleutel: Federal Reserve en ECB."""
import json
import sys

v = json.load(sys.stdin)
from openbb import obb  # noqa: E402

uit, fout = {}, []
import datetime as dt  # noqa: E402

van = (dt.date.today() - dt.timedelta(days=14)).isoformat()
try:
    r = obb.federal_reserve.treasury_rates(start_date=van).to_df().dropna(how="all")
    uit["rentes"] = {"datum": str(r.index[-1])[:10], **{k: round(float(r.iloc[-1][k]) * 100, 2) for k in r.columns if k in ("year_2", "year_10", "year_30")}}
except Exception as e:
    fout.append(f"rentes: {type(e).__name__}")
try:
    k = obb.ecb.calendar()
    k = k.to_df() if hasattr(k, "to_df") else k
    uit["ecb_kalender"] = len(k)
except Exception as e:
    fout.append(f"ECB: {type(e).__name__}")
x = uit.get("rentes")
print("UITKOMST " + json.dumps({"goed": bool(x), "tekst": (f"Federal Reserve {x['datum']}: 2 jaar {x.get('year_2')}%, 10 jaar {x.get('year_10')}%. ECB-kalender: {uit.get('ecb_kalender', 'GEEN DATA')} regels" if x else "Geen gegevens") + (". Niet gelukt: " + ", ".join(fout) if fout else ""), "gegevens": uit}))
