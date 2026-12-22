# Ronde 93: driehoeksignalen en 10x willekeurige kooptrades (zelfde aantal per jaar) als p38-invoer. Gebruik: python toets.py <datamap>
import sys, json, numpy as np, pandas as pd
S = sys.argv[1]; R = pd.read_csv(S + '/patroontrades.csv'); HR = 3600000; rng = np.random.default_rng(93)
out = {m: [int(t - HR) for t in R[R.p == f'{m}|H1|driehoek|1'].t] for m in ('XAU', 'BTC5')}; json.dump(out, open(S + '/sig-driehoek.json', 'w'))
for k in range(1, 11):
    z = {}
    for m in out:
        t = pd.read_csv(f'{S}/{m}.csv').t.values; yr = pd.to_datetime(t, unit='ms').year.values; ys = pd.to_datetime(out[m], unit='ms').year.values
        z[m] = sorted(int(v) for y in np.unique(ys) for v in rng.choice(t[yr == y][60:-60], (ys == y).sum(), replace=False))
    json.dump(z, open(f'{S}/sig-r{k}.json', 'w'))
base = {"r": .7, "cap": 4.5, "ef": 60, "eg": .5, "D": 365, "y26": True}
for c in ('high', 'x3'):
    print(json.dumps({**base, 'cost': c}))
    for g, b in ((.3, 0), (.5, 0), (0, .3), (.3, .3), (.5, .5)): print(json.dumps({**base, 'cost': c, 'pat': {'f': S + '/sig-driehoek.json', 'g': g, 'b': b}}))
    for k in range(1, 11): print(json.dumps({**base, 'cost': c, 'pat': {'f': f'{S}/sig-r{k}.json', 'g': .3, 'b': .3}}))
