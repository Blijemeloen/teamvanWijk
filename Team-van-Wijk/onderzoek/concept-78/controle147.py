"""Vergelijk de extra bronnen met dezelfde startdatums en dezelfde fase 2."""
import json
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone, date
import sys

def load(name,cost):
    return [json.loads(l) for l in Path(name+'-'+cost+'.jsonl').read_text().splitlines()]

def verify(name='data147'):
    kinds={'flat164':['flat'],'learn162':['negative','stopRisk','both'],'netto159':['centered','edge','aligned'],'inzicht156':['sweep','vote','confirm'],'crypto154':['lag','persistent','eth'],'context151':['fed','jobs','inflation','btc','pair'],'data147':['plain','ticks','dollar','real','calm'],'lag147':['dollar','real','calm'],
           'london149':['range','active','flow']
           }[name]
    annual={}
    for cost in ('high','x3'):
        for prefix in ('','shift'):
            baseline=load(prefix+'keten135',cost)
            raw=load(prefix+name,cost)
            assert len(raw)==4*len(kinds)
            for k in kinds:
                src=[x for x in raw if x['kind']==k]
                assert [x['y'] for x in src]==[2023,2024,2025,2026]
                stats=Counter()
                moments=set()
                chosen=[]
                for b,x in zip(baseline,src,strict=True):
                    assert x['cost']==cost and x['shift']==bool(prefix) and x['combined']
                    assert x['extraDays']==(3 if name=='lag147' else 0)
                    assert x['feed']==b['feed'] and x['hours']==b['hours']
                    assert x['rendement']==b['rendement']
                    assert x['annualPhase']['mode']==k and x['ok']==sum(r['status']=='ok' for r in x['rows'])
                    for s in (x['challenge'],x['annualPhase']):
                        assert not s['over'] and s.get('plan',s.get('maxRisico'))<=.800001
                    assert len(x['rows'])==61
                    for a,r in zip(b['rows'],x['rows'],strict=True):
                        assert a['date']==r['date']
                        dt=date.fromisoformat(r['date'])
                        if not chosen or (dt-chosen[-1]).days>=90:
                            chosen.append(dt)
                            stats['disjoint']+=r['status']=='ok'
                        if 'both' in r:assert 4<=r['first']<=r['both']-4<=86
                        if r.get('first')==a.get('first'):
                            for f in ('status','both','earlyGoal','wait'):assert a.get(f)==r.get(f)
                        side=r['side']
                        for key in ('seen','missing','edits','fills'):
                            stats[key]+=side.get(key,0)
                        assert len(side['times'])==side['edits']<=side['seen']
                        if name=='london149':assert side['fills']<=side['edits']
                        if not side['edits']:assert a=={key:v for key,v in r.items() if key!='side'}
                        for t in side['times']:
                            assert 0<=(datetime.fromtimestamp(t/1000,timezone.utc).date()-dt).days<r.get('first',90)
                            moments.add(t)
                        stats[r['status']]+=1
                        stats['first']+='first' in r
                        if (r['status']=='ok')!=(a['status']=='ok'):
                            stats['plus' if r['status']=='ok' else 'minus']+=1
                assert len(chosen)==15
                assert stats['ok']==sum(x['ok'] for x in baseline)+stats['plus']-stats['minus']
                yr=[x['annualPhase'] for x in src]
                if prefix:assert annual[cost,k]==yr
                annual[cost,k]=yr
                print(cost,prefix or 'orig',k,[x['ok'] for x in src],
                      ' '.join(f'{key}={stats[key]}' for key in ('ok','first','plus','minus','disjoint','fase1-tijd','fase2-tijd','edits','seen','missing')),
                      *(['instappen',stats['fills']] if name=='london149' else []),'uniek',len(moments),'stop',max(x['challenge']['maxFill'] for x in src),
                      'uitval',244-sum(stats[key] for key in ('ok','fase1-tijd','fase2-tijd')),
                      'jaar',[round(a['net'],2) if isinstance(a['net'],float) else a['net'] for a in yr])
if __name__=='__main__':verify(*sys.argv[1:])
