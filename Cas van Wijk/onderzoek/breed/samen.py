# Ronde 122 B-F: nieuwe markten, dollar-rente, kracht, rente over vijftien munten, seizoenen, Fed-cyclus, en alles samen zonder te kiezen.
# python3 -B breed/samen.py <npz ronde 99> <npz nieuwe markten> <rente.csv> <fed.json> <map jacht (ronde 112)> <uit.pkl> [nieuw]
# python3 -B breed/samen.py stroom <uit.pkl> <naam,naam> <stroom.json>   -> dagwinst bij hoge kosten voor de optie 'stroom' in o2/p38.cjs (winst van dag d wordt geboekt om middernacht, dus op d+1)
# Zonder 'nieuw' alleen jaren t/m 2022. Beslist op het slot van dag i, verdient dag i+1. Kosten 'hoog' = twee keer de spread (breed/markt.py) plus glijden; nachtrente telt altijd.
import sys, os, csv, json, pickle, datetime as D, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from markt import BRON, SW, SLIP, FX, IX
if sys.argv[1] == 'stroom':
    P = pickle.load(open(sys.argv[2], 'rb')); X = pd.concat([P[n]['hoog'] for n in sys.argv[3].split(',')], axis=1).fillna(0); X = X[(X != 0).any(axis=1)]
    json.dump({int(d.timestamp()) // 86400 + 1: [round(float(v), 7) for v in r] for d, r in zip(X.index, X.to_numpy())}, open(sys.argv[4], 'w'), separators=(',', ':')); sys.exit()
U1, U2, RENTE, FED, JACHT, UIT = sys.argv[1:7]; NIEUW = 'nieuw' in sys.argv[7:]
KAL = pd.bdate_range('2003-01-01', '2026-12-09'); DN = np.asarray(KAL.as_unit('s').asi8) // 86400; JR = np.asarray(KAL.year); MND = np.asarray(KAL.year * 12 + KAL.month); NACHT = np.r_[np.diff(DN), 1]
KS = {'echt': 1, 'hoog': 2, 'x3': 3}
# spread heen en terug als deel van de prijs; geschat naar andere brokers, want FTMO publiceert ze niet
EXO = {'USDMXN': .00045, 'USDZAR': .00055, 'USDSEK': .0006, 'USDNOK': .00065, 'USDPLN': .0007, 'USDHUF': .0006, 'USDCZK': .0008, 'USDSGD': .00025, 'USDCNH': .0003, 'EURNOK': .0006, 'EURPLN': .0006, 'EURHUF': .0007, 'EURCZK': .0006}
IXN = {'NL25': .0003, 'SPN35': .0005}; STOF = {'ZILVER': .0005, 'PLATINA': .002, 'PALLADIUM': .006, 'KOPER': .002, 'MAIS': .002, 'SOJA': .002, 'SUIKER': .002, 'TARWE': .002}
LAND = {'USD': 'US', 'EUR': 'XM', 'JPY': 'JP', 'GBP': 'GB', 'CHF': 'CH', 'CAD': 'CA', 'AUD': 'AU', 'NZD': 'NZ', 'MXN': 'MX', 'ZAR': 'ZA', 'SEK': 'SE', 'NOK': 'NO', 'PLN': 'PL', 'HUF': 'HU', 'CZK': 'CZ', 'SGD': 'US', 'CNH': 'US'}  # Singapore en offshore-yuan: geen bruikbare rente, verschil 0


def slot(n):
    p = f'{U1}/D_{n}.npz'; z = np.load(p if os.path.exists(p) else f'{U2}/D_{n}.npz'); d = (z['t'] + 3 * 3600) // 86400; g = (d + 3) % 7 < 5; d, c = d[g], z['c'][g]
    i = np.searchsorted(d, DN, 'right') - 1; x = np.where((i >= 0) & (DN <= d[-1] + 5), c[np.maximum(i, 0)], np.nan); return x


def spreiding(r, N=60):
    return pd.DataFrame(r).pow(2).rolling(N, min_periods=N).mean().pow(.5).to_numpy()


ruw = {}
for a, d, v in csv.reader(open(RENTE)): ruw.setdefault(a, []).append(((D.date.fromisoformat(d) - D.date(1970, 1, 1)).days + 1, float(v)))
RT = {}
for m, a in LAND.items(): q = sorted(set(ruw[a])); i = np.searchsorted([x[0] for x in q], DN, 'right') - 1; RT[m] = np.where(i >= 0, np.array([x[1] for x in q])[np.maximum(i, 0)], np.nan)


class Mark:
    """Koersen, kosten en nachtrente van een lijst markten, als kolommen op dezelfde kalender."""
    def __init__(s, L):
        s.L = L; s.c = np.column_stack([slot(n) for n in L]); s.r = np.vstack([np.zeros(len(L)), np.diff(np.log(s.c), axis=0)]); s.v = spreiding(s.r); s.k = np.array([s.spread(n) for n in L]); s.bij = np.zeros(s.c.shape); s.op = np.zeros((2, len(L)))
        for j, n in enumerate(L):
            if n in FX or n in EXO: s.bij[:, j] = np.nan_to_num(RT[n[:3]] - RT[n[3:]]) / 36500; s.op[:, j] = .02 / 365 if n in EXO else SW[n][0]
            else: s.op[:, j] = SW['US500'] if n in IXN else SW.get(n, (.0002, .0002) if n != 'XAU' else (.0002, .00005))
    def spread(s, n): return EXO.get(n) or IXN.get(n) or STOF.get(n) or BRON[n][1] / slot(n)[np.isfinite(slot(n))][-1]
    def boek(s, W):
        """W[i] = stand op het slot van dag i (deel van het saldo per markt). Geeft per kostensoort het resultaat, geboekt op dag i+1."""
        W = np.nan_to_num(W); b = np.nansum(W[:-1] * np.nan_to_num(s.r[1:]), 1) + (W * s.bij).sum(1)[:-1] * NACHT[:-1]; n = (np.where(W > 0, W * s.op[0], -W * s.op[1])).sum(1)[:-1] * NACHT[:-1]; d = np.abs(np.diff(np.vstack([np.zeros(W.shape[1]), W]), axis=0))[:-1]
        return {q: pd.Series(np.r_[0, b - n - (d * (s.k * m + SLIP) / 2).sum(1)], KAL) for q, m in {'bruto': 0, **KS}.items()}
    def maand(s, kies, van=0):
        """Elke maandwissel een mandje: kies(i) geeft gewichten; het hele mandje op 1% beweging per dag over de laatste 60 dagen."""
        W = np.zeros(s.c.shape); w = np.zeros(len(s.L))
        for i in range(300, len(KAL)):
            if MND[i] != MND[i - 1]:
                w = np.zeros(len(s.L)); g = np.nan_to_num(kies(i)); h = np.nansum(s.r[i - 59:i + 1] * g, 1).std()
                if DN[i] >= van and h > 0: w = g * .01 / h
            W[i] = w
        return s.boek(W)


def sr(x, a, b):
    y = x[str(a):str(b)].dropna(); y = y[y.index >= y[y != 0].index[0]] if (y != 0).any() else y; return y.mean() / y.std() * 252 ** .5 if len(y) > 200 and y.std() > 0 else np.nan


def toon(naam, x, H):
    H = H + ([(2023, 2026)] if NIEUW else []); h = ' / '.join(f"{sr(x['hoog'], *p):+.2f}" for p in H); e = ' / '.join(f"{sr(x['echt'], *p):+.2f}" for p in H); b = f"{sr(x['bruto'], H[0][0], 2022):+.2f}" if 'bruto' in x else '  -  '
    print(f'{naam:44} hoog {h} | echt {e} | zonder spread, alle jaren {b}', flush=True)


gelijk = lambda L: {q: pd.concat([x[q] * .01 / x['hoog'].rolling(250, min_periods=120).std().shift(1).clip(lower=1e-5) for x in L], axis=1).mean(axis=1) for q in KS}
P1, P2 = [(2007, 2014), (2015, 2022)], [(2011, 2016), (2017, 2022)]; UITS = {}


def trend(L, termijnen=(21, 63, 252)):                                      # regel 6 van ronde 99 op een groep: stand wijzigt alleen als het teken wijzigt
    M = Mark(L); W = np.zeros(M.c.shape)
    for j in range(len(L)):
        c = pd.Series(M.c[:, j]); s = sum(np.sign(c / c.shift(k) - 1) for k in termijnen) / len(termijnen); v = pd.Series(M.r[:, j]).where(c.notna()).ewm(com=60, min_periods=60).std(); W[:, j] = (s * .01 / v).where((s.diff() != 0) & v.notna()).ffill().fillna(0)
    W = np.nan_to_num(W); n = np.maximum(np.isfinite(M.c).sum(1), 1); return M.boek(W / n[:, None])


def jacht(regel, K=2, L=252):
    import importlib; a = sys.argv; sys.argv = ['x', JACHT, 'kies']; J = importlib.import_module('jacht'); sys.argv = a; r, k = J.kies(regel, 'kracht', L, K, [m for m in J.MK if m not in ('XAU', 'BTC5')]); return {q: r[z] for q, z in (('echt', 'real'), ('hoog', 'high'), ('x3', 'x3'))}


half = lambda a, b: {q: (a[q] + b[q]) / 2 for q in KS}
if __name__ == '__main__':
    print('A. trendjacht zonder goud en BTC (helften 2008-2014 / 2015-2022)'); PA = [(2008, 2014), (2015, 2022)]
    UITS['A'] = half(jacht('snel'), jacht('ruim')); toon('A beste 2, 12 maanden, snel en ruim', UITS['A'], PA)
    for K in (1, 3, 4): toon(f'  buur: beste {K}', half(jacht('snel', K), jacht('ruim', K)), PA)
    for m in (6, 9, 15): toon(f'  buur: {m} maanden', half(jacht('snel', 2, 21 * m), jacht('ruim', 2, 21 * m)), PA)
    for g in ('snel', 'ruim'): toon(f'  buur: alleen {g}', jacht(g), PA)

    print('B. nieuwe markten, dagtrend'); LB = [*EXO, *IXN]; UITS['B'] = trend(LB); toon('B vijftien markten, 1, 3 en 12 maanden', UITS['B'], P1)
    for naam, L, t in (('alleen 3 maanden', LB, (63,)), ('alleen 12 maanden', LB, (252,)), ('alleen dollarparen', [n for n in EXO if n[:3] == 'USD'], (21, 63, 252)), ('alleen europaren', [n for n in EXO if n[:3] == 'EUR'], (21, 63, 252))): toon('  buur: ' + naam, trend(L, t), P1)

    print('C. valuta op rente en kracht, per maand'); G7 = ['EURUSD', 'USDJPY', 'GBPUSD', 'USDCHF', 'USDCAD', 'AUDUSD', 'NZDUSD']; X8 = [f'USD{m}' for m in ('MXN', 'ZAR', 'SEK', 'NOK', 'PLN', 'HUF', 'CZK', 'SGD')]; M7, M15 = Mark(G7), Mark(G7 + X8)
    munt = lambda n: n[:3] if n[3:] == 'USD' else n[3:]; teken = lambda M: np.array([1 if n[3:] == 'USD' else -1 for n in M.L]); van = (D.date(2006, 3, 9) - D.date(1970, 1, 1)).days + 90
    def dollar(M, soort='gem', glad=1, grens=0):
        T = teken(M); V = np.column_stack([RT[munt(n)] - RT['USD'] for n in M.L]); V = pd.DataFrame(V).rolling(glad).mean().to_numpy()
        def f(i): x = (np.nanmean if soort == 'gem' else np.nanmedian)(V[i]); return np.sign(x) * (abs(x) >= grens) * T / M.v[i]
        return M.maand(f, van)
    UITS['C1'] = dollar(M7); toon('C1 dollar-rente, zeven munten', UITS['C1'], P1)
    for naam, x in (('vijftien munten', dollar(M15)), ('mediaan', dollar(M7, 'med')), ('gemiddelde van 3 maanden', dollar(M7, glad=63)), ('minstens 0,25% verschil', dollar(M7, grens=.25))): toon('  buur: ' + naam, x, P1)
    def rang(M, score, N, trend=0):                                         # score per munt tegen de dollar; de dollar zelf doet mee met 0
        T = teken(M); lc = np.log(M.c) * T
        def f(i):
            s = np.r_[score(M, i), 0.]; ok = np.isfinite(s); o = [j for j in np.argsort(np.where(ok, s, 0), kind='stable') if ok[j]]; w = np.zeros(len(M.L))
            for t, L in ((1, o[-N:]), (-1, o[:N])):
                for j in L:
                    if j < len(M.L) and (not trend or (lc[i, j] - lc[i - trend, j]) * t > 0): w[j] = t * T[j] / M.v[i, j]
            return w
        return M.maand(f, van)
    kracht = lambda n: lambda M, i: (np.log(M.c[i]) - np.log(M.c[i - n])) * teken(M)
    UITS['C2'] = rang(M15, kracht(252), 3); toon('C2 kracht 12 maanden, drie tegen drie', UITS['C2'], P1)
    for naam, a in (('3 maanden', (M15, kracht(63), 3)), ('6 maanden', (M15, kracht(126), 3)), ('twee tegen twee', (M15, kracht(252), 2)), ('vijf tegen vijf', (M15, kracht(252), 5)), ('alleen de acht grote', (M7, kracht(252), 3))): toon('  buur: ' + naam, rang(*a), P1)
    M14 = Mark(G7 + X8[:-1]); rente = lambda M, i: np.array([RT[munt(n)][i] - RT['USD'][i] for n in M.L])
    UITS['C3'] = rang(M14, rente, 4); toon('C3 rente, vier tegen vier', UITS['C3'], P1)
    for naam, a in (('drie tegen drie', (M14, rente, 3)), ('vijf tegen vijf', (M14, rente, 5)), ('alleen met trend van 3 maanden mee', (M14, rente, 4, 63))): toon('  buur: ' + naam, rang(*a), P1)

    print('D. seizoenen (helften 2011-2016 / 2017-2022)'); ST = [*STOF, 'XAU', 'WTI', 'BRENT', 'NATGAS']; MD = Mark(G7 + list(IX) + ST); MS = Mark(ST)
    def seizoen(M, N, deel=True):
        lc = np.log(M.c); e = np.flatnonzero(np.r_[MND[1:] != MND[:-1], False]); mr = np.vstack([np.full(len(M.L), np.nan), lc[e[1:]] - lc[e[:-1]]]); km = MND[e] % 12
        sv = pd.DataFrame(mr).std().to_numpy() * 0 + 1; W = {}
        def f(i):                                                           # i = eerste dag van de maand: het mandje geldt voor deze maand, maar is pas vanaf morgen in bezit
            t = np.searchsorted(e, i) ; R = mr[:t]; g = km[:t] == MND[i] % 12; n = np.isfinite(R[g]).sum(0); x = np.nansum(R[g], 0) / np.maximum(n, 1); s = pd.DataFrame(R).std().to_numpy(); x = np.where(n >= 5, x / s if deel else x, np.nan)
            o = [j for j in np.argsort(np.where(np.isfinite(x), x, 0), kind='stable') if np.isfinite(x[j])]; w = np.zeros(len(M.L))
            if len(o) >= 2 * N:
                for t_, L in ((1, o[-N:]), (-1, o[:N])):
                    for j in L: w[j] = t_ / M.v[i, j]
            return w
        return M.maand(f)
    UITS['D'] = seizoen(MD, 5); toon('D dertig markten, vijf tegen vijf', UITS['D'], P2)
    for naam, a in (('drie tegen drie', (MD, 3)), ('acht tegen acht', (MD, 8)), ('alleen grondstoffen, drie tegen drie', (MS, 3)), ('zonder deling door beweeglijkheid', (MD, 5, False))): toon('  buur: ' + naam, seizoen(*a), P2)

    print('E. Fed-cyclus'); VS = ['US500', 'US100', 'US30', 'US2000']; MV = Mark(VS); F = sorted([*json.load(open(FED)), '2020-03-18']); FI = KAL.searchsorted(pd.to_datetime(F)); nr = np.full(len(KAL), 99)
    for a in FI[FI < len(KAL)]: j = np.arange(a - 1, len(KAL)); nr[j] = j - a                       # handelsdagen sinds het laatste geplande besluit; dag -1 hoort al bij het nieuwe
    week = np.floor((nr + 1) / 5).astype(int)
    def fed(weken, M=MV): h = np.r_[np.isin(week[1:], weken), False]; return M.boek(h[:, None] * .01 / M.v / len(M.L))
    UITS['E'] = fed([0, 2, 4, 6]); toon('E even weken, vier indexen', UITS['E'], P1)
    for naam, a in (('alleen week 0', ([0],)), ('alleen week 2, 4 en 6', ([2, 4, 6],)), ('alleen US500', ([0, 2, 4, 6], Mark(['US500'])))): toon('  buur: ' + naam, fed(*a), P1)
    toon('  tegendeel: oneven weken', fed([1, 3, 5, 7]), P1); toon('  ter vergelijking: altijd kopen', fed(list(range(0, 20))), P1)

    print('F. alles samen zonder te kiezen (helften 2011-2016 / 2017-2022)'); N7 = ['A', 'B', 'C1', 'C2', 'C3', 'D', 'E']; UITS['F'] = gelijk([UITS[n] for n in N7]); toon('F zeven stromen, evenveel risico', UITS['F'], P2)
    for n in N7: toon(f'  buur: zonder {n}', gelijk([UITS[m] for m in N7 if m != n]), P2)
    X = pd.concat([UITS[n]['hoog'] for n in N7], axis=1, keys=N7)['2011':'2022']; print('samenhang tussen de stromen, 2011-2022:'); print(X.corr().round(2).to_string())
    pickle.dump(UITS, open(UIT, 'wb'))
