"""Vergelijk gedeelde vervolgdatums en vooraf vast gekozen deelroosters zonder overlap."""
from controle122 import evaluate
from datetime import date,timedelta
from collections import Counter
import json
from pathlib import Path
import sys

def dates(name,cost):
    return {r['date']:r for x in map(json.loads,Path(name+'-'+cost+'.jsonl').read_text().splitlines()) for r in x['rows']}

def transitions(base,trial):
    changes=set()
    for d,r in trial.items():
        prev=base[d]
        if (r['status']=='ok')!=(prev['status']=='ok'):
            passed=r if r['status']=='ok' else prev
            changes.add((date.fromisoformat(d)+timedelta(days=passed['first']),r['status']=='ok'))
    return changes

def test(name):
    for cost in ('high','x3'):
        a,b,c,d=[dates(n,cost) for n in ('keep116',name,'normal114','shift'+name)]
        assert a.keys()==b.keys() and c.keys()==d.keys() and not a.keys()&c.keys()
        for i,(before,after) in enumerate(zip(sorted(a),sorted(c))):
            assert (date.fromisoformat(after)-date.fromisoformat(before)).days==(-1 if i%61==60 else 2)
        ordinary,shift=transitions(a,b),transitions(c,d)
        print(cost,'gedeelde wijzigingen, naar winst of verlies',Counter(win for dt,win in ordinary&shift))
        for base,trial in ((a,b),(c,d)):
            # Eerste beschikbare start, dan telkens de eerste die 90 dagen later of verder ligt.
            selected=[]
            for key in sorted(base):
                if not selected or (date.fromisoformat(key)-date.fromisoformat(selected[-1])).days>=90:
                    selected.append(key)
            def passed(rows):
                return sum(rows[k]['status']=='ok' for k in selected)
            print('zonder overlap',len(selected),'basis',passed(base),'proef',passed(trial))
if __name__=='__main__':
    for name in sys.argv[1:] or ['ruimte123']:
        evaluate('shift'+name,True)
        test(name)
