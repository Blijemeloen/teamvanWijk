# Ronde 149 E: zelfde sweep op bitcoin en ether, andere manier van sluiten en van omvang. omvang.py <map h4> <map h1> <sweep-programma> <van> <tot>
import sys,os,subprocess,warnings,numpy as np
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore',category=RuntimeWarning);sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from maten import *
H4,H1,PROG=sys.argv[1:4];OUDC=1514764800;M=[('BTC',5e-4,2e-4,5.5e-4),('ETH',8e-4,2e-4,5.5e-4)];D0,D1=16801,20789;DAG=np.arange(D0,D1);J=jaren(DAG)
nr=lambda s,be:((((s*3+2)*15+12+be)*3+1)*2) # niveau s, omslag van structuur, geen doel, trend mee, hele dag
def trades(n,sp,gl,nt,s,be=2,opt=(),kf=1.,houd=20,map4=None):
    f=lambda a,b:[tuple(float(x)for x in q.split(';')[1:])for q in subprocess.run([PROG,f'{map4 or H4}/{n}.bin',str(sp*kf*a),str(gl*kf*b),str(nt*kf),f'houd={houd*86400}','weekend=0','betijd',f'trades={nr(s,be)}',*opt],capture_output=True,text=True,check=True).stdout.split()]
    return[q for q in f(6,5)if q[0]<OUDC]+[q for q in f(1,1)if q[0]>=OUDC] # begin, eind, richting, prijs, stopafstand, uitkomst in R, moment van break-even
def koers(n):
    a=np.fromfile(f'{H1}/{n}.bin','<f8').reshape(-1,5);d=(a[:,0]//86400).astype(int);C=np.full(D1-D0+40,np.nan);b=(d>=D0-40)&(d<D1);C[d[b]-D0+40]=a[b,4]
    for i in range(1,len(C)):C[i]=C[i-1]if np.isnan(C[i])else C[i]
    r=np.r_[0,np.diff(np.log(C))];return C[40:],np.array([np.nanstd(r[i+20:i+40])for i in range(D1-D0)]) # slot per dag, schommeling van de 20 dagen ervoor
def dagen(T,C,sd=None,plaf=None):
    # dagrendement in keer het risico; plaf = hoogste dagschommeling van alle open trades samen, in keer het risico
    R=np.zeros(D1-D0);P=np.zeros(D1-D0);K=np.zeros(D1-D0)
    for t0,t1,d,p,af,u,_ in T:
        a0,a1=int(t0)//86400-D0,int(t1)//86400-D0
        if a0<0 or a0>=D1-D0:continue
        a1=min(a1,D1-D0-1);k=np.arange(a0,a1);w=C[a0:a1];v=np.r_[p,w[:-1]]if a1>a0 else w;g=d*(w-v)/af;R[k]+=g;R[a1]+=u-g.sum();P[a0:a1]+=d/af
    if plaf is None:return R
    x=np.abs(P)*C*sd;f=np.where(x>plaf,plaf/np.maximum(x,1e-12),1.);f=np.r_[1,f[:-1]];return R*f # de omvang van vandaag volgt uit de stand van gisteren
def robot(T,C,sd,plaf,kst,begin=1.):
    # zoals een robot het doet: aan het eind van elke dag alle open trades van deze munt evenveel kleiner als ze samen meer dan plaf x risico per dag schommelen. Nooit weer groter. Met kosten.
    N=D1-D0;R=np.zeros(N);start=[[]for _ in range(N)];op=[];om=0.
    for q in T:
        a=int(q[0])//86400-D0
        if 0<=a<N:start[a].append(q)
    for k in range(N):
        blijft=[]
        for w,q,vor,som in op+[[begin,q,q[3],0.]for q in start[k]]:
            if int(q[1])//86400-D0<=k:R[k]+=w*(q[5]-som)
            else:g=q[2]*(C[k]-vor)/q[4];R[k]+=w*g;blijft.append([w,q,C[k],som+g])
        op=blijft;x=abs(sum(w*q[2]/q[4]for w,q,_,_ in op))*C[k]*sd[k]
        if x>plaf:
            c=plaf/x;dag=k+D0;f=(1-c)*sum(w/q[4]for w,q,_,_ in op)*C[k];R[k]-=f*(kst[0]*(3 if dag<17532 else .5)+kst[1]*(5 if dag<17532 else 1));om+=f
            for t in op:t[0]*=c
    return R
def dubbel(L): # zelfde kaars en richting = een trade (de krapste stop telt niet apart)
    U={}
    for T in L:
        for q in T:U.setdefault((q[0],q[2]),q)
    return[[U[k]for k in sorted(U)]]
def hoogstens(L,n):
    T=sorted(q for t in L for q in t);op=[];uit=[]
    for q in T:
        op=[e for e in op if e>q[0]]
        if len(op)<n:uit.append(q);op.append(q[6]if q[6]>0 else q[1]) # risico staat open tot break-even of sluiten
    return[uit]
if __name__=='__main__':
    van,tot=int(sys.argv[4]),int(sys.argv[5]);KO={m[0]:koers(m[0])for m in M}
    def reeks(opt=(),plaf=None,maak=None,be=2,rob=None):
        r=0
        for m in M:
            with ThreadPoolExecutor(3)as e:L=list(e.map(lambda s:trades(*m,s,be,opt),range(6)))
            if maak:L=maak(L)
            A=[q for t in L for q in t];r=r+(robot(A,*KO[m[0]],rob,m[1:3])if rob else dagen(A,*KO[m[0]],plaf))
        return r
    def schaal(r,v):
        a,b=0.,1.
        for _ in range(40):
            c=(a+b)/2
            if(c*r).min()<=-1 or -val(c*r)>v:b=c
            else:a=c
        return a
    V={'basis (break-even +1)':{},'zonder break-even':dict(be=0),**{f'E1 plafond {p} R per dag':dict(plaf=p)for p in(1,2,3)},**{f'E2 stop op {k} kaarsen':dict(opt=(f'volg={k}',))for k in(30,60,90)},**{f'E3 helft vast vanaf +{h}':dict(opt=(f'half={h}',))for h in(2,3,5)},**{f'E1 echt, plafond {p} R':dict(rob=p)for p in(.5,1,1.5,2,3,4)},'E4 geen dubbele':dict(maak=dubbel),'E1 echt 2 R zonder BE':dict(rob=2,be=0),'E1 echt 2 R en E4':dict(rob=2,maak=dubbel),'E1 echt 2 R en E5 3':dict(rob=2,maak=lambda L:hoogstens(L,3)),**{f'E5 hoogstens {n} met risico':dict(maak=lambda L,n=n:hoogstens(L,n))for n in(2,3,5)}}
    h=(van+tot)//2
    for n,k in V.items():
        r=reeks(**k);z=(J>=van)&(J<=tot);u=[]
        for q in(z,z&(J<=h),z&(J>h)):s=schaal(r[q],.25);u.append(100*(np.prod(1+s*r[q])**(30.4375/q.sum())-1))
        s=schaal(r[z],.25);print(f'{n:30} Sharpe {sharpe(r[z]):.2f} | per maand bij 25% val: alles {u[0]:.2f} eerste helft {u[1]:.2f} tweede helft {u[2]:.2f} | risico per trade {100*s:.2f}% |',' '.join(f'{y%100}:{100*(np.prod(1+s*r[J==y])-1):+.0f}'for y in range(van,tot+1)))
