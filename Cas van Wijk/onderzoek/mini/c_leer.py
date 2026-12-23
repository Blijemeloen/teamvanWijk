# C: leren op eerdere jaren, voorspellen in blokken t/m 2022. Schrijft per blok en termijn de voorspelling (in eenheden van de eigen schommeling).
import sys,os,time;os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from sklearn.ensemble import HistGradientBoostingRegressor as HG
U=os.environ['WERKMAP'].rstrip('/')+'/'+'r109/';van,tot=int(sys.argv[1]),int(sys.argv[2]);BL=[(a,min(a+1,tot)) for a in range(van,tot+1,2)]
GRP=np.array([0]*4+[1]*4+[2]*3+[3]*3+[4]*7+[5]*3+[6])
def doe(a):
    (j0,j1),h=a;t=time.time();X=np.load(U+'k/c1_X.npy',mmap_mode='r');m=np.load(U+'k/c1_m.npz');jr,dag,mk,sc=m['jr'],m['dag'],m['mk'],m['sc'].astype(float);y=m['Y'][:,h].astype(float);n=(1.,4.,None)[h];sch=sc*np.sqrt(np.minimum(m['naar'],n) if n else m['naar'])
    d0=dag[jr==j0].min();z=np.clip(y/sch,-5,5);tr=np.flatnonzero((dag<d0-2)&np.isfinite(z));te=np.flatnonzero((jr>=j0)&(jr<=j1));lin=np.full(len(te),np.nan,'f4');g=GRP[mk]
    for q in np.unique(GRP):
        a,b=tr[g[tr]==q],te[g[te]==q];A=np.nan_to_num(X[a][:,:-5]);mu,sd=A.mean(0),A.std(0)+1e-6;A=np.clip((A-mu)/sd,-5,5).astype('f4');yy=z[a];my=yy.mean();C=(A.T@A).astype(float);w=np.linalg.solve(C+2e5*np.eye(len(C)),A.T@(yy-my).astype('f4'));lin[te[...]*0==1]=0
        Z=np.clip((np.nan_to_num(X[b][:,:-5])-mu)/sd,-5,5);lin[g[te]==q]=Z@w
    rg=np.random.default_rng(7+h);s=np.sort(rg.choice(tr,len(tr)//3,replace=False));M=HG(max_iter=120,learning_rate=.06,max_leaf_nodes=15,min_samples_leaf=1500,l2_regularization=50,max_bins=63,max_features=.4,categorical_features=[X.shape[1]-3],early_stopping=False,random_state=1);M.fit(X[s],z[s]);bo=M.predict(X[te]).astype('f4')
    np.savez(f'{U}uit/C3/{j0}_{h}.npz',te=te.astype('i4'),lin=lin,bo=bo-0*z[s].mean());c=lambda p:np.corrcoef(p[np.isfinite(z[te])],z[te][np.isfinite(z[te])])[0,1]
    return f'{j0}-{j1} termijn {h}: leren {len(tr)} toets {len(te)} samenhang lineair {c(lin):+.4f} bomen {c(bo):+.4f} ({time.time()-t:.0f} s)'
if __name__=='__main__':
    with ProcessPoolExecutor(3) as E:
        for r in E.map(doe,[(b,h) for b in BL for h in range(3)]): print(r,flush=True)
