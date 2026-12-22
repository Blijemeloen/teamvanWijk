# Ronde 100, stap 2: orderblocks, bevestiging en doorbraak als echte trades. python3 -I -B niveau/handel.py <bin> <uit> <npz> <paren,> <van> <tot> [_nul1]
import sys,os,json,numpy as np,multiprocessing as mp
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'breed'));from markt import FX,SLIP
B,U,N,PR,VAN,TOT=sys.argv[1:7];PR=PR.split(',');VAN,TOT=int(VAN),int(TOT);NUL=sys.argv[7] if len(sys.argv)>7 else '';NACHT=.00003;MAX=2880
def markt(n):
    a=np.fromfile(f'{B}/{n}.f64','<f8').reshape(-1,7);t,o,h,l,c,dg,mi=a.T;u,st=np.unique(dg,return_index=True);en=np.r_[st[1:],len(dg)];H,L,C=np.maximum.reduceat(h,st),np.minimum.reduceat(l,st),c[en-1];v=np.r_[C[0],C[:-1]];tr=np.maximum(H,v)-np.minimum(L,v);k=np.r_[0,np.cumsum(tr)];A=np.full(len(u),np.nan);A[20:]=(k[20:-1]-k[:-21])/20
    d=np.searchsorted(u,dg);trend=np.zeros(len(u));trend[21:]=C[20:-1]-C[:-21];uur=(dg*24+((mi+420)%1440)//60).astype(np.int64);hs=np.r_[True,np.diff(uur)>0]
    return dict(n=n,t=t,o=o,h=h,l=l,c=c,d=d,atr=A,trend=trend,uh=np.flatnonzero(np.r_[hs[1:],True]),jaar=t.astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970,kost=FX[n]/float(np.load(f'{N}/D_{n}.npz')['c'][-1])+SLIP)
def loop(M,j0,s,stop,doel):
    # vanaf balk j0: stop eerst als beide geraakt worden; gat voorbij de stop = openingskoers
    j1=min(len(M['c']),j0+MAX);l,h=M['l'][j0:j1],M['h'][j0:j1];a=(l<=stop) if s>0 else (h>=stop);b=(h>=doel) if s>0 else (l<=doel);x=int(a.argmax()) if a.any() else 9**9;y=int(b.argmax()) if b.any() else 9**9
    if x==y==9**9:return M['c'][j1-1],j1-1
    if x<=y:q=M['o'][j0+x];return (min(stop,q) if s>0 else max(stop,q)),j0+x
    return doel,j0+y
def boek(M,R,i,s,inst,stop,doel,uit,j):
    r=abs(inst-stop);k=M['kost']*inst;na=(M['d'][j]-M['d'][i])*NACHT*inst;R.append((M['t'][i],s*(uit-inst)/r,k/r,na/r,M['jaar'][i],s))
def orderblok(M,Z):
    uit={}
    for i0,tf,s,zl,zh,x in Z:
        i0=int(i0);s=int(s);rand,ver=(zh,zl) if s>0 else (zl,zh);j1=min(len(M['c']),i0+250*288)
        if s*(M['o'][i0]-rand)<=0:continue
        q=(M['l'][i0:j1]<=rand) if s>0 else (M['h'][i0:j1]>=rand)
        if not q.any():continue
        i=i0+int(q.argmax());at=M['atr'][M['d'][i]]
        if at!=at or not VAN<=M['jaar'][i]<=TOT:continue
        inst=min(rand,M['o'][i]) if s>0 else max(rand,M['o'][i]);stop=ver-s*.05*at;r=s*(inst-stop)
        if r<.1*at:continue
        mee=s*M['trend'][M['d'][i]]>0;nm={60:'H1',240:'H4',1440:'D1'}[int(tf)]
        for m in(1,2,3):
            doel=inst+s*m*r
            if (M['l'][i]<=stop if s>0 else M['h'][i]>=stop):u,j=stop,i
            else:u,j=loop(M,i+1,s,stop,doel)
            for g,ok in(('alle',True),('sterk',x>=1),('sterk+trend',x>=1 and mee)):
                if ok:boek(M,uit.setdefault(f'2a orderblock {nm} {g} doel {m}R',[]),i,s,inst,stop,doel,u,j)
    return uit
def niveau(M,E,K):
    k={n:i for i,n in enumerate(K)};ti=np.searchsorted(M['t'],E[:,k['t']]);z=(E[:,k['n']]-E[:,k['omg']])/np.sqrt(np.maximum(E[:,k['omg']],.5));uit={};uh=M['uh']
    def reeks(naam,keus,f):
        vrij=-1;R=uit.setdefault(naam,[])
        for q in np.flatnonzero(keus):
            i=int(ti[q])
            if i<=vrij or not VAN<=M['jaar'][i]<=TOT or i>len(M['c'])-300:continue
            v=f(i,int(E[q,k['kant']]),E[q,k['p']],E[q,k['atr']])
            if v:
                i2,s,inst,stop,doel,j0=v;u,j=loop(M,j0,s,stop,doel);boek(M,R,i2,s,inst,stop,doel,u,j);vrij=j
    def slot(i,s,p,at,weg):
        # eerste H1-slot dat minstens 0,1 ATR terug (weg=1) of erdoorheen (weg=-1) ligt, binnen 24 uur; daarna opening van de volgende balk
        for h in uh[np.searchsorted(uh,i):][:24]:
            x=s*(M['c'][h]-p)
            if x*weg>=.1*at:return h
            if weg>0 and x<=-.5*at:return None
        return None
    def bevest(m):
        def f(i,s,p,at):
            h=slot(i,s,p,at,1)
            if h is None:return None
            e=M['l'][i:h+1].min() if s>0 else M['h'][i:h+1].max();inst=M['o'][h+1];stop=e-s*.05*at;r=s*(inst-stop);return (h+1,s,inst,stop,inst+s*m*r,h+1) if r>=.1*at else None
        return f
    def raak(b):
        def f(i,s,p,at):
            inst=min(p,M['o'][i]) if s>0 else max(p,M['o'][i]);stop=p+s*b*at;return i,-s,inst,stop,inst-s*b*at,i+1
        return f
    def door(b):
        def f(i,s,p,at):
            h=slot(i,s,p,at,-1)
            if h is None:return None
            inst=M['o'][h+1];return h+1,-s,inst,inst+s*b*at,inst-s*b*at,h+1
        return f
    sterk=(E[:,k['n']]>=10);piek=z>=2.5;houd=E[:,k['houd']]>=3
    for m in(1,2):reeks(f'2b bevestiging 10+ draaipunten of piek doel {m}R',sterk|piek,bevest(m))
    for b in(.5,1):reeks(f'2c doorbraak na 3x gehouden, aanraken {b} ATR',houd,raak(b));reeks(f'2c doorbraak na 3x gehouden, H1-slot {b} ATR',houd,door(b))
    return uit
def doe(n):
    M=markt(n);K=json.load(open(f'{U}/kolommen.json'));E=np.fromfile(f'{U}/{n}{NUL}.f64','<f8').reshape(-1,len(K));Z=np.fromfile(f'{U}/{n}{NUL}_blok.f64','<f8').reshape(-1,6);return {**orderblok(M,Z),**niveau(M,E,K)}
def t(r,w):
    v=np.arange(w.min(),w.max()+1);s=np.bincount((w-w.min()).astype(int),r,len(v));return s.mean()/s.std()*np.sqrt(len(s)),s.mean()/s.std()*np.sqrt(52)
if __name__=='__main__':
    with mp.Pool(4) as p:X=p.map(doe,PR,chunksize=1)
    print(PR,VAN,TOT);mid=(VAN+TOT)//2
    for g in X[0]:
        a=np.concatenate([np.array(x[g]).reshape(-1,6) for x in X if x.get(g)]);w=((a[:,0]//86400+3)//7);r=[a[:,1]-f*a[:,2]-(f>0)*a[:,3] for f in(0,1,2,3)];h=a[:,4]<=mid;q=[t(x,w) for x in r]
        ok=[q[2][0]>=3,r[2][h].mean()>0 and r[2][~h].mean()>0,r[3].mean()>0]
        print(f"  {g:48} n {len(a):6} raak {100*(a[:,1]>0).mean():4.1f}% | bruto {100*r[0].mean():6.1f}% t {q[0][0]:5.1f} | echt {100*r[1].mean():6.1f}% t {q[1][0]:5.1f} | hoog {100*r[2].mean():6.1f}% t {q[2][0]:5.1f} S {q[2][1]:5.2f} helften {100*r[2][h].mean():6.1f}/{100*r[2][~h].mean():6.1f} | x3 {100*r[3].mean():6.1f}% {'KEUZE' if all(ok) else ''}")
