# Ronde 100, stap 3: model met de onrust van de markt erbij, logistisch en met beslisbomen. Alleen 2005-2022, elk blok van 3 jaar voorspeld zonder die jaren.
# <venv met scikit-learn>/python -I -B niveau/model2.py <uit> <npz> <log|boom> <50|100> [_nul1]
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import analyse as Q,model as M
def onrust(D):
    # dagbereik nu ten opzichte van het gemiddelde tot dan toe, per paar, alleen verleden
    r=np.ones(len(D['t']))
    for j in np.unique(D['paar']):
        m=np.flatnonzero(D['paar']==j);v=D['atr'][m]/D['p'][m];u,i=np.unique(D['t'][m]//86400,return_inverse=True);x=np.bincount(i,v)/np.bincount(i);c=np.cumsum(x)/np.arange(1,len(x)+1);r[m]=(x/np.r_[x[0],c[:-1]])[i]
    return np.log(np.clip(r,.3,4))
def alles(D,boom):
    n,X=M.kenmerken(D);o=onrust(D);E={'onrust':o,'dagbereik %':np.log(D['atr']/D['p']*100)}
    if not boom:
        for k in('trend','uur','dagb','gehouden','draaipunten','tijd op prijs','nooit'):E['onrust x '+k]=o*X[:,n.index(k)]
        E['onrust^2']=o*o;E['|trend|']=abs(X[:,n.index('trend')])
    else:E.update({'minuut':D['min'],'kant':D['kant'],'rond':(D['k20']*D['kant'])%20})
    return n+list(E),np.column_stack([X]+list(E.values()))
def blok(X,y,a,g,boom):
    if not boom:return M.voorspel(M.leer(X[g&~a],y[g&~a]),X[a])
    from sklearn.ensemble import HistGradientBoostingRegressor as H
    return H(max_iter=120,learning_rate=.03,max_leaf_nodes=8,min_samples_leaf=3000,l2_regularization=50,early_stopping=False,random_state=1).fit(X[g&~a],y[g&~a]).predict(X[a])
if __name__=='__main__':
    U,N,wat,bn=sys.argv[1:5];tv=sys.argv[5] if len(sys.argv)>5 else '';b=int(bn)/100;D=Q.laad(U,N,Q.A,tv);k=D['jaar']<=2022;D={a:v[k] for a,v in D.items()};y,z=D['y'+bn],D['z'+bn];g=~np.isnan(y);d=np.where(g,(y+z)/2,0);n,X=alles(D,wat=='boom');p=np.zeros(len(y))
    for j in range(2005,2023,3):a=(D['jaar']>=j)&(D['jaar']<j+3);p[a]=blok(X,d,a,g,wat=='boom')
    print(f"== {wat} {b} ATR {tv or 'echt'}");M.ijk(p,d,D['week'],g,'')
    for x in(1,1.5,2):
        E=dict(D);E['kost']=D['kost']*x;q=np.maximum(D['kost'],E['kost']);u=p.copy();u[(abs(p-.5)<=q/b)]=.5;M.handel(D,u,b,y,z,g,f'  drempel {x:.1f}x hoge kosten:')
