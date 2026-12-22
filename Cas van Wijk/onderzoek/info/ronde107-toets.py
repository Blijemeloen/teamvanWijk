# Ronde 107, losse toetsen. Gebruik (vanuit de map onderzoek):
#   python3 -I info/ronde107-toets.py optie <map> 2011 2022          deel D: indexen met cijfers uit de optiemarkt
#   python3 -I info/ronde107-toets.py schud <risico> <blok> 6000 dagen.json [...]   blokken dagresultaten door elkaar (dagen.json: p38 met "leer":{"dagen":...})
#   python3 -I info/ronde107-toets.py samen <map> <meting> <naam> [...]            minstens één van de rekeningen geslaagd (vec_<naam>_<meting>.json: p38 met "vec")
# <map> bij optie: dix.txt (squeezemetrics.com/monitor/static/DIX.csv) en cboe_VIX.csv, cboe_VIX3M.csv (cboe.com, dagkoersen). Staan niet in de repo.
import csv, datetime as D, json, math, random, sys

def optie(ruw, A, B):
    A, B = int(A), int(B)
    X = [(D.date.fromisoformat(r['date']), float(r['price']), float(r['dix']), float(r['gex'])) for r in csv.DictReader(open(ruw + '/dix.txt'))]
    def cboe(n):
        M = {}
        for r in csv.reader(open(ruw + '/cboe_' + n + '.csv')):
            try: M[D.datetime.strptime(r[0], '%m/%d/%Y').date()] = float(r[4])
            except (ValueError, IndexError): pass
        return M
    V, V3 = cboe('VIX'), cboe('VIX3M'); n = len(X); s1, s2, s3 = [0] * n, [0] * n, [0] * n
    for i, (d, _, dx, g) in enumerate(X):
        if dx >= .45: s1[i:min(n, i + 20)] = [1] * (min(n, i + 20) - i)
        if d in V and d in V3 and V[d] < V3[d]: s2[i] = 1
        if i >= 250 and g <= sorted(x[3] for x in X[i - 250:i])[50]: s3[i:min(n, i + 5)] = [1] * (min(n, i + 5) - i)
    def meet(s, a, b):  # signaal van gisteren, handel op het slot van vandaag; 1,5 bp per kant, 2 bp per nacht
        R = []; oud = 0
        for i in range(1, n - 1):
            p = s[i - 1]; r = p * (X[i + 1][1] / X[i][1] - 1) - abs(p - oud) * 1.5e-4 - p * 2e-4 * (X[i + 1][0] - X[i][0]).days; oud = p
            if a <= X[i][0].year <= b: R.append(r)
        m = sum(R) / len(R); q = math.sqrt(sum((x - m) ** 2 for x in R) / len(R)); return m / q * math.sqrt(252) if q else 0
    h = (A + B) // 2
    for naam, s in [('altijd long', [1] * n), ('D1 DIX', s1), ('D2 VIX<VIX3M', s2), ('D3 GEX laag', s3), ('D4 twee van drie', [int(a + b + c >= 2) for a, b, c in zip(s1, s2, s3)])]:
        print(naam.ljust(17), 'Sharpe %d-%d %+.2f | %d-%d %+.2f | %d-%d %+.2f' % (A, B, meet(s, A, B), A, h, meet(s, A, h), h + 1, B, meet(s, h + 1, B)))

def loop(P, b, K, wacht=2):  # P = dagen van één pad; hoogstens K rekeningen na elkaar; geeft (geslaagd, gekocht)
    d = n = 0
    while d < len(P) and n < K:
        n += 1; ok = True
        for doel in (10, 5):
            e = 100.
            while d < len(P):
                x = P[d]; d += 1; lo = e * (1 + x['dip'] * b)
                if lo <= 90 or lo <= e - 5: ok = False; break
                e *= 1 + x['ret'] * b
                if e >= 100 + doel: break
            else: return 0, n
            if not ok: break
            if doel == 10: d += wacht
        if ok: return 1, n
    return 0, n

def schud(b, blok, N, *F):
    X = [x for f in F for x in json.load(open(f))]; b, blok, N = float(b), int(blok), int(N)
    for K in (1, 2, 3, 4, 5):
        g = random.Random(7); ok = kocht = 0
        for _ in range(N):
            P = []
            while len(P) < 90: i = g.randrange(len(X)); P += [X[(i + j) % len(X)] for j in range(blok)]
            o, k = loop(P[:90], b, K); ok += o; kocht += k
        print('hoogstens', K, 'rekeningen: %.0f%% geslaagd, gemiddeld %.2f gekocht' % (100 * ok / N, kocht / N))

def samen(map_, meting, *namen):
    V = [json.load(open('%s/vec_%s_%s.json' % (map_, n, meting))) for n in namen]; R = [(y, sum(any(v[y][i] == '1' for v in V) for i in range(len(s))), len(s)) for y, s in V[0].items()]
    print('+'.join(namen), meting, ' '.join('%s %d (%.0f%%)' % (y, k, 100 * k / q) for y, k, q in R), '| samen %.0f%%' % (100 * sum(r[1] for r in R) / sum(r[2] for r in R)))

if __name__ == '__main__': {'optie': optie, 'schud': schud, 'samen': samen}[sys.argv[1]](*sys.argv[2:])
