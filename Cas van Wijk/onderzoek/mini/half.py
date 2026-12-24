# Ronde 129: 1.3 Plus voor een half jaar (180 dagen). Lijst met versies en kruiscontrole: per testjaar kiezen op de andere jaren, zonder het jaar ervoor en erna.
# python3 -I mini/half.py lijst [begin van de naam] > versies.txt ; node mini/veel.cjs <meting> <jaar> < versies.txt >> uit.txt (alle metingen en jaren) ; python3 -I mini/half.py uit.txt [starts per jaar, standaard 61]
import collections, json, re, sys
V, N = {'basis': {}}, collections.defaultdict(set)   # versie -> wat er anders is dan 1.3 Plus, versie -> buren
def rij(*n): [(N[a].add(b), N[b].add(a)) for a, b in zip(n, n[1:])]
W = lambda a, b: {"wachtVorm": [a, b], "regelTot": 180}
# W: buiten vorm wachten zolang er meer dan zoveel dagen over zijn (fase 1, fase 2); 0 = altijd wachten
for n, a, b in (('W-altijd', 0, 0), ('W-30', 30, 15), ('W-45', 45, 20), ('W-60', 60, 30), ('W-90', 90, 45), ('W-120', 120, 60)): V[n] = W(a, b)
rij('W-altijd', 'W-30', 'W-45', 'W-60', 'W-90', 'W-120', 'basis')
# M: vast risico b tot 94 + v in plaats van rem en filter, buiten vorm wachten (60/30)
BS, VS = (.5, .6, .7, .8, .9, 1.), (0, 1, 2, 3)
for b in BS:
    for v in VS: V[f'M-b{b:g}-v{v}'] = {"regel": {"b": b, "v": v, "doel": False}, "regelTot": 180}
[rij(*(f'M-b{b:g}-v{v}' for b in BS)) for v in VS]; [rij(*(f'M-b{b:g}-v{v}' for v in VS)) for b in BS]
# R: mildere rem in beide fases, zonder en met wachten
for n, s in (('R-1', [1, .7, .4, .1]), ('R-2', [1, 1, .5, .1])): V[n] = {"b1": s, "b2": s}; V[n + 'w'] = {**V[n], **W(60, 30)}; rij(n, n + 'w')
rij('basis', 'R-1', 'R-2'); rij('W-60', 'R-1w', 'R-2w')
# F: andere lengte van de vormlijn (nu 60 dagen), met wachten
for n in (30, 40, 90, 120): V[f'F-{n}'] = {"ef": n, **W(60, 30)}
rij('F-30', 'F-40', 'W-60', 'F-90', 'F-120')
# T: andere trades, elk zonder en met wachten. Rustig = stop meteen op de uitstapgrens.
btc = lambda w: [{"N": 144, "X": 36, "U": 3, "w": w}]; goud = [{"N": 48, "X": 24, "U": 4, "w": .72}]
T = {'T-btc5': {"ruim": {"B": btc(.5)}}, 'T-btc7': {"ruim": {"B": btc(.72)}}, 'T-goud': {"ruim": {"T": goud}}, 'T-beide': {"ruim": {"T": goud, "B": btc(.72)}},
     'T-zonderA': {"aw": 0}, 'T-zonderAbtc7': {"aw": 0, "ruim": {"B": btc(.72)}},
     'T-naast': {"naast": {"T": [{"N": 240, "X": 96, "U": 2, "w": .4}], "B": [{"N": 240, "X": 48, "U": 2, "w": .4}]}}}
for n, x in T.items(): V[n] = x; V[n + '-w'] = {**x, **W(60, 30)}; rij(n, n + '-w')
for e, z in (('', 'basis'), ('-w', 'W-60')): rij(z, 'T-btc5' + e, 'T-btc7' + e, 'T-beide' + e, 'T-goud' + e, z); rij(z, 'T-zonderA' + e, 'T-zonderAbtc7' + e, 'T-btc7' + e); rij(z, 'T-naast' + e)
# B (vervolg): minder Azië (gewicht a, nu 0,8) bij drie soorten trades en drie manieren van risico verdelen. Bij a = 0,8 zijn het versies van hierboven.
RI = {'plus': ({}, {'nu': 'basis', 'goud': 'T-goud', 'beide': 'T-beide'}), 'wacht': (W(45, 20), {'nu': 'W-45'}), 'vast': (V['M-b0.6-v0'], {'nu': 'M-b0.6-v0'})}
TR = {'nu': {}, 'goud': T['T-goud'], 'beide': T['T-beide']}; AZ = (0, .2, .4, .6)
for r, (x, h) in RI.items():
    nm = {(t, a): f'B-{t}-a{a:g}-{r}' for t in TR for a in AZ}
    for (t, a), n in nm.items(): V[n] = {**TR[t], "aw": a, **x}
    for t in TR: rij(*(nm[t, a] for a in AZ), *([h[t]] if t in h else []))
    for a in AZ: rij(*(nm[t, a] for t in TR))
