# Ronde 144 B: valuta's voor een eigen account, met drie soorten nachtrente. Oude regels opnieuw (dagtrend, kracht, rente, dollar-rente) en nieuwe (waarde, korte terugval, nacht).
# python3 -B breed/forex.py <npz ronde 99> <npz nieuwe markten> <rente2.csv> <fed.json> <map jacht (ronde 112)> <uit.pkl> [nieuw]
# Zonder 'nieuw' alleen jaren t/m 2022. Kosten 'hoog' = twee keer de spread, 'echt' = een keer.
import sys, os, pickle, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import samen as S
from markt import FX, BRON
from zoneinfo import ZoneInfo
RENTE = {'ftmo': .00003, 'goedkoop': .005 / 365, 'futures': 0.}                 # opslag per nacht en per kant bovenop het echte renteverschil
G7 = ['EURUSD', 'USDJPY', 'GBPUSD', 'USDCHF', 'USDCAD', 'AUDUSD', 'NZDUSD']; X8 = [f'USD{m}' for m in ('MXN', 'ZAR', 'SEK', 'NOK', 'PLN', 'HUF', 'CZK')]; P28 = list(FX); HALF = [(2007, 2014), (2015, 2022)]
munt = lambda n: n[:3] if n[3:] == 'USD' else n[3:]
teken = lambda M: np.array([1 if n[3:] == 'USD' else -1 for n in M.L])


def markt(L, opslag):
    M = S.Mark(L); M.op[:] = opslag; return M


def trend(M, termijnen):                                                        # zoals samen.trend, maar met eigen nachtrente
    W = np.zeros(M.c.shape)
    for j in range(len(M.L)):
        c = pd.Series(M.c[:, j]); s = sum(np.sign(c / c.shift(k) - 1) for k in termijnen) / len(termijnen); v = pd.Series(M.r[:, j]).where(c.notna()).ewm(com=60, min_periods=60).std(); W[:, j] = (s * .01 / v).where((s.diff() != 0) & v.notna()).ffill().fillna(0)
    return M.boek(np.nan_to_num(W) / np.maximum(np.isfinite(M.c).sum(1), 1)[:, None])


def mandje(M, kies, elke=0):
    """Elke maandwissel (elke=0) of elke zoveel handelsdagen een nieuw mandje, op 1% beweging per dag."""
    W = np.zeros(M.c.shape); w = np.zeros(len(M.L))
    for i in range(300, len(S.KAL)):
        if (S.MND[i] != S.MND[i - 1]) if not elke else i % elke == 0:
            w = np.zeros(len(M.L)); g = np.nan_to_num(kies(i)); h = np.nansum(M.r[i - 59:i + 1] * g, 1).std()
            if h > 0: w = g * .01 / h
        W[i] = w
    return M.boek(W)


def rang(M, score, N, elke=0):                                                  # N hoogste scores kopen, N laagste verkopen, tegen de dollar; de dollar zelf doet mee met 0
    T = teken(M)
    def f(i):
        s = np.r_[score(M, i), 0.]; ok = np.isfinite(s); o = [j for j in np.argsort(np.where(ok, s, 0), kind='stable') if ok[j]]; w = np.zeros(len(M.L))
        if len(o) >= 2 * N:
            for t, L in ((1, o[-N:]), (-1, o[:N])):
                for j in L:
                    if j < len(M.L): w[j] = t * T[j] / M.v[i, j]
        return w
    return mandje(M, f, elke)


over = lambda n, k=1: lambda M, i: k * (np.log(M.c[i]) - np.log(M.c[i - n])) * teken(M) if i >= n else np.full(len(M.L), np.nan)
rente = lambda M, i: np.array([S.RT[munt(n)][i] - S.RT['USD'][i] for n in M.L])


def dollar(M, glad=1):
    T = teken(M); V = pd.DataFrame(np.column_stack([S.RT[munt(n)] - S.RT['USD'] for n in M.L])).rolling(glad).mean().to_numpy(); return mandje(M, lambda i: np.sign(np.nanmean(V[i])) * T / M.v[i])


