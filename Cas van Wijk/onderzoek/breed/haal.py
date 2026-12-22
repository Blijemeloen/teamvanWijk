# Ronde 99: OANDA-koersen (Hugging Face, gebruiker bunqi) ophalen. python3 -I breed/haal.py <map> <D|5>. Dag voor alle markten, 5 minuten voor MARKT5.
# Derde argument (naar keuze): alleen deze markten, met komma's, bv. CORNUSD_Corn,WHEATUSD_Wheat.
# Houdt zich aan de limiet van de site: bij 429 wachten zoals gevraagd. Bestaande bestanden worden overgeslagen.
import sys,os,json,time,urllib.request,urllib.error,concurrent.futures as C,threading
U,Q=sys.argv[1:3];BASE='https://huggingface.co/'
FX='AUDUSD EURUSD GBPUSD NZDUSD USDCAD USDCHF USDJPY EURGBP EURJPY GBPJPY AUDJPY CADJPY CHFJPY NZDJPY EURCHF EURAUD EURCAD EURNZD GBPAUD GBPCAD GBPCHF GBPNZD AUDCAD AUDCHF AUDNZD CADCHF NZDCAD NZDCHF'.split()
IX='SPX500USD_US-SPX-500 NAS100USD_US-Nas-100 US30USD_US-Wall-St-30 US2000USD_US-Russ-2000 DE30EUR_Germany-30 UK100GBP_UK-100 FR40EUR_France-40 EU50EUR_Europe-50 JP225USD_Japan-225 AU200AUD_Australia-200 HK33HKD_Hong-Kong-33'.split()
EN='WTICOUSD_West-Texas-Oil BCOUSD_Brent-Crude-Oil NATGASUSD_Natural-Gas'.split()
OB='USB02YUSD_US-2Y-T-Note USB05YUSD_US-5Y-T-Note USB10YUSD_US-10Y-T-Note USB30YUSD_US-T-Bond DE10YBEUR_Bund UK10YBGBP_UK-10Y-Gilt'.split()
ALLE=[f'{x}_{x}' for x in FX]+IX+['ESPIXEUR_Spain-35']+EN+OB+['XAUUSD_Gold','XAGUSD_Silver','XCUUSD_Copper'];MARKT5=[f'{x}_{x}' for x in FX[:10]]+IX+EN
stop=threading.Event();wacht=[0.0]
def haal(u,naar=None):
    for k in range(8):
        d=wacht[0]-time.time()
        if d>0:time.sleep(d)
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE+u,headers={'User-Agent':'python'}),timeout=60) as r:b=r.read()
            if naar is None:return b
            with open(naar+'.deel','wb') as f:f.write(b)
            os.replace(naar+'.deel',naar);return len(b)
        except urllib.error.HTTPError as e:
            if e.code==404:return None
            if e.code==429:wacht[0]=max(wacht[0],time.time()+float(e.headers.get('Retry-After') or 60));continue
            time.sleep(2**k)
        except Exception:time.sleep(2**k)
    raise RuntimeError('mislukt '+u)
taken=[]
for m in (sys.argv[3].split(',') if len(sys.argv)>3 else ALLE if Q=='D' else MARKT5):
    os.makedirs(f'{U}/{Q}/{m.split("_")[0]}',exist_ok=True)
    for x in json.loads(haal(f'api/datasets/bunqi/OANDA_{m}/tree/main/{Q}?limit=1000')):
        p=x['path']
        if p.endswith('.parquet'):
            n=f'{U}/{Q}/{m.split("_")[0]}/'+p.split(f'_{Q}_')[-1]
            if not os.path.exists(n):taken.append((f'datasets/bunqi/OANDA_{m}/resolve/main/{p}',n))
print('te halen',len(taken),flush=True);t0=time.time();n=0
with C.ThreadPoolExecutor(10) as E:
    for r in E.map(lambda a:haal(*a),taken):
        n+=1
        if n%500==0:print(n,round(time.time()-t0),'s',flush=True)
print('klaar',n,round(time.time()-t0),'s')
