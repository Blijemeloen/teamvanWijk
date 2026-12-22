using System;
class Test {
 static void Check(bool ok){if(!ok)throw new Exception("Test mislukt");}
 static void Main(){
  Check(Rules.Channel("Discord | # forex-discussion | MasteringTheMarkets"));
  Check(!Rules.Channel("Discord | general-chat"));
  Check(!Rules.Channel("forex-discussion"));
  for(int n=0;n<16;n++)Check(Rules.Allowed((n&1)>0,(n&2)>0,(n&4)>0,(n&8)>0)==(n==7));
  Check(!Rules.Limit(29,2,39));Check(Rules.Limit(30,0,30));
  Check(Rules.Limit(2,3,5));Check(Rules.Limit(20,1,40));
  Console.WriteLine("23 controles OK");
 }
}
