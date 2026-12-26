"""Offline research integration. Never writes a trading configuration."""
import sys,json,hashlib
import numpy as np,pandas as pd
from orb import ROOT
sys.path.insert(0,str(ROOT/'tradingbedrijf'))
from bedrijf import db,brein
D=86400000
def stamp(day):return pd.Timestamp(day,tz='UTC').value//1000000
def challenge(a,risk,consistent):
    en=a.entry.values;ex=a.exit.values
    day=pd.to_datetime(ex,unit='ms',utc=True).tz_convert('Europe/Prague').date
    units=a.unit.values;rr=a.R.values;mae=a.adverse.values
    def phase(start,end,target,payout=False):
        bal=peak=10000.;days=set();profits={};month=None
        for i in range(en.searchsorted(start),len(en)):
            if ex[i]>=end:break
            key=day[i].month
            if payout and month!=key and bal>10000:bal=peak=10000.
            month=key
            factor=1 if bal>9950 else .7 if bal>9800 else .4 if bal>9600 else .25 if bal>9400 else .1
            size=min(100,int(bal*risk/100*factor/units[i]))
            u=size*units[i]
            if size<1 or bal-u<=9000:continue
            low=bal+u*mae[i]
            if low<=max(9000,bal-500,peak*.8):return 'loss',ex[i]
            bal+=u*rr[i];peak=max(bal,peak)
            days.add(en[i]//D)
            profits[day[i]]=profits.get(day[i],0)+u*rr[i]
            if bal>=target and len(days)>=4 and (not consistent or max(profits.values())<=.15*(bal-10000)):
                return 'pass',ex[i]
        return 'time',end
    last=stamp('2026-12-18')
    counts=dict(loss=0,time=0,passed=0,follow90=0,lostKeep=0,lostPay=0)
    for year in range(2023,2027):
        first=stamp(str(year)+'-01-01')
        final=min(stamp(str(year)+'-12-31'),last-90*D)
        wins=0
        for q in range(61):
            start=first+int(.5+(final-first)/D*q/60)*D
            end=start+90*D
            status,close=phase(start,end,11000)
            if status=='pass':status,close=phase((close//D+1)*D,end,10500)
            if status!='pass':counts[status]+=1;continue
            counts['passed']+=1;wins+=1
            start=(close//D+1)*D
            if start+90*D<=last:
                counts['follow90']+=1
                for flag,k in enumerate(['lostKeep','lostPay']):
                    counts[k]+=int(phase(start,start+90*D,np.inf,flag)[0]=='loss')
        counts[str(year)]=wins
    assert counts['loss']+counts['time']+counts['passed']==244
    return counts

def review():
    extra=pd.read_csv('local-extras.csv')
    e=pd.read_csv('local-events.csv')
    e['fake']=e.reason.isin(['sl','both'])
    e['size']=pd.cut(e.width/e.atr,[0,1,2,np.inf],labels=['small','medium','large'])
    groups=[]
    for col in ['weekday','side','size','first']:
        for (sess,k),v in e.dropna(subset=['R']).groupby(['session',col],observed=True):
            groups.append(dict(session=sess,field=col,value=k,n=len(v),meanR=v.R.mean(),fake=v.fake.mean(),mae=v.adverse.mean(),mfe=v.mfe.mean()))
    pd.DataFrame(groups).to_csv('diagnose.csv',index=False)
    cid=hashlib.sha256(e.to_csv(index=False).encode()).hexdigest()[:12]
    con=db.verbinding()
    con.execute('CREATE TABLE IF NOT EXISTS orb_events(run TEXT, session TEXT, signal INTEGER, payload TEXT, PRIMARY KEY(run,session,signal))')
    with db.transactie() as c:
        c.executemany('INSERT OR IGNORE INTO orb_events VALUES (?,?,?,?)',[(cid,v['session'],v['signal'],json.dumps(v)) for v in json.loads(e.to_json(orient='records'))])
    rng=np.random.default_rng(180)
    folds=[];monte=[];prop=[]
    for (name,tp),g in extra[extra['mode'].isin(['guard','guard1'])].groupby(['session','tp']):
        g=g.sort_values('entry')
        for r in [.5,.9]:
            for rule in (False,True):
                prop.append(dict(session=name,tp=tp,risk=r,consistent=rule,**challenge(g,r,rule)))
        z=.005*g.R.to_numpy()
        indices=(rng.integers(len(z),size=(2000,(len(z)+4)//5,1))+np.arange(5))%len(z)
        eq=np.cumprod(1+z[indices.reshape(2000,-1)[:,:len(z)]],axis=1)
        dd=1-(eq/np.maximum.accumulate(np.maximum(1,eq),axis=1)).min(axis=1)
        monte.append(dict(session=name,tp=tp,loss=np.mean(eq[:,-1]<1),dd95=np.quantile(dd,.95),p05=np.quantile(eq[:,-1]-1,.05)))
        for year in [2024,2025,2026]:
            cut=stamp(str(year)+'-01-01')
            train=g[g.exit<cut]
            test=g[(g.entry>=cut)&(g.exit<stamp(str(year+1)+'-01-01'))]
            bad=train.groupby('weekday').R.mean().idxmin()
            direction=train.groupby('side').R.mean().idxmax()
            mid=train.width.median()
            small=train.groupby(train.width<=mid).R.mean().idxmax()
            for typ,rule,mask in [('skip',bad,test.weekday!=bad),('side',direction,test.side==direction),('width',f'<= {mid:.3f} is {small}',(test.width<=mid)==small)]:
                folds.append(dict(session=name,tp=tp,year=year,field=typ,rule=rule,n=sum(mask),baseR=test.R.sum(),newR=test[mask].R.sum()))
    for name,rows in [('prop',prop),('folds',folds),('monte',monte)]:pd.DataFrame(rows).to_csv(name+'.csv',index=False)
    result=pd.concat([pd.read_csv(x+'.csv') for x in ('base','extras','ticks')])
    fields=['session','mode','tp','n','avgMonth','ddPct','winPct','pf']
    focus=result.query("risk==.5 & offset==0 & ((mode=='base' & tp=='R1') | mode=='guard' | mode=='guard1')")[fields]
    info=dict(variants=len(result),events=len(e),folds=len(folds),reference=json.loads(focus.to_json(orient='records')),version=cid)
    with open('summary.json','w') as f:json.dump(info,f,indent=2)
    for name,rows in [('resultaten',info),('hypothesen',folds),('challenge',prop)]:
        for i,part in enumerate([rows] if isinstance(rows,dict) else [rows[k:k+12] for k in range(0,len(rows),12)]):
            brein.bewaar('TVW-ORB '+cid+' '+name+' '+str(i),json.dumps(part,default=str),'TVW-ORB offline M15',soort='hypothese' if name=='hypothesen' else 'onderzoek')
    print(cid,con.execute('SELECT count(*) FROM orb_events WHERE run=?',(cid,)).fetchone()[0])
if __name__=='__main__':review()
