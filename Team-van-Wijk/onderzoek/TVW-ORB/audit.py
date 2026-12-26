"""Bar coverage and conservative intrabar equity bounds on standard windows."""
import pandas as pd,numpy as np,json
from orb import load,indicators,ROOT
from ticks import side,starts
from datetime import date
from review import challenge
x=load();b=indicators(x)
native=pd.read_csv(next((ROOT/'marktdata-mt5').glob('XAU*M15_*')),sep='\t')
native.index=pd.DatetimeIndex(pd.to_datetime(native['<DATE>']+' '+native['<TIME>'],format='%Y.%m.%d %H:%M:%S'))+pd.Timedelta(minutes=15)
b.index=b.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)
native=native[['<OPEN>','<HIGH>','<LOW>','<CLOSE>']]
native.columns=['o','h','l','c']
both=b.index.intersection(native.index)
assert side(5,5,2)==side(2,5,2)==0 and side(6,5,2)==1 and side(1,5,2)==-1
assert list(starts(date(2024,3,11)))[-1][-1]-list(starts(date(2024,3,8)))[-1][-1]==3*86400-3600
audit=dict(native=len(native),complete=len(b),common=len(both),ohlcDiff=int((native.loc[both]!=b.loc[both,native.columns]).any(axis=1).sum()))
o,h,l,c=x[['o','h','l','c']].to_numpy().T
spread=x.sp.clip(lower=8).to_numpy()*.016
day=(x.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7))
delta=np.diff(day.normalize().as_unit('s').asi8)//86400
swaps=np.cumsum(np.r_[0,(delta+2*((day.weekday[1:]==3)&(delta>0)))*c[:-1]])
t=x.index.as_unit('ms').asi8;used=np.zeros(len(t),bool)
coverage=[];prop=[]
for name,g in pd.read_csv('local-standard.csv').groupby('session'):
    for risk in [.25,.5,.9]:
        prop.append(dict(session=name,risk=risk,**challenge(g,risk,False)))
    for limit in [False,True]:
        eq=peak=10000.;dd=0;trades=gaps=skipped=0
        for r in g.itertuples():
            i,j=t.searchsorted([r.entry,r.exit]);d=r.side
            units=min(100,int(eq*.0025/r.unit))
            if units<1 or limit and eq-units*r.unit<=peak*.95:
                skipped+=1;continue
            trades+=1
            used[i:j+1]=True
            gaps+=int(np.any(np.diff(t[i:j+1])>300000))
            price=(o[i]+(spread[i] if d>0 else 0))*(1+d*.00006)
            fee=price*.000048
            for k in range(i,j+1):
                carry=(swaps[k]-swaps[i])*(.0002 if d>0 else .00005)
                opposite=spread[k] if d<0 else 0
                up=d*((h[k] if d>0 else l[k])+opposite-price)
                down=d*((l[k] if d>0 else h[k])+opposite-price)
                if k==j:
                    down=max(down,-r.dist)
                    up=min(up,r.reward)
                    if r.reason=='end':up=down=d*(o[k]+opposite-price)
                peak=max(peak,eq+units*(up-carry-fee))
                dd=max(dd,100*(1-(eq+units*(down-carry-fee))/peak))
            eq+=units*r.unit*r.R
            peak=max(peak,eq);dd=max(dd,100*(1-eq/peak))
        coverage.append(dict(session=name,projected5=limit,trades=trades,skip=skipped,net=round(eq-10000,2),ddBound=round(dd,3),gapTrades=gaps))
audit.update(inPositions=int(used.sum()),outsidePositions=int((~used).sum()),total=len(x))
print(audit)
print(pd.DataFrame(coverage))
with open('coverage.json','w') as f:json.dump(audit,f,indent=2)
pd.DataFrame(coverage).to_csv('equity.csv',index=False)
pd.DataFrame(prop).to_csv('standard-prop.csv',index=False)
