#!/bin/bash
# Ronde 96: haalt de openbare bronnen op (circa 100 MB). Gebruik: bash info/haal.sh <map>; daarna python3 -I info/bouw.py <map> <map>/dag.csv en python3 info/toets.py <map>/dag.csv
set -e; mkdir -p "$1"/{met,kl,kf,fund,info}; cd "$1"; B=https://data.binance.vision/data
python3 -I - "$B" <<'PY'
import sys,datetime as D
b=sys.argv[1];d=D.date(2022,11,1);L=[]
while d<=D.date(2026,11,30):L.append(f'{b}/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{d}.zip');d+=D.timedelta(1)
M=[f'{y}-{m:02d}' for y in range(2022,2027) for m in range(1,13) if (2022,11)<=(y,m)<=(2026,11)]
W=lambda n,x:open(n,'w').write('\n'.join(x)+'\n')
W('met.txt',L);W('kl.txt',[f'{b}/spot/monthly/klines/{s}/1h/{s}-1h-{k}.zip' for k in M for s in('BTCUSDT','PAXGUSDT')])
W('kf.txt',[f'{b}/futures/um/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-{k}.zip' for k in M]);W('fund.txt',[f'{b}/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-{k}.zip' for k in M])
PY
for n in kl kf fund met; do (cd $n && xargs -P8 -n1 curl -sSf -m 60 -O < ../$n.txt); done
curl -sSfL -o info/gpr.dta https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.dta
curl -sSfL -o info/gld.xlsx "https://api.spdrgoldshares.com/api/v1/historical-archive?product=gld&exchange=NYSE&lang=en"
for i in DGS2 T10Y2Y USEPUINDXD; do curl -sSf -o fred-$i.csv "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$i&cosd=2022-01-01"; done
