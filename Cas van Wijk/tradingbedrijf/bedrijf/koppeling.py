"""Verbindt de GitHub-projecten. Elk project draait in een eigen omgeving en praat via JSON met dit programma, zodat versies en licenties gescheiden blijven."""
import json
import os
import shutil
import subprocess
import sys
import time

from . import data, db, instellingen as inst, taalmodel

NT = os.name == "nt"
STIL = {"creationflags": 0x08000000 | 0x4000} if NT else {}          # geen venster, lage prioriteit
PROJECTEN = {
    "openbb": {"naam": "OpenBB", "repo": "OpenBB-finance/OpenBB", "licentie": "Apache-2.0", "pip": ["openbb==5.0.0"], "doel": "Tweede bron voor rentes, macrocijfers en nieuws"},
    "gs_quant": {"naam": "gs-quant", "repo": "goldmansachs/gs-quant", "licentie": "Apache-2.0", "pip": ["gs-quant==2.5.1"], "doel": "Tweede berekening van volatiliteit, drawdown en RSI. Marktdata van Goldman Sachs vraagt een klantaccount"},
    "backtesting": {"naam": "backtesting.py", "repo": "kernc/backtesting.py", "licentie": "AGPL-3.0", "pip": ["backtesting==0.6.6"], "doel": "Onafhankelijke narekening van een strategie"},
    "freqtrade": {"naam": "Freqtrade", "repo": "freqtrade/freqtrade", "licentie": "GPL-3.0", "pip": ["freqtrade==2026.11"], "doel": "Onafhankelijke cijfers voor crypto-onderzoek. Handelt niet"},
    "qlib": {"naam": "Qlib", "repo": "microsoft/qlib", "licentie": "MIT", "pip": ["pyqlib==0.9.7"], "doel": "Tweede machine-learningonderzoek (LightGBM)"},
    "alpaca": {"naam": "Alpaca MCP Server", "repo": "alpacahq/alpaca-mcp-server", "licentie": "MIT", "pip": ["alpaca-mcp-server==2.4.1"], "doel": "Papieren account voor Amerikaanse aandelen, los van MetaTrader"},
    "tradingagents": {"naam": "TradingAgents", "repo": "TauricResearch/TradingAgents", "licentie": "Apache-2.0", "npm": ["@tauric/tradingagents@1.0.3"], "doel": "Losse onderzoeksvraag aan hun team van AI-analisten, via je eigen Ollama"},
    "agent_skills": {"naam": "agent_skills (socratic-tutor)", "repo": "janestreet/agent_skills", "licentie": "MIT", "ingebouwd": True, "doel": "De regels voor toetsen en niveaus in Opleidingen"},
}


def _python(p):
    return inst.OMGEVINGEN / p / ("Scripts/python.exe" if NT else "bin/python")


def _node(p):
    return inst.OMGEVINGEN / p / "node_modules/@tauric/tradingagents"


def aanwezig(p):
    x = PROJECTEN[p]
    return True if x.get("ingebouwd") else _node(p).exists() if "npm" in x else _python(p).exists()


def overzicht():
    uit = []
    for k, x in PROJECTEN.items():
        t = db.lees("koppeling:" + k) or {}
        s = "WERKT" if t.get("goed") else "NIET GEÏNSTALLEERD" if not aanwezig(k) else "FOUT" if t else "NIET GETEST"
        uit.append({"id": k, **{a: x[a] for a in ("naam", "repo", "licentie", "doel")}, "versie": (x.get("pip") or x.get("npm") or ["ingebouwd"])[0], "aanwezig": aanwezig(k), "stand": s, "bezig": bool(db.lees("bezig:" + k)), "laatst": t})
    return uit


