# Ronde 99, stap 2: alle ruiszone-trades met kenmerken, voor onderzoek op 2007-2022. python3 -I breed/trades.py <npz-map> <uit.pkl>
import sys,os,pickle,numpy as np,pandas as pd,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import regels as R
from markt import SES,GR,laad,kosten,IX
U=sys.argv[1] if len(sys.argv)>1 else ''
def trades(n,D,N,vm,uit='band',laatst=99,een=False):
    # uit: 'band' = grens/VWAP zoals het artikel, 'slot' = vasthouden tot de grens aan de andere kant of het slot. laatst = laatste halfuur waarop mag worden ingestapt (telling vanaf 0)
    u,M,_=D;o,h,l,c,v=(M[q] for q in 'ohlcv');z,nb=c.shape;mk=np.arange(6,nb,6);tp=(h+l+c)/3;w=np.maximum(v,1);vw=np.cumsum(tp*w,1)/np.cumsum(w,1);sg=pd.DataFrame(np.abs(c[:,mk-1]/o[:,:1]-1)).rolling(N).mean().shift(1).to_numpy();pc=np.r_[np.nan,c[:-1,-1]];T=[]
    for d in range(N+1,z):
        hi=max(o[d,0],pc[d])*(1+vm*sg[d]);lo=min(o[d,0],pc[d])*(1-vm*sg[d]);p=0;k=0
        for a,i in enumerate(mk):
            x=c[d,i-1]
            if p and ((x<max(hi[a],vw[d,i-1]) if p==1 else x>min(lo[a],vw[d,i-1])) if uit=='band' else (x<lo[a] if p==1 else x>hi[a])):T.append((d,p,s,a,k,e,o[d,i],m1,m2));p=0
            if p==0 and a<=laatst and not(een and k):
                q=1 if x>hi[a] else -1 if x<lo[a] else 0
                if q:p=q;e=o[d,i];s=a;k+=1;m1=(x/o[d,0]-1)*q;m2=(vw[d,i-1]/x-1)*q
        if p:T.append((d,p,s,len(mk),k,e,c[d,-1],m1,m2))
    t=pd.DataFrame(T,columns='d r in_ uit nr e x beweging vwap'.split());t['datum']=pd.to_datetime(u[t.d.to_numpy()]*86400,unit='s');t['bruto']=t.r*(t.x/t.e-1);C=c[:,-1];rg=(h.max(1)-l.min(1))/C;s14=.01/R.maat(C);rr=pd.Series(rg);nr4=(rr==rr.rolling(4).min()).shift(1).fillna(False).to_numpy();rv=pd.Series(np.r_[np.nan,np.diff(np.log(C))]).rolling(14).std().shift(1);hoog=(rv>rv.rolling(250,min_periods=120).median()).to_numpy()
    t['s']=s14[t.d];t['nr4']=nr4[t.d];t['druk']=hoog[t.d];t['gat']=(o[t.d,0]/pc[t.d]-1)*t.r;t['gister']=np.r_[np.nan,np.diff(np.log(C))][t.d-1]*t.r;t['wd']=t.datum.dt.weekday;t['markt']=n;return t.drop(columns='d')
def werk(n):
    d=laad(U,n);D=R.dagen(d,n);return n,{(N,v):trades(n,D,N,v) for N,v in ((14,1),(90,1.5))},kosten(U,n)
if __name__=='__main__':
    with mp.Pool(4) as P:X=P.map(werk,list(SES),chunksize=1)
    pickle.dump({n:(a,k) for n,a,k in X},open(sys.argv[2],'wb'))
    print('kosten hoog als deel van de dagbeweging (mediaan 2007-2022)');r={}
    for n,_,k in X:
        c=R.daag;R.U=U;q=R.daag(n).c.pct_change()['2007':] if False else R.daag(n).c.pct_change();q=q[(q.index>=13514)&(q.index<19358)];r[n]=2*k/(q.rolling(60).std().median())
    print(' '.join(f'{n} {100*v:.1f}%' for n,v in sorted(r.items(),key=lambda z:z[1])))
