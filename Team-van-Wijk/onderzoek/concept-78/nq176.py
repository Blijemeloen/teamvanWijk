"""Concept 176. NQ M5 event study, not a fill or cost model."""
import csv, datetime as dt, json
from pathlib import Path
from statistics import median
from collections import defaultdict, namedtuple
Bar=namedtuple('Bar','o h l c v')
source=Path('../../../Cas van Wijk/marktdata-extern/US100-fut_M5_servertijd.csv')
days=defaultdict(dict)
n=0
with source.open() as f:
    rows=csv.reader(f,delimiter='\t')
    next(rows)
    for row in rows:
        day,time=row[:2]
        h,m,s=map(int,time.split(':'))
        t=60*(h-7)+m
        b=Bar(*map(float,row[2:7]))
        assert not s and not m%5 and b.l<=min(b.o,b.c)<=max(b.o,b.c)<=b.h and b.v>=0
        assert t not in days[day] and float(row[8])==0
        days[day][t]=b
        n+=1
def run(volume,delay):
    stats=defaultdict(list)
    hist=defaultdict(list)
    gaps=missing=both=skipped=warm=0
    for date,a in sorted(days.items()):
        if dt.datetime.strptime(date,'%Y.%m.%d').weekday()>4:continue
        traded=False
        for t in range(570,620,5):
            if t not in a:
                missing+=1
                continue
            x=a[t]
            ref=hist[t][-20:]
            hist[t].append(x.v)
            if traded:continue
            if len(ref)<20:
                warm+=1
                continue
            if volume and x.v<median(ref):continue
            entry=t+10+delay
            if not all(j in a for j in range(t-60,entry+1,5)):
                missing+=1
                continue
            prior=[a[j] for j in range(t-60,t,5)]
            high=max(b.h for b in prior)
            low=min(b.l for b in prior)
            side=int(x.l<low)-int(x.h>high)
            y=a[t+5]
            if not(side and low<x.c<high and side*(y.c-x.c)>0 and side*(y.c-y.o)>0):continue
            e=a[entry].o
            stop=min(x.l,y.l)-.25 if side==1 else max(x.h,y.h)+.25
            risk=side*(e-stop)
            if risk<=0:
                skipped+=1
                continue
            traded=True
            for j in range(entry,entry+15,5):
                if j not in a:
                    gaps+=1
                    break
                b=a[j]
                bad,good=(b.l,b.h) if side==1 else (b.h,b.l)
                hit=side*(good-e)>=1.5*risk
                if side*(bad-e)<=-risk:
                    r=min(-1,side*(b.o-e)/risk)
                    both+=int(hit)
                    break
                if hit:
                    r=1.5
                    break
            else:
                r=side*(b.c-e)/risk
            if j in a:
                stats[date[:4]].append(r)
    def summary(a):
        return dict(n=len(a),win=sum(x>0 for x in a),totalR=round(sum(a),3),avgR=round(sum(a)/len(a),4) if a else None)
    print(json.dumps(dict(volume=volume,delay=delay,rows=n,days=len(days),missing=missing,warm=warm,gaps=gaps,skipped=skipped,both=both,years={y:summary(v) for y,v in stats.items()},total=summary(sum(stats.values(),[])))))
for delay in [0,5]:
    for v in [False,True]:run(v,delay)
