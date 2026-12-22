using System;
class Test {
 static void Check(bool ok){if(!ok)throw new Exception("Test mislukt");}
 static void Scroll(){
  foreach(int n in new int[]{1,4,6,8,20}){
   Interval plan=new Interval(n,250);
   int captures=0;
   for(int step=0;step<=232;step++){
    Check(plan.Due==(step%n==0));
    if(plan.Due)captures++;
    plan.Scrolled();
   }
   Check(captures==1+232/n);
   if(n==8)Console.WriteLine("0, 8, 16 ... 232 -> "+captures+" opnames");
   Check(plan.Changed(new byte[]{1,2}));
   Check(!plan.Changed(new byte[]{1,2}));
   Check(plan.Changed(new byte[]{1,3}));
  }
 }
 static void Main(){
  Check(Rules.Channel("Discord | # forex-discussion | MasteringTheMarkets"));
  Check(!Rules.Channel("Discord | general-chat"));
  Check(!Rules.Channel("forex-discussion"));
  for(int n=0;n<16;n++)Check(Rules.Allowed((n&1)>0,(n&2)>0,(n&4)>0,(n&8)>0)==(n==7));
  Check(!Rules.Limit(29,2,299));Check(Rules.Limit(30,0,30));
  Check(Rules.Limit(2,3,5));Check(Rules.Limit(20,1,300));
  Console.WriteLine("23 controles OK");Scroll();
 }
}
