"""Isoleer het effect van de uitgestelde ochtendinstap in de eerste fase."""
from collections import Counter
from datetime import date
import json
from pathlib import Path
from controle116 import load

def read(name,profile):
    return [json.loads(x) for x in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]

def report(a,b):
    print('gewonnen/verloren',sum('both' in b[d] and 'both' not in a[d] for d in a),
          sum('both' in a[d] and 'both' not in b[d] for d in a))

for cost in ('high','x3'):
    for prefix in ('','shift'):
        base,full,trial=[load(prefix+n,cost) for n in ('keten135','kwart144','eerste145')]
        assert base.keys()==trial.keys()==full.keys()
        early=read(prefix+'eerste145',cost)
        for a,b in zip(early,read(prefix+'kwart144',cost),strict=True):
            assert a['first145'] and a['wait144'] and a['combined'] and a['shift']==bool(prefix)
            assert a['jaar']==b['jaar'] and a['rendement']==b['rendement']
            assert a['challenge']['maxRisico']<=.80
            assert 0<a['challenge']['fill144']<=b['challenge']['fill144']
        chosen=[]
        timing=Counter()
        for d,r in sorted(trial.items()):
            assert r.get('first')==full[d].get('first')
            if 'both' in r:assert 4<=r['first']<=r['both']-4<=86
            if 'first' not in r:assert r==full[d]
            if r.get('first')==base[d].get('first') and 'first' in r:
                for key in ('both','status','earlyGoal','wait'):
                    assert r.get(key)==base[d].get(key)
            if 'first' in r and 'first' in base[d]:
                diff=r['first']-base[d]['first']
                timing['eerder' if diff<0 else 'later' if diff>0 else 'gelijk']+=1
            if not chosen or (date.fromisoformat(d)-date.fromisoformat(chosen[-1])).days>=90:chosen.append(d)
        print('fase 1',timing,'beide',sum('both' in r for r in trial.values()))
        report(base,trial)
        report(full,trial)
        print('zonder overlap',len(chosen),[sum('both' in group[d] for d in chosen) for group in (base,full,trial)])
