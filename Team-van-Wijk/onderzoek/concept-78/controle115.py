"""Vervolg na fijn111. Geef elke volledige kalendermaand hetzelfde gewicht."""
from collections import defaultdict
from datetime import date,timedelta
from pathlib import Path
from statistics import median,mean
import json
import sys
stopRisk=sys.argv[1:]==['learn162','stopRisk']
learn=stopRisk or sys.argv[1:]==['learn162']
pair=learn or sys.argv[1:]==['context151']
candidate=pair or sys.argv[1:]==['keten135']
source,results=('keten135','behoud136') if candidate else ('fijn111','behoud115')

if stopRisk:source,results='learn162','behoud165'
elif learn:source,results='learn162','behoud163'
elif pair:source,results='context151','behoud155'

def read(name,profile):
    return [json.loads(s) for s in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]

for profile in ('high','x3'):
    starts=[date.fromisoformat(r['date'])+timedelta(days=r['both'])
            for y in read(source,profile) if not pair or y['kind']==('stopRisk' if stopRisk else 'both' if learn else 'pair') for r in y['rows'] if r['status']=='ok']
    runs=read(results,profile)
    assert [(x['horizon'],x['buffer']) for x in runs]==[(n,b) for n in (90,365) for b in (0,2,None)]
    for x in runs:
        if stopRisk:assert x['filter162']=='stopRisk'
        assert x['source']==source and x['passed']==len(starts) and x['cost']==profile
        n=x['horizon']
        span=timedelta(days=n)
        dates=[d for d in starts if d+span<=date(2026,12,19)]
        assert x['late']==len(starts)-len(dates)
        assert sorted(set(dates))==[date.fromisoformat(r['start']) for r in x['rows']]
        if candidate:
            old=next(r for r in read('behoud136' if pair else 'behoud115',profile) if r['horizon']==n and r['buffer']==x['buffer'])
            earlier={r['start']:r for r in old['rows']}
            matched=[r for r in x['rows'] if r['start'] in earlier]
            assert all(r==earlier[r['start']] for r in matched)
            print('Gedeelde vervolgdatums',len(matched))
        s=x['s']
        assert s['maxRisico']<=.4 and s['over']==0
        monthly=defaultdict(list)
        stop=date.min
        disjoint=0
        for row in x['rows']:
            dt=date.fromisoformat(row['start'])
            if dt>=stop:
                stop=dt+span
                disjoint+=1
            if 'fail' not in row:
                assert len(row['net'])==n//30
            if not x['payout']:
                assert row['paid']==0
            for month,v in row['months'].items():
                begin=date.fromisoformat(month+'-01')
                finish=(begin+timedelta(days=32)).replace(day=1)
                assert dt<=begin<finish<=dt+span
                monthly[month].append(v)
        ms={k:mean(v) for k,v in sorted(monthly.items())}
        assert len(ms)==x['distinct']
        print(profile,n,x['buffer'],'te laat',x['late'],'uniek',len(x['rows']),'disjunct',disjoint,
              'uitval',x['failed'],'min',x['full']['negative'],'opname',x['withdrawals'],
              'tot stop',s['maxFill'],'dag',s['dag'],'totaal',s['totaal'])
        print('maanden',len(ms),'mediaan',round(median(ms.values()),4),'verlies',sum(v<0 for v in ms.values()),
              'vanaf 5',sum(v>=5 for v in ms.values()))
        if n==365 and x['buffer']==0:
            print('Per maand na kosten, voor winstdeling', {k:round(v,3) for k,v in ms.items()})
