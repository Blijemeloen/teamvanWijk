"""Controleer hoeveel unieke instaptijden achter de herhaalde M-transacties zitten."""
from controle116 import load,compare
from collections import defaultdict
from statistics import mean
import sys
for profile in ('high','x3'):
    base,trial=[load(name,profile) for name in (sys.argv[1:] or ['keep116','midden118'])]
    compare(base,trial)
    for d,r in trial.items():
        fills=r['side']['fills']
        assert len(fills)<=r['side']['edits']
        assert all(p['d'] in (-1,1) for p in fills)
    for direction in (1,-1):
        times=defaultdict(list)
        for r in trial.values():
            for p in r['side']['fills']:
                if p['d']==direction:
                    times[p['t']].append(p['net'])
        if times:
            values=[mean(v) for v in times.values()]
            print(profile,direction,'herhaald',sum(map(len,times.values())),'uniek',len(values),
                  'positief',sum(v>0 for v in values),'gemiddelde per tijdstip',round(mean(values),4))
