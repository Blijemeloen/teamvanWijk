# Ronde 101: losse narekening van fibo.cjs op een steekproef. python3 -I -B niveau/fibo_steekproef.py <bin> <uit> <paar> [aantal]
# Zoekt per trade zelf A, B, instap, stop, doel, afloop, trend en sterk niveau op uit de ruwe balken, zonder code uit fibo.cjs of kern.js.
import sys,numpy as np
B,U,P=sys.argv[1:4];N=int(sys.argv[4]) if len(sys.argv)>4 else 600;pip=.01 if P.endswith('JPY') else .0001
t,o,h,l,c,dg,mi=np.fromfile(f'{B}/{P}.f64','<f8').reshape(-1,7).T;X=np.fromfile(f'{U}/{P}.f64','<f8').reshape(-1,12)
dag,st=np.unique(dg,return_index=True);en=np.r_[st[1:],len(dg)];dh,dl,dc=np.maximum.reduceat(h,st),np.minimum.reduceat(l,st),c[en-1];v=np.r_[np.nan,dc[:-1]]
tr=np.where(np.isnan(v),dh-dl,np.maximum(dh,v)-np.minimum(dl,v));atr=np.array([tr[k-20:k].mean() if k>=20 else np.nan for k in range(len(dag))]);d=np.searchsorted(dag,dg)
def punten(z): # alle draaipunten: (bevestigd op balk, balk van het uiterste, prijs, soort)
    a=(z*atr)[d];uit=[];i0=int(np.argmax(~np.isnan(a)));hh,ll,at=h.tolist(),l.tolist(),a.tolist();r=1;e=hh[i0];j=i0
    for i in range(i0+1,len(hh)):
        if r>0:
            if hh[i]>=e:e=hh[i];j=i
            elif e-ll[i]>=at[i]:uit.append((i,j,e,1));r=-1;e=ll[i];j=i
        else:
            if ll[i]<=e:e=ll[i];j=i
            elif hh[i]-e>=at[i]:uit.append((i,j,e,-1));r=1;e=hh[i];j=i
    return np.array(uit)
Q={z:punten(z) for z in(.5,1,2)};rng=np.random.default_rng(101);fib=[.382,.5,.618,.786]
kand=np.flatnonzero(X[:,0]<200000);keus=rng.choice(kand,min(N,len(kand)),replace=False);fout=[];rand=0
for q in keus:
    ID,T,_,k,u,R,inz,nacht,trend,sterk,blok,_=X[q];krap=ID>=100000;x=ID-100000*krap;z=[a for a in(2.,1.,.5) if x>=a*2000][0];f=min(fib,key=lambda y:abs(y-(x-z*2000)/1000));i=int(np.searchsorted(t,T));at=atr[d[i]]
    piv=Q[z];s=piv[(piv[:,0]<i)&(piv[:,3]==-k)];cf,_,A,_=s[-1];cf=int(cf)
    # B tot en met de vorige balk; eerste keer dat de terugloop f haalt moet precies balk i zijn
    top=np.maximum.accumulate(h[cf:i]) if k>0 else np.minimum.accumulate(l[cf:i]);lijn=top-f*(top-A);ver=l[cf+1:i+1] if k>0 else h[cf+1:i+1];raak=(ver<=lijn) if k>0 else (ver>=lijn);eerste=cf+1+int(np.argmax(raak)) if raak.any() else -1
    Bp=top[-1];p=lijn[-1];inst=min(p,o[i]) if k>0 else max(p,o[i]);f2=fib[fib.index(f)+1] if krap else None;stop=(Bp-f2*(Bp-A) if krap else A)-k*.05*at;r=k*(inst-stop);doel=inst+k*3*r
    e=min(len(c),i+8640);S=(l[i:e]<=stop) if k>0 else (h[i:e]>=stop);D=(h[i:e]>=doel) if k>0 else (l[i:e]<=doel);D[0]=False;js=int(S.argmax()) if S.any() else 10**9;jd=int(D.argmax()) if D.any() else 10**9
    if js==jd==10**9:uu,xx,j=2,c[e-1],e-1
    elif js<=jd:j=i+js;uu=0;xx=stop if js==0 else (min(stop,o[j]) if k>0 else max(stop,o[j]))
    else:uu,xx,j=1,doel,i+jd
    tw=np.sign(dc[d[i]-1]-dc[d[i]-21])==k
    ok=eerste==i and uu==u and abs(k*(xx-inst)/r-R)<1e-6 and abs(inst/r-inz)<1e-6*inz and d[j]-d[i]==nacht and tw==(trend>0)
    # sterk niveau: draaipunten van 1 ATR die al bevestigd waren, op een raster van 5 pips. ATR van de dag van de vorige balk, zoals het programma die dan kent.
    ag=atr[d[i-1]];pp=np.floor(Q[1][Q[1][:,0]<i][:,2]/pip+.5);w=max(2.5,.1*ag/pip);rr=1.5*ag/pip;goed=False
    for kk in range(int(np.ceil((p/pip-w)/5-1e-9)),int(np.floor((p/pip+w)/5+1e-9))+1):
        lo,hi=np.ceil(kk*5-w),np.floor(kk*5+w);rl,rh=np.ceil(kk*5-rr),np.floor(kk*5+rr);n=((pp>=lo)&(pp<=hi)).sum();m=hi-lo+1;om=(((pp>=rl)&(pp<=rh)).sum()-n)/(rh-rl+1-m)*m;goed|=bool(n>=5 and (n-om)/np.sqrt(max(om,.5))>=2.5)
    if goed!=(sterk>0):rand+=1
    if not ok:fout.append((int(ID),i,eerste-i,uu,u,k*(xx-inst)/r,R))
print(P,len(keus),'trades nagerekend,',len(fout),'afwijkingen in instap, stop, doel of afloop,',rand,'in sterk niveau',fout[:4])
