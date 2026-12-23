# Ronde 114: de regel van een goudrobot van iemand anders nabootsen en eerlijk toetsen.
# Gebruik: python toets.py <stap> <werkmap> <map met tikken YYYY-MM.bin>    (eerst lijst.py; motor: g++ -O2 -march=native -fopenmp -o <werkmap>/motor motor.cpp)
# Stappen, in volgorde: balken, signalen, ijk, a, b, kies, ftmo
import sys, os, glob, subprocess
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor

STAP, W, TIKMAP = sys.argv[1:4]
TIK = np.dtype([('t', '<i8'), ('b', '<i4'), ('a', '<i4')])
BALK = np.dtype([('t', '<i8'), ('off', '<i8'), ('m', '<i4'), ('n', '<i4'), ('o', '<f8'), ('h', '<f8'), ('l', '<f8'), ('c', '<f8')])      # midden, voor de motor
SIG = np.dtype([('i', '<i8'), ('r', '<i4'), ('a', '<f4')])
UIT = np.dtype([(k, '<i8') for k in ('in', 'uit')] + [(k, '<f8') for k in ('r', 'n', 'p0', 'av', 'px', 'pnl', 'diep', 'atr', 'nd', 'eq')])
SETS = ['S1', 'S2', 'S3', 'S4', 'D3', 'D4', 'R']
NIEUW, EIND = pd.Timestamp('2024-09-01'), pd.Timestamp('2026-05-22')
ROBOT = '0.2 1.1 0.6 16'                     # bijkopen vanaf $0,20 slechter; volgen vanaf $1,10 op $0,60; hooguit 16 orders


def maand(f):
    T = np.memmap(f, dtype=TIK, mode='r'); m = np.asarray(T['t']) // 60000; b = T['b'] / 1000.; a = T['a'] / 1000.
    s = np.r_[0, np.flatnonzero(np.diff(m)) + 1]; e = np.r_[s[1:], len(m)] - 1; mx, mn = np.maximum.reduceat, np.minimum.reduceat
    g = np.zeros(len(s), BALK); g['t'] = m[s] * 60000; g['off'] = s; g['n'] = e - s + 1
    g['o'] = (b[s] + a[s]) / 2; g['h'] = (mx(b, s) + mx(a, s)) / 2; g['l'] = (mn(b, s) + mn(a, s)) / 2; g['c'] = (b[e] + a[e]) / 2
    return g, np.c_[mx(b, s), mn(b, s), b[e]]


def balken():
    F = sorted(glob.glob(TIKMAP + '/20??-??.bin'))
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(maand, F))
    for i, (g, _) in enumerate(R):
        g['m'] = i
    np.concatenate([g for g, _ in R]).tofile(W + '/balk.bin'); np.save(W + '/bied.npy', np.concatenate([b for _, b in R]))
    open(W + '/mnd.txt', 'w').write('\n'.join(F)); print('maanden', len(F), 'minuten', sum(len(g) for g, _ in R))


def tijd(t):                                 # ms UTC -> servertijd
    return pd.to_datetime(t, unit='ms', utc=True).tz_convert('America/New_York').tz_localize(None) + pd.Timedelta(hours=7)


def wil(x, n):
    return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


