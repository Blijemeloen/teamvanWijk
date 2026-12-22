# Ronde 100: 5-minutenkoersen naar Float64 voor node: tijd (UTC-seconden), o h l c, dagnummer (dag vanaf 17.00 New York), minuut in New York. python3 -I -B niveau/klaar.py <npz> <uit>
import sys,numpy as np,pandas as pd,multiprocessing as mp
U,V=sys.argv[1:3];P='EURUSD USDJPY EURJPY GBPUSD GBPJPY AUDUSD NZDUSD USDCAD USDCHF EURGBP'.split()
def doe(n):
    d=np.load(f'{U}/5_{n}.npz');t=d['t'];k=t>=1104537600;t=t[k];w=pd.to_datetime(t,unit='s',utc=True).tz_convert('America/New_York').tz_localize(None);s=np.asarray(w.as_unit('s').asi8);dag=(s+7*3600)//86400;mi=(s%86400)//60;wd=(dag+3)%7
    a=np.c_[t,d['o'][k],d['h'][k],d['l'][k],d['c'][k],dag,mi][wd<5];a.astype('<f8').tofile(f'{V}/{n}.f64')
    g=np.diff(a[:,0]);x=a[1:,5]==a[:-1,5];u,c=np.unique(a[:,5],return_counts=True);r=np.abs(np.diff(np.log(a[:,4])));j=np.argsort(-r)[:3]
    return f"{n} {len(a)} balken, {len(u)} dagen, mediaan {int(np.median(c))} per dag, dagen <200 balken {int((c<200).sum())}, gaten >1 uur binnen de dag {int((g[x]>3600).sum())}, grootste 5m-sprongen "+', '.join(f"{100*r[i]:.1f}% {pd.to_datetime(a[i+1,0],unit='s')}" for i in j)
if __name__=='__main__':
    with mp.Pool(4) as p:print('\n'.join(p.map(doe,P,chunksize=1)))
