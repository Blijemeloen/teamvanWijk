"""Paar alleen identieke startdatums. Vergelijk ook een jaar met fase 1-logica."""
from collections import Counter
import json
from pathlib import Path
import sys

def load(name,profile):
    data=[json.loads(line) for line in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]
    assert [x['y'] for x in data]==list(range(2023,2027))
    rows={r['date']:r for x in data for r in x['rows']}
    assert len(rows)==244
    for x in data:
        assert x['cost']==profile and x['mode']=='stil'
        assert len(x['rows'])==61 and x['ok']==sum(r['status']=='ok' for r in x['rows'])
        assert not any(h['overlap'] for h in x['hours'])
        assert not x['feed']['merged'] and not x['feed']['single']
        if 'annualPhase' in x:
            a=x['annualPhase']
            assert a['plan']<=.9 and not a['over']
        s=x['challenge']
        assert s['maxRisico']<=.9 and not s['over']
    print(name,profile,'beide',[x['ok'] for x in data],'fase 1',
          [sum('first' in r for r in x['rows']) for x in data],
          Counter(r['status'] for r in rows.values()))
    print('risico plan/stop, dag, totaal',*[max(x['challenge'][k] for x in data) for k in ('maxRisico','maxFill','dag','totaal')])
    if 'annualPhase' in data[0]:
        for k in ['net','zones','edits']:
            print(k,[x['annualPhase'][k] for x in data])
    return rows

def compare(base,trial):
    assert base.keys()==trial.keys()
    changes=Counter()
    for d,r in trial.items():
        prev=base[d]
        if prev['status']!=r['status']:
            changes[prev['status'],r['status']]+=1
        if not r['side']['edits']:
            assert {k:v for k,v in r.items() if k!='side'}=={k:v for k,v in prev.items() if k!='side'}
    print('gewijzigde starts',sum(r['side']['edits']>0 for r in trial.values()),changes)
    for y in range(2023,2027):
        print(y,'verschil beide',[(d,'+' if r['status']=='ok' else '-') for d,r in trial.items()
              if d.startswith(str(y)) and (r['status']=='ok')!=(base[d]['status']=='ok')])
if __name__=='__main__':
    for profile in ('high','x3'):
        orig=load('fijn111',profile)
        base=load('keep116',profile)
        assert orig=={d:{k:v for k,v in r.items() if k!='side'} for d,r in base.items()}
        for name in sys.argv[1:] or ['skip116']:
            compare(base,load(name,profile))