def installeer(p, zeg=print):
    """Alleen de vaste versies hierboven, van PyPI of npm, in een eigen map. Geen systeemrechten nodig."""
    x, m = PROJECTEN[p], inst.OMGEVINGEN / p
    if x.get("ingebouwd"):
        return True
    db.zet("bezig:" + p, True)
    try:
        m.mkdir(parents=True, exist_ok=True)
        if "npm" in x:
            npm = shutil.which("npm")
            if not npm:
                raise RuntimeError("Node.js 22 of nieuwer ontbreekt (nodejs.org)")
            stappen = [[npm, "install", "--prefix", str(m), "--ignore-scripts", "--no-audit", "--no-fund", *x["npm"]]]
        else:
            if p == "qlib" and sys.version_info[:2] != (3, 12):
                raise RuntimeError("Qlib 0.9.7 werkt alleen met Python 3.12. De rest van het kantoor merkt hier niets van")
            stappen = [[sys.executable, "-m", "venv", str(m)], [str(_python(p)), "-m", "pip", "install", "--disable-pip-version-check", "--only-binary", ":all:" if p != "freqtrade" else "numpy,pandas,ta-lib", *(["--no-binary", "gym"] if p == "qlib" else []), *x["pip"]]]
        for s in stappen:
            zeg("> " + " ".join(s[-3:]))
            r = subprocess.run(s, capture_output=True, text=True, errors="replace", timeout=3600, stdin=subprocess.DEVNULL, **STIL)
            if r.returncode:
                raise RuntimeError((r.stderr or r.stdout)[-600:])
        db.log("koppeling", f"{x['naam']} geïnstalleerd", "gebruiker")
        return True
    except Exception as e:
        db.zet("koppeling:" + p, {"goed": False, "t": time.time(), "tekst": f"Installeren mislukt: {e}"[:900]})
        return False
    finally:
        db.zet("bezig:" + p, False)


