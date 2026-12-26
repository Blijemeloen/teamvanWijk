"""XAU MT5 research. No broker connection. UTC internally."""
import pandas as pd,numpy as np,sys,json
from pathlib import Path
from ticks import starts,targets,side
ROOT=Path('../../../Cas van Wijk')
def load():
    f=next((ROOT/'marktdata-mt5').glob('XAU*M5_*'))
    x=pd.read_csv(f,sep='\t')
    x.columns='day time o h l c v real sp'.split()
    stamp=pd.to_datetime(x.day+' '+x.time,format='%Y.%m.%d %H:%M:%S')
    x.index=(pd.DatetimeIndex(stamp)-pd.Timedelta(hours=7)).tz_localize('America/New_York').tz_convert('UTC')
    assert x.index.is_monotonic_increasing and x.index.is_unique and (x.l<=x[['o','c']].min(axis=1)).all() and (x.h>=x[['o','c']].max(axis=1)).all()
    return x
def indicators(x):
    bars=x.resample('15min',label='right',closed='left').agg(dict(o='first',h='max',l='min',c='last',v='sum',sp='size'))
    b=bars[bars.sp==3].copy()
    b['atr']=(np.maximum(b.h,b.c.shift())-np.minimum(b.l,b.c.shift())).rolling(14).mean()
    b['vol']=b.v.shift().rolling(20).mean()
    for n in [50,200]: b['ema'+str(n)]=b.c.ewm(span=n,min_periods=n,adjust=False).mean()
    for n in [1,4]:
        c=b.c.resample(str(n)+'h',closed='right',label='right').last().dropna()
        b['trend'+str(n)]=(c-c.ewm(span=50,min_periods=50,adjust=False).mean()).reindex(b.index,method='ffill')
    return b
