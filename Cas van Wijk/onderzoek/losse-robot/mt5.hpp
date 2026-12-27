// Kleine namaak van MetaTrader 5 met twee markten (goud en bitcoin): klok, candles, rekening, posities en orders. Alleen wat TVW-Plus.mq5 gebruikt.
#pragma once
#include <string>
#include <vector>
#include <cmath>
#include <cfloat>
#include <climits>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <algorithm>
#include <random>
using string=std::string;using datetime=long;using ulong=unsigned long;using uint=unsigned int;using ushort=unsigned short;using ENUM_TIMEFRAMES=int;
#define EMPTY_VALUE DBL_MAX
template<class T>struct Arr{std::vector<T>v;T&operator[](long i){return v.at(i);}const T&operator[](long i)const{return v.at(i);}}; // buiten de rij = fout, net als in MT5
template<class T>int ArrayResize(Arr<T>&a,int n,int=0){a.v.resize(n);return n;}template<class T>int ArraySize(const Arr<T>&a){return(int)a.v.size();}inline void ArraySort(Arr<double>&a){std::sort(a.v.begin(),a.v.end());}
template<class A,class B>auto MathMin(A a,B b){std::common_type_t<A,B>x=a,y=b;return x<y?x:y;}template<class A,class B>auto MathMax(A a,B b){std::common_type_t<A,B>x=a,y=b;return x>y?x:y;}
inline double MathFloor(double x){return floor(x);}inline double MathRound(double x){return round(x);}inline double MathAbs(double x){return fabs(x);}inline double NormalizeDouble(double x,int n){double p=pow(10,n);return round(x*p)/p;}
inline string DoubleToString(double x,int n){char b[64];if(n>4||!(fabs(x)<1e12)){snprintf(b,64,"%.*f",n,x);return b;} // zelf schrijven, want dit gebeurt elke seconde
 static const long P[5]={1,10,100,1000,10000};long v=llround(fabs(x)*P[n]);char*e=b+63,*p=e;const bool min=x<0&&v>0;for(int i=0;i<n||v>0||p==e||(n>0&&i==n);i++){if(n>0&&i==n)*--p='.';*--p=char('0'+v%10);v/=10;}if(min)*--p='-';return string(p,e-p);}inline string IntegerToString(long x){return std::to_string(x);}inline string TimeToString(datetime t){time_t x=t;tm g;gmtime_r(&x,&g);char b[32];strftime(b,32,"%Y.%m.%d %H:%M",&g);return b;}
