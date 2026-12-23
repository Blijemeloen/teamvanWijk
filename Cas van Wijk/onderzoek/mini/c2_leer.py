# C2: vooruit in de tijd leren. c2_leer.py <NQ|ES> <eerste toetsjaar> <laatste> <uit.npz>   (laatste toetsjaar telt mee)
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
from sklearn.ensemble import HistGradientBoostingRegressor as H
m,a,b,uit=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];z=np.load(U+'k/c2.npz');X=z['X'].astype(float);D=z['D'];nD,nT,nF=X.shape;jr=pd.to_datetime(D*86400,unit='s').year.to_numpy();P={}
for h in ('30','60','slot'):
    y=z[f'{m}_{h}'];s=pd.DataFrame(y).rolling(40,min_periods=20).std().shift(1).to_numpy();s=np.maximum(s,.5*pd.DataFrame(s).rolling(250,min_periods=1).median().to_numpy());Y=np.clip(y/s,-5,5);L=np.full((nD,nT),np.nan);B_=L.copy()
    for j in range(a,b+1):
        tr=np.zeros(nD,bool);tr[100:]=True;tr&=jr<j;te=jr==j;x=X[tr].reshape(-1,nF);t=Y[tr].ravel();g=np.isfinite(t);x,t=x[g],t[g]
        mu=np.nanmean(x,0);sd=np.nanstd(x,0)+1e-9;Z=np.clip(np.nan_to_num((x-mu)/sd),-4,4);w=np.linalg.solve(Z.T@Z+5e4*np.eye(nF),Z.T@(t-t.mean()));L[te]=(np.clip(np.nan_to_num((X[te]-mu)/sd),-4,4)@w)
        M=H(max_iter=120,learning_rate=.03,max_leaf_nodes=8,min_samples_leaf=1000,l2_regularization=100,max_features=.3,random_state=1).fit(x,t-t.mean());B_[te]=M.predict(X[te].reshape(-1,nF)).reshape(-1,nT)
    P[f'{h}_lineair'],P[f'{h}_bomen'],P[f'{h}_samen']=L,B_,(L+B_)/2
np.savez(uit,**P)
