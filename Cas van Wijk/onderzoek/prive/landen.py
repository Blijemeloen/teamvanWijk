# Ronde 152: zwak slot op de beurzen van andere landen. landen.py kies | landen.py newyork (deel B: dezelfde indexen op de klok van New York)   (TVW_DATA zoals in basis.py)
# Alleen 2007-2021 wordt getoond
import sys
from basis import *
import zwakslot as ZS
MAND={'alle':ZS.EU+ZS.AZ,'europa':ZS.EU,'azie':ZS.AZ};D1=13514;N1=20788-D1;J1=jaren(np.arange(D1,D1+N1));H1_,H2_,H3_=(J1<=2015),(J1>=2016)&(J1<=2021),(J1>=2022)&(np.arange(D1,D1+N1)<=20787-10)
ALLES=ZS.VS+ZS.EU+ZS.AZ;RR=lambda **k:bewaard('landen'+''.join(f'_{a}{b}'for a,b in sorted(k.items())),lambda:ZS.reeks(S+'npz',D1,N1,True,wie=ALLES,**k))
kies_=lambda R,L:R[[ALLES.index(n)for n in L]]
def samen(R,L,w=.5):
    """slot-invoer voor rekening.echt: Amerika (1-w) en het nieuwe mandje w, elk even zwaar over zijn indexen"""
    a,b=kies_(R,ZS.VS),kies_(R,L);n=len(a)+len(b);r=np.concatenate([a*(1-w)*n/len(a),b*w*n/len(b)]) if w else a
    k=D0-D1;r=r[:,k:k+len(J)];return np.concatenate([r,np.zeros((len(r),len(J)-r.shape[1],2))],1)
SLT=lambda R,L,w=.5,g=1.:(lambda r:(r[:,:,0],r[:,:,1],g))(samen(R,L,w))
def dekking(n):
    """deel van de beursdagen 2007-2021 met een bruikbare dag (genoeg kaarsen vanaf de opening)"""
    u=ZS.dagen(S+'npz',n)[0];d=u[(u[:,0]>=D1)&(u[:,0]<18993),0];return len(d)/((18993-D1)*5/7)
if __name__=='__main__':
    R=RR()
    if sys.argv[1]=='newyork':
        L=ZS.EU+['JP225','AUS200'];MAND={'zes op de klok van New York':L};R=R.copy();Y=bewaard('landen_ny',lambda:ZS.reeks(S+'npz',D1,N1,True,wie=L,klok='US500',kf=2.))
        for k,n in enumerate(L):R[ALLES.index(n)]=Y[k]
    T=rente(T0);sh=lambda x,m:sharpe(x[m]);am=kies_(R,ZS.VS)[:,:,0].mean(0)
    if sys.argv[1]=='kies':print('dagen met koers rond het slot, 2007-2021:',{n:f'{100*dekking(n):.0f}%'for n in ZS.EU+ZS.AZ},'| kosten heen en terug in bp:',{n:round(1e4*ZS.kosten(S+'npz',n),1)for n in ZS.EU+ZS.AZ});jr=lambda x:' '.join(f'{y%100:02}:{100*x[J1==y].sum():+.0f}'for y in range(2007,2022))
        print(f'{"":26} Sharpe 07-15 | 16-21 | som per jaar in %');print(f'{"Amerika (vier)":26} {sh(am,H1_):.2f} | {sh(am,H2_):.2f} | {jr(am)}');f0=lambda r:E(T,r,slot=SLT(R,[],0))[OUD];a0,e0=bijval(T,f=f0);print(f'   hele rekening 2016-2021 bij 30% val: {Q.maand(e0):.2f}% per maand, risico {100*a0:.2f}%')
        for lab,L in MAND.items():
            x=kies_(R,L)[:,:,0].mean(0);h=.5*am+.5*x;f=lambda r:E(T,r,slot=SLT(R,L))[OUD];a,e=bijval(T,f=f);ok=min(sh(x,H1_),sh(x,H2_))>=.3 and sh(h,H1_)>sh(am,H1_)and sh(h,H2_)>sh(am,H2_)and Q.maand(e)>Q.maand(e0)
            print(f'{lab:26} {sh(x,H1_):.2f} | {sh(x,H2_):.2f} | {jr(x)}\n   half Amerika, half dit mandje: {sh(h,H1_):.2f} | {sh(h,H2_):.2f}; samenhang per week met Amerika {np.corrcoef(*[np.add.reduceat(q[H1_|H2_],np.arange(0,(H1_|H2_).sum(),7))for q in(am,x)])[0,1]:+.2f}; hele rekening 2016-2021 bij 30% val {Q.maand(e):.2f}% per maand, risico {100*a:.2f}%',' GESLAAGD'if ok else' afgewezen')
        print('los, alleen om te laten zien:');[print(f'   {n:8} {sh(R[ALLES.index(n),:,0],H1_):5.2f} | {sh(R[ALLES.index(n),:,0],H2_):5.2f}')for L in list(MAND.values())[:1]for n in L]
