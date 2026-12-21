"""Reguliere en verschoven starts. Meet ook de uitvoering van de eerdere koopstop."""
from controle127 import read
from controle128 import compare
from collections import Counter
import sys
def verify(name,shifted,profile):
    base=read('basis129' if shifted else 'begin127',profile)
    tests=compare(name,profile,base,shifted)
    changes={}
    for rule,rows in tests.items():
        fills=[r['adjusted'] for r in rows.values() if 'adjusted' in r]
        if rule=='catchup':print(rule,'uitgevoerd',len(fills),'uniek',len(set(fills)))
        changes[rule]={(r['start'],r['status']=='ok') for d,r in rows.items() if r['status']!=base[d]['status']}
        for d,r in rows.items():
            if rule=='catchup' and 'adjusted' not in r:
                assert r.get('both')==base[d].get('both') and r.get('status')==base[d]['status']
    return changes
if __name__=='__main__':
    first,second=sys.argv[1:] or ('herstel131','schuif131')
    for profile in ('high','x3'):
        a,b=verify(first,False,profile),verify(second,True,profile)
        assert a.keys()==b.keys()
        for rule in a:
            print('Gedeelde wijzigingen',profile,rule,Counter(w for t,w in a[rule]&b[rule]))
