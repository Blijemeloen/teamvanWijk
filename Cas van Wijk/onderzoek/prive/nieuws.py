# Ronde 151: nieuws en stemming als getal per dag. nieuws.py haal <map> zet de bronnen in <map>; de functies geven per UTC-dag (dagnummer) een waarde die op die dag al bekend was
import sys,re,os,csv,json,io,zipfile,datetime as dt,urllib.request,concurrent.futures as cf,numpy as np
BRON={'koppen.parquet':'https://huggingface.co/datasets/HiyawErtiro/bitcoin-news-sentiments-latest/resolve/main/actual_news_headlines/train-00000-of-00001.parquet','sf_nieuws.xlsx':'https://www.frbsf.org/wp-content/uploads/news_sentiment_data.xlsx','epu.csv':'https://www.policyuncertainty.com/media/All_Daily_Policy_Data.csv','fng.json':'https://api.alternative.me/fng/?limit=0&format=json','vix.csv':'https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv','vix3m.csv':'https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv'}
# Vaste woordenlijsten, opgeschreven voordat er een uitkomst was
GOED=set('surge surges surged surging soar soars soared soaring rally rallies rallied jump jumps jumped rise rises rising rose gain gains gained climb climbs climbed high highs record bullish bull bulls boost boosts boosted approve approves approved approval adopt adopts adopted adoption launch launches launched partnership partners support supports supported breakout recover recovers recovered recovery rebound rebounds rebounded inflow inflows buy buys buying bought accumulate accumulates accumulated accumulation strong stronger upgrade upgrades upgraded grow grows growing growth win wins won success successful optimism optimistic milestone embrace embraces embraced invest invests invested investment investing best better profit profits positive mainstream accept accepts accepted acceptance legalize legalizes legalized green doubles doubled outperform outperforms confident confidence expand expands expanded'.split())
SLECHT=set('crash crashes crashed crashing plunge plunges plunged plunging slump slumps slumped drop drops dropped dropping fall falls fallen falling fell decline declines declined declining dip dips dipped tumble tumbles tumbled sink sinks sank slide slides slid selloff sell-off sell sells selling sold bear bears bearish fear fears panic ban bans banned banning hack hacks hacked hacker hackers stolen steal steals theft scam scams scammer scammers fraud lawsuit lawsuits sue sues sued charged charges arrest arrests arrested bankrupt bankruptcy liquidation liquidations liquidated collapse collapses collapsed warn warns warned warning warnings risk risks risky loss losses lose loses losing lost crackdown reject rejects rejected rejection delay delays delayed outflow outflows weak weaker weakness low lower lows worst concern concerns trouble troubles troubled crisis bubble dead death die dies exploit exploits exploited probe probes investigate investigates investigation investigating illegal shut shuts shutdown halt halts halted suspend suspends suspended recession down downturn correction pressure struggles struggling slip slips slipped worry worries worried threat threats threaten threatens attack attacks criminal criminals laundering seize seizes seized jail prison guilty ponzi negative red uncertain uncertainty'.split())
STRENG=set('increase increases increased increasing strong stronger strengthen strengthened strengthening elevated high higher rise rises risen rising rose solid robust rapid rapidly expand expanded expanding expansion pickup picked accelerated accelerate firmed upward improved improving improvement tight tightening'.split())
SOEPEL=set('decline declines declined declining decrease decreased weak weaken weakened weakening weaker weakness low lower slow slowed slower slowing soft softened softening subdued moderate moderated moderating moderation ease eased easing diminished reduced reduce contract contracted contraction contracting downward disruption disruptions restrained restraining'.split())
OVER=set('inflation price prices growth activity employment unemployment job jobs labor wage wages spending demand production investment housing output economy'.split())
def web(u):
    for i in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=40).read()
        except Exception as e:
            if '404'in str(e):return None
    return None
def haal(m):
    for f,u in BRON.items():
        if not os.path.exists(f'{m}/{f}'):
            b=web(u)
            if b:open(f'{m}/{f}','wb').write(b)
        print(f,os.path.getsize(f'{m}/{f}')if os.path.exists(f'{m}/{f}')else'NIET GELUKT')
    F='https://www.federalreserve.gov';B=[f'{F}/monetarypolicy/fomchistorical{y}.htm'for y in range(2006,2021)]+[f'{F}/monetarypolicy/fomccalendars.htm']
    with cf.ThreadPoolExecutor(6)as p:
        U=sorted({x for h in p.map(web,B)if h for x in re.findall(r'href="(/newsevents/press(?:releases)?/monetary/?\d{8}a\d?\.htm)"',h.decode(errors='ignore'))});T=list(p.map(lambda u:web(F+u),U))
    uit={}
    for u,b in zip(U,T):
        if not b:continue
        h=b.decode(errors='ignore');i=h.find('id="article"');t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style).*?</\1>',' ',h[max(i,0):],flags=re.S)))
        if 'Committee'in t and re.search('federal funds rate|target range',t):uit[re.search(r'\d{8}',u)[0]]=t[:9000]
    json.dump(uit,open(f'{m}/fed.json','w'));print('Fed-verklaringen',len(uit),'van',len(U),'berichten',min(uit),max(uit))
