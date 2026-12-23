# Ronde 112 A2: crypto's op kracht, elke week opnieuw. python3 -I mini/munten.py <map kraken> kies|controle [weken soort]
# Munten die FTMO aanbiedt en op Kraken staan; slotkoersen per dag. Gelijk risico per munt (1% per dag / schommeling van 30 dagen). Kosten heen en terug: commissie 6,5 bp + spread 10 bp (geschat), hoog x2, x3; rente 8,3 bp per nacht, ook bij verkoop.
import sys,os,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.argv=[sys.argv[0],sys.argv[1],'','']+sys.argv[2:]
from premie import kraken
doe=sys.argv[4];M='XBT ETH LTC XRP DASH XMR ADA DOT XDG SOL AVAX LINK UNI XLM ALGO GRT IMX FET ICP NEAR XTZ MANA SAND BCH ETC AAVE'.split()
def lees(m):
    for a in (m+'USD','X'+m+'ZUSD'):
        try:return kraken(a,'1d')
        except ValueError:pass
C={m:lees(m) for m in M};I=pd.date_range('2017-01-01','2026-03-31');P=pd.DataFrame({m:c[~c.index.duplicated()].reindex(I) for m,c in C.items() if c is not None}).ffill(limit=3);r=P.pct_change(fill_method=None);r=r.where(r.abs()<1.5);v=r.rolling(30,min_periods=25).std()
def boek(w,soort,k,n=3):
    s=P/P.shift(7*w)-1;s=s.where(v.notna()&P.shift(60).notna());W=pd.DataFrame(0.,I,P.columns);h=pd.Series(0.,P.columns)
    for i,d in enumerate(I):
        if d.weekday()==6: # slot van zondag: kiezen voor de komende week
            x=s.iloc[i].dropna().sort_values(ascending=False,kind='stable');h=pd.Series(0.,P.columns)
            if len(x)>=8:
                h[x.index[:n]]=.01/v.iloc[i][x.index[:n]]/n
                if soort=='beide':h[x.index[-n:]]=-.01/v.iloc[i][x.index[-n:]]/n
        W.iloc[i]=h
    g=W.shift(1).fillna(0);return (g*r.fillna(0)).sum(axis=1)-(W-g).abs().sum(axis=1).shift(1).fillna(0)*k/2-g.abs().sum(axis=1)*8.3e-4,W
sr=lambda s,a,b:s[str(a):str(b)].mean()/s[str(a):str(b)].std()*365**.5
if doe=='kies':
    print(P.shape[1],'munten; aantal met koers per jaar',{y:int(P.loc[str(y)].notna().any().sum()) for y in range(2018,2023)})
    for soort in ('kopen','beide'):
        for w in (1,2,4):
            q=[boek(w,soort,k)[0] for k in (.00165,.0033,.00495)];b=boek(w,soort,0)[0];print(f'{soort:6s} {w} weken | bruto na rente {sr(b,2018,2022):.2f} | t echt/hoog/x3',' '.join('%.1f'%(sr(x,2018,2022)*5**.5) for x in q),'| Sharpe hoog 18-20 %.2f, 21-22 %.2f'%(sr(q[1],2018,2020),sr(q[1],2021,2022)))
