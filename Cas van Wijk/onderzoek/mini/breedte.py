# D: marktbreedte per minuut uit 500 aandelen. Uit: k/breedte.npz met per groep (SP500, NAS100) sommen over aandelen, stand aan het EINDE van minuut m.
import os
import numpy as np,pandas as pd,pyarrow as pa,pyarrow.parquet as pq,sys
from concurrent.futures import ProcessPoolExecutor
U=os.environ['WERKMAP'].rstrip('/')+'/'+'r109/';gr=[set(open(U+f'ruw/groep/{g}.csv').read().split('\n')[i].split(',')[0] for i in range(1,len(open(U+f'ruw/groep/{g}.csv').read().strip().split('\n')))) for g in ('SP500','NAS100')]
DD=np.load(U+'k/beursdagen.npy');nD=len(DD);NM=['n','adO','adPC','rO','rPC','tick','rm','nhl','sv','dv','rO2','vw']
def een(s):
    t=pq.read_table(U+f'ruw/sp/{s}.parquet',columns=['ts','open','high','low','close','volume']);q=t['ts'].cast(pa.timestamp('s',tz='UTC')).cast('int64').to_numpy()
    h=pd.to_datetime(q,unit='s').tz_localize('UTC').tz_convert('America/New_York');l=h.tz_localize(None).values.astype('datetime64[s]').astype('int64');m=(l%86400)//60;d=l//86400
    k=(m>=570)&(m<960);m=(m[k]-570).astype(int);d=d[k];j=np.searchsorted(DD,d);g=(j<nD);g[g]&=DD[j[g]]==d[g];m,j=m[g],j[g]
    A=np.full((5,nD,390),np.nan,np.float32)
    for i,c in enumerate(('open','high','low','close','volume')): A[i,j,m]=t[c].to_numpy().astype(np.float32)[k][g]
    O,H,L,C,W=A;f=np.where(np.isfinite(C),np.arange(390),-1);np.maximum.accumulate(f,1,out=f);ok=f>=0;cf=np.take_along_axis(C,np.maximum(f,0),1);cf[~ok]=np.nan
    n=np.isfinite(C).sum(1);cf[n<100]=np.nan;ok=np.isfinite(cf)
    op=np.array([np.nan]*nD,np.float32);e=np.argmax(np.isfinite(O),1);op[:]=O[np.arange(nD),e];op[n<100]=np.nan;sl=cf[:,-1];pc=np.r_[np.nan,sl[:-1]].astype(np.float32);x=np.abs(np.log(op/pc));pc[x>.35]=np.nan
    R={};lo=np.log(cf/op[:,None]);lp=np.log(cf/pc[:,None]);cm=np.concatenate([op[:,None],cf[:,:-1]],1);rm=np.log(cf/cm)
    hh=np.fmax.accumulate(np.where(np.isfinite(H),H,-np.inf),1);ll=np.fmin.accumulate(np.where(np.isfinite(L),L,np.inf),1);nh=np.zeros_like(cf);nh[:,5:]=(hh[:,5:]>hh[:,4:-1]).astype(np.float32)-(ll[:,5:]<ll[:,4:-1])
    dv=np.nan_to_num(W*C);cw=np.nancumsum(dv,1);cv=np.nancumsum(np.nan_to_num(W),1);vw=cw/np.maximum(cv,1)
    Z=[ok.astype(np.float32),np.sign(lo),np.sign(lp),np.clip(lo,-.1,.1),np.clip(lp,-.15,.15),np.sign(rm),np.clip(rm,-.03,.03),nh,np.sign(np.nan_to_num(rm))*dv/1e6,dv/1e6,np.clip(lo,-.1,.1)**2,np.sign(cf-vw)]
    return np.stack([np.nan_to_num(np.where(ok,z,0)) for z in Z]).astype(np.float32)
def deel(L):
    S=np.zeros((2,len(NM),nD,390),np.float32);fout=[]
    for s in L:
        try: z=een(s)
        except Exception as e: fout.append((s,str(e)[:60]));continue
        for g in (0,1):
            if s in gr[g]: S[g]+=z
    return S,fout
if __name__=='__main__':
    A=sorted((gr[0]|gr[1])-{''});T=0;F=[]
    with ProcessPoolExecutor(4) as E:
        for S,f in E.map(deel,[A[i::4] for i in range(4)]): T=T+S;F+=f
    np.savez(U+'k/breedte.npz',S=T,namen=np.array(NM),dagen=DD);print('klaar',T.shape,'fouten',len(F),F[:5],'aandelen op de eerste/laatste dag',T[:,0,5,60],T[:,0,-5,60])
