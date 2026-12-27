"""Concept 185. Confirmed M15 breakout followed by a failed close. Offline only."""
import numpy as np
import pandas as pd
from collections import Counter
from orb import load,indicators
from ticks import starts,side
from review import challenge
from stats import stats

def candidates(window):
    hi=max(window[0].h,window[1].h)
    lo=min(window[0].l,window[1].l)
    if hi<=lo:return
    for k in range(2,min(15,len(window))):
        d=side(window[k].c,hi,lo)
        if not d:continue
        for j in range(k+1,min(k+4,15,len(window))):
            z=window[j].c
            if lo<z<hi:
                segment=window[k:j+1]
                stop=max(v.h for v in segment) if d>0 else min(v.l for v in segment)
                yield j,-d,stop,lo if d>0 else hi
                return
            if side(z,hi,lo)==-d:return
        return

def run():
    x=load();m=indicators(x)
    bars=dict(zip(m.index.as_unit('s').asi8,m.itertuples()))
    t=x.index.as_unit('s').asi8
    o,h,l=x[['o','h','l']].to_numpy().T
    spread=x.sp.clip(lower=8).to_numpy()/100
    idx=dict(zip(t,range(len(t))))
    records=[];audit=Counter();used=set()
    server=(x.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)).normalize()
    close=x.c.to_numpy()
    for date in pd.date_range('2023-01-03','2026-12-18',freq='B'):
        for name,_,s in starts(date.date()):
            audit['starts']+=1
            end=s+14400
            window=[]
            for u in range(s+900,end+1,900):
                if u not in bars:
                    audit['incompleteWindow']+=1;break
                window.append(bars[u])
            # A later hole
            # cannot remove an earlier decision.
            if len(window)<4:continue
            event=next(candidates(window),None)
            if event is None:continue
            j,d,extreme,target=event
            now=s+(j+1)*900
            audit['signals']+=1
            if now not in idx:
                audit['noQuote']+=1;continue
            for mode,mult,slip,delay in [('high',1.6,.00006,0),('delay',1.6,.00006,300),('x3',2.5,.0001,0)]:
                i=idx.get(now+delay)
                if i is None: audit['missingEntry']+=1;continue
                if delay and (l[i-1]<=min(target,extreme) or h[i-1]>=max(target,extreme)):
                    audit['delayTouched']+=1;continue
                # Last closed spread for short stop buffer. Current bar
                # spread proxies execution only, as in the project engine.
                stop=extreme-d*.01+(spread[idx[now]-1]*mult if d<0 else 0)
                px=(o[i]+(spread[i]*mult if d>0 else 0))*(1+d*slip)
                risk=d*(px-stop)
                if risk<=0 or d*(target-px)<=0 or spread[i]*mult>.15*risk:
                    audit[mode+'Rejected']+=1;continue
                fee=.00003*mult*px
                unit=risk+fee+stop*slip
                mae=0.
                for q in range(i,len(t)):
                    if q>i and t[q]-t[q-1]!=300:audit['gapInTrade']+=1
                    a=spread[q]*mult if d<0 else 0
                    op=o[q]+a
                    bad=(l[q] if d>0 else h[q])+a
                    good=(h[q] if d>0 else l[q])+a
                    if t[q]>=end:
                        out=op*(1-d*slip);reason='time';bad=out
                    elif d*(op-target)>=0:
                        out=target;reason='tp';bad=op
                    elif d*(bad-stop)<=0:
                        out=(min(op,stop) if d>0 else max(op,stop))*(1-d*slip)
                        reason='both' if (good-target)*d>=0 else 'sl';bad=out
                    elif d*(good-target)>=0:
                        out=target;reason='tp'
                    else:
                        mae=min(mae,(d*(bad-px)-fee)/unit);continue
                    if t[q]>end:
                        audit['lateExit']+=1
                        nights=(server[q]-server[i]).days
                        if nights:
                            fee+=close[q-1]*(nights+2*(server[q].weekday()==3))*(.0002 if d>0 else .00005)
                            audit['roll']+=1
                    net=(d*(out-px)-fee)/unit
                    records.append(dict(session=name,mode=mode,entry=int(t[i])*1000,exit=int(t[q])*1000,
                        R=net,adverse=min(mae,net,(d*(bad-px)-fee)/unit),unit=unit,reason=reason))
                    used.update(range(i,q+1))
                    break
                else:raise ValueError('Onvolledige positie')
    table=[];prop=[]
    for (session,mode),g in pd.DataFrame(records).groupby(['session','mode']):
        assert g.entry.is_monotonic_increasing and not (g.entry//86400000).duplicated().any()
        info=dict(session=session,mode=mode,both=sum(g.reason=='both'),meanR=g.R.mean())
        table.append(info|stats(g,pd.period_range('2023-01','2026-12',freq='M'),.5))
        prop.append(info|challenge(g,.5,False))
    print(dict(audit),'total',len(t),'exposed',len(used))
    result=pd.DataFrame(table)
    print(result[['session','mode','n','meanR','avgMonth','lossMonths','fivePct','2023','2024','2025','2026']].round(3).to_string(index=False))
    result.to_csv('reversal185.csv',index=False,float_format='%.8g')
    pd.DataFrame(prop).to_csv('challenge185.csv',index=False,float_format='%.8g')

if __name__=='__main__':run()