def _omgeving(p):
    """Alleen wat dit project nodig heeft. Sleutels van het ene project gaan nooit naar het andere."""
    weg = {k for k, (_, geheim) in inst.SLEUTELS.items() if geheim}
    o = {k: v for k, v in os.environ.items() if k not in weg}
    o.update(PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", MLFLOW_DISABLE_AGENT_HINT="1")
    if p == "alpaca":
        o.update(ALPACA_API_KEY=inst.sleutel("ALPACA_API_KEY"), ALPACA_SECRET_KEY=inst.sleutel("ALPACA_SECRET_KEY"), ALPACA_PAPER_TRADE="True")
    if p == "openbb" and inst.sleutel("FRED_API_KEY"):
        o["FRED_API_KEY"] = inst.sleutel("FRED_API_KEY")
    return o


def roep(p, vraag, tijd=240):
    """Stuurt een vraag naar het project en geeft het antwoord als dict."""
    if not aanwezig(p):
        return {"goed": False, "tekst": "NIET GEÏNSTALLEERD"}
    map_ = inst.THUIS / "werk" / p
    map_.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run([str(_python(p)), "-P", "-W", "ignore", str(inst.BASIS / "koppelingen" / f"{p}_koppeling.py")], input=json.dumps(vraag), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=tijd, cwd=map_, env=_omgeving(p), **STIL)
        for regel in reversed(r.stdout.splitlines()):
            if regel.startswith("UITKOMST "):
                return json.loads(regel[9:])
        return {"goed": False, "tekst": (r.stderr or r.stdout or "Geen antwoord").strip()[-500:]}
    except subprocess.TimeoutExpired:
        return {"goed": False, "tekst": f"Geen antwoord binnen {tijd} seconden"}


def vraag_tradingagents(tekst, tijd=600):
    s = taalmodel.stand()
    if not aanwezig("tradingagents"):
        return {"goed": False, "tekst": "NIET GEÏNSTALLEERD"}
    if not s["model"]:
        return {"goed": False, "tekst": "Ollama is nodig: " + s["reden"]}
    thuis = inst.THUIS / "werk" / "tradingagents"
    (thuis / ".tradingagents").mkdir(parents=True, exist_ok=True)
    # Ollama kent geen sleutel; het programma van Tauric wil er wel een zien
    o = _omgeving("tradingagents") | {"HOME": str(thuis), "USERPROFILE": str(thuis), "TRADINGAGENTS_HOME": str(thuis / ".tradingagents"), "TRADINGAGENTS_MODEL_API_KEY": "ollama", "NO_PROXY": "127.0.0.1,localhost"}
    (thuis / ".tradingagents" / "config.json").write_text(json.dumps({"model": "openai-compatible/" + s["model"], "providers": {"openai-compatible": {"baseURL": taalmodel._adres() + "/v1"}}}), encoding="utf-8")
    bin_ = json.loads((_node("tradingagents") / "package.json").read_text(encoding="utf-8"))["bin"]
    script = _node("tradingagents") / (bin_ if isinstance(bin_, str) else bin_["tradingagents"])
    try:
        r = subprocess.run([shutil.which("node") or "node", str(script), "-p", tekst[:1500]], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=tijd, cwd=thuis, env=o, stdin=subprocess.DEVNULL, **STIL)
        return {"goed": r.returncode == 0 and bool(r.stdout.strip()), "tekst": (r.stdout.strip() or r.stderr.strip())[-3000:]}
    except subprocess.TimeoutExpired:
        return {"goed": False, "tekst": f"Geen antwoord binnen {tijd} seconden"}


def _reeks(markt="XAUUSD", tf="D1", n=400):
    d = data.historie(markt, tf, n)
    if d is None:
        raise RuntimeError(f"GEEN DATA voor {markt}")
    return d


def proef(p):
    """Echte proef per project: het moet iets uitrekenen of ophalen dat te controleren is."""
    db.zet("bezig:" + p, True)
    try:
        if p == "agent_skills":
            n = db.rij("SELECT COUNT(*) n FROM toetsen")["n"]
            r = {"goed": n > 0, "tekst": f"{n} toetsvragen gesteld volgens de regels van socratic-tutor" if n else "Nog geen toets afgenomen"}
        elif p == "tradingagents":
            r = vraag_tradingagents("In one short sentence: what is a stop-loss order?")
        elif p == "gs_quant":
            r = proef_gs()
        elif p == "backtesting":
            r = proef_backtesting()
        elif p == "freqtrade":
            r = proef_freqtrade()
        elif p == "qlib":
            r = proef_qlib()
        elif p == "alpaca" and not (inst.sleutel("ALPACA_API_KEY") and inst.sleutel("ALPACA_SECRET_KEY")):
            r = {"goed": False, "tekst": "Sleutels van je Alpaca PAPER-account ontbreken (Systeeminstellingen)"} if aanwezig(p) else {"goed": False, "tekst": "NIET GEÏNSTALLEERD"}
        else:
            r = roep(p, {"taak": "proef"})
    except Exception as e:
        r = {"goed": False, "tekst": f"{type(e).__name__}: {e}"[:500]}
    finally:
        db.zet("bezig:" + p, False)
    db.zet("koppeling:" + p, {**r, "t": time.time()})
    db.log("koppeling", f"{PROJECTEN[p]['naam']}: {'werkt' if r['goed'] else 'werkt niet'}. {r['tekst'][:200]}")
    return r


def proef_gs():
    import numpy as np

    from . import indicatoren as I, statistiek
    d = _reeks()
    r = roep("gs_quant", {"t": d.t.tolist(), "c": d.c.tolist()})
    if not r["goed"]:
        return r
    c = d.c.to_numpy()
    eigen = {"volatiliteit": float(np.std(np.diff(np.log(c))[-60:], ddof=1) * np.sqrt(252) * 100), "drawdown": statistiek.drawdown(np.diff(c) / c[:-1]) * 100, "rsi": float(I.rsi(c)[-1])}
    g = r["cijfers"]
    gelijk = abs(eigen["volatiliteit"] - g["volatiliteit"]) < 1.5 and abs(eigen["drawdown"] - g["drawdown"]) < .1 and abs(eigen["rsi"] - g["rsi"]) < 3
    return {"goed": gelijk, "tekst": "Goud, dagkaarsen. gs-quant / eigen berekening: " + ", ".join(f"{k} {g[k]:.1f} / {eigen[k]:.1f}" for k in eigen), "cijfers": g, "eigen": eigen}


def _strategie(markt="XAUUSD", familie="donchian"):
    from . import onderzoek
    from .strategieen import FAMILIES
    d = data.historie(markt, FAMILIES[familie][1])
    return d, onderzoek.seinen(familie, markt, d)[0][-1], FAMILIES[familie][1]


def proef_backtesting(van="2025-01-01", tot="2025-07-01"):
    from .backtest import voer_uit
    from .onderzoek import _s
    from .markten import MINUTEN
    b = data.basis("XAUUSD")
    if b is None:
        raise RuntimeError("GEEN DATA voor XAUUSD")
    d, (_, s), tf = _strategie()
    b = b[(b.t >= _s(van)) & (b.t < _s(tot))].reset_index(drop=True)
    eigen = voer_uit("XAUUSD", tf, d, s, b, kosten=0, van=_s(van), tot=_s(tot))
    m = (s.r != 0) & (d.t >= _s(van)).to_numpy() & (d.t < _s(tot)).to_numpy()
    r = roep("backtesting", {**{k: b[k].tolist() for k in ("t", "o", "h", "l", "c")}, "seinen": [[int(t) + MINUTEN[tf] * 60, int(k), float(x)] for t, k, x in zip(d.t[m], s.r[m], s.stop[m])], "doel": s.doel, "uren": s.uren})
    if not r["goed"]:
        return r
    e, n = float(eigen.R.mean()), len(eigen)
    return {"goed": abs(r["trades"] - n) <= max(2, .05 * n) and abs(r["gemiddeld_R"] - e) < .1, "tekst": f"Uitbraakstrategie op goud, eerste helft 2025, zonder kosten. backtesting.py: {r['trades']} trades, {r['gemiddeld_R']:+.3f}R. Eigen motor: {n} trades, {e:+.3f}R"}


def proef_freqtrade():
    from . import statistiek
    from .backtest import voer_uit
    from .onderzoek import TEST, VALIDATIE
    d, (_, s), tf = _strategie("BTCUSD")
    t = voer_uit("BTCUSD", tf, d, s, data.basis("BTCUSD"), van=VALIDATIE, tot=TEST)
    r = roep("freqtrade", {"eind": t.eind.tolist(), "winst": (t.R * 25).tolist()})
    if not r["goed"]:
        return r
    c = statistiek.cijfers(t, VALIDATIE, TEST)
    return {"goed": abs(r["verwachting"] / 25 - c["expectancy_R"]) < 1e-6, "tekst": f"Bitcoin 2025, {len(t)} trades. Verwachting freqtrade / eigen: {r['verwachting'] / 25:+.3f}R / {c['expectancy_R']:+.3f}R; drawdown bij vaste inzet {r['drawdown']:.1f}%, eigen met meegroeiende inzet {c['max_drawdown_pct']:.1f}%"}


def proef_qlib():
    from . import ml
    from .onderzoek import TEST, TRAIN, VALIDATIE
    d = data.historie("XAUUSD", "H1")
    if d is None:
        raise RuntimeError("GEEN DATA voor XAUUSD")
    namen, X = ml.kenmerken(d)
    m = (d.t >= TRAIN).to_numpy() & (d.t < TEST).to_numpy()
    c = d.c.to_numpy()
    y = [None] * len(c)
    y[:-ml.VOORUIT] = (c[ml.VOORUIT:] / c[:-ml.VOORUIT] - 1).tolist()
    pad = inst.THUIS / "werk" / "qlib"
    pad.mkdir(parents=True, exist_ok=True)
    import numpy as np
    np.savez(pad / "invoer.npz", t=d.t.to_numpy()[m][300:], X=X[m][300:], y=np.array(y, float)[m][300:])
    return roep("qlib", {"bestand": str(pad / "invoer.npz"), "namen": namen, "grens": VALIDATIE, "vooruit": ml.VOORUIT}, 400)
