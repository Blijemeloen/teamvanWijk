"""Eén stem per kalendermaand en maximale telling van disjuncte vensters."""
from datetime import date,timedelta
from statistics import median,mean
from collections import defaultdict
import json
from pathlib import Path
for profile in ('high','x3'):
    data=[json.loads(line) for line in Path('behoud107-'+profile+'.jsonl').read_text().splitlines()]
    assert len(data)==6
    seen={}
    for x in data:
        n=x['horizon']
        starts=[r['start'] for r in x['rows']]
        assert starts==sorted(set(starts))==seen.setdefault(n,starts)
        after=date.min
        disjoint=0
        monthly=defaultdict(list)
        for row in x['rows']:
            dt=date.fromisoformat(row['start'])
            if dt>=after:
                after=dt+timedelta(days=n)
                disjoint+=1
            for key,net in row['months'].items():
                monthly[key].append(net)
        assert len(monthly)==x['distinct']
        results=[mean(v) for v in monthly.values()]
        print(profile,n,x['buffer'],disjoint,len(results),round(median(results),3),
              sum(v<0 for v in results),sum(v>=5 for v in results))
