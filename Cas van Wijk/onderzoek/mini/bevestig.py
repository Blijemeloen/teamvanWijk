# Ronde 120 D: een andere markt als bevestiging van de trends van 1.3. Schrijft de voorwaarden in de vorm van mini/premie.py (o2/p112.cjs, optie poort).
# python3 -B mini/bevestig.py <map D_*.npz (ronde 99)> <map met zilver per uur (parquet)> <uit-map>   -> btc.json en goud.json: {n:[1..], t:{begin van het uur in servertijd: [1 of -1, ...]}}
# Alles is bekend op het moment dat het uur sluit: een dagkoers telt vanaf 17.00 uur New York (00.00 uur servertijd), een uurkoers van zilver nadat dat uur dicht is.
import sys, glob, json, numpy as np, pandas as pd
D, Z, U = sys.argv[1:4]; HR = 3600; WAT = {'btc': [], 'goud': []}; naam = {'btc': [], 'goud': []}
uren = np.arange(1136073600, 1798761600, HR)                               # begin van elk uur in servertijd, 2006 t/m 2026
z = np.load(f'{D}/D_US100.npz'); d = (z['t'] + 3 * HR) // 86400; g = (d + 3) % 7 < 5; d, c = d[g], z['c'][g]; _, i = np.unique(d, return_index=True); d, c = d[i], c[i]
j = np.searchsorted((d + 1) * 86400, uren + HR, 'right') - 1               # laatste dag die dicht is als dit uur sluit
def erbij(k, n, goed, geldig): WAT[k].append(np.where(geldig, np.where(goed, 1, -1), 0)); naam[k].append(n)
s = np.r_[0, np.cumsum(c)]
for N in (20, 10, 50): m = np.r_[np.full(N - 1, np.nan), (s[N:] - s[:-N]) / N]; erbij('btc', f'boven {N} dagen', (c > m)[j], (j >= N))
for N in (5, 3, 10): m = np.r_[np.full(N, np.nan), c[:-N]]; erbij('btc', f'{N} dagen omhoog', (c > m)[j], (j >= N))
x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(Z + '/*.parquet'))]).drop_duplicates('time').sort_values('time'); t = pd.to_datetime(x['time'], unit='s') if np.issubdtype(x['time'].dtype, np.number) else pd.to_datetime(x['time'])
t = t.dt.tz_localize('UTC') if t.dt.tz is None else t; t = ((t.dt.tz_convert('America/New_York').dt.tz_localize(None) + pd.Timedelta(hours=7)).astype('datetime64[s]').astype('int64')).to_numpy(); h = x['high'].to_numpy(float)
o = np.argsort(t, kind='stable'); t, h = t[o], h[o]; top = pd.Series(h).rolling(48).max().shift(1).to_numpy(); nieuw = h >= top                  # hoger dan de 48 uur ervoor, net als bij goud
laatste = np.maximum.accumulate(np.where(nieuw, np.arange(len(t)), -1)); q = np.searchsorted(t, uren, 'right') - 1
for N in (24, 12, 48): erbij('goud', f'zilver {N} uur', (laatste[q] >= 0) & (q - laatste[q] < N), (q >= 100) & (uren - t[np.maximum(q, 0)] < 5 * 86400))
for k in WAT:
    M = np.stack(WAT[k], 1); json.dump({'n': list(range(1, M.shape[1] + 1)), 'naam': naam[k], 't': {str(int(a) * 1000): r for a, r in zip(uren, M.tolist())}}, open(f'{U}/{k}.json', 'w'), separators=(',', ':'))
    print(k, {n: f'{(M[M[:, i] != 0, i] > 0).mean():.0%} van de uren, vanaf {pd.to_datetime(uren[np.argmax(M[:, i] != 0)], unit="s").date()}' for i, n in enumerate(naam[k])})
