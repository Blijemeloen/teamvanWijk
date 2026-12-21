"""Controleer de vooraf vastgelegde kwartierregel op alle starts."""
from collections import Counter
from datetime import date
import json
from pathlib import Path
from controle116 import load

for cost in ('high','x3'):
    annual=None
    for prefix in ('','shift'):
        base,rows=[load(prefix+n,cost) for n in ('keten135','kwart144')]
        assert base.keys()==rows.keys()
        data=[json.loads(line) for line in Path(prefix+'kwart144-'+cost+'.jsonl').read_text().splitlines()]
        totals=Counter()
        for x in data:
            assert x['wait144'] and x['combined'] and x['shift']==bool(prefix)
            for s in (x['challenge'],x['jaar']):
                assert s['maxRisico']<=.8 and not s['over']
                assert 0<s['fill144']<=s['wait144'] and s.get('small144',0)<=s['fill144']
            for key in ('wait144','fill144','small144','late144','missing144'):
                totals[key]+=x['challenge'].get(key,0)
        nets=[x['rendement'] for x in data]
        if annual is not None:assert annual==nets
        annual=nets
        chosen=[]
        for d,r in sorted(rows.items()):
            if 'both' in r:assert 4<=r['first']<=r['both']-4<=86
            if not chosen or (date.fromisoformat(d)-date.fromisoformat(chosen[-1])).days>=90:chosen.append(d)
        print('jaar',nets,'besluiten',totals)
        print('oud, nieuw, verschil',sum('both' in r for r in base.values()),sum('both' in r for r in rows.values()),
              Counter(('winst' if 'both' in r else 'verlies') for d,r in rows.items() if ('both' in base[d])!=('both' in r)))
        print('zonder overlap',len(chosen),[sum('both' in group[d] for d in chosen) for group in (base,rows)])
