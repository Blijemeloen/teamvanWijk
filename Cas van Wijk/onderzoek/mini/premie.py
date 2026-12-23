# Ronde 112 D: dollarpremie van BTC. python3 -I mini/premie.py <map kraken> <BTC_M15.csv in servertijd> <uit.json>
# premie = ln(Kraken BTC in dollar) - ln(Binance BTC in USDT) - ln(Kraken USDT in dollar), elk uur. Signaal over N uur = gemiddelde van N uur min gemiddelde van 30 dagen, alleen afgesloten uren.
import sys,glob,gzip,json,io,numpy as np,pandas as pd
K,B,U=sys.argv[1:4]
def kraken(paar,q='1h'):
    uit=[]
    for f in sorted(glob.glob(K+'/*.catalog.json')):
        c=json.load(open(f));c=c.get('entries',c).get(f'{q}/{paar}')
        if not c:continue
        with open(f.replace('.catalog.json','.bin'),'rb') as b:b.seek(c['offset']);d=gzip.decompress(b.read(c['length'])).decode()
        t=pd.read_csv(io.StringIO(d),header=None);t=t[pd.to_numeric(t[0],errors='coerce').notna()].astype(float);uit.append(t)
    d=pd.concat(uit).drop_duplicates(0).sort_values(0);return pd.Series(d[1].to_numpy(),pd.to_datetime(d[0].to_numpy(),unit='s'))
if __name__=='__main__':
    x,u=kraken('XBTUSD'),kraken('USDTUSD');b=pd.read_csv(B,header=None,usecols=[0,4]);t=(pd.to_datetime(b[0],unit='ms')-pd.Timedelta(hours=7)).dt.tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').dt.tz_convert('UTC').dt.tz_localize(None)
    b=pd.Series(b[4].to_numpy(),t)[t.notna().to_numpy()];b=b.groupby(b.index.floor('h')).last();i=pd.date_range('2017-10-01','2026-03-31 23:00',freq='h');x,u,b=(s[~s.index.duplicated()].reindex(i) for s in (x,u,b));print('uren met koers: kraken %.3f usdt %.3f binance %.3f'%(x.notna().mean(),u.notna().mean(),b.notna().mean()))
    p=(np.log(x)-np.log(b)-np.log(u.ffill(limit=24)))*1e4;p=p.where(p.abs()<500)
    print('premie in bp per jaar (midden, 10%, 90%):',{y:[round(v,1) for v in g.quantile([.5,.1,.9])] for y,g in p.groupby(p.index.year)})
    S={n:(p.rolling(n,min_periods=int(n*.7)).mean()-p.rolling(720,min_periods=500).mean()) for n in (24,72,168)}
    # sleutel = begin van het uur waarin beslist wordt in servertijd (het uur van de koers is dan afgesloten), zoals B[i].t in de motor
    s=(i.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7));ms=(s.as_unit('ms').asi8);json.dump({'n':[24,72,168],'t':{str(int(a)):[None if not np.isfinite(S[n].iloc[j]) else round(float(S[n].iloc[j]),2) for n in S] for j,a in enumerate(ms)}},open(U,'w'))
    # eigen signaal: elke dag om 00:00 UTC, gekocht als het signaal boven nul staat; 1% dagrisico, kosten FTMO (7 bp heen en terug, 8,3 bp per nacht)
    c=b.ffill();d=c[c.index.hour==23];r=np.log(d).diff().shift(-1);v=np.log(d).diff().rolling(30).std();k={'echt':(7e-4,.0),'hoog':(7e-4,1.2e-4),'x3':(17.5e-4,2e-4)}
    for n in S:
        g=S[n].reindex(d.index)
        for naam,w in (('kopen boven nul',(g>0)*1.),('kopen onder nul',(g<0)*1.),('verschil',np.sign(g))):
            w=(w*.01/v).where(v>0).fillna(0);uit=[]
            for q,(a,sl) in k.items():
                z=(w*r-(w.diff().abs().fillna(0))*(a/2+sl)-w.clip(lower=0)*8.3e-4).dropna();T=lambda a,b:z[a:b].mean()/z[a:b].std()*365**.5;uit.append((q,T('2018','2022')*5**.5,T('2018','2020'),T('2021','2022')))
            print(f'{n:4d} uur {naam:16s}',' | '.join('%s t %.1f (18-20 %.2f, 21-22 %.2f)'%q for q in uit))
