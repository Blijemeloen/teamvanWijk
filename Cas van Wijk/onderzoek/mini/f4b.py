# F4 verder: waar zit het effect 'mee met de sterkste van de dag'? alleen kiesjaren
import os
import numpy as np,warnings,sys;warnings.filterwarnings('ignore')
sys.argv=['x'];src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'f4.py')).read();exec(src[:src.index("uit=[];k=")])
k=(D<=20221231);k[:30]=False;no=np.full_like(sl,np.nan);no[:,:-1]=O[:,1:,5];n15=np.full_like(sl,np.nan);n15[:,:-1]=O[:,1:,30]
def stuk(z,y,m,N=5,drop=()):
    y=np.where(np.abs(y)>4000,np.nan,y);g=np.isfinite(z)&np.isfinite(y)
    for s in drop: g[SY.index(s)]=False
    dd=k&(g.sum(0)>=20);q=np.where(g,z,-np.inf)[:,dd];yy=np.where(g,y,0)[:,dd];n=g[:,dd].sum(0);o=np.argsort(-q,0);t=np.take_along_axis(yy,o,0);al=yy.sum(0)/n
    top=t[:N].mean(0)-al;bot=al-np.array([t[n[i]-N:n[i],i].mean() for i in range(len(n))]);return top,bot,al,D[dd]
T=lambda b:b.mean()/(b.std(ddof=1)/np.sqrt(len(b)))
print('mee met de 5 sterkste, tegen de 5 zwakste (sinds opening, gedeeld door eigen beweging). bp per been, boven het gemiddelde aandeel')
for m0 in (30,60,90,120,180,240,300,360,385):
    p=C[:,:,m0-1];z=np.log(p/op)/vol;e=O[:,:,m0];rij=[]
    for nm,y in (('tot slot',np.log(sl/e)),('slot->09:35',np.log(no/sl)),('09:35->10:00',np.log(n15/no))):
        a,b,_,_=stuk(z,y*1e4,m0);rij.append('%s sterk %+5.1f (t %+4.1f) zwak %+5.1f (t %+4.1f)'%(nm,a.mean(),T(a),b.mean(),T(b)))
    print('%02d:%02d'%((570+m0)//60,(570+m0)%60),' | '.join(rij))
m0=120;z=np.log(C[:,:,m0-1]/op)/vol;y=np.log(no/O[:,:,m0])*1e4
for N in (1,2,3,5,8): a,b,_,_=stuk(z,y,m0,N);print('11:30 -> 09:35 beste',N,'sterk %+.1f (t %+.1f) zwak %+.1f (t %+.1f)'%(a.mean(),T(a),b.mean(),T(b)))
a,b,al,dd=stuk(z,y,m0,5,('GME','MSTR','TSLA','AMD','NVDA'));print('zonder GME MSTR TSLA AMD NVDA: sterk %+.1f (t %+.1f) zwak %+.1f (t %+.1f)'%(a.mean(),T(a),b.mean(),T(b)))
a,b,al,dd=stuk(z,y,m0);j=dd//10000
print('per jaar sterk/zwak/gemiddeld aandeel:',' '.join('%d %+.0f/%+.0f/%+.0f'%(q,a[j==q].mean(),b[j==q].mean(),al[j==q].mean()) for q in np.unique(j)))
# drempel: alleen als |z| groot is, losse trades, bruto en marktneutraal
g=np.isfinite(z)&np.isfinite(y)&k[None,:];al=np.nanmean(np.where(g,y,np.nan),0)
for th in (.5,1,1.5,2,3):
    for s in (1,-1):
        q=g&(s*z>th);v=(s*(y-al))[q];w=(s*y)[q];d=np.broadcast_to(np.arange(nD),q.shape)[q];u,i=np.unique(d,return_inverse=True);dg=np.bincount(i,v)/np.bincount(i);print('|z|>%.1f %s n %6d marktneutraal %+6.1f bp (t per dag %+.1f) bruto %+6.1f'%(th,'koop  ' if s>0 else 'verkoop',q.sum(),v.mean(),T(dg),w.mean()))
