#property strict
#property version "1.01"
#property description "TVW-ORB: Opening Range Breakout M15 van Team van Wijk. Handelt alleen op een demo, nooit met echt geld."
#property description "Zet hem op een M15-grafiek van goud (XAUUSD). Standaard kijkt hij alleen mee."
#include <Trade/Trade.mqh>

enum Winstdoel{
  DOEL_A=0,     // A: vast, 10 prijspunten ($10)
  DOEL_B=1,     // B: vast, 15 prijspunten ($15)
  DOEL_C=2,     // C: vast, 20 prijspunten ($20)
  DOEL_D=3,     // D: 1 op 1 (even ver als de stop)
  DOEL_DOLLAR=4,// Eigen: DoelWaarde in dollars per ounce
  DOEL_RR=5,    // Eigen: DoelWaarde x de stopafstand
  DOEL_ATR=6,   // Eigen: DoelWaarde x ATR (M15)
  DOEL_RANGE=7  // Eigen: DoelWaarde x de range
};
input group "Mag de EA handelen?"
input bool AlleenMeekijken=true; // true = alleen lijnen, status en register. false = zelf handelen op je demo.
input long DemoRekening=0; // Rekeningnummer van je demo. Alleen op die rekening mag hij handelen.
input group "Sessies (plaatselijke tijd, zomertijd gaat vanzelf)"
input bool Azie=true;
input string AzieTijd="09:00-17:00"; // Tokio. Range = de eerste twee M15-candles.
input bool Londen=true;
input string LondenTijd="08:00-16:30"; // Londen
input bool NewYork=true;
input string NewYorkTijd="08:00-17:00"; // New York
input bool Beurs=true;
input string BeursTijd="09:30-16:00"; // New York, opening van de Amerikaanse aandelenbeurs
input group "Winstdoel en instap"
input Winstdoel Doel=DOEL_D;
input double DoelWaarde=10; // Alleen voor een eigen doel
input bool TweedeInstap=false; // Tweede trade na een stop, als er weer een M15-candle buiten de range sluit
input bool SluitEindeSessie=false; // Sluit de trade 5 minuten voor het einde van de sessie (New York eindigt precies als goud een uur dicht gaat)
input int MaxVertragingSec=60; // Te laat na het sluiten van de uitbraakcandle = geen trade
input group "Risico"
input double RisicoPct=0.25; // Risico per trade in % van het vermogen (0,01 tot 0,90 (tester 1,00))
input double CommissiePerLot=-1; // Heen en terug, in de valuta van je rekening. -1 = zelf meten uit eerdere trades.
input double MaxLots=1.0;
input uint SlippagePoints=30; // In brokerpunten
input group "Bescherming van de hele rekening"
input double DagverliesPct=3.0; // Geen trade als het dagverlies hierboven kan komen, ook als alle open stops geraakt worden. 0 = uit.
input bool DagVanafPraag=true; // Dag begint om middernacht Praag (FTMO). false = servertijd.
input double MaxTerugvalPct=5.0; // Geen trades meer als het vermogen zoveel onder de top staat (hooguit 20)
input bool TerugvalOpnieuw=false; // true = top opnieuw tellen vanaf het vermogen van nu
input int MaxOpenPositions=10; // Alle posities en orders op de rekening samen
input double MaxSpreadPctVanStop=15;
input int NieuwsVoorMin=30; // Geen trade zoveel minuten voor belangrijk dollarnieuws (MT5-kalender). 0 = uit.
input int NieuwsNaMin=15; // En zoveel minuten erna
input int SluitVoorWeekendMin=0; // 0 = uit. Sluit en opent niets zoveel minuten voor vrijdag 17.00 New York.
input double ConsistentiePct=0; // 0 = uit. 15 = geen nieuwe trade op een dag die al 15% van je totale winst is.
input double ChallengeStartSaldo=0; // 0 = uit
input double ChallengeDoelPct=0; // Geen nieuwe trades als het fasedoel is gehaald
input group "Overig"
input bool KennisVanBrein=false; // true = regels die het brein heeft gevalideerd mogen trades tegenhouden, nooit het risico verhogen
input ulong Magic=26112908;
input int TesterUren=99; // Alleen voor de Strategietester: uren dat de servertijd voorloopt op UTC. 99 = New York + 7 (de meeste brokers).
input string Symbool=""; // Leeg = het symbool van deze grafiek

