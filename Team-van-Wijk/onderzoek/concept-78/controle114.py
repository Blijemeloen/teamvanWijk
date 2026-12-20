"""Gevoeligheid bij verschoven start, tel ook verschillende faseovergangen."""
from datetime import date,timedelta
from collections import Counter
import json
from pathlib import Path
from controle113 import compare

def load(name,profile):
    data=[json.loads(line) for line in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]
    shifted='114' in name
    assert len(data)==4
    for x in data:
        assert x['shift']==shifted and x['cost']==profile and x['mode']=='stil'
        assert len(x['rows'])==61 and x['ok']==sum(r['status']=='ok' for r in x['rows'])
        assert x['challenge']['maxRisico']<=.9 and not x['challenge']['over']
    return {r['date']:r for x in data for r in x['rows']}

def transitions(a,b):
    changed=Counter()
    all_dates=set()
    touched=set()
    for d,r in b.items():
        if 'first' not in r:
            continue
        day=(date.fromisoformat(d)+timedelta(days=r['first'])).isoformat()
        all_dates.add(day)
        if r['restart']:
            touched.add(day)
        if r['status']!=a[d]['status']:
            assert r['restart']
            changed[(day,'+' if r['status']=='ok' else '-',tuple(r['restart']))]+=1
    print('Verschillende startdagen fase 2',len(all_dates),'met aangepaste instap',len(touched),'verschillen',changed)
    return all_dates,touched
if __name__=='__main__':
    compare('normal114','restart114')
    for profile in ('high','x3'):
        a,b,c,d=[load(n,profile) for n in ('fijn111','door113','normal114','restart114')]
        assert a.keys()==b.keys() and c.keys()==d.keys() and not a.keys()&c.keys()
        for start,r in c.items():
            dt=date.fromisoformat(start)
            assert any((dt+timedelta(days=k)).isoformat() in a for k in (-2,1))
        print(profile)
        base,hits=transitions(a,b)
        alt,more=transitions(c,d)
        print('Gedeelde dagen',len(base&alt),'gedeeld met aangepaste instap',len(hits&more))
        for sample in (a,c):
            print('Maximaal met vier resterende dagen',sum(r.get('first',91)<=86 for r in sample.values()))
            for y in range(2023,2027):
                group=[r for k,r in sample.items() if k.startswith(str(y))]
                print(y,'fase 1 gehaald',sum('first' in r for r in group),
                      'dagen over bij fase 2 tijd',sorted(90-r['first'] for r in group if r['status']=='fase2-tijd'))
