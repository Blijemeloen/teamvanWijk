"""Paired comparison; repeated starts are not independent trials."""
from datetime import date,timedelta
from collections import defaultdict,Counter
from statistics import mean
from pathlib import Path
import json

def rows(stage,mode):
    version={'half':191,'control':186,'prior':190}[mode]
    file=Path(f'run{version}-{"half" if mode=="prior" else mode}-{stage}-{cost}.jsonl')
    if mode=='control':
        ref=dict(main='keten135',shift='shiftketen135',keep='behoud136')[stage]
        assert file.read_bytes()==Path(f'{ref}-{cost}.jsonl').read_bytes()
    return [json.loads(x) for x in file.read_text().splitlines()]

for cost in ['high','x3']:
    for stage in ['main','shift']:
        for mode in ['control','half']:
            data=rows(stage,mode)
            assert [x['y'] for x in data]==[2023,2024,2025,2026]
            assert all(len(x['rows'])==61 and x['challenge']['maxRisico']<=.90 and x['challenge']['over']==0 and x['shift']==(stage=='shift') for x in data)
            assert all(x['hours']==data[0]['hours'] and not x['feed']['single'] and not x['feed']['merged'] for x in data)
            assert all(h['mismatch']==h['overlap']==0 for h in data[0]['hours'])
            if stage=='main' and mode=='half':print('feed',data[0]['hours'],data[0]['feed'])
            events={v['date']:v for x in data for v in x['rows']}
            assert len(events)==244
            wins={k for k,v in events.items() if v['status']=='ok'}
            assert all(4<=events[k]['first']<=events[k]['both']-4<=86 for k in wins)
            assert len(wins)==sum(x['ok'] for x in data)
            if mode=='control':ref=wins;dates=set(events)
            assert dates==events.keys()
            if mode=='half':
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
                if mode=='half' and key==(365,0):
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

from statistics import median
for mode,cost in [('base','high'),('half','high'),('half','x3')]:
    gaps=json.loads(Path(f'gaps191-{mode}-{cost}.json').read_text())
    if mode=='base':
        assert [x[:5] for x in gaps]==json.loads(Path('gaps190-half-high.json').read_text())
    long=[x for x in gaps if x[4]>=7]
    print(mode,cost,'longest',max(x[4] for x in gaps),'week gaps with crossings',sum(x[5]>0 for x in long),'days',sum(x[5] for x in long),'of',sum(x[4] for x in long))
    rows191=[r for line in rows('main','prior' if mode=='base' else mode) for r in line['rows']]
    expected=[]
    for r in rows191:
        expected.append((10,'first' in r))
        if 'first' in r and r['first']<90:
            expected.append((5,r['status']=='ok'))
    assert expected==[(t,w) for t,w,*_ in gaps]
    for target,ok in sorted(set(expected)):
        a=[(n,d,g) for t,w,n,d,g,c in gaps if (t,w)==(target,ok)]
        assert all(0<=g<=n-d and (not ok or d>=4) for n,d,g in a)
        print(mode,cost,target,ok,len(a),'median span/active/longest',*[median(x) for x in zip(*a)],
              'under4',sum(d<4 for n,d,g in a),'week gap',sum(g>=7 for n,d,g in a))

for cost in ['high','x3']:
    for stage in ['main','shift']:
        def outcomes(mode):
            return {r['date']:r['status'] for line in rows(stage,mode) for r in line['rows']}
        old,new=outcomes('prior'),outcomes('half')
        assert old.keys()==new.keys() and len(old)==244
        print('190 to 191',cost,stage,dict(Counter((old[k],new[k]) for k in old)))
    for old,new in zip(rows('keep','prior'),rows('keep','half'),strict=True):
        assert (old['horizon'],old['buffer'])==(new['horizon'],new['buffer'])
        if new['horizon']==365 and new['buffer']==0:
            def monthly_by_start(data):
                return {r['start']:r['months'] for r in data['rows']}
            a,b=map(monthly_by_start,(old,new))
            delta=defaultdict(list)
            for k in sorted(a.keys()&b.keys()):
                for m in sorted(a[k].keys()&b[k].keys()):
                    delta[m].append(b[k][m]-a[k][m])
            print('190 to 191',cost,'shared year starts',len(a.keys()&b.keys()),'months',len(delta),'delta pp',round(mean(mean(x) for x in delta.values()),6))
