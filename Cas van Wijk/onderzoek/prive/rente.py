# Ronde 150 A: wat scheelt de rente per nacht. rente.py [haal]  (TVW_DATA zoals in basis.py; 'haal' zet de echte funding van Binance in fund/<munt>.npy: [tijd, funding per 8 uur])
import sys,io,zipfile,urllib.request,concurrent.futures as cf,numpy as np
def haal(S):
    def web(u):
        for i in range(4):
            try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=25).read()
            except Exception as e:
                if '404'in str(e):return None
    def een(x):
        b=web(f'https://data.binance.vision/data/futures/um/monthly/fundingRate/{x[0]}USDT/{x[0]}USDT-fundingRate-{x[1]}.zip')
        if not b:return x[0],[]
        z=zipfile.ZipFile(io.BytesIO(b));return x[0],[r.split(',')for r in z.read(z.namelist()[0]).decode().strip().split('\n')if r[:1].isdigit()]
    with cf.ThreadPoolExecutor(24)as p:L=list(p.map(een,[(c,f'{y}-{m:02}')for c in('BTC','ETH')for y in range(2019,2027)for m in range(1,13)]))
    for c in('BTC','ETH'):
        a=np.array(sorted((float(r[0])/1e3,float(r[2]))for n,q in L if n==c for r in q));np.save(f'{S}fund/{c}.npy',a);y=a[:,0].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970;print(c,len(a),'gemiddeld per jaar in %:',{int(q):round(float(a[y==q,1].mean()*3*365*100),1)for q in np.unique(y)})
if len(sys.argv)>1 and sys.argv[1]=='haal':
    import os;haal(os.environ['TVW_DATA'].rstrip('/')+'/')
from basis import *
F={c:np.load(f'{S}fund/{c}.npy')for c in('BTC','ETH')}
def funding(T,opslag=0.):
    """rente = echte funding tijdens de trade (koop betaalt, verkoop krijgt) plus een opslag per jaar per kant; voor 2020 de gewone rente. Servertijd naar UTC: min 2,5 uur"""
    u={}
    for n in T:
        t=F[n][:,0];cs=np.r_[0,np.cumsum(F[n][:,1])];L=[]
        for q in T[n]:
            a,b=q[0]-9000,q[1]-9000;k=q[2]*(cs[np.searchsorted(t,b)]-cs[np.searchsorted(t,a)])+opslag/365*(b-a)/86400 if a>=t[0]else(int(q[1]-14400)//86400-int(q[0]-14400)//86400)*.2007/365;L.append((*q[:5],q[5]-k*q[3]/q[4],*q[6:]))
        u[n]=L
    return u
if __name__=='__main__':
    print('controle: grootste verschil met de rente in sweep.cpp',max(abs(a[5]-b[5])for n,L in sweeps(1.).items()for a,b in zip(L,sorted(rente(T0)[n]))));G0={**X,**goud(0.)}
    for lab,T,g in(('nu: 20% / 20%',rente(T0),None),('koop 25% betalen, verkoop 5% krijgen',rente(T0,.25,-.05),None),('koop 16%, verkoop 4%',rente(T0,.16,.04),None),('koop 20%, verkoop 0%',rente(T0,.2007,0),None),('10% / 10%',rente(T0,.1,.1),None),('echte funding vanaf 2020',funding(T0),None),('echte funding + 5% per jaar',funding(T0,.05),None),('munten zonder rente',T0,None),('munten en goud zonder rente',T0,G0)):Q.toon(f'{lab} | 0,49%',E(T,.0049,g));a,e=bijval(T,.30,g);Q.toon(f'   bij 30% val: risico {100*a:.2f}%',e)
