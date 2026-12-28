"""Build confirmation times only. No market prices in output."""
import sys,json
sys.path.insert(0,'../TVW-ORB')
from reversal185 import load,indicators,pd,starts,candidates
x=load()
b=indicators(x)
bars=dict(zip(b.index.as_unit('s').asi8,b.itertuples()))
times=set()
counts={}
for day in pd.date_range('2023-01-03','2026-12-18',freq='B'):
    for session,_,s in starts(day.date()):
        w=[]
        for i in range(1,17):
            z=bars.get(s+900*i)
            if z is None:break
            w.append(z)
            if len(w)<4:continue
            hit=next(candidates(w),None)
            if hit:
                j,d,_,_=hit
                assert j==i-1
                counts[session,d]=counts.get((session,d),0)+1
                if d==-1:
                    u=pd.Timestamp(s+900*i,unit='s',tz='UTC')
                    server=u.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)
                    times.add(server.value//1000000)
                break
assert sum(counts.values())==1745
print('M5',len(x),'M15',len(b),counts,'distinct',len(times),file=sys.stderr)
print(json.dumps(sorted(times)))
