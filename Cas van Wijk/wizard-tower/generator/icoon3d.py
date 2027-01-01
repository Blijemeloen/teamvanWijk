"""Maakt van een blokjesmodel een plaatje van 32x32, voor in de winkelmenu's."""
import math

import numpy as np

from doek import Doek

VLAK = {"up": ((0, 1, 0), lambda s, t: (s, 1, t)), "down": ((0, -1, 0), lambda s, t: (s, 0, 1 - t)), "north": ((0, 0, -1), lambda s, t: (1 - s, 1 - t, 0)),
        "south": ((0, 0, 1), lambda s, t: (s, 1 - t, 1)), "west": ((-1, 0, 0), lambda s, t: (0, 1 - t, s)), "east": ((1, 0, 0), lambda s, t: (1, 1 - t, 1 - s))}
LICHT = np.array((-.45, .8, .55)) / np.linalg.norm((-.45, .8, .55))


def draai(as_, graden):
    c, s = math.cos(math.radians(graden)), math.sin(math.radians(graden))
    return np.array({"x": ((1, 0, 0), (0, c, -s), (0, s, c)), "y": ((c, 0, s), (0, 1, 0), (-s, 0, c)), "z": ((c, -s, 0), (s, c, 0), (0, 0, 1))}[as_], float)


def teken(model, textuur, kijk, rand=(28, 14, 44), fijn=8):
    """kijk = rij van (as, graden) waarmee het model gedraaid wordt; daarna kijken we er van voren (+z) naar."""
    t = np.asarray(textuur.convert("RGB"), float)
    zicht = np.eye(3)
    for as_, g in kijk:
        zicht = draai(as_, g) @ zicht
    punten, kleuren = [], []
    for e in model["elements"]:
        van, tot = np.array(e["from"], float), np.array(e["to"], float)
        r = e.get("rotation")
        m = np.eye(3)
        if r:
            m = draai(r["axis"], r["angle"]) if "axis" in r else draai("z", r["z"]) @ draai("y", r["y"]) @ draai("x", r["x"])
        for kant, f in e["faces"].items():
            normaal, plek = VLAK[kant]
            n = zicht @ m @ np.array(normaal, float)
            if n[2] < .01:
                continue
            maat = tot - van
            k = [max(2, int(v * fijn)) for v in ((maat[0], maat[2]) if kant in ("up", "down") else (maat[0], maat[1]) if kant in ("north", "south") else (maat[2], maat[1]))]
            s, u = np.meshgrid((np.arange(k[0]) + .5) / k[0], (np.arange(k[1]) + .5) / k[1])
            p = np.stack([np.broadcast_to(q, s.shape) for q in plek(s, u)], -1).reshape(-1, 3) * maat + van
            if r:
                o = np.array(r["origin"], float)
                p = (p - o) @ m.T + o
            x0, y0, x1, y1 = f["uv"]
            a, b = (u, s) if f.get("rotation") == 90 else (s, u)
            tx = np.clip(((x0 + (x1 - x0) * a) / 16 * t.shape[1]).astype(int), 0, t.shape[1] - 1)
            ty = np.clip(((y0 + (y1 - y0) * b) / 16 * t.shape[0]).astype(int), 0, t.shape[0] - 1)
            sterk = 1.08 if e.get("light_emission") else .62 + .5 * max(0, float(n @ LICHT))
            punten.append(p @ zicht.T), kleuren.append(t[ty, tx].reshape(-1, 3) * sterk)
    p, k = np.concatenate(punten), np.concatenate(kleuren)
    groot, laag, hoog = 30 * 4, p.min(0), p.max(0)
    schaal = (groot - 2) / max(hoog[0] - laag[0], hoog[1] - laag[1])
    mid = (laag + hoog) / 2
    x = np.clip(((p[:, 0] - mid[0]) * schaal + 64).astype(int), 0, 127)
    y = np.clip((64 - (p[:, 1] - mid[1]) * schaal).astype(int), 0, 127)
    volg = np.argsort(p[:, 2], kind="stable")                          # van achter naar voren: de voorste wint
    beeld = np.zeros((128, 128, 4))
    beeld[y[volg], x[volg], :3], beeld[y[volg], x[volg], 3] = np.clip(k[volg], 0, 255), 255
    a = beeld.reshape(32, 4, 32, 4, 4)
    vol = a[..., 3].sum((1, 3)) / 255
    d = Doek()
    d.p[..., :3] = (a[..., :3] * (a[..., 3:] > 0)).sum((1, 3)) / np.maximum(vol, 1)[..., None]
    d.p[..., 3] = vol >= 6
    return d.omlijn(rand).beeld()

