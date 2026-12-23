# H: trades van 1.3 (boek13.cjs) omzetten naar sessies van FTMO Futures: 18:00-16:00 New York (servertijd - 7 uur), kwartieren 0..87, ma t/m vr. Schrijft <uit>.bin voor fut.cpp.
import sys,json,numpy as np
f,uit=sys.argv[1:3];J=json.load(open(f+'.json'));W=7*3600e3
def sess(ms): # servertijd -> (sessiedag = dag van het slot, kwartier sinds 18:00, geldig)
    q=np.floor((np.asarray(ms,float)-W)/9e5).astype('int64')+24;d=q//96;k=q%96;return d,k,(k<88)&(((d+3)%7)<5)
D0=None;BAR=[]
for m in (0,1):
    a=np.fromfile(f'{f}.m{m}').reshape(-1,5);d,k,g=sess(a[:,0]);a,d,k=a[g],d[g],k[g];BAR.append((a,d,k))
D0=min(b[1].min() for b in BAR);D1=max(b[1].max() for b in BAR);ns=D1-D0+1;O=np.full((2,ns,88,4),np.nan)
for m,(a,d,k) in enumerate(BAR): O[m,d-D0,k]=a[:,1:5]
# gaten binnen een sessie: laatste slot
for m in (0,1):
    c=O[m,:,:,3]
    for k in range(1,88):
        leeg=np.isnan(c[:,k])&~np.isnan(c[:,k-1])
        for q in range(4): O[m,leeg,k,q]=c[leeg,k-1]
sh=dict(J['sh']);seg=[];weg=0
for i,(m,t,tc,dr,e,x,u,w,tag) in enumerate(J['B']):
    if not tc: tc=1e18
    d,k,g=sess(t);dc,kc,gc=sess(min(tc,4e12));d,k,dc,kc=int(d),int(k),int(dc),int(kc);st=sh.get(int((t)//864e5),1);dist=w/u;eerst=True
    for s in range(d,min(dc,D1)+1):
        if ((s+3)%7)>=5: continue
        b=O[m,s-D0];v=np.flatnonzero(~np.isnan(b[:,3]))
        if len(v)<8: continue
        if s==d and g and not np.isnan(b[k,3]): k0,p0=k,e
        elif s==d and k>=88: continue                     # ontstaan tussen 16:00 en 18:00: volgende sessie openen
        else: k0=int(v[0]);p0=b[k0,0]
        if s==dc and gc and not np.isnan(b[kc,3]): k1,p1=kc,x
        elif s==dc and (k1b:=kc)<88 and gc: k1=int(v[v<=kc][-1]) if (v<=kc).any() else int(v[0]);p1=b[k1,3]
        else: k1=int(v[-1]);p1=b[k1,3]
        if k1<k0: continue
        seg.append((s-D0,m,k0,k1,p0,p1,u,w,st,i,dist,dr))
G=np.array(seg,float);G=G[np.lexsort((G[:,9],G[:,2],G[:,0]))];hd=np.array([ns,D0,len(G)],float);open(uit,'wb').write(hd.tobytes()+O.astype(float).tobytes()+G.tobytes());print(f.split('/')[-1],'sessies',ns,'delen',len(G),'trades',len(J['B']),'per trade %.2f delen'%(len(G)/len(J['B'])),np.datetime64(int(D0),'D'),np.datetime64(int(D1),'D'))