inline int StringFind(const string&s,const string&z){auto p=s.find(z);return p==string::npos?-1:(int)p;}inline int StringLen(const string&s){return(int)s.size();}inline ushort StringGetCharacter(const string&s,int i){return(unsigned char)s.at(i);}inline string StringSubstr(const string&s,int p,int n=-1){return s.substr(p,n<0?string::npos:n);}
enum{ACCOUNT_TRADE_MODE,ACCOUNT_LOGIN,ACCOUNT_TRADE_ALLOWED,ACCOUNT_TRADE_EXPERT,ACCOUNT_MARGIN_MODE,ACCOUNT_EQUITY,ACCOUNT_BALANCE,ACCOUNT_MARGIN_FREE,TERMINAL_CONNECTED,TERMINAL_TRADE_ALLOWED,TERMINAL_NOTIFICATIONS_ENABLED,MQL_TRADE_ALLOWED,MQL_TESTER,MQL_VISUAL_MODE};
enum{ACCOUNT_COMPANY,ACCOUNT_SERVER};enum{ACCOUNT_TRADE_MODE_DEMO,ACCOUNT_TRADE_MODE_CONTEST,ACCOUNT_TRADE_MODE_REAL};enum{ACCOUNT_MARGIN_MODE_RETAIL_NETTING,ACCOUNT_MARGIN_MODE_EXCHANGE,ACCOUNT_MARGIN_MODE_RETAIL_HEDGING};
enum{SYMBOL_TRADE_TICK_SIZE,SYMBOL_BID,SYMBOL_VOLUME_MIN,SYMBOL_VOLUME_MAX,SYMBOL_VOLUME_STEP,SYMBOL_POINT,SYMBOL_DIGITS,SYMBOL_TRADE_STOPS_LEVEL,SYMBOL_TRADE_MODE};enum{SYMBOL_TRADE_MODE_DISABLED,SYMBOL_TRADE_MODE_FULL=4};
enum{POSITION_MAGIC,POSITION_IDENTIFIER,POSITION_TYPE,POSITION_TIME,POSITION_SL,POSITION_TP,POSITION_VOLUME,POSITION_PRICE_OPEN,POSITION_SWAP};enum{POSITION_TYPE_BUY,POSITION_TYPE_SELL};
enum{DEAL_MAGIC,DEAL_ENTRY,DEAL_POSITION_ID,DEAL_TIME,DEAL_TYPE,DEAL_PROFIT,DEAL_SWAP,DEAL_COMMISSION,DEAL_FEE,DEAL_VOLUME,DEAL_PRICE,DEAL_SL,DEAL_REASON};enum{DEAL_ENTRY_IN,DEAL_ENTRY_OUT};enum{DEAL_REASON_EXPERT=3,DEAL_REASON_SL};enum{DEAL_TYPE_BUY,DEAL_TYPE_SELL,DEAL_TYPE_BALANCE,DEAL_TYPE_CREDIT};
enum{ORDER_TYPE_BUY,ORDER_TYPE_SELL};enum{TRADE_RETCODE_REJECT=10006,TRADE_RETCODE_PLACED=10008,TRADE_RETCODE_DONE,TRADE_RETCODE_DONE_PARTIAL,TRADE_RETCODE_INVALID_STOPS=10016,TRADE_RETCODE_NO_MONEY=10019};enum{PERIOD_M15=15,PERIOD_H1=60};enum{INIT_SUCCEEDED,INIT_FAILED,INIT_PARAMETERS_INCORRECT};
struct MqlTick{datetime time=0;double bid=0,ask=0;};struct MqlRates{datetime time;double open,high,low,close;long tick_volume;int spread;long real_volume;};
struct Positie{long id;int m,type;double lots,in,sl,tp,swap;ulong magic;datetime t;};struct Deal{long id;int m,entry,type;datetime t;double price,sl,lots,profit,swap,com;ulong magic;char reden;}; // reden: i in, s stop, t doel, r robot, x iets anders
struct Bron{string naam;std::vector<MqlRates>H,M;double maat;std::vector<MqlRates>K;}; // maat = contractgrootte van 1 lot, K = 5-minutencandles
inline Bron bron[2]={{"XAUUSD",{},{},100,{}},{"BTCUSD",{},{},1,{}}};
struct Sim{long nu=0;MqlTick q[2];long ih[2]={-1,-1},im[2]={-1,-1};double saldo=0,slip=.00006,sluitSlip=0,toeslag=0,comUit=0,spreadBp[2]={1.45,.5},comBp[2]={.14,6.5},rente[2][2]={{1.7e-4,.5e-4},{8.3e-4,8.3e-4}};std::vector<Positie>P;std::vector<Deal>D;long volgend=1;
 int leeg=0,laat=0,traag=0,grafiek=1,modus=ACCOUNT_TRADE_MODE_DEMO,marge=ACCOUNT_MARGIN_MODE_RETAIL_HEDGING,algo=1,verbonden=1,tester=0,wachtend=0,verberg=0,meld=0;long login=5001,klok=0,geweigerd=0;double weiger=0;std::mt19937 kans{1};int gekozen=-1;std::vector<string>log;bool praat=false;string paneel,firma="Nagebootst";
 // Marge (ronde 135): hef = hefboom per markt, 0 = geen margecontrole. Alle trades tellen op, ook tegengestelde.
 double hef[2]={0,0},drukst=0,niveau=1e9;long krap=0,gedwongen=0;double marge_()const{double x=0;for(auto&p:P)if(hef[p.m]>0)x+=p.lots*bron[p.m].maat*p.in/hef[p.m];return x;}
 double extra=0;double open()const{double x=extra;for(auto&p:P)x+=(p.type==0?q[p.m].bid-p.in:p.in-q[p.m].ask)*p.lots*bron[p.m].maat+p.swap;return x;}
 // comUit = deel van de commissie dat de broker pas bij het sluiten rekent, sluitSlip = glijden als de robot zelf sluit, toeslag = deel van winst en verlies dat FTMO rekent op een rekening die niet in dollars is (ronde 137)
 void sluit(size_t i,double prijs,ulong magic,char reden){Positie p=P[i];double w=(p.type==0?prijs-p.in:p.in-prijs)*p.lots*bron[p.m].maat,k=-prijs*comBp[p.m]*1e-4*comUit*p.lots*bron[p.m].maat;w-=fabs(w)*toeslag;saldo+=w+p.swap+k;D.push_back({p.id,p.m,DEAL_ENTRY_OUT,1-p.type,nu+klok,prijs,p.sl,p.lots,w,p.swap,k,magic,reden});P.erase(P.begin()+i);}
 // Stops en doelen bij de broker. gat = de koers sprong (eerste tick van een candle), anders ging hij er rustig doorheen.
 void stops(int m,bool gat){for(size_t i=P.size();i-->0;){auto&p=P[i];if(p.m!=m)continue;const double b=q[m].bid,a=q[m].ask;if(p.type==0){if(p.sl>0&&b<=p.sl)sluit(i,(gat?b:p.sl)*(1-slip),p.magic,'s');else if(p.tp>0&&b>=p.tp)sluit(i,p.tp,p.magic,'t');}else{if(p.sl>0&&a>=p.sl)sluit(i,(gat?a:p.sl)*(1+slip),p.magic,'s');else if(p.tp>0&&a<=p.tp)sluit(i,p.tp,p.magic,'t');}}}
 bool nee(){if(weiger>0&&std::uniform_real_distribution<>(0,1)(kans)<weiger){geweigerd++;return true;}return false;}
 // Gedwongen sluiten (ronde 146): zakt het vermogen onder de helft van de gebruikte marge, dan sluit de broker steeds de trade met het grootste verlies.
 void dwang(){if(hef[0]<=0&&hef[1]<=0)return;for(;;){const double mg=marge_();if(mg<=0)return;const double x=(saldo+open())/mg;niveau=std::min(niveau,x);if(x>=.5)return;size_t k=0;double e=1e18;for(size_t i=0;i<P.size();i++){auto&p=P[i];const double r=(p.type==0?q[p.m].bid-p.in:p.in-q[p.m].ask)*p.lots*bron[p.m].maat+p.swap;if(r<e){e=r;k=i;}}auto&p=P[k];gedwongen++;sluit(k,p.type==0?q[p.m].bid:q[p.m].ask,p.magic,'x');}}
}sim;
long zomer(long utc);inline datetime TimeTradeServer(){return sim.nu+sim.klok;}inline datetime TimeGMT(){return sim.tester?TimeTradeServer():sim.nu-(zomer(sim.nu-7200)?3:2)*3600;}
inline int welk(const string&s){return s==bron[1].naam;}
inline string AccountInfoString(int p){return p==ACCOUNT_COMPANY?sim.firma:"Server-1";}inline long AccountInfoInteger(int p){return p==ACCOUNT_LOGIN?sim.login:p==ACCOUNT_TRADE_MODE?sim.modus:p==ACCOUNT_MARGIN_MODE?sim.marge:1;}inline double AccountInfoDouble(int p){if(sim.leeg>0)return 0;return sim.saldo+(p==ACCOUNT_BALANCE?0:sim.open())-(p==ACCOUNT_MARGIN_FREE?sim.marge_():0);}
inline long TerminalInfoInteger(int p){return p==TERMINAL_TRADE_ALLOWED?sim.algo:p==TERMINAL_CONNECTED?sim.verbonden:sim.meld;}inline long MQLInfoInteger(int p){return p==MQL_TESTER?sim.tester:p==MQL_VISUAL_MODE?0:sim.algo;}
inline double SymbolInfoDouble(const string&s,int p){return p==SYMBOL_VOLUME_MAX?1e9:p==SYMBOL_BID?sim.q[welk(s)].bid:.01;}inline long SymbolInfoInteger(const string&,int p){return p==SYMBOL_DIGITS?2:p==SYMBOL_TRADE_MODE?SYMBOL_TRADE_MODE_FULL:0;}
inline bool SymbolInfoTick(const string&s,MqlTick&q){q=sim.q[welk(s)];q.time+=sim.klok;return q.bid>0;}inline bool SymbolSelect(const string&s,bool){return s==bron[0].naam||s==bron[1].naam;}inline int SymbolsTotal(bool){return 5;}
inline string SymbolName(int i,bool){const string L[5]={"EURUSD","XAUUSD100","BTCUSDT",bron[0].naam,bron[1].naam};return L[i];}
inline bool OrderCalcProfit(int t,const string&s,double lots,double in,double uit,double&w){w=(t==0?uit-in:in-uit)*lots*bron[welk(s)].maat;return true;}
inline bool OrderCalcMargin(int,const string&s,double lots,double prijs,double&w){const int m=welk(s);w=sim.hef[m]>0?lots*bron[m].maat*prijs/sim.hef[m]:0;return true;}
inline datetime iTime(const string&s,int tf,int){int m=welk(s);if(tf==PERIOD_M15)return sim.im[m]<0?0:bron[m].M[sim.im[m]].time+sim.klok;return sim.ih[m]<0?0:bron[m].H[sim.ih[m]].time+sim.klok;}
inline int CopyRates(const string&s,int tf,int,int n,Arr<MqlRates>&r){int m=welk(s);auto&B=tf==PERIOD_H1?bron[m].H:bron[m].M;long e=tf==PERIOD_H1?sim.ih[m]:sim.im[m];if(e<0)return -1;long a=std::max(0L,e-n);r.v.assign(B.begin()+a,B.begin()+e);if(sim.klok)for(auto&x:r.v)x.time+=sim.klok;return(int)(e-a);}
inline int PositionsTotal(){return std::max(0,(int)sim.P.size()-(sim.laat>0));}inline int OrdersTotal(){return sim.wachtend;}inline ulong PositionGetTicket(int i){if(i<0||i>=(int)sim.P.size())return 0;sim.gekozen=i;return sim.P[i].id;}
inline long PositionGetInteger(int p){auto&x=sim.P.at(sim.gekozen);return p==POSITION_MAGIC?(long)x.magic:p==POSITION_TYPE?x.type:p==POSITION_TIME?x.t:x.id;}inline double PositionGetDouble(int p){auto&x=sim.P.at(sim.gekozen);return p==POSITION_SL?x.sl:p==POSITION_TP?x.tp:p==POSITION_VOLUME?x.lots:p==POSITION_SWAP?x.swap:x.in;}
inline bool HistorySelect(datetime,datetime){return true;}inline int HistoryDealsTotal(){return std::max(0,(int)sim.D.size()-std::max(sim.verberg,(int)(sim.laat>0)));}inline ulong HistoryDealGetTicket(int i){return i<0||i>=HistoryDealsTotal()?0:i+1;} // verberg = zoveel laatste boekingen zijn nog niet binnen
inline long HistoryDealGetInteger(ulong t,int p){auto&d=sim.D.at(t-1);return p==DEAL_MAGIC?(long)d.magic:p==DEAL_ENTRY?d.entry:p==DEAL_POSITION_ID?d.id:p==DEAL_TIME?d.t:p==DEAL_REASON?(d.reden=='s'?DEAL_REASON_SL:DEAL_REASON_EXPERT):d.type;}
inline double HistoryDealGetDouble(ulong t,int p){auto&d=sim.D.at(t-1);return p==DEAL_PROFIT?d.profit:p==DEAL_COMMISSION?d.com:p==DEAL_SWAP?d.swap:p==DEAL_VOLUME?d.lots:p==DEAL_PRICE?d.price:p==DEAL_SL?d.sl:0;}
// Orders. Trends (magic 0 en 2 vanaf de basis) krijgen glijden zoals een stoporder in de motor, Azië en het sluiten door de robot niet: gelijk aan o2/engP.cjs.
void fout(const string&s);struct CTrade{ulong magic=0;uint code=0;void SetExpertMagicNumber(ulong m){magic=m;}void SetDeviationInPoints(ulong){}void SetTypeFillingBySymbol(const string&){}
 bool open(int d,double lots,const string&s,double sl,double tp){const int m=welk(s);if(sim.leeg>0)fout("order zonder saldo");if(!sim.algo||sim.nee()){code=TRADE_RETCODE_REJECT;return false;}if(sl<=0||(d==0?sl>=sim.q[m].bid:sl<=sim.q[m].ask)){code=TRADE_RETCODE_INVALID_STOPS;return false;}
  if(sim.hef[m]>0){const double eq=sim.saldo+sim.open(),nodig=sim.marge_()+lots*bron[m].maat*sim.q[m].ask/sim.hef[m];if(nodig>eq){sim.krap++;code=TRADE_RETCODE_NO_MONEY;return false;}sim.drukst=std::max(sim.drukst,nodig/eq);}
  const double g=magic%10==1?0:sim.slip,p=d==0?sim.q[m].ask*(1+g):sim.q[m].bid*(1-g),k=-p*sim.comBp[m]*1e-4*(1-sim.comUit)*lots*bron[m].maat;const long id=sim.volgend++;sim.saldo+=k;sim.P.push_back({id,m,d,lots,p,sl,tp,0,magic,TimeTradeServer()});sim.D.push_back({id,m,DEAL_ENTRY_IN,d,TimeTradeServer(),p,sl,lots,0,0,k,magic,'i'});sim.laat=sim.traag;code=TRADE_RETCODE_DONE;return true;}
 bool Buy(double l,const string&s,double,double sl,double tp,const string&){return open(0,l,s,sl,tp);}bool Sell(double l,const string&s,double,double sl,double tp,const string&){return open(1,l,s,sl,tp);}
 bool PositionClose(ulong t){if(!sim.algo||sim.nee()){code=TRADE_RETCODE_REJECT;return false;}for(size_t i=0;i<sim.P.size();i++)if((ulong)sim.P[i].id==t){auto&p=sim.P[i];sim.sluit(i,p.type==0?sim.q[p.m].bid*(1-sim.sluitSlip):sim.q[p.m].ask*(1+sim.sluitSlip),magic,'r');code=TRADE_RETCODE_DONE;return true;}code=TRADE_RETCODE_REJECT;return false;}
 bool PositionModify(ulong t,double sl,double tp){if(!sim.algo||sim.nee()){code=TRADE_RETCODE_REJECT;return false;}for(auto&p:sim.P)if((ulong)p.id==t){if(p.type==0?sl>=sim.q[p.m].bid:sl<=sim.q[p.m].ask){code=TRADE_RETCODE_INVALID_STOPS;return false;}p.sl=sl;p.tp=tp;code=TRADE_RETCODE_DONE;return true;}code=TRADE_RETCODE_REJECT;return false;}
 uint ResultRetcode(){return code;}string ResultRetcodeDescription(){return "code "+std::to_string(code);}};
