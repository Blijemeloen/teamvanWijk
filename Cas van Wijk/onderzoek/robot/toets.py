# Ronde 114: de regel van een goudrobot van iemand anders nabootsen en eerlijk toetsen.
# Gebruik: python toets.py <stap> <werkmap> <map met tikken YYYY-MM.bin>    (eerst lijst.py; motor: g++ -O2 -march=native -fopenmp -o <werkmap>/motor motor.cpp)
# Stappen, in volgorde: balken, signalen, ijk, a, b, kies, ftmo, een (1:1; geef als vierde argument de orderlijst mee), later (1:1 op de 1e, 2e, 3e, 5e of 8e order), verhouding (2:1, 1:2 en 1:3)
import sys, os, glob, subprocess
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor

STAP, W, TIKMAP = sys.argv[1:4]; ORDERS = sys.argv[4] if len(sys.argv) > 4 else None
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



G = {}                                       # balken en tikbestanden, één keer openen per proces


def loop(i, t0, mid0, r, d, hs):             # 1:1 vanaf rij i en tijd t0 -> resultaat per ounce, tijd van sluiten
    if not G:
        G.update(B=np.fromfile(W + '/balk.bin', BALK), F=open(W + '/mnd.txt').read().split('\n'), M={})
    B, M = G['B'], G['M']; e = mid0 + r * hs; hi, lo = (e + d + hs, e - d + hs) if r > 0 else (e + d - hs, e - d - hs); k = i; n = len(B)
    while k < n:
        b = B[k]; m = int(b['m'])
        if m not in M:
            M[m] = np.memmap(G['F'][m], dtype=TIK, mode='r')
        z = M[m][b['off']:b['off'] + b['n']]; x = (z['b'] + z['a']) / 2000.; q = (z['t'] >= t0) & ((x >= hi) | (x <= lo))
        if q.any():
            j = q.argmax(); return min(r * (x[j] - r * hs - e), d), int(z['t'][j])      # doel precies op zijn prijs, stop op de eerste tik erna
        k += 1
        for w in (60, 2000, 10 ** 9):
            y = (B['h'][k:k + w] >= hi) | (B['l'][k:k + w] <= lo)
            if y.any():
                k += int(y.argmax()); break
            k += len(y)
    return np.nan, 0


def reeks(taken):
    return [loop(*x) for x in taken]


