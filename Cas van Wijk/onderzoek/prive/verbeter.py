# Ronde 150 B: dezelfde sweep van bitcoin en ether, steeds met een verandering. verbeter.py <map h4> <map h1> <sweep-programma> <map volume> [controle=<naam>;<naam>] [toeval]
# Zonder 'controle' laat het alleen 2016-2021 zien. Volume: npy per munt met [t, o, h, l, c, volume, agressief gekocht] per uur (volume.py).
import sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
H4,H1,PROG,VOL=sys.argv[1:5];MEER=sys.argv[5:];sys.argv=['x',H4,H1,PROG];import omvang as O
from maten import *
J,D0,N,DAG=O.J,O.D0,len(O.DAG),O.DAG;KO={m[0]:O.koers(m[0])for m in O.M}
def sweeps(opt=(),map4=None,houd=20,be=2):return{m[0]:[q for v in range(6)for q in O.trades(*m,v,be,('meer',*opt),1.,houd,map4)]for m in O.M} # begin, eind, richting, prijs, stop, uitkomst, break-even, kaars van de sweep, kaars van de omslag
def robot(T,plaf=2.,samen=None,w=None):
    # als omvang.robot, met een gewicht per trade; samen = een plafond voor alle munten bij elkaar
    R=np.zeros(N);M=[m[0]for m in O.M];kst={m[0]:m[1:3]for m in O.M};start={n:[[]for _ in range(N)]for n in M};op={n:[]for n in M}
    for n in M:
        for i,q in enumerate(T[n]):
            a=int(q[0])//86400-D0;g=1. if w is None else w[n][i]
            if 0<=a<N and g>0:start[n][a].append((g,q))
    for k in range(N):
        netto={}
        for n in M:
            C,sd=KO[n];blijft=[]
            for g,q,vor,som in op[n]+[[g,q,q[3],0.]for g,q in start[n][k]]:
                if int(q[1])//86400-D0<=k:R[k]+=g*(q[5]-som)
                else:x=q[2]*(C[k]-vor)/q[4];R[k]+=g*x;blijft.append([g,q,C[k],som+x])
            op[n]=blijft;netto[n]=sum(g*q[2]/q[4]for g,q,_,_ in blijft)*C[k]*sd[k]if blijft else 0.
        c={n:min(1.,plaf/abs(x))if x else 1. for n,x in netto.items()}if samen is None else dict.fromkeys(M,min(1.,samen/max(abs(sum(netto.values())),1e-12)))
        for n in M:
            if c[n]<1 and op[n]:
                dag=k+D0;f=(1-c[n])*sum(g/q[4]for g,q,_,_ in op[n])*KO[n][0][k];R[k]-=f*(kst[n][0]*(3 if dag<17532 else .5)+kst[n][1]*(5 if dag<17532 else 1))
                for t in op[n]:t[0]*=c[n]
    return R
def bij25(r):
    a,b=0.,1.
    for _ in range(40):
        c=(a+b)/2
        if(c*r).min()<=-1 or -val(c*r)>.25:b=c
        else:a=c
    return 100*(np.prod(1+a*r)**(30.4375/len(r))-1),a
