"""Controleer alle starts en onderscheid nieuwe successen en verloren starts."""
from collections import Counter
from datetime import date
from controle147 import load
for mode in ('open150','stress150'):
    ref=None
    for cost in ('high','x3'):
        annual=None
        for prefix in ('','shift'):
            baseline=load(prefix+'keten135',cost)
            rows=load(prefix+mode,cost)
            assert [r['y'] for r in rows]==[2023,2024,2025,2026]
            status=Counter()
            chosen=[]
            for a,b in zip(baseline,rows,strict=True):
                s=b['feed']['resolution']
                assert s['mode']==mode and s['complete']+s['partial']==s['quarters']
                assert s['complete']*3+s['rawUnused']==281338
                assert s['adjusted']>0
                if ref is None:
                    print(s)
                    ref=s
                assert s==ref and b['hours']==a['hours'] and b['combined']
                assert b['shift']==bool(prefix) and b['cost']==cost
                assert all(b[k]['maxRisico']<=.8 and b[k]['over']==0 for k in ('challenge','jaar'))
                assert len(b['rows'])==61 and b['ok']==sum(r['status']=='ok' for r in b['rows'])
                for before,after in zip(a['rows'],b['rows'],strict=True):
                    assert before['date']==after['date']
                    dt=date.fromisoformat(after['date'])
                    if not chosen or (dt-chosen[-1]).days>=90:
                        chosen.append(dt)
                        status['apart']+=after['status']=='ok'
                    if 'both' in after:assert 4<=after['first']<=after['both']-4<=86
                    if ('both' in after)!=('both' in before):
                        status['plus' if 'both' in after else 'min']+=1
                    status[after['status']]+=1
            assert len(chosen)==15
            assert status['ok']==sum(a['ok'] for a in baseline)+status['plus']-status['min']
            nets=[b['rendement'] for b in rows]
            if annual:assert annual==nets
            annual=nets
            print(mode,cost,prefix or 'orig',[b['ok'] for b in rows],dict(status),'jaar',nets,
                  'risico',max(b['challenge']['maxFill'] for b in rows))
