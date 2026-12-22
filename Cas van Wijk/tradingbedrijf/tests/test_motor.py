"""Controle van de onderzoeksmotor: niets kijkt vooruit, en een los geschreven narekening geeft dezelfde trades."""
import numpy as np
import pandas as pd
import pytest

from bedrijf import data, ml, onderzoek, statistiek
from bedrijf.backtest import regime, voer_uit
from bedrijf.markten import MARKTEN
from bedrijf.strategieen import FAMILIES, Sein


def wandeling(n=60000, zaad=3):
    g = np.random.default_rng(zaad)
    t = np.arange(n) * 300 + 1672704000
    t = t[(t // 86400 + 4) % 7 % 6 != 0]
    n = len(t)
    c = 1900 * np.exp(np.cumsum(g.normal(0, .0004, n)))
    o = np.r_[1900, c[:-1]]
    return pd.DataFrame({"t": t, "o": o, "h": np.maximum(o, c) * (1 + g.random(n) * .0003), "l": np.minimum(o, c) * (1 - g.random(n) * .0003), "c": c,
                         "v": g.integers(50, 500, n).astype(float), "spread": .1})


@pytest.fixture(scope="module")
def markt():
    b = wandeling()
    data._geheugen["XAUUSD"] = b
    yield b
    data._geheugen.pop("XAUUSD")


@pytest.mark.parametrize("naam", list(FAMILIES))
def test_kijkt_niet_vooruit(naam, markt):
    """De seinen op balk i mogen niet veranderen als alles na balk i wordt weggehaald."""
    f, tf, _, _, r = FAMILIES[naam]
    d = data.omzetten(markt, tf)
    d = d.iloc[-3000:].reset_index(drop=True)
    for p in (r[0], r[-1]):
        heel = f(d, p)
        assert tf == "D1" or (heel.r != 0).any(), "geen enkel sein"
        for n in (len(d) - 1, len(d) - 77, len(d) // 2):
            half = f(d.iloc[:n].reset_index(drop=True), p)
            assert np.array_equal(heel.r[:n], half.r)
            m = half.r != 0
            assert np.allclose(np.asarray(heel.stop)[:n][m], np.asarray(half.stop)[m])


@pytest.mark.parametrize("filter_", list(onderzoek.FILTERS))
def test_filters_kijken_niet_vooruit(filter_, markt):
    d = data.historie("XAUUSD", "H1")
    heel = onderzoek._filter(d, filter_, "XAUUSD")
    n = 2500
    data._geheugen["XAUUSD"] = markt[markt.t < d.t.iat[n]].reset_index(drop=True)
    half = onderzoek._filter(data.historie("XAUUSD", "H1"), filter_, "XAUUSD")
    data._geheugen["XAUUSD"] = markt
    for a, b in zip(heel, half):
        assert np.array_equal(a[:n], b[:n])


def test_ml_traint_alleen_op_verleden(markt):
    d = data.historie("XAUUSD", "H1")
    k, v = ml.voorspel(d, 1500, 1000)
    e = d.copy()
    e.loc[e.index >= 2600, ["o", "h", "l", "c"]] *= 1.5
    k2, _ = ml.voorspel(e, 1500, 1000)
    assert np.allclose(k[1500:2500], k2[1500:2500])
    assert v["rondes"] and np.isnan(k[:1500]).all()


def narekening(markt, d, s, b, minuten):
    """Zelfde afspraken, balk voor balk uitgeschreven."""
    m, uit, vrij, rows = MARKTEN[markt], [], 0, b.to_dict("records")
    for i in range(len(d)):
        if not s.r[i] or not np.isfinite(s.stop[i]):
            continue
        klaar = d.t[i] + minuten * 60
        j = next((x for x in range(max(0, len(uit) and uit[-1][-1]), len(rows)) if rows[x]["t"] >= klaar), None)
        if j is None or rows[j]["t"] < vrij or rows[j]["t"] - klaar > 7200:
            continue
        k, stop = s.r[i], s.stop[i]
        sp = max(rows[j]["spread"], m.spread)
        p = rows[j]["o"] + (sp + m.slip if k == 1 else -m.slip)
        sl, tp, x = p - k * stop, p + k * stop * s.doel, j
        while True:
            q = rows[x]
            e = 0 if k == 1 else max(q["spread"], m.spread)
            if (k == 1 and q["l"] <= sl) or (k == -1 and q["h"] + e >= sl):
                eind = (min(sl, q["o"]) if k == 1 else max(sl, q["o"] + e)) - k * m.slip
                break
            if (k == 1 and q["h"] >= tp) or (k == -1 and q["l"] + e <= tp):
                eind = tp
                break
            if x + 1 >= len(rows) or q["t"] >= rows[j]["t"] + s.uren * 3600:
                eind = q["o"] + e - k * m.slip
                break
            x += 1
        nacht = rows[x]["t"] // 86400 - rows[j]["t"] // 86400
        swap = nacht / 365 * (m.swap_lang if k == 1 else m.swap_kort) * p
        uit.append((rows[j]["t"], rows[x]["t"], (k * (eind - p) - m.commissie - swap) / stop, j))
        vrij = rows[x]["t"] + 1
    return uit


@pytest.mark.parametrize("naam", ["donchian", "smc_sweep", "londen", "rsi_terug"])
def test_narekening(naam, markt):
    f, tf, _, _, r = FAMILIES[naam]
    b = markt.iloc[:14000].reset_index(drop=True)
    d = data.omzetten(b, tf)
    s = f(d, r[0])
    a, n = voer_uit("XAUUSD", tf, d, s, b), narekening("XAUUSD", d, s, b, {"H1": 60, "M15": 15}[tf])
    assert len(a) == len(n) > 3
    assert np.array_equal(a.t, [x[0] for x in n]) and np.array_equal(a.eind, [x[1] for x in n])
    assert np.allclose(a.R, [x[2] for x in n])


def test_gat_door_de_stop_en_beide_in_een_kaars():
    b = pd.DataFrame({"t": np.arange(8) * 300 + 1672876800, "o": [100, 100, 100, 90, 90, 90, 90, 90.], "h": [100.5] * 3 + [91] * 5, "l": [99.5] * 3 + [89] * 5, "c": [100] * 3 + [90.] * 5, "v": 1.0, "spread": 0.0})
    d = data.omzetten(b, "M5")
    s = Sein(np.r_[1, np.zeros(7, int)], np.full(8, 2.0), 1.0, 10)
    t = voer_uit("XAUUSD", "M5", d, s, b)
    assert t.soort[0] == "stop" and t.uitstap[0] == pytest.approx(90 - .05)      # opening na het gat, niet de stop
    b.loc[2, ["h", "l"]] = [110, 90]
    assert voer_uit("XAUUSD", "M5", d, s, b).soort[0] == "stop"


def test_hogere_kosten_zijn_nooit_beter(markt):
    f, tf, _, _, r = FAMILIES["donchian"]
    d = data.historie("XAUUSD", tf)
    x = [voer_uit("XAUUSD", tf, d, f(d, r[0]), markt, kosten=k).R.mean() for k in (0, 1, 3)]
    assert x[0] > x[1] > x[2]


def test_toeval_wordt_niet_goedgekeurd():
    """Van tien willekeurige reeksen met 200 pogingen erachter mag de beste niet slagen."""
    g = np.random.default_rng(1)
    r = [g.normal(0, 1, 300) for _ in range(200)]
    s = [x.mean() / x.std() for x in r]
    assert statistiek.deflated_sharpe(r[int(np.argmax(s))], s, 200) < .95
    assert statistiek.deflated_sharpe(g.normal(.35, 1, 300), s, 200) > .95


def test_cijfers_met_de_hand():
    t = pd.DataFrame({"t": [1672876800, 1672963200, 1673049600], "eind": [1672880000, 1672970000, 1673050000], "R": [2.0, -1.0, -1.0], "kosten": .1})
    c = statistiek.cijfers(t, 1672876800, 1672876800 + 30 * 86400)
    assert c["winrate"] == pytest.approx(100 / 3) and c["profit_factor"] == 1.0 and c["langste_verliesreeks"] == 2
    assert c["netto_pct"] == pytest.approx((1.005 * .9975 ** 2 - 1) * 100) and c["max_drawdown_pct"] == pytest.approx((1 - .9975 ** 2) * 100)


def test_servertijd_en_regime(markt):
    assert data.naar_utc([data.server_nu(1768478400)])[0] == 1768478400     # winter
    assert data.naar_utc([data.server_nu(1784116800)])[0] == 1784116800     # zomer
    d1 = data.historie("XAUUSD", "D1")
    t = d1.t.iat[100] + 3600
    assert regime(d1, [t])[0] == regime(d1.iloc[:100].reset_index(drop=True), [t])[0]
