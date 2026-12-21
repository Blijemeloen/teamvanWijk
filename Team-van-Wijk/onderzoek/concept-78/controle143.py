"""Controleer de uitval bij het missen van één instap per geslaagde challenge."""
import json
from collections import Counter
from pathlib import Path
from datetime import date, datetime, timezone

def read(name,profile):
    return [json.loads(x) for x in Path(f'{name}-{profile}.jsonl').read_text().splitlines()]

for cost in ('high','x3'):
    for prefix in ('','shift'):
        trials=read(prefix+'weg143',cost)
        refs=read(prefix+'keten135',cost)
        assert [x['y'] for x in trials]==list(range(2023,2027))
        rows=[]
        for a,b in zip(trials,refs,strict=True):
            assert b['y']==a['y'] and a['cost']==cost and a['shift']==bool(prefix)
            assert a['plan']<=.8 and a['fill']<=.90
            passed=[r for r in b['rows'] if r['status']=='ok']
            for r,s in zip(a['results'],passed,strict=True):
                assert all(r[k]==s[k] for k in ('date','both','first'))
                assert [v['target'] for v in r['tests']]==[10,5]
                for i,v in enumerate(r['tests']):
                    day=datetime.fromtimestamp(v['time']/1000,tz=timezone.utc).date()
                    index=(day-date.fromisoformat(r['date'])).days+1
                    assert (r['first']<index<=r['both'] if i else 1<=index<=r['first'])
                    assert v['net']>0 and v['d'] in (-1,1) and v['tag'] in ('A','T','B')
                    if i:assert v['first']==r['first']
                    if v['status']=='ok':assert 4<=v['first']<=v['both']-4<=86
                    else:assert 'both' not in v
            rows.extend(a['results'])
        print(prefix or 'gewoon',cost,len(rows),'beide afzonderlijke proeven overleefd',
              sum(all(v['status']=='ok' for v in r['tests']) for r in rows),'max',max(a['fill'] for a in trials))
        for i in (0,1):
            values=[r['tests'][i] for r in rows]
            lost=[v for v in values if v['status']!='ok']
            keys=Counter((v['time'],v['tag'],v['d']) for v in lost)
            print('fase',i+1,Counter(v['status'] for v in values),Counter(v['tag'] for v in lost),
                  'instappen',len(keys),'max gedeeld',max(keys.values(),default=0),
                  'per jaar',[sum(r['tests'][i]['status']!='ok' for r in a['results']) for a in trials])
