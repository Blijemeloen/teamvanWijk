# Ronde 107 B. Maakt fase.csv (dag,M,F,S) voor o2/p107.cjs: -1 = dalende fase van BTC, 1 = niet, leeg = onbekend.
# dag = dagnummer in servertijd. Alleen cijfers die op dat moment al bekend waren: on-chain en stablecoins van eergisteren, sentiment van gisteren.
# Bronnen (niet in de repo): github.com/coinmetrics/data csv/btc.csv, usdt.csv, usdc.csv (CC BY-NC 4.0) en api.alternative.me/fng/?limit=0.
# Gebruik: python3 -I crypto/fase107.py <map coinmetrics/csv> <fng.json> <uitvoermap>
import csv, datetime as D, json, sys
E = D.date(1970, 1, 1)
dag = lambda s: (D.date.fromisoformat(s[:10]) - E).days
def kolom(f, k):
    with open(f, encoding='utf8') as h:
        r = csv.reader(h); kop = next(r); i = kop.index(k)
        return {dag(x[0]): float(x[i]) for x in r if x[i]}
def main(cm, fng, uit):
    mvrv = kolom(cm + '/btc.csv', 'CapMVRVCur'); usdt = kolom(cm + '/usdt.csv', 'SplyCur'); usdc = kolom(cm + '/usdc.csv', 'SplyCur')
    st = {d: v + usdc.get(d, 0) for d, v in usdt.items()}
    fg = {int(x['timestamp']) // 86400: float(x['value']) for x in json.load(open(fng))['data']}
    def M(d):
        v = [mvrv.get(d - 2 - i) for i in range(180)]
        return '' if None in v else (-1 if v[0] < sum(v) / 180 else 1)
    def F(d):
        v = [fg[d - 1 - i] for i in range(30) if d - 1 - i in fg]
        return '' if len(v) < 25 else (-1 if sum(v) / len(v) < 50 else 1)
    def S(d):
        a, b = st.get(d - 2), st.get(d - 32)
        return '' if not a or not b else (-1 if a < b else 1)
    with open(uit + '/fase.csv', 'w') as h:
        h.write('dag,M,F,S\n')
        for d in range(dag('2011-06-01'), max(max(mvrv), max(fg)) + 2): h.write(f'{d},{M(d)},{F(d)},{S(d)}\n')
if __name__ == '__main__': main(*sys.argv[1:4])
