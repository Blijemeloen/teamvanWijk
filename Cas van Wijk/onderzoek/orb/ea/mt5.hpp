// Kleine namaak van MetaTrader 5: klok, koersen, rekening, posities, orders en bestanden. Alleen wat TVW-ORB.mq5 gebruikt.
#pragma once
#include <string>
#include <vector>
#include <map>
#include <cmath>
#include <cfloat>
#include <cstdio>
#include <ctime>
#include <algorithm>
#include <sys/stat.h>
using string=std::string;using datetime=long;using ulong=unsigned long;using uint=unsigned int;
#define EMPTY_VALUE DBL_MAX
template<class T>struct Arr{std::vector<T>v;T&operator[](long i){return v.at(i);}const T&operator[](long i)const{return v.at(i);}};
template<class T>int ArrayResize(Arr<T>&a,int n){a.v.resize(n);return n;}template<class T>int ArraySize(const Arr<T>&a){return(int)a.v.size();}
template<class T,size_t N>void ArrayInitialize(T(&a)[N],T x){for(auto&y:a)y=x;}template<size_t N>void ArrayInitialize(double(&a)[N],int x){for(auto&y:a)y=x;}
template<class A,class B>auto MathMin(A a,B b){std::common_type_t<A,B>x=a,y=b;return x<y?x:y;}template<class A,class B>auto MathMax(A a,B b){std::common_type_t<A,B>x=a,y=b;return x>y?x:y;}
inline double MathFloor(double x){return floor(x);}inline double MathRound(double x){return round(x);}inline double MathAbs(double x){return fabs(x);}inline bool MathIsValidNumber(double x){return std::isfinite(x);}
inline double NormalizeDouble(double x,int n){double p=pow(10,n);return round(x*p)/p;}
inline string DoubleToString(double x,int n){char b[64];snprintf(b,64,"%.*f",n,x);return b;}inline string IntegerToString(long x){return std::to_string(x);}
inline double StringToDouble(const string&s){return atof(s.c_str());}inline long StringToInteger(const string&s){return atol(s.c_str());}inline int StringFind(const string&s,const string&z,int v=0){auto p=s.find(z,v);return p==string::npos?-1:(int)p;}
inline string StringSubstr(const string&s,int p,int n=-1){return s.substr(p,n<0?string::npos:n);}inline int StringReplace(string&s,const string&a,const string&b){int n=0;for(size_t p=0;(p=s.find(a,p))!=string::npos;p+=b.size(),n++)s.replace(p,a.size(),b);return n;}
inline int StringSplit(const string&s,char c,Arr<string>&r){r.v.clear();if(s.empty())return 0;size_t p=0,q;while((q=s.find(c,p))!=string::npos){r.v.push_back(s.substr(p,q-p));p=q+1;}r.v.push_back(s.substr(p));return(int)r.v.size();}
struct MqlDateTime{int year,mon,day,hour,min,sec,day_of_week,day_of_year;};inline void TimeToStruct(datetime t,MqlDateTime&d){time_t x=t;tm g;gmtime_r(&x,&g);d={g.tm_year+1900,g.tm_mon+1,g.tm_mday,g.tm_hour,g.tm_min,g.tm_sec,g.tm_wday,g.tm_yday};}
enum{ACCOUNT_TRADE_MODE,ACCOUNT_LOGIN,ACCOUNT_TRADE_ALLOWED,ACCOUNT_TRADE_EXPERT,ACCOUNT_MARGIN_MODE,ACCOUNT_EQUITY,ACCOUNT_BALANCE,ACCOUNT_CURRENCY,TERMINAL_CONNECTED,TERMINAL_TRADE_ALLOWED,MQL_TRADE_ALLOWED,MQL_TESTER,MQL_VISUAL_MODE};
enum{ACCOUNT_TRADE_MODE_DEMO,ACCOUNT_TRADE_MODE_CONTEST,ACCOUNT_TRADE_MODE_REAL};enum{ACCOUNT_MARGIN_MODE_RETAIL_NETTING,ACCOUNT_MARGIN_MODE_EXCHANGE,ACCOUNT_MARGIN_MODE_RETAIL_HEDGING};
enum{SYMBOL_TRADE_TICK_SIZE,SYMBOL_TRADE_TICK_VALUE_LOSS,SYMBOL_BID,SYMBOL_VOLUME_MIN,SYMBOL_VOLUME_MAX,SYMBOL_VOLUME_STEP,SYMBOL_POINT,SYMBOL_TRADE_CONTRACT_SIZE,SYMBOL_DIGITS,SYMBOL_TRADE_STOPS_LEVEL,SYMBOL_SELECT};
enum{POSITION_MAGIC,POSITION_SYMBOL,POSITION_COMMENT,POSITION_IDENTIFIER,POSITION_TYPE,POSITION_SL,POSITION_VOLUME,POSITION_PRICE_CURRENT};enum{POSITION_TYPE_BUY,POSITION_TYPE_SELL};enum{DEAL_MAGIC,DEAL_ENTRY,DEAL_COMMENT,DEAL_POSITION_ID,DEAL_TIME,DEAL_REASON,DEAL_TYPE,DEAL_PROFIT,DEAL_SWAP,DEAL_COMMISSION,DEAL_FEE,DEAL_SYMBOL,DEAL_VOLUME,DEAL_PRICE};
enum{DEAL_ENTRY_IN,DEAL_ENTRY_OUT};enum{DEAL_TYPE_BUY,DEAL_TYPE_SELL,DEAL_TYPE_BALANCE};enum{DEAL_REASON_CLIENT,DEAL_REASON_EXPERT=3,DEAL_REASON_SL,DEAL_REASON_TP};
enum{ORDER_TYPE_BUY,ORDER_TYPE_SELL};enum{TRADE_RETCODE_PLACED=10008,TRADE_RETCODE_DONE,TRADE_RETCODE_DONE_PARTIAL};enum{PERIOD_M15=15};enum{INIT_SUCCEEDED,INIT_PARAMETERS_INCORRECT};enum{CALENDAR_IMPORTANCE_HIGH=3};
enum{OBJ_TREND,OBJPROP_COLOR,OBJPROP_WIDTH,OBJPROP_RAY_RIGHT,OBJPROP_SELECTABLE,OBJPROP_BACK,clrDodgerBlue,REASON_REMOVE};
enum{FILE_READ=1,FILE_WRITE=2,FILE_ANSI=4,FILE_TXT=8,FILE_COMMON=16,FILE_SHARE_READ=32,FILE_SHARE_WRITE=64,FILE_REWRITE=128};enum{CP_UTF8,INVALID_HANDLE=-1};
struct MqlTick{datetime time=0;double bid=0,ask=0;};struct MqlRates{datetime time;double open,high,low,close;long tick_volume;int spread;long real_volume;};struct MqlCalendarValue{ulong event_id;};struct MqlCalendarEvent{int importance;};
struct Positie{long id;int type;double lots,in,sl,tp;string comment;ulong magic;datetime t;};struct Deal{long id;int entry,type,reason;datetime t;double price,lots,profit,com;ulong magic;string comment;};
// ---- toestand van de namaakbroker
struct Sim{long ms=0;MqlTick q;int digits=2;double balans=1e8,slip=.00002,com=.00003,maat=100;std::vector<MqlRates>M;std::vector<Positie>P;std::vector<Deal>D;size_t van=0,tot=0;long volgend=1;string map=".";int modus=ACCOUNT_TRADE_MODE_DEMO,marge=ACCOUNT_MARGIN_MODE_RETAIL_HEDGING,algo=1,nieuws=0,gekozen=-1,tester=0;long login=5001;long fout=0;std::map<string,double>G;std::map<string,int>lijnen;string paneel;
 double open()const{double x=0;for(auto&p:P)x+=(p.type==0?q.bid-p.in:p.in-q.ask)*p.lots*maat;return x;}
 void sluit(size_t i,double prijs,int reden){Positie p=P[i];double w=(p.type==0?prijs-p.in:p.in-prijs)*p.lots*maat;balans+=w;D.push_back({p.id,DEAL_ENTRY_OUT,1-p.type,reden,q.time,prijs,p.lots,w,0,reden==DEAL_REASON_EXPERT?p.magic:0,reden==DEAL_REASON_SL?"[sl]":reden==DEAL_REASON_TP?"[tp]":"",});P.erase(P.begin()+i);}
 void stops(){for(size_t i=P.size();i-->0;){auto&p=P[i];if(p.type==0){if(q.bid<=p.sl)sluit(i,q.bid*(1-slip),DEAL_REASON_SL);else if(q.bid>=p.tp)sluit(i,p.tp,DEAL_REASON_TP);}else{if(q.ask>=p.sl)sluit(i,q.ask*(1+slip),DEAL_REASON_SL);else if(q.ask<=p.tp)sluit(i,p.tp,DEAL_REASON_TP);}}}
}sim;
long serverVerschil(long utc);inline datetime TimeTradeServer(){return sim.ms/1000+serverVerschil(sim.ms/1000);}inline datetime TimeGMT(){return sim.tester?TimeTradeServer():sim.ms/1000;} // in de Strategietester is TimeGMT gelijk aan de servertijd
inline long AccountInfoInteger(int p){return p==ACCOUNT_LOGIN?sim.login:p==ACCOUNT_TRADE_MODE?sim.modus:p==ACCOUNT_MARGIN_MODE?sim.marge:1;}inline double AccountInfoDouble(int p){return sim.balans+(p==ACCOUNT_EQUITY?sim.open():0);}inline string AccountInfoString(int){return "USD";}
inline long TerminalInfoInteger(int p){return p==TERMINAL_TRADE_ALLOWED?sim.algo:1;}inline long MQLInfoInteger(int p){return p==MQL_TESTER?sim.tester:p==MQL_VISUAL_MODE?0:sim.algo;}
inline double SymbolInfoDouble(const string&,int p){const double tick=sim.digits==3?.001:.01;switch(p){case SYMBOL_TRADE_TICK_SIZE:case SYMBOL_POINT:return tick;case SYMBOL_VOLUME_MIN:case SYMBOL_VOLUME_STEP:return .01;case SYMBOL_TRADE_TICK_VALUE_LOSS:return tick*sim.maat;case SYMBOL_BID:return sim.q.bid;case SYMBOL_VOLUME_MAX:return 1000;case SYMBOL_TRADE_CONTRACT_SIZE:return sim.maat;}return 0;}
inline long SymbolInfoInteger(const string&,int p){return p==SYMBOL_DIGITS?sim.digits:p==SYMBOL_SELECT?1:0;}inline bool SymbolInfoTick(const string&,MqlTick&q){q=sim.q;return q.bid>0;}inline bool SymbolSelect(const string&,bool){return true;}
inline bool OrderCalcProfit(int t,const string&,double lots,double in,double uit,double&w){w=(t==0?uit-in:in-uit)*lots*sim.maat;return true;}
inline datetime iTime(const string&,int,int){return sim.q.time?sim.q.time-sim.q.time%900:0;}
inline int CopyRates(const string&,int,int,int n,Arr<MqlRates>&r){n=std::min(n,(int)sim.M.size());r.v.assign(sim.M.end()-n,sim.M.end());return n;}
inline int PositionsTotal(){return(int)sim.P.size();}inline int OrdersTotal(){return 0;}inline ulong PositionGetTicket(int i){if(i<0||i>=(int)sim.P.size())return 0;sim.gekozen=i;return sim.P[i].id;}inline bool PositionSelect(const string&){return !sim.P.empty();}
inline long PositionGetInteger(int p){auto&x=sim.P.at(sim.gekozen);return p==POSITION_MAGIC?(long)x.magic:p==POSITION_TYPE?x.type:x.id;}inline double PositionGetDouble(int p){auto&x=sim.P.at(sim.gekozen);return p==POSITION_SL?x.sl:p==POSITION_VOLUME?x.lots:x.type==0?sim.q.bid:sim.q.ask;}inline string PositionGetString(int p){return p==POSITION_SYMBOL?"XAUUSD":sim.P.at(sim.gekozen).comment;}
inline bool HistorySelect(datetime a,datetime b){auto v=[&](datetime t){return std::lower_bound(sim.D.begin(),sim.D.end(),t,[](const Deal&d,datetime x){return d.t<x;})-sim.D.begin();};sim.van=v(a);sim.tot=v(b+1);return true;}
inline int HistoryDealsTotal(){return(int)(sim.tot-sim.van);}inline ulong HistoryDealGetTicket(int i){return i<0||i>=HistoryDealsTotal()?0:sim.van+i+1;}inline Deal&deal(ulong t){return sim.D.at(t-1);}
inline long HistoryDealGetInteger(ulong t,int p){auto&d=deal(t);switch(p){case DEAL_MAGIC:return d.magic;case DEAL_ENTRY:return d.entry;case DEAL_POSITION_ID:return d.id;case DEAL_TIME:return d.t;case DEAL_REASON:return d.reason;case DEAL_TYPE:return d.type;}return 0;}
inline double HistoryDealGetDouble(ulong t,int p){auto&d=deal(t);return p==DEAL_PROFIT?d.profit:p==DEAL_COMMISSION?d.com:p==DEAL_VOLUME?d.lots:p==DEAL_PRICE?d.price:0;}inline string HistoryDealGetString(ulong t,int p){return p==DEAL_SYMBOL?"XAUUSD":deal(t).comment;}
inline int CalendarValueHistory(Arr<MqlCalendarValue>&v,datetime,datetime,const char*,const string&){v.v.assign(sim.nieuws,{1});return sim.nieuws;}inline bool CalendarEventById(ulong,MqlCalendarEvent&e){e.importance=3;return true;}
struct CTrade{ulong magic=0;uint code=0;double prijs=0,vol=0;void SetExpertMagicNumber(ulong m){magic=m;}void SetDeviationInPoints(uint){}void SetTypeFillingBySymbol(const string&){}
 bool open(int d,double lots,double sl,double tp,const string&c){if(!sim.algo||sl<=0||tp<=0){code=10017;return false;}double p=d==0?sim.q.ask*(1+sim.slip):sim.q.bid*(1-sim.slip),k=-p*sim.com*lots*sim.maat;long id=sim.volgend++;sim.balans+=k;sim.P.push_back({id,d,lots,p,sl,tp,c,magic,sim.q.time});sim.D.push_back({id,DEAL_ENTRY_IN,d,DEAL_REASON_EXPERT,sim.q.time,p,lots,0,k,magic,c});code=TRADE_RETCODE_DONE;prijs=p;vol=lots;return true;}
 bool Buy(double l,const string&,double,double sl,double tp,const string&c){return open(0,l,sl,tp,c);}bool Sell(double l,const string&,double,double sl,double tp,const string&c){return open(1,l,sl,tp,c);}
 bool PositionClose(ulong t){for(size_t i=0;i<sim.P.size();i++)if((ulong)sim.P[i].id==t){auto&p=sim.P[i];sim.sluit(i,p.type==0?sim.q.bid*(1-sim.slip):sim.q.ask*(1+sim.slip),DEAL_REASON_EXPERT);return true;}return false;}
 uint ResultRetcode(){return code;}double ResultPrice(){return prijs;}double ResultVolume(){return vol;}string ResultRetcodeDescription(){return "geweigerd "+std::to_string(code);}};
