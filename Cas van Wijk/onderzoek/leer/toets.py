# Ronde 90: maakt de p38-invoer (stdout, één JSON per regel) voor 1.3, controle met voorkennis, drie modellen en placebo's.
# Gebruik: python3 toets.py <datamap> <uitmap> <kosten>. Daarna elke regel: node o2/p38.cjs '<regel>'
import sys, json, pandas as pd
D, U, c = sys.argv[1:4]; d = pd.read_csv(f'{D}/trades-{c}.csv'); d = d[d.tin >= 1704067200000]; m = {}
h = {k: pd.read_csv(f'{D}/h1-{k}.csv').t.values for k in ('XAU', 'BTC5')}
for r in d.itertuples():
    t = h['BTC5' if r.tag == 'B' else 'XAU']; m[f'{r.tag}|{r.dir}|{t[t.searchsorted(r.tin // 3600000 * 3600000) - 1]}'] = 1.5 if r.R > 0 else .5
json.dump(m, open(f'{U}/{c}-orakel.json', 'w'))
for n in [None, 'orakel', 'ridge', 'pertag', 'boost'] + [f'placebo{i}' for i in range(1, 21)]:
    o = {"r": 1, "r2": .8, "cap": 4.5, "ef": 60, "eg": .5, "shCap": 6.428571428571429, "cost": c}
    if n: o['meta'] = f'{U}/{c}-{n}.json'
    print(json.dumps(o))
