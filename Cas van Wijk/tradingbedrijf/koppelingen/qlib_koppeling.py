"""Draait in de eigen omgeving van Qlib: traint LightGBM op 2023-2024 en meet op 2025. De eindtest van 2026 blijft dicht."""
import contextlib
import io
import json
import sys

import numpy as np
import pandas as pd

v = json.load(sys.stdin)
with contextlib.redirect_stdout(io.StringIO()):
    import qlib
    from qlib.contrib.eva.alpha import calc_ic
    from qlib.contrib.model.gbdt import LGBModel
    from qlib.data.dataset import DatasetH
    from qlib.data.dataset.handler import DataHandlerLP

    z = np.load(v["bestand"])
    ix = pd.MultiIndex.from_arrays([pd.to_datetime(z["t"], unit="s"), ["XAUUSD"] * len(z["t"])], names=["datetime", "instrument"])
    d = pd.concat({"feature": pd.DataFrame(z["X"], ix, v["namen"]), "label": pd.DataFrame(z["y"], ix, ["LABEL0"])}, axis=1).dropna()
    g = pd.Timestamp(v["grens"], unit="s")
    tijd = d.index.get_level_values(0)
    knip = tijd[tijd < g][: -v["vooruit"] * 2]                      # laat ruimte, zodat geen label over de grens kijkt
    val = knip[int(len(knip) * .85)]
    ds = DatasetH(DataHandlerLP.from_df(d), {"train": (tijd[0], knip[int(len(knip) * .85) - v["vooruit"] * 2]), "valid": (val, knip[-1]), "test": (g, tijd[-1])})
    m = LGBModel(loss="mse", num_leaves=15, learning_rate=.03, min_data_in_leaf=300, num_threads=2, early_stopping_rounds=30, num_boost_round=300)
    from qlib.workflow import R
    qlib.init(skip_if_reg=True, exp_manager={"class": "MLflowExpManager", "module_path": "qlib.workflow.expm", "kwargs": {"uri": "sqlite:///qlib.db", "default_exp_name": "tvw"}})
    with R.start(experiment_name="tvw"):
        m.fit(ds)
    p = m.predict(ds, segment="test")
y = d["label"]["LABEL0"].reindex(p.index)
ic = float(np.corrcoef(p.rank(), y.rank())[0, 1])
goed = float(((p > p.median()) == (y > y.median())).mean() * 100)
print("UITKOMST " + json.dumps({"goed": len(p) > 100, "tekst": f"LightGBM via Qlib {qlib.__version__}: getraind op 2023-2024, gemeten op {len(p)} uren in 2025. Rangcorrelatie {ic:+.3f} (0 = toeval), goede kant {goed:.1f}%", "ic": ic, "goede_kant": goed}))
