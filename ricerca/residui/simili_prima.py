"""I titoli simili si muovono prima. Regole in REGOLE.md, parte L"""
import json, sys; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/utili','ricerca/giornata','ricerca/alpaca']; import utili as u, rotture as r
def prove(d,no,da='2004-01-02',a='2020-12-31',meta='2012-07'):
    m=u.M(d,np.zeros(d.k.shape,bool),no,da,a); T,N=d.k.shape; U=m.U&(m.dv>=2e7); k=pd.DataFrame(d.k).ffill(limit=3).to_numpy(); R=[]; spr=np.r_[0,m.ks[1:]/m.ks[:-1]-1]
    with np.errstate(all='ignore'): q=np.zeros((T,N)); q[1:]=np.clip(k[1:]/k[:-1]-1,-.3,.3)
    X={n:np.zeros((T,N),bool) for n in('L1','L2','L3','L4','L5','L6','L7')}; V=None
    for n_,t in enumerate(range(max(m.i0,260),m.i1,5)):
        if n_%4==0 or V is None:
            z=np.flatnonzero(U[t]&np.isfinite(q[t-251:t+1]).all(0)); Y=q[t-251:t+1][:,z]; s=spr[t-251:t+1]; b=((s-s.mean())[:,None]*Y).sum(0)/((s-s.mean())**2).sum(); E=Y-np.outer(s,b); E=(E-E.mean(0))/E.std(0); C=E.T@E/252; np.fill_diagonal(C,-9); V=(z,np.argpartition(-C,20,axis=1)[:,:20])
        z,pa=V; r21=k[t,z]/k[t-21,z]-1; r5=k[t,z]/k[t-5,z]-1; p21=np.nanmean(r21[pa],1); p5=np.nanmean(r5[pa],1); ok=U[t,z]&np.isfinite(r21)&(np.abs(r21)<1)
        def met(n,v,alto=True,w=ok):
            i=np.flatnonzero(w&np.isfinite(v)); i=i[np.argsort(-v[i] if alto else v[i])][:10]; X[n][t,z[i]]=True
        met('L1',p21-r21); met('L2',p21-r21,False); met('L3',p5-r5); met('L4',p21); met('L5',p21-r21,True,ok&(m.dv[t,z]>=1e8)); met('L6',p21-r21,True,ok&(p21>.05)&(r21<0)); met('L7',p21-r21,False,ok&(p21<-.05)&(r21>0))
    def su(n,S,l=1,ti=21):
        x=m.lancia(S,lato=l,tiene=ti,dopo=True,coperto=True)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x)); return
        y=r.misura(d,x,prestito=.03 if l<0 else 0.); w=r.riga(y,n,mezzo=meta); w['anno']={a_:[len(v),round(v.R.mean(),2)] for a_,v in y.groupby(y.g.str[:4])}; R.append(w); print(json.dumps(w),flush=True)
    su('L1 in ritardo sui simili',X['L1']); su('L2 in anticipo, corto',X['L2'],-1); su('L3 cinque sedute',X['L3'],1,5); su('L4 simili forti',X['L4']); su('L5 oltre 100 milioni',X['L5']); su('L6 simili su, lui giu',X['L6']); su('L7 simili giu, lui su, corto',X['L7'],-1); su('L1 a caso (confronto)',m.caso(X['L1'],4)); return R
