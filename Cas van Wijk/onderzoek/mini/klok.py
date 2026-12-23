# klokcontrole: bij welke 5 minuten hoort de stempel van de optiestroom? alleen 2014-2022.
import os
import numpy as np,pandas as pd
U=os.environ['WERKMAP'].rstrip('/')+'/'
def fut(n):
    f=pd.read_parquet(f'{U}hf/fut_{n}.parquet',columns=['ts','close']);t=f.ts.dt.tz_localize(None).astype('datetime64[s]').astype('int64').to_numpy();c=f.close.to_numpy(float)
    o=np.argsort(t,kind='stable');return t[o],c[o]
def slot(t,c,q):  # laatste slot van minuutbalken die vóór tijd q eindigen (stempel = begin van de minuut)
    i=np.searchsorted(t,q-60,side='right')-1;return c[i]
for f,s in (('ES','SPY'),('NQ','QQQ')):
    t,c=fut(f);d=pd.read_parquet(f'{U}r109/k/flow/{s}.parquet');d=d[(d.ts>=t[0]+86400)&(d.ts<pd.Timestamp('2023-01-01').value//10**9)]
    q=d.ts.to_numpy();n=((d.call_ask_premium-d.call_bid_premium)-(d.put_ask_premium-d.put_bid_premium)).to_numpy();T=(d.call_premium+d.put_premium).to_numpy();x=n/np.maximum(T,1)
    nv=((d.call_ask_volume-d.call_bid_volume)-(d.put_ask_volume-d.put_bid_volume)).to_numpy()/np.maximum((d.call_volume+d.put_volume).to_numpy(),1)
    uit=[]
    for k in range(-4,6):
        r=np.log(slot(t,c,q+300*(k+1))/slot(t,c,q+300*k));g=np.isfinite(r)&(np.abs(r)<.03);uit.append('%+d:%+.3f/%+.3f'%(k,np.corrcoef(x[g],r[g])[0,1],np.corrcoef(nv[g],r[g])[0,1]))
    print(f,s,len(d),'samenhang premie/volume met rendement van [stempel+5k, stempel+5k+5]:',' '.join(uit))
    h=pd.to_datetime(q,unit='s').tz_localize('UTC').tz_convert('America/New_York');u=pd.Series(1,h.strftime('%H:%M')).groupby(level=0).sum();print('   eerste en laatste stempels New York:',dict(u.head(3)),dict(u.tail(4)))
