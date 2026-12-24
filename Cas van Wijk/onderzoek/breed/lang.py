# Ronde 122 G: elke januari alle regels kiezen die over álle jaren daarvoor bewezen zijn, met evenveel risico.
# python3 -B breed/lang.py <npz ronde 99> <r1.pkl> <map met stap3.pkl en nieuws.pkl> <stroom.json van mini/fixing.py> <map jacht> <samen.pkl> <rente.csv> <uit.pkl> [nieuw]
# Bibliotheek per groep markten, kosten 'hoog'. Zonder 'nieuw' alleen jaren t/m 2022.
import sys, os, json, pickle, importlib, numpy as np, pandas as pd
O = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [O, os.path.join(O, '..', 'mini')]
U, R1, BB, ST, JA, SA, RENTE, UIT = sys.argv[1:9]; NIEUW = 'nieuw' in sys.argv[9:]; KAL = pd.bdate_range('2007-01-01', '2026-12-09'); BIEB = {}


def zet(naam, s):                                                           # weekenddagen tellen bij de volgende werkdag; vóór de eerste en na de laatste waarde: onbekend
    s = s.dropna(); s = s[s.index >= KAL[0]]; j = KAL.searchsorted(s.index); g = j < len(KAL); v = s[g].groupby(KAL[j[g]]).sum(); BIEB[naam] = v.reindex(KAL).where((KAL >= v.index[0]) & (KAL <= v.index[-1])).fillna(0).where((KAL >= v.index[0]) & (KAL <= v.index[-1])).to_numpy()


def module(naam, *a):
    b = sys.argv; sys.argv = ['x', *a]; m = importlib.import_module(naam); sys.argv = b; return m


T = module('toets', R1, 'niets')
for a, g in T.TOETS:
    e, h = T.groep(a, g, 0), T.groep(a, g, 1); zet(f'{a} {T.NAAM[a]} {g}', h)
    if a not in ('5', '6', '9a', '9b'): zet(f'{a} {T.NAAM[a]} {g} omgekeerd', -(2 * e - h) - 2 * (e - h))
for f in ('stap3', 'nieuws'):
    for k, v in pickle.load(open(f'{BB}/{f}.pkl', 'rb')).items(): zet(k, v[2])
G = module('gat', U); R = module('regels', U); G.U = R.U = U; q = []
for n in G.GOED:
    X = G.gat(R.dagen(R.laad(U, n), n), **G.VAST); k = R.kosten(U, n); q.append(pd.Series(((X.r * (X.p / X.e - 1) - 2 * k) / X.ds).to_numpy(), pd.to_datetime(X.dag.to_numpy() * 86400, unit='s')).groupby(level=0).sum().reindex(KAL).fillna(0))
zet('openingsgat, vier indexen', pd.concat(q, axis=1).mean(axis=1))
J = module('jacht', JA, 'kies'); GR = {'VS': ['US500', 'US100', 'US30', 'US2000'], 'Europa': ['GER40', 'UK100', 'FRA40', 'EU50'], 'Azië': ['JP225', 'AUS200', 'HK50'], 'energie': ['WTI', 'BRENT', 'NATGAS'], 'metalen': ['ZILVER', 'PLATINA', 'PALLADIUM', 'KOPER'], 'granen': ['MAIS', 'SOJA', 'SUIKER', 'TARWE']}; GR['valuta'] = [m for m in J.MK if len(m) == 6 and m.isupper() and m not in ('KOPER', 'ZILVER', 'NATGAS', 'US2000')]
for g, L in GR.items():
    for r in ('snel+', 'snel-', 'ruim+', 'ruim-'): zet(f'trend {r} {g}', pd.concat([J.D[m, r]['high'] for m in L], axis=1).mean(axis=1))
M = module('stromen', U, RENTE); z = lambda x: np.nan_to_num(x)
for naam, p in (('A1', M.grensregel()), ('A2', M.laatste()), ('A3', M.eerste()), ('A4', (z(M.grensregel()) + z(M.laatste())) / 2)): a, _ = M.index(z(p)); zet(f'ronde 120 {naam}', pd.Series(np.r_[0, a[:-1]], pd.to_datetime(M.G * 86400, unit='s')))
s = {int(k) - 1: v[1] for k, v in json.load(open(ST)).items() if v[1]}; zet('ronde 120 B4', pd.Series(s).rename(lambda d: pd.Timestamp(d * 86400, unit='s')).sort_index())
for n, x in pickle.load(open(SA, 'rb')).items():
    if n != 'F': zet(f'ronde 122 {n}', x['hoog'])
NM = list(BIEB); X = np.column_stack([BIEB[n] for n in NM]); JR = np.asarray(KAL.year); print(len(NM), 'regels in de bibliotheek;', len(GR['valuta']), 'valutaparen in de trendlijnen')


def kies(grens=2., jaren=99, van=2012):
    uit = np.zeros(len(KAL)); keus = {}
    for y in range(van, 2027):
        m = (JR < y) & (JR >= y - jaren); H = X[m]; n = np.isfinite(H).sum(0); v = np.nanstd(H, 0); t = np.nanmean(H, 0) / v * np.sqrt(n); g = np.flatnonzero((n >= 5 * 250) & (t >= grens) & np.isfinite(X[JR == y][0])); keus[y] = [NM[i] for i in g[np.argsort(-t[g])]]
        if not len(g): continue
        w = .01 / np.nanstd(H[-500:, g], 0); h = np.nansum(H[-500:, g] * w, 1).std(); uit[JR == y] = np.nansum(X[JR == y][:, g] * w, 1) * .01 / h
    return pd.Series(uit, KAL), keus


def sr(x, a, b): y = x[str(a):str(b)]; return y.mean() / y.std() * 252 ** .5 if y.std() > 0 else np.nan
if __name__ == '__main__':
    H = [(2012, 2016), (2017, 2022)] + ([(2023, 2026)] if NIEUW else [])
    for naam, a in (('G t minstens 2, alle jaren', {}), ('  buur: t 1,5', dict(grens=1.5)), ('  buur: t 2,5', dict(grens=2.5)), ('  buur: t 3', dict(grens=3.)), ('  buur: laatste acht jaar', dict(jaren=8))):
        r, k = kies(**a); print(f'{naam:32}', ' / '.join(f'{sr(r, *p):+.2f}' for p in H), '| gekozen per jaar', ' '.join(f'{y % 100}:{len(v)}' for y, v in k.items() if y < 2023 or NIEUW))
        if naam[0] == 'G': G0, K0 = r, k
    for y in (2012, 2017, 2022): print(y, '; '.join(K0[y]))
    pickle.dump((G0, K0), open(UIT, 'wb'))
