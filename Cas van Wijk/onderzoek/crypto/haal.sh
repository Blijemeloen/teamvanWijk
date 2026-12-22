#!/bin/bash
# Ronde 95: haalt openbare Binance-koersen (15m, nov 2022 - nov 2026) en zet ze om naar servertijd. Gebruik: bash crypto/haal.sh <map>
set -e; D=$1; mkdir -p "$D/zip" "$D/m15"; cd "$D"
for c in XRP LTC ADA DOGE DOT SOL AVAX LINK BNB BCH; do for y in 2022 2023 2024 2025 2026; do for m in 01 02 03 04 05 06 07 08 09 10 11 12; do k=$y$m
 [ $k -lt 202211 ] || [ $k -gt 202611 ] || [ -s "zip/${c}USDT-15m-$y-$m.zip" ] || echo "https://data.binance.vision/data/spot/monthly/klines/${c}USDT/15m/${c}USDT-15m-$y-$m.zip"; done; done; done > urls.txt
[ ! -s urls.txt ] || (cd zip && xargs -P8 -n1 curl -sSf -m 60 -O < ../urls.txt)
python3 -I - "$D" <<'PY'
import sys,zipfile,glob,os,datetime as T
D=sys.argv[1]
def dst(y):
    f=lambda m:(lambda d:d-T.timedelta(days=(d.weekday()+1)%7))(T.datetime(y,m,31,tzinfo=T.timezone.utc))
    return f(3).timestamp()*1000,f(10).timestamp()*1000
E={y:dst(y) for y in range(2022,2028)}
for c in 'XRP LTC ADA DOGE DOT SOL AVAX LINK BNB BCH'.split():
    out={}
    for z in sorted(glob.glob(f'{D}/zip/{c}USDT-15m-*.zip')):
        with zipfile.ZipFile(z) as f:
            for l in f.read(f.namelist()[0]).decode().split('\n'):
                x=l.split(',')
                if len(x)<6 or not x[0].isdigit(): continue
                t=int(x[0]); t=t//1000 if t>10**14 else t; a,b=E[T.datetime.fromtimestamp(t/1000,T.timezone.utc).year]
                out.setdefault(t+(3 if a<=t<b else 2)*3600000,','.join(x[1:5]))
    with open(f'{D}/m15/{c}.csv','w') as f: f.write('\n'.join(f'{t},{out[t]}' for t in sorted(out)))
    print(c,len(out))
PY