def maat(r,van,tot):z=(J>=van)&(J<=tot);return sharpe(r[z]),bij25(r[z])[0]
# --- dagen: slotkoers per handelsdag uit de 4-uurskaarsen, trend zoals in sweep.cpp, en de rechtheid van de weg
def dagslot(n):
    a=np.fromfile(f'{H4}/{n}.bin','<f8').reshape(-1,5);d=(a[:,0]//86400).astype(int);e=np.flatnonzero(np.r_[np.diff(d)>0,True]);return d[e],a[e,4]
def trend(n,k=50):d,c=dagslot(n);cs=np.r_[0,np.cumsum(c)];return{d[i]:(1 if c[i-1]>(cs[i]-cs[i-k])/k else -1)for i in range(k+1,len(d))}
def recht(n,k):
    d,c=dagslot(n);s=np.r_[0,np.cumsum(np.abs(np.diff(c)))];e=np.full(len(d),np.nan)
    for i in range(k+1,len(d)):e[i]=abs(c[i-1]-c[i-1-k])/max(s[i-1]-s[i-1-k],1e-12) # tot en met gisteren
    u={}
    for i in range(len(d)):
        v=e[max(0,i-365):i];v=v[~np.isnan(v)]
        if len(v)>=100:u[d[i]]=e[i]>np.median(v)
    return u
def volume(n):
    v=np.load(f'{VOL}/{n}USDT.npy');k=(v[:,0]//14400).astype(int);k0=k[0];V=np.bincount(k-k0,v[:,5]);B=np.bincount(k-k0,v[:,6]);cs=np.r_[0,np.cumsum(V)];return k0,V,2*B-V,cs
FILTERS={}
def filters(T):
    F={x:{}for x in('B2 veel volume','B2 koopdruk mee','B3 munten eens','B5 recht 30 dagen','B5 recht 50 dagen','B5 recht 100 dagen')};TR={m[0]:trend(m[0])for m in O.M};A={'BTC':'ETH','ETH':'BTC'}
    for n in T:
        k0,V,net,cs=volume(n);E={k:recht(n,k)for k in(30,50,100)};q=T[n];dg=[int(x[8])//86400 for x in q]
        assert all(TR[n].get(d)==x[2]for d,x in zip(dg,q)),'trend wijkt af van sweep.cpp'
        a=np.array([int(x[7])//14400-k0 for x in q]);b=np.array([int(x[8])//14400-k0 for x in q]);oud=a<180
        F['B2 veel volume'][n]=np.array([1. if o else float(V[i]>(cs[i]-cs[i-180])/180)for i,o in zip(a,oud)])
        F['B2 koopdruk mee'][n]=np.array([1. if o else float(x[2]*net[i:j+1].sum()>0)for i,j,o,x in zip(a,b,oud,q)])
        F['B3 munten eens'][n]=np.array([float(TR[A[n]].get(d,x[2])==x[2])for d,x in zip(dg,q)])
        for k in E:F[f'B5 recht {k} dagen'][n]=np.array([float(E[k].get(d,True))for d in dg])
    return F
def vormlijn(T,r,k):
    c=np.r_[0,np.cumsum(r)];laag=np.zeros(N,bool)
    for i in range(k,N):laag[i]=c[i]<c[i-k+1:i+1].mean() # stand tot en met gisteren tegen het gemiddelde van k dagen
    return{n:np.array([.5 if 0<=int(q[0])//86400-D0<N and laag[int(q[0])//86400-D0]else 1. for q in T[n]])for n in T}
def _toeval(a):
    # willekeurig filter in blokken van 30 dagen dat evenveel trades overslaat (of halveert)
    zaad,deel,laag=a;g=np.random.default_rng(zaad);T=_T;m=np.repeat(g.random(N//30+1),30)[:N];d={n:np.array([min(max(int(q[0])//86400-D0,0),N-1)for q in T[n]])for n in T};alles=np.concatenate([m[d[n]][(d[n]>0)&(J[d[n]]<=2021)]for n in T]);gr=np.quantile(alles,deel)
    return maat(robot(T,w={n:np.where(m[d[n]]<gr,laag,1.)for n in T}),2016,2021)
def _zet(T):global _T;_T=T
def alles():
    T=sweeps();r0=robot(T);U={'nu (plafond 2R per munt)':r0};W={}
    for i,x in((1,'doorbroken niveau'),(2,'halverwege'),(3,'geveegd niveau')):U[f'B1 limiet op {x}']=robot(sweeps((f'limiet={i}',)))
    for x,w in filters(T).items():W[x]=(w,0.);U[x]=robot(T,w=w)
    for p in(2.5,3,3.5):U[f'B4 samen {p}R']=robot(T,samen=p)
    for k in(25,50,100):w=vormlijn(T,r0,k);W[f'B6 vormlijn {k}']=(w,.5);U[f'B6 vormlijn {k}']=robot(T,w=w)
    U['B7 1 uur en 4 uur']=(r0+robot(sweeps((),H1,5)))/2
    return T,U,W
if __name__=='__main__':
    T,U,W=alles();toets=sum(O.robot([q for q in T[m[0]]],*KO[m[0]],2,m[1:3])for m in O.M);print('controle: zelfde als omvang.robot, grootste verschil',np.abs(toets-U['nu (plafond 2R per munt)']).max())
    con=[x[9:].split(';')for x in MEER if x.startswith('controle=')];con=con[0]if con else[]
    b=[maat(U['nu (plafond 2R per munt)'],*p)for p in((2016,2018),(2019,2021),(2016,2021))]
    for n,r in U.items():
        m=[maat(r,*p)for p in((2016,2018),(2019,2021),(2016,2021))];ok=all(m[i][j]>b[i][j]for i in(0,1)for j in(0,1))and m[2][0]>=b[2][0]+.10
        deel='' if n not in W else f' | slaat over/halveert {100*np.mean(np.concatenate([W[n][0][c][[q[0]<1640995200 for q in T[c]]]<1 for c in T])):.0f}%'
        print(f'{n:30} Sharpe {m[2][0]:.2f} ({m[0][0]:.2f} / {m[1][0]:.2f}) maandwinst bij 25% val {m[2][1]:.2f} ({m[0][1]:.2f} / {m[1][1]:.2f})',' '.join(f'{y%100}:{r[J==y].sum():+.0f}'for y in range(2016,2022)),'| HALVEN EN +0,10 GEHAALD'if ok else'',deel)
    if'toeval'in MEER:
        for n in[x for x in W if x.startswith(('B2','B3','B5 recht 50','B6 vormlijn 50'))]:
            w,laag=W[n];deel=np.mean(np.concatenate([w[c][[q[0]<1640995200 for q in T[c]]]<1 for c in T]))
            with ProcessPoolExecutor(4,initializer=_zet,initargs=(T,))as e:v=np.array(list(e.map(_toeval,[(z,deel,laag)for z in range(200)],chunksize=10)))
            s=maat(U[n],2016,2021);print(f'toeval {n:24} Sharpe {s[0]:.2f} is beter dan {100*(v[:,0]<s[0]).mean():.0f}% van 200 willekeurige filters (middelste {np.median(v[:,0]):.2f}), maandwinst beter dan {100*(v[:,1]<s[1]).mean():.0f}%')
    for n in con:
        for x in('nu (plafond 2R per munt)',n):m=maat(U[x],2022,2026);print(f'CONTROLE 2022-2026 {x:30} Sharpe {m[0]:.2f} maandwinst bij 25% val {m[1]:.2f}',' '.join(f'{y%100}:{U[x][J==y].sum():+.0f}'for y in range(2022,2027)))
