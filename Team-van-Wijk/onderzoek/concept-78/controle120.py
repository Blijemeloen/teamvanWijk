"""Groepen naar maand van instap. Inclusief financiering en open eindwaarde."""
import json
from pathlib import Path
from collections import defaultdict

def load(name,cost):
    data=[json.loads(line) for line in Path(name+'-'+cost+'.jsonl').read_text().splitlines()]
    assert [x['y'] for x in data]==list(range(2023,2027))
    return data

for cost in ('high','x3'):
    for result,base,trial in zip(*(load(n,cost) for n in ('factor120','keep116','midden118'))):
        rows=result['rows']
        for k,r in [('base',base),('trial',trial)]:
            assert abs(sum(x[k] for x in rows)-r['annualPhase']['net'])<.0001
        print(cost,result['y'])
        for key in ['tag','kind','month']:
            agg=defaultdict(float)
            for x in rows:
                agg[x[key]]+=x['trial']-x['base']
            print(key,{k:round(v,3) for k,v in sorted(agg.items())})
        if result['y']==2026:
            for tag in 'ATBM':
                for kind in ['both','new','removed']:
                    sub=[x for x in rows if x['kind']==kind and x['tag']==tag]
                    if sub:
                        print(tag,kind,sum(x['n'] for x in sub),
                              *[round(sum(x[k] for x in sub),3) for k in ('base','trial')])
