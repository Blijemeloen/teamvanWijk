# Ronde 149 B2-B4 en de geslaagde sweep: dagrendementen per bouwsteen. blokken.py <map h1> <map m15> <sweep-programma> <map h4> <uit.npz> [kostenfactor]
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from munten import standen,mand
H1,M15,PROG,H4,UIT=sys.argv[1:6];KF=float(sys.argv[6])if len(sys.argv)>6 else 1.
lees=lambda p:np.fromfile(p,'<f8').reshape(-1,5)
def uurtrend(naam,N,E,plaf,spread,glij,nacht,d=1):
    # regel van de robot: koop op het hoogste punt van N uur, bij elke ATR48 erboven een eenheid erbij, stop 3 ATR48 en daarna het laagste punt van 24 uur
    a=lees(f'{H1}/{naam}.bin');t=a[:,0];o,h,l,c=(a[:,1],a[:,2],a[:,3],a[:,4])if d>0 else(-a[:,1],-a[:,3],-a[:,2],-a[:,4]);n=len(a)
    tr=np.r_[h[0]-l[0],np.maximum(h[1:],c[:-1])-np.minimum(l[1:],c[:-1])];cs=np.r_[0,np.cumsum(tr)];W=np.lib.stride_tricks.sliding_window_view
    hoog=np.r_[np.full(N,np.inf),W(h,N).max(1)[:-1]];laag=np.r_[np.full(24,-np.inf),W(l,24).min(1)[:-1]];atr=np.full(n,np.nan);atr[48:]=(cs[48:n]-cs[:n-48])/48
    dag=(t//86400).astype(int);R=np.zeros(dag[-1]-dag[0]+1);pos=[];top=0;vast=0.;tel=0;dicht=-1;kst=lambda p:abs(p)*(spread/2+glij);T=0
    for i in range(200,n):
        x=dag[i]-dag[0]
        if pos and dag[i]!=dag[i-1]:
            for u in pos:R[x]-=u[1]*abs(c[i-1])*nacht*(dag[i]-dag[i-1]);vast-=u[1]*abs(c[i-1])*nacht*(dag[i]-dag[i-1])
        blijft=[]
        for u in pos: # u = [instap, omvang, stop, laatste slotkoers]
            st=max(u[2],laag[i]);u[2]=st
            if l[i]<=st:p=min(o[i],st);R[x]+=u[1]*(p-u[3]-kst(p));vast+=u[1]*(p-u[0]-kst(p));dicht=i
            else:blijft.append(u)
        pos=blijft
        if not pos and dicht==i:tel=0;vast=0.
        niv=(top+atr[i])if pos else hoog[i]
        if tel<E and dicht!=i and h[i]>=niv and(pos or tel==0):
            p=max(o[i],niv);st=niv-3*atr[i];ruim=plaf+vast+sum(u[1]*(max(u[2],laag[i])-u[0])for u in pos);r=min(1.,ruim)
            if r>=.25:
                q=r/(3*atr[i]);R[x]-=q*kst(p);vast-=q*kst(p);tel+=1;top=p;T+=1
                if l[i]<=max(st,laag[i]):s=max(st,laag[i]);R[x]+=q*(s-p-kst(s));vast+=q*(s-p-kst(s));dicht=i
                else:pos.append([p,q,st,p])
                if not pos:tel=0;vast=0.
        for u in pos:R[x]+=u[1]*(c[i]-u[3]);u[3]=c[i]
        if not pos:tel=0;vast=0.
    print(naam,'uurtrend',T,'instappen');return dag[0],R
def dagslot(L):
    X={n:lees(f'{M15}/{n}.bin')for n in L};d0=min(int(x[0,0]//86400)for x in X.values());d1=max(int(x[-1,0]//86400)for x in X.values());C=np.full((d1-d0+1,len(L)),np.nan)
    for i,n in enumerate(L):C[(X[n][:,0]//86400).astype(int)-d0,i]=X[n][:,4]
    w=(np.arange(d0,d1+1)+3)%7<5;return d0,w,C[w]
def vul(C):
    C=C.copy()
    for t in range(1,len(C)):C[t]=np.where(np.isnan(C[t]),C[t-1],C[t])
    return C
def op_kalender(d0,w,r):R=np.zeros(len(w));R[w]=r;return d0,R
def dagmand(L,kort,kosten,rl,rs):
    d0,w,C=dagslot(L);C=vul(C);S=standen(C,kort);V=np.ones(C.shape);u=mand(list(L),C,V,S,len(L),kosten,(rl*7/5,rs*7/5),L,drempel=.002);return op_kalender(d0,w,u[0])
def dip(L,kosten,rl):
    d0,w,C=dagslot(L);C=vul(C);S=np.zeros(C.shape);D=np.diff(C,axis=0,prepend=C[:1]);up=np.zeros(C.shape[1]);dn=up.copy();s=up.copy()
    for t in range(1,len(C)):
        up=(up+np.nan_to_num(np.maximum(D[t],0)))/2;dn=(dn+np.nan_to_num(np.maximum(-D[t],0)))/2;rsi=100*up/np.maximum(up+dn,1e-12)
        if t>=200:s=np.where(s>0,(C[t]<=C[t-4:t+1].mean(0))*1.,((rsi<10)&(C[t]>C[t-199:t+1].mean(0)))*1.)
        S[t]=s
    u=mand(list(L),C,np.ones(C.shape),S,len(L),kosten,(rl*7/5,0),L,drempel=.002);return op_kalender(d0,w,u[0])
def sweep(nr,houd,M):
    # trades van sweep.cpp naar dagrendement in keer het risico (tussentijds op de dagslotkoers)
    uit=None
    for n,sp,gl,nt in M:
        x=subprocess.run([PROG,f'{H4}/{n}.bin',str(sp*KF),str(gl*KF),str(nt*KF),f'houd={houd}','weekend=0',f'trades={nr}'],capture_output=True,text=True,check=True).stdout.split();a=lees(f'{M15}/{n}.bin');d=(a[:,0]//86400).astype(int);d0=d[0];C=np.full(d[-1]-d0+2,np.nan);C[d-d0]=a[:,4]
        for i in range(1,len(C)):C[i]=C[i-1]if np.isnan(C[i])else C[i]
        R=np.zeros(len(C))
        for r in x:
            _,t0,t1,ri,p,af,u=r.split(';');a0,a1=int(t0)//86400-d0,min(int(t1)//86400-d0,len(C)-1);ri=int(ri);vor=float(p);som=0.
            for k in range(a0,a1):g=ri*(C[k]-vor)/float(af);R[k]+=g;som+=g;vor=C[k]
            R[a1]+=float(u)-som
        uit=(d0,R)if uit is None else(d0,uit[1]+R)
    return uit
if __name__=='__main__':
    k=KF;B={}
    B['goud_uur']=uurtrend('GOUD',48,4,2/.875,1.2e-4*k,3e-5*k,1.7e-4*k);B['btc_uur']=uurtrend('BTC',96,3,2/.9,5e-4*k,2e-4*k,5.5e-4*k);B['btc_uur_kort']=uurtrend('BTC',96,3,2/.9,5e-4*k,2e-4*k,5.5e-4*k,-1)
    B['eth_uur']=uurtrend('ETH',96,3,2/.9,8e-4*k,2e-4*k,5.5e-4*k);B['eth_uur_kort']=uurtrend('ETH',96,3,2/.9,8e-4*k,2e-4*k,5.5e-4*k,-1)
    B['goud_dag_koop']=dagmand(['GOUD'],False,1e-4*k,1.7e-4*k,0);B['goud_dag_beide']=dagmand(['GOUD'],True,1e-4*k,1.7e-4*k,.3e-4*k)
    I=['US100','US500','GER40','JP225'];B['index_dag_koop']=dagmand(I,False,1e-4*k,1.6e-4*k,0);B['index_dag_beide']=dagmand(I,True,1e-4*k,1.6e-4*k,.6e-4*k);B['index_dip']=dip(I,1e-4*k,1.6e-4*k)
    B['sweep_h4']=sweep(524,20*86400,[('BTC',5e-4,2e-4,5.5e-4),('ETH',8e-4,2e-4,5.5e-4)]);B['sweep_h4_be']=sweep(536,20*86400,[('BTC',5e-4,2e-4,5.5e-4),('ETH',8e-4,2e-4,5.5e-4)])
    np.savez(UIT,**{n+'_'+q:x for n,(d,r)in B.items()for q,x in(('d0',d),('r',r))})
