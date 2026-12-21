"""Vaste fase 2 en verschoven roosters. Tel ook snelle fases en afzonderlijke vensters."""
from collections import Counter
import json
from pathlib import Path
from datetime import date,datetime,timezone
from controle116 import load,compare
import sys
def verify(name,cost):
    prior=None
    shared=None
    for prefix in ('','shift'):
        base,trial=[load(prefix+n,cost) for n in ('keten135',name)]
        compare(base,trial)
        source=[json.loads(line) for line in Path(prefix+name+'-'+cost+'.jsonl').read_text().splitlines()]
        assert all(x['combined'] and x['shift']==bool(prefix) and x['annualPhase']['mode']==x['earlyRule'] for x in source)
        annual=[x['annualPhase'] for x in source]
        if prior is not None:assert annual==prior
        prior=annual
        instants=set()
        chosen=[]
        for d,r in sorted(trial.items()):
            if not chosen or (date.fromisoformat(d)-date.fromisoformat(chosen[-1])).days>=90:
                chosen.append(d)
            if r.get('first')==base[d].get('first'):
                assert r.get('both')==base[d].get('both') and r['status']==base[d]['status']
            if 'both' in r:assert 4<=r['first']<=r['both']-4<=86
            assert len(r['side']['times'])==r['side']['edits']
            for t in r['side']['times']:
                dt=datetime.fromtimestamp(t/1000,tz=timezone.utc).date()
                assert 0<=(dt-date.fromisoformat(d)).days<10
                instants.add(t)
        for group in (base,trial):
            print('fase 1 binnen 30/60/86',*[sum(r.get('first',91)<=k for r in group.values()) for k in (30,60,86)],
                  'beide zonder overlap',sum(group[d]['status']=='ok' for d in chosen),'van',len(chosen))
        print('verschillende ordertijden',len(instants))
        changes={(date.fromisoformat(d).toordinal()+r['first'],r['status']=='ok')
                 for d,r in trial.items() if 'first' in r and (r['status']=='ok')!=(base[d]['status']=='ok')}
        if shared is not None:print('gedeelde overgangen',Counter(w for t,w in shared&changes))
        shared=changes
if __name__=='__main__':
    for name in sys.argv[1:] or ['richting138']:
        for profile in ('high','x3'):verify(name,profile)
