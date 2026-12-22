# Ronde 99: M15-balken in servertijd (New York + 7 uur) als Float64-bestand voor de node-motor, plus obligatiestand per dag. python3 -I breed/bin.py <npz-map> <uit>
import sys,os,json,numpy as np,pandas as pd,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from markt import IX,EN,FX,BRON,laad,kosten,SLIP,SW
U,V=sys.argv[1:3]
def doe(n):
    d=laad(U,n);t=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7);s=np.asarray(t.as_unit('s').asi8);k=np.asarray(t.weekday)<5;q=pd.DataFrame({x:d[x][k] for x in 'ohlc'});g=s[k]//900
    r=q.groupby(g,sort=True).agg({'o':'first','h':'max','l':'min','c':'last'});np.c_[r.index.to_numpy()*9e5,r.to_numpy()].astype('<f8').tofile(f'{V}/{n}.f64');return n,dict(sf=kosten(U,n)-SLIP,swL=SW[n][0],swS=SW[n][1],n=len(r))
if __name__=='__main__':
    with mp.Pool(4) as P:M=dict(P.map(doe,list(IX)+list(EN)+list(FX)[:10],chunksize=1))
    json.dump(M,open(f'{V}/markten.json','w'));st={}
    for n in ('US02','US10','US30Y'):
        d=laad(U,n,'D');t=(pd.to_datetime(d['t'],unit='s',utc=True).tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None).normalize();c=pd.Series(d['c'],t);c=c[~c.index.duplicated(keep='last')];c=c[c.index.weekday<5]
        s=(c/c.shift(63)-1).dropna();a=pd.date_range(s.index[0],'2026-12-31');st[n]={str(x.date()):int(v>0) for x,v in s.reindex(a).ffill().shift(1).dropna().items()}# stand van gisteren
    json.dump(st,open(f'{V}/stand.json','w'));print(len(M),{n:(len(s),round(sum(s.values())/len(s),2)) for n,s in st.items()})
