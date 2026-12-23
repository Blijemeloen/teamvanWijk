# D: marktbreedte -> US500/US100, kiesjaren juni 2016 - 2022
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
z=np.load(U+'k/breedte.npz');NM=list(z['namen']);DD=z['dagen'];eind=19358;k0=(DD>=17000-50)&(DD<eind);D=DD[k0] # t/m 2022-12-31
T0=np.arange(30,390,30);uit=[];nt=0
for g,(fu,mk) in enumerate((('ES','US500'),('NQ','US100'))):
    s={n:z['S'][g,i][k0].astype(float) for i,n in enumerate(NM)};n=np.maximum(s['n'],1);o,c=fut(fu,D);ro=np.log(c/o[:,:1]);pc=np.r_[np.nan,c[:-1,-1]];rp=np.log(c/pc[:,None]);cs=lambda x:np.concatenate([np.zeros((len(D),1)),np.cumsum(x,1)],1)
    tk,nh,sv,dv,rm=(cs(s[q]) for q in ('tick','nhl','sv','dv','rm'));F={}
    for w in (30,60):
        a=T0;b=np.maximum(T0-w,0);F[f'tikken {w}m']=(tk[:,a]-tk[:,b])/n[:,a-1]/w;F[f'toppen-bodems {w}m']=(nh[:,a]-nh[:,b])/n[:,a-1];F[f'volume omhoog {w}m']=(sv[:,a]-sv[:,b])/np.maximum(dv[:,a]-dv[:,b],1e-9)
        ri=ro[:,a-1]-np.where(b>0,ro[:,np.maximum(b-1,0)],0);F[f'gewoon min gewogen {w}m']=(rm[:,a]-rm[:,b])/n[:,a-1]-ri
    a=T0-1;F['stijgers sinds opening']=s['adO'][:,a]/n[:,a];F['stijgers sinds gisteren']=s['adPC'][:,a]/n[:,a];F['boven VWAP']=s['vw'][:,a]/n[:,a];F['gewoon min gewogen dag']=s['rO'][:,a]/n[:,a]-ro[:,a];F['gewoon min gewogen sinds gisteren']=s['rPC'][:,a]/n[:,a]-rp[:,a]
    F['spreiding']=np.sqrt(np.maximum(s['rO2'][:,a]/n[:,a]-(s['rO'][:,a]/n[:,a])**2,0));F['volume omhoog dag']=sv[:,T0]/np.maximum(dv[:,T0],1e-9);F['koers sinds opening']=ro[:,a]
    zi=zrol(ro[:,a])
    for q in ('stijgers sinds opening','volume omhoog dag','boven VWAP','tikken 60m'): F[q+' zonder koers']=zrol(F[q])-zi*.8
    e=np.where(np.isfinite(o[:,T0]),o[:,T0],c[:,T0-1]);X={'30m':c[:,T0+29],'60m':c[:,np.minimum(T0+59,389)],'slot':c[:,[389]*len(T0)]}
    for fn,f in F.items():
        zf=f if fn.endswith('koers') and fn!='koers sinds opening' else zrol(f);zf=np.clip(zf,-3,3)
        for xn,x in X.items():
            y=np.log(x/e)*1e4;ok=np.isfinite(zf)&np.isfinite(y);p=np.where(ok,zf*y,0);w=np.where(ok,np.abs(zf),0);nt+=1;d=p.sum(1);dd=ok.any(1);lin=p.sum()/w.sum();t=tw(d[dd]);h=len(D)//2;r=[mk,fn,xn,lin,t]
            q=ok&(np.abs(zf)>1.5);sg=np.sign(zf)*y;v=np.where(q,sg,0).sum(1);r+=[int(q.sum()),sg[q].mean() if q.any() else np.nan,tw(v[q.any(1)]),sg[:h][q[:h]].mean(),sg[h:][q[h:]].mean()];uit.append(r)
print(nt,'metingen. + = met de breedte mee, - = ertegenin. Kosten US500 1.3/2.6, US100 1.1/2.2 bp')
uit.sort(key=lambda r:-abs(r[4] if np.isfinite(r[4]) else 0))
for r in uit[:22]: print('%-6s %-34s %-5s lineair %+5.2f bp (t %+4.1f) | sterk signaal n %5d %+5.1f bp (t %+4.1f) helften %+.1f/%+.1f'%tuple(r))