def run(extra,standard=False):
    x=load();b=indicators(x)
    o,h,l,c=x[['o','h','l','c']].to_numpy().T
    sp=x.sp.clip(lower=8).to_numpy()*.016
    t=x.index.as_unit('s').asi8
    days=x.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)
    diff=np.diff(days.tz_localize(None).normalize().as_unit('s').asi8)//86400
    swaps=np.cumsum(np.r_[0,(diff+2*((days.weekday[1:]==3)&(diff>0)))*c[:-1]])
    ix=dict(zip(t,range(len(x))))
    bars=dict(zip(b.index.as_unit('s').asi8,b.itertuples()))
    counts=dict(rows=len(t),bars=len(b),missing=0,signals=0,gap=0,noBreak=0)
    news=set()
    if Path('local-news.csv').exists():
        cal=pd.read_csv('local-news.csv')
        news=set(cal.loc[(cal.Currency=='USD')&cal.Event.isin(['Core CPI m/m','Non-Farm Employment Change','FOMC Statement']),'DateTime'].str[:10])
        assert min(news)<='2023-01-31' and max(news)>='2026-12-01'
    rows=[];events=[];busy={}
    def trade(i,d,sl,reward,mode,end):
        e=(o[i]+(sp[i] if d>0 else 0))*(1+d*.00006)
        r=(e-sl)*d;fee=e*.000048;budget=r+fee+sl*.00006
        if r<=0 or reward<=0 or not np.isfinite(reward):return
        target=e+d*reward;stop=sl;part=1.;real=0.;mae=mfe=0.;swap=0.
        for j in range(i,len(t)):
            a=sp[j] if d<0 else 0.
            op=o[j]+a;bad=(l[j] if d>0 else h[j])+a;good=(h[j] if d>0 else l[j])+a
            if j>i:swap+=(swaps[j]-swaps[j-1])*(.0002 if d>0 else .00005)*part
            stophit=d*(bad-stop)<=0;win=d*(good-target)>=0
            reason=''
            if mode=='close' and t[j]>=end or j==len(t)-1:
                out=op*(1-d*.00006);reason='time' if t[j]>=end and mode=='close' else 'end'
                bad=good=op
            elif d*(op-target)>=0:
                out=target;reason='tp';bad=good=op
            elif stophit:
                out=(min(op,stop) if d>0 else max(op,stop))*(1-d*.00006);reason='both' if win else 'sl'
                bad=out;good=op
            elif win:
                out=target;reason='tp';good=target
            mae=min(mae,(real+part*d*(bad-e)-fee-swap)/budget)
            mfe=max(mfe,d*(good-e)/budget)
            if reason:
                net=(real+part*d*(out-e)-fee-swap)/budget
                return dict(R=net,adverse=min(mae,net),mfe=mfe,entry=int(t[i])*1000,exit=int(t[j])*1000,reason=reason,
                    unit=budget,spread=sp[i],dist=r,reward=reward)
            if d*(good-e)>=r:
                if mode=='be':stop=e
                if mode=='trail':stop=d*max(stop*d,good*d-r)
                if mode=='half' and part==1:part=.5;real=.5*r
    for date in pd.date_range('2023-01-03','2026-12-18',freq='B'):
        for name,offset,s in starts(date.date(),[0] if extra or standard else [-30,0,30]):
            end=s+({'Tokyo':480,'London':510,'NY':540,'NYSE':390}[name]*60 if standard else 14400)
            f,g=bars.get(s+900),bars.get(s+1800)
            if not f or not g:counts['missing']+=1;continue
            hi=max(f.h,g.h);lo=min(f.l,g.l);w=hi-lo
            if w<=0:continue
            prior=0;inside=False;first=None;firstdir=0;second=False
            for u in range(s+2700,end,900):
                y=bars.get(u)
                if y is None or u not in ix:counts['gap']+=1;break
                d=side(y.c,hi,lo)
                if not d:
                    inside=True;prior=0;continue
                if prior==d:continue
                prior=d;i=ix[u];sl=lo if d>0 else hi
                counts['signals']+=1
                e=(o[i]+(sp[i] if d>0 else 0))*(1+d*.00006)
                r=(e-sl)*d
                common=dict(date=str(date.date()),session=name,offset=offset,side=d,width=w,atr=y.atr,weekday=date.weekday())
                def add(tp,dist,mode,idx=i):
                    key=(name,offset,tp,mode)
                    if busy.get(key,0)>=t[idx]*1000:return
                    z=trade(idx,d,sl,dist,mode,end)
                    if z:
                        busy[key]=z['exit']
                        rows.append(dict(**common,**z,tp=tp,mode=mode))
                    return z
                if extra:
                    info=trade(i,d,sl,r,'close',end)
                    events.append(dict(**common,signal=u,first=first is None,**(info or {})))
                if first is not None:
                    if extra and not second and inside and firstdir==-d and first and first['exit']<u*1000 and first['reason'] in ('sl','both'):
                        add('R1',r,'second');second=True
                    continue
                first=False;firstdir=d;inside=False
                if standard:
                    if sp[i]<=.15*r:add('R1',r,'standard')
                    continue
                if not extra:
                    for label,dist in targets(r,w,y.atr).items():add(label,dist,'base')
                    continue
                first=add('R1',r,'second') or False
                for mode,ok in dict(ema50=d*(y.c-y.ema50)>0,ema200=d*(y.c-y.ema200)>0,
                    emaPair=d*(y.ema50-y.ema200)>0,atrBand=.5*y.atr<=w<=2*y.atr,volume=y.v>y.vol,
                    minRange=w>=y.atr,maxRange=w<=2*y.atr,spread=sp[i]<=.1*r,
                    outside=d*(y.c-(hi if d>0 else lo))>=.25*(y.h-y.l),
                    H1=d*y.trend1>0,H4=d*y.trend4>0,be=True,trail=True,half=True,close=True).items():
                    if ok:add('R2',2*r,mode)
                if news and str(date.date()) not in news:add('R2',2*r,'news')
                if sp[i]<=.15*r:
                    add('R2',2*r,'guard')
                    add('R1',r,'guard1')
                for v in range(u+900,end,900):
                    p=bars.get(v)
                    if not p or v not in ix or d*(p.c-sl)<=0:break
                    if (p.l<=hi<p.c if d>0 else p.h>=lo>p.c):
                        j=ix[v];ee=(o[j]+(sp[j] if d>0 else 0))*(1+d*.00006)
                        add('R2',2*d*(ee-sl),'retest',j);break
            if first is None:counts['noBreak']+=1
    src='standard' if standard else 'extras' if extra else 'base'
    pd.DataFrame(rows).to_csv('local-'+src+'.csv',index=False)
    if events:pd.DataFrame(events).to_csv('local-events.csv',index=False)
    print(src,counts)
if __name__=='__main__':run(sys.argv[1]=='extras',sys.argv[1]=='standard')
