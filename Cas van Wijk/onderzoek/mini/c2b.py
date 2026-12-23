# C2b: zelfde voorspellingen als C2, maar alleen instappen als de verwachting groter is dan 1 of 2 keer de hoge kosten; vasthouden tot de termijn na het laatste signaal. c2b.py <van> <tot> <NQ.npz> <ES.npz>
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
a,b=int(sys.argv[1]),int(sys.argv[2]);z=np.load(U+'k/c2.npz');D=z['D'];jr=pd.to_datetime(D*86400,unit='s').year.to_numpy();k=(jr>=a)&(jr<=b);j=jr[k];SH=lambda x:x.mean()/x.std()*252**.5 if x.std()>0 else np.nan
KK={'NQ':(KOST['US100'],(.33,.66,1.)),'ES':(KOST['US500'],(.7,1.2,2.))};R=[]
for m,f in (('NQ',sys.argv[3]),('ES',sys.argv[4])):
    P=np.load(f);r=np.nan_to_num(z[m+'_kw']);sd=z['s'+m][:,None]
    for n in P.files:
        h=n.split('_')[0];y=z[f'{m}_{h}'];s=pd.DataFrame(y).rolling(40,min_periods=20).std().shift(1).to_numpy();s=np.maximum(s,.5*pd.DataFrame(s).rolling(250,min_periods=1).median().to_numpy());E=P[n]*s*1e4 # verwachting in bp
        for soort,(ke,kh,k3) in zip(('CFD','futures'),KK[m]):
            for th in (1,2):
                sig=np.where(np.abs(E)>th*kh,np.sign(E),0);sig[~np.isfinite(E)]=0;H={'30':2,'60':4,'slot':99}[h];pos=np.zeros_like(sig);q=np.zeros(len(sig));t=np.zeros(len(sig))
                for c in range(sig.shape[1]):
                    g=sig[:,c]!=0;q=np.where(g,sig[:,c],np.where(t<=0,0,q));t=np.where(g,H,t)-1;pos[:,c]=q*np.isfinite(z[m+'_kw'][:,c])
                dp=np.abs(np.diff(np.c_[np.zeros(len(pos)),pos,np.zeros(len(pos))],axis=1)).sum(1);br=(pos*r/sd).sum(1);u=[(br-dp*x/2e4/sd[:,0])[k] for x in (0,ke,kh,k3)];hf=j<(a+b+1)/2
                R.append((tw(u[2]),m,soort,n,th,dp[k].sum()/2/(b-a+1),[SH(x) for x in u],SH(u[2][hf]),SH(u[2][~hf]),' '.join('%+.1f'%SH(u[2][j==y_]) for y_ in np.unique(j))))
for so in ('CFD','futures'):
    Q=sorted([r for r in R if r[2]==so],key=lambda r:-(r[0] if np.isfinite(r[0]) else -9));print(f'{so}: {len(Q)} varianten, positief na hoge kosten {sum(r[6][2]>0 for r in Q)}')
    for r in Q[:6]: print('  t hoog %+.1f %s %-13s drempel %d trades/jaar %5.0f | Sharpe bruto %+.2f echt %+.2f hoog %+.2f x3 %+.2f | helften %+.2f/%+.2f | per jaar hoog %s'%(r[0],r[1],r[3],r[4],r[5],*r[6],r[7],r[8],r[9]))
