# Ronde 99: OANDA-parquet naar compacte npz per markt (UTC-seconden, o h l c v) en gedeelde instellingen. python3 -I breed/markt.py <ruw> <uit> [n van m]
import sys,glob,os,numpy as np
# naam: (OANDA-map, spread incl. commissie in koerspunten bij FTMO, groep)
# Spread: fxverify.com 14-11-2026 (valuta incl. commissie, AUS200), losse meting indexen (US500 .6, US100 1.6, US30 2.2, US2000 1.0, GER40 1.58); overige ruim geschat.
FX={'EURUSD':.00007,'GBPUSD':.0001,'USDJPY':.011,'USDCHF':.000122,'USDCAD':.000167,'AUDUSD':.000114,'NZDUSD':.000147,'EURGBP':.000121,'EURJPY':.0294,'GBPJPY':.03,
 'AUDJPY':.0276,'CADJPY':.0245,'CHFJPY':.0382,'NZDJPY':.0272,'EURCHF':.00018,'EURAUD':.000282,'EURCAD':.000298,'EURNZD':.00035,'GBPAUD':.00032,'GBPCAD':.00032,'GBPCHF':.00022,'GBPNZD':.00045,'AUDCAD':.000261,'AUDCHF':.000163,'AUDNZD':.000313,'CADCHF':.000177,'NZDCAD':.00027,'NZDCHF':.00018}
IX={'US500':('SPX500USD',.6),'US100':('NAS100USD',1.6),'US30':('US30USD',2.2),'US2000':('US2000USD',1.0),'GER40':('DE30EUR',1.58),'UK100':('UK100GBP',1.3),'FRA40':('FR40EUR',1.6),'EU50':('EU50EUR',1.7),'JP225':('JP225USD',10),'AUS200':('AU200AUD',1.61),'HK50':('HK33HKD',8)}
EN={'WTI':('WTICOUSD',.03),'BRENT':('BCOUSD',.03),'NATGAS':('NATGASUSD',.007)}
OB={'US02':('USB02YUSD',0),'US05':('USB05YUSD',0),'US10':('USB10YUSD',0),'US30Y':('USB30YUSD',0),'BUND':('DE10YBEUR',0),'GILT':('UK10YBGBP',0)}
BRON={**{k:(k,v) for k,v in FX.items()},**IX,**EN,**OB,'XAU':('XAUUSD',.5),'KOPER':('XCUUSD',.01)}
# beurstijden (plaatselijk): zone, opening, slot in minuten
NY,LO,BE,TO,SY,HK='America/New_York','Europe/London','Europe/Berlin','Asia/Tokyo','Australia/Sydney','Asia/Hong_Kong'
SES={**{k:(NY,570,960) for k in('US500','US100','US30','US2000')},'GER40':(BE,540,1050),'FRA40':(BE,540,1050),'EU50':(BE,540,1050),'UK100':(LO,480,990),'JP225':(TO,540,900),'AUS200':(SY,600,960),'HK50':(HK,570,960),'WTI':(NY,540,870),'BRENT':(NY,540,870),**{k:(LO,480,1020) for k in list(FX)[:10]}}
GR={'VS':['US500','US100','US30','US2000'],'Europa':['GER40','UK100','FRA40','EU50'],'Azie':['JP225','AUS200','HK50'],'Olie':['WTI','BRENT'],'Energie':['WTI','BRENT','NATGAS'],'Valuta10':list(FX)[:10],'Valuta28':list(FX)}
# nachtrente per nacht als deel van de koers (koop, verkoop): index 5,8%/2,2% per jaar, valuta 1% opslag per kant, olie/gas 7%
SW={**{k:(.00016,.00006) for k in IX},**{k:(.00003,.00003) for k in FX},**{k:(.0002,.0002) for k in EN}}
SLIP=.00004;K={'echt':1,'hoog':2,'x3':3}
def laad(U,n,q='5'):
    z=np.load(f'{U}/{q}_{n}.npz');return {k:z[k] for k in z.files}
def kosten(U,n):
    # heen en terug als deel van de prijs, tegen het laatste slot
    return BRON[n][1]/float(laad(U,n,'D')['c'][-1])+SLIP
if __name__=='__main__':
    import pandas as pd
    R,U=sys.argv[1:3];i,m=map(int,sys.argv[3:5]) if len(sys.argv)>4 else (0,1)
    for n,(o,_) in list(BRON.items())[i::m]:
        for q in ('D','5'):
            F=sorted(glob.glob(f'{R}/{q}/{o}/*.parquet'))
            if not F:continue
            d=pd.concat([pd.read_parquet(f) for f in F]).drop_duplicates('time').sort_values('time');a=d[['open','high','low','close']].to_numpy()
            goed=(a>0).all(1)&(a[:,1]>=a.max(1)-1e-12)&(a[:,2]<=a.min(1)+1e-12);d=d[goed];np.savez(f'{U}/{q}_{n}.npz',t=d.time.to_numpy(),o=d.open.to_numpy(),h=d.high.to_numpy(),l=d.low.to_numpy(),c=d.close.to_numpy(),v=d.volume.to_numpy().astype(float))
            r=np.abs(np.diff(np.log(d.close.to_numpy())));print(n,q,len(d),'fout',int((~goed).sum()),pd.to_datetime(d.time.iloc[0],unit='s').date(),pd.to_datetime(d.time.iloc[-1],unit='s').date(),'grootste sprong %.1f%%'%(100*r.max()),'laatste',d.close.iloc[-1],flush=True)
