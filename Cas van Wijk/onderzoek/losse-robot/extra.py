# Ronde 153: trades van de sweep (bitcoin, ether) en van zwak slot (vier Amerikaanse indexen) met hun verloop per uur, voor `extra=` in sim.cpp. extra.py <uit.bin> [kostenfactor] [weekend] [door]
# Vrijdag gaat alles dicht (sweep 23 uur servertijd, zwak slot 15.55 uur New York); met 'weekend' loopt de sweep door, met 'door' (ronde 155, challenge) houdt ook zwak slot over het weekend vast en koopt hij alleen vrijdag niet nieuw. Omgeving TVW_DATA zoals in prive/basis.py.
import sys,os,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(H,'..','prive'),os.path.join(H,'..','breed')]
UIT=sys.argv[1];K=float(sys.argv[2])if len(sys.argv)>2 else 1.;WE='weekend'in sys.argv;DOOR='door'in sys.argv
from basis import S,O
from markt import kosten,SW,laad
DG=86400;wd=lambda t:(int(t)//DG+3)%7 # maandag = 0
rijen=[];telling={}
def bewaar(soort,t0,t1,p,st,r,pad,groep=0):rijen.append((soort,t0,t1,p,st,r,len(pad),groep));rijen.extend(pad)
for m,(n,sp,gl)in enumerate((('BTC',7e-4,2e-4),('ETH',1e-3,2e-4))):
    a=np.fromfile(f'{S}h1/{n}.bin','<f8').reshape(-1,5);t=a[:,0];nt=8.3e-4*K
    for v in range(6):
        for q in O.trades(n,sp,gl,0.,v,2,(),K):
            t0,t1,d,p,af,r=q[:6]
            if t0<1514764800-5*DG:continue
            if not WE and(wd(t0)>=5 or(wd(t0)==4 and t0%DG>=23*3600)):continue
            kost=(sp+2*gl)*K*p/af;i=np.searchsorted(t,t0);j=np.searchsorted(t,t1);eind=t1;uit=r
            if not WE:
                x=int(t0)//DG;vr=(x+(4-wd(t0)))*DG+23*3600
                if vr<t1:
                    y=np.searchsorted(t,vr)
                    if y>=len(t):continue
                    uit=d*(a[y,1]-p)/af-kost;j=y;eind=vr
            nach=lambda s:(int(s)//DG-int(t0)//DG)*nt*p/af
            pad=[(t[x],d*(a[x,4]-p)/af-kost-nach(t[x]),d*((a[x,3]if d>0 else a[x,2])-p)/af-kost-nach(t[x]))for x in range(i,j)]
            be=q[6]if q[6]>0 else 1e18 # verloop nooit slechter dan de stop
            pad=[(s,max(c,(-1 if s<be else 0)-kost-nach(s)),max(l,(-1 if s<be else 0)-kost-nach(s)))for s,c,l in pad]
            bewaar(m,t0,eind,d*p,af,uit-nach(eind),pad,v);telling.setdefault(n,[]).append((t0,uit-nach(eind)))
M=S+'npz'
for m,n in enumerate(('US500','US100','US30','US2000')):
    d=laad(M,n);T=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert('America/New_York');mn=np.asarray(T.hour*60+T.minute);lok=np.asarray(T.tz_localize(None).as_unit('s').asi8);dg=lok//DG;srv=lok+7*3600;o,h,l=d['o'],d['h'],d['l'];k=kosten(M,n)*K;sw=SW[n][0]*K
    i=np.flatnonzero(mn==955);i=i[(dg[i]+3)%7<5];st={dg[x]:x for x in np.flatnonzero(mn==570)};c=pd.Series(o[i]);v=np.log(c).diff().rolling(14).std();v=np.maximum(v,v.rolling(250,min_periods=60).median()/2).shift().to_numpy();op=None
    for j,x in enumerate(i):
        a=st.get(dg[x]);z=.5
        if a is not None and x-a>=40:H_,L_=h[a:x].max(),l[a:x].min();z=(o[x]-L_)/(H_-L_)if H_>L_ else .5
        vr=(dg[x]+3)%7==4 or j+1>=len(i)or(dg[i[j+1]]+3)%7<(dg[x]+3)%7 # laatste beursdag van de week
        if op is not None and(z>=.8 or(vr and not DOOR)):
            y=op;nach=lambda s:(srv[s]//DG-srv[y]//DG)*sw/w;f=lambda pr,s:(pr/o[y]-1)/w-k/w-nach(s);pad=[]
            U=srv[y:x]//3600;g=np.flatnonzero(np.r_[True,np.diff(U)>0]);g=np.r_[g,len(U)]
            for b,e in zip(g[:-1],g[1:]):pad.append((U[b]*3600.,f(d['c'][y+e-1],y+b),f(l[y+b:y+e].min(),y+b)))
            r=f(o[x],x);bewaar(2+m,srv[y],srv[x],o[y],w*o[y],r,pad);telling.setdefault(n,[]).append((srv[y],r));op=None
        elif op is None and z<.2 and not vr and v[j]>0:op=x;w=v[j]
A=[]
for r in rijen:A.extend(r if len(r)==8 else r)
np.array(A,'<f8').tofile(UIT)
# dagschommeling van de munten voor het dagelijkse plafond
with open(UIT+'.sd','w')as f:
    for n in('BTC','ETH'):
        C,sd=O.koers(n)
        for x in range(len(sd)):f.write(f'{["BTC","ETH"].index(n)} {O.D0+x} {C[x]:.2f} {sd[x]:.6f}\n')
for n,L in telling.items():
    L=np.array(L);y=1970+L[:,0]/31556952
    print(f'{n:7} {len(L):5} trades, gemiddeld {L[:,1].mean():+.3f} |',' '.join(f'{j}:{L[(y>=j)&(y<j+1),1].sum():+.0f}'for j in range(2018,2027)),flush=True)
