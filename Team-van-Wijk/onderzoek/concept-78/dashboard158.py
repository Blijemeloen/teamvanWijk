"""Bouw een offline onderzoeksweergave zonder ruwe prijzen."""
import json,sys
from pathlib import Path
from controle147 import load
days=json.loads(Path(sys.argv[1]).read_text())
scores={}
for rule in ['basis','sweep','vote','confirm']:
    scores[rule]=[]
    for profile in ['high','x3']:
        for grid in ['','shift']:
            rows=[r for r in load(grid+('keten135' if rule=='basis' else 'inzicht156'),profile) if r.get('kind','basis')==rule]
            assert len(rows)==4
            scores[rule].append([r['ok'] for r in rows])
page=Path('weergave158.html').read_text()
payload=json.dumps([days,scores],separators=(',',':'))
assert '<' not in payload
Path('Marktinzicht.html').write_text(page.replace('/*GEGEVENS*/[]',payload))
