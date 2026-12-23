# minuutkoersen van aandelen -> vaste tabel per beursdag (390 minuten, New York), gecorrigeerd voor splitsingen. dagen.py <uit> <map> <symbool> ...
import sys,numpy as np,pandas as pd,pyarrow.parquet as pq
from concurrent.futures import ProcessPoolExecutor
U,M=sys.argv[1:3]
def doe(s):
    t=pq.read_table(f'{M}/{s}.parquet',columns=['ts','open','high','low','close','volume']).to_pandas()
    h=t.ts.dt.tz_convert('America/New_York');m=(h.dt.hour*60+h.dt.minute).to_numpy();k=(m>=570)&(m<960)&(h.dt.weekday<5).to_numpy();t=t[k];m=m[k]-570
    d=(h[k].dt.year*10000+h[k].dt.month*100+h[k].dt.day).to_numpy()
    if s=='SNOW': q=d>=20200916;t,m,d=t[q],m[q],d[q]
    if s=='NFLX': q=d>=20160104;t,m,d=t[q],m[q],d[q]
    D,ix=np.unique(d,return_inverse=True);A=np.full((5,len(D),390),np.nan,np.float32);P=t[['open','high','low','close','volume']].to_numpy(np.float32)
    fout=~((P[:,:4]>0).all(1)&(P[:,1]>=P[:,[0,3]].max(1)*.9999)&(P[:,2]<=P[:,[0,3]].min(1)*1.0001))
    for j in range(5): A[j,ix[~fout],m[~fout]]=P[~fout,j]
    n=np.isfinite(A[3]).sum(1);ok=n>=100;D,A=D[ok],A[:,ok]      # dagen met te weinig balken weg
    # echte splitsingen die niet in de koersen verwerkt zijn, en breuken (gat van meer dan een week of afsplitsing): dan is het slot van gisteren niet bruikbaar
    log=[];S={('AAPL',20200831):.25,('AZN',20260202):2.}
    for (q,w),v in S.items():
        if q==s: i=int(np.searchsorted(D,w));A[:4,:i]*=v;A[4,:i]/=v;log.append(f'{w} x{v}')
    dt=pd.to_datetime(D.astype(str));B=np.zeros(len(D),np.int32);B[0]=1;B[1:]=np.diff(dt.values).astype('timedelta64[D]').astype(int)>7
    if s=='RTX': B[np.searchsorted(D,20200403)]=1
    log+=[f'breuk {x}' for x in D[B==1][1:]]
    c=np.array([x[np.isfinite(x)][-1] for x in A[3]]);o=np.array([x[np.isfinite(x)][0] for x in A[0]]);r=o[1:]/c[:-1];log+=[f'sprong {D[i+1]} {r[i]:.2f}' for i in np.flatnonzero(((r<.7)|(r>1.4))&(B[1:]==0))]
    with open(f'{U}/{s}.dag','wb') as f: np.array([len(D)],np.int32).tofile(f);D.astype(np.int32).tofile(f);B.tofile(f);A.tofile(f)
    return s,len(D),int(D[0]),int(D[-1]),int(fout.sum()),float(np.isfinite(A[3]).mean()),log
if __name__=='__main__':
    with ProcessPoolExecutor(4) as E:
        for s,n,a,z,f,g,l in E.map(doe,sys.argv[3:]): print(s.ljust(6),n,a,z,'foute balken',f,'gevuld %.3f'%g,'bijzonder:',', '.join(l) or '-',flush=True)
