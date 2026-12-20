"""Vergelijk vaste risicoregels met de overeenkomstige referentie."""
from collections import Counter
import json
from pathlib import Path
import sys
from controle116 import load
from datetime import date,timedelta

def evaluate(name,shift):
    for cost in ('high','x3'):
        a=load('normal114' if shift else 'keep116',cost)
        b=load(name,cost)
        assert a.keys()==b.keys()
        paired=Counter()
        dates=set()
        for d,r in b.items():
            prev=a[d]
            if prev.get('first')==r.get('first'):
                assert prev['status']==r['status'] and prev.get('both')==r.get('both')
            if r['status']!=prev['status']:
                paired[prev['status'],r['status']]+=1
            if (r['status']=='ok')!=(prev['status']=='ok'):
                passed=r if r['status']=='ok' else prev
                dates.add((date.fromisoformat(d)+timedelta(days=passed['first']),r['status']=='ok'))
        print('wijzigingen',paired,'verschillende starts fase 2 naar winst/verlies',Counter(win for dt,win in dates))
        for x in map(json.loads,Path(name+'-'+cost+'.jsonl').read_text().splitlines()):
            assert x['shift']==shift and x['experiment']==x['annualPhase']['mode']
            assert x['challenge'].get({'smooth':'reduced','equal':'divided','local':'changed'}[x['experiment']],0)>0
            assert not x['restart'] and not x['extend']
            assert all(not r['side']['edits'] for r in x['rows'])
            if shift:
                orig=list(map(json.loads,Path(name.replace('shift','')+'-'+cost+'.jsonl').read_text().splitlines()))
                assert x['annualPhase']==orig[x['y']-2023]['annualPhase']
if __name__=='__main__':
    for name in sys.argv[1:] or ['rem122']:
        evaluate(name,name.startswith('shift'))
