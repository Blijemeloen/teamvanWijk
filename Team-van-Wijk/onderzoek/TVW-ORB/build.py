"""Make a separate research copy. Never installs or starts an EA."""
from pathlib import Path
import json,shutil,sys
here=Path(__file__).resolve().parent
src=here.parents[2]/'Cas van Wijk'/'kantoor'
def replace(s,old,new):
    if s.count(old)!=1:raise RuntimeError('Controleer gewijzigde bron bij '+old)
    return s.replace(old,new)
def build(dest):
    if dest.exists() or src in dest.resolve().parents:raise FileExistsError(dest)
    ea=(src/'TVW-ORB.mq5').read_text(encoding='utf8')
    ea=replace(ea,'RisicoPct>1.0','RisicoPct>1.0||(!Proef()&&RisicoPct>0.90)')
    ea=ea.replace('0,01 tot 1,00','0,01 tot 0,90 (tester 1,00)')
    # Size with a reserve for adverse entry AND stop slippage in broker points.
    ea=replace(ea,'const double verlies=afstand>0?Verlies(d,prijs,stop):0,','''const double reserve=SlippagePoints*SymbolInfoDouble(sym,SYMBOL_POINT);
  const double verlies=afstand>0?Verlies(d,prijs+d*reserve,stop-d*reserve):0,''')
    ea=replace(ea,'if(nu-s.signaal>MaxVertragingSec)', '''if(!Proef()&&CommissiePerLot<0&&comLot<=0)nee="Controleer de commissie per lot.";
    else if(nu-s.signaal>MaxVertragingSec)''')
    ea=replace(ea,'comLot=lots>0?MathMax(0,2*geld/lots):tick>0?', 'comLot=lots>0?MathMax(0,2*geld/lots):Proef()&&tick>0?')
    ea=replace(ea,'else if(afstand<=0)', 'else if(verlies<=0)nee="Geen betrouwbare tickwaarde of verliesberekening.";\n    else if(afstand<=0)')
    ea=replace(ea,'else if(top>0&&(top-vermogen)/top','else if(top>0&&(top-vermogen+OpenRisico()+s.risico)/top')
    ea=replace(ea,'if(!SymbolSelect(sym,true))','if(!Proef()&&!AlleenMeekijken&&sym!=_Symbol)return INIT_PARAMETERS_INCORRECT;\n  if(!SymbolSelect(sym,true))')
    ea=replace(ea,'#property version "1.00"','#property version "1.01"')
    ea=replace(ea,'Tekst("versie","1.00")','Tekst("versie","1.01")')
    ea=replace(ea,'if(PositionGetTicket(i)==0)continue;\n    const double stop=', 'if(PositionGetTicket(i)==0)return 1e100;\n    const double stop=')
    ea=replace(ea,'stop,w))som+=MathMax(0,-w);','stop,w))som+=MathMax(0,-w);else return 1e100;')
    ea=replace(ea,'else if(PositionsTotal()+OrdersTotal()>=', 'else if(OrdersTotal()>0||OpenRisico()>=1e99)nee="Open order of onbekend stoprisico op de rekening.";\n    else if(PositionsTotal()+OrdersTotal()>=')
    assert 'if(!Demo())'   in ea and 'input bool AlleenMeekijken=true;' in ea
    js=(src/'Programma/orb.js').read_text(encoding='utf8')
    data=json.loads((here/'summary.json').read_text())
    import csv
    with (here/'prop.csv').open() as f:
        data['prop']=[r for r in csv.DictReader(f) if r['risk']=='0.5' and r['consistent']=='False']
    snippet=(here/'panel.js').read_text().replace('/*DATA*/null',json.dumps(data,ensure_ascii=True))
    js=replace(js,'delen.log, delen.historie, delen.brein);','delen.log, delen.historie, delen.brein);\n'+snippet)
    shutil.copytree(src,dest)
    (dest/'TVW-ORB.mq5').write_text(ea,encoding='utf8')
    (dest/'Programma/orb.js').write_text(js,encoding='utf8')
if __name__=='__main__':build(Path(sys.argv[1]))
