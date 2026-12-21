"""Bijdrage per start en per transactie, inclusief de eindwaarde van open posities."""
import json
from pathlib import Path
from statistics import median,mean
def rows(name,cost):
    return [json.loads(line) for line in Path(name+'-'+cost+'.jsonl').read_text().splitlines()]
for c in ['high','x3']:
    for shifted,name in [(False,'keten135'),(True,'shiftketen135')]:
        ref={r['date']:r for x in rows(name,c) for r in x['rows']}
        data=[r for x in rows('vroeg137',c) if x['shift']==shifted for r in x['rows']]
        assert len(data)==len(ref)==244 and {r['date'] for r in data}==ref.keys()
        for r in data:
            assert all(ref[r['date']].get(k)==r.get(k) for k in ('first','status'))
            assert abs(sum(g['net'] for g in r['groups'].values())-r['net'])<1e-5
        for group,subset in [('snel',[r for r in data if r.get('first',91)<=30]),
                             ('later',[r for r in data if 30<r.get('first',91)<=90]),
                             ('tijd',[r for r in data if 'first' not in r]),('alle',data)]:
            print(c,name,group,len(subset),'mediaan',round(median(r['net'] for r in subset),3),
                  'negatief',sum(r['net']<0 for r in subset))
            for k in ['Aplus','Amin','AplusT','AminT','T','B']:
                cells=[r['groups'][k] for r in subset if k in r['groups']]
                n=sum(g['n'] for g in cells)
                net=sum(g['net'] for g in cells)
                if n:print(k,n,round(net/len(subset),3),round(net/n,3))
