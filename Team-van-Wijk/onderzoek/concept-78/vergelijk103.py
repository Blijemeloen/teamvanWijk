from vergelijk99 import read, Counter
from statistics import median

for cost in ('high','x3'):
    base=read('apart99',cost)['samen']
    modes=read('stil103',cost)
    active,quiet=modes['rand'],modes['stil']
    assert base.keys()==active.keys()==quiet.keys()
    print('Geslaagd referentie, pauze, handel',
          Counter(''.join(str(int(m[d]['status']=='ok')) for m in (base,quiet,active)) for d in base))
    print('Extra successen tegenover referentie')
    for d,r in active.items():
        if base[d]['status']!='ok' and r['status']=='ok':
            print(d,quiet[d]['status'],r['pnl'],r['trades'],base[d].get('first'),r['first'])
    for year in range(2023,2027):
        sample=[r for d,r in active.items() if d.startswith(str(year))]
        n=sum(r['trades'] for r in sample)
        net=sum(r['pnl'] for r in sample)
        print(year,n,'gemiddeld per instap',round(net/n,5),'mediaan per start',median(r['pnl'] for r in sample))
