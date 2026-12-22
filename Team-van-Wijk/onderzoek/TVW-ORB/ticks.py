"""Independent first-tick replication, fixed 4h session exit. No connection."""
from pathlib import Path
import numpy as np, sys, csv, datetime as dt
from zoneinfo import ZoneInfo
SESS=[('Tokyo','Asia/Tokyo',540),('London','Europe/London',480),('NY','America/New_York',480),('NYSE','America/New_York',570)]
def starts(day,offsets=(0,)):
    for name,z,m in SESS:
        for off in offsets:
            t=dt.datetime.combine(day,dt.time(),ZoneInfo(z))+dt.timedelta(minutes=m+off)
            yield name,off,int(t.timestamp())
def targets(r,w,atr):
    return dict(zip(['USD'+str(x) for x in (1,2,3,5,7.5,10,15,20)]+['R0.5','R1','R1.5','R2','R3','range','ATR14'],[1,2,3,5,7.5,10,15,20,r*.5,r,r*1.5,r*2,r*3,w,atr]))
def side(c,h,l):
    return int(c>h)-int(c<l)
def scan(t,b,a,writer):
    assert np.all(np.diff(t)>=0) and np.all(a>=b) and np.all(b>0)
    k=np.flatnonzero(np.r_[True,np.diff(t//900000)!=0])
    times=t[k]//900000*900
    H=np.maximum.reduceat(b,k);L=np.minimum.reduceat(b,k);C=b[np.r_[k[1:],len(b)]-1]
    tr=np.maximum(H,np.roll(C,1))-np.minimum(L,np.roll(C,1))
    for day in np.unique(times//86400):
        date=dt.date(1970,1,1)+dt.timedelta(days=int(day))
        for name,_,s in starts(date):
            i=times.searchsorted(s)
            if i+16>=len(times) or not np.array_equal(times[i:i+17],s+np.arange(17)*900):continue
            hi=max(H[i:i+2]);lo=min(L[i:i+2])
            for j in range(i+2,i+15):
                d=side(C[j],hi,lo)
                if d:break
            else:continue
            p=k[j+1];end=k[i+16]
            entry=(a[p] if d==1 else b[p])*(1+d*.00006)
            risk=d*(entry-(lo if d==1 else hi))
            if risk<=0:continue
            q=(b if d==1 else a)[p:end+1]
            path=(q-entry)*d
            stops=np.flatnonzero(path<=-risk)
            stop=stops[0] if stops.size else len(q)
            best=np.maximum.accumulate(path)
            fee=entry*.000048
            for tp,x in targets(risk,hi-lo,np.mean(tr[j-13:j+1]) if j>=14 else np.nan).items():
                if not np.isfinite(x) or x<=0:continue
                hit=best.searchsorted(x)
                u=min(hit,stop,len(q)-1)
                profit=x if hit==u else path[u]-q[u]*.00006
                writer.writerow([date,name,0,tp,'tick4h',d,(profit-fee)/(risk+fee+(entry-d*risk)*.00006),min(0,path[:u+1].min()-fee)/(risk+fee+(entry-d*risk)*.00006),int(t[p]),int(t[p+u])])
if __name__=='__main__':
    import duckdb
    con=duckdb.connect(config={'threads':1})
    root=Path(sys.argv[1])
    with open('local-ticks.csv','w') as f:
        w=csv.writer(f);w.writerow('date session offset tp mode side R adverse entry exit'.split())
        for folder,pattern in [('lab2772','20??-??.ticks'),('lab2773','2021-??.bin'),('lab2775/prices22','2022-??.bin')]:
            for path in sorted((root/folder).glob(pattern)):
                if path.suffix=='.ticks': t,b,a=np.memmap(path,dtype='<f8',mode='r').reshape(-1,3).T
                else:
                    v=con.execute('select epoch_ms(cast("timestamp" as timestamptz)) t,bidPrice b,askPrice a from read_parquet(?)',[str(path)]).fetchnumpy()
                    t,b,a=v['t'],v['b'],v['a']
                print(path.stem,len(t),flush=True)
                scan(t,b,a,w)