def later():
    AF = [('$5', 5, 0), ('$10', 10, 0), ('8xATR', 8, 1), ('16xATR', 16, 1)]; B = np.fromfile(W + '/balk.bin', BALK); q = np.load(W + '/bied.npy'); atr = pd.Series(q[:, 0] - q[:, 1]).rolling(100).mean().to_numpy(); T = pd.DatetimeIndex(np.load(W + '/T.npy'))
    SS = ['S3', 'S4', 'D3', 'D4']; motor([f'L_{q} {q} {ROBOT} 0 1440 0.06 0 0 {rij("2021-06-01")} 0 0 0' for q in SS]); O = []; dag = T.normalize()
    for q in SS:
        u = lees('L_' + q); a = np.searchsorted(B['t'], u['in'].to_numpy()); z = np.searchsorted(B['t'], u.uit.to_numpy(), side='right') - 1; rr = u.r.to_numpy().astype(int); R = []
        for g, (i, e, r) in enumerate(zip(a, z, rr)):        # dezelfde bijkoopregel als de motor
            last = B['o'][i] + r * .06; k = 1; R.append((g, i, r, 1))
            for j in range(i + 1, e + 1):
                p = B['o'][j] + r * .06
                if k == 16:
                    break
                if r * (last - p) >= .2 - 1e-9:
                    k += 1; last = p; R.append((g, j, r, k))
        R = pd.DataFrame(R, columns=['g', 'i', 'r', 'k']); print(q, 'mandjes', len(u), 'orders', len(R), 'gelijk aan motor:', (R.groupby('g').k.max().to_numpy() == u.n.to_numpy()).mean().round(3))
        for nm, x, sch in AF:
            i = R.i.to_numpy(); d = x * (atr[i - 1] if sch else np.ones(len(i))); m = B['o'][i]; taken = [(int(a_), int(B['t'][a_]), float(b_), int(c_), float(d_), .725e-4 * b_) for a_, b_, c_, d_ in zip(i, m, R.r, d)]; n = len(taken) // 16 + 1
            with ProcessPoolExecutor(4) as ex:
                uit = np.array([y for blok in ex.map(reeks, [taken[w:w + n] for w in range(0, len(taken), n)]) for y in blok])
            ok = np.isfinite(uit[:, 0]); e = np.maximum(np.searchsorted(B['t'], uit[:, 1], side='right') - 1, i); nacht = np.asarray((dag[e] - dag[i]).days) * (R.r.to_numpy() > 0)
            y = R.assign(R=(uit[:, 0] - .14e-4 * m - 1.7e-4 * m * nacht) / d, in_=B['t'][i], uit=uit[:, 1], dag=dag[i], jaar=T[i].year, oud=T[i] < NIEUW)[ok]
            for k in (1, 2, 3, 5, 8, 0):                     # 0 = elke order apart
                v = y[y.k == k] if k else y
                if k:
                    einde, houd = 0, []
                    for a_, b_ in zip(v.in_, v.uit):
                        houd.append(a_ >= einde); einde = b_ if houd[-1] else einde
                    v = v[houd]
                for per, w in (('oud', v[v.oud]), ('nieuw', v[~v.oud])):
                    g = w.groupby('dag').R.sum(); jr = w.groupby('jaar').R.sum(); O.append((q, k, nm, per, len(w), (w.R > 0).mean() * 100, w.R.mean(), g.mean() / g.std() * len(g) ** .5, int((jr > 0).sum()), len(jr)))
    O = pd.DataFrame(O, columns=['set', 'order', 'afstand', 'tijd', 'n', 'winst%', 'R', 't', 'jr+', 'jr']); O.to_pickle(W + '/later.pkl'); X = O.set_index(['set', 'order', 'afstand', 'tijd']).unstack('tijd'); E = X[X.index.get_level_values('order') > 0]
    eis = (E[('t', 'oud')] >= 2) & (E[('jr+', 'oud')] >= 3) & (E[('jr+', 'nieuw')] == E[('jr', 'nieuw')]); print('versies', len(E), 'positief op 2021-aug 2024:', int((E[('R', 'oud')] > 0).sum()), 't>=2:', int((E[('t', 'oud')] >= 2).sum()), 'eis:', int(eis.sum()))
    for per in ('oud', 'nieuw'):
        for wat in ('winst%', 't'):
            print(per, wat); print(O[O.tijd == per].pivot(index=['set', 'order'], columns='afstand', values=wat)[[a[0] for a in AF]].round(1).to_string())
    print(O[(O.set == 'S4') & (O.afstand == '$10')].round(3).to_string(index=False))


