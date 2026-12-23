# H2, snelle schatting: dagresultaten van 1.3 (per eenheid risico) onder de regels van de 2-Step en van FTMO Futures. Nog zonder dagelijks sluiten en zonder hele contracten.
import json,sys,numpy as np
def laad(f): x=json.load(open(f));return np.array([a['d'] for a in x]),np.array([a['ret'] for a in x]),np.array([a['dip'] for a in x]),np.array([a['s'] for a in x])
def sim(d,r,p,s,i,k,eg,regel,D=90):
    w=k*np.where(s[i:]==1,1,eg);e=100.;st=d[i];n=0
    fases=[(10,'v10',5),(5,'v10',5)] if regel=='2step' else [(6,'t6',2)] if regel=='pro' else [(6,'t4',None)]
    f=0;top=100.;best=0;actief=0
    for j in range(i,len(d)):
        if d[j]-st>=D: return 0
        q=w[j-i];b=e;laag=b*(1+q*p[j]);nu=b*(1+q*r[j]);doel,vl,dl=fases[f]
        vloer=90 if vl=='v10' else min(100,top-(6 if vl=='t6' else 4))
        if laag<=vloer or (dl and laag<=b-dl): return -1
        e=nu;top=max(top,e);best=max(best,e-b);actief+=1
        g=e-100
        if g>=doel and (vl=='v10' or best<=(.5 if vl=='t6' else .4)*g):
            f+=1
            if f==len(fases): return 1
            e=top=100.;best=0
    return 0
if __name__=='__main__':
    for fn in sys.argv[1:]:
        d,r,p,s=laad(fn);jr=(np.array(d,dtype='datetime64[D]').astype('datetime64[Y]').astype(int)+1970);print(fn.split('/')[-1],'dagen',len(d))
        for regel in ('2step','pro','growth'):
            for k in ((.8,1.) if regel=='2step' else (.2,.3,.4,.5,.6,.8)):
                uit=[]
                for y in np.unique(jr):
                    idx=np.flatnonzero(jr==y);idx=idx[d[idx]+90<=d[-1]];
                    if len(idx)<30: continue
                    ii=idx[np.linspace(0,len(idx)-1,183).round().astype(int)] if len(idx)>183 else idx;z=[sim(d,r,p,s,i,k,.5,regel) for i in ii];uit.append((y,np.mean(np.array(z)==1),np.mean(np.array(z)==-1)))
                print(f"  {regel:6s} risico x{k:.1f}: "+' '.join('%d %3.0f%% (kwijt %2.0f%%)'%(y,100*a,100*b) for y,a,b in uit)+'  zwakste %.0f%%'%(100*min(a for _,a,_ in uit)))
