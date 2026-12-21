"""Vergelijk de hele keten met de twee afzonderlijke proeven, per start."""
from controle116 import load
from pathlib import Path
import json

def get(name,cost):
    return [json.loads(s) for s in Path(name+'-'+cost+'.jsonl').read_text().splitlines()]

for cost in ('high','x3'):
    for base,candidate,isolated in [('fijn111','keten135','combi134'),('normal114','shiftketen135','schuif134')]:
        rows=load(candidate,cost)
        orig=get(base,cost)
        combo=get(candidate,cost)
        stage=[x for x in get(isolated,cost) if x['rule']=='both']
        assert len(stage)==len(combo)==len(orig)==4
        for a,b,c in zip(orig,combo,stage):
            assert b['combined'] and a['shift']==b['shift']==c['shift']
            assert a['rendement']==b['rendement'] and b['ok']==c['ok']
            for prev,row,second in zip(a['rows'],b['rows'],c['rows']):
                assert all(prev.get(k)==row.get(k)==second.get(k) for k in ('date','first'))
                assert all(row.get(k)==second.get(k) for k in ('status','both'))
                assert row.get('wait',{}).get('edits',0)+int(row.get('earlyGoal',False))==second.get('edits',0)
                if prev['status']=='ok':assert row['status']=='ok'
        print('Jaarproef zonder faseovergang',[x['rendement'] for x in combo])
        print('Vroege doelmomenten',sum(r.get('earlyGoal',False) for r in rows.values()))