inline string plak(const string&s){return s;}inline string plak(const char*s){return s;}template<class T>string plak(T x){return std::to_string(x);}
template<class...A>void Print(const A&...a){if(!sim.praat)return;sim.log.push_back((TimeToString(TimeTradeServer())+" "+...+plak(a)));}template<class...A>void Comment(const A&...a){if(sim.praat)sim.paneel=(string()+...+plak(a));}
std::vector<long>post; // regels van MT5: hoogstens 255 tekens, 2 per seconde en 10 per minuut
inline bool SendNotification(const string&s){const long t=sim.nu;long n=0;for(long x:post)n+=x>t-60;if(s.size()>255||n>=10||(post.size()&&post.back()==t))fout("bericht buiten de grenzen van MT5");post.push_back(t);if(sim.praat)sim.log.push_back(TimeToString(t)+" BERICHT "+s);return true;}inline bool EventSetTimer(int){return true;}inline void EventKillTimer(){}
// Globale variabelen van MT5, gedeeld door alle grafieken
#include <map>
std::map<string,double>wereld;inline bool GlobalVariableCheck(const string&s){return wereld.count(s)>0;}inline double GlobalVariableGet(const string&s){auto p=wereld.find(s);return p==wereld.end()?0:p->second;}inline datetime GlobalVariableSet(const string&s,double x){wereld[s]=x;return sim.nu;}inline bool GlobalVariableTemp(const string&s){return wereld.emplace(s,0).second;}
inline bool GlobalVariableSetOnCondition(const string&s,double x,double was){auto p=wereld.find(s);if(p==wereld.end()||p->second!=was)return false;p->second=x;return true;}inline long ChartID(){return 132912345678901230L+sim.grafiek;}inline datetime TimeLocal(){return sim.nu;}
inline string _Symbol="XAUUSD";
// Nieuwsagenda (ronde 136). nieuws = echte tijden in servertijd, agendaWerkt = kans dat lezen lukt (0 = nooit). Even nummers zijn groot nieuws, oneven nummers klein nieuws dat de robot moet overslaan.
struct MqlCalendarValue{ulong event_id=0;datetime time=0;};struct MqlCalendarEvent{string event_code;};inline std::vector<long>nieuws;inline double agendaWerkt=1;
inline int CalendarValueHistory(Arr<MqlCalendarValue>&v,datetime a,datetime b,const string&){v.v.clear();if(agendaWerkt<1&&std::uniform_real_distribution<>(0,1)(sim.kans)>=agendaWerkt)return -1;for(auto p=std::lower_bound(nieuws.begin(),nieuws.end(),a-sim.klok);p!=nieuws.end()&&*p<=b-sim.klok;p++)v.v.push_back({ulong(2*(p-nieuws.begin())),*p+sim.klok});for(long d=a/86400;d<=b/86400;d++)v.v.push_back({ulong(2*d+1),d*86400+17*3600});return(int)v.v.size();}
inline bool CalendarEventById(ulong id,MqlCalendarEvent&e){const char*L[5]={"nonfarm-payrolls","consumer-price-index-yy","gross-domestic-product-qq","fed-interest-rate-decision","fomc-minutes"};e.event_code=id%2?"ism-manufacturing-pmi":L[id/2%5];return true;}
