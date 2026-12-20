"""Ronde 84. Dagen over na de verplichte overstap naar de volgende dag."""
from pathlib import Path
from statistics import median
from collections import Counter
import json

for cost in ('high','x3'):
    data=[json.loads(line) for line in Path('tempo84-'+cost+'.jsonl').read_text().splitlines()]
    assert [d['y'] for d in data]==list(range(2023,2027))
    for mode in ('base','variant'):
        rows=[r for d in data for r in d[mode]['rows']]
        assert len(rows)==244
        print(cost,mode,Counter(r['status'] for r in rows))
        print('per jaar',[sum(r['status']=='ok' for r in d[mode]['rows']) for d in data])
        print('max risico',max(d[mode]['s']['maxRisico'] for d in data))
        for status in ('ok','fase2-tijd'):
            left=[r['left'] for r in rows if r['status']==status]
            print(status,'mediaan over',median(left),'minder dan 30',sum(t<30 for t in left))
        peaks=[r['peak'] for r in rows if r['status']=='fase1-tijd']
        print('piek fase 1 mediaan',median(peaks),'onder 5',sum(p<5 for p in peaks))
    print(Counter((a['status'],b['status']) for d in data for a,b in zip(d['base']['rows'],d['variant']['rows'])))
    assert all(d['variant']['adjusted']>0 for d in data)
