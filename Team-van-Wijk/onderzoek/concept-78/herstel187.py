"""Ronde 187. Geen prijzen of losse tijden publiceren."""
import sys,json
from collections import Counter
sys.path.insert(0,'../TVW-ORB')
from reversal185 import load, indicators, pd, starts, candidates

def blocked(bars,t,hi):
    for j in range(16):
        q=t+900*j
        if j and q in bars and bars[q].c>hi:break
        yield q

def server(t):
    u=pd.Timestamp(t,unit='s',tz='UTC')
    return (u.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)).value//1000000

def build():
    x=load()
    b=indicators(x)
    bars=dict(zip(b.index.as_unit('s').asi8,b.itertuples()))
    fixed=set();active=set();signals=set();duration=Counter();missing=0
    for day in pd.date_range('2023-01-03','2026-12-18',freq='B'):
        for session,_,s in starts(day.date()):
            w=[]
            for i in range(1,17):
                t=s+900*i
                if t not in bars:
                    missing+=1;break
                w.append(bars[t])
                if len(w)<4:continue
                hit=next(candidates(w),None)
                if not hit:continue
                j,d,_,_=hit
                assert j==i-1
                if d==-1:
                    signals.add(t)
                    hi=max(w[0].h,w[1].h)
                    mask=list(blocked(bars,t,hi))
                    assert mask and all(q not in bars or bars[q].c<=hi for q in mask)
                    if len(mask)<16:assert bars[mask[-1]+900].c>hi
                    duration[len(mask)]+=1
                    active.update(mask)
                    fixed.update(range(t,t+14400,900))
                break
    assert len(signals)==909 and sum(duration.values())==917 and active<fixed
    print(dict(m5=len(x),m15=len(b),missing=missing,signals=len(signals),duration=dict(sorted(duration.items())),reclaimed=917-duration[16]),file=sys.stderr)
    print(json.dumps([sorted(map(server,a)) for a in (active,fixed)]))
if __name__=='__main__':build()
