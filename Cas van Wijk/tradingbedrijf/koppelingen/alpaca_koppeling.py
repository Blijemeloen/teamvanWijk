"""Draait in de eigen omgeving van alpaca-mcp-server. Praat via MCP met het PAPER-account van Alpaca, los van MetaTrader."""
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

v = json.load(sys.stdin)
LEZEN = {"get_account_info", "get_all_positions", "get_orders", "get_clock", "get_asset", "get_stock_latest_quote", "get_portfolio_history"}
DOEN = {"place_stock_order", "cancel_order_by_id", "close_position"}


def ontleed(r):
    t = "".join(getattr(x, "text", "") for x in r.content)
    if r.isError:
        raise RuntimeError(t[:300])
    try:
        return json.loads(t)
    except ValueError:
        return t


async def main():
    server = os.path.join(os.path.dirname(sys.executable), "alpaca-mcp-server" + (".exe" if os.name == "nt" else ""))
    p = StdioServerParameters(command=server, env={**os.environ, "ALPACA_PAPER_TRADE": "True"})       # altijd papier
    with open(os.devnull, "w") as weg:
        async with stdio_client(p, errlog=weg) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                uit = {}
                for naam, arg in v.get("roep") or [["get_account_info", {}], ["get_clock", {}]]:
                    if naam not in LEZEN | DOEN:
                        raise PermissionError(naam + " is niet toegestaan")
                    uit[naam] = ontleed(await s.call_tool(naam, arg))
                return uit

try:
    u = asyncio.run(main())
    a = u.get("get_account_info")
    print("UITKOMST " + json.dumps({"goed": True, "tekst": f"Papieren account verbonden, waarde {a.get('equity')} {a.get('currency')}" if isinstance(a, dict) else "Gelukt", "uit": u}))
except BaseException as e:
    while isinstance(e, BaseExceptionGroup):
        e = e.exceptions[0]
    print("UITKOMST " + json.dumps({"goed": False, "tekst": f"{type(e).__name__}: {e}"[:400]}))
