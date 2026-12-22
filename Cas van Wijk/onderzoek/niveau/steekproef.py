# Ronde 100: losse, simpele narekening van de motor op een steekproef. python3 -I -B niveau/steekproef.py <bin> <uit> <paar>. Toont alleen of beide gelijk zijn.
import sys,json,datetime,numpy as np,pandas as pd
rond=lambda x:np.floor(np.asarray(x)+.5)
B,U,P=sys.argv[1:4];pip=.01 if P.endswith('JPY') else .0001;G=5*pip
a=np.fromfile(f'{B}/{P}.f64','<f8').reshape(-1,7);d=pd.DataFrame(a,columns=list('tohlc')+['dag','mi']);K=json.load(open(f'{U}/kolommen.json'));e=pd.DataFrame(np.fromfile(f'{U}/{P}.f64','<f8').reshape(-1,len(K)),columns=K)
D=d.groupby('dag').agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'));vc=D.c.shift();tr=np.maximum(D.h,vc.fillna(D.h))-np.minimum(D.l,vc.fillna(D.l));atr=tr.rolling(20).mean().shift();DN=D.index.to_numpy().astype(int);dat=pd.to_datetime(DN*86400,unit='s')
h,l,c,o,t,dg=(d[k].to_numpy() for k in('h','l','c','o','t','dag'));A=atr.reindex(dg).to_numpy();fout={};tel=0
def chk(k,x,y,tol=1e-6):
    fout.setdefault(k,[0,0]);fout[k][1]+=1
    if not (abs(x-y)<=tol*max(1,abs(y)) or (x!=x and y!=y)):fout[k][0]+=1
# draaipunten: rechttoe rechtaan
Z=[];r=0
for i in range(1,len(h)):
    q=A[i]
    if q!=q:continue
    if r==0:r=1;x=h[i];continue
    if r==1:
        if h[i]>=x:x=h[i]
        elif x-l[i]>=q:Z.append((i,x,dg[i]));r=-1;x=l[i]
    else:
        if l[i]<=x:x=l[i]
        elif h[i]-x>=q:Z.append((i,x,dg[i]));r=1;x=h[i]
Zi=np.array([z[0] for z in Z]);Zp=rond(np.array([z[1] for z in Z])/pip);Zd=np.array([z[2] for z in Z]);pos={int(x):i for i,x in enumerate(DN)}
g=np.random.default_rng(5);ti={x:i for i,x in enumerate(t)}
wk,mk,jk=(DN+3)//7,dat.year*12+dat.month,dat.year
for _,v in e.iloc[np.sort(g.choice(len(e),400,replace=False))].iterrows():
    i=ti[v.t];di=pos[int(v.dag) if 'dag' in v else int(dg[i])];at=A[i];p,s=v.p,int(v.kant);w=max(2.5*pip,.1*at);k=Zi<i;W=lambda q:np.abs(q*pip-p)<=w+1e-9
    chk('atr',v.atr,at);m=k&W(Zp);chk('draaipunten',v.n,m.sum());chk('laatste jaar',v.n1j,(m&(np.array([pos[int(x)] for x in Zd])>=di-250)).sum())
    lo,hi=np.ceil(p/pip-w/pip-1e-9),np.floor(p/pip+w/pip+1e-9);L,H=np.ceil(p/pip-1.5*at/pip-1e-9),np.floor(p/pip+1.5*at/pip+1e-9);bu=(k&(Zp>=L)&(Zp<=H)).sum()-m.sum();chk('omgeving',v.omg,bu/(H-L+1-(hi-lo+1))*(hi-lo+1))
    chk('dagen bezocht',v.dagen,((rond(D.l.to_numpy()[:di]/pip)<=round(p/pip))&(rond(D.h.to_numpy()[:di]/pip)>=round(p/pip))).sum())
    for n,q in(('vd',DN),('vw',wk),('vm',mk),('vj',jk)):
        u=np.asarray(q)[:di];u=u[u<np.asarray(q)[di]]
        j=(np.asarray(q)==u[-1]) if len(u) else None;a1,b1=(D.h[j].max(),D.l[j].min()) if len(u) else (0,0);zf,an=(b1,a1) if s>0 else (a1,b1);chk('top/bodem '+n,v[n],1 if abs(p-zf)<=w else 2 if abs(p-an)<=w else 0)
    chk('trend',v.trend,s*(D.c.iloc[di-1]-D.c.iloc[di-21])/at);chk('uur',v.uur,s*(c[i-12]-p)/at)
    for n,b in(('y25',.25),('y50',.5),('y100',1)):
        y=np.nan
        for j in range(i,min(len(h),i+2880)):
            if (l[j]<=p-b*at) if s>0 else (h[j]>=p+b*at):y=0;break
            if j>i and ((h[j]>=p+b*at) if s>0 else (l[j]<=p-b*at)):y=1;break
        chk(n,v[n],y)