//+++ ZUIVER: rekenwerk zonder MT5, zelfde regels als orb-motor.cjs in het kantoor
struct Kaars{long t;double o,h,l,c,v;}; // t = UTC in seconden
struct Sessie{
  string code,naam;int zone,start,eind;bool aan; // zone 0 Tokio, 1 Londen, 2 New York; tijden in minuten
  long dag,open,sluit; // dag = plaatselijke datum als middernacht UTC; open en sluit in UTC
  double a[4],b[4];int kaarsen; // eerste en tweede candle: o,h,l,c
  double hoog,laag;bool vast,mislukt;
  int richting,index;long signaal; // uitbraak: 1 koop, -1 verkoop; signaal = sluiting van de candle
  int status;string reden;
  double instap,stop,doel,lots,risico;long positie;
};
struct Kenmerk{double atr,atrX,volX,rangeX,rangeAtr,rangeBp,deel,minutenNa;int ema,h1,h4;bool rijp;};
int Weekdag(const long t){return (int)((t/86400+4)%7);}
long Dagen(int y,const int m,const int d){
  if(m<=2)y--;
  const long era=y/400,yoe=y-era*400,doy=(153*(m+(m>2?-3:9))+2)/5+d-1;
  return era*146097+yoe*365+yoe/4-yoe/100+doy-719468;
}
int Jaar(const long t){int y=(int)(1970+t/31556952);if(Dagen(y+1,1,1)*86400<=t)y++;if(Dagen(y,1,1)*86400>t)y--;return y;}
long NdeZondag(const int y,const int m,const int n){const long e=Dagen(y,m,1)*86400;return e+((7-Weekdag(e))%7+7*(n-1))*86400;}
long LaatsteZondag(const int y,const int m){const long e=Dagen(y,m+1,1)*86400-86400;return e-Weekdag(e)*86400;}
int UurNewYork(const long utc){const int y=Jaar(utc);return utc>=NdeZondag(y,3,2)+7*3600&&utc<NdeZondag(y,11,1)+6*3600?-4:-5;}
int UurLonden(const long utc){const int y=Jaar(utc);return utc>=LaatsteZondag(y,3)+3600&&utc<LaatsteZondag(y,10)+3600?1:0;}
int Verschil(const int zone,const long utc){return zone==0?9:zone==1?UurLonden(utc):UurNewYork(utc);}
long NaarUtc(const int zone,const long dag,const int minuut){const long wand=dag+minuut*60;return wand-Verschil(zone,wand-Verschil(zone,wand)*3600)*3600;}
long PlaatselijkeDag(const int zone,const long utc){const long p=utc+Verschil(zone,utc)*3600;return p-p%86400;}
void ZetDag(Sessie &s,const long dag){
  s.dag=dag;s.open=NaarUtc(s.zone,dag,s.start);s.sluit=NaarUtc(s.zone,dag,s.eind);
  s.kaarsen=0;s.hoog=0;s.laag=0;s.vast=false;s.mislukt=false;s.richting=0;s.index=-1;s.signaal=0;
  s.status=0;s.reden="";s.instap=0;s.stop=0;s.doel=0;s.lots=0;s.risico=0;s.positie=0;
}
int Zoek(const Kaars &K[],const int n,const long t){int a=0,z=n;while(a<z){const int m=(a+z)/2;if(K[m].t<t)a=m+1;else z=m;}return a;}
// Loopt de gesloten candles van deze sessie langs: range vastzetten en de eerste uitbraak na 'wacht' zoeken. Een vaste range verandert nooit meer.
void Volg(Sessie &s,const Kaars &K[],const int n,const long wacht){
  s.richting=0;s.signaal=0;s.index=-1;s.kaarsen=0;
  for(int i=Zoek(K,n,s.open);i<n&&K[i].t<s.sluit;i++){
    if(K[i].t==s.open){s.a[0]=K[i].o;s.a[1]=K[i].h;s.a[2]=K[i].l;s.a[3]=K[i].c;s.kaarsen=1;continue;}
    if(K[i].t==s.open+900&&s.kaarsen==1){
      s.b[0]=K[i].o;s.b[1]=K[i].h;s.b[2]=K[i].l;s.b[3]=K[i].c;s.kaarsen=2;
      if(!s.vast){s.hoog=MathMax(s.a[1],s.b[1]);s.laag=MathMin(s.a[2],s.b[2]);s.vast=s.hoog>s.laag;}
      continue;
    }
    if(!s.vast){s.mislukt=true;return;}
    if(K[i].t<s.open+1800)continue;
    if(K[i].t+900>=s.sluit)return;
    const int d=K[i].c>s.hoog?1:K[i].c<s.laag?-1:0;
    if(d!=0&&K[i].t+900>wacht){s.richting=d;s.signaal=K[i].t+900;s.index=i;return;}
  }
}
// Winstdoel als prijsafstand (dollars per ounce). Heeft niets met brokerpunten of ticks te maken.
double DoelAfstand(const int doel,const double waarde,const double risico,const double atr,const double range){
  if(doel==DOEL_A)return 10;
  if(doel==DOEL_B)return 15;
  if(doel==DOEL_C)return 20;
  if(doel==DOEL_D)return risico;
  return waarde*(doel==DOEL_DOLLAR?1:doel==DOEL_RR?risico:doel==DOEL_ATR?atr:range);
}
// Lots naar beneden afgerond, commissie telt mee in het risico. 0 = het kleinste lot kost al te veel.
double LotsVoor(const double vermogen,const double pct,const double verliesPerLot,const double commissie,const double minLot,const double maxLot,const double stap){
  if(vermogen<=0||pct<=0||verliesPerLot<=0||commissie<0||minLot<=0||maxLot<minLot||stap<=0)return 0;
  const double n=MathMin(maxLot,MathFloor(vermogen*pct/100/(verliesPerLot+commissie)/stap+1e-9)*stap);
  return n<minLot-1e-9?0:NormalizeDouble(n,8);
}
double Range(const Kaars &K[],const int n,const Sessie &s,const long dag){
  const int i=Zoek(K,n,NaarUtc(s.zone,dag,s.start));
  if(i+1>=n||K[i].t!=NaarUtc(s.zone,dag,s.start)||K[i+1].t!=K[i].t+900)return 0;
  return MathMax(K[i].h,K[i+1].h)-MathMin(K[i].l,K[i+1].l);
}
void Trendstap(double &ema,int &aantal,int &kant,const double c){ema=aantal>0?ema+2.0/51*(c-ema):c;aantal++;kant=aantal<50?0:c>ema?1:-1;}
long Groep(const long t,const int uren){return uren==1?t/3600:(t+(UurNewYork(t)+7)*3600)/14400;}
// Kenmerken op de uitbraakcandle i, alleen uit gesloten candles. Onbekend = 0 (rijp=false: te weinig geschiedenis).
void Meet(const Kaars &K[],const int i,const Sessie &s,Kenmerk &f){
  double tr[14],som=0,atr[],e50=0,e200=0,vol=0,u1=0,u4=0;int n1=0,n4=0,k1=0,k4=0;bool d1=false,d4=false;
  ArrayInitialize(tr,0);ArrayResize(atr,i+1);
  for(int j=0;j<=i;j++){
    const double c=K[j].c,p=j>0?K[j-1].c:0;
    tr[j%14]=j>0?MathMax(K[j].h,p)-MathMin(K[j].l,p):K[j].h-K[j].l;
    double x=0;for(int q=0;q<14;q++)x+=tr[q];
    atr[j]=x/MathMin(14,j+1);som+=atr[j];if(j>=1840)som-=atr[j-1840];
    e50=j>0?e50+2.0/51*(c-e50):c;e200=j>0?e200+2.0/201*(c-e200):c;
    if(j>0&&Groep(K[j-1].t,1)!=Groep(K[j].t,1)&&!d1)Trendstap(u1,n1,k1,p);
    d1=Groep(K[j].t,1)!=Groep(K[j].t+900,1);if(d1)Trendstap(u1,n1,k1,c);
    if(j>0&&Groep(K[j-1].t,4)!=Groep(K[j].t,4)&&!d4)Trendstap(u4,n4,k4,p);
    d4=Groep(K[j].t,4)!=Groep(K[j].t+900,4);if(d4)Trendstap(u4,n4,k4,c);
    if(j<i){vol+=K[j].v;if(j>=20)vol-=K[j-20].v;}
  }
  const int d=s.richting;const double range=s.hoog-s.laag,c=K[i].c,lang=K[i].h-K[i].l;
  f.rijp=i>=1840;f.atr=atr[i];f.atrX=i>=1840?atr[i]/(som/1840):0;f.volX=i>=20&&vol>0?K[i].v/(vol/20):0;
  f.rangeAtr=range/atr[i];f.rangeBp=range/c*10000;f.deel=lang>0?(d>0?c-s.hoog:s.laag-c)/lang:0;f.minutenNa=(double)(s.signaal-s.open-1800)/60;
  f.ema=i<600?0:d*(c-e200)>0&&d*(e50-e200)>0?1:d*(c-e200)<0&&d*(e50-e200)<0?-1:0;f.h1=k1*d;f.h4=k4*d;
  double r[20];int n=0;
  for(long dag=s.dag-86400;n<20&&dag>s.dag-70*86400;dag-=86400){if(Weekdag(dag)%6==0)continue;const double x=Range(K,i+1,s,dag);if(x>0)r[n++]=x;}
  for(int p=1;p<n;p++)for(int q=p;q>0&&r[q]<r[q-1];q--){const double x=r[q];r[q]=r[q-1];r[q-1]=x;}
  f.rangeX=n==20?range/r[10]:0;
}
//--- EINDE ZUIVER

