# Ronde 150 D: de sweep van ronde 149 op bitcoin in 2015, nooit eerder bekeken. blind15.py <Poloniex_BTCUSDT_1h.csv van cryptodatadownload>  (TVW_DATA zoals in basis.py; schrijft blind15.npy: uitkomst per dag in R vanaf 1 januari 2007)
import sys,os,subprocess,numpy as np
import data as D
S=os.environ['TVW_DATA'].rstrip('/')+'/';W=S+'cache/BTC2015.bin';A=[]
for r in open(sys.argv[1]):
    r=r.split(',')
    if r[0][:1].isdigit():t=float(r[0]);A.append([t/1e6 if t>1e14 else t/1e3 if t>1e11 else t]+[float(x)for x in r[3:7]])
a=D.net(np.array(A));a=a[(a[:,1:5]>0).all(1)&(a[:,2]>=a[:,3])];v=a[:,0]<1444348800;print('Poloniex van',np.datetime64(int(a[0,0]),'s'),'tot 9 oktober 2015:',v.sum(),'uren, zonder enige beweging',f'{100*(a[v,2]==a[v,3]).mean():.0f}%');a[:,0]=D.srv(a[:,0]);a=D.net(a)
h=np.fromfile(S+'h1/BTC.bin','<f8').reshape(-1,5);D.grover(np.concatenate([a[a[:,0]<h[0,0]],h]),14400).astype('<f8').tofile(W)
for lab,sp,gl,nt in(('kosten van voor 2018',30e-4,10e-4,55e-5),('kosten van nu',5e-4,2e-4,55e-5),('zonder kosten',0,0,0)):
    T=[[float(x)for x in q.split(';')[1:]]for s in range(6)for q in subprocess.run([S+'sweep',W,str(sp),str(gl),str(nt),'houd=1728000','weekend=0',f'trades={(((s*3+2)*15+14)*3+1)*2}'],capture_output=True,text=True,check=True).stdout.split()];T=[q for q in T if q[0]<1451606400]
    r=np.array([q[5]for q in T]);m=np.array([np.datetime64(int(q[0]),'s').astype('datetime64[M]')for q in T]);print(f'{lab}: {len(T)} trades, som {r.sum():+.1f}R, met winst {100*(r>.05).mean():.0f}%, beste {r.max():+.1f}R |',' '.join(f'{str(q)[5:]}:{r[m==q].sum():+.0f}'for q in np.unique(m)))
    if lab.startswith('kosten van voor'):
        u=np.zeros(20788-13514)
        for q in T:u[int(q[1])//86400-13514]+=q[5]
        np.save(S+'blind15.npy',u)
