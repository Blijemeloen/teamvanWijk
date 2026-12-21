"""Vergelijk beschikbare tickweek met MT5. Geen overdracht van prijzen of kosten."""
from pathlib import Path
import sys, zipfile, csv, io, statistics, datetime
from collections import Counter
bytime={}
bad=0
with zipfile.ZipFile(sys.argv[1]) as z:
    for name in sorted(z.namelist()):
        if '/daily_csv/XAUUSD_' not in name or not name.endswith('.csv') or 'summary' in name:continue
        for row in csv.reader(io.TextIOWrapper(z.open(name))):
            if row[0]=='utc':continue
            t=int(row[1])
            bid,ask=map(float,row[2:4])
            if not 0<bid<=ask:
                bad+=1
                continue
            key=t//300000
            s=round(100*(ask-bid))
            a=bytime.setdefault(key,[t,bid,s,s,0])
            if t<a[0]:a[:3]=[t,bid,s]
            a[3]=min(s,a[3])
            a[4]+=1
mt5={}
with open(next(Path(sys.argv[2]).glob('XAUUSD+_M5_*.csv'))) as f:
    for r in csv.DictReader(f,delimiter='\t'):
        if not r['<DATE>'].startswith('2026.11.'):continue
        t=datetime.datetime.fromisoformat(r['<DATE>'].replace('.','-')+'T'+r['<TIME>']+'+00:00')
        mt5[int(t.timestamp())//300]=(float(r['<OPEN>']),int(r['<SPREAD>']))
print('Ticks',sum(a[4] for a in bytime.values()),'ongeldig',bad,'M5',len(bytime))
# In deze novemberweek staat de MT5-server op UTC+2.
pairs=[(a,mt5[k+24]) for k,a in bytime.items() if k+24 in mt5]
print('Overlappende M5',len(pairs),'gelijke eerste biedprijs',sum(a[1]==b[0] for a,b in pairs))
print('Mediaan absoluut verschil eerste biedprijs USD',round(statistics.median(abs(a[1]-b[0]) for a,b in pairs),3))
print('Mediaan spread in punten bij eerste tick, laagste tick en MT5',
      *[statistics.median(v) for v in zip(*[(a[2],a[3],b[1]) for a,b in pairs])])
print('Eerste spread hoger dan minimum binnen vijf minuten',sum(a[2]>a[3] for a,b in pairs))
