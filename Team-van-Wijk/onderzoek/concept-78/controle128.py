"""Vaste fase 1, per datum dezelfde deadline, dubbele fase 2 starts apart tellen."""
from collections import Counter
import json
from pathlib import Path
import sys
from controle127 import read

def compare(name,profile,base,shift=False):
    data=[json.loads(line) for line in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]
    result={}
    for rule in dict.fromkeys(x['rule'] for x in data):
        years=[x for x in data if x['rule']==rule]
        assert [x['y'] for x in years]==list(range(2023,2027))
        changes=Counter()
        affected=set()
        changed=set()
        nr=0
        rows={}
        for x in years:
            assert x['cost']==profile and x['shift']==shift and len(x['rows'])==61
            assert x['s']['maxRisico']<=.9 and not x['s']['over']
            assert x['ok']==sum(r['status']=='ok' for r in x['rows'])
            for r in x['rows']:
                old=base[r['date']]
                rows[r['date']]=r
                assert all(old.get(k)==r.get(k) for k in ['first','start','left'])
                if r.get('edits'):
                    affected.add(r['start'])
                    nr+=1
                else:
                    assert {k:v for k,v in r.items() if k!='edits'}==old
                if r['status']!=old['status']:
                    changes[old['status'],r['status']]+=1
                    changed.add((r['start'],r['status']=='ok'))
                if r['status']=='ok':
                    assert r['both']<=90 and r['duration']>=4 and len(r['early'])==4
        assert rows.keys()==base.keys()
        print(profile,rule,[x['ok'] for x in years],Counter(r['status'] for r in rows.values()))
        print('plan, tot stop, dag, totaal',*[max(x['s'][k] for x in years) for k in ('maxRisico','maxFill','dag','totaal')])
        print('gewijzigde voorstellen bij starts',nr,'verschillende fase 2 datums',len(affected),'wijzigingen',changes,'verschillende datums',sorted(changed))
        result[rule]=rows
    return result

if __name__=='__main__':
    for cost in ('high','x3'):
        shift='shift' in sys.argv
        base=read('basis129' if shift else 'begin127',cost)
        compare('schuif129' if shift else 'start128',cost,base,shift)
