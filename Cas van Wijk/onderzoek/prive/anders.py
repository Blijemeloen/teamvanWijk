# Ronde 149 D: dezelfde sweep op de tien meest verhandelde andere munten van dat moment. anders.py <map van data.py andere> <sweep-programma> [schuif in uren] [kostenfactor]
# Een trade telt alleen mee als de munt die dag in de tien zit. Kosten: spread 0,2%, glijden 0,05% per kant, rente 20% per jaar.
import sys,os,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
S,PROG=sys.argv[1:3];schuif=int(sys.argv[3])if len(sys.argv)>3 else 0;f=float(sys.argv[4])if len(sys.argv)>4 else 1.
z=np.load(S+'/top10.npz');N=list(z['N']);keus=z['keus'];d0=int(z['d0']);L=[p[:-4]for p in sorted(os.listdir(S+'/h1m'))if p.endswith('.bin')];uit=f'{S}/h4m{schuif}/';os.makedirs(uit,exist_ok=True)
for n in L:
    a=np.fromfile(f'{S}/h1m/{n}.bin','<f8').reshape(-1,5);k=(a[:,0]-schuif*3600)//14400;i=np.flatnonzero(np.r_[True,np.diff(k)>0]);e=np.r_[i[1:],len(a)]-1;np.c_[k[i]*14400+schuif*3600,a[i,1],np.maximum.reduceat(a[:,2],i),np.minimum.reduceat(a[:,3],i),a[e,4]].astype('<f8').tofile(uit+n+'.bin')
nr=lambda s,be:((((s*3+2)*15+12+be)*3+1)*2) # niveau s (0 gisteren, 1 Azie, 2 vorige week, 3 draaipunt H1, 4 draaipunt H4, 5 gelijke toppen), omslag van structuur, geen doel, trend mee
def loop(x):
    n,v=x;i=N.index(n);u=[]
    for q in subprocess.run([PROG,uit+n+'.bin',str(.002*f),str(.0005*f),str(5.5e-4*f),'houd=1728000','weekend=0',f'trades={v}'],capture_output=True,text=True,check=True).stdout.split():
        q=q.split(';');d=int(q[1])//86400-d0
        if 0<=d<len(keus)and keus[d,i]:u.append((int(q[1]),int(q[3]),float(q[6])))
    return u
def maat(T,lab):
    T=np.array(T);j=T[:,0].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970;W=np.bincount(np.unique(T[:,0]//604800,return_inverse=True)[1],T[:,2]);t=W.mean()/W.std()*len(W)**.5;g=lambda m:T[m,2].mean()if m.any()else 0;y=[g(j==q)for q in range(2018,2027)]
    print(f'{lab:22} {len(T):5} trades {T[:,2].mean():+.3f}R t(week) {t:.1f} | 2018-2021 {g(j<=2021):+.3f} 2022-2026 {g(j>2021):+.3f} | jaren {sum(q>0 for q in y)}/9',' '.join(f'{q+2018-2000}:{x:+.2f}'for q,x in enumerate(y)))
print(len(L),'munten, schuif',schuif,'uur, kosten x',f)
with ThreadPoolExecutor(4)as e:
    for lab,V in(('536 Azie met BE +1',[nr(1,2)]),('524 Azie zonder BE',[nr(1,0)]),('alle zes met BE +1',[nr(s,2)for s in range(6)]),('alle zes BE +0,5',[nr(s,1)for s in range(6)]),('alle zes zonder BE',[nr(s,0)for s in range(6)])):maat([q for r in e.map(loop,[(n,v)for n in L for v in V])for q in r],lab)
