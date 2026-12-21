"""Achteraf uitsplitsen van twee geteste faseovergangen bij dezelfde deadline."""
from datetime import date
from statistics import mean,median
from collections import Counter
import json
from pathlib import Path
for cost in ('high','x3'):
    data=[json.loads(line) for line in Path('gemist130-'+cost+'.jsonl').read_text().splitlines()]
    assert [x['y'] for x in data]==list(range(2023,2027))
    rows=[r for x in data for r in x['rows']]
    for r in rows:
        a,b=r['early'],r['late']
        assert (date.fromisoformat(b['start'])-date.fromisoformat(a['start'])).days==r['delta']>0
        assert not any(b['before'].values())
        for s in (a,b):
            assert abs(sum(s['before'].values())+sum(s['after'].values())-s['net'])<1e-6
    print(cost,'alle paren',Counter((r['early']['ok'],r['late']['ok']) for r in rows))
    for group in ('alle','eerder geslaagd','later geslaagd','referentie eerder geslaagd'):
        sample=[r for r in rows if group=='alle' or
            (group=='later geslaagd' and not r['early']['ok'] and r['late']['ok']) or
            (group.endswith('eerder geslaagd') and r['early']['ok'] and not r['late']['ok']
             and (group=='eerder geslaagd' or r['referenceFirst']))]
        if not sample:continue
        early=[r['early'] for r in sample]
        print(group,len(sample),'unieke paren',len({(r['early']['start'],r['late']['start']) for r in sample}),
              'mediaan voorsprong',median(r['delta'] for r in sample),
              'voor bij overgang',sum(a['atCut']>0 for a in early),
              'al doelwaarde',sum(a['atCut']>=5 for a in early),
              'netto positief voor eerdere orders',sum(sum(a['before'].values())>0 for a in early),
              {k:round(mean(a['before'][k] for a in early),3) for k in 'ATB'})
        if group.startswith('referentie'):
            for r in sample:
                print(r['date'],r['delta'],round(r['early']['atCut'],2),[round(r['early']['before'][k],2) for k in 'ATB'])
