# C: uitslag na kosten. Instap als |verwachting| > drempel x hoge kosten; vasthouden tot de termijn na het laatste signaal, of tot het omdraait; gelijk risico per markt.
import os
import sys,glob,re,numpy as np;from concurrent.futures import ProcessPoolExecutor
S=os.environ['WERKMAP'].rstrip('/')+'/';U=S+'r109/';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','breed'));sys.dont_write_bytecode=True;import markt
van,tot=int(sys.argv[1]),int(sys.argv[2]);NM='US500 US100 US30 US2000 GER40 UK100 FRA40 EU50 JP225 AUS200 HK50 WTI BRENT NATGAS EURUSD GBPUSD USDJPY USDCHF USDCAD AUDUSD NZDUSD EURGBP EURJPY GBPJPY XAU'.split();GRP=np.array([0]*4+[1]*4+[2]*3+[3]*3+[4]*7+[5]*3+[6]);GN=['VS','Europa','Azie','Energie','Valuta','Kruis','Goud']
m=np.load(U+'k/c1_m.npz');z=np.load(U+'k/c1_px.npz');PX,OK,DAG,JR,UNY=z['X'],z['ok'],z['dag'],z['jr'],z['uny'];KST=np.array([markt.kosten(S+'r99/npz',n) if n!='XAU' else .00015 for n in NM])
mk,uu,sc,sg,naar=m['mk'],m['uu'],m['sc'].astype(float),m['sg'].astype(float),m['naar'].astype(float);uren=np.flatnonzero((JR>=van)&(JR<=tot));u0,u1=uren[0],uren[-1]+1;D=DAG[u0:u1];dd,di=np.unique(D,return_inverse=True);jd=np.array([JR[u0:u1][di==i][0] for i in range(0)]) if 0 else (dd.astype('datetime64[D]').astype('datetime64[Y]').astype(int)+1970);wk=((dd+3)%7)<5
def lees(h):
    T,L,Bm=[],[],[]
    for f in sorted(glob.glob(f'{U}uit/C3/20??_{h}.npz')):
        y=int(re.search(r'(\d{4})_',f.split('/')[-1]).group(1))
        if y<van-1 or y>tot: continue
        q=np.load(f);T.append(q['te']);L.append(q['lin']);Bm.append(q['bo'])
    return np.concatenate(T),np.concatenate(L).astype(float),np.concatenate(Bm).astype(float)
def doe(a):
    h,mod,dr=a;te,l,b=lees(h);p={'lineair':l,'bomen':b,'samen':(l+b)/2}[mod];H=(1.,4.,None)[h];e=p*sc[te]*np.sqrt(np.minimum(naar[te],H) if H else naar[te]);n=u1-u0;uit=np.zeros((len(NM),4,len(dd)));tr=np.zeros(len(NM));uurs=np.zeros(len(NM))
    for j in range(len(NM)):
        k=mk[te]==j;i=uu[te][k]-u0;g=(i>=0)&(i<n);i=i[g];ex=np.zeros(n);ex[i]=e[k][g];s=np.zeros(n);s[i]=sg[te][k][g];ok=OK[j,u0:u1];c=KST[j];sig=np.where(ok&(np.abs(ex)>dr*2*c),np.sign(ex),0)
        pos=np.zeros(n);q=0.;t=0;hh=int(H) if H else 99;ny=UNY[u0:u1];w=np.zeros(n);cw=0.;x=0.
        for r in range(n):
            if H is None and ny[r]==17: q=0.
            if sig[r]!=0:
                if q==0 or sig[r]!=q: cw=1/(s[r]*np.sqrt(24))
                q=sig[r];t=hh
            elif q!=0:
                if t<=0 and ok[r]: q=0.
            t-=1;pos[r]=q*cw if q else 0.
        px=PX[j,u0:min(u1+1,PX.shape[1])];ret=np.zeros(n);d=np.diff(px)[:n];ret[:len(d)]=np.nan_to_num(d);br=pos*ret;ko=np.abs(np.diff(np.r_[0.,pos]))*c/2
        for a_,f in enumerate((0,1,2,3)): uit[j,a_]=np.bincount(di,br-f*ko,minlength=len(dd))
        tr[j]=(np.diff(np.r_[0.,pos])!=0).sum()/2;uurs[j]=(pos!=0).mean()
    return a,uit,tr,uurs
def sh(x): return x.mean()/x.std()*np.sqrt(252) if x.std()>0 else np.nan
def tw(x): return x.mean()/x.std()*np.sqrt(len(x)) if x.std()>0 else np.nan
if __name__=='__main__':
    V=[(h,mo,dr) for h in range(3) for mo in ('lineair','bomen','samen') for dr in (1.,2.)]
    with ProcessPoolExecutor(3) as E: R=list(E.map(doe,V))
    yy=np.unique(jd);hf=jd[wk]<(van+tot+1)/2;print(f'{van}-{tot}: Sharpe per jaar bruto/echt/hoog/x3, t bij hoog, helften bij hoog | per jaar hoog')
    for (h,mo,dr),u,tr,uu_ in R:
        P=u.sum(0)[:,wk];print('%-5s %-8s drempel %.0f: trades/jaar %6.0f | %+.2f %+.2f %+.2f %+.2f | t %+.1f | %+.2f/%+.2f | '%(('1u','4u','slot')[h],mo,dr,tr.sum()/len(yy),*[sh(P[a]) for a in range(4)],tw(P[2]),sh(P[2][hf]),sh(P[2][~hf]))+' '.join('%+.1f'%sh(P[2][jd[wk]==y]) for y in yy))
    print('per groep, Sharpe bruto/echt/hoog (trades per jaar)')
    for (h,mo,dr),u,tr,uu_ in R:
        if mo=='samen': print('%-5s drempel %.0f '%(('1u','4u','slot')[h],dr)+' | '.join('%s %+.1f/%+.1f/%+.1f (%d)'%(GN[g],*[sh(u[GRP==g].sum(0)[a][wk]) for a in (0,1,2)],tr[GRP==g].sum()/len(yy)) for g in range(7)))
    np.savez(f'{U}uit/C3/uit_{van}.npz',dd=dd,**{f'{h}_{mo}_{int(dr)}':u for (h,mo,dr),u,_,_ in R})
