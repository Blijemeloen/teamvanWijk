"""Verschoven datums zijn gevoeligheidsproeven, geen nieuwe marktgeschiedenis."""
from datetime import date,timedelta
from pathlib import Path
import json

def get(name,cost,shift):
    data=[json.loads(line) for line in Path(name+'-'+cost+'.jsonl').read_text().splitlines()]
    assert len(data)==4 and all(x['cost']==cost and x['shift']==shift for x in data)
    return {r['date']:r for x in data for r in x['rows']}

def times(rows):
    return {p['t'] for r in rows.values() for p in r['side']['fills']}

def differences(a,b):
    assert a.keys()==b.keys()
    for d,r in b.items():
        prev=a[d]
        if (prev['status']=='ok')!=(r['status']=='ok'):
            print(d,prev['status'],r['status'],'fase 1 dagen',prev.get('first'),r.get('first'),
                  'instappen',[str(date(1970,1,1)+timedelta(days=p['t']//86400000)) for p in r['side']['fills']])
for cost in ('high','x3'):
    a,b=get('keep116',cost,False),get('midden118',cost,False)
    c,d=get('normal114',cost,True),get('schuif119',cost,True)
    assert not a.keys()&c.keys() and len(a)==len(c)==244
    for i,(before,after) in enumerate(zip(sorted(a),sorted(c))):
        assert (date.fromisoformat(after)-date.fromisoformat(before)).days==(-1 if i%61==60 else 2)
    print(cost,'uniek gewoon, verschoven, gedeeld',len(times(b)),len(times(d)),len(times(b)&times(d)))
    differences(a,b)
    differences(c,d)