def een():                                   # doel = stop
    from lijst import laad
    AF = [(f'${x}', x, 2) for x in (1, 2, 3, 5, 10, 15)] + [(f'{x}xATR', x, 1) for x in (2, 4, 8, 16)]; KO = {'eigen': (.06, 0, .05, 0), 'FTMO': (0, .725, 0, .14)}
    B = np.fromfile(W + '/balk.bin', BALK); T = pd.DatetimeIndex(np.load(W + '/T.npy')); atr = np.load(W + '/bied.npy'); atr = pd.Series(atr[:, 0] - atr[:, 1]).rolling(100).mean().to_numpy()
    dag = lambda ms: tijd(ms).normalize(); dn = lambda ms: ((pd.to_datetime(ms, unit='ms') - pd.Timestamp('2020-01-01')) / pd.Timedelta(days=1)).to_numpy()

    def maat(naam, set_, ko, r, t0, t1, p0, d, pnl, bod):
        hs, hb, c, cb = KO[ko]; net = pnl - c - cb * 1e-4 * p0 - (1.7e-4 * p0 * np.asarray((dag(t1) - dag(t0)).days) * (r > 0) if ko == 'FTMO' else 0); R = pd.Series(net / d, index=pd.to_datetime(t0, unit='ms'))
        w = net > 0; nodig = -net[~w].mean() / (net[w].mean() - net[~w].mean()); g = R.groupby(R.index.normalize()).sum(); jr = R.groupby(R.index.year); rec = dict(set=set_, afstand=naam, kosten=ko, n=len(R), winst=w.mean() * 100, nodig=nodig * 100, R=R.mean(), t=g.mean() / g.std() * len(g) ** .5, oud=R[R.index < NIEUW].mean(), nieuw=R[R.index >= NIEUW].mean(), jrplus=int((jr.sum() > 0).sum()), jr=len(jr), uur=np.median(t1 - t0) / 36e5)
        rec.update({f'w{j}': x * 100 for j, x in (R > 0).groupby(R.index.year).mean().items()}); rec.update({f'R{j}': x for j, x in jr.sum().items()})
        if bod is not None:
            ts, tu = dn(t0), dn(t1); st = np.arange(int(ts[0]), int(ts[-1]) - 90); o = sim(ts, tu, R.to_numpy() * .009, np.maximum(bod / d, -1.2) * .009, 1, st); rec.update(kans=(o == 'gehaald').mean() * 100, kapot=(o == 'kapot').mean() * 100)
        return rec
    O = []; _, p = laad(ORDERS); p = p[(p.Symbol == 'XAUUSD+') & (p.ot < EIND)]; eerste = p.groupby('m').ot.transform('min') == p.ot; eerste &= ~p.duplicated('m')
    om = p.ot.dt.tz_localize(None) - pd.Timedelta(hours=7); om = om.dt.tz_localize('America/New_York', ambiguous=True, nonexistent='shift_forward').dt.tz_convert('UTC'); oms = ((om - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(milliseconds=1)).to_numpy(); ri = np.searchsorted(B['t'], oms // 60000 * 60000)
    for nm, x, sch in AF:
        for ko, (hs, hb, c, cb) in KO.items():
            rr = p.r.to_numpy(); mid = p.op.to_numpy() - rr * .06; d = x * (atr[ri - 1] if sch == 1 else np.ones(len(p))); H = hs + hb * 1e-4 * mid; z = np.array([loop(int(i), int(t), m, int(r), dd, h) for i, t, m, r, dd, h in zip(ri, oms, mid, rr, d, H)]); ok = np.isfinite(z[:, 0])
            for sn, q in (('elke echte order', ok), ('eerste order', ok & eerste.to_numpy())):
                O.append(maat(nm, sn, ko, rr[q], oms[q], z[q, 1].astype('int64'), mid[q], d[q], z[q, 0], None))
    i0 = rij('2021-06-01'); SS = SETS[:-1]
    motor([f'E_{q}_{nm.replace("$", "usd")}_{ko} {q} 0.2 {x} 0 1 {x} 0 {hs} {hb} {sch} {i0} 0 0 0' for q in SS for nm, x, sch in AF for ko, (hs, hb, c, cb) in KO.items()])
    for q in SS:
        for nm, x, sch in AF:
            for ko in KO:
                u = lees(f'E_{q}_{nm.replace("$", "usd")}_{ko}'); d = x * (u.atr.to_numpy() if sch == 1 else np.ones(len(u))); O.append(maat(nm, q, ko, u.r.to_numpy(), u['in'].to_numpy(), u.uit.to_numpy(), u.p0.to_numpy(), d, np.minimum(u.pnl.to_numpy(), d), u.diep.to_numpy() if q in ('S3', 'S4', 'D3', 'D4') else None))
    O = pd.DataFrame(O); O.to_pickle(W + '/een.pkl'); pd.set_option('display.width', 250); f = O[O.kosten == 'FTMO']; echt = f.set.str.contains('order')
    eis = (f.t >= 2) & (f.nieuw > 0) & (((f.oud > 0) & (f.jrplus >= 5)) | (echt & (f.jrplus == 3))); print('versies FTMO', len(f), 'positief', int((f.R > 0).sum()), 'eis gehaald', int(eis.sum()), '| eigen kosten positief', int((O[O.kosten == 'eigen'].R > 0).sum()), 'van', int((O.kosten == 'eigen').sum()))
    for ko in KO:
        print(ko, 'winst% / nodig% per afstand'); y = O[O.kosten == ko]; print((y.winst.round(1).astype(str) + ' / ' + y.nodig.round(1).astype(str)).to_frame('x').assign(s=y.set, a=y.afstand).pivot(index='s', columns='a', values='x')[[a[0] for a in AF]].to_string()); print(y.pivot(index='set', columns='afstand', values='t')[[a[0] for a in AF]].round(1).to_string())
    print(f.sort_values('t', ascending=False).head(8)[['set', 'afstand', 'n', 'winst', 'nodig', 'R', 't', 'oud', 'nieuw', 'jrplus', 'jr', 'uur', 'kans', 'kapot']].round(3).to_string(index=False)); k = f[f.kans.notna()].sort_values('kans', ascending=False).head(5); print(k[['set', 'afstand', 'n', 'winst', 'R', 'kans', 'kapot']].round(3).to_string(index=False))



def verhouding():                            # doel = 0,5, 2 of 3 keer de stop, FTMO-kosten
    AF = [('$2', 2, 2), ('$5', 5, 2), ('$10', 10, 2), ('8xATR', 8, 1), ('16xATR', 16, 1)]; i0 = rij('2021-06-01'); O = []
    motor([f'W_{q}_{nm.replace("$", "usd")}_{v} {q} 0.2 {x * v} 0 1 {x} 0 0 0.725 {sch} {i0} 0 0 0' for q in SETS for nm, x, sch in AF for v in (.5, 2, 3)])
    for q in SETS:
        for nm, x, sch in AF:
            for v in (.5, 2, 3):
                u = lees(f'W_{q}_{nm.replace("$", "usd")}_{v}'); d = x * (u.atr if sch == 1 else 1.); nacht = np.asarray((tijd(u.uit.to_numpy()).normalize() - tijd(u['in'].to_numpy()).normalize()).days) * (u.r > 0)
                R = (np.minimum(u.pnl, d * v) - .14e-4 * u.p0 - 1.7e-4 * u.p0 * nacht) / d; g = R.groupby(R.index.normalize()).sum(); jr = R.groupby(R.index.year).sum()
                O.append((q, v, nm, len(R), (R > 0).mean() * 100, 100 / (1 + v), R.mean(), g.mean() / g.std() * len(g) ** .5, R[R.index < NIEUW].mean(), R[R.index >= NIEUW].mean(), int((jr > 0).sum()), len(jr)))
    O = pd.DataFrame(O, columns=['set', 'doel/stop', 'stop', 'n', 'winst%', 'zonder kosten nodig%', 'R', 't', 'oud', 'nieuw', 'jr+', 'jr']); e = O.set == 'R'
    eis = (O.t >= 2) & (O.nieuw > 0) & (((O.oud > 0) & (O['jr+'] >= 5)) | (e & (O['jr+'] == 3))); print('versies', len(O), 'positief', int((O.R > 0).sum()), 't>=2', int((O.t >= 2).sum()), 'eis', int(eis.sum()))
    print(O.sort_values('t', ascending=False).head(8).round(3).to_string(index=False)); print(O.groupby('doel/stop')[['winst%', 'R', 't']].mean().round(3).to_string())


{f.__name__: f for f in (balken, signalen, ijk, a, b, kies, ftmo, een, later, verhouding)}[STAP]()
