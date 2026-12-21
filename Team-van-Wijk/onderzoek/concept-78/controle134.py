"""Onderscheid gedeelde startdagen van veranderde overgangsdatums."""
from controle127 import read
from controle128 import compare
from datetime import date
from collections import Counter

for cost in ('high','x3'):
    shared={}
    for shift,name in ((False,'combi134'),(True,'schuif134')):
        base=read('basis129' if shift else 'begin127',cost)
        trial=compare(name,cost,base,shift)
        assert set(trial)=={'both','smaller'}
        selected=[]
        for d in sorted(base):
            if not selected or (date.fromisoformat(d)-date.fromisoformat(selected[-1])).days>=90:
                selected.append(d)
        print('Zonder overlap',len(selected),{k:sum(r[d]['status']=='ok' for d in selected) for k,r in dict(base=base,**trial).items()})
        for rule,rows in trial.items():
            days={(r['start'],r['status']=='ok') for d,r in rows.items() if r['status']!=base[d]['status']}
            if shift:
                print(rule,'gedeelde uitkomsten per fase 2-datum',Counter(ok for day,ok in days&shared[rule]))
            else:
                shared[rule]=days
            for r in rows.values():
                if 'first' in r:
                    assert r['left']==90-r['first']
                    if 'duration' in r:assert r['both']==r['duration']+r['first']
