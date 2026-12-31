"""Azioni simili a chi ha appena stupito coi risultati. Regole in REGOLE.md, 'Utili dei titoli simili'."""
import json; import numpy as np, pandas as pd; import utili as u, rotture as r
def elenchi(d,U,q=10,n=126,passo=21):
    """per ogni blocco di sedute: titolo -> i q piu' simili, dal piu' vicino"""
    T,N=d.k.shape; k=d.k; o={}
    with np.errstate(all='ignore'): x=np.vstack([np.full((1,N),np.nan),np.log(k[1:]/k[:-1])])
    for t in range(n+1,T,passo):
        w=np.flatnonzero(U[t-1]&(np.isfinite(x[t-n:t]).sum(0)>=n*.95))
        if len(w)<200: continue
        y=np.nan_to_num(x[t-n:t][:,w]); y=y-y.mean(1,keepdims=True); y=(y-y.mean(0))/(y.std(0)+1e-12); C=(y.T@y/n).astype(np.float32); np.fill_diagonal(C,-9); V=np.argsort(-C,axis=1)[:,:q]; o[t]={int(w[i]):w[V[i]] for i in range(len(w))}
    return o,passo
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,E0,no,da,a); U=m.U; T,N=d.k.shape; R=[]; O,passo=elenchi(d,U); inizi=np.array(sorted(O)); c=np.cumsum(E0,0); rec=c.copy(); rec[20:]=c[20:]-c[:-20]
    def segni(lato,forte=2.,q=10,due=False):
        S=np.zeros((T,N),bool); P=np.zeros((T,N),np.int16)
        for t in range(m.i0,m.i1):
            i=np.searchsorted(inizi,t,'right')-1
            if i<0 or t-inizi[i]>=passo: continue
            L=O[int(inizi[i])]
            for z in np.flatnonzero(E0[t]&U[t]&(np.nan_to_num(lato*m.ecc[t])>=forte)):
                if z in L: P[t,L[z][:q]]+=1
        if due: b=np.cumsum(P,0); w=b.copy(); w[5:]=b[5:]-b[:-5]; S=(P>0)&(w>=2)
        else: S=P>0
        return S&U&(rec==0)
    def su(n,S,lato,tiene=10,**k):
        x=m.lancia(S,lato=lato,tiene=tiene,dopo=True,coperto=True,**k)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=.05 if lato<0 else 0.); w=r.riga(y,n+', coperto',mezzo=meta); w['anno']={k_:[len(v),round(v.R.mean(),2)] for k_,v in y.groupby(y.g.str[:4])}; w['sedute']=int(y.g.nunique()); R.append(w if (w.get('t') or 0)<2.5 else {**w,'serie':u.serie(m,y,lato,True)}); print(json.dumps(w),flush=True)
    for nome,s in(('P1 compra i simili',1),('P2 corto i simili',-1)):
        S=segni(s); fermi=np.nan_to_num(s*m.ecc,nan=9.)<.25; su(nome,S,s); su(nome+', ancora fermi',S&fermi,s); su(nome+', 5 sedute',S,s,5); su(nome+', 20 sedute',S,s,20); su(nome+', reazione 3',segni(s,3.),s); su(nome+', i 5 piu simili',segni(s,2.,5),s); su(nome+', due societa',segni(s,due=True),s); su(nome+', oltre 50 milioni',S&(m.dv>=5e7),s); su(nome+', a caso (confronto)',m.caso(S,s+9),s)
    return R
