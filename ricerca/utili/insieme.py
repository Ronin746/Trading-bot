"""Tutti gli indizi insieme dopo i risultati: ridge e alberi, sempre addestrati solo sul passato. Regole in REGOLE.md, parte G"""
import json; import numpy as np, pandas as pd; import utili as u, rotture as r
from depositi import buoni
from bilanci import leggi
def prove(d,E,J,no,da='2016-04-01',a='2021-12-31',meta='2019-07',dire=print):
    from sklearn.linear_model import Ridge
    from sklearn.ensemble import HistGradientBoostingRegressor as Alberi
    m=u.M(d,E,no,da,a); T,N=d.k.shape; S,AZ=leggi(d,buoni(d,J,E)); S=np.where(np.abs(S)<.5,S,np.nan); sh=r.sh
    with np.errstate(all='ignore'):
        cap=AZ*d.k; giro=pd.DataFrame(d.V*d.k).rolling(21,min_periods=15).sum().to_numpy()/cap; va=AZ/sh(AZ,252)-1; mx=pd.DataFrame(d.h).rolling(252,min_periods=126).max().to_numpy(); salto=d.o/sh(d.k)-1
        I=dict(sorpresa=S,ecc=m.ecc,vol=m.vol,pos=m.pos,salto=salto/m.A,r63=sh(d.k)/sh(d.k,64)-1,r21=sh(d.k)/sh(d.k,22)-1,r5=sh(d.k)/sh(d.k,6)-1,alto=d.k/mx-1,A=m.A,cap=cap,giro=giro,va=va)
    ev=[(t,z) for t,z in zip(*np.nonzero(E)) if m.i0<=t<min(m.i1,T-2) and m.U[t,z] and m.dv[t,z]>=1e7]; t,z=np.array(ev).T; X=pd.DataFrame({k:v[t,z] for k,v in I.items()}); X['t']=t; X['z']=z
    X=X.sort_values(['z','t']); X['prima']=X.groupby('z').sorpresa.shift(1); X['media4']=X.groupby('z').ecc.transform(lambda s:s.shift(1).rolling(4,min_periods=2).mean()); X=X.sort_values('t',kind='stable').reset_index(drop=True); t,z=X.t.to_numpy(),X.z.to_numpy(); F=[c for c in X if c not in('t','z')]
    P=np.full((len(X),len(F)),.5); lo=np.searchsorted(t,t-126); hi=np.searchsorted(t,t)      # posto tra gli eventi delle 126 sedute prima
    W=X[F].to_numpy(float)
    for i in range(len(X)):
        if hi[i]-lo[i]<200: continue
        w=W[lo[i]:hi[i]]; ok=np.isfinite(w); n=ok.sum(0); P[i]=np.where((n>50)&np.isfinite(W[i]),(ok&(w<W[i])).sum(0)/np.maximum(n,1),.5)
    f=np.minimum(t+21,T-1); k=pd.DataFrame(d.k).ffill(limit=30).to_numpy(); y=np.clip((k[f,z]/d.o[t+1,z]-1-(m.ks[f]/m.os[t+1]-1))/m.A[t,z],-5,5); buo=np.isfinite(y)&(hi-lo>=200); y=np.nan_to_num(y)
    dire('eventi',len(X),'usabili',int(buo.sum()),'con sorpresa',int(np.isfinite(X.sorpresa).sum()),flush=True)
    def prevedi(col):
        rd,al=np.full(len(X),np.nan),np.full(len(X),np.nan)
        for t0 in range(m.i0+378,m.i1,126):
            tr=buo&(t<t0-25); te=buo&(t>=t0)&(t<t0+126)
            if tr.sum()<1500 or not te.any(): continue
            M1=Ridge(alpha=100.).fit(P[tr][:,col]-.5,y[tr]); rd[te]=M1.predict(P[te][:,col]-.5)/M1.predict(P[tr][:,col]-.5).std()      # scala presa dal passato
            M2=Alberi(max_depth=3,learning_rate=.02,max_iter=200,min_samples_leaf=200,l2_regularization=10.,random_state=0).fit(P[tr][:,col],y[tr]); al[te]=M2.predict(P[te][:,col])/M2.predict(P[tr][:,col]).std()
        return rd,al
    tutti=list(range(len(F))); rd,al=prevedi(tutti); R=[]
    media=lambda a_,b_:a_+b_
    mi=media(rd,al); sen=[i for i in tutti if F[i] not in('sorpresa','prima')]; ms=media(*prevedi(sen)); v=np.isfinite(mi)
    for n,q in(('media',mi),('ridge',rd),('alberi',al),('senza sorpresa',ms)): c=pd.Series(q[v]).corr(pd.Series(y[v]),method='spearman'); R.append(dict(regola='corr '+n,corr=round(float(c),4),eventi=int(v.sum()))); dire(json.dumps(R[-1]),flush=True)
    dire('pesi ridge',{F[i]:round(float(w),2) for i,w in enumerate(Ridge(alpha=100.).fit(P[buo]-.5,y[buo]).coef_)},flush=True)
    def segnali(q,quota,su):
        M=np.zeros((T,N),bool); v=np.flatnonzero(np.isfinite(q))
        for i in v:
            w=q[(t<t[i])&(t>=t[i]-126)]; w=w[np.isfinite(w)]
            if len(w)>=200 and (q[i]>=np.quantile(w,1-quota) if su else q[i]<=np.quantile(w,quota)): M[t[i],z[i]]=True
        return M
    def su(n,M,lato=1,tiene=20):
        x=m.lancia(M,lato=lato,tiene=tiene,dopo=True,coperto=True)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); return
        b=r.misura(d,x,prestito=.05 if lato<0 else 0.); w=r.riga(b,n,mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in b.groupby(b.g.str[:4])}; w['sedute']=int(b.g.nunique()); R.append(w if (w.get('t') or 0)<2 else {**w,'serie':u.serie(m,b,lato,True)}); dire(json.dumps(w),flush=True)
    su('G1 insieme, compra 10%',segnali(mi,.1,True)); su('G2 insieme, corto 10%',segnali(mi,.1,False),-1); su('G3 compra 5%',segnali(mi,.05,True)); su('G4 corto 5%',segnali(mi,.05,False),-1); su('G5 solo ridge, compra',segnali(rd,.1,True)); su('G6 solo alberi, compra',segnali(al,.1,True)); su('G7 senza la sorpresa, compra',segnali(ms,.1,True)); su('G8 compra, 60 sedute',segnali(mi,.1,True),1,60); return R