def signalen():
    t = np.fromfile(W + '/balk.bin', BALK)['t']; h, l, c = np.load(W + '/bied.npy').T; T = tijd(t); np.save(W + '/T.npy', T.values)
    C = pd.Series(c); atr = pd.Series(h - l).rolling(100).mean().to_numpy()
    hi = c > C.shift(1).rolling(130).max().to_numpy(); lo = c < C.shift(1).rolling(130).min().to_numpy(); s = np.where(hi, -1, np.where(lo, 1, 0))
    b = ((T - pd.Timestamp(0)) // pd.Timedelta(minutes=3)).to_numpy(); lb = np.r_[np.flatnonzero(np.diff(b)), len(b) - 1]      # RSI14 op M3 met de lopende balk
    cc = c[lb]; pv = np.maximum(np.searchsorted(lb, np.arange(len(c))) - 1, 0); dl = c - cc[pv]; dd = np.diff(cc, prepend=cc[0]); m = 14
    u = wil(np.maximum(dd, 0), m)[pv] * (1 - 1 / m) + np.maximum(dl, 0) / m; v = wil(np.maximum(-dd, 0), m)[pv] * (1 - 1 / m) + np.maximum(-dl, 0) / m
    R = 100 * u / (u + v + 1e-12) - 50; f = np.abs(R) * np.where(np.sign(R) == -s, 1, -1)
    J = np.arange(len(t)) + 1; gat = np.r_[np.diff(t), 0]; Tn = T[np.minimum(J, len(T) - 1)]
    ok = (s != 0) & (gat > 0) & (gat <= 120000) & (Tn.hour >= 2) & (Tn.hour < 13) & (Tn.dayofweek < 4) & np.isfinite(atr)

    def schrijf(nm, q):
        z = np.zeros(len(q), SIG); z['i'] = J[q]; z['r'] = s[q]; z['a'] = atr[q]; z.tofile(f'{W}/sig_{nm}.bin'); print(nm, len(z), end=' | '); return z
    for nm, g in (('S1', -99), ('S2', 20), ('S3', 25), ('S4', 30)):
        z = schrijf(nm, np.flatnonzero(ok & (f >= g)))
        if nm in ('S3', 'S4'):
            dg = T[z['i']].normalize().values; schrijf('D' + nm[1], z['i'][np.r_[True, np.diff(dg).astype('int64') > 0]] - 1)
    L = pd.read_pickle(W + '/lijst.pkl'); L = L[(L.tp != 0) & (L.ot < EIND)]      # robotinstap = er staat een doel op de eerste order
    q = pd.Index(T).searchsorted(L.ot.dt.floor('min')) - 1; goed = s[q] == L.r.to_numpy(); schrijf('R', q[goed]); print('van', len(L), 'robotinstappen')


def motor(regels, **omg):                    # naam set stap start terug max stop(ATR) tijd(min) hs$ hsbp schaal van tot hefboom commissie$
    open(W + '/taak.txt', 'w').write('\n'.join(regels)); os.makedirs(W + '/uit', exist_ok=True)
    subprocess.run([W + '/motor', W, W + '/taak.txt', W + '/taak.uit'], check=True, env={**os.environ, **omg})


def lees(nm):
    u = pd.DataFrame(np.fromfile(f'{W}/uit/{nm}.u', UIT)); u.index = pd.to_datetime(u['in'], unit='ms'); return u[u.r.abs() == 1]


def rij(d):
    return int(pd.DatetimeIndex(np.load(W + '/T.npy')).searchsorted(pd.Timestamp(d)))


def ijk():
    motor([f'ijk R {ROBOT} 0 0 0.06 0 0 0 0 0 0.05']); L = pd.read_pickle(W + '/lijst.pkl'); L = L[L.tp != 0]; T = np.load(W + '/T.npy')
    u = lees('ijk'); z = np.fromfile(W + '/sig_R.bin', SIG); u.index = pd.DatetimeIndex(T[z['i']]).floor('min'); L.index = L.ot.dt.floor('min'); j = L.join(u[['n', 'pnl', 'diep', 'in', 'uit']], rsuffix='2', how='inner')
    print('mandjes', len(j), '| orders echt', round(j.n.mean(), 2), 'nagebootst', round(j.n2.mean(), 2), '| zelfde aantal', f'{(j.n == j.n2).mean():.0%}', '| winst per ounce, midden', round((j.bruto / j.units).median(), 2), round((j.pnl / j.n2).median(), 2), '| som', round(j.bruto.sum()), round(j.pnl.sum()),
          '| duur', round(((j.ct - j.ot).dt.total_seconds() / 60).median(), 1), round(((j.uit - j['in']) / 6e4).median(), 1), '| diepst', round((j.diep / j.lot / 100).min()), round(j.diep2.min()), '| winst', f'{(j.bruto > 0).mean():.1%}', f'{(j.pnl > 0).mean():.1%}')


def a():
    ms = pd.date_range('2021-06-01', '2026-05-01', freq='MS'); st = [rij(m) for m in ms]
    L = [f'A_{q}_{H}_{m:%Y%m} {q} {ROBOT} 0 0 0.06 0 0 {i} 0 {H} 0.05' for q in SETS[:-1] for H in (1.2, 12, 21) for m, i in zip(ms, st)]
    for mg, nm in (('0.0005', 'hefboom 1:1000, dicht bij 50% marge'), ('0', 'pas dood bij saldo 0')):
        motor(L, MARGE=mg); R = pd.read_csv(W + '/taak.uit', sep=' ', header=None, names=['nm', 'set', 't0', 'n', 'dood', 't1', 'saldo', 'dd'])
        R['H'] = R.nm.str.split('_').str[2].astype(float); m = pd.to_datetime(R.t0, unit='ms'); R['leef'] = (R.t1 - R.t0) / 864e5 / 30.44; R['jaar'] = (m + pd.Timedelta(hours=12)).dt.year
        R = R[(EIND - m).dt.days >= 365]; R['kapot'] = (R.dood == 1) & (R.leef <= 12); print(nm, '| starts', R.nm.nunique() // 18, '| % leeg binnen 12 maanden'); print((R.groupby(['set', 'H', 'jaar']).kapot.mean().unstack() * 100).round(0).join((R.groupby(['set', 'H']).kapot.mean() * 100).round(0).rename('alles')).join(R[R.dood == 1].groupby(['set', 'H']).leef.median().round(1).rename('maanden tot leeg')).to_string())


def b():
    i0 = rij('2021-06-01'); L = []; EX = {'robot$': ('1.1 0.6', 0, 0), 'robotATR': ('1.1 0.6', 0, 1), '15min': ('0 0', 15, 0), '60min': ('0 0', 60, 0)}
    for q in SETS:
        for e, (x, t, s) in EX.items():
            L += [f'B_{q}_{e}_{k} {q} 0.2 {x} 1 {k} {t} 0 0.725 {s} {i0} 0 0 0' for k in (2, 4, 8, 16)] + ([f'V_{q}_{e}_{k} {q} 0.2 {x} 1 {k} {t} 0.06 0 {s} {i0} 0 0 0' for k in (2, 4, 8, 16)] if q == 'R' else [])
        L += [f'C_{q}_robot$_{k} {q} {ROBOT} {k} 0 0 0.725 0 {i0} 0 0 0' for k in (5, 10, 20, 40)]
    motor(L); O = []
    for l in L:
        s, q, e, k = l.split()[0].split('_'); u = lees(l.split()[0]); net = u.pnl - (.05 if s == 'V' else .14e-4 * u.p0) * u.n; r = net / (float(k) * u.atr)
        g = r.groupby(u.index.normalize()).sum(); jr = r.groupby(r.index.year).sum(); O.append((s, q, e, int(k), len(u), (net > 0).mean() * 100, (net / u.p0 * 1e4).mean(), r.mean(), g.mean() / g.std() * len(g) ** .5, r[r.index < NIEUW].mean(), r[r.index >= NIEUW].mean(), (jr > 0).sum(), len(jr)))
    O = pd.DataFrame(O, columns=['proef', 'set', 'sluiten', 'stop', 'n', 'winst%', 'bp', 'R', 't', 'R_oud', 'R_nieuw', 'jr+', 'jr']); B = O[O.proef == 'B']
    print('B:', len(B), 'versies, positief', (B.R > 0).sum(), '| t >= 2:', (B.t >= 2).sum(), '| eis gehaald', ((B.R_oud > 0) & (B.R_nieuw > 0) & (B['jr+'] >= 5) & (B.t >= 2)).sum()); print(B.groupby('set')[['bp', 'winst%', 't']].agg(['mean', 'max']).round(2).to_string())
    for s, nm in (('B', 'B beste, FTMO-kosten'), ('V', 'B met echte instappen, eigen kosten van de robot'), ('C', 'C beste, FTMO-kosten')):
        print(nm); print(O[O.proef == s].sort_values('t', ascending=False).head(6).round(3).to_string(index=False))


def kies():
    P = {'sep24-mei26': (NIEUW, '2026-05-23'), 'jun21-aug24': ('2021-06-01', NIEUW)}; L = [f'K_{q}_{p} {q} {ROBOT} 0 1440 0.06 0 0 {rij(x)} {rij(y)} 0 0' for q in SETS for p, (x, y) in P.items()]; motor(L); O = []
    for l in L:
        _, q, p = l.split()[0].split('_'); u = lees(l.split()[0])
        if len(u) > 20:
            O.append((q, p, len(u), *((x).mean() * 100 for x in (u.pnl - .05 * u.n > 0, u.n >= 5, u.n >= 10, u.diep <= -50, u.diep <= -157)), u.diep.min()))
    print(pd.DataFrame(O, columns=['set', 'tijd', 'mandjes', 'winst%', '>=5 orders%', '>=10%', 'dieper dan $50%', 'dieper dan $157%', 'diepst $']).round(1).to_string(index=False))


def sim(t, uit, g, dp, H, starts, D=90):     # vaste inzet: eerste order = H x beginrekening; g en dp als deel van de prijs
    out = []
    for s in starts:
        i = np.searchsorted(t, s); fase = 0; b = db = 1.; dagen = set(); dag = None; res = 'tijd'
        while i < len(t) and uit[i] <= s + D:
            if int(t[i]) != dag:
                dag = int(t[i]); db = b
            laag = b + H * dp[i]; b += H * g[i]; dagen.add(dag)
            if min(laag, b) <= max(.90, db - .05):
                res = 'kapot'; break
            if b >= (1.05 if fase else 1.10) and len(dagen) >= 4:
                if fase:
                    res = 'gehaald'; break
                fase = 1; b = 1.; dagen = set(); dag = None; i = np.searchsorted(t, int(uit[i]) + 1); continue
            i += 1
        out.append(res)
    return np.array(out)


def ftmo():
    dn = lambda x: ((pd.DatetimeIndex(x) - pd.Timestamp('2020-01-01')) / pd.Timedelta(days=1)).to_numpy(); HH = (1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 21)

    def toon(nm, t, u, g, dp, st):
        jr = (pd.Timestamp('2020-01-01') + pd.to_timedelta(st, unit='D')).year; print(nm, '| starts', len(st), '| bij H=1 diepst %.2f%%' % (dp.min() * 100))
        for H in HH:
            o = sim(t, u, g, dp, H, st); print('  H', H, 'gehaald %.0f%% kapot %.0f%%' % ((o == 'gehaald').mean() * 100, (o == 'kapot').mean() * 100), {int(j): '%.0f/%.0f' % ((o[jr == j] == 'gehaald').mean() * 100, (o[jr == j] == 'kapot').mean() * 100) for j in np.unique(jr)})
    L = pd.read_pickle(W + '/lijst.pkl').sort_values('ot'); d0 = L.diep / (L.lot * 100)
    for nm, ex, x in (('ECHTE mandjes, eigen kosten', .05 * L.units, 0), ('ECHTE mandjes, FTMO-kosten', (1.59e-4 * L.p0 - .12) * L.units, 1)):
        t = dn(L.ot); toon(nm, t, dn(L.ct), ((L.bruto - ex) / L.p0).to_numpy(), ((d0 - x * ex) / L.p0).clip(upper=0).to_numpy(), np.arange(int(t[0]), int(t[-1]) - 90))
    motor([f'F_{q} {q} {ROBOT} 0 1440 0 0.725 0 {rij("2021-06-01")} 0 0 0' for q in SETS[2:6]])
    for q in SETS[2:6]:
        w = lees('F_' + q); t = dn(w.index); toon('NAGEBOOTST ' + q + ', FTMO-kosten', t, dn(pd.to_datetime(w.uit, unit='ms')), ((w.pnl - .14e-4 * w.p0 * w.n) / w.p0).to_numpy(), (w.diep.clip(upper=0) / w.p0).to_numpy(), np.arange(int(t[0]), int(dn([EIND])[0]) - 90, 3))


{f.__name__: f for f in (balken, signalen, ijk, a, b, kies, ftmo)}[STAP]()
