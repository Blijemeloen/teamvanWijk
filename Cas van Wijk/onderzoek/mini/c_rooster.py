# C: 24 markten + goud op een vast 5-minutenrooster (UTC). k/c1_p.npy = log slotkoers (laatst bekend), k/c1_o.npy = log opening van de balk die op dat moment begint (nan als er geen is).
import os
import sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
B=os.environ['WERKMAP'].rstrip('/')+'/';U=B+'r109/k/'
NM='US500 US100 US30 US2000 GER40 UK100 FRA40 EU50 JP225 AUS200 HK50 WTI BRENT NATGAS EURUSD GBPUSD USDJPY USDCHF USDCAD AUDUSD NZDUSD EURGBP EURJPY GBPJPY XAU'.split()
T0=1104537600//300;T1=1798761600//300;N=T1-T0 # 1-1-2005 t/m eind 2026
P=np.lib.format.open_memmap(U+'c1_p.npy','w+','f4',(N,len(NM)));O=np.lib.format.open_memmap(U+'c1_o.npy','w+','f4',(N,len(NM)));A=np.lib.format.open_memmap(U+'c1_a.npy','w+','i4',(N,len(NM)))
def doe(j):
    n=NM[j]
    if n=='XAU': a=np.fromfile(B+'r108/k/M5.bar',np.float64).reshape(-1,7);t=(a[:,0]//1000).astype('i8');o,c=a[:,1],a[:,4]
    else: z=np.load(f'{B}r99/npz/5_{n}.npz');t=z['t'].astype('i8');o,c=z['o'].astype(float),z['c'].astype(float)
    k=t//300-T0;g=(k>=0)&(k<N)&(o>0)&(c>0);k,o,c=k[g],np.log(o[g]),np.log(c[g])
    x=np.full(N,np.nan);x[k]=o;O[:,j]=x                       # opening van balk k (tijd k*300)
    x=np.full(N,np.nan);kk=np.minimum(k+1,N-1);x[kk]=c         # slot van balk k is bekend op k+1
    i=np.where(np.isfinite(x),np.arange(N),-1);i=np.maximum.accumulate(i);y=np.where(i>=0,x[np.maximum(i,0)],np.nan);P[:,j]=y;A[:,j]=np.where(i>=0,np.arange(N)-i,10**8);return n,len(k)
with ThreadPoolExecutor(4) as E: print(list(E.map(doe,range(len(NM)))))
P.flush();O.flush();A.flush();print(P.shape)
