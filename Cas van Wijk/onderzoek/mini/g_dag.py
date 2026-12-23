# Ronde 112 G: minuutkoersen van de S&P 500-aandelen naar een dagtabel (opening, koers om 10:00 New York, slot). python3 -I mini/g_dag.py <map met parquet> <uit.npz>
import sys,glob,os,numpy as np,pyarrow.parquet as pq,pyarrow.compute as pc
from concurrent.futures import ProcessPoolExecutor
M,U=sys.argv[1:3]
def doe(f):
    t=pq.read_table(f,columns=['ts','open','close']);h=t['ts'].to_pandas().dt.tz_convert('America/New_York');m=(h.dt.hour*60+h.dt.minute).to_numpy();k=(m>=570)&(m<960)&(h.dt.weekday<5).to_numpy();m=m[k];h=h[k]
    d=(h.dt.year*10000+h.dt.month*100+h.dt.day).to_numpy();o=t['open'].to_numpy()[k];c=t['close'].to_numpy()[k];g=(o>0)&(c>0);m,d,o,c=m[g],d[g],o[g],c[g];s=np.lexsort((m,d));m,d,o,c=m[s],d[s],o[s],c[s]
    D,a,n=np.unique(d,return_index=True,return_counts=True);z=a+n-1;ti=np.array([a[i]+np.searchsorted(m[a[i]:z[i]+1],600) for i in range(len(D))]);ti=np.minimum(ti,z)
    ok=(n>=60)&(m[a]<=575);return os.path.basename(f)[:-8],D[ok],o[a][ok],o[ti][ok],c[z][ok],m[z][ok]
if __name__=='__main__':
    F=sorted(glob.glob(M+'/*.parquet'))
    with ProcessPoolExecutor(4) as E:R=list(E.map(doe,F,chunksize=4))
    A=np.unique(np.concatenate([r[1] for r in R]));X=np.full((3,len(R),len(A)),np.nan,np.float64)
    for i,r in enumerate(R):
        j=np.searchsorted(A,r[1])
        for q in range(3):X[q,i,j]=r[2+q]
    np.savez(U,sym=np.array([r[0] for r in R]),dag=A,o=X[0],t=X[1],c=X[2]);print(len(R),'aandelen',len(A),'dagen',A[0],A[-1],'gevuld %.2f'%np.isfinite(X[2]).mean())
