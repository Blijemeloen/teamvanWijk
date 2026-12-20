from vergelijk99 import read, Counter
import json
from pathlib import Path
for profile in ('high','x3'):
    ref=read('stil103',profile)['stil']
    sample=read('uren109',profile)['stil']
    assert sample.keys()==ref.keys()
    print(Counter((ref[d]['status'],r['status']) for d,r in sample.items()))
    print('Andere duur fase 1',sum(ref[d].get('first')!=r.get('first') for d,r in sample.items()))
    years=[json.loads(line) for line in Path('uren109-'+profile+'.jsonl').read_text().splitlines()]
    print(years[0]['hours'])
    for row in years:
        assert row['hours']==years[0]['hours']
        print(row['y'],row['challenge'].get('clockExpired',0),row['jaar']['maxFill'])
