# Ronde 99, stap 4: dagen met vaste grote cijfers. python3 -I -B breed/nieuws.py <npz> <ff.csv> <XAU_M5.csv servertijd> check | kies | controle <toets...>
import sys,os,numpy as np,pandas as pd,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import regels as R,gat as G
from markt import laad,kosten,GR,SW,FX,SLIP
U,FF,XAU=sys.argv[1:4];R.U=G.U=U;DAG=86400;NY='America/New_York';sr,t=G.sr,G.t;USD=['EURUSD','GBPUSD','USDJPY','USDCHF','USDCAD','AUDUSD','NZDUSD'];P10=list(FX)[:10]
def kalender():
    d=pd.read_csv(FF,usecols=['DateTime','Currency','Event'],dtype=str);dag=pd.to_datetime(d.DateTime.str[:10]);d['ny']=pd.to_datetime(d.DateTime,utc=True,format='ISO8601').dt.tz_convert(NY)
    # datum in New York; tijd ontbreekt vaak (23:59:59 plaatselijk), dan is de kalenderdatum de publicatiedatum
    leeg=d.DateTime.str[11:19].isin(['23:59:59','00:00:00']);d['dag']=np.where(leeg,dag,pd.to_datetime(d.ny.dt.tz_localize(None).dt.normalize()));d['dag']=pd.to_datetime(d.dag)
    f=lambda c,*e:set(d[(d.Currency==c)&d.Event.isin(e)].dag);K={'banen':f('USD','Non-Farm Employment Change'),'inflatie':f('USD','Core CPI m/m'),'fed':{x for x in f('USD','FOMC Statement') if x.weekday() in (1,2,3)},'olie':f('USD','Crude Oil Inventories')}
    M={'USD':K['banen']|K['inflatie']|K['fed'],'EUR':f('EUR','Main Refinancing Rate'),'GBP':f('GBP','Official Bank Rate','CPI y/y','Claimant Count Change'),'JPY':f('JPY','Monetary Policy Statement','Overnight Call Rate'),'CAD':f('CAD','Overnight Rate','Employment Change','CPI m/m'),'AUD':f('AUD','Cash Rate','Employment Change','CPI q/q'),'NZD':f('NZD','Official Cash Rate','Employment Change q/q','CPI q/q'),'CHF':f('CHF','Libor Rate','SNB Policy Rate')}
    return K,M
KAL,MUNT=kalender();VS=KAL['banen']|KAL['inflatie']|KAL['fed']
def tijd(soort,d):return {'banen':510,'inflatie':510,'olie':630,'fed':855 if d<pd.Timestamp(2013,2,1) else 840}[soort]
def dagvan(n):return KAL['olie'] if n in GR['Olie'] else VS if n in G.GOED+['XAU'] else MUNT[n[:3]]|MUNT[n[3:]]
def data(n):
    if n!='XAU':return laad(U,n),kosten(U,n),SW[n][0]
    # goud: ms servertijd (New York + 7 uur), o h l c v zonder kop
    x=pd.read_csv(XAU,header=None,names=list('tohlcv'));w=(pd.to_datetime(x.t,unit='ms')-pd.Timedelta(hours=7)).dt.tz_localize(NY,ambiguous='NaT',nonexistent='NaT').dt.tz_convert('UTC');k=w.notna().to_numpy()
    a=dict(t=w[k].dt.as_unit('s').astype('int64').to_numpy(),**{q:x[q].to_numpy()[k].astype(float) for q in 'ohlc'});return a,.5/a['c'][-1]+SLIP,.0002
def sec(D,m):return pd.DatetimeIndex(D+pd.to_timedelta(m,unit='m')).tz_localize(NY,ambiguous='NaT',nonexistent='NaT').tz_convert('UTC').as_unit('s').asi8
def beweging(d):
    # dagbeweging (14 dagen, slot 16:00 New York) bekend op de vorige dag
    T=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert(NY);m=np.asarray(T.hour*60+T.minute);k=m<960;c=pd.Series(d['c'][k]).groupby(np.asarray(T.tz_localize(None).normalize())[k]).last();c=c[c.index.weekday<5];s=np.log(c).diff().rolling(14).std();return np.maximum(s,s.rolling(250,min_periods=60).median()/2).shift(1)
def ix(d,s):
    i=np.minimum(np.searchsorted(d['t'],s),len(d['t'])-1);return i if abs(d['t'][i]-s)<=900 else -1
def na(n,z):
    d,k,_=data(n);b=beweging(d);E=[]
    for so,L in (([('olie',KAL['olie'])] if n in GR['Olie'] else [(s,KAL[s]) for s in ('banen','inflatie','fed')])):
        for D in sorted(L):
            m=tijd(so,D);v,i,q=(ix(d,x) for x in sec(pd.DatetimeIndex([D]*3),[m,m+30,870 if so=='olie' else 960]));s=b.get(D,np.nan)
            if min(v,i,q)<0 or not s>0 or q<=i:continue
            g=d['o'][i]/d['o'][v]-1
            if abs(g)<.25*s:continue
            r=z*np.sign(g);e=d['o'][i];st=e*(1-r*.5*s);A=(d['l'][i:q]<=st) if r>0 else (d['h'][i:q]>=st);p=d['o'][q]
            if A.any():j=i+np.argmax(A);p=st if j==i else (min(st,d['o'][j]) if r>0 else max(st,d['o'][j]))
            E.append((D,r*(p/e-1)/s,k/s))
    return E
