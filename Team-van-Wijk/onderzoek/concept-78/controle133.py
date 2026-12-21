"""Een regel voor beide roosters, alleen in fase 1."""
from controle116 import load,compare
from overlap124 import test
from pathlib import Path
import json
for cost in ('high','x3'):
    checks=[]
    for base,name in [('keep116','wacht133'),('normal114','shiftwacht133')]:
        a,b=load(base,cost),load(name,cost)
        compare(a,b)
        data=[json.loads(line) for line in Path(name+'-'+cost+'.jsonl').read_text().splitlines()]
        assert all(x['experiment']=='firsttrend' and x['shift']==name.startswith('shift') for x in data)
        checks.append([x['annualPhase'] for x in data])
        for d,r in b.items():
            if r.get('first')==a[d].get('first'):
                assert r.get('both')==a[d].get('both') and r['status']==a[d]['status']
            if 'both' in r:
                assert r['first']+4<=r['both']<=90
        print('dagen over voor vier instapdagen',sum(r.get('first',91)<=86 for r in b.values()))
    assert checks[0]==checks[1]
test('wacht133')
