from vergelijk99 import read, Counter
for cost in ('high','x3'):
    base=read('stil103',cost)['stil']
    for mode,rows in read('verschil108',cost).items():
        assert base.keys()==rows.keys()
        print(mode,Counter((base[d]['status'],r['status']) for d,r in rows.items()))
        for y in range(2023,2027):
            group=[r for d,r in rows.items() if d.startswith(str(y))]
            n=sum(r['special'] for r in group)
            print(y,n,round(sum(r['netD'] for r in group)/n,4) if n else None)
