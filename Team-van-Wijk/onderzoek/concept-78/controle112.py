from vergelijk99 import read, Counter
import json
from pathlib import Path
for profile in ('high','x3'):
    base=read('fijn111',profile)['stil']
    sample=read('extra112',profile)['stil']
    assert sample.keys()==base.keys()
    print(Counter((base[d]['status'],r['status']) for d,r in sample.items()))
    for line in Path('extra112-'+profile+'.jsonl').read_text().splitlines():
        x=json.loads(line)
        s=x['challenge']
        print(x['y'],'over',s['over'],'dag',s['dag'],'totaal',s['totaal'])
        for tag in ('T','B'):
            adds=[a for r in x['rows'] for a in r['adds'] if a['tag']==tag]
            if adds:
                assert min(a['margin'] for a in adds)>=0
                print(tag,len(adds),round(sum(a['net'] for a in adds)/len(adds),4))