const string STATUS[]={"WACHTEN OP SESSIE","RANGE OPBOUWEN","WACHTEN OP BREAKOUT","BREAKOUT BEVESTIGD","TRADE GEOPEND","TRADE GESLOTEN","TRADE AFGEWEZEN","SESSIE AFGEROND"};
Sessie S[4];
Kaars Balken[];int nBalken=0;
string sym="",logBestand="",sleutels[],besluiten[];long gemeld[];
datetime laatsteBalk=0,laatsteStand=0,laatsteSlot=0;double top=0,comLot=0;
string wereld=""; // naam van de terminalvariabele met de hoogste stand
CTrade trade;

string Map(const string naam){return "TvW\\orb\\"+naam;}
bool Proef(){return MQLInfoInteger(MQL_TESTER)!=0;} // Strategietester: niets is echt. Hij handelt daar altijd, blijft van de bestanden van het kantoor af en gebruikt geen kennis van het brein (die komt uit dezelfde geschiedenis).
long Utc(){const long s=(long)TimeTradeServer();return Proef()?s-(TesterUren==99?UurNewYork(s-7200)+7:TesterUren)*3600:(long)TimeGMT();} // de tester kent geen UTC
bool Demo(){return AccountInfoInteger(ACCOUNT_TRADE_MODE)==ACCOUNT_TRADE_MODE_DEMO;}
string Getal(const double x,const int n){return MathIsValidNumber(x)?DoubleToString(x,n):"0";}
string Schoon(string x){StringReplace(x,"\\"," ");StringReplace(x,"\"","'");StringReplace(x,";",",");StringReplace(x,"\r"," ");StringReplace(x,"\n"," ");return x;}
long Offset(){
  const datetime server=TimeTradeServer();return server<=0?0:(long)MathRound((double)((long)server-Utc())/900.0)*900;
}
// Volgt de broker New York + 7 uur, dan telt de zomertijd van de candle zelf.
long BalkUtc(const datetime server,const long offset,const bool ny7){return (long)server-(ny7?(UurNewYork((long)server-offset)+7)*3600:offset);}
string Lees(const string bestand){
  const int h=FileOpen(bestand,FILE_READ|FILE_ANSI|FILE_TXT|FILE_COMMON|FILE_SHARE_READ|FILE_SHARE_WRITE,0,CP_UTF8);
  string t="";
  if(h==INVALID_HANDLE)return t;
  while(!FileIsEnding(h))t+=FileReadString(h)+"\n";
  FileClose(h);return t;
}
bool Schrijf(const string bestand,const string tekst){
  if(Proef())return false;const string tmp=bestand+".tmp";const int h=FileOpen(tmp,FILE_WRITE|FILE_ANSI|FILE_TXT|FILE_COMMON,0,CP_UTF8);
  if(h==INVALID_HANDLE)return false;
  const bool goed=FileWriteString(h,tekst)>0;FileFlush(h);FileClose(h);
  return goed&&FileMove(tmp,FILE_COMMON,bestand,FILE_COMMON|FILE_REWRITE);
}
// Logboek per rekening: R = range vastgezet, B = besluit over een uitbraak, D = trade dicht. Er wordt alleen bijgeschreven.
void Noteer(const string regel){
  if(Proef())return;const int h=FileOpen(logBestand,FILE_READ|FILE_WRITE|FILE_ANSI|FILE_TXT|FILE_COMMON|FILE_SHARE_READ,0,CP_UTF8);
  if(h==INVALID_HANDLE)Print("TVW-ORB: het logboek kan niet worden bijgewerkt (",GetLastError(),")");else{FileSeek(h,0,SEEK_END);FileWriteString(h,regel+"\r\n");FileClose(h);}
}
string Sleutel(const Sessie &s,const long signaal){return s.code+IntegerToString(s.dag)+"-"+IntegerToString(signaal);}
int Besloten(const string sleutel){for(int i=ArraySize(sleutels)-1;i>=0;i--)if(sleutels[i]==sleutel)return i;return -1;}
void Onthoud(const string sleutel,const string besluit){const int n=ArraySize(sleutels);ArrayResize(sleutels,n+1);ArrayResize(besluiten,n+1);sleutels[n]=sleutel;besluiten[n]=besluit;}
void Teruglezen(){
  string regels[],x[];const int n=StringSplit(Lees(logBestand),'\n',regels);
  for(int i=MathMax(0,n-600);i<n;i++){
    StringReplace(regels[i],"\r","");const int m=StringSplit(regels[i],';',x);
    if(m>=7&&x[0]=="R")for(int j=0;j<4;j++)if(S[j].code==x[2]&&S[j].dag==StringToInteger(x[3])&&S[j].open==StringToInteger(x[4])){
      S[j].hoog=StringToDouble(x[5]);S[j].laag=StringToDouble(x[6]);S[j].vast=S[j].hoog>S[j].laag;
    }
    if(m>=8&&x[0]=="B")Onthoud(x[2]+x[3]+"-"+x[4],x[6]+";"+x[7]);
    if(m>=3&&x[0]=="D"){const int q=ArraySize(gemeld);ArrayResize(gemeld,q+1);gemeld[q]=StringToInteger(x[2]);}
  }
}
bool Tijden(const string tekst,int &start,int &eind){
  string x[],p[],q[];
  if(StringSplit(tekst,'-',x)!=2||StringSplit(x[0],':',p)!=2||StringSplit(x[1],':',q)!=2)return false;
  start=(int)(StringToInteger(p[0])*60+StringToInteger(p[1]));eind=(int)(StringToInteger(q[0])*60+StringToInteger(q[1]));
  return start>=0&&start%15==0&&eind%15==0&&eind>=start+60&&eind<=1440;
}
// ---- eigen posities. Een trade hoort bij een sessie door zijn opmerking: TVW-ORB LON 261223
string Opmerking(const Sessie &s){MqlDateTime d;TimeToStruct((datetime)s.dag,d);return "TVW-ORB "+s.code+" "+IntegerToString(d.year%100*10000+d.mon*100+d.day);}
bool VanSessie(const Sessie &s,const string opmerking){return StringFind(opmerking,"TVW-ORB "+s.code)==0;}
int Trades(const Sessie &s,long &open,bool &vandaag,long &dicht,bool &gestopt,long &eerste){
  // open = trade van deze sessie die nog loopt (vandaag=false: van een eerdere dag); dicht en eerste = laatste en eerste sluiting van een trade van vandaag
  open=0;vandaag=false;dicht=0;eerste=0;gestopt=false;int n=0;const string naam=Opmerking(s);const long offset=Offset();
  for(int i=0;i<PositionsTotal();i++)if(PositionGetTicket(i)>0&&(ulong)PositionGetInteger(POSITION_MAGIC)==Magic&&PositionGetString(POSITION_SYMBOL)==sym&&VanSessie(s,PositionGetString(POSITION_COMMENT))){open=PositionGetInteger(POSITION_IDENTIFIER);if(PositionGetString(POSITION_COMMENT)==naam)vandaag=true;}
  if(!HistorySelect((datetime)(s.open+offset-3600),TimeTradeServer()+3600))return 0;
  long ids[];
  for(int i=0;i<HistoryDealsTotal();i++){
    const ulong t=HistoryDealGetTicket(i);
    if(t==0||(ulong)HistoryDealGetInteger(t,DEAL_MAGIC)!=Magic||HistoryDealGetInteger(t,DEAL_ENTRY)!=DEAL_ENTRY_IN||HistoryDealGetString(t,DEAL_COMMENT)!=naam)continue;
    ArrayResize(ids,n+1);ids[n++]=HistoryDealGetInteger(t,DEAL_POSITION_ID);
  }
  for(int i=0;i<HistoryDealsTotal();i++){
    const ulong t=HistoryDealGetTicket(i);if(t==0||HistoryDealGetInteger(t,DEAL_ENTRY)==DEAL_ENTRY_IN)continue;
    for(int j=0;j<n;j++)if(ids[j]==HistoryDealGetInteger(t,DEAL_POSITION_ID)){
      dicht=HistoryDealGetInteger(t,DEAL_TIME)-offset;if(j==0)eerste=dicht;gestopt=HistoryDealGetInteger(t,DEAL_REASON)==DEAL_REASON_SL;
    }
  }
  return n;
}
// ---- bescherming, zelfde grenzen als TeamVanWijk.mq5, over de hele rekening
datetime DagStart(){
  const datetime server=TimeTradeServer();if(!DagVanafPraag)return server-(server%86400);
  const long utc=Utc();const int y=Jaar(utc);
  const long uur=utc>=LaatsteZondag(y,3)+3600&&utc<LaatsteZondag(y,10)+3600?7200:3600,nu=utc+uur;
  return (datetime)(nu-nu%86400-uur+Offset());
}
double Resultaat(const datetime vanaf){
  double som=0;if(!HistorySelect(vanaf,TimeTradeServer()+3600))return 0;
  for(int i=0;i<HistoryDealsTotal();i++){
    const ulong t=HistoryDealGetTicket(i);if(t==0)continue;
    const long soort=HistoryDealGetInteger(t,DEAL_TYPE);if(soort!=DEAL_TYPE_BUY&&soort!=DEAL_TYPE_SELL)continue;
    som+=HistoryDealGetDouble(t,DEAL_PROFIT)+HistoryDealGetDouble(t,DEAL_SWAP)+HistoryDealGetDouble(t,DEAL_COMMISSION)+HistoryDealGetDouble(t,DEAL_FEE);
  }
  return som;
}
double OpenRisico(){ // Wat er nog af kan als alle stops op de hele rekening geraakt worden
  double som=0;
  for(int i=0;i<PositionsTotal();i++){
    if(PositionGetTicket(i)==0)return 1e100;
    const double stop=PositionGetDouble(POSITION_SL);double w=0;
    if(stop>0&&OrderCalcProfit(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY?ORDER_TYPE_BUY:ORDER_TYPE_SELL,PositionGetString(POSITION_SYMBOL),PositionGetDouble(POSITION_VOLUME),PositionGetDouble(POSITION_PRICE_CURRENT),stop,w))som+=MathMax(0,-w);else return 1e100;
  }
  return som;
}
void MeetCommissie(){
  // Zelf ingevuld, anders gemeten uit eerdere goudtrades (in + uit), anders 0,003% van de waarde zoals in de test.
  if(CommissiePerLot>=0){comLot=CommissiePerLot;return;}
  double geld=0,lots=0;
  if(HistorySelect(TimeTradeServer()-90*86400,TimeTradeServer()+3600))for(int i=HistoryDealsTotal()-1;i>=0;i--){
    const ulong t=HistoryDealGetTicket(i);if(t==0||HistoryDealGetString(t,DEAL_SYMBOL)!=sym)continue;
    geld-=HistoryDealGetDouble(t,DEAL_COMMISSION)+HistoryDealGetDouble(t,DEAL_FEE);lots+=HistoryDealGetDouble(t,DEAL_VOLUME);
  }
  const double tick=SymbolInfoDouble(sym,SYMBOL_TRADE_TICK_SIZE),waarde=SymbolInfoDouble(sym,SYMBOL_TRADE_TICK_VALUE_LOSS);
  comLot=lots>0?MathMax(0,2*geld/lots):Proef()&&tick>0?SymbolInfoDouble(sym,SYMBOL_BID)/tick*waarde*0.00003:0;
}
bool Weekend(const bool sluiten){
  if(SluitVoorWeekendMin<=0)return false;
  const long utc=Utc(),ny=utc+UurNewYork(utc)*3600,minuut=ny%86400/60;const int d=Weekdag(ny);
  if(d==5)return minuut>=1020-SluitVoorWeekendMin&&(!sluiten||minuut<1020);
  return !sluiten&&(d==6||(d==0&&minuut<1020));
}
bool Nieuws(){
  if(NieuwsVoorMin<=0&&NieuwsNaMin<=0)return false;
  MqlCalendarValue v[];const datetime nu=TimeTradeServer();
  const int n=CalendarValueHistory(v,nu-MathMax(0,NieuwsNaMin)*60,nu+MathMax(0,NieuwsVoorMin)*60,NULL,"USD");
  for(int i=0;i<n;i++){MqlCalendarEvent e;if(CalendarEventById(v[i].event_id,e)&&e.importance==CALENDAR_IMPORTANCE_HIGH)return true;}
  return false;
}
// De noodstop van het kantoor geldt ook hier. Een onleesbaar bestand telt als aan.
bool Noodstop(){
  const string f="TvW\\kantoor-hulp\\noodstop.json";
  return FileIsExist(f,FILE_COMMON)&&StringFind(Lees(f),"\"aan\":false")<0;
}
double Verlies(const int d,const double prijs,const double stop){
  // Verlies per lot bij de stop: uit tickwaarde en ticksize, gecontroleerd met de berekening van MT5 zelf. De hoogste telt.
  const double tick=SymbolInfoDouble(sym,SYMBOL_TRADE_TICK_SIZE),waarde=SymbolInfoDouble(sym,SYMBOL_TRADE_TICK_VALUE_LOSS);
  double mt=0;if(tick<=0||waarde<=0||!OrderCalcProfit(d>0?ORDER_TYPE_BUY:ORDER_TYPE_SELL,sym,1.0,prijs,stop,mt))return 0;
  return MathMax(MathAbs(prijs-stop)/tick*waarde,-mt);
}
string Waarom(const bool metNoodstop=true){
  if(Proef()||AlleenMeekijken)return Proef()?"":"Alleen meekijken: de EA plaatst geen orders.";
  if(!Demo())return "Dit is geen demorekening. De ORB handelt nooit met echt geld.";
  if(DemoRekening!=AccountInfoInteger(ACCOUNT_LOGIN))return "Vul bij DemoRekening het nummer van deze demo in.";
  if(!TerminalInfoInteger(TERMINAL_CONNECTED))return "MT5 heeft geen verbinding met de broker.";
  if(!TerminalInfoInteger(TERMINAL_TRADE_ALLOWED)||!MQLInfoInteger(MQL_TRADE_ALLOWED)||!AccountInfoInteger(ACCOUNT_TRADE_ALLOWED)||!AccountInfoInteger(ACCOUNT_TRADE_EXPERT))return "Algo Trading staat uit in MT5.";
  return metNoodstop&&Noodstop()?"De noodstop van het kantoor staat aan.":"";
}
string Kennis(const Sessie &s,const Kenmerk &f){
  // Regel: code;start;doel;waarde;voorwaarden (kenmerk=waarde, kenmerk<waarde of kenmerk>waarde, met komma's ertussen)
  string regels[],x[],v[];const int n=StringSplit(Lees(Map("kennis.txt")),'\n',regels);int voor=0;
  if(n<1||StringSplit(regels[0],';',x)<2||x[0]!="1"||Utc()-StringToInteger(x[1])>14*86400)return "";
  for(int i=1;i<n;i++){
    StringReplace(regels[i],"\r","");
    if(StringSplit(regels[i],';',x)!=5||x[0]!=s.code||StringToInteger(x[1])!=s.start||x[2]!=DoelSoort()||MathAbs(StringToDouble(x[3])-DoelGetal())>1e-9)continue;
    voor++;bool goed=true;const int m=x[4]==""?0:StringSplit(x[4],',',v);
    for(int j=0;j<m&&goed;j++)goed=Past(v[j],s,f);
    if(goed)return "";
  }
  return voor>0?"Het brein heeft voor deze sessie een gevalideerde regel en deze uitbraak past daar niet bij.":"";
}
bool Past(const string v,const Sessie &s,const Kenmerk &f){
  int p=StringFind(v,"=");string op="=";
  if(p<0){p=StringFind(v,"<");op="<";}if(p<0){p=StringFind(v,">");op=">";}if(p<1)return false;
  const string naam=StringSubstr(v,0,p);const double w=StringToDouble(StringSubstr(v,p+1));
  const double x=naam=="ema"?f.ema:naam=="h1"?f.h1:naam=="h4"?f.h4:naam=="richting"?s.richting:naam=="weekdag"?Weekdag(s.dag):naam=="minutenNa"?f.minutenNa:naam=="rangeBp"?f.rangeBp:
    naam=="rangeX"?f.rangeX:naam=="rangeAtr"?f.rangeAtr:naam=="atrX"?f.atrX:naam=="volX"?f.volX:naam=="deel"?f.deel:naam=="nieuws"?(Nieuws()?1:0):EMPTY_VALUE;
  if(x==EMPTY_VALUE||(x==0&&(naam=="rangeX"||naam=="atrX"||naam=="volX")))return false;
  return op=="="?x==w:op=="<"?x<=w:x>=w;
}
string DoelSoort(){return Doel<=DOEL_C||Doel==DOEL_DOLLAR?"dollar":Doel==DOEL_D||Doel==DOEL_RR?"rr":Doel==DOEL_ATR?"atr":"range";}
double DoelGetal(){return Doel==DOEL_A?10:Doel==DOEL_B?15:Doel==DOEL_C?20:Doel==DOEL_D?1:DoelWaarde;}
// ---- één uitbraak beoordelen en zo nodig handelen. Elk besluit krijgt een reden en gaat in het logboek.
void Beslis(Sessie &s,const long loopt,const int aantal){
  Kenmerk f;Meet(Balken,s.index,s,f);
  const int d=s.richting,digits=(int)SymbolInfoInteger(sym,SYMBOL_DIGITS);const long offset=Offset(),nu=Utc();const double tick=SymbolInfoDouble(sym,SYMBOL_TRADE_TICK_SIZE);
  MqlTick q;const bool koers=SymbolInfoTick(sym,q)&&q.bid>0&&q.ask>=q.bid&&tick>0;
  const double prijs=koers?(d>0?q.ask:q.bid):Balken[s.index].c,spread=koers?q.ask-q.bid:0,stop=d>0?s.laag:s.hoog,afstand=d*(prijs-stop);
  const double doel=prijs+d*DoelAfstand((int)Doel,DoelWaarde,afstand,f.atr,s.hoog-s.laag),vermogen=AccountInfoDouble(ACCOUNT_EQUITY),pct=MathMax(0.01,MathMin(1.0,RisicoPct));
  MeetCommissie();
  const double reserve=SlippagePoints*SymbolInfoDouble(sym,SYMBOL_POINT);
  const double verlies=afstand>0?Verlies(d,prijs+d*reserve,stop-d*reserve):0,maxLot=MathMin(MaxLots,SymbolInfoDouble(sym,SYMBOL_VOLUME_MAX));
  const double lots=LotsVoor(vermogen,pct,verlies,comLot,SymbolInfoDouble(sym,SYMBOL_VOLUME_MIN),maxLot,SymbolInfoDouble(sym,SYMBOL_VOLUME_STEP));
  s.instap=tick>0?NormalizeDouble(MathRound(prijs/tick)*tick,digits):prijs;s.stop=tick>0?NormalizeDouble(MathRound(stop/tick)*tick,digits):stop;s.doel=tick>0?NormalizeDouble(MathRound(doel/tick)*tick,digits):doel;
  s.lots=lots;s.risico=lots*(verlies+comLot);
  string reden=Waarom();const bool kijkt=AlleenMeekijken&&!Proef();
  const double vrij=SymbolInfoInteger(sym,SYMBOL_TRADE_STOPS_LEVEL)*SymbolInfoDouble(sym,SYMBOL_POINT);
  const datetime dag=DagStart();const double vandaag=Resultaat(dag)+vermogen-AccountInfoDouble(ACCOUNT_BALANCE),begin=vermogen-vandaag;
  if(reden==""||kijkt){
    string nee="";
    if(!Proef()&&CommissiePerLot<0&&comLot<=0)nee="Controleer de commissie per lot.";
    else if(nu-s.signaal>MaxVertragingSec)nee="Te laat: de uitbraakcandle sloot meer dan "+IntegerToString(MaxVertragingSec)+" seconden geleden.";
    else if(!koers||nu-((long)q.time-offset)>90)nee="Geen actuele koers van de broker.";
    else if(loopt>0)nee="De vorige trade van deze sessie loopt nog.";
    else if(AccountInfoInteger(ACCOUNT_MARGIN_MODE)!=ACCOUNT_MARGIN_MODE_RETAIL_HEDGING&&PositionSelect(sym))nee="Deze rekening kan maar een goudpositie tegelijk hebben.";
    else if(verlies<=0)nee="Geen betrouwbare tickwaarde of verliesberekening.";
    else if(afstand<=0)nee="De koers staat al voorbij de stop.";
    else if(spread>afstand*MaxSpreadPctVanStop/100)nee="De spread van "+Getal(spread,2)+" is te groot voor deze stop.";
    else if(afstand<vrij||d*(doel-prijs)<vrij)nee="Stop of doel ligt te dicht op de koers voor deze broker.";
    else if(OrdersTotal()>0||OpenRisico()>=1e99)nee="Open order of onbekend stoprisico op de rekening.";
    else if(PositionsTotal()+OrdersTotal()>=MathMin(10,MaxOpenPositions))nee="Het maximum aantal open posities is bereikt.";
    else if(Weekend(false))nee="Vlak voor of tijdens het weekend.";
    else if(Nieuws())nee="Belangrijk dollarnieuws rond dit moment.";
    else if(lots<=0)nee="Het kleinste lot kost meer dan "+Getal(pct,2)+"% van het vermogen.";
    else if(DagverliesPct>0&&vandaag-OpenRisico()-s.risico< -begin*DagverliesPct/100)nee="Dagverlieslimiet van "+Getal(DagverliesPct,1)+"%.";
    else if(top>0&&(top-vermogen+OpenRisico()+s.risico)/top*100>=MathMin(20,MaxTerugvalPct))nee="Terugvalgrens bereikt: "+Getal((top-vermogen)/top*100,1)+"% onder de top.";
    else if(ChallengeStartSaldo>0&&ChallengeDoelPct>0&&vermogen>=ChallengeStartSaldo*(1+ChallengeDoelPct/100))nee="Het fasedoel is gehaald.";
    else if(ConsistentiePct>0&&vandaag>0&&vandaag>=ConsistentiePct/100*MathMax(vandaag,Resultaat(0)))nee="Regel van "+Getal(ConsistentiePct,0)+"%: vandaag is al een te groot deel van je totale winst.";
    else if(KennisVanBrein&&!Proef())nee=Kennis(s,f);
    if(nee!="")reden=nee;
  }
  string besluit=reden==""?"geopend":kijkt&&StringFind(reden,"Alleen meekijken")==0?"gezien":"afgewezen";
  if(reden==""){
    trade.SetExpertMagicNumber(Magic);trade.SetDeviationInPoints(SlippagePoints);trade.SetTypeFillingBySymbol(sym);const string naam=Opmerking(s);
    const bool verstuurd=d>0?trade.Buy(lots,sym,prijs,s.stop,s.doel,naam):trade.Sell(lots,sym,prijs,s.stop,s.doel,naam);
    const uint code=trade.ResultRetcode();
    if(verstuurd&&(code==TRADE_RETCODE_DONE||code==TRADE_RETCODE_DONE_PARTIAL||code==TRADE_RETCODE_PLACED)){if(trade.ResultPrice()>0)s.instap=trade.ResultPrice();
      s.lots=trade.ResultVolume()>0?trade.ResultVolume():lots;s.risico=s.lots*(verlies+comLot);
      reden=aantal>0?"Tweede uitbraak":"Uitbraak";reden+=d>0?" boven":" onder";reden+=" de range bevestigd door het sluiten van de candle.";
    }else{besluit="afgewezen";reden="MT5 weigerde de order: "+Schoon(trade.ResultRetcodeDescription());}
  }
  Onthoud(Sleutel(s,s.signaal),besluit+";"+reden);
  Noteer("B;"+IntegerToString(nu)+";"+s.code+";"+IntegerToString(s.dag)+";"+IntegerToString(s.signaal)+";"+IntegerToString(d)+";"+besluit+";"+Schoon(reden)+";"+Getal(s.instap,digits)+";"+Getal(prijs,digits)+";"+Getal(s.stop,digits)+";"+Getal(s.doel,digits)+";"+
    Getal(s.lots,2)+";"+Getal(s.risico,2)+";"+Getal(spread,digits)+";"+Getal(f.rangeX,2)+";"+Getal(f.rangeAtr,2)+";"+Getal(f.atrX,2)+";"+Getal(f.volX,2)+";"+Getal(f.deel,2)+";"+IntegerToString(f.ema)+";"+IntegerToString(f.h1)+";"+IntegerToString(f.h4));
  Print("TVW-ORB ",s.naam,": ",besluit,", ",reden);
}
void Sluit(const Sessie &s,const string waarom){
  if(Waarom(false)!="")return; // sluiten mag ook met de noodstop aan
  trade.SetExpertMagicNumber(Magic);trade.SetDeviationInPoints(SlippagePoints);trade.SetTypeFillingBySymbol(sym);
  for(int i=PositionsTotal()-1;i>=0;i--){
    const ulong t=PositionGetTicket(i);
    if(t==0||(ulong)PositionGetInteger(POSITION_MAGIC)!=Magic||PositionGetString(POSITION_SYMBOL)!=sym||!VanSessie(s,PositionGetString(POSITION_COMMENT)))continue;
    Print("TVW-ORB ",s.naam,": positie ",t," sluiten (",waarom,") ",trade.PositionClose(t)?"gelukt":trade.ResultRetcodeDescription());
  }
}
void Lijn(const string naam,const long van,const long tot,const double prijs){
  const datetime a=(datetime)(van+Offset()),b=(datetime)(tot+Offset());
  if(ObjectFind(0,naam)<0){
    if(!ObjectCreate(0,naam,OBJ_TREND,0,a,prijs,b,prijs))return;
    ObjectSetInteger(0,naam,OBJPROP_COLOR,clrDodgerBlue);ObjectSetInteger(0,naam,OBJPROP_WIDTH,2);
    ObjectSetInteger(0,naam,OBJPROP_RAY_RIGHT,false);ObjectSetInteger(0,naam,OBJPROP_SELECTABLE,false);ObjectSetInteger(0,naam,OBJPROP_BACK,true);
  }
}
void Ronde(){
  if(!SymbolInfoInteger(sym,SYMBOL_SELECT))return;
  const datetime balk=iTime(sym,PERIOD_M15,0);const long nu=Utc(),offset=Offset();
  if(balk>0&&balk!=laatsteBalk){
    MqlRates r[];const int n=CopyRates(sym,PERIOD_M15,1,4500,r);
    if(n>0){
      const bool ny7=(!Proef()||TesterUren==99)&&offset==(UurNewYork(nu)+7)*3600;
      ArrayResize(Balken,n);nBalken=n;laatsteBalk=balk;
      for(int i=0;i<n;i++){Balken[i].t=BalkUtc(r[i].time,offset,ny7);Balken[i].o=r[i].open;Balken[i].h=r[i].high;Balken[i].l=r[i].low;Balken[i].c=r[i].close;Balken[i].v=(double)r[i].tick_volume;}
    }
  }
  for(int j=0;j<4;j++){
    if(!S[j].aan)continue;
    // Volgende sessiedag: na middernacht plaatselijke tijd, en in het weekend vast naar maandag.
    long dag=PlaatselijkeDag(S[j].zone,nu);while(Weekdag(dag)%6==0)dag+=86400;
    if(dag!=S[j].dag)ZetDag(S[j],dag);
    Volgen(S[j],nu);
  }
  if(nu-(long)laatsteSlot>=5){laatsteSlot=(datetime)nu;Gesloten();}
  const double e=AccountInfoDouble(ACCOUNT_EQUITY);if(e>top){top=e;GlobalVariableSet(wereld,top);}
}
void Volgen(Sessie &s,const long nu){
  long loopt=0,dicht=0,eerste=0;bool vandaag=false,gestopt=false;const int aantal=Trades(s,loopt,vandaag,dicht,gestopt,eerste);
  const bool einde=SluitEindeSessie&&nu>=s.sluit-300;if(loopt>0&&(einde||Weekend(true)))Sluit(s,einde?"einde sessie":"weekend");
  const bool was=s.vast;
  // Een tweede uitbraak telt alleen na een stop, in dezelfde sessie.
  const bool opnieuw=TweedeInstap&&aantal==1&&loopt==0&&gestopt&&dicht<s.sluit;
  Volg(s,Balken,nBalken,opnieuw?dicht:aantal>1?eerste:0);if(s.richting==0&&loopt==0){s.instap=0;s.stop=0;s.doel=0;s.lots=0;s.risico=0;} // na de tweede trade blijft de tweede uitbraak in beeld
  if(!was&&s.vast)Noteer("R;"+IntegerToString(nu)+";"+s.code+";"+IntegerToString(s.dag)+";"+IntegerToString(s.open)+";"+Getal(s.hoog,(int)SymbolInfoInteger(sym,SYMBOL_DIGITS))+";"+Getal(s.laag,(int)SymbolInfoInteger(sym,SYMBOL_DIGITS)));
  if(s.vast){Lijn(Opmerking(s)+" hoog",s.open,s.sluit,s.hoog);Lijn(Opmerking(s)+" laag",s.open,s.sluit,s.laag);}
  if(s.richting!=0&&Besloten(Sleutel(s,s.signaal))<0&&(aantal==0||opnieuw))Beslis(s,loopt,aantal);
  const int b=s.richting!=0?Besloten(Sleutel(s,s.signaal)):-1;string x[];
  if(b>=0&&StringSplit(besluiten[b],';',x)>=2)s.reden=x[1];
  s.positie=loopt;
  if(vandaag)s.status=4;
  else if(b>=0&&x[0]=="geopend")s.status=dicht>0?(nu>=s.sluit?7:5):4;
  else if(b>=0&&x[0]=="afgewezen")s.status=nu>=s.sluit?7:6;
  else if(nu<s.open)s.status=0;
  else if(s.mislukt){s.status=7;s.reden="De eerste twee M15-candles zijn niet volledig.";}
  else if(nu>=s.sluit)s.status=7;
  else if(!s.vast){s.status=nu>s.open+2100?7:1;s.reden=s.status==7?"Geen koersen in de eerste twee M15-candles.":"";}
  else{s.status=b>=0?3:2;if(b<0)s.reden="";}
}
void Gesloten(){
  if(!HistorySelect(TimeTradeServer()-14*86400,TimeTradeServer()+3600))return;const long offset=Offset();
  for(int i=0;i<HistoryDealsTotal();i++){
    const ulong t=HistoryDealGetTicket(i);if(t==0||HistoryDealGetInteger(t,DEAL_ENTRY)==DEAL_ENTRY_IN)continue;
    const long id=HistoryDealGetInteger(t,DEAL_POSITION_ID);bool al=false,loopt=false;string naam="";double geld=0,rente=0,kosten=0,instap=0;
    for(int j=ArraySize(gemeld)-1;j>=0&&!al;j--)al=gemeld[j]==id;
    for(int j=0;j<PositionsTotal()&&!al;j++)if(PositionGetTicket(j)>0&&PositionGetInteger(POSITION_IDENTIFIER)==id)loopt=true;
    if(al||loopt)continue;
    for(int j=0;j<HistoryDealsTotal();j++){
      const ulong q=HistoryDealGetTicket(j);if(q==0||HistoryDealGetInteger(q,DEAL_POSITION_ID)!=id)continue;
      if(HistoryDealGetInteger(q,DEAL_ENTRY)==DEAL_ENTRY_IN&&(ulong)HistoryDealGetInteger(q,DEAL_MAGIC)==Magic){naam=HistoryDealGetString(q,DEAL_COMMENT);instap=HistoryDealGetDouble(q,DEAL_PRICE);}
      geld+=HistoryDealGetDouble(q,DEAL_PROFIT);rente+=HistoryDealGetDouble(q,DEAL_SWAP);kosten+=HistoryDealGetDouble(q,DEAL_COMMISSION)+HistoryDealGetDouble(q,DEAL_FEE);
    }
    if(StringFind(naam,"TVW-ORB ")!=0)continue;
    const int m=ArraySize(gemeld);ArrayResize(gemeld,m+1);gemeld[m]=id;const long r=HistoryDealGetInteger(t,DEAL_REASON);
    Noteer("D;"+IntegerToString(HistoryDealGetInteger(t,DEAL_TIME)-offset)+";"+IntegerToString(id)+";"+Schoon(naam)+";"+Getal(instap,2)+";"+Getal(HistoryDealGetDouble(t,DEAL_PRICE),2)+";"+Getal(geld,2)+";"+Getal(rente,2)+";"+Getal(kosten,2)+";"+(r==DEAL_REASON_SL?"stop":r==DEAL_REASON_TP?"doel":r==DEAL_REASON_EXPERT?"ea":"hand"));
  }
}
string Tekst(const string naam,const string waarde){return "\""+naam+"\":\""+Schoon(waarde)+"\"";}
string Cijfer(const string naam,const double waarde,const int n){return "\""+naam+"\":"+Getal(waarde,n);}
void Stand(){
  const long nu=Utc();const int g=(int)SymbolInfoInteger(sym,SYMBOL_DIGITS);const datetime dag=DagStart();
  const double vermogen=AccountInfoDouble(ACCOUNT_EQUITY),vandaag=Resultaat(dag)+vermogen-AccountInfoDouble(ACCOUNT_BALANCE);
  MqlTick q;const bool koers=SymbolInfoTick(sym,q);string wie=Waarom(),t="{"+Tekst("versie","1.01")+","+Cijfer("tijd",(double)nu,0)+","+Tekst("rekening",IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)))+",\"demo\":"+(Demo()?"true":"false")+",\"handelt\":"+(wie==""?"true":"false")+","+Tekst("waarom",wie)+","+
    Tekst("symbool",sym)+","+Tekst("valuta",AccountInfoString(ACCOUNT_CURRENCY))+","+Cijfer("vermogen",vermogen,2)+","+Cijfer("vandaag",vandaag,2)+","+Cijfer("terugval",top>0?(top-vermogen)/top*100:0,2)+","+Cijfer("bid",koers?q.bid:0,g)+","+Cijfer("ask",koers?q.ask:0,g)+","+Cijfer("koersTijd",koers?(double)((long)q.time-Offset()):0,0)+
    ",\"contract\":{"+Cijfer("tickSize",SymbolInfoDouble(sym,SYMBOL_TRADE_TICK_SIZE),8)+","+Cijfer("tickValue",SymbolInfoDouble(sym,SYMBOL_TRADE_TICK_VALUE_LOSS),8)+","+Cijfer("punt",SymbolInfoDouble(sym,SYMBOL_POINT),8)+","+Cijfer("grootte",SymbolInfoDouble(sym,SYMBOL_TRADE_CONTRACT_SIZE),2)+","+
    Cijfer("minLot",SymbolInfoDouble(sym,SYMBOL_VOLUME_MIN),4)+","+Cijfer("maxLot",MathMin(MaxLots,SymbolInfoDouble(sym,SYMBOL_VOLUME_MAX)),4)+","+Cijfer("lotStap",SymbolInfoDouble(sym,SYMBOL_VOLUME_STEP),4)+","+Cijfer("commissiePerLot",comLot,4)+"},"+
    Tekst("doelSoort",DoelSoort())+","+Cijfer("doelWaarde",DoelGetal(),4)+","+Cijfer("risicoPct",MathMax(0.01,MathMin(1.0,RisicoPct)),2)+",\"tweede\":"+(TweedeInstap?"true":"false")+",\"kennis\":"+(KennisVanBrein?"true":"false")+",\"sessies\":[";
  string paneel="TVW-ORB 1.00  "+(wie==""?"handelt op demo":wie)+"\n";bool eerste=true;
  for(int j=0;j<4;j++){
    if(!S[j].aan)continue;
    const Sessie s=S[j];
    t+=(eerste?"{":",{")+Tekst("code",s.code)+","+Cijfer("start",s.start,0)+","+Cijfer("dag",(double)s.dag,0)+","+Cijfer("open",(double)s.open,0)+","+Cijfer("sluit",(double)s.sluit,0)+","+Tekst("status",STATUS[s.status])+","+Cijfer("hoog",s.vast?s.hoog:0,g)+","+Cijfer("laag",s.vast?s.laag:0,g)+","+
      Cijfer("richting",s.richting,0)+","+Cijfer("signaal",(double)s.signaal,0)+","+Cijfer("instap",s.instap,g)+","+Cijfer("stop",s.stop,g)+","+Cijfer("doel",s.doel,g)+","+Cijfer("lots",s.lots,2)+","+Cijfer("risico",s.risico,2)+","+Cijfer("positie",(double)s.positie,0)+","+Tekst("reden",s.reden)+"}";
    paneel+=s.naam+": "+STATUS[s.status]+(s.vast?"  "+Getal(s.laag,g)+" - "+Getal(s.hoog,g):"")+(s.reden!=""?"  ("+s.reden+")":"")+"\n";eerste=false;
  }
  Schrijf(Map("stand-"+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN))+".json"),t+"]}");
  Comment(paneel);
}
int OnInit(){
  sym=Symbool==""?_Symbol:Symbool;
  if(!Proef()&&!AlleenMeekijken&&sym!=_Symbol)return INIT_PARAMETERS_INCORRECT;
  if(!SymbolSelect(sym,true)){Print("TVW-ORB: symbool ",sym," niet gevonden");return INIT_PARAMETERS_INCORRECT;}
  if(RisicoPct<0.01||RisicoPct>1.0||(!Proef()&&RisicoPct>0.90)||MaxTerugvalPct<=0||MaxTerugvalPct>20||DoelWaarde<=0||MaxLots<=0){Print("TVW-ORB: risico 0,01 tot 0,90 (tester 1,00)%, terugval hooguit 20%, doel en lots boven 0");return INIT_PARAMETERS_INCORRECT;}
  const string codes[4]={"AZI","LON","NYK","BRS"},namen[4]={"Azie","Londen","New York","Aandelenopening"},tijden[4]={AzieTijd,LondenTijd,NewYorkTijd,BeursTijd};
  const bool aan[4]={Azie,Londen,NewYork,Beurs};const int zones[4]={0,1,2,2};
  FolderCreate("TvW",FILE_COMMON);FolderCreate("TvW\\orb",FILE_COMMON);
  logBestand=Map("logboek-"+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN))+".txt");
  for(int j=0;j<4;j++){
    S[j].code=codes[j];S[j].naam=namen[j];S[j].zone=zones[j];S[j].aan=aan[j];
    if(!Tijden(tijden[j],S[j].start,S[j].eind)){Print("TVW-ORB: tijd van ",namen[j]," klopt niet. Gebruik bijvoorbeeld 09:00-17:00, op hele kwartieren.");return INIT_PARAMETERS_INCORRECT;}
    long dag=PlaatselijkeDag(S[j].zone,Utc());while(Weekdag(dag)%6==0)dag+=86400;
    ZetDag(S[j],dag);
  }
  ArrayResize(sleutels,0);ArrayResize(besluiten,0);ArrayResize(gemeld,0);laatsteBalk=0;
  if(!Proef())Teruglezen();MeetCommissie();
  wereld="TVW-ORB top "+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN));
  top=!TerugvalOpnieuw&&!Proef()&&GlobalVariableCheck(wereld)?GlobalVariableGet(wereld):AccountInfoDouble(ACCOUNT_EQUITY);
  GlobalVariableSet(wereld,top);
  EventSetTimer(Proef()?60:1);return INIT_SUCCEEDED;
}
void OnDeinit(const int reden){EventKillTimer();Comment("");if(reden==REASON_REMOVE)ObjectsDeleteAll(0,"TVW-ORB ");}
void OnTick(){if(iTime(sym,PERIOD_M15,0)!=laatsteBalk)Ronde();}
void OnTimer(){Ronde();if((!Proef()||MQLInfoInteger(MQL_VISUAL_MODE))&&TimeGMT()!=laatsteStand){laatsteStand=TimeGMT();Stand();}}
