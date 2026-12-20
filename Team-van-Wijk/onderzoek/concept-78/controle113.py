"""Gepaarde starts, met expliciete controle van de fasegrens."""
from vergelijk99 import read, Counter
import json
from pathlib import Path
import sys
def compare(base,trial):
    for profile in ('high','x3'):
        a,b=[read(n,profile)['stil'] for n in (base,trial)]
        assert a.keys()==b.keys()
        paired=Counter()
        hits=Counter()
        available=Counter()
        for d,r in b.items():
            ref=a[d]
            assert r.get('first')==ref.get('first')
            assert r['blocked']==ref['blocked']
            if 'first' not in r:
                assert r==ref
                continue
            tags=''.join(sorted(r['restart']))
            available[''.join(sorted(r['levels']))]+=1
            if tags:
                hits[tags]+=1
                paired[ref['status'],r['status']]+=1
            else:
                assert r['status']==ref['status'] and r.get('both')==ref.get('both')
        print('Overdracht',available,'eerder ingestapt',hits,'uitkomst',paired)
        for line in Path(trial+'-'+profile+'.jsonl').read_text().splitlines():
            x=json.loads(line)
            s=x['challenge']
            assert x['restart'] and not x['extend'] and s['maxRisico']<=.9
            print(x['y'],'risico',s['maxRisico'],'over',s['over'],'dag',s['dag'],'totaal',s['totaal'])
if __name__=='__main__':
    compare(*(sys.argv[1:] or ['fijn111','door113']))
