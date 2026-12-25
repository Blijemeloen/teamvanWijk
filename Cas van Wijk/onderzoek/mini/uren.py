# Ronde 134 B: goud kopen of verkopen op vaste uren (New York), na FTMO-kosten. python3 mini/uren.py <van> <tot>, koersen via TVW_OUD
import numpy as np,sys,os
from zoneinfo import ZoneInfo;from datetime import datetime,timezone
a=np.loadtxt(os.environ['TVW_OUD']+'/XAU_M5.csv',delimiter=',',usecols=(0,1))
t=(a[:,0]//1000).astype(np.int64);o=a[:,1];dag0=t[0]//86400;D=int(t[-1]//86400-dag0)+2
ny=ZoneInfo('America/New_York');off=np.array([int(datetime.fromtimestamp((dag0+d)*86400+43200,timezone.utc).astimezone(ny).utcoffset().total_seconds()) for d in range(D+2)])
P=np.full((D,24),np.nan) # prijs op begin van uur h New York, dag d
for d in range(D):
    for h in range(24):
        u=(dag0+d)*86400+h*3600-off[d];i=np.searchsorted(t,u)
        if i<len(t) and t[i]-u<900:P[d,h]=o[i]
jr=np.array([datetime.fromtimestamp((dag0+d)*86400,timezone.utc).year for d in range(D)]);wd=np.array([(dag0+d+3)%7 for d in range(D)])
print('jaren',jr[0],jr[-1])
def reeks(e,n,k,van,tot):
    d=np.arange(D-1);x=e+n;u=P[d+(x>=24),x%24];r=(u/P[d,e]-1)*1e4*k-1.59-1.2
    over=(e<17)&(x>=17)|((e>=17)&(x>=41));  # over 17.00 New York
    if over:r=r-(1.7 if k>0 else 0.2)*np.where(wd[d]==2,3,1)
    ok=np.isfinite(r)&(jr[d]>=van)&(jr[d]<=tot);return r[ok],jr[d][ok]
T=lambda r:r.mean()/r.std()*len(r)**.5
van,tot=int(sys.argv[1]),int(sys.argv[2]);M={}
for k in(1,-1):
    for e in range(24):
        for n in range(2,22):
            r,_=reeks(e,n,k,van,tot)
            if len(r)>500:M[k,e,n]=(r.mean(),T(r))
bl=[]
for (k,e,n),(g,q) in M.items():
    if 3<=n<=20:
        b=[M.get((k,(e+a)%24,n+c),(-9,0))[0] for a in(-1,0,1) for c in(-1,0,1)];bl.append((q,g,min(b),k,e,n))
for q,g,b,k,e,n in sorted(bl,reverse=True)[:12]:print('koop' if k>0 else 'verkoop','in',e,'uit',(e+n)%24,'gem %.1f bp t %.2f slechtste buur %.1f'%(g,q,b))
r1=[np.nanmean((P[np.arange(D-1)+(h==23),(h+1)%24]/P[:D-1,h]-1)[(jr[:-1]>=van)&(jr[:-1]<=tot)])*1e4 for h in range(24)];print('bp per uur',' '.join('%d:%.1f'%(h,x) for h,x in enumerate(r1)))