def nacht(a):
    """Rustige uren: van <van> tot 02:00 New York, koers verder dan z keer de spreiding van de laatste n candles van 5 minuten, terug naar het gemiddelde. Een trade tegelijk per paar, stop op drie keer de instapafstand."""
    n, N, z, van, maal = a; q = np.load(f'{S.U1}/5_{n}.npz'); t, c = q['t'], np.log(q['c']); g = t >= 1136073600; t, c = t[g], c[g]
    u = pd.to_datetime(t, unit='s', utc=True).tz_convert('America/New_York'); m = np.asarray(u.hour * 60 + u.minute); wd = np.asarray(u.weekday); x = pd.Series(c); g = x.rolling(N).mean().to_numpy(); s = x.rolling(N).std().to_numpy()
    mag = ((m >= van) & (wd <= 3)) | ((m < 60) & (wd >= 1) & (wd <= 4)) | ((m >= van) & (wd == 6)); eind = (m >= 120) & (m < van); aaneen = np.r_[np.zeros(N, bool), t[N:] - t[:-N] <= 300 * N * 1.5]
    w = np.where(s > 0, (c - g) / np.where(s > 0, s, 1), 0); kan = np.flatnonzero(mag & aaneen & (np.abs(w) >= z) & (s > 0)); k = BRON[n][1] / np.exp(c); R = []; i = 0; p = 0; L = len(c)
    while p < len(kan):
        i = kan[p]; d = -np.sign(w[i]); e = i + 1
        if e >= L - 1: break
        af = abs(c[i] - g[i]); j = e
        while j < L - 1 and not eind[j] and t[j] - t[i] < 9 * 3600 and (c[j] - g[j]) * d < 0 and (c[j] - c[e]) * d > -3 * af: j += 1
        R.append((t[j], (c[min(j + 1, L - 1)] - c[e]) * d, k[i], af)); p = np.searchsorted(kan, j + 1)          # instap en uitstap een candle later
    R = np.array(R); dag = pd.to_datetime(R[:, 0] // 86400 * 86400, unit='s'); f = .001 / np.maximum(R[:, 3], 2e-4)
    U = {q: pd.Series((R[:, 1] - R[:, 2] * h * maal) * f, dag).groupby(level=0).sum().reindex(S.KAL).fillna(0) for q, h in {'bruto': 0, **S.KS}.items()}; U['n'] = len(R); U['bp'] = R[:, 1].mean() * 1e4, (R[:, 2] * maal).mean() * 1e4; return U


def samen(L): return {q: sum(x[q] for x in L) / len(L) for q in ('bruto', *S.KS)}


if __name__ == '__main__':
    A = {}
    for soort, op in RENTE.items():
        M28, M7, M14, M10 = markt(P28, op), markt(G7, op), markt(G7 + X8, op), markt(P28[:10], op); print(f'--- nachtrente: {soort}', flush=True)
        def zet(naam, x, hoofd=False):
            if hoofd: A[soort, naam] = x
            S.toon(('' if hoofd else '  buur: ') + naam, x, HALF)
        zet('dagtrend 28 paren', trend(M28, (21, 63, 252)), True); zet('alleen 3 maanden', trend(M28, (63,))); zet('alleen 12 maanden', trend(M28, (252,))); zet('alleen tien grote paren', trend(M10, (21, 63, 252)))
        zet('kracht 12 maanden, drie tegen drie', rang(M7, over(252), 3), True); zet('kracht 3 maanden', rang(M7, over(63), 3)); zet('kracht 6 maanden', rang(M7, over(126), 3)); zet('kracht, veertien munten', rang(M14, over(252), 4))
        zet('renteverschil, drie tegen drie', rang(M7, rente, 3), True); zet('rente twee tegen twee', rang(M7, rente, 2)); zet('rente, veertien munten', rang(M14, rente, 4))
        zet('dollar-rente', dollar(M7), True); zet('dollar-rente over 3 maanden', dollar(M7, 63)); zet('dollar-rente, veertien munten', dollar(M14))
        zet('waarde 5 jaar, drie tegen drie', rang(M7, over(1260, -1), 3), True); zet('waarde 4 jaar', rang(M7, over(1008, -1), 3)); zet('waarde 3 jaar', rang(M7, over(756, -1), 3)); zet('waarde twee tegen twee', rang(M7, over(1260, -1), 2))
        zet('terugval 5 dagen', rang(M7, over(5, -1), 3, 5), True); zet('terugval 1 dag', rang(M7, over(1, -1), 3, 1)); zet('terugval 21 dagen', rang(M7, over(21, -1), 3, 21))
    print('--- nacht op tien paren (spread drie keer die van overdag)', flush=True)
    V = {'nacht: 2 uur, z 2,5, vanaf 19:00': (24, 2.5, 1140), 'z 2': (24, 2., 1140), 'z 3': (24, 3., 1140), '1 uur': (12, 2.5, 1140), '4 uur': (48, 2.5, 1140), 'vanaf 20:00': (24, 2.5, 1200)}
    with Pool(2) as P: U = P.map(nacht, [(n, *v, 3) for v in V.values() for n in P28[:10]], chunksize=1)
    for i, naam in enumerate(V):
        x = U[10 * i:10 * i + 10]; y = samen(x); S.toon(('' if not i else '  buur: ') + naam, y, HALF); print(f'      {sum(u["n"] for u in x)} trades, bruto {np.mean([u["bp"][0] for u in x]):+.2f} bp, spread {np.mean([u["bp"][1] for u in x]):.2f} bp per trade')
        if not i:
            for s in RENTE: A[s, naam] = y
    print('--- alles samen, evenveel risico, zonder kiezen')
    for s in RENTE:
        L = [x for (a, n), x in A.items() if a == s]; S.toon(f'samen, {s}', S.gelijk(L), HALF); S.toon(f'  buur: samen zonder nacht, {s}', S.gelijk(L[:-1]), HALF); A[s, 'samen'] = S.gelijk(L)
    pickle.dump(A, open(S.UIT, 'wb'))
