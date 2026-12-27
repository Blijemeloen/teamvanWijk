# Ronde 149 B1: dagmand van Donchian-kanalen op de meest verhandelde munten van dat moment (Zarattini, Pagani en Barbon 2025), ook verdwenen munten.
# munten.py <map met <MUNT>USDT_1d.csv van Binance> <uit.npz> [map met <MUNT>.csv: dag,slotkoers van vóór Binance (Gemini, Kraken)]. Kolommen: opentijd, o, h, l, c, volume, sluittijd, volume in dollar.
import sys,os,glob,numpy as np
LEN=[5,10,20,30,60,90,150,250,360]
WEG={'PAXG','XAUT','WBTC','WBETH','BETH','BNSOL','TUSD','USDC','BUSD','USDP','PAX','FDUSD','DAI','UST','USTC','EUR','GBP','AUD','USDS','USDSB','SUSD','AEUR','EURI','XUSD','USD1','USDE','BFUSD','USTC','RLUSD','JPY','TRY'}
def lees(m,extra=None):
    R={}
    for p in sorted(glob.glob(m+'/*USDT_1d.csv')):
        n=os.path.basename(p)[:-11]
        if n in WEG:continue
        x=[r.split(',')for r in open(p)if r and r[0].isdigit()]
        if len(x)<30:continue
        t=np.array([float(r[0])for r in x]);t=np.where(t>1e14,t/1e6,t/1e3);R[n]=((t//86400).astype(int),np.array([float(r[4])for r in x]),np.array([float(r[7])for r in x]))
    if extra: # aan elkaar gelijmd op de eerste dag van Binance; volume onbekend, dus 1: die munten doen mee zolang er nog geen tien andere zijn
        for n in list(R):
            p=f'{extra}/{n}.csv'
            if not os.path.exists(p):continue
            x=np.array([[float(q)for q in r.split(',')]for r in open(p)]);t,c,v=R[n];k=np.searchsorted(x[:,0],t[0]);k=min(k,len(x)-1)
            if x[k,0]<t[0]-3:continue
            j=x[:,0]<t[0];R[n]=(np.r_[x[j,0].astype(int),t],np.r_[x[j,1]*c[0]/x[k,1],c],np.r_[np.ones(j.sum()),v])
    d0=min(r[0][0]for r in R.values());d1=max(r[0][-1]for r in R.values());N=sorted(R);C=np.full((d1-d0+1,len(N)),np.nan);V=C.copy()
    for i,n in enumerate(N):t,c,v=R[n];C[t-d0,i]=c;V[t-d0,i]=v
    return N,d0,C,V
def rol(X,n,f):
    P=np.concatenate([np.full((n-1,X.shape[1]),np.nan),X]);return f(np.lib.stride_tricks.sliding_window_view(P,n,axis=0),axis=2) # nan zolang er geen n dagen zijn
def standen(C,kort):
    # per kanaal: 1 = lang (slot is het hoogste van n dagen, eruit onder het midden dat alleen omhoog schuift), -1 = kort (spiegelbeeld)
    S=np.zeros(C.shape)
    for n in LEN:
        U=rol(C,n+1,np.max);L=rol(C,n+1,np.min);M=(U+L)/2;s=np.zeros(C.shape[1]);st=np.zeros(C.shape[1])
        for t in range(len(C)):
            c=C[t];g=~np.isnan(U[t]);st=np.where(s>0,np.fmax(st,M[t]),np.where(s<0,np.fmin(st,M[t]),st));s=np.where(np.isnan(c)|((s>0)&(c<st))|((s<0)&(c>st)),0,s)
            op=g&(c>=U[t])&(s<=0);s=np.where(op,1,s);st=np.where(op,M[t],st)
            if kort:ne=g&(c<=L[t])&(s>=0);s=np.where(ne,-1,s);st=np.where(ne,M[t],st)
            S[t]+=s/len(LEN)
    return S
def mand(N,C,V,S,top,kosten,rente,namen=None,rust=.1,sper=60,drempel=.01):
    T,K=C.shape;r=np.zeros((T,K));r[1:]=np.nan_to_num(C[1:]/C[:-1]-1);sd=rol(np.where(np.isnan(C),np.nan,r),sper,np.std);liq=rol(V,30,np.median);w=np.zeros(K);uit=np.zeros(T);om=np.zeros(T);bl=np.zeros(T);rl,rs=rente if isinstance(rente,tuple)else(rente,rente)
    for t in range(1,T):
        uit[t]=w@r[t]-np.maximum(w,0).sum()*rl-np.maximum(-w,0).sum()*rs;w=w*(1+r[t])/(1+uit[t]);ok=~np.isnan(C[t])&~np.isnan(sd[t])&(sd[t]>drempel)&~np.isnan(liq[t])
        if namen is not None:ok&=np.isin(N,namen);k=np.flatnonzero(ok)
        else:k=np.flatnonzero(ok);k=k[np.argsort(-liq[t][k])[:top]]
        doel=np.zeros(K);
        if len(k):doel[k]=np.clip(S[t][k]*.01/sd[t][k],-1.5,1.5)/top # 1% schommeling per dag per munt, gedeeld door het aantal munten
        nieuw=np.where((np.abs(doel-w)>rust*.01/top/np.maximum(np.nan_to_num(sd[t],nan=1),1e-3))|(doel==0),doel,w);om[t]=np.abs(nieuw-w).sum();uit[t]-=om[t]*(kosten[t]if np.ndim(kosten)else kosten);w=nieuw;bl[t]=np.abs(w).sum()
    return uit,om,bl
if __name__=='__main__':
    N,d0,C,V=lees(sys.argv[1],sys.argv[3]if len(sys.argv)>3 else None);print(len(N),'munten',len(C),'dagen vanaf',np.datetime64(int(d0),'D'));L=standen(C,False);B=standen(C,True);D={'dag':d0+np.arange(len(C))}
    # beurs: 0,15% per kant, geen rente. MT5-broker: 0,25% per kant en 20% rente per jaar op alles wat openstaat
    for w,(k,q)in{'beurs':(.0015,0),'mt5':(.0025,.2/365)}.items():
        k=np.where(D['dag']<17532,2*k,k) # voor 2018 dubbele kosten
        for n,S in(('koop',L),('beide',B)):
            for lab,top,nm in(('top10',10,None),('top20',20,None),('btceth',2,['BTC','ETH'])):D[f'{w}_{n}_{lab}']=np.stack(mand(N,C,V,S,top,k,q,nm))
    np.savez(sys.argv[2],**D);print('klaar')
