from vergelijk99 import read, Counter
import json
from pathlib import Path
for profile in ('high','x3'):
    cur=read('fijn111',profile)['stil']
    for name in ('dedup110','align110'):
        prev=read(name,profile)['stil']
        assert cur.keys()==prev.keys()
        print(name,Counter((prev[d]['status'],r['status']) for d,r in cur.items()))
        assert all(r==prev[d] for d,r in cur.items() if d>='2025-01-01')
    for line in Path('fijn111-'+profile+'.jsonl').read_text().splitlines():
        x=json.loads(line)
        assert not any(h['overlap'] for h in x['hours'])
        assert x['feed']['single']==x['feed']['merged']==0
        print(x['y'],x['challenge']['maxRisico'],x['challenge']['dag'],x['jaar']['maxFill'])