dagnr=lambda s:(dt.date.fromisoformat(s)-dt.date(1970,1,1)).days
KOERS=set('surge surges surged surging soar soars soared soaring rally rallies rallied jump jumps jumped rise rises rising rose gain gains gained climb climbs climbed high highs record bullish bull bulls breakout recover recovers recovered recovery rebound rebounds rebounded doubles doubled outperform outperforms green crash crashes crashed crashing plunge plunges plunged plunging slump slumps slumped drop drops dropped dropping fall falls fallen falling fell decline declines declined declining dip dips dipped tumble tumbles tumbled sink sinks sank slide slides slid selloff sell-off low lower lows bear bears bearish down downturn correction slip slips slipped red weak weaker weakness strong stronger loss losses pressure'.split()) # woorden die alleen de koers beschrijven
def koppen(m,woorden='alle'):
    """per datum: aantal koppen, som van de toon (+1 meer goede woorden, -1 meer slechte); woorden = alle, koers of gebeurtenis"""
    import pandas as pd
    d=pd.read_parquet(f'{m}/koppen.parquet',columns=['Date','Headlines']);g=np.array([dagnr(str(x)[:10])for x in d['Date']]);n=np.zeros(22000);s=np.zeros(22000)
    for i,h in zip(g,d['Headlines']):
        w=re.findall(r"[a-z]+(?:-[a-z]+)?",str(h).lower());n[i]+=1
        if woorden!='alle':w=[x for x in w if(x in KOERS)==(woorden=='koers')]
        s[i]+=np.sign(sum(x in GOED for x in w)-sum(x in SLECHT for x in w))
    return n,s
def som(x,k):c=np.r_[0,np.cumsum(x)];i=np.arange(len(x));return c[i]-c[np.maximum(i-k,0)] # som van de k dagen voor dag i (dag i zelf niet)
def vul(x,maxi=10):
    """laatste bekende waarde, hoogstens maxi dagen oud"""
    u=x.copy();laatst=-999
    for i in range(len(x)):
        if x[i]==x[i]:laatst=i
        elif i-laatst<=maxi:u[i]=x[laatst]
    return u
def sf(m):
    """nieuwstoon van 24 kranten; op dag d de reeks tot en met de laatste zondag die op dinsdag bekend was"""
    z=zipfile.ZipFile(f'{m}/sf_nieuws.xlsx');t=z.read('xl/worksheets/sheet2.xml').decode();x=np.full(22000,np.nan)
    for a,b in re.findall(r'<c r="A\d+"[^>]*><v>([\d.]+)</v></c><c r="B\d+"[^>]*><v>([-\d.Ee]+)</v>',t):
        k=int(float(a))-25569
        if k>=0:x[k]=float(b)
    return x
def zondag(d):return d-1-((d-1+4)%7)-(7 if (d+3)%7==0 else 0) # laatste zondag voor dag d; op maandag nog die van een week eerder
def epu(m):
    x=np.full(22000,np.nan)
    for r in csv.reader(open(f'{m}/epu.csv')):
        if r and r[0].isdigit():k=(dt.date(int(r[2]),int(r[1]),int(r[0]))-dt.date(1970,1,1)).days;x[k]=float(r[3])if k>=0 else 0
    return x
def fng(m):
    x=np.full(22000,np.nan)
    for r in json.load(open(f'{m}/fng.json'))['data']:x[int(r['timestamp'])//86400]=float(r['value'])
    return x
def cboe(m,f):
    x=np.full(22000,np.nan)
    for r in csv.reader(open(f'{m}/{f}.csv')):
        if r and r[0][:1].isdigit():a,b,c=map(int,r[0].split('/'));x[(dt.date(c,a,b)-dt.date(1970,1,1)).days]=float(r[4])
    return x
def fedtoon(t):
    s=0;n=0
    for z in re.split(r'[.;]',t.lower()):
        w=re.findall(r'[a-z]+',z);o=[i for i,x in enumerate(w)if x in OVER]
        if not o:continue
        for i,x in enumerate(w):
            k=(x in STRENG)-(x in SOEPEL)
            if k:
                if w[min(o,key=lambda j:abs(j-i))]=='unemployment':k=-k
                s+=k;n+=1
    return s/max(n,1)
def fed(m):
    d=json.load(open(f'{m}/fed.json'));return sorted((dagnr(f'{k[:4]}-{k[4:6]}-{k[6:]}'),fedtoon(t))for k,t in d.items())
if __name__=='__main__':
    if sys.argv[1]=='haal':haal(sys.argv[2])
    m=sys.argv[2];n,s=koppen(m);j=lambda a:(np.datetime64('1970-01-01')+a).astype('datetime64[Y]').astype(int)+1970;J=j(np.arange(22000))
    print('koppen per jaar en toon:',{y:(int(n[J==y].sum()),round(float(s[J==y].sum()/n[J==y].sum()),2))for y in range(2014,2027)});x=sf(m);print('kranten',np.datetime64(int(np.flatnonzero(x==x)[-1]),'D'),{y:round(float(np.nanmean(x[J==y])),2)for y in(2007,2008,2009,2016,2020,2022,2026)});F=fed(m);print('Fed',len(F),[(str(np.datetime64(a,'D')),round(b,2))for a,b in F if a in(dagnr('2008-10-29'),dagnr('2020-03-15'),dagnr('2022-06-15'),dagnr('2024-09-18'))or a>20700])
    e=epu(m);print('epu',int((e==e).sum()),'fng',int((fng(m)>=0).sum()),'vix',int((cboe(m,'vix')>0).sum()),'vix3m vanaf',np.datetime64(int(np.flatnonzero(cboe(m,'vix3m')>0)[0]),'D'));print('zondag-regel:',[(str(np.datetime64(d,'D')),str(np.datetime64(int(zondag(d)),'D')))for d in range(20805,20813)])
