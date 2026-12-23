# onafhankelijke narekening in Python van een rekening uit fut.cpp: Pro50, risico k, filter eg, hoge kosten, hele contracten. Vergelijkt het aantal geslaagde starts.
import sys,numpy as np
f,k,eg,y0,y1,eind=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6];b=open(f,'rb').read();h=np.frombuffer(b,float,3);ns,D0,ng=map(int,h);O=np.frombuffer(b,float,2*ns*88*4,24).reshape(2,ns,88,4);G=np.frombuffer(b,float,ng*12,24+8*2*ns*88*4).reshape(ng,12);SE=[[] for _ in range(ns)]
for g in G: SE[int(g[0])].append(g)
CAP,DOEL,DD,DL,BD,MC=50000.,3000.,3000.,1000.,.5,5;SZ=(10,.1);KO=(2.2e-4,12e-4)
def rek(s,se):
    bal=top=CAP;best=0.
    while s<se:
        L=SE[s]
        if not L: s+=1;continue
        b0=bal;vloer=max(min(CAP,top-DD),b0-DL);op=[];i=0;klaar=False
        for q in range(88):
            while i<len(L) and L[i][2]==q:
                _,m,_,k1,p0,p1,u,w,st,_,dist,dr=L[i];i+=1;m=int(m);fk=k*(1 if st else eg);fk=min(fk,.9/w);ru=u*fk*b0/100/SZ[m];zelf=[p for p in op if p['m']==m and p['dr']==dr];n=max(0,np.floor(sum(p['ru'] for p in zelf)+ru+.5)-sum(p['n'] for p in zelf));n=min(n,np.floor(.009*bal/(SZ[m]*dist)+1e-9));mini=sum(p['n'] if p['m'] else p['n']/10 for p in op);n=min(n,np.floor((MC-mini if m else (MC-mini)*10)+1e-9));n=n if n>=1 else 0
                bal-=KO[m]/2*p0*SZ[m]*n;op.append(dict(m=m,dr=dr,k1=k1,n=n,e=p0,p1=p1,ru=ru))
            laag=nu=bal
            for p in op:
                o,hh,l,c=O[p['m'],s,q];c0=KO[p['m']]/2*p['e']*SZ[p['m']]*p['n'];a=l if p['dr']>0 else hh
                if np.isnan(a) or np.isnan(c): a=c=p['e']
                if p['k1']==q: a=p['p1'];c=p['p1']
                laag+=p['n']*SZ[p['m']]*(a-p['e'])*p['dr']-c0;nu+=p['n']*SZ[p['m']]*(c-p['e'])*p['dr']-c0
            if laag<=vloer: return -1
            for p in [p for p in op if p['k1']==q]: bal+=p['n']*SZ[p['m']]*(p['p1']-p['e'])*p['dr']-KO[p['m']]/2*p['p1']*SZ[p['m']]*p['n']
            op=[p for p in op if p['k1']!=q];w_=nu-CAP;d_=nu-b0
            if (w_>=DOEL and max(best,d_)<=BD*w_) or d_>=BD*DOEL:
                for p in op:
                    c=O[p['m'],s,q,3];c=p['e'] if np.isnan(c) else c;bal+=p['n']*SZ[p['m']]*(c-p['e'])*p['dr']-KO[p['m']]/2*c*SZ[p['m']]*p['n']
                break
        best=max(best,bal-b0);top=max(top,bal)
        if bal<=min(CAP,top-DD) and bal<CAP: return -1
        if bal-CAP>=DOEL and best<=BD*(bal-CAP)+1e-9: return 1
        s+=1
    return 0
dn=lambda s:int(np.datetime64(s,'D').astype(int));E=dn(eind);u=[]
for y in range(y0,y1+1):
    a=dn(f'{y}-01-01');z=min(dn(f'{y}-12-31'),E-90);u.append(sum(rek(max(0,a+int(np.floor((z-a)*q/182+.5))-D0),min(ns,a+int(np.floor((z-a)*q/182+.5))+90-D0))==1 for q in range(183)))
print('narekening in Python:',u,sum(u))
