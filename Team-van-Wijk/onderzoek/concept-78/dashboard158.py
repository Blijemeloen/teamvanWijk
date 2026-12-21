"""Bouw een offline onderzoeksweergave zonder ruwe prijzen."""
import json,sys
from pathlib import Path
from controle147 import load
days=json.loads(Path(sys.argv[1]).read_text())
scores={}
extra={}
for rule in ['basis','sweep','vote','confirm','centered','edge','aligned']:
    scores[rule]=[]
    extra[rule]=[]
    for profile in ['high','x3']:
        for grid in ['','shift']:
            rows=[r for r in load(grid+('keten135' if rule=='basis' else 'netto159' if rule in ('centered','edge','aligned') else 'inzicht156'),profile) if r.get('kind','basis')==rule]
            assert len(rows)==4
            ref={a['date']:a['status']=='ok' for b in load(grid+'keten135',profile) for a in b['rows']}
            attempts=[a for b in rows for a in b['rows']]
            assert len(ref)==len(attempts)==244
            won=sum(not ref[a['date']] and a['status']=='ok' for a in attempts)
            lost=sum(ref[a['date']] and a['status']!='ok' for a in attempts)
            late=[sum(a['status']==k for a in attempts) for k in ('fase1-tijd','fase2-tijd')]
            assert sum(ref.values())+won-lost==sum(b['ok'] for b in rows)
            extra[rule].append([won,lost,*late])
            scores[rule].append([r['ok'] for r in rows])
page=Path('weergave158.html').read_text()
payload=json.dumps([days,scores,extra,json.loads(Path('toets159.json').read_text())['all']],separators=(',',':'))
assert '<' not in payload
Path('Marktinzicht.html').write_text(page.replace('/*GEGEVENS*/[]',payload))
