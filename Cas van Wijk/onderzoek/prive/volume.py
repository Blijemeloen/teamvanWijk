# Ronde 150 B2 en C1: uurkoersen met volume en agressief gekocht deel van Binance. volume.py <map> -> BTCUSDT.npy, ETHUSDT.npy, ETHBTC.npy met [servertijd, o, h, l, c, volume, agressief gekocht]
import sys,concurrent.futures as cf,numpy as np
import data as D
with cf.ThreadPoolExecutor(40)as pool:
    for m in('BTCUSDT','ETHUSDT','ETHBTC'):
        k=D.sleutels(m,'1h');b=list(pool.map(lambda x:D.web(D.BRON+x),k));a=np.array([r for x in b if x for r in D.rijen(x,11)]);a[:,0]=np.where(a[:,0]>1e14,a[:,0]/1e6,a[:,0]/1e3);a=D.net(a);a[:,0]=D.srv(a[:,0]);u=D.net(a)[:,[0,1,2,3,4,5,9]]
        np.save(f'{sys.argv[1]}/{m}.npy',u);print(m,len(k),'maanden, mist',sum(x is None for x in b),u.shape,np.datetime64(int(u[0,0]),'s'),np.datetime64(int(u[-1,0]),'s'))
