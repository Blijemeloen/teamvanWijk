"""Koppeling met MetaTrader 5 (alleen Windows). Gebruikt de terminal waarin je zelf al bent ingelogd: dit programma vraagt nooit om een wachtwoord."""
import re
import threading
import time

import numpy as np
import pandas as pd

from . import data, instellingen as inst
from .markten import MARKTEN

MAGIC = 26122201          # anders dan de EA van het kantoor
OPMERKING = "TvW-bedrijf"
_slot = threading.RLock()
TF = {"M1": 1, "M5": 5, "M15": 15, "M30": 30, "H1": 16385, "H4": 16388, "D1": 16408, "W1": 32769}


class NietVerbonden(Exception):
    pass


def kies_symbool(markt, namen, eigen=""):
    """Zoekt de naam bij deze broker: precies, of met een achtervoegsel zoals .p of +."""
    vast = dict(x.split("=", 1) for x in eigen.replace(" ", "").split(",") if "=" in x)
    if markt in vast:
        return vast[markt] if vast[markt] in namen else None
    for n in MARKTEN[markt].namen:
        if n in namen:
            return n
        k = sorted((x for x in namen if re.fullmatch(re.escape(n) + r"([.+_#-]?[A-Za-z0-9]{0,4}|\+)", x, re.I)), key=lambda x: (len(x), x))
        if k:
            return k[0]
    return None


