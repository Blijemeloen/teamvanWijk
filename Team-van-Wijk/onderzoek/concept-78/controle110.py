from vergelijk99 import read, Counter
import json
from pathlib import Path
for profile in ('high','x3'):
    prev=read('uren109',profile)['stil']
    for name in ('dedup110','align110'):
        cur=read(name,profile)['stil']
        assert cur.keys()==prev.keys()
        print(name,Counter((prev[d]['status'],r['status']) for d,r in cur.items()))
        print('Verschil aantal dagen eerste of beide fases',
              sum((r.get('first'),r.get('both'))!=(prev[d].get('first'),prev[d].get('both')) for d,r in cur.items()))
        years=[json.loads(line) for line in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]
        for x in years:
            assert x['feed']['dropped']==1 and all(h['overlap']==0 for h in x['hours'])
            assert x['challenge']['maxRisico']<=.9 and x['jaar']['maxRisico']<=.9
        print(years[0]['feed'],years[0]['hours'])
        prev=cur
