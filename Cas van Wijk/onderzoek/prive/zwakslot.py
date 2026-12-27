# Ronde 150 C2: zwak slot op Amerikaanse indexen, per dag met open trades erbij. zwakslot.py <npz van ronde 99: 5-minutenkoersen OANDA> <uit.npz>
# Elke beursdag vijf minuten voor het slot (Amerika 15.55 uur New York): staat de koers in de onderste 20% van de dag (vanaf 9.30 uur), dan kopen; staat hij in de bovenste 20%, dan verkopen. Geen stop.
import sys,os,multiprocessing as mp,numpy as np,pandas as pd
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','breed'))
from markt import laad,kosten,SW,SES
VS=['US500','US100','US30','US2000'];EU=['GER40','UK100','FRA40','EU50'];AZ=['JP225','AUS200','HK50'] # EU en AZ: ronde 152, zie landen.py
def dagen(map_,n,koop=.2,verkoop=.8,wacht=0,kf=1.,rente=None,nood=None,klok=None):
    """per beursdag: dag, rendement van een positie met 1 dagbeweging risico (na kosten en rente), omvang aan het eind van de dag (deel van het saldo per 1% dagbeweging), in de markt ja/nee. wacht = kaarsen van 5 minuten later uitvoeren; nood = noodstop zoveel onder de instapkoers; klok = beurstijden van een andere index"""
    zone,begin,slot=SES[klok or n];d=laad(map_,n);T=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert(zone);m=np.asarray(T.hour*60+T.minute);dg=np.asarray(T.tz_localize(None).normalize().as_unit('s').asi8)//86400;o,h,l=d['o'],d['h'],d['l'];k=kosten(map_,n)*kf;sw=SW[n][0]if rente is None else rente/365
    i=np.flatnonzero(m==(np.where(dg>=20032,925,895)if n=='JP225'and not klok else slot-5));i=i[(dg[i]+3)%7<5];i=i[i+wacht<len(o)];S={dg[x]:x for x in np.flatnonzero(m==begin)};c=pd.Series(o[i],dg[i]);v=np.log(c).diff().rolling(14).std();v=np.maximum(v,v.rolling(250,min_periods=60).median()/2).shift(1).to_numpy()
    q=0.;vor=ds=0.;uit=np.zeros((len(i),4));trades=[]
    for j,x in enumerate(i):
        g=dg[x];p=o[x+wacht];r=0.
        if q>0 and nood:
            b=i[j-1]+wacht;y=np.flatnonzero(l[b:x]<=trades[-1][1]*(1-nood))
            if len(y):s=min(trades[-1][1]*(1-nood),o[b+y[0]]);r=q*(s/vor-1)-q*sw-q*k/2;trades[-1]+=[g,s,'nood'];q=0.
        if q>0:r=q*(p/vor-1)-q*sw*(g-dg[i[j-1]]);q*=p/vor;vor=p
        a=S.get(g)
        if a is not None and x-a>=40 and v[j]>0:
            H,L=h[a:x].max(),l[a:x].min();z=(o[x]-L)/(H-L)if H>L else .5
            if q>0 and z>=verkoop:r-=q*k/2;trades[-1]+=[g,p];q=0.
            elif q==0 and z<koop:q=.01/v[j];vor=p;r-=q*k/2;trades.append([g,p])
        uit[j]=g,r,q,q>0
    return uit,trades
def _w(a):return dagen(*a[:2],**a[2])[0]
def reeks(map_,D0,N,per=False,pool=None,wie=VS,**k):
    U=(pool.map if pool else map)(_w,[(map_,n,k)for n in wie]);R=[]
    for u in U:r=np.zeros((N,2));z=(u[:,0]>=D0)&(u[:,0]<D0+N);r[(u[z,0]-D0).astype(int)]=u[z,1:3];R.append(r)
    R=np.stack(R);return R if per else R[:,:,0].mean(0)
if __name__=='__main__':
    from maten import *
    M=sys.argv[1];D0=13514;N=20788-D0;J=jaren(np.arange(D0,D0+N))
    with mp.Pool(4)as p:
        R=reeks(M,D0,N,True,p);np.savez(sys.argv[2],D0=D0,R=R)
        def toon(n,r):print(f'{n:34}',' '.join(f'{sharpe(r[(J>=a)&(J<=b)]):5.2f}'for a,b in((2007,2015),(2016,2021),(2022,2026))),'|',' '.join(f'{y%100:02}:{100*r[J==y].sum():+.0f}'for y in range(2007,2027)))
        print('kosten heen en terug in bp:',{n:round(1e4*kosten(M,n),1)for n in VS},'rente per nacht in bp:',1e4*SW['US500'][0]);print(f'{"Sharpe per kalenderdag":34} 07-15 16-21 22-26 | som per jaar in % bij 1% dagbeweging per index')
        toon('regel uit het plan',R[:,:,0].mean(0))
        for i,n in enumerate(VS):toon('  alleen '+n,R[i,:,0])
        for n,k in(('5 minuten later uitvoeren',dict(wacht=1)),('koop onder 0,10',dict(koop=.1)),('koop onder 0,30',dict(koop=.3)),('verkoop boven 0,5',dict(verkoop=.5)),('verkoop boven 0,7',dict(verkoop=.7)),('verkoop boven 0,9',dict(verkoop=.9)),('dubbele kosten',dict(kf=2)),('kosten x4',dict(kf=4)),('rente 8% per jaar',dict(rente=.08)),('noodstop 5%',dict(nood=.05)),('noodstop 8%',dict(nood=.08)),('noodstop 12%',dict(nood=.12)),('zonder rente',dict(rente=0.))):toon(n,reeks(M,D0,N,pool=p,**k))
        x=R[:,:,1];print('in de markt',(x.max(0)>0)[J>=2016].mean().round(2),'van de dagen; grootste omvang bij 1% dagbeweging per index, samen gedeeld door vier:',x.mean(0).max().round(2),'keer het saldo')
        r=R[:,:,0].mean(0);w=np.argsort(r)[:8];print('slechtste dagen:',' '.join(f'{np.datetime64(int(D0+i),"D")} {100*r[i]:+.1f}%'for i in w));print('diepste val bij 1% dagbeweging per index:',{f'{a}-{b}':f'{100*val(r[(J>=a)&(J<=b)]):.0f}%'for a,b in((2007,2015),(2016,2021),(2022,2026))})
