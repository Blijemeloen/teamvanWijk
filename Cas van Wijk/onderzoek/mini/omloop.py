# Ronde 116 D: dollars in omloop, aandacht op Wikipedia en rekenkracht van bitcoin als voorwaarde voor de goud- en BTC-trend. Cijfers en koersen staan niet in de repo.
# Bronnen (zonder sleutel): api.fiscaldata.treasury.gov operating_cash_balance (tga1.json, tga2.json), markets.newyorkfed.org reverserepo (rrp<jaar>.json) en soma/summary (soma.json),
#   wikimedia.org pageviews per-article (wiki-Bitcoin.json, wiki-Gold.json), api.blockchain.info charts/hash-rate (hash.json).
# python3 -B omloop.py <standen|buren> <map met bronnen> <uitmap>     daarna o2/p110k.cjs met TVW_PREMIE, zie mini/cot.py
import sys, json, glob
import numpy as np, pandas as pd
from pandas.tseries.offsets import BDay
from cot import zet
stap, bron, uit = sys.argv[1:]; D = pd.Timedelta(days=1); lees = lambda f: json.load(open(f'{bron}/{f}')); dagen = pd.date_range('2005-10-01', '2026-12-31')


def bekend(s, wacht):                          # een cijfer telt mee vanaf het begin van de dag, zoveel later
    s = s.sort_index(); s.index = [wacht(d) for d in s.index]; return s[~s.index.duplicated(keep='last')].reindex(dagen, method='ffill')


def dollars(extra=0):                          # miljarden: bezit Fed - kas ministerie - geparkeerd geld; werkdagen wachten 3 / 2 / 2
    kas = {}
    for f in ('tga1.json', 'tga2.json'):
        for x in lees(f)['data']:
            a = x['account_type']
            v = x['close_today_bal'] if a in ('Federal Reserve Account', 'Treasury General Account (TGA)') else x['open_today_bal'] if a == 'Treasury General Account (TGA) Closing Balance' else None
            if v not in (None, 'null'):
                kas[pd.Timestamp(x['record_date'])] = float(v) / 1e3
    park = {}
    for f in sorted(glob.glob(bron + '/rrp*.json')):
        for x in json.load(open(f))['repo']['operations']:
            d = pd.Timestamp(x['operationDate']); park[d] = park.get(d, 0) + float(x['totalAmtAccepted']) / 1e9
    fed = {pd.Timestamp(x['asOfDate']): float(x['total']) / 1e9 for x in lees('soma.json')['soma']['summary']}
    w = lambda n: (lambda d: d + BDay(n + extra)); a, b, c = (bekend(pd.Series(q), w(n)) for q, n in ((fed, 3), (kas, 2), (park, 2)))
    return a - b - c.fillna(0)


def kijkers(naam, extra=0):
    return bekend(pd.Series({pd.Timestamp(x['timestamp'][:8]): float(x['views']) for x in lees(f'wiki-{naam}.json')['items']}), lambda d: d + (2 + extra) * D)


def kracht(extra=0):
    return bekend(pd.Series({pd.Timestamp(x['x'], unit='s').normalize(): float(x['y']) for x in lees('hash.json')['values']}), lambda d: d + (1 + extra) * D)


st = lambda x: (np.sign(x).fillna(0).values, 0)
erbij = lambda s, w: st(s.diff(7 * w))
gem = lambda s, a, b: st(s.rolling(a).mean() - s.rolling(b).mean())
if __name__ == '__main__':
    d = dollars(); print('dollars in omloop (mld):', {str(k.date()): round(v) for k, v in d[::700].dropna().items()}, 'laatste', round(d.iloc[-1]))
    for m, n in (('goud', 'Gold'), ('btc', 'Bitcoin')):
        k = kijkers(n)
        if stap == 'standen':
            V = {'dollars 4 weken': erbij(d, 4), 'dollars 13 weken': erbij(d, 13), 'kijkers 7 tegen 28': gem(k, 7, 28), 'kijkers 7 tegen 90': gem(k, 7, 90)}
            if m == 'btc':
                V['rekenkracht 30 tegen 60'] = gem(kracht(), 30, 60)
        else:
            V = {**{f'dollars {w} weken': erbij(d, w) for w in (2, 3, 5, 6, 8, 10, 16, 20)}, 'dollars 4 weken later': erbij(dollars(5), 4), 'dollars 13 weken later': erbij(dollars(5), 13)}
            V |= {f'kijkers {a} tegen {b}': gem(k, a, b) for a, b in ((5, 28), (10, 28), (7, 21), (7, 40), (5, 90), (10, 90), (7, 60), (7, 120))}
            if m == 'btc':
                V |= {f'rekenkracht {a} tegen {b}': gem(kracht(), a, b) for a, b in ((20, 60), (40, 60), (30, 50), (30, 90))}
        for naam, (v, _) in V.items():
            print(m, naam, 'deel hoger per jaar', {y: round(float((v[dagen.year == y] > 0).mean()), 2) for y in (2008, 2012, 2017, 2020, 2022, 2025)})
        zet(V, pd.Series(dagen, index=dagen), uit, f'{stap}-{m}')
