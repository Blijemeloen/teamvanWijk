"""Kijk terug op de eerste instapdagen. De uitkomst wordt nooit aan het handelssignaal gegeven."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean,median
from datetime import date,timedelta
import json

def read(name,profile):
    data=[json.loads(line) for line in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]
    assert [x['y'] for x in data]==list(range(2023,2027))
    rows={r['date']:r for x in data for r in x['rows']}
    assert len(rows)==244
    for x in data:
        assert x['cost']==profile and x['ok']==sum(r['status']=='ok' for r in x['rows'])
        assert x['s']['maxRisico']<=.9 and not x['s']['over']
    for d,r in rows.items():
        if 'start' not in r:
            assert r['status']=='fase1-tijd'
            continue
        assert date.fromisoformat(d)+timedelta(days=r['first'])==date.fromisoformat(r['start'])
        assert r['left']==90-r['first']
        days=[m['day'] for m in r['early']]
        assert days==sorted(set(days)) and all(0<i<=r['left'] for i in days)
        if r['status']=='ok':
            assert len(days)==4 and days[-1]<=r['duration']<=r['left']
            assert r['first']+r['duration']==r['both']
    print(name,profile,[x['ok'] for x in data],Counter(r['status'] for r in rows.values()))
    print('Fase 2 plan, tot stop, dag, totaal',*[max(x['s'][k] for x in data) for k in ('maxRisico','maxFill','dag','totaal')])
    return rows

def report(rows):
    # Identieke tijd tot de deadline, alleen groepen met beide uitkomsten.
    strata=defaultdict(list)
    unique={}
    for r in rows.values():
        if 'start' not in r:continue
        strata[r['left']].append(r)
        if r['left']>=30:
            ok=r.get('duration',99)<=30
            prev=unique.setdefault(r['start'],(ok,r['early']))
            assert prev==(ok,r['early'])
    matched=[v for v in strata.values() if len({r['status'] for r in v})==2]
    print('Gelijke resterende tijd',len(matched),'groepen',sum(map(len,matched)),'starts')
    for day in (1,2,4):
        for win in (True,False):
            group=[[r['early'][day-1] for r in v if (r['status']=='ok')==win and len(r['early'])>=day] for v in matched]
            both=[i for i,v in enumerate(matched) if len({r['status'] for r in v if len(r['early'])>=day})==2]
            if both:
                print(day,win,len(both),{k:round(mean(mean(p[k] for p in group[i]) for i in both),3) for k in ['equity','A','T','B']})
    print('Volledige 30 dagen, unieke starts',len(unique),Counter(w for w,_ in unique.values()))
    for day in (1,2,4):
        for w in (True,False):
            samples=[v[day-1] for win,v in unique.values() if win==w and len(v)>=day and v[day-1]['day']<=30]
            if samples:
                print(day,w,len(samples),'mediaan',round(median(p['equity'] for p in samples),3),
                      'negatief',sum(p['equity']<0 for p in samples),
                      {k:round(mean(p[k] for p in samples),3) for k in ['day','equity','A','T','B']})

if __name__=='__main__':
    for profile in ('high','x3'):
        report(read('begin127',profile))
