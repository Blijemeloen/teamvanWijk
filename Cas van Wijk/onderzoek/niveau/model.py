# Ronde 100, stap 2d: een logistisch model dat uit alle kenmerken samen de kans op draaien leert. python3 -I -B niveau/model.py <uit> <npz> kies|controle [_nul1]
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import analyse as Q
def kenmerken(D):
    c=np.clip;r=((D['k20']*D['kant'])%20);v=np.where(r>10,20-r,-r)*2*np.pi/10;X={}
    z=c((D['n']-D['omg'])/np.sqrt(np.maximum(D['omg'],.5)),-2,4);X['draaipunten']=np.log1p(D['n']);X['laatste jaar']=np.log1p(D['n1j']);X['piek']=z;X['halve']=np.log1p(D['nhalf']);X['dubbele']=np.log1p(D['ntwee']);X['voor 2005']=np.log1p(D['noud'])
    X['dagen']=np.log1p(D['dagen']);X['nooit']=(D['bez']==0)*1.;X['gehouden']=c(D['houd'],0,5);X['leeftijd']=np.where(D['oudz']<0,0,np.log1p(np.maximum(D['oudz'],0)));X['geen draai']=(D['oudz']<0)*1.;X['tijd op prijs']=c(np.log(np.maximum(D['tijdr'],.05)),-3,1.5)
    X['rond cos']=np.cos(v);X['rond sin']=np.sin(v)
    for k in('vd','vw','vm','vj'):X[k+' zelf']=(D[k]==1)*1.;X[k+' ander']=(D[k]==2)*1.
    for k in('ob1','ob4','obd'):X[k+' vers']=c(D[k],0,3);X[k+' oud']=(D[k]<0)*1.
    X['trend']=c(D['trend'],-10,10);X['ema']=c(D['ema'],-10,10);X['uur']=c(D['uur'],-1,2);X['dagb']=c(D['dagb'],-2,3)
    for a,b in((180,480),(480,720),(720,1020),(1020,1440)):X[f'NY {a//60}-{b//60}u']=((D['min']>=a)&(D['min']<b))*1.
    for a in('gehouden','piek','tijd op prijs','vd zelf','vw zelf','vm zelf','nooit','uur','rond cos'):X[f'trend x {a}']=X['trend']*X[a]
    return list(X),np.column_stack(list(X.values()))
def leer(X,y,l=300.):
    m,s=X.mean(0),X.std(0)+1e-9;Z=np.c_[np.ones(len(X)),(X-m)/s];b=np.zeros(Z.shape[1]);R=np.diag(np.r_[0,np.full(len(m),l)])
    for _ in range(12):
        p=1/(1+np.exp(-Z@b));g=Z.T@(y-p)-R@b;H=(Z*(p*(1-p))[:,None]).T@Z+R;d=np.linalg.solve(H,g);b+=d
        if abs(d).max()<1e-6:break
    return m,s,b
def voorspel(M,X):m,s,b=M;return 1/(1+np.exp(-(b[0]+((X-m)/s)@b[1:])))
def handel(D,p,b,y,z,g,kop):
    # tegen het niveau in als de kans hoog genoeg is, mee met de doorbraak als hij laag genoeg is; drempel = hoge kosten
    k=D['kost']/b;f=g&(p-.5>k);q=g&(.5-p>k);w=D['week'];u=np.r_[np.flatnonzero(f),np.flatnonzero(q)]
    if len(u)<200:print(kop,'te weinig trades:',len(u));return
    r=np.r_[2*y[f]-1,1-2*z[q]];kk=k[u];ww=w[u];h=D['jaar'][u];mid=np.median(np.unique(D['jaar'][g]));R=[r-x*kk for x in(0,1,2,3)]
    print(f"{kop} draaien {f.sum()} doorbraak {q.sum()} | bruto {100*R[0].mean():.1f}% t {Q.tweek(R[0],ww):.1f} | echt {100*R[1].mean():.1f}% t {Q.tweek(R[1],ww):.1f} | hoog {100*R[2].mean():.1f}% t {Q.tweek(R[2],ww):.1f} helften {100*R[2][h<=mid].mean():.1f}/{100*R[2][h>mid].mean():.1f} | x3 {100*R[3].mean():.1f}%")
def ijk(p,y,w,g,kop):
    q=np.quantile(p[g],[0,.05,.2,.4,.6,.8,.95,1]);q[-1]+=1;r=[]
    for a,b in zip(q[:-1],q[1:]):
        m=g&(p>=a)&(p<b);x=Q.kans(y,w,m);r.append(f"{100*p[m].mean():.1f}->{100*x[0]:.1f}±{100*x[1]:.1f}")
    print('   voorspeld->echt',' | '.join(r))
if __name__=='__main__':
    U,N,wat=sys.argv[1:4];tv=sys.argv[4] if len(sys.argv)>4 else '';D=Q.laad(U,N,Q.A,tv);k=D['jaar']<=2022;T={a:b[k] for a,b in D.items()}
    for bn,b in(('50',.5),('100',1.)):
        y,z=T['y'+bn],T['z'+bn];g=~np.isnan(y);nm,X=kenmerken(T);doel=np.where(g,(y+z)/2,0);p=np.full(len(y),np.nan)
        if wat=='kies':
            for j in range(2005,2023,3):
                a=(T['jaar']>=j)&(T['jaar']<j+3);p[a]=voorspel(leer(X[g&~a],doel[g&~a]),X[a])
            print(f'== {b} ATR, elk blok van 3 jaar voorspeld door een model dat die jaren niet zag');ijk(p,doel,T['week'],g,'');handel(T,p,b,y,z,g,'  keuze');M=leer(X[g],doel[g]);o=np.argsort(-abs(M[2][1:]))[:12];print('   zwaarste kenmerken:',', '.join(f'{nm[i]} {M[2][1+i]:+.3f}' for i in o))
        else:
            M=leer(X[g],doel[g]);C={a:v[~k] for a,v in D.items()};Z=Q.laad(U,N,Q.Z,tv)
            for kop,E in(('controle a: zelfde paren 2023-2026',C),('controle b: andere paren 2005-2022',{a:v[Z['jaar']<=2022] for a,v in Z.items()}),('controle b: andere paren 2023-2026',{a:v[Z['jaar']>2022] for a,v in Z.items()})):
                y2,z2=E['y'+bn],E['z'+bn];g2=~np.isnan(y2);q=voorspel(M,kenmerken(E)[1]);print(f'== {b} ATR {kop}');ijk(q,np.where(g2,(y2+z2)/2,0),E['week'],g2,'');handel(E,q,b,y2,z2,g2,'  ')
