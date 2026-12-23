# C2: kenmerken per kwartier voor NQ en ES. Alles bekend op het beslismoment. Uit: k/c2.npz
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
D=np.load(U+'k/beursdagen.npy');nD=len(D);T=np.arange(15,376,15);nT=len(T);mid=pd.to_datetime(D*86400,unit='s').tz_localize('America/New_York').tz_convert('UTC').tz_localize(None).values.astype('datetime64[s]').astype('int64')
op930=pd.to_datetime([f'{x.date()} 09:30' for x in pd.to_datetime(D*86400,unit='s')]).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None).values.astype('datetime64[s]').astype('int64');Q=op930[:,None]+T[None]*60;N=[];X=[]
def erbij(n,x): N.append(n);X.append(np.broadcast_to(np.asarray(x,float).reshape(nD,-1) if np.ndim(x)>1 else np.asarray(x,float)[:,None],(nD,nT)).astype(np.float32))
class R: # ruwe reeks: slot van de laatste balk die op of voor q klaar is
    def __init__(s,t,c,dt): s.e=t+dt;s.c=c
    def op(s,q,oud=5400): i=np.searchsorted(s.e,q,side='right')-1;g=(i>=0);j=np.maximum(i,0);g&=(q-s.e[j])<=oud;return np.where(g,s.c[j],np.nan)
def rfut(n):
    f=pd.read_parquet(f'{B}hf/fut_{n}.parquet',columns=['ts','open','high','low','close','volume']);t=f.ts.dt.tz_convert('UTC').dt.tz_localize(None).astype('datetime64[s]').astype('int64').to_numpy();return t,f
