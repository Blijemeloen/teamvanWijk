# Ronde 128: kruiscontrole van de risicoverdeling. Kiest per testjaar op de andere jaren (zonder het jaar ervoor en erna) en meet op het testjaar.
# python3 -I mini/kruis.py lijst > versies.txt ; node mini/veel.cjs <meting> <jaar> < versies.txt >> uit.txt (alle metingen en jaren) ; python3 -I mini/kruis.py uit.txt
import collections, json, re, sys
BS = (.5, .6, .7, .8, .9, 1.); VS = (0, 1, 2, 3); naam = lambda b, v: f'A-b{b:g}-v{v}'
if sys.argv[1:] == ['lijst']:
    print('basis'); [print(naam(b, v), json.dumps({"regel": {"b": b, "v": v, "doel": False}, "regelTot": 90})) for b in BS for v in VS]; sys.exit()
D = collections.defaultdict(dict)   # D[versie][jaar, meting] = (geslaagd, kwijt %)
for f in sys.argv[1:]:
    for l in open(f):
        m = re.match(r'(\S+) (oud|nieuw)-(\S+) (\d+) (\d+) \|.*?verlies ([\d.]+)%', l)
        if m: D['1.3P' if m[1] == 'basis' else m[1]][int(m[4]), m[3]] = (int(m[5]), float(m[6]))
JR=range(2018,2027);MET=lambda y:('ftmo','eigen') if y<2023 else ('ftmo','eigen','glij')
for n in ['1.3P']+[naam(b,v) for b in BS for v in VS]:
    mis=[(y,m) for y in JR for m in MET(y) if (y,m) not in D[n]]
    if mis:print('ontbreekt',n,mis)
gem=lambda n,jr,k:sum(sum(D[n][y,m][k] for m in MET(y))/len(MET(y)) for y in jr)/len(jr)
ok=lambda n,jr:gem(n,jr,0)/1.83
def kies(jr):
    best=None
    for i,b in enumerate(BS):
        for j,v in enumerate(VS):
            n=naam(b,v)
            if gem(n,jr,1)>gem('1.3P',jr,1)+2:continue
            q=[n]+[naam(BS[k],v) for k in (i-1,i+1) if 0<=k<len(BS)]+[naam(b,VS[k]) for k in (j-1,j+1) if 0<=k<len(VS)]
            s=sum(ok(x,jr) for x in q)/len(q)
            if best is None or s>best[0]:best=(s,n)
    return best
print('testjaar | keuze (score op andere jaren; 1.3 Plus daar) | uitkomst FTMO/eigen/glij tegen 1.3 Plus | kwijt')
tot=collections.Counter()
for y in JR:
    jr=[x for x in JR if abs(x-y)>1];s,n=kies(jr);u=[D[n][y,m] for m in MET(y)];b=[D['1.3P'][y,m] for m in MET(y)]
    e='oud' if y<2023 else 'nieuw';tot[e]+=sum(x[0] for x in u);tot[e+'B']+=sum(x[0] for x in b);tot[e+'K']+=sum(x[1] for x in u);tot[e+'KB']+=sum(x[1] for x in b);tot[e+'N']+=len(u)
    print(y,n,f'({s:.1f}%; {ok("1.3P",jr):.1f}%)','/'.join(str(x[0]) for x in u),'tegen','/'.join(str(x[0]) for x in b),'kwijt','/'.join(str(x[1]) for x in u))
for e in ('oud','nieuw'):print(e,'som',tot[e],'tegen',tot[e+'B'],'kwijt',round(tot[e+'K']/tot[e+'N'],1),'tegen',round(tot[e+'KB']/tot[e+'N'],1))
s,n=kies(list(JR));print('vaste regel op alle negen jaren:',n,f'{s:.1f}%')
print('\nkaart 2023-2026: som van 2.196 / kwijt % / laagste FTMO-jaar / grootste daling per jaar en meting')
nw=[(y,m) for y in range(2023,2027) for m in MET(y)]
for b in BS:
    r=[]
    for v in VS:
        n=naam(b,v);r.append(f"{sum(D[n][k][0] for k in nw):5}/{sum(D[n][k][1] for k in nw)/12:3.1f}/{min(D[n][y,'ftmo'][0] for y in range(2023,2027)):3}/{min(D[n][k][0]-D['1.3P'][k][0] for k in nw):4}")
    print(f'{b:3}','  '.join(r))
print('FTMO per jaar');[print(f'{b:3}','  '.join('/'.join(str(D[naam(b,v)][y,'ftmo'][0]) for y in range(2023,2027))+f"={sum(D[naam(b,v)][y,'ftmo'][0] for y in range(2023,2027))}" for v in VS)) for b in BS]
