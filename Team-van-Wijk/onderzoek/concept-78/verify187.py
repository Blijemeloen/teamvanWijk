"""Forward-only independent state machine over the original M15 export."""
from herstel187 import pd,starts,load,server
from pathlib import Path
import json
native=pd.read_csv(next(Path('../../../Cas van Wijk/marktdata-mt5').glob('XAU*M15_*')),sep='\t')
stamp=pd.to_datetime(native['<DATE>']+' '+native['<TIME>'],format='%Y.%m.%d %H:%M:%S')
t=(pd.DatetimeIndex(stamp)-pd.Timedelta(hours=7)).tz_localize('America/New_York').as_unit('s').asi8+900
valid=load().resample('15min',label='right').size()
complete=set(valid[valid==3].index.as_unit('s').asi8)
assert complete.issubset(set(t))
book={s:(h,l,c) for s,h,l,c in zip(t,native['<HIGH>'],native['<LOW>'],native['<CLOSE>']) if s in complete}
openings={}
for day in pd.date_range('2023-01-03','2026-12-18',freq='B'):
    for name,_,s in starts(day.date()):
        openings.setdefault(s,[]).append(name)
active={};positions=[];mask=set();full=set()
for q in range(min(openings),max(openings)+8*3600,900):
    if q in book:
        h,l,c=book[q]
        positions=[(end,edge) for end,edge in positions if end>q and c<=edge]
        for name,(age,high,low,first) in list(active.items()):
            age+=1
            if age<=2:high=max(h,high);low=min(l,low)
            elif age>=16 or first and (age>first+3 or c<low) or not first and c<low:
                del active[name];continue
            elif not first and c>high:first=age
            elif first and low<c<high:
                positions.append((q+14400,high));full.update(range(q,q+14400,900))
                del active[name];continue
            active[name]=(age,high,low,first)
    else:
        active.clear()
        positions=[(end,edge) for end,edge in positions if end>q]
    if positions:mask.add(q)
    for name in openings.get(q,[]):active[name]=(0,0,float('inf'),0)
expected=json.loads(Path('local187.json').read_text())
assert [sorted(map(server,a)) for a in (mask,full)]==expected
print('M15 native, complete, unused',len(t),len(complete),len(t)-len(complete))
print('fixed, shorter, unblocked, missing in shorter',len(full),len(mask),len(full-mask),len(mask-{v-900 for v in book}))
