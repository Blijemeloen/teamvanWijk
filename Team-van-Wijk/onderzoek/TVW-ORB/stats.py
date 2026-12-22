import pandas as pd,numpy as np,sys
keys=['session','offset','tp','mode']
def stats(g,months,risk):
    x=g.R.to_numpy()*risk/100
    eq=np.r_[1,np.cumprod(1+x)]
    net=np.diff(eq)*10000
    low=eq[:-1]*(1+np.minimum(x,g.adverse.to_numpy()*risk/100))
    dd=100*(1-np.min(low/np.maximum.accumulate(eq)[:-1]))
    mi=months.get_indexer(pd.to_datetime(g.exit,unit='ms').dt.to_period('M'))
    assert mi.min()>=0 and np.all(np.diff(mi)>=0)
    m=np.ones(len(months));np.multiply.at(m,mi,1+x);m=(m-1)*100
    w=net[net>0];l=net[net<0]
    streak=longest=0
    for v in x:
        streak=streak+1 if v<0 else 0
        longest=max(longest,streak)
    return dict(risk=risk,n=len(net),winPct=100*len(w)/len(net),netUSD=sum(net),avgMonth=m.mean(),ddPct=dd,
        pf=-sum(w)/sum(l) if len(l) else None,sharpe=12**.5*m.mean()/m.std(ddof=1) if m.std()>0 else None,
        avgWin=w.mean() if len(w) else None,avgLoss=l.mean() if len(l) else None,ev=net.mean(),longest=longest,
        best=str(months[m.argmax()]),bestPct=max(m),worst=str(months[m.argmin()]),worstPct=min(m),
        lossMonths=sum(m<0),fivePct=100*np.mean(m>=5),
        **{str(y):100*(np.prod(1+m[months.year==y]/100)-1) for y in months.year.unique()},
        **dict(zip(map(str,months),m)))
def report(src):
    df=pd.read_csv('local-'+src+'.csv')
    months=pd.period_range('2019-10' if src=='ticks' else '2023-01','2022-12' if src=='ticks' else '2026-12',freq='M')
    if src=='ticks':months=months[months!=pd.Period('2020-01')]
    rows=[]
    for k,g in df.groupby(keys):
        g=g.sort_values('entry')
        assert (g.entry.values[1:]>g.exit.values[:-1]).all(),k
        for r in [.1,.25,.5,.75,1]:
            rows.append(dict(zip(keys,k))|stats(g,months,r))
    out=pd.DataFrame(rows)
    out.to_csv(src+'.csv',index=False,float_format='%.6g')
    print(src,len(df),len(out),out.query("risk==0.5 and offset==0 and tp=='R1'").iloc[:,:12].to_string(index=False))
if __name__=='__main__':report(sys.argv[1])
