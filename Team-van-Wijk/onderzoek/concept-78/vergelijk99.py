"""Vergelijk vaste toelatingsregels op dezelfde starts, geen selectie per datum."""
import json
from pathlib import Path
from collections import Counter

def read(name,profile):
    data=[json.loads(line) for line in Path(name+'-'+profile+'.jsonl').read_text().splitlines()]
    result={}
    for mode in dict.fromkeys(x['mode'] for x in data):
        years=[x for x in data if x['mode']==mode]
        assert [x['y'] for x in years]==list(range(2023,2027))
        rows={r['date']:r for x in years for r in x['rows']}
        assert len(rows)==244
        result[mode]=rows
        print(profile,mode,[x['ok'] for x in years],Counter(r['status'] for r in rows.values()),
              [x['rendement'] for x in years],max(x['challenge']['maxFill'] for x in years))
    return result

if __name__=='__main__':
    for profile in ('high','x3'):
        modes=read('apart99',profile)
        assert all(m.keys()==modes['samen'].keys() for m in modes.values())
        print('Geslaagd in samen, goud en btc (1=ja)',
              Counter(''.join(str(int(m[d]['status']=='ok')) for m in modes.values()) for d in modes['samen']))
