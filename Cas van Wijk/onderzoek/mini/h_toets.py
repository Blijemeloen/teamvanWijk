# controle: winst per trade in het boek van 1.3 tegen de som van de sessiedelen, op vast saldo, zonder futures-kosten
import sys,json,numpy as np
for f,y0,y1 in (('oudr',2018,2022),('mt5r',2023,2026),('oanr',2023,2026)):
    J=json.load(open(f'uit/H/{f}.json'));B=J['B'];sh=dict(J['sh']);jr=lambda ms:int(str(np.datetime64(int(ms),'ms'))[:4]);R={};A=[0,0]
    for m,t,tc,d,e,x,u,w,tag in B:
        if not tc: continue
        y=jr(t)
        if y0<=y<=y1: r=u*(x-e)*d;R[y]=R.get(y,0)+r;A[m]+=r
    print(f,'boek 1.3: goud %.1f btc %.1f | per jaar'%tuple(A),' '.join('%d %.1f'%(y,R[y]) for y in sorted(R)),'| shorts',sum(b[3]<0 for b in B))
