"""Controleer per maand en signaalsoort de aansluiting op de vorige proef."""
import json
from pathlib import Path
from collections import defaultdict

def load(name,cost):
    data=[json.loads(line) for line in Path(name+'-'+cost+'.jsonl').read_text().splitlines()]
    assert [x['y'] for x in data]==list(range(2023,2027))
    return data

for cost in ('high','x3'):
    for result,old in zip(load('deel121',cost),load('factor120',cost)):
        ref=defaultdict(float)
        for x in old['rows']:
            ref[x['tag'],x['month']]+=x['trial']-x['base']
        by=defaultdict(lambda:defaultdict(float))
        for x in result['rows']:
            k=x['tag'],x['month']
            assert abs(ref.pop(k)-x['delta'])<1e-5
            assert abs(sum(x[n] for n in ('size','entry','exit','cost','unpaired'))-x['delta'])<1e-6
            tag='BTC' if x['tag']=='B' else 'XAU'
            for n,v in x.items():
                if n not in ['month','tag']:
                    by[tag][n]+=v
        assert not ref
        for tag in ('BTC','XAU'):
            print(cost,result['y'],tag,{k:round(v,4) for k,v in by[tag].items() if abs(v)>.00001})
        if result['y']==2026:
            print(max((x for x in result['rows'] if x['tag']=='B'),key=lambda x:abs(x['delta'])))
