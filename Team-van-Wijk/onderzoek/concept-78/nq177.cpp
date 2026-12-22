// Concept 177. NQU6, 24 Aug 2026. All prices in quarter-point ticks.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
#include <string>
using namespace std;
using I=long long;
constexpr I sec=1000000000LL,openNY=1787578200LL*sec,bar=10*sec;
constexpr int countBars=2340;
struct Order{char side;int price,size;};
struct Book{
 unordered_map<I,Order> orders;
 map<int,int> bids,asks;
 int unknown=0;
 void change(Order o,int n){
  auto& levels=o.side=='B'?bids:asks;
  int& v=levels[o.price];v+=n;assert(v>=0);
  if(!v)levels.erase(o.price);
 }
 void event(char a,char side,int p,int size,I id){
  if(a=='R'){orders.clear();bids.clear();asks.clear();return;}
  auto it=orders.find(id);
  if(a=='A'||a=='M'){
   assert(side=='A'||side=='B');
   if(it!=orders.end())change(it->second,-it->second.size);
   orders[id]={side,p,size};change(orders[id],size);
  }else if(a=='C'||a=='F'){
   if(it==orders.end()){unknown++;return;}
   auto& o=it->second;
   int reduce=min(size,o.size);change(o,-reduce);o.size-=reduce;
   if(!o.size)orders.erase(it);
  }
 }
 int bid()const{return bids.empty()?0:bids.rbegin()->first;}
 int ask()const{return asks.empty()?0:asks.begin()->first;}
 bool valid()const{return bid()>0&&ask()>bid();}
 bool at(int p)const{return p==bid()||p==ask();}
};
struct Bar{
 int low=10000000,high=0,last=0,volume=0,delta=0;
 void add(int p,char s,int z){
  low=min(low,p);high=max(high,p);last=p;
  volume+=z;delta+=(s=='B'?z:s=='A'?-z:0);
 }
};
Bar bars[countBars];
struct Sim{
 int filter,ms,dir=0,stop=0,target=0,entry=0;
 I due=0,expire=0;
 int n=0,wins=0,tps=0,sls=0,times=0,skip=0,total=0,spread=0;
 double R=0,peak=0,dd=0;
 void signal(int j,int d,int edge,bool flip,bool active){
  if(dir|| (filter&& !flip)||(filter==2&&!active))return;
  dir=d;stop=edge-d;due=openNY+j*bar+ms*1000000LL;
 }
 void tick(I t,int bid,int ask){
  if(!dir||t<due)return;
  if(!entry){
   int p=dir>0?ask:bid, risk=dir*(p-stop);
   if(t-due>sec||risk<=ask-bid){dir=0;skip++;return;}
   entry=p;spread+=ask-bid;
   target=p+dir*((3*risk+1)/2);expire=t+60*sec;
  }
  int x=dir>0?bid:ask;
  if((x-stop)*dir<=0)sls++;
  else if((x-target)*dir>=0)tps++;
  else if(t>=expire)times++;
  else return;
  int result=(x-entry)*dir;
  total+=result;n++;wins+=result>0;
  R+=double(result)/abs(entry-stop);peak=max(peak,R);dd=max(dd,peak-R);
  entry=dir=0;
 }
 void print(){
  assert(!dir&&n==tps+sls+times);
  cout<<"filter="<<filter<<" delayMs="<<ms<<" trades="<<n<<" skipped="<<skip
      <<" wins="<<wins<<" tp="<<tps<<" sl="<<sls<<" timeout="<<times
      <<" points="<<total/4.0<<" R="<<R<<" maxClosedDD_R="<<dd
      <<" meanEntrySpreadTicks="<<double(spread)/max(1,n)<<"\n";
 }
};
vector<Sim> sims;
void signal(int j){
 if(j<14||j>=countBars-7)return;
 auto x=bars[j-2],y=bars[j-1];
 if(!x.volume||!y.volume)return;
 int h=0,l=10000000,v=0;
 for(int k=j-14;k<j-2;k++){
  if(!bars[k].volume)return;
  h=max(h,bars[k].high);l=min(l,bars[k].low);v+=bars[k].volume;
 }
 int d=int(x.low<l)-int(x.high>h);
 if(!d||x.last<=l||x.last>=h||d*(y.last-x.last)<=0)return;
 bool flip=x.delta*d<0&&y.delta*d>0;
 bool active=12*x.volume>=v&&4*abs(x.delta)>=x.volume;
 for(auto& sim:sims)sim.signal(j,d,d>0?min(x.low,y.low):max(x.high,y.high),flip,active);
}
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 for(int ms:{10,100,500})for(int f:{0,1,2})sims.push_back({f,ms});
 I t,price,id,last=0,rows=0,events=0,invalid=0,prints=0,disagree=0;
 int z,flags,checked=0,hit=0,allHit=0,j=0;
 Book book,audit;
 char a,s,c;
 while(cin>>t>>c>>a>>c>>s>>c>>price>>c>>z>>c>>id>>c>>flags){
  assert(t>=last);last=t;rows++;
  int p=price==9223372036854775807LL?0:int(price/250000000);
  if(a=='T')assert(p>0&&price%250000000==0);
  I elapsed=t-openNY;
  bool session=elapsed>=0&&elapsed<countBars*bar;
  if(session){
   while((j+1)*bar<=elapsed)signal(++j);
   if(a=='T'){
    bars[j].add(p,s,z);prints++;allHit+=book.at(p);
    if(elapsed<900*sec){checked++;hit+=book.at(p);}
   }
  }
  // Vendor replay: reduce resting quantity on F and C, count volume only on T.
  book.event(a,s,p,z,id);
  if(a!='F')audit.event(a,s,p,z,id);
  if(session&&(flags&128)){
   events++;
   if(book.bid()!=audit.bid()||book.ask()!=audit.ask())disagree++;
   if(!book.valid()){invalid++;continue;}
   for(auto& sim:sims)sim.tick(t,book.bid(),book.ask());
  }
 }
 assert(cin.eof()&&rows==21743505&&checked==37459&&hit==37302&&invalid==0);
 int empty=0;for(auto& b:bars)empty+=!b.volume;
 cout<<"rows="<<rows<<" prints="<<prints<<" empty="<<empty<<" completed="<<events
     <<" invalid="<<invalid<<" absentReductions="<<book.unknown<<" checked="<<checked
     <<" best="<<hit<<" sessionBest="<<allHit<<" quoteDifferences="<<disagree<<" auditUnknown="<<audit.unknown<<"\n";
 for(auto& sim:sims)sim.print();
}
