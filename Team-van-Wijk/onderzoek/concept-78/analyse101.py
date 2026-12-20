import sys
from vergelijk99 import read, Counter

for profile in ('high','x3'):
    base=read('apart99',profile)['samen']
    for mode,rows in read(sys.argv[1] if len(sys.argv)>1 else 'proef101',profile).items():
        assert base.keys()==rows.keys()
        print(mode,'instappen, waarvan short',sum(r['trades'] for r in rows.values()),sum(r['short'] for r in rows.values()))
        print(Counter((base[d]['status'],r['status']) for d,r in rows.items()))
