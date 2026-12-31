# Ronde 159 A: bitcointrend (robot) en sweep (privé) op uurkoersen van Bitstamp, Bitfinex of Coinbase tot en met 2015, nooit eerder bekeken. blind12.py <uren.csv: tijd,open,hoog,laag,slot,volume>  (TVW_DATA zoals in basis.py; schrijft alleen in cache/)
import sys,os,io,subprocess,contextlib,numpy as np
import data as D
S=os.environ['TVW_DATA'].rstrip('/')+'/';H=S+'cache/b12/';os.makedirs(H,exist_ok=True)
a=D.net(np.array([[float(x)for x in r.split(',')[:5]]for r in open(sys.argv[1])]));a=a[(a[:,1:]>0).all(1)&(a[:,2]>=a[:,3])]
print('koersen van',np.datetime64(int(a[0,0]),'s'),'tot',np.datetime64(int(a[-1,0]),'s'),len(a),'uren, gat van meer dan een dag:',int((np.diff(a[:,0])>86400).sum()),f"zonder beweging {100*(a[:,2]==a[:,3]).mean():.0f}%")
a[:,0]=D.srv(a[:,0]);a=D.net(a);v=np.fromfile(S+'h1/BTC.bin','<f8').reshape(-1,5);k=np.intersect1d(a[:,0],v[:,0]);x=a[np.isin(a[:,0],k)];y=v[np.isin(v[:,0],k)]
print(f'controle op {len(k)} uren die ook in onze eigen reeks zitten: verschil in slotkoers middelste {100*np.median(np.abs(x[:,4]/y[:,4]-1)):.2f}%')
a.astype('<f8').tofile(H+'BTC.bin');D.grover(a,14400).astype('<f8').tofile(H+'BTC4.bin')
_a=sys.argv;sys.argv=['x',S+'h4',S+'h1',S+'sweep',S+'m15'];import rekening as Q;sys.argv=_a;K=Q.K;K.H1=H[:-1];K.OUD=0
j=lambda t:(np.asarray(t)//1).astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
def toon(lab,t,r):
    t,r=np.array(t),np.array(r);m=(t<1451606400);t,r=t[m],r[m];y=j(t);f=np.sort(r)[::-1]
    print(f'{lab:44} {len(r):4} trades, gemiddeld {r.mean():+.3f}R (t {r.mean()/r.std()*len(r)**.5:+.1f}), raak {100*(r>.05).mean():.0f}%, zonder de 5 beste {f[5:].mean():+.3f}R |',' '.join(f'{q}:{r[y==q].sum():+.0f}'for q in range(2011,2016)))
for lab,sp,gl in(('kosten van nu',5e-4,2e-4),('kosten van toen',30e-4,10e-4)):
    L=[];nt=5.5e-4
    with contextlib.redirect_stdout(io.StringIO()):K.uurtrend('BTC',96,3,2/.9,sp,gl,nt,lijst=L)
    toon('A1 trend, '+lab,[q[0]for q in L],[q[5]for q in L])
    T=[[float(x)for x in q.split(';')[1:]]for s in range(6)for q in subprocess.run([S+'sweep',H+'BTC4.bin',str(sp),str(gl),str(nt),'houd=1728000','weekend=0',f'trades={(((s*3+2)*15+14)*3+1)*2}'],capture_output=True,text=True,check=True).stdout.split()]
    toon('A2 sweep, '+lab,[q[0]for q in T],[q[5]for q in T])