def voor(n,so):
    d,k,sw=data(n);b=beweging(d);E=[]
    for D in sorted(KAL[so]):
        m=tijd(so,D);i,q=(ix(d,x) for x in sec(pd.DatetimeIndex([D-pd.offsets.BDay(1),D]),[m,m-5]));s=b.get(D,np.nan)
        if min(i,q)<0 or not s>0:continue
        E.append((D,(d['o'][q]/d['o'][i]-1-sw)/s,k/s))
    return E
def zone(n,g):
    D=R.dagen(laad(U,n),n);k=kosten(U,n);L=np.array(sorted(dagvan(n)),'datetime64[D]').astype(int)
    if g:T=G.gat(D,**G.VAST);x=pd.DataFrame(dict(dag=T.dag,b=T.r*(T.p/T.e-1)/T.ds,k=k/T.ds))
    else:
        (r,),tr=R.ruis(D,90,1.5,[0.]);w=R.maat(D[1]['c'][:,-1])/.01;x=pd.DataFrame(dict(dag=D[0],b=r*w,k=tr*k*w))[tr>0]
    x=x[x.dag.isin(L)&np.isfinite(x.b)&np.isfinite(x.k)];return [(pd.Timestamp(a*DAG,unit='s'),b,c) for a,b,c in zip(x.dag,x.b,x.k)]
TS={'16a ruiszone indexen':(zone,G.GOED,0),'16a ruiszone valuta':(zone,P10,0),'16a ruiszone olie':(zone,GR['Olie'],0),'16b regel G indexen':(zone,G.GOED,1),'16b regel G olie':(zone,GR['Olie'],1)}
for z,nm in ((1,'17a mee'),(-1,'17b tegen')):
    for g,L in (('indexen',G.GOED),('valuta',USD),('olie',GR['Olie']),('goud',['XAU'])):TS[f'{nm} {g}']=(na,L,z)
for so in ('fed','banen','inflatie'):
    for g,L in (('indexen',G.GOED),('goud',['XAU'])):TS[f'18 kopen vóór {so} {g}']=(voor,L,so)
def doe(a):
    s,n=a;f,_,p=TS[s];return s,n,f(n,p)
def alles(keus):
    with mp.Pool(4) as P:L=P.map(doe,[(s,n) for s in keus for n in TS[s][1]],chunksize=1)
    kal=pd.bdate_range('2007','2026-12-10');K={}
    for s in keus:
        q=[e for a,n,e in L if a==s];K[s]=[pd.concat([pd.DataFrame(e,columns=['d','b','k']).assign(x=lambda y:y.b-m*y.k).groupby('d').x.sum().reindex(kal).fillna(0) for e in q],axis=1).mean(axis=1) for m in range(4)]+[sum(len(e) for e in q)/len(q)/18,np.mean([x[1]-2*x[2] for e in q for x in e if x[0]<pd.Timestamp(2023,1,1)])]
    return K
if __name__=='__main__':
    if sys.argv[4]=='check':
        for n,so in (('EURUSD','banen'),('EURUSD','inflatie'),('US500','fed'),('WTI','olie'),('XAU','banen')):
            d,_,_=data(n);h=(d['h']-d['l'])/d['c'];q={}
            for D in KAL[so]:
                i=ix(d,sec(pd.DatetimeIndex([D]),[tijd(so,D)])[0])
                if i>12:q.setdefault(D.year,[]).append(h[i]/max(np.median(h[i-12:i]),1e-9))
            print(n,so,'balk op het cijfer / mediaan uur ervoor:',' '.join(f'{y%100:02d}:{np.median(v):.0f}x' for y,v in sorted(q.items())))
    elif sys.argv[4]=='kies':
        for s,r in alles(TS).items():
            b,e,h,x=(q[:'2022'] for q in r[:4]);mo=sum(h[y].sum() for y in ('2018','2021','2022'));ok=[t(h)>=3,sr(h[:'2014'])>0 and sr(h['2015':])>0,x.mean()>0,mo>0]
            print(f"{s:32} t bruto {t(b):5.1f} echt {t(e):5.1f} hoog {t(h):5.1f} x3 {t(x):5.1f} | Sharpe hoog {sr(h[:'2014']):5.2f} {sr(h['2015':]):5.2f} | 18/21/22 "+'/'.join(f'{sr(h[y]):.1f}' for y in ('2018','2021','2022'))+f" | per markt {r[4]:.0f}/jr, {r[5]:+.3f} dagbeweging | "+('KEUZE' if all(ok) else ''.join('+' if o else '-' for o in ok)))
    else:
        for s,r in alles(sys.argv[5:]).items():print(s,'2023 t/m april 2025',' '.join(f"{c} {sr(q['2023':'2025-04-04']):.2f}" for c,q in zip(('bruto','echt','hoog','x3'),r)),'| hoog per jaar',' '.join(f"{y}: {sr(r[2][str(y)]):.2f}" for y in (2023,2024)))
