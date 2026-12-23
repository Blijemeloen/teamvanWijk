import os
import numpy as np,pandas as pd,warnings;warnings.filterwarnings('ignore')
B=os.environ['WERKMAP'].rstrip('/')+'/';U=B+'r109/'
KOST={'US100':(1.1,2.2,3.3),'US500':(1.3,2.6,3.9),'US2000':(5.,10.,15.),'US30':(.9,1.8,2.7),'XAU':(1.5,2.5,4.),'AAND':(3.8,7.6,11.4)}
def ny(ts): # unix-seconden -> (dag sinds 1970 in New York, minuut van de dag)
    h=pd.to_datetime(np.asarray(ts),unit='s').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None).values.astype('datetime64[s]').astype('int64');return h//86400,(h%86400)//60
def fut(n,D): # future per minuut als matrix dag x 390 (open, slot), aangevuld
    f=pd.read_parquet(f'{B}hf/fut_{n}.parquet',columns=['ts','open','close']);t=f.ts.dt.tz_convert('UTC').dt.tz_localize(None).astype('datetime64[s]').astype('int64').to_numpy();d,m=ny(t);k=(m>=570)&(m<960);j=np.searchsorted(D,d);k&=j<len(D);k[k]&=D[j[k]]==d[k]
    A=np.full((2,len(D),390),np.nan);A[0,j[k],m[k]-570]=f.open.to_numpy(float)[k];A[1,j[k],m[k]-570]=f.close.to_numpy(float)[k];c=pd.DataFrame(A[1]).ffill(axis=1).to_numpy();o=np.where(np.isfinite(A[0]),A[0],np.c_[c[:,:1]*np.nan,c[:,:-1]]);return o,c
class Prijs: # koers op een tijdstip: opening van de eerste balk op of na q (hoogstens wacht seconden later)
    def __init__(s,n):
        if n=='XAU':
            a=np.fromfile(B+'r108/k/M5.bar',np.uint8);raise SystemExit('XAU apart')
        z=np.load(f'{B}r99/npz/5_{n}.npz');s.t=z['t'].astype('int64');s.o=z['o'].astype(float);s.c=z['c'].astype(float)
    def op(s,q,wacht=1800):
        i=np.searchsorted(s.t,q);g=i<len(s.t);p=np.full(len(q),np.nan);j=np.minimum(i,len(s.t)-1);g&=(s.t[j]-q)<=wacht;p[g]=s.o[j[g]];return p
def tw(x): x=np.asarray(x);x=x[np.isfinite(x)];return x.mean()/(x.std(ddof=1)/np.sqrt(len(x))) if len(x)>20 and x.std()>0 else np.nan
def zrol(x,n=60,mn=30): # z-waarde per kolom tegen de vorige n rijen
    f=pd.DataFrame(x);r=f.rolling(n,min_periods=mn);return ((f-r.mean().shift(1))/r.std().shift(1)).to_numpy()
