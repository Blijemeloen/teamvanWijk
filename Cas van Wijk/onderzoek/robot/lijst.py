# Ronde 114: orderlijst (FX Blue-export) -> mandjes, groei los van stortingen en de diepste open stand op echte tikken.
# Gebruik: python lijst.py <orders.csv> <werkmap> <map met tikken YYYY-MM.bin> <M5-export XAUUSD van MT5>
# De orderlijst zelf hoort niet in de repo (andermans rekening).
import sys
import numpy as np, pandas as pd

TIK = np.dtype([('t', '<i8'), ('b', '<i4'), ('a', '<i4')])      # ms UTC, bied en laat in duizendsten


def laad(f):
    """orders en stortingen; 'm' = mandje: zelfde symbool en richting, overlappend in tijd"""
    d = pd.read_csv(f, skiprows=1)
    d.columns = [c.strip() for c in d.columns]
    d['ot'] = pd.to_datetime(d['Open time']); d['ct'] = pd.to_datetime(d['Close time'])
    dep = d[d.Type != 'Closed position'].copy()
    p = d[d.Type == 'Closed position'].rename(columns={'Buy/sell': 'bs', 'Open price': 'op', 'Close price': 'cp', 'Net profit': 'net', 'T/P': 'tp', 'S/L': 'sl', 'Commission': 'com'})
    p['r'] = np.where(p.bs == 'Buy', 1, -1)
    p = p.sort_values(['ot', 'Ticket']).reset_index(drop=True)
    nr, op, n = [], {}, 0
    for x in p.itertuples():
        c = op.get((x.Symbol, x.r))
        if c and x.ot < c[1]:
            c[1] = max(c[1], x.ct)
        else:
            n += 1; c = op[(x.Symbol, x.r)] = [n, x.ct]
        nr.append(c[0])
    p['m'] = nr
    return dep, p


def utc(t):       # servertijd = New York + 7 uur
    return (t - pd.Timedelta(hours=7)).tz_localize('America/New_York', ambiguous=True, nonexistent='shift_forward').tz_convert('UTC')


def diepst(y, tik, m5, eind):
    """diepste open stand in dollars; op tikken tot en met 'eind', daarna op M5"""
    r = y.r.iloc[0]
    if y.ot.iloc[0] < eind:
        a, b = utc(y.ot.min()), utc(y.ct.max()) + pd.Timedelta(seconds=1)
        T = np.memmap(f"{tik}/{a:%Y-%m}.bin", dtype=TIK, mode='r')
        i, j = np.searchsorted(T['t'], [int(a.timestamp() * 1000), int(b.timestamp() * 1000)])
        T = T[i:j]; px = (T['b'] + T['a']) / 2000. - r * .06; s = np.zeros(len(T))
        for x in y.itertuples():
            k = T['t'] >= utc(x.ot).timestamp() * 1000
            s[k] += (px[k] - x.op) * r * x.Lots * 100
        return s.min()
    z = m5[y.ot.min().floor('5min'):y.ct.max()]; w = [0.]
    for t, h, l in zip(z.index, z.HIGH, z.LOW):
        v = y[y.ot < t + pd.Timedelta(minutes=5)]
        w.append((((h + .1 if r < 0 else l) - v.op) * r * v.Lots * 100).sum())
    return min(w)


def mandjes(f, tik, m5pad, eind=pd.Timestamp('2026-05-22 20:00')):
    dep, p = laad(f)
    m5 = pd.read_csv(m5pad, sep='\t'); m5.columns = [c.strip('<>') for c in m5.columns]; m5.index = pd.to_datetime(m5.DATE + ' ' + m5.TIME)
    ev = sorted([(t, a, 1) for t, a in zip(dep.ot, dep['Net profit'])] + [(t, a, 0) for t, a in zip(p.ct, p.net)], key=lambda z: z[0])
    s, tijd, saldo, mnd = 0., [], [], {}
    for t, a, st in ev:
        if not st:
            mnd[t.to_period('M')] = mnd.get(t.to_period('M'), 1.) * (1 + a / s)
        s += a; tijd.append(t); saldo.append(s)
    saldo = pd.Series(saldo, index=tijd); R = []
    for m, y in p[p.Symbol == 'XAUUSD+'].groupby('m'):
        a = y.ot.min(); s0 = saldo[saldo.index < a].iloc[-1]; w = y.Lots / y.Lots.iloc[0]; r = y.r.iloc[0]
        R.append(dict(m=m, ot=a, ct=y.ct.max(), r=r, n=len(y), lot=y.Lots.iloc[0], units=w.sum(), saldo=s0, diep=min(0., diepst(y, tik, m5, eind)), net=y.net.sum(), bruto=((y.cp - y.op) * r * w).sum(), p0=y.op.iloc[0], tp=y.tp.iloc[0], hef=y.Lots.sum() * 100 * y.op.mean() / s0))
    return pd.DataFrame(R), pd.Series(mnd).sort_index(), p


if __name__ == '__main__':
    R, M, p = mandjes(sys.argv[1], sys.argv[3], sys.argv[4]); R.to_pickle(sys.argv[2] + '/lijst.pkl')
    R['diep%'] = R.diep / R.saldo * 100; g = M.prod()
    print('orders', len(p), 'mandjes', p.m.nunique(), 'waarvan goud', len(R), 'winst%', round((R.net > 0).mean() * 100, 1))
    print('groei los van stortingen x%.2f in %d maanden = %.1f%% per maand, slechtste maand %.1f%%' % (g, len(M), (g ** (1 / len(M)) - 1) * 100, (M.min() - 1) * 100))
    for j, y in M.groupby(M.index.year):
        print(j, 'groei %.0f%%' % ((y.prod() - 1) * 100), 'diepste open stand %.1f%%' % R[R.ot.dt.year == j]['diep%'].min(), 'hoogste hefboom %.0fx' % R[R.ot.dt.year == j].hef.max())
    print(R.sort_values('diep%')[['ot', 'n', 'lot', 'diep%', 'net', 'hef']].head(6).to_string(index=False, float_format='%.1f'))
    print('mandjes dieper dan 5, 10, 20%:', [int((R['diep%'] < -k).sum()) for k in (5, 10, 20)])
