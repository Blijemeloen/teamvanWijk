"""Uitsluitend diagnose achteraf. Identieke einddatum en vaste start na fase 1."""
import json
from collections import Counter
from pathlib import Path

def read(n,cost):
    return {r['date']:r for x in map(json.loads,Path(n+'-'+cost+'.jsonl').read_text().splitlines()) for r in x['rows']}

for cost in ('high','x3'):
    for name in ('rem122','ruimte123','shiftruimte123','deel125'):
        a=read('normal114' if name.startswith('shift') else 'keep116',cost)
        b=read(name,cost)
        assert len(a)==244 and a.keys()==b.keys()
        groups=Counter()
        for d,r in b.items():
            ref=a[d]
            if (ref['status']=='ok')==(r['status']=='ok'):
                continue
            gain=r['status']=='ok'
            win,lose=(r,ref) if gain else (ref,r)
            assert win['both']<=90 and win['both']-win['first']>=4
            if 'first' not in lose:
                reason='geen fase 2'
            elif lose['first']<win['first']:
                reason='eerder gestart'
            else:
                assert lose['first']>win['first']
                reason='later, zelfde duur past' if lose['first']+win['both']-win['first']<=90 else 'later, zelfde duur past niet'
            groups['gewonnen' if gain else 'verloren',reason]+=1
        print(cost,name,dict(groups))
