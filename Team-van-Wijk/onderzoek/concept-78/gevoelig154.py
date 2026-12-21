"""Verwijder per ingreeptijd alle geraakte starts uit beide groepen, zonder hersimulatie."""
from collections import defaultdict
from controle147 import load
for cost in ('high','x3'):
    for prefix in ('','shift'):
        base={r['date']:r['status']=='ok' for x in load(prefix+'keten135',cost) for r in x['rows']}
        pair={r['date']:r for x in load(prefix+'context151',cost) if x['kind']=='pair' for r in x['rows']}
        assert len(base)==244 and base.keys()==pair.keys()
        touched=defaultdict(set)
        delta={}
        for day,row in pair.items():
            delta[day]=int(row['status']=='ok')-int(base[day])
            for t in row['side']['times']:touched[t].add(day)
        total=sum(delta.values())
        outcomes=[total-sum(delta[d] for d in dates) for dates in touched.values()]
        print(cost,prefix or 'orig','verschil',total,'momenten',len(touched),
              'max weggelaten',max(map(len,touched.values())),'bereik verschil',min(outcomes),max(outcomes),
              'zonder voordeel',sum(n<=0 for n in outcomes))
