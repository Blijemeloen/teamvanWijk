"""NAGEMAAKTE MetaTrader 5, uitsluitend voor technische tests. Wordt nooit door het programma zelf gebruikt."""
import time
from types import SimpleNamespace as N

import numpy as np

from bedrijf import data

SPEC = {"XAUUSD.p": (100, .01, 1.0, 2), "EURUSD.p": (100000, .00001, 1.0, 5), "BTCUSD": (1, .01, .01, 2), "NAS100.r": (1, .01, .01, 2)}


class NepMT5:
    def __init__(self, soort=0, login=555, koersen=None):
        self.a = N(login=login, server="Test-Demo", company="TEST (nagemaakt)", currency="USD", balance=10000.0, equity=10000.0, margin_free=10000.0, margin=0.0, leverage=100, profit=0.0, trade_mode=soort, trade_allowed=True, trade_expert=True)
        self.t = N(connected=True, trade_allowed=True)
        self.prijs = {s: [2000.0 if "XAU" in s else 1.1 if "EUR" in s else 50000.0 if "BTC" in s else 20000.0, None] for s in SPEC}
        self.spread = {"XAUUSD.p": .1, "EURUSD.p": .00005, "BTCUSD": 12, "NAS100.r": 1.0}
        self.pos, self.deals, self.verzoeken, self.nr, self.aan, self.weiger, self.tikt = [], [], [], 100, True, 0, True
        self.koersen = koersen or {}          # symbool -> DataFrame met M5 in servertijd
        self.bij_sturen = None

    def initialize(self, *a, **k):
        return self.aan

    def last_error(self):
        return (-1, "test")

    def terminal_info(self):
        return self.t if self.aan else None

    def account_info(self):
        return self.a if self.aan else None

    def symbols_get(self):
        return [N(name=s) for s in (*SPEC, "XAUEUR.p", "EURUSDm_oud_lang")]

    def symbol_select(self, *a):
        return True

    def symbol_info(self, s):
        if s not in SPEC:
            return None
        c, tick, w, d = SPEC[s]
        return N(description="test", point=tick, digits=d, trade_contract_size=c, trade_tick_size=tick, trade_tick_value=w, trade_tick_value_loss=w, trade_tick_value_profit=w, volume_min=.01, volume_max=50.0, volume_step=.01,
                 trade_stops_level=0, filling_mode=2, trade_mode=4, swap_long=0.0, swap_short=0.0, currency_profit="USD")

    def _nu(self):
        return data.server_nu()

    def bied(self, s):
        k = self.koersen.get(s)
        if k is not None:
            i = np.searchsorted(k.t.to_numpy(), self._nu(), side="right") - 1
            f = (self._nu() - k.t.iat[i]) / 300
            return float(k.o.iat[i] + (k.c.iat[i] - k.o.iat[i]) * min(1, f))
        return self.prijs[s][0]

    def symbol_info_tick(self, s):
        if s not in SPEC:
            return None
        b = self.bied(s)
        ms = int((time.time() - time.time() % 1 + (data.server_nu() - int(time.time()))) * 1000) + int(time.time() * 1000) % 1000 if self.tikt else 1000
        return N(bid=b, ask=b + self.spread[s], time_msc=ms)

    def copy_rates_from_pos(self, s, tf, begin, n):
        naam = {1: "M5", 5: "M5", 15: "M15", 30: "M30", 16385: "H1", 16388: "H4", 16408: "D1", 32769: "W1"}[tf]
        k = self.koersen.get(s)
        if k is None:
            t = np.arange(n) * 60 + self._nu() // 60 * 60 - 60 * n
            p = np.full(n, self.prijs[s][0])
            sp = np.full(n, round(self.spread[s] / SPEC[s][1]))
        else:
            k = data.omzetten(k[k.t < self._nu() - self._nu() % 300], naam).iloc[-n:]
            u = np.zeros(len(k), dtype=[("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"), ("close", "f8"), ("tick_volume", "i8"), ("spread", "i4")])
            for a, b in (("time", "t"), ("open", "o"), ("high", "h"), ("low", "l"), ("close", "c"), ("tick_volume", "v")):
                u[a] = k[b]
            u["spread"] = round(self.spread[s] / SPEC[s][1])
            return u
        u = np.zeros(n, dtype=[("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"), ("close", "f8"), ("tick_volume", "i8"), ("spread", "i4")])
        u["time"], u["tick_volume"], u["spread"] = t, 10, sp
        for x in ("open", "high", "low", "close"):
            u[x] = p
        return u

    def order_calc_profit(self, soort, s, lots, a, b):
        c, tick, w, _ = SPEC[s]
        return (b - a) * (1 if soort == 0 else -1) / tick * w * lots

    def order_calc_margin(self, soort, s, lots, p):
        return SPEC[s][0] * p * lots / 100

    def positions_get(self, ticket=None):
        for p in self.pos:
            p.price_current = self.bied(p.symbol) + (self.spread[p.symbol] if p.type else 0)
        return [p for p in self.pos if ticket is None or p.ticket == ticket]

    def history_deals_get(self, a, b):
        return list(self.deals)

    def order_check(self, v):
        return N(retcode=0, comment="Done")

    def _deal(self, p, entry, prijs, winst, opm=""):
        self.nr += 1
        self.deals.append(N(ticket=self.nr, position_id=p.ticket, symbol=p.symbol, time=self._nu(), entry=entry, volume=p.volume, price=prijs, profit=winst, swap=0.0, commission=0.0, fee=0.0, magic=p.magic, comment=opm, type=0))

    def order_send(self, v):
        self.verzoeken.append(v)
        if self.bij_sturen:
            return self.bij_sturen(v)
        if self.weiger:
            return N(retcode=self.weiger, comment="geweigerd", order=0, price=0, volume=0)
        if "position" in v:
            p = self.positions_get(v["position"])[0]
            self.dicht(p, v["price"])
        else:
            self.nr += 1
            p = N(ticket=self.nr, symbol=v["symbol"], type=v["type"], volume=v["volume"], price_open=v["price"], sl=v["sl"], tp=v["tp"], price_current=v["price"], profit=0.0, swap=0.0, time=self._nu(), magic=v["magic"], comment=v["comment"])
            self.pos.append(p)
            self._deal(p, 0, v["price"], 0.0)
        return N(retcode=10009, comment="Done", order=p.ticket, price=v["price"], volume=v["volume"])

    def dicht(self, p, prijs, opm="sl"):
        w = self.order_calc_profit(p.type, p.symbol, p.volume, p.price_open, prijs)
        self.pos.remove(p)
        self.a.balance += w
        self.a.equity = self.a.balance
        self._deal(p, 1, prijs, w, opm)
