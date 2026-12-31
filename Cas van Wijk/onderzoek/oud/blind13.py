# Derde periode voor de proefbank: goud en bitcoin van december 2012 t/m december 2018 (rondes 162 en verder). Alles komt buiten de repo te staan.
# python3 oud/blind13.py haal <map>                      bitcoin per kwartier van Bitstamp (openbare API) naar <map>/stamp15.csv
# python3 oud/blind13.py klok <map> <klok> <XAU_M5.csv>  werkmap <map>/k<klok>/oud voor klok 0, 15, 30 of 45; goud uit oud/omzetten.py (ms, open, hoog, laag, slot)
# python3 oud/blind13.py signaal <map> <klok> <sim>      keuze van Azie en filter met de code van de robot, 1 mei 2013 t/m eind 2018
# Daarna: sim starten <map>/k<klok>/oud <jaar> ... Starts vanaf juli 2013: in 2013 eerste=91 (challenge) of eerste=31 (funded), en op funded agenda=0.
import sys,os,json,time,subprocess,urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import numpy as np
VAN,EIND,ST=1354320000,1546300800,900
wat,W=sys.argv[1:3]
if wat=='haal':
    def haal(s):
        fout=None
        for p in range(6):
            try:return json.load(urllib.request.urlopen(urllib.request.Request(f'https://www.bitstamp.net/api/v2/ohlc/btcusd/?step={ST}&limit=1000&start={s}',headers={'User-Agent':'python'}),timeout=25))['data']['ohlc']
            except Exception as e:fout=e;time.sleep(1.5*(1+p))
        raise fout
    D={};os.makedirs(W,exist_ok=True)
    with ThreadPoolExecutor(4)as p:
        for r in p.map(haal,range(VAN,EIND,ST*1000)):
            for x in r:
                if int(x['timestamp'])<EIND:D[int(x['timestamp'])]=[float(x[k])for k in('open','high','low','close','volume')]
    k=sorted(D);open(W+'/stamp15.csv','w').write('\n'.join(f'{a},'+','.join(map(str,D[a]))for a in k));print(len(k),'candles, verwacht',(EIND-VAN)//ST)
elif wat=='klok':
    kl=int(sys.argv[3])*60;M=f'{W}/k{sys.argv[3]}/oud/';os.makedirs(M,exist_ok=True);NY=ZoneInfo('America/New_York');uur={}
    def ver(t): # servertijd = New York + 7 uur
        if t//3600 not in uur:uur[t//3600]=int(datetime.fromtimestamp(t,timezone.utc).astimezone(NY).utcoffset().total_seconds())+25200
        return uur[t//3600]
    def groep(B,st):
        q=B[:,0]//st*st;i=np.flatnonzero(np.r_[True,q[1:]!=q[:-1]]);e=np.r_[i[1:],len(q)]
        return np.column_stack([q[i],B[i,1],np.maximum.reduceat(B[:,2],i),np.minimum.reduceat(B[:,3],i),B[e-1,4],0*q[i]])
    A=np.loadtxt(W+'/stamp15.csv',delimiter=',');A[:,0]+=[ver(int(t))for t in A[:,0]]
    G=np.loadtxt(sys.argv[4],delimiter=',',usecols=(0,1,2,3,4));G[:,0]//=1000;G=G[(G[:,0]>=1325376000)&(G[:,0]<EIND+86400)]
    for m,B,S in((1,A[np.argsort(A[:,0],kind='stable')],((900,'M'),(3600,'H'))),(0,G,((300,'K'),(900,'M'),(3600,'H')))):
        B=B.copy();B[:,0]-=kl
        for st,n in S:groep(B,st).astype('<f8').tofile(f'{M}{m}{n}.bin')
elif wat=='signaal':
    M=f'{W}/k{sys.argv[3]}/oud';sim=sys.argv[4];van,tot=15826,17896;n=(tot-van)//4+1;D=[(van+i*n,min(tot,van+i*n+n))for i in range(4)]
    P=[(subprocess.Popen([sim,'keus',M,str(a),str(b)],stdout=subprocess.PIPE,text=True),subprocess.Popen([sim,'lijn',M,str(a),str(b),'1'],stdout=subprocess.PIPE,text=True))for a,b in D]
    U=[(k.communicate()[0],l.communicate()[0])for k,l in P];open(M+'/keus.txt','w').write(''.join(k for k,_ in U))
    L=[r.split()for _,l in U for r in l.splitlines()];open(M+'/filter.txt','w').write(''.join(f'{r[0]} {r[1]}\n'for r in L if float(r[1])>=0));print(sum(k.count('\n')for k,_ in U),'keuzes,',len(L),'dagen filter')