// ---- bestanden, schermobjecten en terminalvariabelen
struct Bestand{FILE*f;};inline std::vector<Bestand>&open_(){static std::vector<Bestand>b;return b;}inline string pad(string s){StringReplace(s,"\\","/");return sim.map+"/"+s;}
inline int FileOpen(const string&n,int f,int,int){string p=pad(n);FILE*x=(f&FILE_WRITE)?((f&FILE_READ)?(fopen(p.c_str(),"r+")?:fopen(p.c_str(),"w+")):fopen(p.c_str(),"w")):fopen(p.c_str(),"r");if(!x)return INVALID_HANDLE;open_().push_back({x});return(int)open_().size()-1;}
inline void FileClose(int h){fclose(open_()[h].f);open_()[h].f=nullptr;while(!open_().empty()&&!open_().back().f)open_().pop_back();}inline void FileFlush(int){}inline bool FileSeek(int h,long p,int w){return fseek(open_()[h].f,p,w)==0;}inline uint FileWriteString(int h,const string&s){return(uint)fwrite(s.data(),1,s.size(),open_()[h].f);}
inline bool FileIsEnding(int h){FILE*f=open_()[h].f;int c=fgetc(f);if(c==EOF)return true;ungetc(c,f);return false;}inline string FileReadString(int h){string s;int c;while((c=fgetc(open_()[h].f))!=EOF&&c!='\n')if(c!='\r')s+=(char)c;return s;}
// STANDLOG=<bestand>: bewaart elke zoveelste stand (STANDELK, standaard 600 seconden) voor de vergelijking met het kantoor.
inline void standlog(const string&van,const string&naar){static const char*f=getenv("STANDLOG");static const int elk=getenv("STANDELK")?atoi(getenv("STANDELK")):600;static long n=0;if(!f||naar.find("stand-")==string::npos||n++%elk)return;
 FILE*x=fopen(pad(van).c_str(),"r"),*y=fopen(f,"a");if(x&&y){int c;while((c=fgetc(x))!=EOF)if(c!='\r'&&c!='\n')fputc(c,y);fputc('\n',y);}if(x)fclose(x);if(y)fclose(y);}
inline bool FileMove(const string&a,int,const string&b,int){standlog(a,b);return rename(pad(a).c_str(),pad(b).c_str())==0;}inline bool FileIsExist(const string&n,int){struct stat s;return stat(pad(n).c_str(),&s)==0;}inline bool FolderCreate(const string&n,int){mkdir(pad(n).c_str(),0755);return true;}
inline bool ObjectCreate(long,const string&n,int,int,datetime,double p,datetime,double){sim.lijnen[n]++;return p>0;}inline int ObjectFind(long,const string&n){return sim.lijnen.count(n)?0:-1;}inline void ObjectSetInteger(long,const string&,int,long){}inline void ObjectsDeleteAll(long,const string&){sim.lijnen.clear();}
inline bool GlobalVariableCheck(const string&n){return sim.G.count(n);}inline double GlobalVariableGet(const string&n){return sim.G[n];}inline void GlobalVariableSet(const string&n,double x){sim.G[n]=x;}inline void EventSetTimer(int){}inline void EventKillTimer(){}inline int GetLastError(){return 0;}inline void Comment(const string&s){sim.paneel=s;}
template<class...A>void Print(const A&...){}
const string _Symbol="XAUUSD";
