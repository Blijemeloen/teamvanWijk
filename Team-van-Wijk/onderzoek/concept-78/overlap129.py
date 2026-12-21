"""Controleer op hergebruik van dezelfde startdag van de tweede fase."""
from controle127 import read
from controle128 import compare
from datetime import date,timedelta

def examine(base,variants):
    chosen=[]
    for d in sorted(base):
        if not chosen or (date.fromisoformat(d)-date.fromisoformat(chosen[-1])).days>=90:
            chosen.append(d)
    print('Deelrooster',len(chosen),{n:sum(rows[d]['status']=='ok' for d in chosen)
          for n,rows in dict(base=base,**variants).items()})
    return {n:{(r['start'],r['status']=='ok') for d,r in rows.items() if r['status']!=base[d]['status']}
            for n,rows in variants.items()}

for profile in ('high','x3'):
    a,b=[read(n,profile) for n in ('begin127','basis129')]
    assert not a.keys()&b.keys()
    for i,(before,after) in enumerate(zip(sorted(a),sorted(b))):
        assert (date.fromisoformat(after)-date.fromisoformat(before)).days==(-1 if i%61==60 else 2)
    first,second=[examine(base,compare(name,profile,base,shift)) for base,name,shift in (
        (a,'start128',False),(b,'schuif129',True))]
    assert set(first)==set(second)=={'morning','trend'}
    for n in first:
        print(profile,n,'gedeelde veranderingen',sorted(first[n]&second[n]))