# orderblocks: eerst alle blokken zoeken, daarna per bezoek kijken welke nog gelden
sm=(d.mi.to_numpy().astype(int)+420)%1440;S=e.iloc[np.sort(g.choice(len(e),400,replace=False))]
for n,mm in(('ob1',60),('ob4',240),('obd',1440)):
    key=dg.astype(np.int64)*1440+sm//mm*mm;st=np.r_[0,np.flatnonzero(np.diff(key))+1];en=np.r_[st[1:],len(key)];bo,bc=o[st],c[en-1];bh,bl=np.maximum.reduceat(h,st),np.minimum.reduceat(l,st);ba=A[en-1];X=[]
    for r in(1,-1):
        E,F=(bh,bl) if r>0 else (-bl,-bh);bC,bO=r*bc,r*bo;zw=None
        for j in range(4,len(st)-1):
            if ba[j]!=ba[j]:continue
            q=j-2
            if E[q]>E[q-1] and E[q]>E[q-2] and E[q]>=E[q+1] and E[q]>=E[j]:zw=q
            if zw is not None and bC[j]>E[zw]:
                m=max(i for i in range(zw,j+1) if F[i]==F[zw:j+1].min());v=[i for i in range(zw,m+1) if bC[i]<bO[i]];y=v[-1] if v else m;X.append((r,j,min(bl[y],bh[y]),bh[y],(bC[j]-E[y])/ba[j]));zw=None
    for _,v in S.iterrows():
        i=ti[v.t];jn=np.searchsorted(st,i,'right')-1;s=int(v.kant);f=q=0
        for r,j,zl,zh,x in X:
            if r!=s or j>=jn or not zl<=v.p<=zh:continue
            z=slice(j+1,jn)
            if (bc[z]<zl).any() if r>0 else (bc[z]>zh).any():continue
            x=max(.01,x)
            if (bl[z]<=zh).any() if r>0 else (bh[z]>=zl).any():q=max(q,x)
            else:f=max(f,x)
        chk('orderblock '+n,v[n],f if f else -q)
# volledigheid: alle bezoeken aan 12 willekeurige niveaus, los gezocht
KS=g.choice(np.unique(np.round(e.p/G)),12,replace=False)
for k in KS:
    p=k*G
    for s in(1,-1):
        X=[];sch=(c[0]-p)*s>0 and abs(c[0]-p)>0;sch=(s*(c[0]-p)>=G)
        for i in range(1,len(h)):
            if (l[i]<=p+1e-12 if s>0 else h[i]>=p-1e-12):
                if sch:
                    if pos[int(dg[i])]>=60:X.append(t[i])
                    sch=False
            if A[i]==A[i] and s*(c[i]-p)>=A[i]:sch=True
        q=e[(np.round(e.p/G)==k)&(e.kant==s)].t.to_numpy();chk('volledig',len(q),len(X));chk('zelfde tijdstip',float(np.array_equal(q,np.array(X))),1)
print(P,'afwijkend/gecontroleerd:',', '.join(f'{k} {v[0]}/{v[1]}' for k,v in fout.items()))
