# Ronde 105: XAU/USD-ticks (Hugging Face CarlosSilva1/xauusd-ticks, CC-BY 4.0) -> M5 in UTC met orderflow uit de beste bied- en laatprijs.
# python3 -I flow/goudticks.py <map met parquet> <uit.csv> <JJJJ-MM> ...   (één regel per balk, tijd in ms UTC)
# ofi = Cont/Kukanov/Stoikov (2014), tk = aantal ticks omhoog min omlaag, qi = gemiddelde (biedgrootte - laatgrootte)/som, ox/on = hoogste/laagste stand van de opgetelde ofi binnen de balk.
import sys,glob,numpy as np,pyarrow.parquet as pq,pyarrow as pa
src,uit,maanden=sys.argv[1],sys.argv[2],sys.argv[3:]
with open(uit,'w') as F:
    for m in maanden:
        fs=sorted(glob.glob(f'{src}/XAUUSD-{m}-part*.parquet'))
        if not fs: print('mist',m,file=sys.stderr);continue
        T=pa.concat_tables([pq.read_table(f,columns=['timestamp','bid_price','ask_price','bid_volume','ask_volume']) for f in fs])
        t=T['timestamp'].cast(pa.timestamp('ms')).cast(pa.int64()).to_numpy();b,a,qb,qa=(T[k].to_numpy() for k in ('bid_price','ask_price','bid_volume','ask_volume'))
        i=np.argsort(t,kind='stable');t,b,a,qb,qa=t[i],b[i],a[i],qb[i],qa[i];ok=(a>=b)&(b>0);t,b,a,qb,qa=t[ok],b[ok],a[ok],qb[ok],qa[ok]
        s=qb.mean()+qa.mean();e=np.zeros(len(t));db,da=np.diff(b),np.diff(a)
        e[1:]=(qb[1:]*(db>=0)-qb[:-1]*(db<=0)-qa[1:]*(da<=0)+qa[:-1]*(da>=0))/s
        mid=(a+b)/2;tk=np.zeros(len(t));tk[1:]=np.sign(np.diff(mid));qi=(qb-qa)/(qb+qa)
        k=t//300000;st=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]);en=np.r_[st[1:],len(t)]
        # ofi over een gat groter dan 10 minuten telt niet
        gat=np.r_[False,np.diff(t)>600000];e[gat]=0;tk[gat]=0
        c=np.cumsum(e);basis=np.where(st>0,c[st-1],0.0)
        R=zip(k[st]*300000,b[st],np.maximum.reduceat(b,st),np.minimum.reduceat(b,st),b[en-1],en-st,np.add.reduceat(a-b,st)/(en-st),np.add.reduceat(e,st),np.add.reduceat(tk,st),np.add.reduceat(qi,st)/(en-st),np.maximum.reduceat(c,st)-basis,np.minimum.reduceat(c,st)-basis)
        n=0
        for r in R: F.write('%d,%.3f,%.3f,%.3f,%.3f,%d,%.3f,%.2f,%d,%.4f,%.2f,%.2f\n'%r);n+=1
        print(m,'ticks',len(t),'balken',n,'spread',round(float((a-b).mean()),3),file=sys.stderr)
