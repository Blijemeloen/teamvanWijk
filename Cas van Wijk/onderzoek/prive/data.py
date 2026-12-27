# Ronde 149: koersen ophalen en omzetten. Vorm: float64 [t in seconden servertijd (New York + 7 uur), o, h, l, c].
# data.py kern <map>          bitcoin en ether: kwartierkaarsen van data.binance.vision (vanaf 17-08-2017), uurkaarsen van Gemini daarvoor (cryptodatadownload.com) -> <map>/m15, h1, h4
# data.py andere <map>        alle munten tegen USDT per dag (ook verdwenen), de tien meest verhandelde per dag -> <map>/top10.npz en hun uurkaarsen -> <map>/h1m
# Zet geen opgehaalde koersen in GitHub.
import sys,os,re,io,time,zipfile,urllib.request,concurrent.futures as cf,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
BRON='https://data.binance.vision/';LIJST='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=';START=1502928000
def web(u,n=5):
    for i in range(n):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=30).read()
        except Exception:
            if i==n-1:return None
            time.sleep(.5+i)
def srv(t):return(pd.to_datetime(t,unit='s',utc=True).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)).as_unit('s').asi8.astype(float)
def sleutels(paar,maat):
    u,m=[],''
    while True:
        x=(web(f'{LIJST}data/spot/monthly/klines/{paar}/{maat}/&marker={m}')or b'').decode();k=re.findall(r'<Key>([^<]+\.zip)</Key>',x);u+=k
        if'<IsTruncated>true'not in x or not k:return sorted(u)
        m=k[-1]
def rijen(b,kol=5):z=zipfile.ZipFile(io.BytesIO(b));return[[float(q)for q in r.split(',')[:kol]]for r in z.read(z.namelist()[0]).decode().strip().split('\n')if r[:1].isdigit()]
def net(a):a=a[np.argsort(a[:,0],kind='stable')];return a[np.r_[True,np.diff(a[:,0])>0]]
def binance(paar,maat,pool):
    k=sleutels(paar,maat);b=list(pool.map(lambda x:web(BRON+x),k))
    if any(x is None for x in b):print(paar,'mist',sum(x is None for x in b),'maanden')
    a=np.array([r for x in b if x for r in rijen(x)]);a[:,0]=np.where(a[:,0]>1e14,a[:,0]/1e6,a[:,0]/1e3);a=net(a);a[:,0]=srv(a[:,0]);return net(a)
def grover(a,sec):k=a[:,0]//sec;i=np.flatnonzero(np.r_[True,np.diff(k)>0]);e=np.r_[i[1:],len(a)]-1;return np.c_[k[i]*sec,a[i,1],np.maximum.reduceat(a[:,2],i),np.minimum.reduceat(a[:,3],i),a[e,4]]
def bewaar(a,p):os.makedirs(os.path.dirname(p),exist_ok=True);a.astype('<f8').tofile(p+'.tmp');os.replace(p+'.tmp',p)
def gemini(m):
    x=web(f'https://www.cryptodatadownload.com/cdd/Gemini_{m}USD_1h.csv').decode().split('\n');R=[]
    for r in x:
        r=r.split(',')
        if r[0][:1].isdigit():t=float(r[0]);R.append([t/1e3 if t>1e11 else t]+[float(q)for q in r[3:7]])
    a=net(np.array(R));a=a[(a[:,1:]>0).all(1)&(a[:,2]>=a[:,3])];a[:,0]=srv(a[:,0]);return net(a)
def kern(uit):
    with cf.ThreadPoolExecutor(40)as pool:
        for m in('BTC','ETH'):
            a=binance(m+'USDT','15m',pool);h=grover(a,3600);h=h[h[:,0]>=START];g=gemini(m);h=np.concatenate([g[g[:,0]<h[0,0]],h])
            bewaar(a,f'{uit}/m15/{m}.bin');bewaar(h,f'{uit}/h1/{m}.bin');bewaar(grover(h,14400),f'{uit}/h4/{m}.bin');print(m,len(a),'kwartieren,',len(h),'uren vanaf',np.datetime64(int(h[0,0]),'s'))
AAND={'NVDAB','SNDKB','SOXLB','SPCXB'} # aandelen in muntvorm
def andere(uit,alleen=None):
    from munten import lees,rol
    x,m=[],''
    while True:
        t=web(f'{LIJST}data/spot/monthly/klines/&marker={m}').decode();p=re.findall(r'<Prefix>data/spot/monthly/klines/([^/<]+)/</Prefix>',t);x+=p
        if'<IsTruncated>true'not in t:break
        m=re.findall(r'<NextMarker>([^<]+)</NextMarker>',t)[0]
    P=alleen or sorted(q for q in x if q.isascii()and q.endswith('USDT')and not re.search(r'(UP|DOWN|BULL|BEAR)USDT$',q));os.makedirs(uit+'/bn',exist_ok=True)
    with cf.ThreadPoolExecutor(40)as pool:
        for q in P:
            p=f'{uit}/bn/{q}_1d.csv'
            if os.path.exists(p):continue
            b=[zipfile.ZipFile(io.BytesIO(z))for z in pool.map(lambda k:web(BRON+k),sleutels(q,'1d'))if z];t=''.join(r+'\n'for z in b for r in z.read(z.namelist()[0]).decode().split('\n')if r[:1].isdigit());open(p+'.tmp','w').write(t);os.replace(p+'.tmp',p)
        N,d0,C,V=lees(uit+'/bn');liq=rol(V,30,np.median);sd=rol(np.where(np.isnan(C),np.nan,np.r_[np.zeros((1,len(N))),np.nan_to_num(C[1:]/C[:-1]-1)]),30,np.std);keus=np.zeros(C.shape,bool)
        for t in range(len(C)):ok=~np.isnan(liq[t])&~np.isnan(sd[t])&(sd[t]>.01)&~np.isnan(C[t]);k=[i for i in np.flatnonzero(ok)if N[i]not in('BTC','ETH')];keus[t,sorted(k,key=lambda i:-liq[t][i])[:10]]=True
        np.savez(uit+'/top10.npz',d0=d0,N=np.array(N),keus=keus)
        for i in np.flatnonzero(keus.any(0)):
            if N[i]not in AAND and not os.path.exists(f'{uit}/h1m/{N[i]}.bin'):bewaar(binance(N[i]+'USDT','1h',pool),f'{uit}/h1m/{N[i]}.bin')
if __name__=='__main__':{'kern':kern,'andere':andere}[sys.argv[1]](sys.argv[2])
