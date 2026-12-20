"""Concept 105. Overlap van volledige 90-dagenvensters, zonder onafhankelijkheid te veronderstellen."""
from datetime import date,timedelta
from vergelijk99 import read, Counter

def compare(base,quiet):
    assert base.keys()==quiet.keys()
    change=Counter((base[d]['status'],quiet[d]['status']) for d in base)
    print(change)
    changes=[]
    for d in sorted(base):
        won=quiet[d]['status']=='ok'
        if won!=(base[d]['status']=='ok'):
            changes.append((date.fromisoformat(d),1 if won else -1))
    return changes

def groups(changes):
    result=[]
    for d,sign in sorted(changes):
        if not result or d>=result[-1][1]:
            result.append([d,d,0,0])
        result[-1][1]=d+timedelta(days=90)
        result[-1][2 if sign>0 else 3]+=1
    return [(str(a),str(b),plus,minus) for a,b,plus,minus in result]

for profile in ('high','x3'):
    base=read('apart99',profile)['samen']
    quiet=read('stil103',profile)['stil']
    old=compare(base,quiet)
    print('Oud',groups(old))
    shifted=read('schuif105',profile)
    assert not base.keys() & shifted['basis'].keys()
    new=compare(shifted['basis'],shifted['stil'])
    print('Verschoven',groups(new))
    print('Samen',groups(old+new))