if sys.argv[1:2] in (['twee'], ['vorm'], ['geenvorm']): import tweede; V, N = {'twee': tweede.versies, 'vorm': tweede.vormen, 'geenvorm': lambda: tweede.vormen(True)}[sys.argv.pop(1)]()   # Ronde 130: tweede challenge, uitvoer van mini/tweede.py half of vorm (geenvorm = dezelfde uitvoer, alleen versies zonder de vormregel). Starten met -B in plaats van -I
if sys.argv[1:2] == ['lijst']: [print(n, json.dumps({"D": 180, "starts": 61, **x})) for n, x in V.items() if n.startswith(tuple(sys.argv[2:]) or '')]; sys.exit()

Q = int(sys.argv.pop()) if sys.argv[-1].isdigit() else 61; D = collections.defaultdict(dict)   # D[versie][jaar, meting] = (geslaagd, kwijt %)
for f in sys.argv[1:]:
    for l in open(f):
        m = re.match(r'(\S+) (oud|nieuw)-(\S+) (\d+) (\d+) \|.*?verlies ([\d.]+)%', l)
        if m: D[m[1]][int(m[4]), m[3]] = (int(m[5]), float(m[6]))
JR = range(2018, 2027); MET = lambda y: ('ftmo', 'eigen') if y < 2023 else ('ftmo', 'eigen', 'glij'); NW = [(y, m) for y in JR if y > 2022 for m in MET(y)]; OU = [(y, m) for y in JR if y < 2023 for m in MET(y)]
for n in V:
    mis = [k for k in OU + NW if k not in D[n]]
    if mis: print('ontbreekt', n, len(mis), mis[:3])
gem = lambda n, jr, k: sum(sum(D[n][y, m][k] for m in MET(y)) / len(MET(y)) for y in jr) / len(jr)
ok = lambda n, jr: gem(n, jr, 0) / Q * 100; score = lambda n, jr: sum(ok(x, jr) for x in [n, *N[n]]) / (1 + len(N[n]))
# Keuze: hoogste gemiddelde met de buren, hoogstens 2 punten meer kwijt dan 1.3 Plus, en minstens 2 punten beter dan 1.3 Plus; anders blijft het 1.3 Plus.
def kies(jr):
    q = [(score(n, jr), n) for n in V if n != 'basis' and gem(n, jr, 1) <= gem('basis', jr, 1) + 2]; s, n = max(q)
    return (s, n) if s >= ok('basis', jr) + 2 else (ok('basis', jr), 'basis')
som = lambda n, K: sum(D[n][k][0] for k in K); kw = lambda n, K: sum(D[n][k][1] for k in K) / len(K); tot = collections.Counter(); lager = []
print('testjaar | keuze (score op de andere jaren; 1.3 Plus daar) | uitkomst tegen 1.3 Plus (FTMO/eigen/glij) | kwijt %')
for y in JR:
    jr = [x for x in JR if abs(x - y) > 1]; s, n = kies(jr); K = [(y, m) for m in MET(y)]; e = 'oud' if y < 2023 else 'nieuw'
    tot[e] += som(n, K); tot[e + 'B'] += som('basis', K); tot[e + 'K'] += kw(n, K) * len(K); tot[e + 'KB'] += kw('basis', K) * len(K); lager += [(D[n][k][0] - D['basis'][k][0], k) for k in K if y > 2022]
    print(y, n, f'({s:.1f}%; {ok("basis", jr):.1f}%)', '/'.join(str(D[n][k][0]) for k in K), 'tegen', '/'.join(str(D['basis'][k][0]) for k in K), 'kwijt', '/'.join(str(D[n][k][1]) for k in K))
for e, K in (('oud', OU), ('nieuw', NW)): print(e, 'som', tot[e], 'tegen', tot[e + 'B'], 'van', Q * len(K), f"kwijt {tot[e + 'K'] / len(K):.1f}% tegen {tot[e + 'KB'] / len(K):.1f}%")
print('grootste daling in 2023-2026:', min(lager)); print('vaste regel op alle negen jaren:', kies(list(JR)))
print('\nversie | alle negen jaren: zelf, met buren | som 2018-2022, kwijt | som 2023-2026, kwijt | FTMO 2023-2026 | grootste daling 2023-2026')
for s, n in sorted(((score(n, JR), n) for n in V), reverse=True): print(f"{n:16} {ok(n, JR):5.1f} {s:5.1f} | {som(n, OU):4} {kw(n, OU):4.1f} | {som(n, NW):4} {kw(n, NW):4.1f} | {'/'.join(str(D[n][y, 'ftmo'][0]) for y in range(2023, 2027))} | {min(D[n][k][0] - D['basis'][k][0] for k in NW)}")