class MT5:
    def __init__(self, module=None):
        self.m, self.reden = module, ""
        self.namen, self.gezien, self.verschil = {}, {}, None
        self._verbonden_op = 0

    def verbind(self):
        with _slot:
            if self.m is None:
                try:
                    import MetaTrader5
                    self.m = MetaTrader5
                except ImportError:
                    self.reden = "De MetaTrader5-module is niet geïnstalleerd (werkt alleen op Windows)"
                    return False
            pad = inst.sleutel("MT5_PAD")
            if not (self.m.initialize(pad, timeout=15000) if pad else self.m.initialize(timeout=15000)):
                self.reden = f"MetaTrader 5 reageert niet {self.m.last_error()}"
                return False
            t = self.m.terminal_info()
            if t is None or not t.connected:
                self.reden = "MetaTrader 5 is open, maar niet verbonden met de broker"
                return False
            if self.m.account_info() is None:
                self.reden = "Er is geen rekening ingelogd in MetaTrader 5"
                return False
            alle = [s.name for s in (self.m.symbols_get() or ())]
            self.namen = {k: kies_symbool(k, alle, inst.sleutel("MT5_SYMBOLEN")) for k in MARKTEN}
            for s in self.namen.values():
                if s:
                    self.m.symbol_select(s, True)
            self.reden, self._verbonden_op = "", time.time()
            return True

    def leeft(self):
        """Echte controle: terminal verbonden en rekening leesbaar."""
        with _slot:
            if self.m is None or not self._verbonden_op:
                return False
            try:
                t = self.m.terminal_info()
                if t is not None and t.connected and self.m.account_info() is not None:
                    return True
            except Exception as e:
                self.reden = str(e)
            self._verbonden_op, self.verschil = 0, None
            self.reden = self.reden or "Verbinding met MetaTrader 5 is weggevallen"
            return False

    def _eis(self):
        if not self.leeft():
            raise NietVerbonden(self.reden or "NIET VERBONDEN")

    def rekening(self):
        with _slot:
            self._eis()
            a, t = self.m.account_info(), self.m.terminal_info()
            return {"login": str(a.login), "server": a.server, "broker": a.company, "valuta": a.currency, "balans": a.balance, "vermogen": a.equity, "vrije_marge": a.margin_free,
                    "marge": a.margin, "hefboom": a.leverage, "winst_open": a.profit, "soort": {0: "demo", 1: "wedstrijd", 2: "echt"}.get(a.trade_mode, "onbekend"),
                    "demo": a.trade_mode == 0, "handel_toegestaan": bool(a.trade_allowed and a.trade_expert and t.trade_allowed)}

    def symbool(self, markt):
        s = self.namen.get(markt)
        if not s:
            raise NietVerbonden(f"{markt} bestaat niet bij deze broker")
        return s

    def koers(self, markt):
        """Bied, laat, spread en leeftijd. De leeftijd telt vanaf de laatste echte verandering die dit programma zelf zag."""
        with _slot:
            self._eis()
            s = self.symbool(markt)
            k = self.m.symbol_info_tick(s)
            if k is None or not k.bid or not k.ask:
                return None
            ms, nu = int(k.time_msc), time.time()
            oud = self.gezien.get(markt)
            if oud is None:
                self.gezien[markt] = (ms, None)
            elif ms != oud[0]:
                self.gezien[markt] = (ms, nu)
                self.verschil = round((ms / 1000 - data.server_nu(nu)) / 1800) * 1800
            sinds = self.gezien[markt][1]
            leeftijd = max(nu - sinds, abs(ms / 1000 - data.server_nu(nu) - (self.verschil or 0))) if sinds else 1e9
            return {"symbool": s, "bied": k.bid, "laat": k.ask, "spread": k.ask - k.bid, "t": ms / 1000, "leeftijd": leeftijd}

    def contract(self, markt):
        with _slot:
            self._eis()
            s = self.symbool(markt)
            i = self.m.symbol_info(s)
            if i is None:
                raise NietVerbonden("Geen contractgegevens voor " + s)
            return {"symbool": s, "omschrijving": i.description, "punt": i.point, "cijfers": i.digits, "contract": i.trade_contract_size, "tick": i.trade_tick_size,
                    "tickwaarde": i.trade_tick_value_loss or i.trade_tick_value, "tickwaarde_winst": i.trade_tick_value_profit or i.trade_tick_value,
                    "lot_min": i.volume_min, "lot_max": i.volume_max, "lot_stap": i.volume_step, "min_afstand": i.trade_stops_level * i.point, "vulling": i.filling_mode,
                    "volledig": i.trade_mode == 4, "swap_lang": i.swap_long, "swap_kort": i.swap_short, "winstvaluta": i.currency_profit}

    def verlies_per_lot(self, markt, richting, instap, stop):
        """Hoogste van twee berekeningen: die van MT5 zelf en die met de tickwaarde."""
        with _slot:
            c = self.contract(markt)
            zelf = abs(instap - stop) / c["tick"] * c["tickwaarde"]
            p = self.m.order_calc_profit(0 if richting > 0 else 1, c["symbool"], 1.0, instap, stop)
            return max(zelf, -p if p is not None else 0)

    def marge_per_lot(self, markt, richting, prijs):
        with _slot:
            p = self.m.order_calc_margin(0 if richting > 0 else 1, self.symbool(markt), 1.0, prijs)
            if not p:
                raise NietVerbonden("Marge is niet te berekenen")
            return p

    def kaarsen(self, markt, tf, n=1000):
        """Alleen gesloten kaarsen."""
        with _slot:
            self._eis()
            r = self.m.copy_rates_from_pos(self.symbool(markt), TF[tf], 1, n)
            punt = self.contract(markt)["punt"]
        if r is None or not len(r):
            return None
        r = np.asarray(r)
        return pd.DataFrame({"t": r["time"].astype("int64"), "o": r["open"], "h": r["high"], "l": r["low"], "c": r["close"], "v": r["tick_volume"].astype(float), "spread": r["spread"] * punt})

    def posities(self):
        with _slot:
            self._eis()
            r = self.m.positions_get()
            if r is None:
                raise NietVerbonden("Open posities zijn niet te lezen")
            terug = {v: k for k, v in self.namen.items() if v}
            uit = []
            for p in r:
                kant, risico = (1 if p.type == 0 else -1), None
                if p.sl:
                    i = self.m.symbol_info(p.symbol)
                    w = self.m.order_calc_profit(p.type, p.symbol, p.volume, p.price_open, p.sl)
                    risico = max(0.0, -w) if w is not None else (max(0.0, (p.price_open - p.sl) * kant) / i.trade_tick_size * i.trade_tick_value * p.volume if i else None)
                uit.append({"ticket": str(p.ticket), "markt": terug.get(p.symbol, p.symbol), "symbool": p.symbol, "richting": kant, "lots": p.volume, "instap": p.price_open, "stop": p.sl or None,
                            "doel": p.tp or None, "koers": p.price_current, "winst": p.profit + p.swap, "t": p.time, "eigen": p.magic == MAGIC, "risico": risico, "opmerking": p.comment})
            return uit

    def historie(self, dagen=90):
        with _slot:
            self._eis()
            nu = data.server_nu() + 86400
            r = self.m.history_deals_get(nu - dagen * 86400, nu)
            if r is None:
                raise NietVerbonden("Orderhistorie is niet te lezen")
            return [{"ticket": str(d.ticket), "positie": str(d.position_id), "symbool": d.symbol, "t": d.time, "soort": {0: "in", 1: "uit", 2: "om", 3: "uit"}.get(d.entry, "?"), "lots": d.volume,
                     "prijs": d.price, "winst": d.profit + d.swap + d.commission + getattr(d, "fee", 0), "eigen": d.magic == MAGIC, "opmerking": d.comment} for d in r if d.type in (0, 1)]

    def _alleen_demo(self, login):
        a = self.m.account_info()
        if a is None or a.trade_mode != 0:
            raise PermissionError("GEBLOKKEERD: dit is geen demorekening")
        if str(a.login) != str(login):
            raise PermissionError("GEBLOKKEERD: er is een andere rekening ingelogd dan je hebt vrijgegeven")

    def _stuur(self, verzoek, login):
        """De enige plek waar een order naar MT5 gaat. Het rekeningtype wordt hier elke keer opnieuw gelezen."""
        modus = self.contract_vulling(verzoek["symbol"])
        verzoek = {**verzoek, "type_filling": modus, "magic": MAGIC, "comment": OPMERKING, "type_time": 0, "deviation": 20}
        proef = self.m.order_check(verzoek)
        if proef is None or proef.retcode != 0:
            raise RuntimeError("MT5 keurt de order af: " + (f"{proef.retcode} {proef.comment}" if proef else str(self.m.last_error())))
        self._alleen_demo(login)
        return self.m.order_send(verzoek)

    def contract_vulling(self, s):
        v = self.m.symbol_info(s).filling_mode
        return 0 if v & 1 else 1 if v & 2 else 2

    def open(self, markt, richting, lots, stop, doel, login):
        with _slot:
            self._eis()
            self._alleen_demo(login)
            s = self.symbool(markt)
            c, k = self.contract(markt), self.m.symbol_info_tick(s)
            r = self._stuur({"action": 1, "symbol": s, "volume": float(lots), "type": 0 if richting > 0 else 1, "price": k.ask if richting > 0 else k.bid,
                             "sl": round(stop, c["cijfers"]), "tp": round(doel, c["cijfers"])}, login)
            if r is None:
                return {"status": "onbekend", "tekst": str(self.m.last_error())}
            if r.retcode in (10008, 10009, 10010):
                return {"status": "open", "ticket": str(r.order), "prijs": r.price, "lots": r.volume or lots, "tekst": r.comment}
            return {"status": "onbekend" if r.retcode in (10012, 10031) else "geweigerd", "tekst": f"{r.retcode} {r.comment}"}

    def sluit(self, ticket, login):
        with _slot:
            self._eis()
            self._alleen_demo(login)
            p = next((x for x in self.m.positions_get(ticket=int(ticket)) or ()), None)
            if p is None:
                return {"status": "weg"}
            if p.magic != MAGIC:
                raise PermissionError("Deze positie is niet van dit programma")
            k = self.m.symbol_info_tick(p.symbol)
            r = self._stuur({"action": 1, "symbol": p.symbol, "volume": p.volume, "type": 1 if p.type == 0 else 0, "position": p.ticket, "price": k.bid if p.type == 0 else k.ask}, login)
            return {"status": "gesloten" if r is not None and r.retcode in (10009, 10010) else "fout", "tekst": "" if r is None else f"{r.retcode} {r.comment}"}
