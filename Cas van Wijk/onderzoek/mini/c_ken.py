# C: kenmerken per heel uur voor 24 markten + goud. Alles uit het verleden. Schrijft k/c1_X.npy (rijen x kenmerken, f4), c1_m.npz (uur, markt, blokdag NY, doelen, schaal).
import os
import sys,numpy as np,pandas as pd,warnings;warnings.filterwarnings('ignore')
from concurrent.futures import ProcessPoolExecutor
B=os.environ['WERKMAP'].rstrip('/')+'/';U=B+'r109/k/'
NM='US500 US100 US30 US2000 GER40 UK100 FRA40 EU50 JP225 AUS200 HK50 WTI BRENT NATGAS EURUSD GBPUSD USDJPY USDCHF USDCAD AUDUSD NZDUSD EURGBP EURJPY GBPJPY XAU'.split()
GRP=np.array([0]*4+[1]*4+[2]*3+[3]*3+[4]*7+[5]*3+[6]);LEID=[NM.index(x) for x in ('US500','GER40','JP225','HK50','EURUSD','USDJPY','AUDUSD','WTI','XAU')]
T0=1104537600//300
P=np.load(U+'c1_p.npy',mmap_mode='r');O=np.load(U+'c1_o.npy',mmap_mode='r');A=np.load(U+'c1_a.npy',mmap_mode='r');N=len(P);H=np.arange(0,N-13,12) # hele uren
ts=(H+T0)*300;ny=pd.to_datetime(ts,unit='s').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None);uny=ny.hour.to_numpy();dag=((ny+pd.Timedelta(hours=7)).values.astype('datetime64[D]')).astype(int);uutc=(ts//3600)%24;wd=(dag+3)%7
naarslot=(16-uny)%24+1 # uren tot 17:00 NY (1..24)
HZ=[1,3,12,24,48,96,288,2016,8064,26208];HN=['5m','15m','1u','2u','4u','8u','24u','7d','28d','91d']
def markt(j):
    p=np.asarray(P[:,j],float);o=np.asarray(O[:,j],float);a=np.asarray(A[:,j]);ph=p[H]
    ex=np.full(N+3,np.nan);ex[:N]=o;e=np.where(np.isfinite(ex[H]),ex[H],np.where(np.isfinite(ex[H+1]),ex[H+1],ex[H+2])) # eerste opening binnen 10 minuten
    ok=(a[H]<=2)&np.isfinite(e)&np.isfinite(ph);X=np.where(np.isfinite(e),e,ph) # uitvoerprijs op elk heel uur (anders laatste slot)
    r1=np.full(len(H),np.nan);r1[1:]=ph[1:]-ph[:-1];act=ok.copy();ra=pd.Series(r1[act]);v=np.sqrt((ra**2).ewm(halflife=120,min_periods=200).mean()).to_numpy();sg=np.full(len(H),np.nan);sg[act]=v
    kort=np.full(len(H),np.nan);kort[act]=np.sqrt((ra**2).rolling(24,min_periods=12).mean()).to_numpy()/v
    # uurpatroon: beweging in het komende uur tov sg, zelfde NY-uur, laatste 60 keer; en de gemiddelde richting
    nx=np.full(len(H),np.nan);nx[:-1]=X[1:]-X[:-1];z=nx/sg;uf=np.full(len(H),np.nan);d20=uf.copy();d60=uf.copy()
    for u in range(24):
        k=np.flatnonzero(act&(uny==u))
        if len(k)<80: continue
        s=pd.Series(z[k]);uf[k]=np.sqrt((s**2).clip(upper=25).rolling(60,min_periods=30).mean().shift(1)).to_numpy();d20[k]=s.clip(-4,4).rolling(20,min_periods=15).mean().shift(1).to_numpy();d60[k]=s.clip(-4,4).rolling(60,min_periods=30).mean().shift(1).to_numpy()
    F=[]
    for h,n in zip(HZ,HN):
        q=H-h;b=np.where(q>=0,p[np.maximum(q,0)],np.nan);F.append((ph-b)/(sg*np.sqrt(max(h/12,1/12)*(1 if h<=288 else 5/7*.95))))
    R=pd.Series(p)
    for w in (288,2016,8064):
        hi=R.rolling(w,min_periods=w//4).max().to_numpy()[H];lo=R.rolling(w,min_periods=w//4).min().to_numpy()[H];F.append((ph-lo)/np.maximum(hi-lo,1e-9)-.5)
    # sinds de opening van de NY-dag (18:00) en binnen het laatste uur
    begin=np.r_[True,dag[1:]!=dag[:-1]];bi=np.maximum.accumulate(np.where(begin,np.arange(len(H)),0));F.append((ph-ph[bi])/(sg*np.sqrt(np.maximum(np.arange(len(H))-bi,1))))
    F+=[kort,uf,d20,d60];F=[np.where(act,np.clip(f,-8,8),np.nan).astype('f4') for f in F]
    # doelen vanaf de uitvoerprijs: 1 uur, 4 uur, tot 17:00 NY (laatst bekende slot)
    Y=[]
    for u in (1,4,None):
        g=np.minimum(np.arange(len(H))+(naarslot if u is None else u),len(H)-1);Y.append(np.where(act&np.isfinite(e),ph[g]-e,np.nan))
    return ok,sg.astype('f4'),uf.astype('f4'),X.astype('f8'),np.array(F),np.array(Y,'f4')
if __name__=='__main__':
    with ProcessPoolExecutor(4) as E: R=list(E.map(markt,range(len(NM))))
    M=len(NM);n=len(H);K=len(R[0][4]);F=np.array([r[4] for r in R]);ok=np.array([r[0] for r in R]) # F: markt x kenmerk x uur
    i1,i4,i24=HN.index('1u'),HN.index('4u'),HN.index('24u');GG=np.full((M,6,n),np.nan,'f4')
    for g in np.unique(GRP):
        ix=np.flatnonzero(GRP==g)
        for q,i in enumerate((i1,i4,i24)):
            f=F[ix,i];c=np.isfinite(f).sum(0);s=np.nansum(f,0)
            for a,j in enumerate(ix):
                an=np.isfinite(f[a]);m=(s-np.where(an,f[a],0))/np.maximum(c-an,1);GG[j,q]=np.where(c-an>0,m,np.nan);GG[j,q+3]=F[j,i]-GG[j,q]
    L=np.concatenate([F[l][[0,i1,i4,i24]] for l in LEID]) # 36 x uur
    # leiders buiten hun handelsuren: 0 (geen nieuws)
    L=np.nan_to_num(L);jr=ny.year.to_numpy();rij=[(j,np.flatnonzero(ok[j]&np.isfinite(R[j][1])&np.isfinite(R[j][2]))) for j in range(M)];tot=sum(len(k) for _,k in rij);W=K+6+36+6
    X=np.lib.format.open_memmap(U+'c1_X.npy','w+','f4',(tot,W));mk=np.empty(tot,'i2');uu=np.empty(tot,'i4');Y=np.empty((tot,3),'f4');sc=np.empty(tot,'f4');a=0
    for j,k in rij:
        b=a+len(k);X[a:b,:K]=F[j][:,k].T;X[a:b,K:K+6]=GG[j][:,k].T;X[a:b,K+6:K+42]=L[:,k].T;X[a:b,K+42]=uutc[k];X[a:b,K+43]=uny[k];X[a:b,K+44]=wd[k];X[a:b,K+45]=j;X[a:b,K+46]=GRP[j];X[a:b,K+47]=naarslot[k];mk[a:b]=j;uu[a:b]=k;Y[a:b]=R[j][5][:,k].T;sc[a:b]=R[j][1][k]*np.clip(R[j][2][k],.2,4);a=b
    X.flush();np.savez(U+'c1_m.npz',mk=mk,uu=uu,Y=Y,sc=sc,jr=jr[uu],dag=dag[uu],naar=naarslot[uu],sg=np.concatenate([R[j][1][k] for j,k in rij]))
    np.savez(U+'c1_px.npz',X=np.array([r[3] for r in R]),ok=ok,dag=dag,jr=jr,uny=uny);print('rijen',tot,'kenmerken',W,'uren',n);print({NM[j]:len(k) for j,k in rij})