Y={};SG={}
for m in ('NQ','ES'):
    t,f=rfut(m);c=f.close.to_numpy(float);r=R(t,c,60);d,mi=ny(t);k=(mi>=570)&(mi<960);j=np.searchsorted(D,d);k&=j<nD;k[k]&=D[j[k]]==d[k];A={}
    for q,kol in zip('ohlcv',('open','high','low','close','volume')): a=np.full((nD,390),np.nan);a[j[k],mi[k]-570]=f[kol].to_numpy(float)[k];A[q]=a
    cf=pd.DataFrame(A['c']).ffill(axis=1).to_numpy();of=np.where(np.isfinite(A['o']),A['o'],np.c_[np.full(nD,np.nan),cf[:,:-1]]);hh=np.fmax.accumulate(A['h'],1);ll=np.fmin.accumulate(A['l'],1);v=np.nan_to_num(A['v']);tp=np.nan_to_num((A['h']+A['l']+A['c'])/3);vw=np.cumsum(tp*v,1)/np.maximum(np.cumsum(v,1),1)
    sl=cf[:,-1];pc=np.r_[np.nan,sl[:-1]];rd=np.log(sl/pc);sg=pd.Series(rd).ewm(span=30,min_periods=20).std().shift(1).to_numpy();p=cf[:,T-1];o0=of[:,0];L=lambda a,b:np.log(a/b)/sg[:,None]
    for w in (5,15,30,60,120): erbij(f'{m} {w}m',L(p,r.op(Q-w*60)))
    erbij(f'{m} sinds opening',L(p,o0[:,None]));erbij(f'{m} sinds slot',L(p,pc[:,None]));erbij(f'{m} nacht',L(o0,pc)[:,None] if 0 else (np.log(o0/pc)/sg));erbij(f'{m} sinds 03:00',L(p,r.op(op930-6.5*3600)[:,None]));erbij(f'{m} sinds 08:30',L(p,r.op(op930-3600)[:,None]))
    erbij(f'{m} gisteren dag',np.r_[np.nan,(np.log(sl/o0))[:-1]]/sg);erbij(f'{m} gisteren',np.r_[np.nan,rd[:-1]]/sg)
    for w in (5,20): erbij(f'{m} {w} dagen',pd.Series(rd).rolling(w).sum().shift(1).to_numpy()/sg/np.sqrt(w))
    erbij(f'{m} plek in dag',(p-ll[:,T-1])/np.maximum(hh[:,T-1]-ll[:,T-1],1e-9));erbij(f'{m} VWAP',L(p,vw[:,T-1]))
    ab=np.abs(np.log(p/o0[:,None]));erbij(f'{m} ruis',np.log(p/o0[:,None])/pd.DataFrame(ab).rolling(14,min_periods=10).mean().shift(1).to_numpy())
    r5=np.diff(np.log(np.c_[o0,cf[:,4::5]]),axis=1)**2;rv=np.sqrt(np.cumsum(r5,1))[:,T//5-1];erbij(f'{m} drukte koers',rv/pd.DataFrame(rv).rolling(20,min_periods=10).mean().shift(1).to_numpy());erbij(f'{m} volatiliteit',np.log(sg*100))
    e=np.where(np.isfinite(A['o'][:,T]),A['o'][:,T],np.nan);nx=np.c_[of[:,T[1:]],sl] # stuk van kwartier tot kwartier
    Y[m+'_kw']=np.log(nx/e);e30=np.c_[of[:,T[2:]],sl,sl];e60=np.c_[of[:,T[4:]],sl,sl,sl,sl];Y[m+'_30']=np.log(e30/e);Y[m+'_60']=np.log(e60/e);Y[m+'_slot']=np.log(sl[:,None]/e);SG[m]=sg
i=N.index
erbij('NQ-ES 30m',X[i('NQ 30m')]-X[i('ES 30m')]);erbij('NQ-ES dag',X[i('NQ sinds opening')]-X[i('ES sinds opening')])
# andere markten
def markt(n):
    if n=='XAU': a=np.fromfile(B+'r108/k/M5.bar').reshape(-1,7);return R((a[:,0]//1000).astype('int64'),a[:,4],300)
    z=np.load(f'{B}r99/npz/5_{n}.npz');return R(z['t'].astype('int64'),z['c'].astype(float),300)
for n in ('US2000','US30','GER40','EU50','JP225','WTI','EURUSD','USDJPY','AUDUSD','XAU'):
    r=markt(n);s16=r.op(op930+390*60);pc=np.r_[np.nan,s16[:-1]];sg=pd.Series(np.log(s16/pc)).ewm(span=30,min_periods=20).std().shift(1).to_numpy()[:,None];p=r.op(Q);erbij(n+' 30m',np.log(p/r.op(Q-1800))/sg);erbij(n+' sinds slot',np.log(p/pc[:,None])/sg)
# breedte
z=np.load(U+'k/breedte.npz');NM=list(z['namen']);cs=lambda x:np.concatenate([np.zeros((nD,1)),np.cumsum(x,1)],1)
for g,(gn,m) in enumerate((('SP','ES'),('ND','NQ'))):
    s={n:z['S'][g,q].astype(float) for q,n in enumerate(NM)};n=np.maximum(s['n'],1);tk,nh,sv,dv,rm=(cs(s[q]) for q in('tick','nhl','sv','dv','rm'));cw={w:X[i(f'{m} {w}m')]*SG[m][:,None] for w in(30,60)}
    for w in (30,60):
        b=np.maximum(T-w,0);erbij(f'{gn} volume {w}',zrol((sv[:,T]-sv[:,b])/np.maximum(dv[:,T]-dv[:,b],1e-9)));erbij(f'{gn} tikken {w}',zrol((tk[:,T]-tk[:,b])/n[:,T-1]));erbij(f'{gn} toppen {w}',zrol((nh[:,T]-nh[:,b])/n[:,T-1]));erbij(f'{gn} gewoon-gewogen {w}',zrol((rm[:,T]-rm[:,b])/n[:,T-1]-cw[w]))
    a=T-1;erbij(gn+' volume dag',zrol(sv[:,T]/np.maximum(dv[:,T],1e-9)));erbij(gn+' stijgers opening',zrol(s['adO'][:,a]/n[:,a]));erbij(gn+' stijgers gisteren',zrol(s['adPC'][:,a]/n[:,a]));erbij(gn+' boven VWAP',zrol(s['vw'][:,a]/n[:,a]))
    erbij(gn+' gewoon-gewogen dag',zrol(s['rO'][:,a]/n[:,a]-X[i(m+' sinds opening')]*SG[m][:,None]));erbij(gn+' gewoon-gewogen gisteren',zrol(s['rPC'][:,a]/n[:,a]-X[i(m+' sinds slot')]*SG[m][:,None]));erbij(gn+' spreiding',zrol(np.sqrt(np.maximum(s['rO2'][:,a]/n[:,a]-(s['rO'][:,a]/n[:,a])**2,0))))
# optiestromen
for s in ('QQQ','SPY','IWM'):
    f=pd.read_parquet(f'{U}k/flow/{s}.parquet').sort_values('ts');d,m=ny(f.ts.to_numpy());j=np.searchsorted(D,d);k=(m>=570)&(m<975)&(j<nD);k[k]&=D[j[k]]==d[k];f=f[k];j=j[k];b=(m[k]-570)//5
    G=lambda x:(lambda A:(np.add.at(A,(j,b),x.to_numpy(float)),cs(A))[1])(np.zeros((nD,81)));C=dict(cp=G(f.call_ask_premium-f.call_bid_premium),pp=G(f.put_ask_premium-f.put_bid_premium),tp=G(f.call_premium+f.put_premium),cv=G(f.call_ask_volume-f.call_bid_volume),pv=G(f.put_ask_volume-f.put_bid_volume),tv=G(f.call_volume+f.put_volume));K5=T//5
    for w,l in (('30',np.maximum(K5-6,0)),('dag',K5*0)):
        q=lambda a:C[a][:,K5]-C[a][:,l];t1=np.maximum(q('tp'),1);v1=np.maximum(q('tv'),1);leeg=C['tp'][:,-1]<=0
        for nm,x in (('premie',(q('cp')-q('pp'))/t1),('volume',(q('cv')-q('pv'))/v1),('calls',q('cp')/t1),('puts',q('pp')/t1),('drukte',np.log(t1))): x=x.copy();x[leeg]=np.nan;erbij(f'{s} {nm} {w}',zrol(x))
    n1=C['cp'][:,-1]-C['pp'][:,-1];t1=np.maximum(C['tp'][:,-1],1);erbij(s+' gisteren',zrol(pd.Series(n1/t1).shift(1).to_numpy()[:,None])[:,0]);erbij(s+' 5 dagen',zrol((pd.Series(n1).rolling(5).sum()/pd.Series(t1).rolling(5).sum()).shift(1).to_numpy()[:,None])[:,0])
# stand van de optiehandelaren en VIX van gisteren
g=pd.read_csv(B+'r107/ruw/dix.txt');gd=pd.to_datetime(g.date).values.astype('datetime64[D]').astype(int);ig=np.searchsorted(gd,D)-1
for n,x in (('GEX',g.gex/g.price**2),('DIX',g.dix)): erbij(n,x.rolling(252,min_periods=200).rank(pct=True).to_numpy()[ig])
def cboe(n): f=pd.read_csv(B+f'r107/ruw/cboe_{n}.csv');k=[c for c in f.columns if c.upper() in('CLOSE',n)][0];d=pd.to_datetime(f[f.columns[0]]).values.astype('datetime64[D]').astype(int);i=np.searchsorted(d,D)-1;return f[k].to_numpy(float)[i],f[k].to_numpy(float)[np.maximum(i-1,0)]
v,v0=cboe('VIX');v3,_=cboe('VIX3M');erbij('VIX',np.log(v));erbij('VIX verandering',np.log(v/v0));erbij('VIX/VIX3M',v/v3)
erbij('tijd',np.repeat(T[None],nD,0));erbij('weekdag',(D+3)%7);erbij('dag van de maand',pd.to_datetime(D*86400,unit='s').day.to_numpy())
X=np.stack(X,2);X[~np.isfinite(X)]=np.nan;np.savez(U+'k/c2.npz',X=X,N=np.array(N),D=D,T=T,sNQ=SG['NQ'],sES=SG['ES'],**Y);print(X.shape,'gevuld %.3f'%np.isfinite(X[150:]).mean());le=[(n,round(float(np.isfinite(X[150:,:,q]).mean()),2)) for q,n in enumerate(N)];print('minst gevuld:',sorted(le,key=lambda x:x[1])[:8])
