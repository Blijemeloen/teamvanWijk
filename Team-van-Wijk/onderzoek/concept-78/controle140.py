"""Aantallen orderbesluiten, toegelaten voorstellen en uitgevoerde posities."""
from controle138 import verify
from pathlib import Path
import json
for cost in ('high','x3'):
    verify('bevestig140',cost)
    for prefix in ('','shift'):
        rows=[r['side'] for line in Path(prefix+'bevestig140-'+cost+'.jsonl').read_text().splitlines()
              for r in json.loads(line)['rows']]
        assert all(r['fills']<=r['proposals']<=r['edits'] for r in rows)
        print('voorstellen',prefix,cost,{k:sum(r[k] for r in rows) for k in ('edits','proposals','fills')})
