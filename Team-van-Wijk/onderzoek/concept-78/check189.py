"""Paired comparison; repeated starts are not independent trials."""
from datetime import date,timedelta
from collections import defaultdict,Counter
from statistics import mean
from pathlib import Path
import json

def rows(stage,mode):
    version=189 if mode=='pause' else 186
    file=Path(f'run{version}-{mode}-{stage}-{cost}.jsonl')
    if mode=='control':
        ref=dict(main='keten135',shift='shiftketen135',keep='behoud136')[stage]
        assert file.read_bytes()==Path(f'{ref}-{cost}.jsonl').read_bytes()
    return [json.loads(x) for x in file.read_text().splitlines()]

for cost in ['high','x3']:
    for stage in ['main','shift']:
        for mode in ['control','pause']:
            data=rows(stage,mode)
            assert [x['y'] for x in data]==[2023,2024,2025,2026]
            assert all(len(x['rows'])==61 and x['challenge']['maxRisico']<=.90 and x['challenge']['over']==0 and x['shift']==(stage=='shift') for x in data)
            assert all(x['hours']==data[0]['hours'] and not x['feed']['single'] and not x['feed']['merged'] for x in data)
            assert all(h['mismatch']==h['overlap']==0 for h in data[0]['hours'])
            if stage=='main' and mode=='pause':print('feed',data[0]['hours'],data[0]['feed'])
            events={v['date']:v for x in data for v in x['rows']}
            assert len(events)==244
            wins={k for k,v in events.items() if v['status']=='ok'}
            assert all(4<=events[k]['first']<=events[k]['both']-4<=86 for k in wins)
            assert len(wins)==sum(x['ok'] for x in data)
            if mode=='control':ref=wins;dates=set(events)
            assert dates==events.keys()
            if mode=='pause':
                print('shorter/same/longer vs control',dict(Counter((events[k]['both']>old[k]['both'])-(events[k]['both']<old[k]['both']) for k in wins&ref)))
            if mode=='control':old=events;controls={}
            print(cost,stage,mode,[x['ok'] for x in data],len(wins),'new/lost',len(wins-ref),len(ref-wins),dict(Counter(v['status'] for v in events.values())))
            print('plan/stop/day/total',*[max(x['challenge'][k] for x in data) for k in ['maxRisico','maxFill','dag','totaal']])
            # Fixed greedy subsample, not a confidence interval.
            spaced=[];next_day=date.min
            for start in sorted(events):
                dt=date.fromisoformat(start)
                if dt>=next_day:
                    spaced.append(start)
                    next_day=dt+timedelta(days=90)
            print('disjoint 90d',len(spaced),len(wins.intersection(spaced)))
            if stage!='main':continue
            print('annual', [x['rendement'] for x in data])
            after=[date.fromisoformat(k)+timedelta(days=events[k]['both']) for k in wins]
            for follow in rows('keep',mode):
                n=follow['horizon'];span=timedelta(days=n)
                starts=sorted(set(k for k in after if k+span<=date(2026,12,19)))
                assert starts==[date.fromisoformat(v['start']) for v in follow['rows']]
                assert follow['passed']==len(wins) and follow['s']['maxRisico']<=.4 and not follow['s']['over']
                assert follow['failed']==sum('fail' in v for v in follow['rows'])
                assert follow['s']['maxRisico']<=.4 and not follow['s']['over']
                key=n,follow['buffer']
                accounts={v['start']:v for v in follow['rows']}
                if mode=='control': controls[key]=accounts
                if mode=='pause' and key==(365,0):
                    same=controls[key].keys() & accounts.keys()
                    assert same
                    print('matched years',len(same),'losses old/new',*[sum('fail' in a[k] for k in same) for a in (controls[key],accounts)])
                    paired=defaultdict(list)
                    for k in sorted(same):
                        oldm=controls[key][k]['months'];newm=accounts[k]['months']
                        for m in oldm.keys()&newm.keys():paired[m].append(newm[m]-oldm[m])
                    print('matched months',len(paired),'mean delta pp',round(mean(mean(v) for v in paired.values()),5))
                months=defaultdict(list);end=date.min;distinct=0
                for k,v in zip(starts,follow['rows']):
                    if k>=end:distinct+=1;end=k+span
                    for m,z in v['months'].items():months[m].append(z)
                means={m:mean(a) for m,a in sorted(months.items())}
                vals=list(means.values())
                print('days/buffer',n,follow['buffer'],'unique/nonoverlap/failed/paid',len(starts),distinct,follow['failed'],follow['withdrawals'],'months/avg/red/5+',len(vals),round(mean(vals),4),sum(v<0 for v in vals),sum(v>=5 for v in vals))
                if n==365 and follow['buffer']==0:print('monthly', {m:round(v,4) for m,v in means.items()})
