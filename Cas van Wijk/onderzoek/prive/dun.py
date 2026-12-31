# Ronde 160: onze uurkoersen van 2016 tot augustus 2017 (Gemini) zijn dun. Maakt een tweede TVW_DATA-map met Bitstamp (bitcoin) en Bitfinex (ether) voor die tijd; daarna gewoon drie.py draaien met TVW_DATA=<nieuw>.
# dun.py haal <ether.csv>   |   dun.py maak <oude TVW_DATA> <nieuwe map> <BTC.bin van Bitstamp, zie blind12.py> <ether.csv>
import sys,os,json,time,urllib.request,numpy as np
GRENS=np.datetime64('2017-08-18').astype('datetime64[s]').astype(float)
def haal(uit):
    D={};t=1451606400000
    while t<1503000000000:
        u=f'https://api-pub.bitfinex.com/v2/candles/trade:1h:tETHUSD/hist?limit=5000&sort=1&start={t}&end=1503100000000'
        r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=25))
        for x in r:D[x[0]//1000]=[x[1],x[3],x[4],x[2],x[5]]
        if not r or r[-1][0]<=t:break
        t=r[-1][0]+1;time.sleep(3)
    open(uit,'w').write('\n'.join(','.join(map(str,[k]+D[k]))for k in sorted(D))+'\n');print(len(D),'uren')
def maak(oud,nieuw,btc,eth):
    os.environ['TVW_DATA']=oud;import data as D
    os.makedirs(nieuw+'/cache',exist_ok=True);lees=lambda p:np.fromfile(p,'<f8').reshape(-1,5)
    for n in os.listdir(oud):
        if n not in('h1','h4','cache')and not os.path.lexists(f'{nieuw}/{n}'):os.symlink(os.path.realpath(f'{oud}/{n}'),f'{nieuw}/{n}')
    for m in('h1','h4'):
        os.makedirs(f'{nieuw}/{m}',exist_ok=True)
        for n in os.listdir(f'{oud}/{m}'):
            if n not in('BTC.bin','ETH.bin')and not os.path.lexists(f'{nieuw}/{m}/{n}'):os.symlink(os.path.realpath(f'{oud}/{m}/{n}'),f'{nieuw}/{m}/{n}')
    e=D.net(np.array([[float(x)for x in r.split(',')[:5]]for r in open(eth)if r.strip()]));e[:,0]=D.srv(e[:,0]);stil=lambda q:100*(lambda y:(y[:,2]==y[:,3]).mean())(q[q[:,0]<1483228800])
    for n,x in(('BTC',lees(btc)),('ETH',D.net(e))):
        o=lees(f'{oud}/h1/{n}.bin');w=np.r_[x[(x[:,0]>=o[0,0])&(x[:,0]<GRENS)],o[o[:,0]>=GRENS]];w.tofile(f'{nieuw}/h1/{n}.bin');D.grover(w,14400).astype('<f8').tofile(f'{nieuw}/h4/{n}.bin')
        print(f'{n}: uren zonder beweging in 2016 was {stil(o):.0f}%, nu {stil(w):.0f}%')
if __name__=='__main__':dict(haal=haal,maak=maak)[sys.argv[1]](*sys.argv[2:])
