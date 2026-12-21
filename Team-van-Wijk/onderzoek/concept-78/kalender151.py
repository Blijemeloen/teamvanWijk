"""Gebruik alleen datumlabels, geen achteraf ingevulde uitkomsten of ramingen."""
import csv, io, zipfile, sys, json, datetime, collections
from pathlib import Path
events=collections.defaultdict(list)
excluded=collections.Counter()
with zipfile.ZipFile(sys.argv[1]) as z:
    rows=csv.DictReader(io.TextIOWrapper(z.open('raw/calendar/economic_calendar_enriched.csv')))
    for row in rows:
        day=datetime.date.fromisoformat(row['timestamp_utc'][:10])
        if not '2023-01-01'<=str(day)<='2026-12-18':continue
        k={'Non-Farm Employment Change (NFP)':'jobs','CPI m/m & y/y':'inflation','FOMC Statement & Rate Decision':'fed'}.get(row['event_name'])
        if not k:continue
        if row['source']=='simulated' or row['is_simulated'].lower()=='true':
            excluded['simulated']+=1
            continue
        if k=='fed' and day.weekday() not in (2,3):
            excluded['otherWeekdayFed']+=1
            continue
        events[k].append(str(day))
assert all(len(a)==len(set(a)) for a in events.values())
assert len(events['fed'])==32
Path(sys.argv[2]).write_text(json.dumps(events))
print('Uitgesloten',dict(excluded))
for k,dates in events.items():
    print(k,len(dates),'jaren',dict(collections.Counter(d[:4] for d in dates)),'dag van maand',dict(collections.Counter(d[8:] for d in dates)))
