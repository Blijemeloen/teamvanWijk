"""Herleid per kalenderjaar de afwijking ten opzichte van de vaste jaarproef."""
import json
from pathlib import Path
from collections import Counter

def read(name, profile):
    return [json.loads(x) for x in Path(f'{name}-{profile}.jsonl').read_text().splitlines()]

prices = []
for cost in ('high','x3'):
    data = read('invloed142',cost)
    assert [row['y'] for row in data] == list(range(2023,2027))
    sums = {'XAU':Counter(), 'BTC5':Counter()}
    for i, row in enumerate(data):
        assert row['cost'] == cost
        if cost == 'high':
            prices.append(row['priceCheck'])
        assert row['priceCheck'] == prices[i]
        for market in prices[i]:
            for key in ('full','partial','missing','differ','unusedForH1'):
                sums[market['name']][key] += market[key]
        cases = row['cases']
        assert len(cases)==5 and not cases['keep116']['rows']
        for name, result in cases.items():
            assert abs(result['net']-read(name,cost)[i]['annualPhase']['net']) < .000006
            rows = result['rows']
            delta = result['net']-cases['keep116']['net']
            assert abs(sum(r['delta'] for r in rows)-delta) < .00001
            assert len({(r['tag'],r['month']) for r in rows})==len(rows)
            for r in rows:
                assert r['month'].startswith(str(row['y']))
                assert abs(sum(r[k] for k in ('size','entry','exit','cost','unpaired'))-r['delta'])<.000001
            if rows:
                top = max(rows,key=lambda r:abs(r['delta']))
                print(cost,row['y'],name,round(delta,3),top['tag'],top['month'],round(top['delta'],3),round(top['size'],3))
    print(sums)
