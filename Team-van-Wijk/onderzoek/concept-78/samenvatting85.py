from pathlib import Path
from collections import Counter
import json

for profile in ('high','x3'):
    data=[json.loads(line) for line in Path('bijdrage85-'+profile+'.jsonl').read_text().splitlines()]
    assert len(data)==488
    for days in (14,90):
        for group in ('laag','hoog','fase2-tijd','ok'):
            rows=[r for r in data if r['group']==group and r['days']==days]
            totals={}
            for r in rows:
                for key,val in r['tags'].items():
                    totals.setdefault(key,Counter()).update(val)
            print(profile,days,group,len(rows),{k:(round(v['n']/len(rows),2),round(v['net']/len(rows),2),round(v['net']/v['n'],3)) for k,v in sorted(totals.items())})
