# Ronde 105: NQ-minuutbalken met beursvolume (syncster-data, map met fut_NQ.parquet) -> M5 in UTC met geschatte delta (BVC: Easley, Lopez de Prado, O'Hara 2012).
# python3 -I flow/nqbalken.py <fut_NQ.parquet> <uit.csv>   uitvoer: t,o,h,l,c,volume,geschat koopvolume. Contractwissel op dezelfde minuut als marktdata-extern/omzetten.py, als verhouding weggerekend.
import sys,math,numpy as np,pandas as pd
d=pd.read_parquet(sys.argv[1],columns=['ts','open','high','low','close','volume']).sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
gap=(d.open-d.close.shift()).to_numpy();ts=d.ts;wd=ts.dt.weekday;m=(ts.dt.month.isin([3,6,9,12])&ts.dt.day.between(7,22)&(ts.dt.minute==0)&((wd.isin([0,1])&(ts.dt.hour==0))|((wd==6)&ts.dt.hour.isin([22,23]))|((wd==0)&(ts.dt.hour==22)))).to_numpy()
adj=np.zeros(len(d));k=np.flatnonzero(m);q=(ts.dt.year*100+ts.dt.month).to_numpy();vh=np.log((d.open/d.close.shift()).to_numpy())
for w in np.unique(q[k]):
    j=k[q[k]==w];i=j[np.argmax(gap[j])];adj[i]=vh[i]
# als verhouding, niet als punten: anders staan oude koersen te hoog en tellen kosten in procenten te zwaar
cum=np.exp(np.r_[np.cumsum(adj[::-1])[::-1][1:],0])
for c in ('open','high','low','close'): d[c]*=cum
dp=d.close.diff().fillna(0);sg=dp.rolling(1440,min_periods=240).std().shift(1).bfill();phi=0.5*(1+(dp/sg/math.sqrt(2)).map(math.erf));d['bv']=d.volume*phi
d['k']=ts.astype('datetime64[ms, UTC]').astype('int64')//300000
g=d.groupby('k').agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last'),v=('volume','sum'),bv=('bv','sum')).reset_index();g['k']*=300000
g.to_csv(sys.argv[2],header=False,index=False,float_format='%.3f');print('balken',len(g),pd.to_datetime(g.k.iloc[0],unit='ms'),pd.to_datetime(g.k.iloc[-1],unit='ms'),'wissels',int((adj!=0).sum()))
