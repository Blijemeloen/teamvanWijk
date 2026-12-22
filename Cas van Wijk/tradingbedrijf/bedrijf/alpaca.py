"""Papieren aandelenorders bij Alpaca, los van MetaTrader. Alleen op jouw knop, altijd met stop, en langs dezelfde noodstop en grenzen."""
import math
import time

from . import db, koppeling, risico


def plaats(symbool, kant, stop):
    if risico.noodstop_stand()["aan"]:
        raise PermissionError("Noodstop staat aan")
    r = koppeling.roep("alpaca", {"roep": [["get_account_info", {}], ["get_clock", {}], ["get_all_positions", {}], ["get_orders", {"status": "open"}], ["get_stock_latest_quote", {"symbols": symbool}]]})
    if not r["goed"]:
        raise ValueError("Alpaca: " + r["tekst"])
    u, g = r["uit"], risico.grenzen()
    a = u["get_account_info"]
    q = (u["get_stock_latest_quote"].get("quotes") or {}).get(symbool) or {}
    prijs = float(q.get("ap") if kant == "buy" else q.get("bp") or 0)
    if not u["get_clock"].get("is_open"):
        raise ValueError("De Amerikaanse beurs is dicht")
    if a.get("trading_blocked") or prijs <= 0 or not math.isfinite(prijs):
        raise ValueError("Geen geldige koers of het account is geblokkeerd")
    lijst = lambda x: x if isinstance(x, list) else x.get("result", [])
    if any(p.get("symbol") == symbool for p in lijst(u["get_all_positions"]) + lijst(u["get_orders"])):
        raise ValueError("Er staat al een trade of order in " + symbool)
    v, gisteren = float(a["equity"]), float(a.get("last_equity") or a["equity"])
    if 1 - v / gisteren + g["per_trade"] > g["max_dag"]:
        raise PermissionError("Dagverlies komt boven de grens")
    afstand = (prijs - stop) * (1 if kant == "buy" else -1)
    if afstand < prijs * .002:
        raise ValueError("Stop staat aan de verkeerde kant of te dichtbij")
    n = min(math.floor(v * g["per_trade"] / afstand), math.floor(float(a.get("buying_power", 0)) * g["marge_deel"] / prijs))
    if n < 1:
        raise ValueError("Het risico is te klein voor één aandeel")
    doel = prijs + 2 * (prijs - stop)
    r = koppeling.roep("alpaca", {"roep": [["place_stock_order", {"symbol": symbool, "side": kant, "qty": str(n), "type": "market", "time_in_force": "day", "order_class": "bracket", "stop_loss_stop_price": f"{stop:.2f}", "take_profit_limit_price": f"{doel:.2f}", "client_order_id": f"tvw-{symbool}-{int(time.time() // 60)}"}]]})
    db.log("order", f"Alpaca papier {symbool} {kant} {n}: {'verstuurd' if r['goed'] else r['tekst']}", "uitvoering")
    if not r["goed"]:
        raise ValueError("Alpaca: " + r["tekst"])
    return {"aantal": n, "risico": round(n * afstand, 2)}
